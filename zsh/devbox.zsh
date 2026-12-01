# Open the running Apple Container in its own Ghostty window.
devbox() {
    local container_cli container_user
    container_cli=$(command -v container) || {
        print -u2 -- "Apple's container CLI is required to open devbox."
        return 1
    }
    container_user=${1:-$USERNAME}

    /usr/bin/open -na /Applications/Ghostty.app --args \
        '--theme=Catppuccin Latte' \
        '--title=devbox — linux' \
        -e "$container_cli" exec -it \
        --user "$container_user" \
        --workdir "/home/$container_user" \
        devbox /bin/bash -l
}
