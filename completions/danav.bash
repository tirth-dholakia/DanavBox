# Tab completion for danav in Bash. `danav install` sets it up.
# The suggestions come from danav itself, so this file rarely changes.

_danav_script=$(dirname "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")")/danav

_danav() {
    local line=${COMP_LINE:0:COMP_POINT} words=() current='' item
    COMPREPLY=()
    # Split by hand, because Bash also splits options such as --type=php at the "=".
    read -ra words <<<"$line"
    if [[ $line == *[[:space:]] ]]; then words+=(''); fi
    current=${words[${#words[@]} - 1]}

    while IFS= read -r item; do
        if [[ $item == @files ]]; then
            compopt -o default
        elif [[ $item == "$current"* ]]; then
            if [[ $current == *=* ]]; then item=${item#*=}; fi
            COMPREPLY+=("$item")
        fi
    done < <("$_danav_script" __complete "${words[@]:1}" 2>/dev/null)
}

complete -F _danav danav
