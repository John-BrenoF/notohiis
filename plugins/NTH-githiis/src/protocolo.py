import os
import subprocess
import threading


def nome_do_repositorio(url):
    caminho = url.split("?")[0].split("#")[0].rstrip("/")
    if caminho.endswith(".git"):
        caminho = caminho[:-4]
    return caminho.rsplit("/", 1)[-1] if "/" in caminho else caminho


def clonar(url, alvo):
    try:
        os.makedirs(os.path.dirname(alvo), exist_ok=True)
        resultado = subprocess.run(["git", "clone", url, alvo], capture_output=True, text=True)
    except FileNotFoundError:
        return False, "git não encontrado — instale o git para usar o githiis"
    except OSError as erro:
        return False, str(erro)
    if resultado.returncode == 0:
        return True, alvo
    return False, (resultado.stderr or resultado.stdout or "falha ao clonar o repositório").strip()


def clonar_em_thread(ctx, url, alvo, ao_concluir):
    ok, mensagem = clonar(url, alvo)
    try:
        ctx.window.after(0, ao_concluir, ok, mensagem)
    except Exception:
        pass
