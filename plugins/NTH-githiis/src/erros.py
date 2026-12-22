from notohiis_core import ActivityLog
from tkinter import messagebox


def avisar(mensagem, parent=None):
    messagebox.showwarning("githiis", mensagem, parent=parent)


def falha(mensagem, parent=None):
    ActivityLog.record("falhou", "erro", 0.0, f"githiis: {mensagem}", "!")
    messagebox.showerror("githiis", mensagem, parent=parent)
