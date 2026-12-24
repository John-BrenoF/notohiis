import os


def _rust_compilado(caminho):
    for diretorio in (caminho, os.path.join(caminho, "target", "release")):
        if not os.path.isdir(diretorio):
            continue
        for nome in os.listdir(diretorio):
            if nome.endswith(".so") or nome.endswith(".pyd"):
                return True
    return False


def validar_pasta_nth(caminho):
    if not caminho or not os.path.isdir(caminho):
        return "Nenhuma pasta selecionada."
    nome = os.path.basename(os.path.normpath(caminho))
    if not nome.startswith("NTH-"):
        return "A pasta precisa começar com o prefixo NTH-."
    tem_python = os.path.isfile(os.path.join(caminho, "plugin.py"))
    tem_rust = os.path.isfile(os.path.join(caminho, "Cargo.toml"))
    if not tem_python and not tem_rust:
        return "A pasta precisa conter plugin.py ou Cargo.toml."
    if tem_rust and not tem_python and not _rust_compilado(caminho):
        return (
            "Plugin Rust sem extensão compilada.\n"
            "Rode cargo build --release na pasta antes de instalar."
        )
    return None
