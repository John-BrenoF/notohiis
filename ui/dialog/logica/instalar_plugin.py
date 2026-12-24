import importlib
import os

from tkinter import filedialog

from ui.dialog.componentes.escolha_opcoes import escolha_opcoes
from ui.dialog.componentes.painel_acoes import painel_acoes

_validar_origem = importlib.import_module("core.plugin-tool.validar_origem")
_instalar = importlib.import_module("core.plugin-tool.instalar")
_reabrir = importlib.import_module("core.plugin-tool.reabrir")

copiar_para_pasta = _instalar.copiar_para_pasta
reabrir_processo = _reabrir.reabrir_processo
validar_origem = _validar_origem.validar_origem

MENSAGEM_SUCESSO = "Para o plugin carregar é necessário reabrir o notohiis."


def _pasta_inicial():
    downloads = os.path.expanduser("~/Downloads")
    if os.path.isdir(downloads):
        return downloads
    return os.path.expanduser("~")


def escolher_tipo(pai):
    return escolha_opcoes(
        pai,
        "Instalar plugin",
        "Selecione o tipo do plugin que você baixou:",
        [
            ("Arquivo .py   ·   plugin de usuário", "py"),
            ("Pasta NTH-   ·   bloco NTH", "nth"),
        ],
    )


def selecionar_origem(tipo):
    if tipo == "py":
        caminho = filedialog.askopenfilename(
            title="Selecionar plugin .py",
            initialdir=_pasta_inicial(),
            filetypes=[("Plugin Python", "*.py"), ("Todos os arquivos", "*.*")],
        )
    else:
        caminho = filedialog.askdirectory(
            title="Selecionar pasta NTH-",
            initialdir=_pasta_inicial(),
            mustexist=True,
        )
    return caminho or ""


def reabrir_ou_erro(pai):
    if not reabrir_processo():
        painel_acoes(
            pai,
            "Falha ao reabrir",
            "Não foi possível reabrir o notohiis automaticamente.\n"
            "Reabra o notohiis manualmente para carregar o plugin.",
            [("Fechar", None)],
        )


def instalar_plugin(pai, pasta_plugins):
    try:
        tipo = escolher_tipo(pai)
        if not tipo:
            return None
        caminho = selecionar_origem(tipo)
        if not caminho:
            return None
        erro = validar_origem(caminho, tipo)
        if erro:
            painel_acoes(pai, "Falha na instalação", erro, [("Fechar", None)])
            return None
        try:
            destino = copiar_para_pasta(caminho, tipo, pasta_plugins)
        except OSError as falha:
            painel_acoes(
                pai,
                "Falha na instalação",
                f"Não foi possível copiar o plugin:\n{falha}",
                [("Fechar", None)],
            )
            return None
        painel_acoes(
            pai,
            "Instalação bem sucedida",
            MENSAGEM_SUCESSO,
            [
                ("Deixar para mais tarde", None),
                ("Reabrir", lambda: reabrir_ou_erro(pai)),
            ],
        )
        return destino
    finally:
        try:
            pai.grab_set()
        except Exception:
            pass
