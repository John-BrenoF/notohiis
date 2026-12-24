import customtkinter as ctk

from ui.dialog.componentes.janela import nova_janela


def painel_acoes(pai, titulo, mensagem, acoes):
    janela = nova_janela(pai, titulo, 520, 250)

    rodape = ctk.CTkFrame(janela, fg_color="transparent")
    rodape.pack(side="bottom", fill="x", padx=26, pady=(0, 22))

    def fechar(acao):
        janela.destroy()
        if acao:
            acao()

    for rotulo, acao in reversed(acoes):
        primario = rotulo == "Reabrir"
        ctk.CTkButton(
            rodape,
            text=rotulo,
            command=lambda a=acao: fechar(a),
            width=178,
            height=38,
            corner_radius=8,
            fg_color="#61afef" if primario else "#1e202c",
            hover_color="#4d9fe0" if primario else "#2b2e3d",
            text_color="#0a0d14" if primario else "#e2e4ec",
            font=("Segoe UI", 13, "bold") if primario else ("Segoe UI", 13),
        ).pack(side="right", padx=(0, 10))

    ctk.CTkLabel(
        janela,
        text=titulo,
        font=("Segoe UI", 19, "bold"),
        text_color="#f5f6fa",
    ).pack(padx=26, pady=(30, 10), anchor="w")
    ctk.CTkLabel(
        janela,
        text=mensagem,
        font=("Segoe UI", 13),
        text_color="#a0a4b8",
        justify="left",
        anchor="w",
        wraplength=466,
    ).pack(padx=26, anchor="w")

    janela.protocol("WM_DELETE_WINDOW", janela.destroy)
    janela.bind("<Escape>", lambda evento: janela.destroy())
    janela.grab_set()
    janela.focus_force()
    pai.wait_window(janela)
