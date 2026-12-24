import customtkinter as ctk

from ui.dialog.componentes.janela import nova_janela


def escolha_opcoes(pai, titulo, subtitulo, opcoes):
    resultado = {"valor": None}
    janela = nova_janela(pai, titulo, 440, 286)

    def escolher(valor):
        resultado["valor"] = valor
        janela.destroy()

    ctk.CTkLabel(
        janela,
        text=titulo,
        font=("Segoe UI", 18, "bold"),
        text_color="#f5f6fa",
    ).pack(padx=26, pady=(26, 2), anchor="w")
    ctk.CTkLabel(
        janela,
        text=subtitulo,
        font=("Segoe UI", 12),
        text_color="#73778f",
    ).pack(padx=26, pady=(0, 16), anchor="w")

    for indice, (rotulo, valor) in enumerate(opcoes):
        ultimo = indice == len(opcoes) - 1
        ctk.CTkButton(
            janela,
            text=rotulo,
            command=lambda v=valor: escolher(v),
            height=46,
            corner_radius=8,
            fg_color="#1a1c26",
            hover_color="#252836",
            text_color="#e2e4ec",
            border_width=1,
            border_color="#2a2d3d",
            font=("Segoe UI", 13),
        ).pack(fill="x", padx=26, pady=(0, 16 if ultimo else 8))

    ctk.CTkButton(
        janela,
        text="Cancelar",
        command=lambda: escolher(None),
        height=36,
        corner_radius=8,
        fg_color="transparent",
        hover_color="#171820",
        text_color="#8e92a8",
        font=("Segoe UI", 12),
    ).pack(fill="x", padx=26)

    janela.protocol("WM_DELETE_WINDOW", lambda: escolher(None))
    janela.bind("<Escape>", lambda evento: escolher(None))
    janela.grab_set()
    janela.focus_force()
    pai.wait_window(janela)
    return resultado["valor"]
