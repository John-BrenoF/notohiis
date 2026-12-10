#!/bin/bash

# Resolve o caminho absoluto do arquivo fornecido
ARGS=()
if [ -n "${1:-}" ] && [[ "$1" != --* ]]; then
    ARGS+=("$(realpath "$1")")
    shift
fi

# Chama o bootstrapper principal passando o arquivo como argumento
bash "$(dirname "$(realpath "$0")")/notohiis.sh" "${ARGS[@]}" "$@"
