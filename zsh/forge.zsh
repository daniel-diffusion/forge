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

# Some modern terminal sessions advertise only plain xterm.
if [[ $TERM == xterm || $TERM == *ghostty* || ${COLORTERM:l} == (truecolor|24bit) ]]; then
  case $OSTYPE in
    linux*)  PROMPT='%F{#ff3030}%m%f %B%F{#ffaf87}%1~%b%f %F{green}$%f ' ;;
    darwin*) PROMPT='%F{#c3a0ff}%m%f %B%F{#61d8e7}%1~%b%f %F{green}$%f ' ;;
    *)       PROMPT='%F{cyan}%B%1~%b%f %F{green}$%f ' ;;
  esac
else
  case $OSTYPE in
    linux*)  PROMPT='%F{196}%m%f %B%F{216}%1~%b%f %F{green}$%f ' ;;
    darwin*) PROMPT='%F{183}%m%f %F{cyan}%B%1~%b%f %F{green}$%f ' ;;
    *)       PROMPT='%F{cyan}%B%1~%b%f %F{green}$%f ' ;;
  esac
fi

# Last word goes to this machine.
if [[ -r "${ZDOTDIR:-$HOME}/.zshrc.local" ]]; then
  source "${ZDOTDIR:-$HOME}/.zshrc.local"
fi
