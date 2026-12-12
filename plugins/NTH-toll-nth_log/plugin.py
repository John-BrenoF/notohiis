import re
import tkinter as tk

import customtkinter as ctk

from notohiis_core import ActivityLog

LINHA_DO_PAINEL = 2
ALTURA_DO_PAINEL = 260
ALTURA_MINIMA = 80
INTERVALO_ATUALIZACAO_MS = 1000
COR_DO_PAINEL = "#0d0f12"
COR_DO_CABECALHO = "#161819"
COR_DO_ALCA = "#252830"
COR_DO_ROTULO = "#8a8f98"
COR_DO_TEXTO = "#f8f8f2"
COR_AZUL = "#4ea8de"
COR_VERDE = "#52b788"
COR_AMARELO = "#f9c74f"
COR_VERMELHO = "#f94144"
COR_BRANCO = "#ffffff"


class ActivityLogPanel:
    def __init__(self, ctx):
        self.ctx = ctx
        self.frame = None
        self.conteudo = None
        self.altura_atual = ALTURA_DO_PAINEL
        self._drag_y = 0
        self._drag_altura = ALTURA_DO_PAINEL
        self._after_id = None
        self._ultimo_texto = None
        self._bind_shortcut()

    def _bind_shortcut(self):
        window = getattr(self.ctx, "window", None)
        if window:
            window.bind_all("<Control-Alt-l>", self.toggle, add="+")
            window.bind_all("<Control-Alt-L>", self.toggle, add="+")

    def toggle(self, event=None):
        if self.frame is not None and self.frame.winfo_exists():
            self.hide()
        else:
            self.show()
        return "break"

    def _iniciar_redimensionamento(self, event):
        self._drag_y = event.y_root
        self._drag_altura = self.frame.winfo_height() if self.frame else self.altura_atual

    def _redimensionar(self, event):
        if self.frame is None or not self.frame.winfo_exists():
            return
        delta = self._drag_y - event.y_root
        nova_altura = max(ALTURA_MINIMA, self._drag_altura + delta)
        self.altura_atual = nova_altura
        self.frame.configure(height=nova_altura)

    def _configurar_tags(self):
        textbox = self.conteudo._textbox
        textbox.tag_config("azul", foreground=COR_AZUL)
        textbox.tag_config("verde", foreground=COR_VERDE)
        textbox.tag_config("amarelo", foreground=COR_AMARELO)
        textbox.tag_config("vermelho", foreground=COR_VERMELHO)
        textbox.tag_config("branco", foreground=COR_BRANCO)

    def _inserir_linha_colorida(self, textbox, linha):
        if "|" in linha:
            esq, dir_parte = linha.split("|", 1)
            textbox.insert("end", esq, "azul")
            textbox.insert("end", "|", "branco")
            resto = dir_parte
        else:
            resto = linha

        padrao = re.compile(
            r"(\s+|[+\-!]|\[[^\]]+\]|\d+(?:\.\d+)?ms|'[^']*'|<[^>]+>)"
        )
        partes = [p for p in padrao.split(resto) if p]

        for parte in partes:
            if parte.isspace():
                textbox.insert("end", parte, "branco")
            elif parte == "+":
                textbox.insert("end", parte, "verde")
            elif parte in ("-", "!"):
                textbox.insert("end", parte, "vermelho")
            elif parte.startswith("[") and parte.endswith("]"):
                low = parte.lower()
                if "erro" in low or "falha" in low or "error" in low:
                    textbox.insert("end", parte, "vermelho")
                elif "aviso" in low or "warn" in low:
                    textbox.insert("end", parte, "amarelo")
                elif "okay" in low or "ok" in low:
                    textbox.insert("end", parte, "verde")
                else:
                    textbox.insert("end", parte, "azul")
            elif re.fullmatch(r"\d+(?:\.\d+)?ms", parte):
                textbox.insert("end", parte, "amarelo")
            elif parte.startswith("'") and parte.endswith("'"):
                textbox.insert("end", parte, "verde")
            elif parte.startswith("<") and parte.endswith(">"):
                textbox.insert("end", parte, "azul")
            else:
                textbox.insert("end", parte, "branco")

        textbox.insert("end", "\n", "branco")

    def _agendar_atualizacao(self):
        self._cancelar_atualizacao()
        if self.frame is not None and self.frame.winfo_exists():
            self._after_id = self.frame.after(INTERVALO_ATUALIZACAO_MS, self._loop_atualizacao)

    def _cancelar_atualizacao(self):
        if self._after_id is not None and self.frame is not None:
            try:
                self.frame.after_cancel(self._after_id)
            except tk.TclError:
                pass
        self._after_id = None

    def _loop_atualizacao(self):
        self.refresh()
        self._agendar_atualizacao()

    def show(self):
        window = getattr(self.ctx, "window", None)
        if not window:
            return
        ActivityLog.record("exibiu", "infor", 0.0, "menu de logs", "+")

        self.frame = ctk.CTkFrame(
            window,
            height=self.altura_atual,
            corner_radius=0,
            fg_color=COR_DO_PAINEL,
        )
        self.frame.grid(row=LINHA_DO_PAINEL, column=1, sticky="nsew")
        self.frame.grid_propagate(False)
        self.frame.grid_columnconfigure(0, weight=1)
        self.frame.grid_rowconfigure(2, weight=1)

        alca = ctk.CTkFrame(
            self.frame,
            height=5,
            corner_radius=0,
            fg_color=COR_DO_ALCA,
            cursor="sb_v_double_arrow",
        )
        alca.grid(row=0, column=0, sticky="ew")
        alca.grid_propagate(False)
        alca.bind("<ButtonPress-1>", self._iniciar_redimensionamento)
        alca.bind("<B1-Motion>", self._redimensionar)

        cabecalho = ctk.CTkFrame(
            self.frame, height=26, corner_radius=0, fg_color=COR_DO_CABECALHO
        )
        cabecalho.grid(row=1, column=0, sticky="ew")
        ctk.CTkLabel(
            cabecalho, text="LOG", font=("Consolas", 10), text_color=COR_DO_ROTULO
        ).pack(side="left", padx=8, pady=3)
        ctk.CTkButton(
            cabecalho,
            text="Atualizar",
            command=self.refresh,
            width=88,
            height=18,
            corner_radius=6,
            fg_color="#1e1f28",
            hover_color="#2b2d3a",
            text_color="#d3d5df",
            font=("Segoe UI", 10),
        ).pack(side="right", padx=8, pady=3)

        self.conteudo = ctk.CTkTextbox(
            self.frame,
            font=("Consolas", 11),
            fg_color=COR_DO_PAINEL,
            text_color=COR_DO_TEXTO,
            corner_radius=0,
            activate_scrollbars=True,
        )
        self.conteudo.grid(row=2, column=0, sticky="nsew", padx=4, pady=(0, 4))
        self._configurar_tags()
        self._ultimo_texto = None
        self.refresh()
        self._agendar_atualizacao()

    def hide(self):
        self._cancelar_atualizacao()
        if self.frame is None:
            return
        try:
            self.frame.destroy()
        except tk.TclError:
            pass
        self.frame = None
        self.conteudo = None
        self._ultimo_texto = None
        ActivityLog.record("saiu", "infor", 0.0, "menu de logs", "-")

    def refresh(self):
        if self.conteudo is None or not self.conteudo.winfo_exists():
            return
        linhas = ActivityLog.read()
        texto_atual = "\n".join(linhas)
        if texto_atual == self._ultimo_texto:
            return
        self._ultimo_texto = texto_atual
        textbox = self.conteudo._textbox
        self.conteudo.configure(state="normal")
        self.conteudo.delete("1.0", "end")
        for linha in linhas:
            self._inserir_linha_colorida(textbox, linha)
        self.conteudo.configure(state="disabled")
        textbox.see("end")


def setup(ctx):
    ctx.external_plugins.append(ActivityLogPanel(ctx))