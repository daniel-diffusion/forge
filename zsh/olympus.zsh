# Keep user-installed commands first, even if this file is sourced twice.
typeset -U path
if (( $+commands[brew] )); then
  _olympus_prefix=${HOMEBREW_PREFIX:-$(brew --prefix)}
  [[ -d "$_olympus_prefix/opt/node@24/bin" ]] && path=("$_olympus_prefix/opt/node@24/bin" $path)
  unset _olympus_prefix
fi
path=("$HOME/.local/bin" $path)
export PATH

if (( $+commands[eza] )); then
  alias ls='eza --icons'
  alias ll='eza -lah --icons'
fi
if (( $+commands[bat] )); then
  alias bcat='bat --paging=never'
elif (( $+commands[batcat] )); then
  alias bcat='batcat --paging=never'
fi
if (( $+commands[zoxide] && ! $+functions[__zoxide_z] )); then
  eval "$(zoxide init zsh)"
fi

PROMPT='%F{cyan}%B%1~%b%f %F{green}$%f '

# Last word goes to this machine.
if [[ -r "${ZDOTDIR:-$HOME}/.zshrc.local" ]]; then
  source "${ZDOTDIR:-$HOME}/.zshrc.local"
fi
