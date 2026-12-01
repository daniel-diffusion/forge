# Forge

Personal terminal setup for macOS and an Ubuntu devbox in Apple Container. Both use a dark Ghostty window with JetBrains Mono Regular. The shell prompts distinguish the two environments.

## Install

Requires macOS, Homebrew and Git. Clone the repository:

```sh
git clone https://github.com/daniel-diffusion/forge.git
cd forge
brew bundle --file=Brewfile
```

For an existing checkout, use `git pull --ff-only` instead.

### Ghostty

Open Ghostty settings with Cmd+, to locate the active configuration. Back it up before editing. The example uses the XDG location. Ghostty also reads `~/Library/Application Support/com.mitchellh.ghostty/config.ghostty` on macOS, and settings there take precedence.

```sh
mkdir -p ~/.config/ghostty
if [ -f ~/.config/ghostty/config ]; then
  cp -p ~/.config/ghostty/config ~/.config/ghostty/config.backup.$(date +%Y%m%d-%H%M%S)
fi
```

Merge the settings from [ghostty/config](ghostty/config) into your active config, replacing duplicate keys. On a fresh setup, copy the file with `cp -i ghostty/config ~/.config/ghostty/config`. Validate with `/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config`, then reload Ghostty (Cmd+Shift+,).

### macOS Zsh prompt

Back up your existing startup file before editing:

```sh
cp -p "${ZDOTDIR:-$HOME}/.zshrc" "${ZDOTDIR:-$HOME}/.zshrc.backup.$(date +%Y%m%d-%H%M%S)"
```

If an older Forge-managed section exists, retain any aliases or tools you still want, but remove its old prompt definition. Copy the contents of [zsh/prompt.zsh](zsh/prompt.zsh) to the end of your `.zshrc`, after any prompt initializers. Remove conflicting prompt assignments. Run `source "${ZDOTDIR:-$HOME}/.zshrc"`.

### Linux devbox

The launcher expects Apple Container and an existing Ubuntu container named `devbox`. Copy [zsh/devbox.zsh](zsh/devbox.zsh) into your macOS `.zshrc`, replacing any previous `devbox` function, then reload Zsh. Use `devbox` to open a window titled **devbox — linux**. The Linux account defaults to your macOS username. If it differs, pass it explicitly with `devbox linuxuser`.

If the container is stopped, start it first:

```sh
container start devbox && devbox
```

In the Linux shell, back up your Bash config:

```bash
cp -p ~/.bashrc ~/.bashrc.backup.$(date +%Y%m%d-%H%M%S)
```

Copy the contents of [bash/prompt.bash](bash/prompt.bash) into the container's `~/.bashrc`. On Ubuntu, place it above the section that sets the xterm title so Bash still sends its title updates. If you already have a Forge prompt block, replace it. Run `source ~/.bashrc` to preview the saved prompt in the current shell.

## Palette

| Element | Hex |
| --- | --- |
| Background | #11151B |
| Foreground and cursor | #A9B1BC |
| macOS hostname | #FF3333 |
| macOS directory | #FFAD85 |
| macOS dollar sign | #45CF65 |
| Linux devbox label (bold) | #1B644B |
| Linux directory | #A12659 |
| Linux chevron | #A9B1BC |
| Selection background | #343D49 |
| Selection foreground | #FFFFFF |

The host uses GitHub Dark as its base theme. The devbox launcher selects Catppuccin Latte for its ANSI palette. The shared Ghostty config supplies the dark background and the foreground, selection, and cursor colors for both windows.

Both prompts show the current directory's final component and display `~` at home. The host prefix is the short hostname. The Linux prompt looks like `devbox projects ❯`.

[Ghostty configuration](https://ghostty.org/docs/config/reference) · [Homebrew Bundle](https://docs.brew.sh/Brew-Bundle-and-Brewfile) · [Apple Container command reference](https://github.com/apple/container/blob/main/docs/command-reference.md)
