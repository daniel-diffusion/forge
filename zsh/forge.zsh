# Keep user-installed commands first, even if this file is sourced twice.
typeset -U path
if (( $+commands[brew] )); then
  _forge_prefix=${HOMEBREW_PREFIX:-$(brew --prefix)}
  [[ -d "$_forge_prefix/opt/node@24/bin" ]] && path=("$_forge_prefix/opt/node@24/bin" $path)
  unset _forge_prefix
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

if [[ $OSTYPE == linux* ]]; then
  PROMPT='%F{210}%m%f %F{red}%B%1~%b%f %F{green}$%f '
elif [[ $OSTYPE == darwin* ]]; then
  PROMPT='%F{183}%m%f %F{cyan}%B%1~%b%f %F{green}$%f '
else
  PROMPT='%F{cyan}%B%1~%b%f %F{green}$%f '
fi

# Last word goes to this machine.
if [[ -r "${ZDOTDIR:-$HOME}/.zshrc.local" ]]; then
  source "${ZDOTDIR:-$HOME}/.zshrc.local"
fi
