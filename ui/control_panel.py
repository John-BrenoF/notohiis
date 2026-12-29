#______________[português]____________________
# Copyright (c) 2026 John-BrenoF
# Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
# sob os termos da licença LUMEJ v1.0. Veja o arquivo LICENSE no repositório.
#_____________[english]____________________
# Copyright (c) 2016-2026 John-BrenoF
# This program is free software: you can redistribute it and/or modify it
# under the terms of the LUMEJ v1.0 license. See the LICENSE file in the repository.

import customtkinter as ctk
import os
import json
import tkinter as tk
import time
import subprocess
import sys
from typing import Optional
from notohiis_core import AppContext
from notohiis_core import BufferManager
from notohiis_core import SessionManager
from core.plugin_registry import ORIGEM_BLOCO, ORIGEM_CORE, ORIGEM_USUARIO, PASTA_USUARIO
from infor_app.reader import get_infor
from ui.dialog.logica.instalar_plugin import instalar_plugin

try:
    from notohiis_core import ThemeManager
except (ImportError, AttributeError):
    ThemeManager = None

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECOES_DE_PLUGIN = (
    (ORIGEM_CORE, "Core", "#61afef"),
    (ORIGEM_USUARIO, "Usuário", "#98c379"),
    (ORIGEM_BLOCO, "Blocos NTH", "#c678dd"),
)

ROTULO_DE_ORIGEM = {
    ORIGEM_CORE: "core",
    ORIGEM_USUARIO: ".py",
    ORIGEM_BLOCO: "NTH",
}

class ControlPanel(ctk.CTkToplevel):

    def __init__(self, master):
        super().__init__(master)
        self.title("Notohiis Control Panel")
        self.minsize(640, 480)
        self.attributes("-topmost", True)
        self.grab_set()

        self.ctx = AppContext()
        if ThemeManager:
            self.theme_options = ThemeManager.get_theme_display_list() or ["editor"]
        else:
            self.theme_options = ["Padrão (Sistema)"]

        self.selected_theme = self.ctx.selected_theme or self.theme_options[0]
        self._center_window(860, 620)

        self.configure(fg_color="#0f0f13")
        self.resizable(True, True)

        self._version_clicks = []

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.sidebar = ctk.CTkFrame(
            self,
            fg_color="#0a0a0d",
            corner_radius=0,
            width=192,
            border_width=0,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(10, weight=1)

        ctk.CTkFrame(self, fg_color="#1c1d24", width=1, corner_radius=0).grid(
            row=0, column=0, sticky="nse"
        )

        ctk.CTkLabel(
            self.sidebar,
            text="NOTOHIIS",
            font=("Segoe UI", 12, "bold"),
            text_color="#e2e4ec",
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(24, 18))

        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._pages: dict[str, ctk.CTkFrame] = {}
        self._active_page = tk.StringVar(value="appearance")

        nav_items = [
            ("appearance", "Aparência"),
            ("plugins", "Plugins"),
            ("about", "Sobre"),
        ]
        for idx, (key, label) in enumerate(nav_items, start=1):
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                font=("Segoe UI", 13),
                fg_color="transparent",
                hover_color="#171820",
                text_color="#8e92a8",
                corner_radius=8,
                height=38,
                command=lambda k=key: self._switch_page(k),
            )
            btn.grid(row=idx, column=0, sticky="ew", padx=12, pady=2)
            self._nav_buttons[key] = btn

        self.content_area = ctk.CTkFrame(self, fg_color="#0f0f13", corner_radius=0)
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        self._build_appearance_page()
        self._build_plugins_page()
        self._build_about_page()

        footer = ctk.CTkFrame(self, fg_color="#0a0a0d", corner_radius=0, height=34)
        footer.grid(row=1, column=0, columnspan=2, sticky="ew")
        footer.grid_columnconfigure(0, weight=1)
        footer.grid_propagate(False)
        ctk.CTkFrame(footer, fg_color="#1c1d24", height=1, corner_radius=0).pack(
            fill="x", side="top"
        )
        ctk.CTkLabel(
            footer,
            text="ESC  fechar   •   Ctrl+S  aplicar tema",
            font=("Segoe UI", 10),
            text_color="#5c5f77",
        ).pack(expand=True)

        self._switch_page("appearance")

        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Control-s>", lambda e: self._apply_theme())
        self.bind("<Configure>", self._on_window_resize)

    def _on_window_resize(self, event):
        if event.widget is not self:
            return
        width = event.width
        if width < 760:
            self.sidebar.configure(width=156)
            pad_x = 20
        else:
            self.sidebar.configure(width=196)
            pad_x = 32
        for frame in self._pages.values():
            if frame.winfo_manager() == "grid":
                frame.grid_configure(padx=pad_x, pady=24)

    def _switch_page(self, key: str):
        pad_x = 20 if self.winfo_width() < 760 else 32
        for k, frame in self._pages.items():
            frame.grid_remove()
        self._pages[key].grid(row=0, column=0, sticky="nsew", padx=pad_x, pady=24)

        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(
                    fg_color="#1c1e29",
                    text_color="#ffffff",
                    font=("Segoe UI", 13, "bold"),
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color="#8e92a8",
                    font=("Segoe UI", 13),
                )
        self._active_page.set(key)

    def _build_appearance_page(self):
        page = ctk.CTkFrame(self.content_area, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(5, weight=1)
        self._pages["appearance"] = page

        ctk.CTkLabel(
            page,
            text="Aparência",
            font=("Segoe UI", 24, "bold"),
            text_color="#f5f6fa",
        ).grid(row=0, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(
            page,
            text="Tema, comportamento da interface e visualização.",
            font=("Segoe UI", 12),
            text_color="#73778f",
        ).grid(row=1, column=0, sticky="w", pady=(0, 18))

        selector_row = ctk.CTkFrame(page, fg_color="transparent")
        selector_row.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        selector_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            selector_row,
            text="Tema ativo",
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
        ).grid(row=0, column=0, sticky="w", padx=(0, 16))

        self.theme_menu = ctk.CTkOptionMenu(
            selector_row,
            values=self.theme_options,
            command=self._on_theme_selected,
            height=36,
            corner_radius=8,
            fg_color="#1a1c26",
            button_color="#252836",
            button_hover_color="#323648",
            text_color="#f5f6fa",
            dropdown_fg_color="#1a1c26",
            dropdown_hover_color="#252836",
            dropdown_text_color="#e2e4ec",
            font=("Segoe UI", 12),
        )
        self.theme_menu.grid(row=0, column=1, sticky="ew")
        self.theme_menu.set(self.selected_theme)

        ctk.CTkFrame(page, fg_color="#1f212c", height=1, corner_radius=0).grid(
            row=3, column=0, sticky="ew", pady=(0, 14)
        )

        self.smart_hide_var = tk.BooleanVar(
            value=SessionManager.get_ui_setting("smart_tab_hiding", True)
        )
        settings_row = ctk.CTkFrame(page, fg_color="transparent")
        settings_row.grid(row=4, column=0, sticky="ew", pady=(0, 16))
        settings_row.grid_columnconfigure(0, weight=1)

        self.smart_hide_checkbox = ctk.CTkCheckBox(
            settings_row,
            text="Ocultamento inteligente de abas",
            variable=self.smart_hide_var,
            onvalue=True,
            offvalue=False,
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
            fg_color="#61afef",
            hover_color="#4d9fe0",
            checkmark_color="#0a0a0d",
            border_color="#3b3f54",
            corner_radius=6,
            command=self._on_smart_hide_changed,
        )
        self.smart_hide_checkbox.grid(row=0, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(
            settings_row,
            text="Mostrar a barra de abas apenas ao passar o mouse.",
            font=("Segoe UI", 11),
            text_color="#73778f",
        ).grid(row=1, column=0, sticky="w", padx=30, pady=(0, 14))

        self.tree_navigation_var = tk.BooleanVar(
            value=bool(SessionManager.get_ui_setting("sidebar_tree_navigation", False))
        )
        self.tree_navigation_checkbox = ctk.CTkCheckBox(
            settings_row,
            text="Navegação em árvore na sidebar",
            variable=self.tree_navigation_var,
            onvalue=True,
            offvalue=False,
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
            fg_color="#61afef",
            hover_color="#4d9fe0",
            checkmark_color="#0a0a0d",
            border_color="#3b3f54",
            corner_radius=6,
            command=self._on_tree_navigation_changed,
        )
        self.tree_navigation_checkbox.grid(row=2, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(
            settings_row,
            text="Pastas se expandem e recolhem no mesmo nível, sem trocar de diretório.",
            font=("Segoe UI", 11),
            text_color="#73778f",
        ).grid(row=3, column=0, sticky="w", padx=30)

        self.welcome_var = tk.BooleanVar(
            value=bool(SessionManager.get_ui_setting("show_welcome", True))
        )
        self.welcome_checkbox = ctk.CTkCheckBox(
            settings_row,
            text="Tela de boas-vindas na inicialização",
            variable=self.welcome_var,
            onvalue=True,
            offvalue=False,
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
            fg_color="#61afef",
            hover_color="#4d9fe0",
            checkmark_color="#0a0a0d",
            border_color="#3b3f54",
            corner_radius=6,
            command=self._on_welcome_changed,
        )
        self.welcome_checkbox.grid(row=4, column=0, sticky="w", pady=(14, 2))
        ctk.CTkLabel(
            settings_row,
            text="Desativada, o Notohiis inicia direto, sem a tela de boas-vindas.",
            font=("Segoe UI", 11),
            text_color="#73778f",
        ).grid(row=5, column=0, sticky="w", padx=30)

        self.remember_tabs_var = tk.BooleanVar(
            value=bool(SessionManager.get_ui_setting("remember_project_tabs", False))
        )
        self.remember_tabs_checkbox = ctk.CTkCheckBox(
            settings_row,
            text="Lembrar abas abertas no projeto",
            variable=self.remember_tabs_var,
            onvalue=True,
            offvalue=False,
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
            fg_color="#61afef",
            hover_color="#4d9fe0",
            checkmark_color="#0a0a0d",
            border_color="#3b3f54",
            corner_radius=6,
            command=self._on_remember_tabs_changed,
        )
        self.remember_tabs_checkbox.grid(row=6, column=0, sticky="w", pady=(14, 2))
        ctk.CTkLabel(
            settings_row,
            text="Reabre as abas do projeto atual na próxima sessão, sem misturar com outros projetos.",
            font=("Segoe UI", 11),
            text_color="#73778f",
        ).grid(row=7, column=0, sticky="w", padx=30)

        preview_section = ctk.CTkFrame(page, fg_color="transparent")
        preview_section.grid(row=5, column=0, sticky="nsew", pady=(8, 0))
        preview_section.grid_columnconfigure(0, weight=1)
        preview_section.grid_rowconfigure(2, weight=1)

        ctk.CTkFrame(preview_section, fg_color="#1f212c", height=1, corner_radius=0).grid(
            row=0, column=0, sticky="ew", pady=(0, 14)
        )

        top_bar = ctk.CTkFrame(preview_section, fg_color="transparent")
        top_bar.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        top_bar.grid_columnconfigure(0, weight=1)

        self.preview_title = ctk.CTkLabel(
            top_bar,
            text="Visualização do Tema",
            font=("Segoe UI", 13, "bold"),
            text_color="#e2e4ec",
        )
        self.preview_title.grid(row=0, column=0, sticky="w")

        btn_row = ctk.CTkFrame(top_bar, fg_color="transparent")
        btn_row.grid(row=0, column=1)

        self.preview_button = ctk.CTkButton(
            btn_row,
            text="Aplicar",
            command=self._apply_theme,
            width=102,
            height=32,
            corner_radius=8,
            fg_color="#61afef",
            hover_color="#4d9fe0",
            text_color="#0a0d14",
            font=("Segoe UI", 12, "bold"),
        )
        self.preview_button.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="Editar JSON",
            command=self._open_current_theme,
            width=104,
            height=32,
            corner_radius=8,
            fg_color="#1e202c",
            hover_color="#2b2e3d",
            text_color="#e2e4ec",
            font=("Segoe UI", 12),
        ).pack(side="left")

        swatch_row = ctk.CTkFrame(preview_section, fg_color="transparent")
        swatch_row.grid(row=2, column=0, sticky="nsew")
        swatch_row.grid_columnconfigure((0, 1, 2), weight=1, uniform="swatches")
        swatch_row.grid_rowconfigure(0, weight=1)

        self.bg_swatch = self._build_swatch(swatch_row, "Fundo", col=0)
        self.text_swatch = self._build_swatch(swatch_row, "Texto", col=1)
        self.accent_swatch = self._build_swatch(swatch_row, "Destaque", col=2)

        self._render_theme_preview(self.selected_theme)

    def _build_plugins_page(self):
        page = ctk.CTkFrame(self.content_area, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self._pages["plugins"] = page

        cabecalho = ctk.CTkFrame(page, fg_color="transparent")
        cabecalho.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        cabecalho.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cabecalho,
            text="Plugins",
            font=("Segoe UI", 24, "bold"),
            text_color="#f5f6fa",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            cabecalho,
            text="Instalar plugin",
            command=self._abrir_instalador,
            width=158,
            height=38,
            corner_radius=8,
            fg_color="#61afef",
            hover_color="#4d9fe0",
            text_color="#0a0d14",
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=1, sticky="e")

        self.scroll_plugins = ctk.CTkScrollableFrame(
            page,
            fg_color="transparent",
            corner_radius=0,
            border_width=0,
            scrollbar_button_color="#252836",
            scrollbar_button_hover_color="#3b4054",
        )
        self.scroll_plugins.grid(row=1, column=0, sticky="nsew")
        self.scroll_plugins.grid_columnconfigure(0, weight=1)

        self._render_plugins()

    def _build_about_page(self):
        page = ctk.CTkFrame(self.content_area, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        self._pages["about"] = page

        ctk.CTkLabel(
            page,
            text="Notohiis",
            font=("Segoe UI", 28, "bold"),
            text_color="#f5f6fa",
        ).grid(row=0, column=0, sticky="w", pady=(0, 2))
        ctk.CTkLabel(
            page,
            text="Editor de texto extensível com suporte a temas e plugins.",
            font=("Segoe UI", 12),
            text_color="#73778f",
        ).grid(row=1, column=0, sticky="w", pady=(0, 20))

        ctk.CTkFrame(page, fg_color="#1f212c", height=1, corner_radius=0).grid(
            row=2, column=0, sticky="ew", pady=(0, 8)
        )

        info_list = ctk.CTkFrame(page, fg_color="transparent")
        info_list.grid(row=3, column=0, sticky="ew")
        info_list.grid_columnconfigure(1, weight=1)

        rows = [
            ("Versão", f"{get_infor('version')} ({get_infor('version_code')})"),
            ("Licença", get_infor('license').upper()),
            ("Feito por", "John Breno F"),
            ("UI Lib", "CustomTkinter"),
        ]
        for i, (k, v) in enumerate(rows):
            lbl_key = ctk.CTkLabel(
                info_list,
                text=k,
                font=("Segoe UI", 12, "bold"),
                text_color="#73778f",
            )
            lbl_key.grid(row=i, column=0, sticky="w", padx=(0, 24), pady=12)

            lbl_val = ctk.CTkLabel(
                info_list,
                text=v,
                font=("Segoe UI", 12),
                text_color="#e2e4ec",
            )
            lbl_val.grid(row=i, column=1, sticky="w", pady=12)

            if k == "Versão":
                lbl_val.bind("<Button-1>", self._on_version_click)
                lbl_val.configure(cursor="hand2")

            ctk.CTkFrame(info_list, fg_color="#191b24", height=1, corner_radius=0).grid(
                row=i, column=0, columnspan=2, sticky="sew"
            )

    def _on_version_click(self, event):
        current_time = time.time()
        self._version_clicks = [t for t in self._version_clicks if current_time - t <= 1.0]
        self._version_clicks.append(current_time)

        if len(self._version_clicks) >= 3:
            self._version_clicks.clear()
            self._launch_music_player()

    def _launch_music_player(self):
        player_script = os.path.join(_REPO_ROOT, "infor_app", "egg_player", "player_music_version.py")
        if os.path.exists(player_script):
            subprocess.Popen([sys.executable, player_script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def _build_swatch(self, master, label_text: str, col: int):
        container = ctk.CTkFrame(master, fg_color="transparent")
        container.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 8, 8 if col < 2 else 0))

        ctk.CTkLabel(
            container,
            text=label_text,
            font=("Segoe UI", 11, "bold"),
            text_color="#8e92a8",
        ).pack(anchor="w", pady=(0, 6))

        box = ctk.CTkFrame(
            container,
            fg_color="#232533",
            corner_radius=10,
            height=72,
            border_width=1,
            border_color="#2a2d3d",
        )
        box.pack(fill="both", expand=True)
        box.pack_propagate(False)
        return box

    def _center_window(self, width: int, height: int):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - width) // 2
        y = (sh - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _open_config(self, path: str):
        if path and os.path.exists(path):
            content = BufferManager.read_file(path)
            self.ctx.current_file = path
            self.ctx.is_dirty = False
            if self.ctx.editor:
                self.ctx.editor.set_text(content)
            if self.ctx.status_bar:
                self.ctx.status_bar.update_status(1, 0, os.path.basename(path))
            self.destroy()

    def _get_theme_path(self, theme_name: str) -> Optional[str]:
        if ThemeManager:
            return ThemeManager.resolve_theme_path(theme_name)
        return None

    def _on_theme_selected(self, value: str):
        self.selected_theme = value
        self._render_theme_preview(value)

    def _render_theme_preview(self, theme_name: str):
        if ThemeManager:
            theme = ThemeManager.load_theme(theme_name)
            editor = theme.get("editor", {})
            syntax = theme.get("syntax", {})
        else:
            editor, syntax = {}, {}

        self.bg_swatch.configure(fg_color=editor.get("bg", "#1e1e1e"))
        self.text_swatch.configure(fg_color=editor.get("fg", "#abb2bf"))
        self.accent_swatch.configure(fg_color=syntax.get("keyword", "#61afef"))
        self.preview_title.configure(
            text=f"Tema: {theme_name}",
            text_color="#f5f6fa",
        )

    def _apply_theme(self):
        if self.ctx.window:
            self.ctx.window.apply_theme(self.selected_theme)
            self._render_theme_preview(self.selected_theme)

    def _on_smart_hide_changed(self):
        enabled = self.smart_hide_var.get()
        SessionManager.set_ui_setting("smart_tab_hiding", enabled)
        self.ctx.smart_tab_hiding = enabled
        if hasattr(self.ctx, "tab_bridge") and self.ctx.tab_bridge:
            self.ctx.tab_bridge.set_smart_hide(enabled)

    def _on_tree_navigation_changed(self):
        enabled = self.tree_navigation_var.get()
        SessionManager.set_ui_setting("sidebar_tree_navigation", enabled)
        self.ctx.sidebar_tree_navigation = enabled
        if self.ctx.sidebar:
            self.ctx.sidebar.refresh_explorer()

    def _on_welcome_changed(self):
        SessionManager.set_ui_setting("show_welcome", bool(self.welcome_var.get()))

    def _on_remember_tabs_changed(self):
        ativo = bool(self.remember_tabs_var.get())
        SessionManager.set_ui_setting("remember_project_tabs", ativo)
        if ativo and getattr(self.ctx, "tab_bridge", None):
            self.ctx.tab_bridge.salvar_abas_projeto()

    def _open_current_theme(self):
        self._open_config(self._get_theme_path(self.selected_theme))

    def _abrir_instalador(self):
        instalar_plugin(self, os.path.join(_REPO_ROOT, PASTA_USUARIO))

    def _render_plugins(self):
        entradas = self.ctx.plugin_registry.listar()

        if not entradas:
            ctk.CTkLabel(
                self.scroll_plugins,
                text="Nenhum plugin detectado.",
                font=("Segoe UI", 12),
                text_color="#5c5f77",
            ).pack(pady=36)
            return

        for origem, titulo, cor in SECOES_DE_PLUGIN:
            itens = [entrada for entrada in entradas if entrada.origem == origem]
            if not itens:
                continue
            self._render_plugin_section(titulo, cor)
            for entrada in itens:
                self._render_plugin_row(entrada, cor)

    def _render_plugin_section(self, titulo: str, cor: str):
        section = ctk.CTkFrame(self.scroll_plugins, fg_color="transparent")
        section.pack(fill="x", padx=2, pady=(16, 6))
        section.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            section,
            text=titulo.upper(),
            font=("Segoe UI", 10, "bold"),
            text_color=cor,
        ).grid(row=0, column=0, sticky="w", padx=(0, 10))

        ctk.CTkFrame(section, fg_color="#1f212c", height=1, corner_radius=0).grid(
            row=0, column=1, sticky="ew"
        )

    def _render_plugin_row(self, entrada, cor: str):
        row = ctk.CTkFrame(self.scroll_plugins, fg_color="transparent", height=46)
        row.pack(fill="x", padx=2, pady=0)
        row.pack_propagate(False)

        ctk.CTkLabel(
            row,
            text=entrada.nome,
            font=("Segoe UI", 13),
            text_color="#e2e4ec",
        ).pack(side="left", padx=(4, 10))

        if entrada.pode_alterar:
            self._build_plugin_switch(row, entrada).pack(side="right", padx=(12, 4))

        ctk.CTkLabel(
            row,
            text=ROTULO_DE_ORIGEM[entrada.origem],
            font=("Segoe UI", 10, "bold"),
            text_color="#5c5f77",
        ).pack(side="right", padx=(8, 0))

        ctk.CTkFrame(self.scroll_plugins, fg_color="#191b24", height=1, corner_radius=0).pack(
            fill="x", padx=2
        )

    def _build_plugin_switch(self, master, entrada):
        variavel = tk.BooleanVar(value=entrada.habilitado)

        return ctk.CTkSwitch(
            master,
            text="",
            variable=variavel,
            onvalue=True,
            offvalue=False,
            width=46,
            switch_width=40,
            switch_height=20,
            fg_color="#2a2d3d",
            progress_color="#98c379",
            button_color="#e2e4ec",
            button_hover_color="#ffffff",
            command=lambda: self._on_plugin_toggled(entrada, variavel),
        )

    def _on_plugin_toggled(self, entrada, variavel):
        registrado = self.ctx.plugin_registry.definir_ativacao(
            entrada.origem, entrada.nome, bool(variavel.get())
        )
        if not registrado:
            variavel.set(
                self.ctx.plugin_registry.ativado(entrada.origem, entrada.nome)
            )