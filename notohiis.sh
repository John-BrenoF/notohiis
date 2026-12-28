#!/usr/bin/env bash

set -euo pipefail
trap 'rc=$?; deactivate 2>/dev/null || true; exit "$rc"' EXIT

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"

VENV_DIR="$SCRIPT_DIR/.venv"
PY_PKGS=(customtkinter markdown2 Pillow svglib reportlab opencv-python pyte textual tkinterweb jedi-language-server)

INSTALL_ALIAS=false
SKIP_PIP=false
FORCE_VENV=false
LOG_MODE=false
LOG_ARG=""

usage(){
    cat <<EOF
Uso: $(basename "$0") [--install-alias] [--skip-deps] [--force] [--log [N]] [--help] [-- args]

Opções:
  --install-alias   Instala o alias 'nth' em ~/.bashrc e/ou ~/.zshrc
  --skip-deps       Pula a instalação/sincronização de pacotes Python
  --force           Recria o ambiente virtual mesmo que exista
  --log [N]         Imprime as últimas N linhas do log de atividade e sai
  --help            Mostra esta ajuda
EOF
}

while [[ ${1:-} != "" ]]; do
    case "$1" in
        --install-alias) INSTALL_ALIAS=true; shift;;
        --skip-deps) SKIP_PIP=true; shift;;
        --force) FORCE_VENV=true; shift;;
        --log)
            LOG_MODE=true
            SKIP_PIP=true
            shift
            if [ -n "${1:-}" ] && [[ "$1" != -* ]]; then
                LOG_ARG="$1"
                shift
            fi
            ;;
        --help|-h) usage; exit 0;;
        --) shift; break;;
        -*) echo "Opção desconhecida: $1"; usage; exit 1;;
        *) break;;
    esac
done

if [ "$LOG_MODE" = true ]; then
    exec 3>&1
    exec >/dev/null
fi

if command -v python3 >/dev/null 2>&1; then
    PYTHON_EXEC=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON_EXEC=python
else
    echo "[ERRO] Nenhum interpretador Python encontrado. Instale Python 3." >&2
    exit 1
fi

echo "[INFO] Usando $PYTHON_EXEC"

if [ "$FORCE_VENV" = true ] && [ -d "$VENV_DIR" ]; then
    echo "[INFO] --force ativo: removendo venv existente..."
    rm -rf "$VENV_DIR"
fi

if [ ! -d "$VENV_DIR" ]; then
    echo "[INFO] Criando ambiente virtual em $VENV_DIR..."
    if "$PYTHON_EXEC" -m venv "$VENV_DIR"; then
        echo "[OK] Ambiente virtual criado com sucesso!"
    else
        echo "[ERRO] Falha ao criar venv."
        exit 1
    fi
else
    echo "[OK] Ambiente virtual já existe!"
fi

source "$VENV_DIR/bin/activate"

PYTHON_BIN="$VENV_DIR/bin/python"
PIP_BIN="$VENV_DIR/bin/pip"

if [ "$SKIP_PIP" = false ]; then
    echo "[INFO] Atualizando pip..."
    if "$PIP_BIN" install --upgrade pip --quiet; then
        echo "[OK] pip atualizado com sucesso!"
    else
        echo "[AVISO] Não foi possível atualizar o pip. Continuando..."
    fi

    echo "[INFO] Instalando dependências Python..."
    FAILED_PKGS=()
    for pkg in "${PY_PKGS[@]}"; do
        echo "[INFO] Instalando $pkg..."
        if "$PIP_BIN" install "$pkg" --upgrade --quiet; then
            echo "[OK] $pkg instalado com sucesso!"
        else
            echo "[AVISO] Falha ao instalar $pkg." >&2
            FAILED_PKGS+=("$pkg")
        fi
    done

    if [ "${#FAILED_PKGS[@]}" -gt 0 ]; then
        echo "[AVISO] Falha ao instalar as seguintes dependências: ${FAILED_PKGS[*]}" >&2
        echo "[DICA] Algumas libs (ex: tkinter, opencv) podem requerer pacotes do sistema (apt/pacman/dnf/brew)." >&2
        if command -v apt >/dev/null 2>&1; then
            echo "[SUGESTÃO] Ubuntu/Debian: sudo apt install python3-tk python3-dev libjpeg-dev libpng-dev" >&2
        elif command -v pacman >/dev/null 2>&1; then
            echo "[SUGESTÃO] Arch/CachyOS: sudo pacman -Syu tk python-pillow opencv" >&2
        elif command -v dnf >/dev/null 2>&1; then
            echo "[SUGESTÃO] Fedora: sudo dnf install python3-tkinter python3-devel" >&2
        fi
    fi
    readarray -t DETECTED_MISSING < <("${PYTHON_BIN}" - <<PYTEST
import sys
missing=[]
try:
    import tkinter
except Exception:
    missing.append('tk')
try:
    import PIL
except Exception:
    missing.append('pillow')
try:
    import cv2
except Exception:
    missing.append('opencv')
print('\n'.join(missing))
PYTEST
)
    if [ "${#DETECTED_MISSING[@]}" -gt 0 ]; then
        echo "[INFO] Foram detectadas possíveis dependências de sistema faltando: ${DETECTED_MISSING[*]}"
        if command -v apt >/dev/null 2>&1; then
            MANAGER="apt"
            PKGS_TO_INSTALL=()
            for m in "${DETECTED_MISSING[@]}"; do
                if [ "$m" = "tk" ]; then PKGS_TO_INSTALL+=(python3-tk); fi
                if [ "$m" = "pillow" ]; then PKGS_TO_INSTALL+=(libjpeg-dev libpng-dev); fi
                if [ "$m" = "opencv" ]; then PKGS_TO_INSTALL+=(libopencv-dev); fi
            done
        elif command -v pacman >/dev/null 2>&1; then
            MANAGER="pacman"
            PKGS_TO_INSTALL=()
            for m in "${DETECTED_MISSING[@]}"; do
                if [ "$m" = "tk" ]; then PKGS_TO_INSTALL+=(tk); fi
                if [ "$m" = "pillow" ]; then PKGS_TO_INSTALL+=(libjpeg-turbo libpng); fi
                if [ "$m" = "opencv" ]; then PKGS_TO_INSTALL+=(opencv); fi
            done
        elif command -v dnf >/dev/null 2>&1; then
            MANAGER="dnf"
            PKGS_TO_INSTALL=()
            for m in "${DETECTED_MISSING[@]}"; do
                if [ "$m" = "tk" ]; then PKGS_TO_INSTALL+=(python3-tkinter); fi
                if [ "$m" = "pillow" ]; then PKGS_TO_INSTALL+=(libjpeg-devel libpng-devel); fi
                if [ "$m" = "opencv" ]; then PKGS_TO_INSTALL+=(opencv); fi
            done
        elif command -v brew >/dev/null 2>&1; then
            MANAGER="brew"
            PKGS_TO_INSTALL=()
            for m in "${DETECTED_MISSING[@]}"; do
                if [ "$m" = "tk" ]; then PKGS_TO_INSTALL+=(tcl-tk); fi
                if [ "$m" = "pillow" ]; then PKGS_TO_INSTALL+=(jpeg libpng); fi
                if [ "$m" = "opencv" ]; then PKGS_TO_INSTALL+=(opencv); fi
            done
        else
            MANAGER=""
            PKGS_TO_INSTALL=()
        fi

        if [ "${#PKGS_TO_INSTALL[@]}" -gt 0 ]; then
            printf "[PERGUNTA] Deseja instalar os pacotes do sistema necessários agora? [Y/n]: "
            read -r INSTALL_ANSWER || INSTALL_ANSWER="y"
            INSTALL_ANSWER="${INSTALL_ANSWER,,}"
            if [ -z "$INSTALL_ANSWER" ] || [ "$INSTALL_ANSWER" = "y" ] || [ "$INSTALL_ANSWER" = "yes" ]; then
                if [ -n "${MANAGER}" ]; then
                    echo "[INFO] Executando instalador do sistema: ${MANAGER} ${PKGS_TO_INSTALL[*]}"
                    case "${MANAGER}" in
                        apt)
                            sudo apt update && sudo apt install -y "${PKGS_TO_INSTALL[@]}" || echo "[AVISO] Falha ao instalar alguns pacotes do sistema. Verifique sua conexão e permissões." ;;
                        pacman)
                            sudo pacman -Syu --noconfirm "${PKGS_TO_INSTALL[@]}" || echo "[AVISO] Falha ao instalar alguns pacotes do sistema." ;;
                        dnf)
                            sudo dnf install -y "${PKGS_TO_INSTALL[@]}" || echo "[AVISO] Falha ao instalar alguns pacotes do sistema." ;;
                        brew)
                            brew install "${PKGS_TO_INSTALL[@]}" || echo "[AVISO] Falha ao instalar alguns pacotes do sistema." ;;
                        *)
                            echo "[AVISO] Gerenciador desconhecido. Instale manualmente: ${PKGS_TO_INSTALL[*]}" ;;
                    esac
                else
                    echo "[AVISO] Nenhum gerenciador de pacotes suportado detectado. Instale manualmente: ${PKGS_TO_INSTALL[*]}"
                fi
            else
                echo "[INFO] Pulando instalação de pacotes do sistema. Você pode instalá-los manualmente posteriormente."
            fi
        fi
    fi
else
    echo "[INFO] Pulando instalação de dependências Python (--skip-deps)."
fi

install_alias(){
    local cmd_script="$SCRIPT_DIR/command.sh"
    if [ -f "$cmd_script" ]; then
        chmod +x "$cmd_script" || true
        local updated=false
        for cfg in "$HOME/.bashrc" "$HOME/.zshrc"; do
            if [ -f "$cfg" ] && ! grep -q "alias nth=" "$cfg"; then
                printf "\n# Notohiis Alias\nalias nth='bash %s'\n" "$cmd_script" >> "$cfg"
                echo "[OK] Alias 'nth' adicionado em $cfg com sucesso!"
                updated=true
            fi
        done
        if [ "$updated" = false ]; then
            echo "[INFO] Alias já presente ou nenhum arquivo de shell encontrado.";
        else
            echo "[DICA] Para usar agora: source ~/.bashrc (ou ~/.zshrc se usar Zsh)"
        fi
    else
        echo "[ERRO] comando $cmd_script não encontrado. Não foi possível instalar alias." >&2
    fi
}

if [ "$INSTALL_ALIAS" = true ]; then
    install_alias
fi

export PYTHONPATH="${PYTHONPATH:-}:$SCRIPT_DIR"

if ! (cd "$SCRIPT_DIR" && "$PYTHON_BIN" -c "import notohiis_core") >/dev/null 2>&1; then
    echo "[INFO] Core nativo (Rust) não compilado."
    if ! command -v cargo >/dev/null 2>&1 && [ -x "$HOME/.cargo/bin/cargo" ]; then
        export PATH="$HOME/.cargo/bin:$PATH"
    fi
    if ! command -v cargo >/dev/null 2>&1; then
        if command -v curl >/dev/null 2>&1; then
            echo "[INFO] Rust não encontrado — instalando via rustup (não pede senha)..."
            if curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --no-modify-path; then
                export PATH="$HOME/.cargo/bin:$PATH"
                echo "[OK] Rust instalado em $HOME/.cargo."
            else
                echo "[AVISO] Não foi possível instalar o Rust automaticamente." >&2
                echo "[DICA] Instale pelo seu gerenciador (ex.: pacman -S rust) ou por https://rustup.rs" >&2
            fi
        else
            echo "[AVISO] curl ausente: não dá para instalar o Rust automaticamente." >&2
            echo "[DICA] Instale o Rust manualmente: https://rustup.rs" >&2
        fi
    fi
    if command -v cargo >/dev/null 2>&1 && [ -f "$SCRIPT_DIR/core/native/build.sh" ]; then
        echo "[INFO] Compilando o core nativo (a primeira vez pode demorar)..."
        bash "$SCRIPT_DIR/core/native/build.sh" || true
    fi
    if ! (cd "$SCRIPT_DIR" && "$PYTHON_BIN" -c "import notohiis_core") >/dev/null 2>&1; then
        echo "[ERRO] O Notohiis roda apenas com o core em Rust." >&2
        echo "[ERRO] Compile com: bash core/native/build.sh" >&2
        echo "[ERRO] (requer Rust: https://rustup.rs)" >&2
        exit 1
    fi
    echo "[OK] Core nativo compilado."
fi

cd "$SCRIPT_DIR"

if [ "$LOG_MODE" = true ]; then
    exec >&3
    exec "$PYTHON_BIN" "$SCRIPT_DIR/main.py" --log ${LOG_ARG:+"$LOG_ARG"}
fi

echo "[SUCCESS] Ambiente pronto. Iniciando Notohiis..."

if [ -f "$SCRIPT_DIR/ui/welcome_dev!.py" ]; then
    WELCOME_ATIVO=$("$PYTHON_BIN" -c "
import json, sys
try:
    print(json.load(open(sys.argv[1])).get('ui', {}).get('show_welcome', True))
except Exception:
    print(True)
" "$SCRIPT_DIR/ui/preferencias/preferecia.json" 2>/dev/null || echo True)
    if [ "$WELCOME_ATIVO" = "True" ]; then
        "$PYTHON_BIN" "$SCRIPT_DIR/ui/welcome_dev!.py" "$@" || echo "[AVISO] welcome_dev falhou, prosseguindo..."
    fi
fi

if [ -f "$SCRIPT_DIR/main.py" ]; then
    exec "$PYTHON_BIN" "$SCRIPT_DIR/main.py" "$@"
else
    echo "[ERRO] main.py não encontrado em $SCRIPT_DIR" >&2
    exit 1
fi
