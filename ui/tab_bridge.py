#______________[português]____________________
# Copyright (c) 2026 John-BrenoF
# Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
# sob os termos da licença LUMEJ v1.0. Veja o arquivo LICENSE no repositório.
#_____________[english]____________________
# Copyright (c) 2016-2026 John-BrenoF
# This program is free software: you can redistribute it and/or modify it
# under the terms of the LUMEJ v1.0 license. See the LICENSE file in the repository.

import importlib
import os
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
from notohiis_core import AppContext
from notohiis_core import BufferManager
from notohiis_core import SessionManager
from ui.shortcuts import ShortcutManager
from ui.zoom import ZoomManager

try:
    ICON_SYSTEM = importlib.import_module("ui.resolution-iconSystem")
except Exception:
    ICON_SYSTEM = None

try:
    from notohiis_core import TabManager
except ImportError:
    TabManager = None

class TabBridge:

    def __init__(self, ctx: AppContext, master):
        self.ctx = ctx
        self.master = master
        self.enabled = TabManager is not None
        self.tab_buttons = {}
        self.frame = None
        self.scroll_frame = None
        self.tab_canvas = None
        self.canvas_window = None
        self._sobre = False
        self._zoom_tamanho = ZoomManager.FONTE_BASE
        self._largura_aba = 110
        self._altura_aba = 22
        self._largura_fecha = 18
        self._fonte_aba_base = None
        self._fonte_aba_zoom = None

        if not self.enabled:
            return

        self.ctx.tab_manager = TabManager()
        self.ctx.tab_bridge = self
        self.smart_hide_enabled = getattr(self.ctx, "smart_tab_hiding", True)
        self.empty_state = getattr(self.ctx, "empty_state", None)
        self.hide_after_id = None
        self._init_ui()
        self._update_tab_visibility()
        self._restaurar_abas_projeto()
        if not self.ctx.tab_manager.get_tabs():
            self._show_empty_state()

    def _init_ui(self):
        self.frame = ctk.CTkFrame(
            self.master,
            fg_color=self.ctx.theme.get("sidebar", {}).get("bg", "#21252b"),
            corner_radius=0
        )
        self.frame.grid(row=0, column=1, sticky="ew")

        self.master.grid_rowconfigure(0, weight=0)
        self.master.grid_rowconfigure(1, weight=1)

        self.hover_anchor = ctk.CTkFrame(self.frame, fg_color="transparent", height=6)
        self.hover_anchor.pack(fill="x", side="top")
        self.hover_anchor.bind("<Enter>", lambda e: self._on_enter())

        self.tab_row = ctk.CTkFrame(self.frame, fg_color="transparent")
        self.tab_row.pack(fill="x", side="top")
        self.tab_row.bind("<Enter>", lambda e: self._on_enter())
        self.tab_row.bind("<Leave>", self._on_leave)

        tab_bg = self.ctx.theme.get("sidebar", {}).get("bg", "#21252b")

        self.tab_canvas = tk.Canvas(
            self.tab_row, bd=0, highlightthickness=0,
            bg=tab_bg, height=self._altura_aba + 4,
        )
        self.tab_canvas.pack(fill="x", side="left", padx=(6, 0), expand=True)

        self.scroll_frame = ctk.CTkFrame(self.tab_canvas, fg_color="transparent")
        self.canvas_window = self.tab_canvas.create_window(
            (0, 0), window=self.scroll_frame, anchor="nw",
        )
        self.tab_canvas.bind("<Configure>", self._ao_redimensionar_canvas)
        self.tab_canvas.bind("<MouseWheel>", self._ao_rolar_abas)
        self.tab_canvas.bind("<Button-4>", self._ao_rolar_abas)
        self.tab_canvas.bind("<Button-5>", self._ao_rolar_abas)

        self.new_tab_button = ctk.CTkButton(
            self.tab_row,
            text="+",
            width=22,
            height=22,
            fg_color=tab_bg,
            hover_color=tab_bg,
            text_color=self._lighten_color(self.ctx.theme.get("sidebar", {}).get("fg", "#d4d4d4"), 0.15),
            border_width=0,
            corner_radius=0,
            command=self.open_new_tab
        )
        self.new_tab_button.pack(side="right", padx=6, pady=2)
        self.new_tab_button.bind("<Enter>", lambda e: self._on_enter())

    def _lighten_color(self, hex_color: str, amount: float = 0.2) -> str:
        """Retorna uma versão mais clara de uma cor hexadecimal."""
        hex_color = hex_color.strip().lstrip("#")
        if len(hex_color) != 6:
            return hex_color
        try:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
        except ValueError:
            return f"#{hex_color}"

        r = min(255, int(r + (255 - r) * amount))
        g = min(255, int(g + (255 - g) * amount))
        b = min(255, int(b + (255 - b) * amount))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _on_enter(self, event=None):
        self._sobre = True
        if not self.smart_hide_enabled:
            return
        if self.hide_after_id:
            self.frame.after_cancel(self.hide_after_id)
            self.hide_after_id = None
        self._show_tab_contents()

    def _on_leave(self, event=None):
        self._sobre = False
        if not self.smart_hide_enabled:
            return
        if self.hide_after_id:
            self.frame.after_cancel(self.hide_after_id)
        self.hide_after_id = self.frame.after(250, self._hide_tab_contents)

    def _show_tab_contents(self):
        if not self.tab_row.winfo_ismapped():
            self.tab_row.pack(fill="x", side="top")
            self._ajustar_tab_canvas()
            self.garantir_aba_visivel()
        if self.hover_anchor.winfo_ismapped():
            self.hover_anchor.pack_forget()

    def _hide_tab_contents(self):
        if self.tab_row.winfo_ismapped():
            self.tab_row.pack_forget()
        if not self.hover_anchor.winfo_ismapped():
            self.hover_anchor.pack(fill="x", side="top")

    def _update_tab_visibility(self):
        if self.smart_hide_enabled:
            self._hide_tab_contents()
        else:
            self._show_tab_contents()

    def set_smart_hide(self, enabled: bool):
        self.smart_hide_enabled = enabled
        self.ctx.smart_tab_hiding = enabled
        self._update_tab_visibility()

    def _show_empty_state(self):
        self.ctx.current_file = None
        if self.ctx.editor:
            self.ctx.editor.set_text("")
            if self.ctx.editor.winfo_manager() == "grid":
                self.ctx.editor.grid_remove()
        if self.ctx.status_bar:
            self.ctx.status_bar.update_status(1, 0, "Nenhuma aba aberta")
        if self.empty_state is not None:
            self.empty_state.grid()

    def _hide_empty_state(self):
        if self.empty_state is not None and self.empty_state.winfo_manager() == "grid":
            self.empty_state.grid_remove()
        if self.ctx.editor and self.ctx.editor.winfo_manager() != "grid":
            self.ctx.editor.grid()

    def open_new_tab(self, path: str = None):
        if path:
            tab = self.ctx.tab_manager.open_file(path)
        else:
            tab = self.ctx.tab_manager.create_tab()
        self._hide_empty_state()
        self._render_tabs()
        self._load_tab(tab)
        self.salvar_abas_projeto()
        return tab

    def open_file(self, path: str):
        tab = self.ctx.tab_manager.open_file(path)
        self._hide_empty_state()
        self._render_tabs()
        self._load_tab(tab)
        self.salvar_abas_projeto()
        return tab

    def _restaurar_abas_projeto(self):
        if not SessionManager.get_ui_setting("remember_project_tabs", False):
            return
        raiz = self.ctx.project_root
        if not raiz:
            return
        self._restaurando = True
        try:
            for caminho in SessionManager.load_project_tabs(raiz):
                if os.path.isfile(caminho):
                    self.open_file(caminho)
        finally:
            self._restaurando = False

    def salvar_abas_projeto(self):
        if getattr(self, "_restaurando", False):
            return
        if not SessionManager.get_ui_setting("remember_project_tabs", False):
            return
        raiz = self.ctx.project_root
        if not raiz:
            return
        prefixo = os.path.join(raiz, "")
        caminhos = []
        for tab in self.ctx.tab_manager.get_tabs():
            if not tab.path:
                continue
            caminho = os.path.abspath(tab.path)
            if caminho.startswith(prefixo) and os.path.isfile(caminho):
                caminhos.append(caminho)
        SessionManager.save_project_tabs(raiz, caminhos)

    def select_tab(self, tab_id: int):
        tab = self.ctx.tab_manager.select_tab(tab_id)
        if not tab:
            return None
        self._load_tab(tab)
        self._render_tabs()
        return tab

    def close_tab(self, tab_id: int, force: bool = False) -> bool:
        manager = self.ctx.tab_manager
        tab = next((t for t in manager.get_tabs() if t.id == tab_id), None)
        if tab is None:
            return False

        if tab.is_dirty and not force:
            # O editor só reflete o conteúdo da aba ativa: sincroniza antes de decidir.
            if tab.id == manager.active_tab_id and self.ctx.editor:
                tab.content = self.ctx.editor.get_text()

            choice = self._confirm_unsaved(tab)
            if choice == "cancel":
                return False
            if choice == "save" and not self._save_tab(tab):
                return False

        closing_active = tab.id == manager.active_tab_id
        if not manager.close_tab(tab_id, force=True):
            return False

        self._render_tabs()
        if closing_active:
            if manager.get_tabs():
                self._load_tab(manager.get_active_tab())
            else:
                self._show_empty_state()
        self.salvar_abas_projeto()
        return True

    def _confirm_unsaved(self, tab) -> str:
        """Pergunta o que fazer com uma aba suja.

        Retorna "save", "discard" ou "cancel".
        """
        result = {"choice": "cancel"}

        dialog = ctk.CTkToplevel(self.master)
        dialog.title("Alterações não salvas")
        dialog.attributes("-topmost", True)
        ShortcutManager._center_window(dialog, 400, 175)

        ctk.CTkLabel(
            dialog,
            text=f'"{tab.display_name}" tem alterações não salvas.\n'
                 "Deseja salvá-las antes de fechar?",
            pady=20,
        ).pack()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=10)

        def choose(value):
            result["choice"] = value
            dialog.destroy()

        ctk.CTkButton(btn_frame, text="Salvar", width=110,
                      command=lambda: choose("save")).pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="Descartar", width=110,
                      fg_color="#a85252", hover_color="#8c4444",
                      command=lambda: choose("discard")).pack(side="left", padx=6)
        ctk.CTkButton(btn_frame, text="Cancelar", width=110, fg_color="gray",
                      command=lambda: choose("cancel")).pack(side="left", padx=6)

        dialog.protocol("WM_DELETE_WINDOW", lambda: choose("cancel"))
        dialog.bind("<Escape>", lambda e: choose("cancel"))
        dialog.grab_set()
        dialog.wait_window()
        return result["choice"]

    def _save_tab(self, tab) -> bool:
        """Persiste o conteúdo de uma aba (abrindo 'Salvar como' se não tiver caminho)."""
        manager = self.ctx.tab_manager

        if not tab.path:
            path = filedialog.asksaveasfilename(defaultextension=".txt", parent=self.master)
            if not path:
                return False
            manager.update_tab_path(tab.id, path)
            if tab.id == manager.active_tab_id:
                self.ctx.current_file = path

        if not BufferManager.save_file(tab.path, tab.content):
            return False

        if tab.id == manager.active_tab_id:
            manager.mark_active_saved()
            self.ctx.notify_save()
        if self.ctx.sidebar:
            self.ctx.sidebar.refresh_explorer()
        if self.ctx.status_bar:
            self.ctx.status_bar.update_status(1, 0, tab.path)
        self._render_tabs()
        self.salvar_abas_projeto()
        return True

    def save_active_tab(self) -> bool:
        active = self.ctx.tab_manager.get_active_tab()
        if not active:
            return False
        if active.path:
            if self.ctx.editor:
                active.content = self.ctx.editor.get_text()
            if self.ctx.tab_manager.save_active_tab():
                self.ctx.notify_save()
                if self.ctx.status_bar:
                    self.ctx.status_bar.update_status(1, 0, active.path)
                self.salvar_abas_projeto()
                return True
        return False

    def update_active_tab_content(self, content: str):
        if not self.ctx.tab_manager:
            return
        self.ctx.tab_manager.update_active_content(content)
        active = self.ctx.tab_manager.get_active_tab()
        if active:
            active.is_dirty = self.ctx.is_dirty

    def _load_tab(self, tab):
        if not self.ctx.editor or not tab:
            return
        content = tab.content
        self.ctx.current_file = tab.path or tab.title
        self.ctx.editor.set_text(content)
        if tab.is_dirty and tab.path:
            baseline = BufferManager.read_file(tab.path)
            self.ctx.edit_history.on_content_loaded(content, baseline=baseline)
        elif tab.is_dirty:
            self.ctx.edit_history.on_content_loaded(content, force_dirty=True)
        if self.ctx.status_bar:
            self.ctx.status_bar.update_status(1, 0, self.ctx.current_file)

    def next_tab(self):
        tabs = self.ctx.tab_manager.get_tabs()
        if not tabs or len(tabs) < 2: return
        current_id = self.ctx.tab_manager.active_tab_id
        idx = next((i for i, t in enumerate(tabs) if t.id == current_id), -1)
        if idx != -1:
            next_idx = (idx + 1) % len(tabs)
            self.select_tab(tabs[next_idx].id)

    def prev_tab(self):
        tabs = self.ctx.tab_manager.get_tabs()
        if not tabs or len(tabs) < 2: return
        current_id = self.ctx.tab_manager.active_tab_id
        idx = next((i for i, t in enumerate(tabs) if t.id == current_id), -1)
        if idx != -1:
            prev_idx = (idx - 1) % len(tabs)
            self.select_tab(tabs[prev_idx].id)

    def _ao_redimensionar_canvas(self, event):
        self._ajustar_tab_canvas(event.width, event.height)

    def _ajustar_tab_canvas(self, largura=None, altura=None):
        if self.tab_canvas is None:
            return
        if largura is None:
            largura = self.tab_canvas.winfo_width()
        if altura is None:
            altura = self.tab_canvas.winfo_height()
        self.scroll_frame.update_idletasks()
        conteudo = max(self.scroll_frame.winfo_reqwidth(), largura)
        self.tab_canvas.itemconfigure(self.canvas_window, width=conteudo)
        self.tab_canvas.configure(scrollregion=(0, 0, conteudo, altura))

    def _ao_rolar_abas(self, event):
        if event.num == 4 or getattr(event, "delta", 0) > 0:
            self.tab_canvas.xview_scroll(-3, "units")
        elif event.num == 5 or event.delta < 0:
            self.tab_canvas.xview_scroll(3, "units")
        return "break"

    def garantir_aba_visivel(self, tab_id: int = None) -> None:
        if self.tab_canvas is None or not self.tab_row.winfo_ismapped():
            return
        manager = getattr(self.ctx, "tab_manager", None)
        if manager is None:
            return
        if tab_id is None:
            tab_id = manager.active_tab_id
        entrada = self.tab_buttons.get(tab_id)
        if not entrada:
            return
        self.tab_canvas.update_idletasks()
        largura_canvas = self.tab_canvas.winfo_width()
        conteudo = max(self.scroll_frame.winfo_reqwidth(), largura_canvas)
        if conteudo <= largura_canvas:
            return
        aba = entrada[0]
        x = aba.winfo_rootx() - self.scroll_frame.winfo_rootx()
        largura_aba = aba.winfo_width()
        esquerda, direita = self.tab_canvas.xview()
        inicio, fim = esquerda * conteudo, direita * conteudo
        if x < inicio + 8:
            self.tab_canvas.xview_moveto(max(0.0, (x - 8) / conteudo))
        elif x + largura_aba > fim - 8:
            destino = (x + largura_aba + 8 - largura_canvas) / conteudo
            self.tab_canvas.xview_moveto(min(1.0, destino))
        self._encaixar_na_aba(conteudo, largura_canvas, x, largura_aba)

    def _encaixar_na_aba(self, conteudo, largura_canvas, x, largura_aba):
        if not self.tab_buttons:
            return
        inicio = self.tab_canvas.xview()[0] * conteudo
        limite = max(0.0, conteudo - largura_canvas)
        minimo = max(0.0, x + largura_aba + 8 - largura_canvas)
        maximo = min(x, limite)
        inicios = sorted(
            fr.winfo_rootx() - self.scroll_frame.winfo_rootx()
            for fr, _, _ in self.tab_buttons.values()
        )
        candidatos = [s for s in inicios if minimo - 0.5 <= s <= maximo + 0.5]
        if not candidatos:
            return
        melhor = min(candidatos, key=lambda s: abs(s - inicio))
        if abs(melhor - inicio) >= 1:
            self.tab_canvas.xview_moveto(melhor / conteudo)

    def _icone_aba(self, tab):
        if ICON_SYSTEM is None:
            return None
        try:
            nome = os.path.basename(tab.path) if tab.path else tab.display_name
            return ICON_SYSTEM.imagem_ctk(nome, max(14, self._altura_aba - 8))
        except Exception:
            return None

    def _fonte_atual(self):
        if self._fonte_aba_base is None:
            return None
        if self._zoom_tamanho == ZoomManager.FONTE_BASE:
            return self._fonte_aba_base
        if self._fonte_aba_zoom is None:
            familia, base = self._familia_e_base()
            tamanho = max(9, round(base * self._zoom_tamanho / ZoomManager.FONTE_BASE))
            self._fonte_aba_zoom = ctk.CTkFont(family=familia, size=tamanho)
        return self._fonte_aba_zoom

    def _familia_e_base(self):
        base = self._fonte_aba_base
        if isinstance(base, ctk.CTkFont):
            return base.cget("family"), base.cget("size") or 13
        if isinstance(base, (tuple, list)) and len(base) >= 2:
            return base[0], base[1]
        return "Roboto", 13

    def _mostrar_apos_zoom(self):
        if not self.smart_hide_enabled or self._sobre:
            return
        self._show_tab_contents()
        if self.hide_after_id:
            self.frame.after_cancel(self.hide_after_id)
        self.hide_after_id = self.frame.after(1500, self._hide_tab_contents)

    def aplicar_zoom(self, tamanho: int) -> None:
        if tamanho == self._zoom_tamanho:
            return
        razao = tamanho / ZoomManager.FONTE_BASE
        self._zoom_tamanho = int(tamanho)
        self._largura_aba = max(110, round(110 * razao))
        self._altura_aba = max(22, round(22 * razao))
        self._largura_fecha = max(18, round(18 * razao))
        self._fonte_aba_zoom = None
        if self.tab_canvas is None:
            return

        fonte = self._fonte_atual() or self.new_tab_button.cget("font")
        abas = {t.id: t for t in self.ctx.tab_manager.get_tabs()}
        for tab_id, (_, button, close_button) in self.tab_buttons.items():
            button.configure(
                width=self._largura_aba, height=self._altura_aba, font=fonte,
                image=self._icone_aba(abas[tab_id]) if tab_id in abas else None,
            )
            close_button.configure(
                width=self._largura_fecha, height=self._altura_aba, font=fonte,
            )
        self.tab_canvas.configure(height=self._altura_aba + 4)
        self.new_tab_button.configure(
            width=self._altura_aba, height=self._altura_aba, font=fonte,
        )

        self._mostrar_apos_zoom()
        self._ajustar_tab_canvas()
        self.garantir_aba_visivel()

    def _render_tabs(self):
        current_tabs = self.ctx.tab_manager.get_tabs()
        current_ids = {tab.id for tab in current_tabs}

        for tab_id in list(self.tab_buttons.keys()):
            if tab_id not in current_ids:
                tab_frame, _, _ = self.tab_buttons[tab_id]
                tab_frame.destroy()
                del self.tab_buttons[tab_id]

        tab_bg = self.ctx.theme.get("sidebar", {}).get("bg", "#21252b")
        if self.tab_canvas is not None:
            self.tab_canvas.configure(bg=tab_bg)
        active_fg = self._lighten_color(self.ctx.theme.get("sidebar", {}).get("fg", "#d4d4d4"), 0.4)
        inactive_fg = self._lighten_color(self.ctx.theme.get("sidebar", {}).get("fg", "#d4d4d4"), 0.1)
        close_color = self._lighten_color(self.ctx.theme.get("sidebar", {}).get("fg", "#d4d4d4"), 0.15)

        for tab in current_tabs:
            active = self.ctx.tab_manager.active_tab_id == tab.id

            if tab.id in self.tab_buttons:
                tab_frame, button, close_button = self.tab_buttons[tab.id]

                tab_frame.pack(side="left", padx=(0, 4), pady=2)

                button.configure(
                    text=tab.display_name,
                    text_color=active_fg if active else inactive_fg,
                    image=self._icone_aba(tab),
                )
            else:
                tab_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
                tab_frame.pack(side="left", padx=(0, 4), pady=2)

                button = ctk.CTkButton(
                    tab_frame,
                    text=tab.display_name,
                    image=self._icone_aba(tab),
                    compound="left",
                    width=self._largura_aba,
                    height=self._altura_aba,
                    corner_radius=0,
                    fg_color=tab_bg,
                    hover_color=tab_bg,
                    text_color=active_fg if active else inactive_fg,
                    border_width=0,
                    anchor="w",
                    command=lambda value=tab.id: self.select_tab(value)
                )
                button.pack(side="left")
                button.bind("<Enter>", lambda e: self._on_enter())
                if self._fonte_aba_base is None:
                    self._fonte_aba_base = button.cget("font")
                button.configure(font=self._fonte_atual())

                close_button = ctk.CTkButton(
                    tab_frame,
                    text="✕",
                    width=self._largura_fecha,
                    height=self._altura_aba,
                    corner_radius=0,
                    fg_color=tab_bg,
                    hover_color=tab_bg,
                    text_color=close_color,
                    border_width=0,
                    command=lambda value=tab.id: self.close_tab(value)
                )
                close_button.pack(side="left", padx=(1, 0))
                close_button.bind("<Enter>", lambda e: self._on_enter())
                close_button.configure(font=self._fonte_atual())

                self.tab_buttons[tab.id] = (tab_frame, button, close_button)

        self._ajustar_tab_canvas()
        self.garantir_aba_visivel()
