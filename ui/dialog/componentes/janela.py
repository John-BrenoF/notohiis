import customtkinter as ctk


def nova_janela(pai, titulo, largura, altura):
    janela = ctk.CTkToplevel(pai)
    janela.title(titulo)
    janela.transient(pai)
    janela.resizable(False, False)
    janela.configure(fg_color="#0f0f13")
    janela.attributes("-topmost", True)
    x = pai.winfo_rootx() + max(0, (pai.winfo_width() - largura) // 2)
    y = pai.winfo_rooty() + max(0, (pai.winfo_height() - altura) // 2)
    janela.geometry(f"{largura}x{altura}+{x}+{y}")
    return janela
