# shellcheck shell=bash
# Tab completion for danav in Bash. `danav install` sets it up.
# Zsh can load it too, through bashcompinit, but danav-completion.zsh works better there.
# The suggestions come from danav itself, so this file rarely changes.

# Zsh has no BASH_SOURCE, but $0 is this file while it loads.
_danav_script=$(dirname "$(dirname "$(readlink -f "${BASH_SOURCE[0]:-$0}")")")/danav

if [[ -n ${ZSH_VERSION-} ]]; then
    autoload -Uz compinit bashcompinit
    if ! typeset -f compdef >/dev/null; then compinit; fi
    bashcompinit
fi

_danav() {
    local line=${COMP_LINE:0:$COMP_POINT} current item typed
    COMPREPLY=()
    # Split by hand, because Bash also splits options such as --type=php at the "=".
    if [[ -n ${ZSH_VERSION-} ]]; then
        # Zsh would add an empty word for the space at the end.
        read -rA typed <<<"${line%[[:space:]]}"
    else
        read -ra typed <<<"$line"
    fi
    current=${line##*[[:space:]]}
    if [[ -z $current ]]; then typed+=(''); fi

    while IFS= read -r item; do
        if [[ $item == @files ]]; then
            if [[ -n ${ZSH_VERSION-} ]]; then
                while IFS= read -r item; do COMPREPLY+=("$item"); done < <(compgen -f -- "$current")
            else
                compopt -o default
            fi
        elif [[ $item == "$current"* ]]; then
            # Bash only replaces the part after the "=", and Zsh the whole word.
            if [[ $current == *=* && -z ${ZSH_VERSION-} ]]; then item=${item#*=}; fi
            COMPREPLY+=("$item")
        fi
    done < <("$_danav_script" __complete "${typed[@]:1}" 2>/dev/null)
}

complete -F _danav danav
