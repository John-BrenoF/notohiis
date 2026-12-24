import os


def validar_arquivo_py(caminho):
    if not caminho or not os.path.isfile(caminho):
        return "Nenhum arquivo selecionado."
    if not caminho.lower().endswith(".py"):
        return "Selecione um arquivo com extensão .py."
    if os.path.basename(caminho) == "__init__.py":
        return "O arquivo __init__.py não pode ser instalado como plugin."
    try:
        with open(caminho, encoding="utf-8-sig") as arquivo:
            conteudo = arquivo.read()
    except UnicodeDecodeError:
        return "O arquivo não está em UTF-8."
    except OSError:
        return "Não foi possível ler o arquivo selecionado."
    try:
        compile(conteudo, caminho, "exec")
    except SyntaxError as erro:
        return f"O arquivo não é um Python válido:\nlinha {erro.lineno}: {erro.msg}"
    return None
