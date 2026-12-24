import importlib

_validar_arquivo = importlib.import_module("core.plugin-tool.validar_arquivo")
_validar_pasta = importlib.import_module("core.plugin-tool.validar_pasta")


def validar_origem(caminho, tipo):
    if tipo == "py":
        return _validar_arquivo.validar_arquivo_py(caminho)
    return _validar_pasta.validar_pasta_nth(caminho)
