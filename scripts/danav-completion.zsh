# Tab completion for danav in Zsh. Add the line that `danav install` prints to ~/.zshrc.
# The suggestions come from danav itself, so this file rarely changes.

_danav_script=${${(%):-%x}:A:h:h}/danav

_danav() {
    local -a items
    items=(${(f)"$("$_danav_script" __complete "${(@)words[2,CURRENT]}" 2>/dev/null)"})
    if (( ${items[(Ie)@files]} )); then
        items=(${items:#@files})
        _files
    fi
    compadd -- $items
}

if (( ! $+functions[compdef] )); then
    autoload -Uz compinit && compinit
fi
compdef _danav danav
