# Pine-green devbox label, berry directory, and a right chevron.
if [[ $- == *i* ]]; then
    PS1='${debian_chroot:+($debian_chroot)}\[\e[1;38;2;27;100;75m\]devbox\[\e[0m\] \[\e[38;2;161;38;89m\]\W\[\e[0m\] ❯ '
fi
