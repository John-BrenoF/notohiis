if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parent / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import os

import customtkinter as ctk
from notohiis_core import ActivityLog, SessionManager
from tkinter import messagebox

from src import erros, plugin, protocolo
from src.os import selecionar_destino

DESTINO_PADRAO = os.path.expanduser("~/Projetos")


def setup(ctx):
    plugin.registrar(ctx, lambda: abrir_dialogo(ctx))


def abrir_dialogo(ctx):
    if ctx.window is None:
        return
    dialogo = ctk.CTkToplevel(ctx.window)
    dialogo.title("githiis")
    dialogo.resizable(False, False)
    dialogo.attributes("-topmost", True)
    dialogo.transient(ctx.window)

    ctk.CTkLabel(dialogo, text="Clonar repositório git", font=("Segoe UI", 15, "bold")).pack(
        padx=18, pady=(18, 12), anchor="w"
    )
    ctk.CTkLabel(dialogo, text="URL DO REPOSITÓRIO", font=("Segoe UI", 9, "bold")).pack(
        padx=18, anchor="w"
    )
    campo_url = ctk.CTkEntry(
        dialogo, width=400, height=34, corner_radius=6,
        placeholder_text="https://github.com/usuario/repositorio.git",
    )
    campo_url.pack(padx=18, pady=(3, 10))

    ctk.CTkLabel(dialogo, text="DESTINO", font=("Segoe UI", 9, "bold")).pack(
        padx=18, anchor="w"
    )
    linha_destino = ctk.CTkFrame(dialogo, fg_color="transparent")
    linha_destino.pack(fill="x", padx=18, pady=(3, 14))

    campo_destino = ctk.CTkEntry(linha_destino, width=300, height=34, corner_radius=6)
    campo_destino.pack(side="left")
    campo_destino.insert(0, DESTINO_PADRAO)

    botao_procurar = ctk.CTkButton(
        linha_destino, text="Procurar", width=92, height=34, corner_radius=6,
        fg_color="transparent", border_width=1,
        command=lambda: procurar_destino(campo_destino),
    )
    botao_procurar.pack(side="right")

    rodape = ctk.CTkFrame(dialogo, fg_color="transparent")
    rodape.pack(fill="x", padx=18, pady=(0, 16))

    botao_clonar = ctk.CTkButton(
        rodape, text="Clonar", width=110, height=32,
        command=lambda: iniciar_clonagem(ctx, dialogo, campo_url, campo_destino, botao_clonar),
    )
    botao_clonar.pack(side="right")

    botao_cancelar = ctk.CTkButton(
        rodape, text="Cancelar", width=110, height=32,
        fg_color="transparent", border_width=1,
        command=dialogo.destroy,
    )
    botao_cancelar.pack(side="right", padx=(0, 8))

    dialogo.bind("<Escape>", lambda evento: dialogo.destroy())
    centralizar(ctx.window, dialogo)
    dialogo.focus_force()
    campo_url.focus_set()


def centralizar(janela, alvo):
    alvo.update_idletasks()
    largura = alvo.winfo_reqwidth()
    altura = alvo.winfo_reqheight()
    x = janela.winfo_rootx() + max(0, (janela.winfo_width() - largura) // 2)
    y = janela.winfo_rooty() + max(0, (janela.winfo_height() - altura) // 2)
    alvo.geometry(f"+{x}+{y}")


def procurar_destino(campo):
    escolhido = selecionar_destino(campo.get().strip() or DESTINO_PADRAO)
    if escolhido:
        campo.delete(0, "end")
        campo.insert(0, escolhido)


def iniciar_clonagem(ctx, dialogo, campo_url, campo_destino, botao):
    url = campo_url.get().strip()
    destino = os.path.expanduser(campo_destino.get().strip())
    if not url or not destino:
        erros.avisar("Preencha a URL do repositório e o destino.", dialogo)
        return
    nome = protocolo.nome_do_repositorio(url)
    if not nome:
        erros.avisar("URL do repositório inválida.", dialogo)
        return
    alvo = os.path.join(destino, nome)
    botao.configure(state="disabled", text="Clonando...")
    protocolo.clonar_em_thread(
        ctx, url, alvo,
        lambda ok, mensagem: finalizar_clonagem(ctx, dialogo, alvo, ok, mensagem, botao),
    )


def finalizar_clonagem(ctx, dialogo, alvo, ok, mensagem, botao):
    if not dialogo.winfo_exists():
        return
    botao.configure(state="normal", text="Clonar")
    if not ok:
        erros.falha(f"Falha ao clonar:\n{mensagem}", dialogo)
        return
    ActivityLog.record("clonou", "okay", 0.0, alvo, "+")
    dialogo.destroy()
    if messagebox.askyesno("githiis", f"Repositório clonado em:\n{alvo}\n\nAbrir a pasta?", parent=ctx.window):
        abrir_pasta_clonada(ctx, alvo)


def abrir_pasta_clonada(ctx, caminho):
    ctx.project_root = caminho
    SessionManager.save_session(caminho)
    if ctx.sidebar:
        ctx.sidebar.refresh_explorer()
    if ctx.status_bar:
        ctx.status_bar.update_status(1, 0, f"Projeto: {caminho}")
