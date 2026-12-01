"""Install the reviewed Olympus shell block and selected package profiles."""
import argparse
import fcntl
import os
from pathlib import Path
import platform
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
START = b"# >>> olympus >>>"
END = b"# <<< olympus <<<"


def detect_os(kernel, release=Path("/etc/os-release")):
    if kernel == "Darwin":
        return "macos"
    if kernel == "Linux":
        fields = dict(line.split("=", 1) for line in release.read_text().splitlines()
                      if "=" in line and not line.startswith("#"))
        if all(fields.get(k, "").strip('"\'') == v
               for k, v in (("ID", "ubuntu"), ("VERSION_ID", "24.04"))):
            return "ubuntu"
    raise ValueError("Supported systems are macOS and Ubuntu 24.04.")


def merge_block(old):
    block = START + b"\n" + (ROOT / "zsh/olympus.zsh").read_bytes().rstrip(b"\n") + b"\n" + END + b"\n"
    lines = old.splitlines(keepends=True)
    markers = [(i, line.rstrip(b"\r\n")) for i, line in enumerate(lines)
               if line.strip() in (START, END)]
    if not markers:
        separator = b"\n" if old and not old.endswith(b"\n") else b""
        return old + separator + block
    if [marker for _, marker in markers] != [START, END]:
        raise ValueError("Ambiguous Olympus markers in .zshrc. Review them and retry.")
    return b"".join(lines[:markers[0][0]]) + block + b"".join(lines[markers[1][0] + 1:])


def snapshot(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None, None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid():
        raise ValueError(f"Expected a regular file owned by you at {path}. Symbolic and hard links require a manual merge.")
    return path.read_bytes(), stat.S_IMODE(info.st_mode)


def backup_file(folder, data):
    folder.mkdir(mode=0o700, exist_ok=True)
    info = folder.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
            or stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError(f"Expected a private directory owned by you at {folder}.")
    with tempfile.NamedTemporaryFile(dir=folder, prefix="zshrc-", delete=False) as saved:
        saved.write(data)
        saved.flush()
        os.fsync(saved.fileno())
    print(f"Backup saved to {saved.name}", flush=True)


def write_config(target, old, mode, new):
    if old is not None:
        backup_file(target.parent / ".olympus-backups", old)
    fd, name = tempfile.mkstemp(dir=target.parent, prefix=".olympus-")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(new)
            out.flush()
            os.fchmod(out.fileno(), mode if mode is not None else 0o600)
            os.fsync(out.fileno())
        os.replace(name, target)
    finally:
        Path(name).unlink(missing_ok=True)



def package_plan(system, profiles):
    plan = []
    if system == "ubuntu":
        packages = (ROOT / "packages/core.apt").read_text().split()
        plan.append(("apt", packages))
    else:
        plan.append(("brew", ["core"]))
    for profile in ("developer", "desktop"):
        if profile in profiles:
            plan.append(("brew", [profile]))
    return plan


def run_packages(plan, dry):
    if not dry and any(manager == "brew" for manager, _ in plan) and not shutil.which("brew"):
        raise ValueError("This profile requires Homebrew on PATH. See README.md.")
    for manager, items in plan:
        if manager == "apt":
            missing = items
            if not dry:
                missing = []
                for pkg in items:
                    result = subprocess.run(["dpkg-query", "-W", "-f=${Status}", pkg],
                                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                    if result.returncode or result.stdout != b"install ok installed":
                        missing.append(pkg)
            if not missing:
                print("All core APT packages are installed.")
                continue
            prefix = ["sudo"] if os.geteuid() else []
            commands = [prefix + ["apt-get", "update"],
                        prefix + ["apt-get", "install", "--no-install-recommends", "-y", *missing]]
        else:
            manifest = ROOT / "packages" / (items[0] + ".Brewfile")
            if dry:
                print(manifest.read_text().rstrip(), flush=True)
            commands = [["brew", "bundle", "install", "--no-upgrade", "--file", str(manifest)]]
        for command in commands:
            print(shlex.join(command), flush=True)
            if not dry:
                subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("core", "developer", "desktop"), action="append",
                        default=[], help="add a package profile (repeatable, core included)")
    parser.add_argument("--dry-run", action="store_true", help="show intentions without making changes")
    parser.add_argument("--config-only", action="store_true", help="skip package installation")
    args = parser.parse_args()
    system = detect_os(platform.system())
    if "desktop" in args.profile and system != "macos":
        parser.error("the desktop profile requires macOS")
    if args.config_only and args.profile:
        parser.error("--config-only and --profile are mutually exclusive")
    directory = Path(os.environ.get("ZDOTDIR") or os.environ["HOME"])
    if not directory.is_absolute() or not directory.is_dir():
        raise ValueError("HOME or exported ZDOTDIR must name an existing absolute directory.")
    target = directory / ".zshrc"
    fd = os.open(directory, os.O_RDONLY)
    try:
        # Lock the directory across cooperating installers without leaving a lock file.
        fcntl.flock(fd, fcntl.LOCK_EX)
        old, mode = snapshot(target)
        new = merge_block(old or b"")
        if not args.config_only:
            run_packages(package_plan(system, args.profile), args.dry_run)
        if new == old:
            print(f"{target} is up to date.")
        elif args.dry_run:
            action = "Back up and update" if old is not None else "Create"
            print(f"{action} {target} (dry run).")
            if old is not None:
                print(f"Backup directory: {directory / '.olympus-backups'}")
        else:
            if snapshot(target) != (old, mode):
                raise ValueError(f"{target} changed during installation. Review it and rerun.")
            write_config(target, old, mode, new)
            print(f"Installed Olympus in {target}. Open a new zsh session.")
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"olympus: {error}")
