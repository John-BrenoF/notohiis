import re
import tkinter as tk
from datetime import datetime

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
        self.btn_sessao = None
        self.btn_erros = None
        self.btn_todos = None
        self.modo_visualizacao = "sessao"
        self.inicio_sessao = datetime.now()
        self.altura_atual = ALTURA_DO_PAINEL
        self._drag_y = 0
        self._drag_altura = ALTURA_DO_PAINEL
        self._after_id = None
        self._ultimo_estado = None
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

    def _selecionar_modo(self, modo):
        if self.modo_visualizacao == modo:
            return
        self.modo_visualizacao = modo
        self._atualizar_estilo_abas()
        self._ultimo_estado = None
        self.refresh()

    def _atualizar_estilo_abas(self):
        if not self.btn_sessao or not self.btn_erros or not self.btn_todos:
            return
        inativo_fg = "transparent"
        self.btn_sessao.configure(
            fg_color="#252836" if self.modo_visualizacao == "sessao" else inativo_fg,
            text_color=COR_BRANCO if self.modo_visualizacao == "sessao" else COR_DO_ROTULO,
        )
        self.btn_erros.configure(
            fg_color="#2d1519" if self.modo_visualizacao == "erros" else inativo_fg,
            text_color=COR_VERMELHO,
        )
        self.btn_todos.configure(
            fg_color="#252836" if self.modo_visualizacao == "todos" else inativo_fg,
            text_color=COR_AZUL if self.modo_visualizacao == "todos" else COR_DO_ROTULO,
        )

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

    def _extrair_data_hora(self, linha):
        match = re.match(r"^\s*(\d{4}-\d{2}-\d{2})\s*/\s*(\d{2}:\d{2}:\d{2})", linha)
        if not match:
            return None
        try:
            return datetime.strptime(f"{match.group(1)} {match.group(2)}", "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None

    def _logs_da_sessao(self, linhas):
        ultimo_marco_dt = None
        ultimo_marco_tipo = None
        for linha in linhas:
            dt = self._extrair_data_hora(linha)
            if dt is None:
                continue
            low = linha.lower()
            if "saiu" in low or "fechou" in low or "encerrou" in low:
                ultimo_marco_dt = dt
                ultimo_marco_tipo = "saida"
            elif "entrou" in low or "abriu" in low or "iniciou" in low:
                ultimo_marco_dt = dt
                ultimo_marco_tipo = "entrada"

        corte = self.inicio_sessao
        if ultimo_marco_dt is not None:
            if ultimo_marco_tipo == "entrada":
                corte = max(corte, ultimo_marco_dt)
            elif ultimo_marco_tipo == "saida":
                corte = max(corte, ultimo_marco_dt)

        filtradas = []
        for linha in linhas:
            dt = self._extrair_data_hora(linha)
            if dt is None or dt >= corte:
                filtradas.append(linha)
        return filtradas

    def _eh_erro(self, linha):
        minuscula = linha.lower()
        return (
            linha.lstrip().startswith("!")
            or "![falha" in minuscula
            or "[erro]" in minuscula
            or "[error]" in minuscula
            or "[falha]" in minuscula
            or "[crit]" in minuscula
        )

    def _formatar_e_inserir(self, textbox, linha):
        match = re.match(
            r"^\s*(\d{4}-\d{2}-\d{2}\s*/\s*\d{2}:\d{2}:\d{2})\s*\|\s*([+\-!])\[([^\]]+)\]\s*-\s*(\d+(?:\.\d+)?ms)\s*\[([^\]]+)\]\s*'([^']*)'(?:\s*<([^>]+)>)?(.*)$",
            linha,
        )
        if not match:
            cor = "vermelho" if self._eh_erro(linha) else "branco"
            textbox.insert("end", linha + "\n", cor)
            return

        hora, sinal, acao, duracao, nivel, alvo, hash_id, extra = match.groups()
        hora_limpa = re.sub(r"\s*/\s*", " ", hora).strip()
        nivel_low = nivel.strip().lower()

        if "erro" in nivel_low or "falha" in nivel_low or "error" in nivel_low or sinal == "!":
            cor_nivel = "vermelho"
            cor_sinal = "vermelho"
        elif "aviso" in nivel_low or "warn" in nivel_low:
            cor_nivel = "amarelo"
            cor_sinal = "amarelo"
        else:
            cor_nivel = "verde"
            cor_sinal = "verde" if sinal == "+" else "vermelho"

        textbox.insert("end", f"{hora_limpa:<19}", "azul")
        textbox.insert("end", "  ", "branco")
        textbox.insert("end", sinal, cor_sinal)
        textbox.insert("end", f" {acao:<16}", "branco")
        textbox.insert("end", f" {duracao:>6}", "amarelo")
        textbox.insert("end", f"  {nivel:<6}", cor_nivel)
        textbox.insert("end", f"  {alvo}", "verde")
        if hash_id:
            textbox.insert("end", f"  #{hash_id}", "azul")
        if extra and extra.strip():
            textbox.insert("end", f"  {extra.strip()}", "branco")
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
            self.frame, height=28, corner_radius=0, fg_color=COR_DO_CABECALHO
        )
        cabecalho.grid(row=1, column=0, sticky="ew")

        ctk.CTkLabel(
            cabecalho, text="LOG", font=("Consolas", 10), text_color=COR_DO_ROTULO
        ).pack(side="left", padx=(8, 10), pady=3)

        self.btn_sessao = ctk.CTkButton(
            cabecalho,
            text="Sessão (0)",
            command=lambda: self._selecionar_modo("sessao"),
            width=92,
            height=20,
            corner_radius=4,
            fg_color="#252836",
            hover_color="#2f3344",
            text_color=COR_BRANCO,
            font=("Consolas", 10),
        )
        self.btn_sessao.pack(side="left", padx=(0, 4), pady=3)

        self.btn_erros = ctk.CTkButton(
            cabecalho,
            text="Erros (0)",
            command=lambda: self._selecionar_modo("erros"),
            width=86,
            height=20,
            corner_radius=4,
            fg_color="transparent",
            hover_color="#2e1b21",
            text_color=COR_VERMELHO,
            font=("Consolas", 10),
        )
        self.btn_erros.pack(side="left", padx=(0, 4), pady=3)

        self.btn_todos = ctk.CTkButton(
            cabecalho,
            text="Todos períodos (0)",
            command=lambda: self._selecionar_modo("todos"),
            width=126,
            height=20,
            corner_radius=4,
            fg_color="transparent",
            hover_color="#222a36",
            text_color=COR_AZUL,
            font=("Consolas", 10),
        )
        self.btn_todos.pack(side="left", padx=0, pady=3)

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
        self._atualizar_estilo_abas()
        self._ultimo_estado = None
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
        self.btn_sessao = None
        self.btn_erros = None
        self.btn_todos = None
        self._ultimo_estado = None
        ActivityLog.record("saiu", "infor", 0.0, "menu de logs", "-")

    def refresh(self):
        if self.conteudo is None or not self.conteudo.winfo_exists():
            return
        linhas = ActivityLog.read()
        linhas_sessao = self._logs_da_sessao(linhas)
        linhas_erro = [l for l in linhas_sessao if self._eh_erro(l)]

        if self.btn_sessao is not None and self.btn_sessao.winfo_exists():
            self.btn_sessao.configure(text=f"Sessão ({len(linhas_sessao)})")
        if self.btn_erros is not None and self.btn_erros.winfo_exists():
            self.btn_erros.configure(text=f"Erros ({len(linhas_erro)})")
        if self.btn_todos is not None and self.btn_todos.winfo_exists():
            self.btn_todos.configure(text=f"Todos períodos ({len(linhas)})")

        if self.modo_visualizacao == "erros":
            exibir = linhas_erro
        elif self.modo_visualizacao == "todos":
            exibir = linhas
        else:
            exibir = linhas_sessao

        estado_atual = (self.modo_visualizacao, "\n".join(exibir))
        if estado_atual == self._ultimo_estado:
            return
        self._ultimo_estado = estado_atual

        textbox = self.conteudo._textbox
        self.conteudo.configure(state="normal")
        self.conteudo.delete("1.0", "end")
        for linha in exibir:
            self._formatar_e_inserir(textbox, linha)
        self.conteudo.configure(state="disabled")
        textbox.see("end")


def setup(ctx):
    ctx.external_plugins.append(ActivityLogPanel(ctx))