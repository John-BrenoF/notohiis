#______________[português]____________________
# Copyright (c) 2026 John-BrenoF
# Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
# sob os termos da licença LUMEJ v1.0. Veja o arquivo LICENSE no repositório.
#_____________[english]____________________
# Copyright (c) 2016-2026 John-BrenoF
# This program is free software: you can redistribute it and/or modify it
# under the terms of the LUMEJ v1.0 license. See the LICENSE file in the repository.

import os
import customtkinter as ctk
from ui.editor_area import EditorArea
from ui.empty_state import EmptyStateView
from ui.sidebar import Sidebar
from ui.status_bar import StatusBar
from ui.shortcuts import ShortcutManager
from ui.search_bar import SearchBar
from ui.substiuss import ReplaceBar
from ui.zoom import ZoomManager
from notohiis_core import AppContext
from notohiis_core import SessionManager

# Imports opcionais
try:
    from ui.tab_bridge import TabBridge
except ImportError:
    TabBridge = None

try:
    from notohiis_core import ThemeManager
except (ImportError, AttributeError):
    ThemeManager = None


class MainWindow(ctk.CTk):
    """Janela principal do editor Notohiis."""

    def __init__(self, nova_sessao: bool = False):
        super().__init__()

        self.title("Notohiis")
        self.geometry("1100x700")

        # Configuração de Grid:
        #   Coluna 0: Sidebar
        #   Coluna 1: Editor/Content
        #   Linha 0: Tab Bar
        #   Linha 1: Editor
        #   Linha 2: Status Bar
        #   Linha 3: Search/Replace Bar
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=0)

        # Inicialização do Contexto
        self.ctx = AppContext()
        self.ctx.set_window(self)
        self.load_theme(SessionManager.load_theme_pref())
        self.ctx.project_root = None if nova_sessao else SessionManager.load_session()
        self.ctx.smart_tab_hiding = SessionManager.get_ui_setting("smart_tab_hiding", True)
        self.ctx.sidebar_tree_navigation = bool(SessionManager.get_ui_setting("sidebar_tree_navigation", False))
        self.ctx.current_file = "Novo Arquivo"

        # Sidebar
        sidebar_width = int(SessionManager.get_ui_setting("sidebar_width", 250) or 250)
        self.sidebar = Sidebar(self, width=sidebar_width, corner_radius=0)
        self.ctx.set_sidebar(self.sidebar)

        # Editor Area
        self.editor = EditorArea(self)
        self.editor.grid(row=1, column=1, sticky="nsew")
        self.ctx.set_editor(self.editor)

        self.empty_state = EmptyStateView(self)
        self.empty_state.grid(row=1, column=1, sticky="nsew")
        self.empty_state.grid_remove()
        self.ctx.empty_state = self.empty_state

        # Status Bar
        self.status_bar = StatusBar(self)
        self.status_bar.grid(row=2, column=1, sticky="ew")
        self.ctx.set_status_bar(self.status_bar)

        # Search Bar e Replace Bar (instanciados, ocultos por padrão)
        self.search_bar = SearchBar(self)
        self.ctx.search_bar = self.search_bar

        self.replace_bar = ReplaceBar(self)
        self.ctx.replace_bar = self.replace_bar

        # Tab Bridge (opcional)
        self.tab_bridge = TabBridge(self.ctx, self) if TabBridge else None

        # Atalhos
        ShortcutManager.setup_shortcuts(self)

        ZoomManager.restaurar_sessao()

        # Restaura estado da sessão
        if self.ctx.project_root:
            self.sidebar.refresh_explorer()
            self.status_bar.update_status(1, 0, f"Projeto: {self.ctx.project_root}")

    # ── Tema ─────────────────────────────────────────────────────────────

    def load_theme(self, theme_name: str = None):
        """Carrega e aplica um tema."""
        if ThemeManager:
            try:
                theme = ThemeManager.load_theme(theme_name)
                name = theme_name or ThemeManager.get_theme_name(theme_name)
            except Exception:
                theme, name = {}, "default"
        else:
            theme, name = {}, "default"

        self.ctx.set_theme(theme, name)
        self.configure(fg_color=self.ctx.theme.get("editor", {}).get("bg", "#141417"))
        self._apply_theme_to_children()

    def apply_theme(self, theme_name: str):
        # Aplica um tema e salva a preferência.
        self.load_theme(theme_name)
        SessionManager.save_theme_pref(theme_name)
        if self.status_bar and self.ctx.current_file:
            self.status_bar.update_status(1, 0, self.ctx.current_file)

    def _apply_theme_to_children(self):
      #  Propaga o tema para todos os componentes filhos.
        for name in ("sidebar", "editor", "empty_state", "status_bar", "search_bar", "replace_bar"):
            component = getattr(self, name, None)
            if component is not None and hasattr(component, 'apply_theme'):
                component.apply_theme()
