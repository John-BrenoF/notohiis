import os
import shutil


def copiar_para_pasta(caminho, tipo, pasta_plugins):
    os.makedirs(pasta_plugins, exist_ok=True)
    if tipo == "py":
        destino = os.path.join(pasta_plugins, os.path.basename(caminho))
        shutil.copy2(caminho, destino)
        return destino
    nome = os.path.basename(os.path.normpath(caminho))
    destino = os.path.join(pasta_plugins, nome)
    if os.path.isdir(destino):
        shutil.rmtree(destino)
    shutil.copytree(
        caminho,
        destino,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git"),
    )
    return destino
