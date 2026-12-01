# forge

Take your zsh setup to a new Mac or Ubuntu 24.04 machine. On macOS, Forge shows your short hostname in violet and the current directory in bold cyan. On Linux, it shows your short hostname in vivid red and the directory in bold peach. Both prompts end with a green dollar sign. It also sets up your three aliases and zoxide navigation. The default install fits a headless VM. Desktop apps are opt-in.

## First install

Clone the repository and open it in your terminal.

```sh
git clone https://github.com/daniel-diffusion/forge.git
cd forge
```

Run as your own user. You need Python 3.8+ and, on macOS, Homebrew available in your shell. On Ubuntu, the core profile uses APT and the standard Universe repository. APT asks for sudo when it needs to install missing packages. [Homebrew installation](https://docs.brew.sh/Installation) · [Ubuntu eza package](https://packages.ubuntu.com/noble/eza)

```sh
./install.sh --dry-run
./install.sh
zsh
```

The preview lists the requested packages and the intended shell-file change. It works offline and skips package-manager commands, downloads, backups and writes. The actual install resolves missing packages, then writes the shell settings. Launching `zsh` starts a session without changing your login shell.

Already have the tools? Use `./install.sh --config-only --dry-run` to preview just the shell settings, then `./install.sh --config-only` to apply them.

## Package profiles

| Profile | Tools | macOS | Ubuntu 24.04 |
| --- | --- | --- | --- |
| `core` (always included) | zsh, Git, eza, bat, fzf, ripgrep, zoxide, GitHub CLI, Neovim | Homebrew | APT |
| `developer` | uv, Node.js 24, Azure CLI, PowerShell, FFmpeg, Claude Code | Homebrew | Homebrew |
| `desktop` | Ghostty, Claude desktop, UTM | Homebrew casks | macOS only |

```sh
./install.sh --profile developer --dry-run
./install.sh --profile developer
./install.sh --profile developer --profile desktop --dry-run
```

On Ubuntu, the optional developer profile requires Homebrew on PATH in both the installing shell and subsequent zsh sessions. Follow Homebrew’s shell setup steps for your installation. Forge locates the versioned Node binary through the active Homebrew prefix. [Homebrew on Linux](https://docs.brew.sh/Homebrew-on-Linux) · [Node.js 24 formula](https://formulae.brew.sh/formula/node@24)

The [package lists](packages/) are the source of truth. The separately audited `cask` formula (an Emacs development tool) was outside the requested profiles. Ghostty and Neovim use their existing or default settings. The audit supplied no custom settings for either application.

## What goes into your shell

| Input | Result |
| --- | --- |
| `ls` | `eza --icons` |
| `ll` | `eza -lah --icons` |
| `bcat` | `bat --paging=never`, or `batcat --paging=never` on systems with that executable |
| `z` | zoxide navigation when installed |

The [portable zsh settings](zsh/forge.zsh) put `~/.local/bin` first, define aliases when their tools exist and choose the prompt color for the system running zsh. At home the directory displays as `~`. Elsewhere it shows the last directory component. To check a fresh session, run `alias ls ll bcat` and `print -r -- "$PROMPT"`.

Forge copies these settings into one marked section in `~/.zshrc`. The checkout can move afterward. This single-file merge uses Python’s standard library and works alongside an existing Agency-managed section. A separate dotfile manager is unnecessary. If chezmoi or another manager already owns a symlinked startup file, incorporate the portable settings into its source manually. The installer rejects linked targets.

## Machine-local settings

Existing content outside the Forge markers stays in place. Leave the Agency-managed section with its installer. For personal overrides, use `~/.zshrc.local`, which Forge sources at the end of its section. If you use a custom zsh startup directory, export `ZDOTDIR` before installation. Both files then live in that directory.

NuGet sources, tokens, Git credential helpers, SSH keys and GitHub CLI sign-in belong to each machine. Forge manages only its zsh section. To use the GitHub CLI as a Git credential helper on a new machine, run `gh auth login` and `gh auth setup-git` there. Keep personal files and backups outside this checkout.

## Updates and recovery

After updating your checkout, rerun the same install command. Forge replaces its marked section only when the content differs. Put durable customizations outside the markers. A repeated run with identical settings leaves the file and its backup history untouched. Homebrew Bundle uses `--no-upgrade` and APT requests missing packages only. If a package installation fails, fix the reported issue and rerun. Any packages installed before the failure stay installed. [Homebrew Bundle options](https://docs.brew.sh/Manpage#bundle-subcommand)

Before changing an existing file, Forge prints the path to a byte-for-byte backup in `.forge-backups/` beside `.zshrc`. That directory is private to your user. Each backup has mode 600 and can contain the same sensitive settings as the original. The replacement is written atomically and retains the original mode. On a new machine Forge creates `.zshrc` with mode 600.

To restore a snapshot, substitute its printed path below. This also restores the settings outside the markers as they were at backup time.

```sh
cp -i "/path/to/the/printed/zshrc-backup" "${ZDOTDIR:-$HOME}/.zshrc"
```

To keep later local edits while removing Forge, delete the lines from `# >>> forge >>>` through `# <<< forge <<<`, inclusive, and open a new zsh session. Packages can be managed independently with Homebrew or APT.

## Tests

With Python 3.8+ and zsh available, run from the checkout root:

```sh
python3 -B -m unittest discover -s tests -v
```

Tests use disposable homes, real zsh processes and simulated package installations. The GitHub Actions workflow runs the suite on macOS and Ubuntu 24.04 and exercises a real Ubuntu core install on its disposable runner.
