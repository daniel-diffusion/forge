import concurrent.futures
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install


class InstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="forge test ")
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.rc = self.home / ".zshrc"
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.env = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin",
                    "LC_ALL": "C", "PYTHONDONTWRITEBYTECODE": "1"}

    def cli(self, *args, check=True):
        return subprocess.run([ROOT / "install.sh", *args], env=self.env, check=check,
                              cwd=self.home, capture_output=True, text=True)

    def stub(self, name, body):
        tool = self.bin / name
        tool.write_text("#!/bin/sh\n" + body + "\n")
        tool.chmod(0o755)

    def test_fresh_preview_and_install(self):
        before = list(self.home.iterdir())
        self.cli("--dry-run")
        self.assertEqual(before, list(self.home.iterdir()))
        self.cli("--config-only")
        self.assertEqual(stat.S_IMODE(self.rc.stat().st_mode), 0o600)
        self.assertFalse((self.home / ".forge-backups").exists())

    def test_update_preserves_local_bytes_and_private_backup(self):
        original = b"# pre-existing tool block\nexport MACHINE_ONLY=1\n# \xff"
        self.rc.write_bytes(original)
        self.rc.chmod(0o640)
        local = self.home / ".zshrc.local"
        local.write_text("export LOCAL=1\n")
        self.cli("--config-only", "--dry-run")
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertFalse((self.home / ".forge-backups").exists())
        self.cli("--config-only")
        backups = self.home / ".forge-backups"
        saved, = backups.iterdir()
        self.assertEqual(saved.read_bytes(), original)
        self.assertEqual(stat.S_IMODE(saved.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(backups.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.rc.stat().st_mode), 0o640)
        installed = self.rc.read_bytes()
        self.assertTrue(installed.startswith(original))
        previous = installed.replace(b"%F{cyan}", b"%F{red}") + b"# keep this too\n"
        self.rc.write_bytes(previous)
        self.cli("--config-only")
        self.assertEqual(self.rc.read_bytes(), installed + b"# keep this too\n")
        self.assertIn(previous, [p.read_bytes() for p in backups.iterdir()])
        info = self.rc.stat()
        self.cli("--config-only")
        self.assertEqual(self.rc.stat().st_ino, info.st_ino)
        self.assertEqual(len(list(backups.iterdir())), 2)
        self.assertEqual(local.read_text(), "export LOCAL=1\n")

    def test_reject_ambiguous_markers(self):
        for original in (install.END, install.START, install.END + b"\n" + install.START,
                         (install.START + b"\n" + install.END + b"\n") * 2):
            self.rc.write_bytes(original)
            self.assertNotEqual(self.cli("--config-only", check=False).returncode, 0)
            self.assertEqual(self.rc.read_bytes(), original)

    def test_refuse_linked_target_and_backup(self):
        other = self.home / "other"
        other.write_text("# keep\n")
        self.rc.symlink_to(other)
        self.assertNotEqual(self.cli("--config-only", check=False).returncode, 0)
        self.assertTrue(self.rc.is_symlink())
        self.assertEqual(other.read_text(), "# keep\n")
        self.rc.unlink()
        self.rc.touch()
        (self.home / ".forge-backups").symlink_to(self.bin, target_is_directory=True)
        self.assertNotEqual(self.cli("--config-only", check=False).returncode, 0)
        self.assertEqual(self.rc.read_bytes(), b"")
        self.assertEqual(list(self.bin.iterdir()), [])

    def test_concurrent_runs(self):
        self.rc.write_text("# original\n")
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda _: self.cli("--config-only"), range(3)))
        self.assertEqual(self.rc.read_bytes().count(install.START), 1)
        self.assertEqual(len(list((self.home / ".forge-backups").iterdir())), 1)

    def test_native_zsh(self):
        zsh = shutil.which("zsh")
        self.assertIsNotNone(zsh, "Install zsh to run the shell integration tests.")
        directory = self.home / "custom zsh"
        directory.mkdir()
        self.env["ZDOTDIR"] = str(directory)
        self.cli("--config-only")
        self.assertFalse(self.rc.exists())
        (directory / ".zshrc.local").write_text("export FORGE_TEST_LOCAL=loaded\n")
        self.stub("eza", "exit 0")
        self.stub("zoxide", "echo '__zoxide_z() { :; }; export FORGE_TEST_ZOXIDE=loaded'")
        self.stub("batcat", "exit 0")
        if sys.platform == "darwin":
            expected_prompt = "%F{183}%m%f %F{cyan}%B%1~%b%f %F{green}$%f "
        else:
            expected_prompt = "%F{196}%m%f %B%F{216}%1~%b%f %F{green}$%f "
        for command in ("batcat", "bat"):
            self.stub(command, "exit 0")
            script = """
source "$ZDOTDIR/.zshrc"
source "$ZDOTDIR/.zshrc"
[[ ${aliases[ls]} == 'eza --icons' && ${aliases[ll]} == 'eza -lah --icons' ]] || exit 1
[[ ${aliases[bcat]} == "$EXPECTED --paging=never" ]] || exit 2
[[ $PROMPT == "$EXPECTED_PROMPT" ]] || exit 3
[[ $FORGE_TEST_LOCAL == loaded && $FORGE_TEST_ZOXIDE == loaded ]] || exit 4
[[ $path[1] == "$HOME/.local/bin" && ${#path} == ${#${(u)path}} ]] || exit 5
"""
            subprocess.run([zsh, "-dfc", script], check=True,
                           env={**self.env, "PATH": str(self.bin), "EXPECTED": command,
                                "EXPECTED_PROMPT": expected_prompt})

    def test_rgb_prompts(self):
        self.cli("--config-only")
        script = """OSTYPE=$1
source "$HOME/.zshrc"
print -Pn -- "$PROMPT"
"""
        palettes = {
            "linux-gnu": (b"255;48;48", b"255;175;135"),
            "darwin": (b"195;160;255", b"97;216;231"),
        }
        for system, (host, directory) in palettes.items():
            for term, colorterm in (("xterm", ""), ("xterm-ghostty", ""), ("xterm-256color", "truecolor")):
                with self.subTest(system=system, term=term):
                    env = {**self.env, "TERM": term}
                    if colorterm:
                        env["COLORTERM"] = colorterm
                    rendered = subprocess.check_output(
                        [shutil.which("zsh"), "-dfc", script, "zsh", system], env=env
                    )
                    self.assertIn(b"\x1b[38;2;" + host + b"m", rendered)
                    self.assertIn(b"\x1b[38;2;" + directory + b"m", rendered)

    def test_minimal_shell(self):
        self.cli("--config-only")
        script = """source "$HOME/.zshrc" && [[ -n $PROMPT && -z ${aliases[bcat]-} ]]"""
        subprocess.run([shutil.which("zsh"), "-dfc", script], check=True,
                       env={**self.env, "PATH": str(self.bin)})

    def test_developer_node_path_and_local_override(self):
        self.cli("--config-only")
        prefix = self.home / "brew prefix"
        node_dir = prefix / "opt/node@24/bin"
        node_dir.mkdir(parents=True)
        self.stub("brew", 'echo "$TEST_PREFIX"')
        (self.home / ".zshrc.local").write_text("PROMPT='local prompt'\n")
        script = """source "$HOME/.zshrc" && [[ $path[2] == "$TEST_PREFIX/opt/node@24/bin" && $PROMPT == "local prompt" ]]"""
        subprocess.run([shutil.which("zsh"), "-dfc", script], check=True,
                       env={**self.env, "PATH": str(self.bin), "TEST_PREFIX": str(prefix)})

    def test_developer_dry_run_never_executes_package_commands(self):
        for program in ("sudo", "apt-get", "dpkg-query", "brew"):
            self.stub(program, 'echo invoked >> "$HOME/calls"; exit 1')
        preview = self.cli("--profile", "developer", "--dry-run")
        self.assertIn('brew "node@24"', preview.stdout)
        self.assertFalse((self.home / "calls").exists())
        self.assertFalse(self.rc.exists())

    def test_platform_and_profiles(self):
        release = self.home / "os-release"
        release.write_text('ID=ubuntu\nVERSION_ID="24.04"\n')
        self.assertEqual(install.detect_os("Linux", release), "ubuntu")
        release.write_text("ID=debian\nVERSION_ID=24.04\n")
        with self.assertRaises(ValueError):
            install.detect_os("Linux", release)
        self.assertEqual(install.detect_os("Darwin", release), "macos")
        self.assertEqual(install.package_plan("macos", ["desktop", "developer", "core"]),
                         [("brew", ["core"]), ("brew", ["developer"]), ("brew", ["desktop"])])
        core, developer = install.package_plan("ubuntu", ["developer"])
        self.assertEqual(core[0], "apt")
        self.assertIn("bat", core[1])
        self.assertEqual(developer, ("brew", ["developer"]))
        self.assertNotEqual(self.cli("--profile", "unknown", check=False).returncode, 0)

    def test_package_failure_leaves_shell_untouched(self):
        self.stub("brew", "exit 17")
        self.stub("sudo", "exit 17")
        self.stub("apt-get", "exit 17")
        self.stub("dpkg-query", "exit 1")
        self.rc.write_text("# keep\n")
        self.assertNotEqual(self.cli(check=False).returncode, 0)
        self.assertEqual(self.rc.read_text(), "# keep\n")

    def test_ubuntu_only_installs_missing_packages(self):
        log = self.home / "commands"
        self.stub("dpkg-query", 'case "$3" in bat) exit 1;; *) printf "install ok installed";; esac')
        self.stub("sudo", 'exec "$@"')
        self.stub("apt-get", 'echo "$*" >> "$HOME/commands"')
        with patch.dict(os.environ, self.env, clear=True):
            install.run_packages([("apt", ["zsh", "bat"])], False)
            self.assertEqual(log.read_text().splitlines(), ["update", "install --no-install-recommends -y bat"])
            self.stub("dpkg-query", 'printf "install ok installed"')
            install.run_packages([("apt", ["zsh", "bat"])], False)
            self.assertEqual(len(log.read_text().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
