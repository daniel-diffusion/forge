# Forge

Personal macOS terminal appearance: Ghostty, JetBrains Mono Regular, and a minimal Zsh prompt.

## Install

Requires macOS, Homebrew and Git. Clone the repository:

```sh
git clone https://github.com/daniel-diffusion/forge.git
cd forge
brew bundle --file=Brewfile
```

For an existing checkout, use `git pull --ff-only` instead.

### Ghostty

Open Ghostty settings with Cmd+, to locate the active configuration. Back it up before editing. The standard XDG location is shown below; macOS also supports a configuration in ~/Library/Application Support/com.mitchellh.ghostty/config.

```sh
mkdir -p ~/.config/ghostty
if [ -f ~/.config/ghostty/config ]; then
  cp -p ~/.config/ghostty/config ~/.config/ghostty/config.backup.$(date +%Y%m%d-%H%M%S)
fi
```

Merge the settings from [ghostty/config](ghostty/config) into your active config, replacing duplicate keys. On a fresh setup, copy the file with `cp -i ghostty/config ~/.config/ghostty/config`. Validate with `/Applications/Ghostty.app/Contents/MacOS/ghostty +validate-config`, then reload Ghostty (Cmd+Shift+,).

### Zsh

Back up your existing startup file before editing:

```sh
cp -p "${ZDOTDIR:-$HOME}/.zshrc" "${ZDOTDIR:-$HOME}/.zshrc.backup.$(date +%Y%m%d-%H%M%S)"
```

If an older Forge-managed section exists, retain any aliases or tools you still want, but remove its old prompt definition. Copy the contents of [zsh/prompt.zsh](zsh/prompt.zsh) to the end of your .zshrc, after any prompt initializers. Remove conflicting prompt assignments. Run `source "${ZDOTDIR:-$HOME}/.zshrc"`.

## Palette

| Element | Hex |
| --- | --- |
| Background | #11151B |
| Foreground and cursor | #A9B1BC |
| Hostname | #FF3333 |
| Directory | #FFAD85 |
| Dollar sign | #45CF65 |
| Selection background | #343D49 |
| Selection foreground | #FFFFFF |

JetBrains Mono Regular, 14 pt, with a solid non-blinking block cursor. The prompt shows the short hostname and final directory component, with no bold styling.

Forge no longer installs Linux tooling or general developer packages. Previous repository history is retained. Existing machine-local settings are not automatically removed or overwritten.

References: [Ghostty configuration](https://ghostty.org/docs/config/reference), [Homebrew Bundle](https://docs.brew.sh/Brew-Bundle-and-Brewfile).
