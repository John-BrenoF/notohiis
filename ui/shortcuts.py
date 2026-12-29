#______________[português]____________________
# Copyright (c) 2026 John-BrenoF
# Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
# sob os termos da licença LUMEJ v1.0. Veja o arquivo LICENSE no repositório.
#_____________[english]____________________
# Copyright (c) 2016-2026 John-BrenoF
# This program is free software: you can redistribute it and/or modify it
# under the terms of the LUMEJ v1.0 license. See the LICENSE file in the repository.
import os
import subprocess
import sys
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from notohiis_core import ActivityLog
from notohiis_core import AppContext
from notohiis_core import BufferManager
from notohiis_core import FileManager
from notohiis_core import SessionManager
from notohiis_core import get_project_root
from ui.zoom import ZoomManager

class ShortcutManager:


    HISTORY_UNDO_SEQUENCES = ("<Control-z>",)
    HISTORY_REDO_SEQUENCES = (
        "<Control-y>", "<Control-Y>",
        "<Control-Z>",
        "<Control-Shift-z>", "<Control-Shift-Z>",
        "<Shift-Control-z>", "<Shift-Control-Z>",
    )

    @staticmethod
    def bind_history_shortcuts(widget):
        for sequence in ShortcutManager.HISTORY_UNDO_SEQUENCES:
            widget.bind(sequence, ShortcutManager.undo)
        for sequence in ShortcutManager.HISTORY_REDO_SEQUENCES:
            widget.bind(sequence, ShortcutManager.redo)

    @staticmethod
    def next_tab(event=None):
        ctx = AppContext()
        if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge:
            ctx.tab_bridge.next_tab()
        return "break"

    @staticmethod
    def prev_tab(event=None):
        ctx = AppContext()
        if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge:
            ctx.tab_bridge.prev_tab()
        return "break"

    @staticmethod
    def close_tab(event=None):
        ctx = AppContext()
        if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge and ctx.tab_manager:
            active = ctx.tab_manager.get_active_tab()
            if active:
                ctx.tab_bridge.close_tab(active.id)
        return "break"

    @staticmethod
    def new_window(event=None):
        raiz = get_project_root()
        subprocess.Popen(
            [sys.executable, os.path.join(raiz, "main.py"), "--nova-sessao"],
            cwd=raiz,
            start_new_session=True,
        )
        return "break"

    @staticmethod
    def setup_shortcuts(window):
        """
        Configura todos os atalhos de teclado da aplicação.

        Atalhos principais:
        - Ctrl+A: Seleciona todo o texto
        - Ctrl+B: Toggle Sidebar
        - Ctrl+S: Salvar arquivo
        - Ctrl+O: Abrir pasta
        - Ctrl+N: Novo buffer
        - Ctrl+Shift+N: Nova janela (sessão sem projeto)
        - Ctrl+R: Acesso rápido (projetos recentes)
        - F1: Ajuda
        - Ctrl+Alt+C: Painel de controle
        - Ctrl+M: Toggle Markdown Preview
        - Ctrl+G: Painel Git (interface única)
        - Alt+Setas direita/esquerda: Navegar entre abas
        - Ctrl+W: Fechar aba ativa
        - Ctrl+= / Ctrl+Shift+=: Aumentar zoom da fonte
        - Ctrl+- / Ctrl+Shift+-: Reduzir zoom da fonte
        - Ctrl+0: Restaurar zoom da fonte

        Navegação rápida:
        - Alt+↑/↓ + Número (1-9): Mover cursor N linhas para cima/baixo
        - Ex: Alt+↑+5 move 5 linhas para cima
        """
        window.bind("<Control-a>", ShortcutManager.select_all)
        window.bind("<Control-A>", ShortcutManager.select_all)
        window.bind("<Control-b>", ShortcutManager.toggle_sidebar)
        window.bind("<Control-B>", ShortcutManager.toggle_sidebar)
        window.bind("<Control-s>", ShortcutManager.save_file)
        window.bind("<Control-S>", ShortcutManager.save_file)
        window.bind("<Control-o>", ShortcutManager.open_folder)
        window.bind("<F1>", ShortcutManager.show_help)
        window.bind("<Control-n>", ShortcutManager.new_buffer)
        window.bind("<Control-N>", ShortcutManager.new_buffer)
        window.bind("<Control-Shift-N>", ShortcutManager.new_window)
        window.bind("<Control-r>", ShortcutManager.open_quick_access)
        window.bind("<Control-R>", ShortcutManager.open_quick_access)
        window.bind("<Alt-Right>", ShortcutManager.next_tab)
        window.bind("<Alt-Left>", ShortcutManager.prev_tab)
        window.bind("<Control-w>", ShortcutManager.close_tab)
        window.bind("<Control-W>", ShortcutManager.close_tab)

        # Painel de Controle (Configurações e Plugins)
        window.bind("<Control-Alt-c>", ShortcutManager.open_control_panel)
        window.bind("<Control-Alt-C>", ShortcutManager.open_control_panel)
        window.bind("<Control-Alt-f>", ShortcutManager.open_file_name_search)
        window.bind("<Control-Alt-F>", ShortcutManager.open_file_name_search)

        window.bind("<Control-m>", lambda e: AppContext().md_plugin.toggle_preview() if AppContext().md_plugin else None)
        window.bind("<Control-M>", lambda e: AppContext().md_plugin.toggle_preview() if AppContext().md_plugin else None)
        window.bind("<Control-g>", ShortcutManager.open_git)
        window.bind("<Control-G>", ShortcutManager.open_git)
        window.bind("<Control-equal>", ZoomManager.aumentar)
        window.bind("<Control-Shift-plus>", ZoomManager.aumentar)
        window.bind("<Control-minus>", ZoomManager.diminuir)
        window.bind("<Control-underscore>", ZoomManager.diminuir)
        window.bind("<Control-0>", ZoomManager.restaurar)

        ShortcutManager.bind_history_shortcuts(window)

    @staticmethod
    def undo(event=None):
        AppContext().perform_undo()
        return "break"

    @staticmethod
    def redo(event=None):
        AppContext().perform_redo()
        return "break"

    @staticmethod
    def select_all(event=None):
        """Seleciona todo o texto do editor."""
        ctx = AppContext()
        if ctx.editor and hasattr(ctx.editor, 'textbox'):
            ctx.editor.textbox.tag_add(tk.SEL, "1.0", tk.END)
            ctx.editor.textbox.mark_set(tk.INSERT, tk.END)
            ctx.editor.textbox.see(tk.INSERT)
        return "break"  # Previne o comportamento padrão

    @staticmethod
    def toggle_sidebar(event=None):
        ctx = AppContext()
        if ctx.sidebar:
            if ctx.sidebar.winfo_ismapped(): # Check if it's currently visible
                ctx.sidebar.grid_forget()
                # When sidebar is hidden, the editor should take full width
                ctx.window.grid_columnconfigure(0, weight=0) # Sidebar column
                ctx.window.grid_columnconfigure(1, weight=1) # Editor column
                ActivityLog.record("escondeu sidebar", "infor", 0.0, "atalho", "-")
            else:
                ctx.sidebar.grid(row=0, column=0, sticky="nsew", rowspan=2)
                # When sidebar is shown, it takes its width, editor takes rest
                ctx.window.grid_columnconfigure(0, weight=0) # Sidebar column (fixed width by widget)
                ctx.window.grid_columnconfigure(1, weight=1) # Editor column
                ActivityLog.record("exibiu", "infor", 0.0, "sidebar", "+")
            ctx.window.update_idletasks() # Force redraw of the main window layout
        return "break" # Stop event propagation

    @staticmethod
    def _center_window(window, width, height):
        window.update_idletasks()

        # Define como transiente e não redimensionável para que o compositor Wayland (Niri/Hyprland)
        # entenda que é um diálogo e aplique as regras de flutuação e centralização.
        master = AppContext().window
        if master:
            window.transient(master)
        window.resizable(False, False)

        # Para centralizar no meio da tela em Wayland (KDE, Gnome, Niri, Hyprland)
        # usamos as dimensões da tela (screen) em vez das coordenadas da janela mestre.
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = max(0, (screen_width // 2) - (width // 2))
        y = max(0, (screen_height // 2) - (height // 2))
        window.geometry(f"{width}x{height}+{x}+{y}")

    @staticmethod
    def save_file(event=None):
        ctx = AppContext()
        if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge and ctx.tab_manager:
            active = ctx.tab_manager.get_active_tab()
            if active:
                if active.path:
                    if ctx.editor:
                        active.content = ctx.editor.get_text()
                    if BufferManager.save_file(active.path, active.content):
                        ctx.tab_manager.mark_active_saved()
                        ctx.notify_save()
                        if ctx.sidebar: ctx.sidebar.refresh_explorer()
                        if ctx.status_bar: ctx.status_bar.update_status(1, 0, active.path)
                    return "break"

                path = filedialog.asksaveasfilename(defaultextension=".txt")
                if not path:
                    return
                if ctx.editor:
                    active.content = ctx.editor.get_text()
                if BufferManager.save_file(path, active.content):
                    ctx.tab_manager.update_tab_path(active.id, path)
                    ctx.current_file = path
                    ctx.notify_save()
                    if ctx.sidebar: ctx.sidebar.refresh_explorer()
                    if ctx.status_bar: ctx.status_bar.update_status(1, 0, path)
                return "break"

        if not ctx.current_file:
            path = filedialog.asksaveasfilename(defaultextension=".txt")
            if not path:
                return
            ctx.current_file = path

        if ctx.editor:
            content = ctx.editor.get_text()
            if BufferManager.save_file(ctx.current_file, content):
                ctx.notify_save()
                if ctx.sidebar: ctx.sidebar.refresh_explorer()
                # O próprio editor costuma atualizar o status via eventos de teclado,
                # mas forçamos aqui para garantir sincronia após o save.
                if hasattr(ctx.editor, '_update_status_bar'):
                    ctx.editor._update_status_bar()

    @staticmethod
    def open_folder(event=None):
        ctx = AppContext()
        path = None
        plugin = getattr(ctx, "tasmafile", None)
        if plugin is not None:
            try:
                escolha = plugin.escolher_projeto()
            except Exception:
                escolha = None
                plugin = None
            if escolha:
                path = escolha
            elif plugin is not None:
                return
        if path is None:
            path = FileManager.ask_system_directory(os.path.expanduser("~"))
        if path is None:
            path = filedialog.askdirectory(initialdir=os.path.expanduser("~"))
        if path:
            ctx.project_root = path
            SessionManager.save_session(path)
            if ctx.sidebar:
                ctx.sidebar.refresh_explorer()
            if ctx.status_bar:
                ctx.status_bar.update_status(1, 0, f"Projeto: {path}")

    @staticmethod
    def new_buffer(event=None):
        ctx = AppContext()

        def proceed():
            if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge and ctx.tab_manager:
                ctx.tab_bridge.open_new_tab()
                return
            ctx.current_file = None
            if ctx.editor:
                ctx.editor.set_text("")
            if ctx.status_bar:
                ctx.status_bar.update_status(1, 0, "Novo Arquivo")

        if ctx.is_dirty:
            dialog = ctk.CTkToplevel(ctx.window)
            dialog.title("Descartar Alterações")
            dialog.attributes("-topmost", True)
            ShortcutManager._center_window(dialog, 350, 150)
            ActivityLog.record("questionando", "alerta", 0.0, "descartar alterações", "=")

            ctk.CTkLabel(dialog, text="Alterações não salvas serão perdidas.\nContinuar?", pady=20).pack()

            btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
            btn_frame.pack(pady=10)

            ctk.CTkButton(btn_frame, text="Sim", width=100, command=lambda: [
                dialog.destroy(),
                ActivityLog.record("descartando", "infor", 0.0, "novo buffer", "-"),
                proceed(),
            ]).pack(side="left", padx=10)
            ctk.CTkButton(btn_frame, text="Não", width=100, fg_color="gray", command=lambda: [
                dialog.destroy(),
                ActivityLog.record("descartando", "infor", 0.0, "cancelado", "="),
            ]).pack(side="left", padx=10)
            return "break"

        proceed()
        return "break"

    @staticmethod
    def show_help(event=None):
        from ui.window_help import HelpWindow

        ctx = AppContext()
        HelpWindow(ctx.window)
        ActivityLog.record("exibiu", "infor", 0.0, "janela de ajuda", "+")

    @staticmethod
    def open_git(event=None):
        ctx = AppContext()
        if ctx.git_plugin:
            try:
                ctx.git_plugin.open_panel()
            except Exception as e:
                print(f"[GIT] Falha ao abrir o painel: {e}")
                ActivityLog.record("falha", "falha", 0.0, f"painel git: {e}", "!")
            else:
                ActivityLog.record("exibiu", "infor", 0.0, "painel git", "+")
        return "break"

    @staticmethod
    def open_control_panel(event=None):
        from ui.control_panel import ControlPanel
        ctx = AppContext()
        ControlPanel(ctx.window)
        ActivityLog.record("exibiu", "infor", 0.0, "painel de controle", "+")

    @staticmethod
    def open_quick_access(event=None):
        from ui.quick_access import QuickAccess
        QuickAccess(AppContext().window)
        ActivityLog.record("exibiu", "infor", 0.0, "acesso rápido", "+")

    @staticmethod
    def open_file_name_search(event=None):
        ctx = AppContext()
        if ctx.sidebar and hasattr(ctx.sidebar, "open_file_name_search"):
            ActivityLog.record("exibiu", "infor", 0.0, "busca de arquivo", "+")
            return ctx.sidebar.open_file_name_search(event)
        return "break"
