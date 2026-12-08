# uv's bash completion, with padeploy's completion after `uv run padeploy`.
# Install as ~/.local/share/bash-completion/completions/uv (requires bash-completion).
eval "$(uv generate-shell-completion bash)"

_uv_with_padeploy() {
    if [[ ${COMP_WORDS[1]} == run && ${COMP_WORDS[2]} == padeploy && $COMP_CWORD -gt 2 ]]; then
        # The nearest project venv with padeploy, at or above the current directory.
        local dir=$PWD
        while [[ -n $dir && ! -x $dir/.venv/bin/padeploy ]]; do dir=${dir%/*}; done
        if [[ -n $dir ]]; then
            local IFS=$'\n' response completion type value
            response=$(COMP_WORDS="${COMP_WORDS[*]:2}" COMP_CWORD=$((COMP_CWORD - 2)) \
                _PADEPLOY_COMPLETE=bash_complete "$dir/.venv/bin/padeploy" 2>/dev/null)
            COMPREPLY=()
            compopt +o default +o bashdefault  # no file names when padeploy offers nothing
            for completion in $response; do
                IFS=',' read -r type value <<< "$completion"
                case $type in
                    dir) COMPREPLY=(); compopt -o dirnames ;;
                    file) COMPREPLY=(); compopt -o default ;;
                    plain) COMPREPLY+=("$value") ;;
                esac
            done
            return 0
        fi
    fi
    _uv "$@"
}

complete -o bashdefault -o default -o nosort -F _uv_with_padeploy uv
