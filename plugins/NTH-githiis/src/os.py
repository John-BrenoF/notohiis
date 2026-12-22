import os

from notohiis_core import FileManager
from tkinter import filedialog


def selecionar_destino(inicial=None):
    pasta = inicial or os.path.expanduser("~")
    caminho = FileManager.ask_system_directory(pasta)
    if caminho is None:
        caminho = filedialog.askdirectory(initialdir=pasta)
    return caminho or ""
