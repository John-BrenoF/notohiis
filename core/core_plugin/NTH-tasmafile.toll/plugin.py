import os
import subprocess

PASTA_PLUGIN = os.path.dirname(os.path.abspath(__file__))
NOME_BINARIO = "tasmafile"


class TasmafileIndisponivel(RuntimeError):
    pass


def _binario():
    for candidato in (
        os.path.join(PASTA_PLUGIN, "bin", NOME_BINARIO),
        os.path.join(PASTA_PLUGIN, "target", "release", NOME_BINARIO),
    ):
        if os.path.isfile(candidato) and os.access(candidato, os.X_OK):
            return candidato
    raise TasmafileIndisponivel(
        "binário tasmafile não compilado — rode cargo build --release em core/core_plugin/NTH-tasmafile.toll"
    )


def escolher_projeto(diretorio_inicial=None):
    comando = [_binario()]
    if diretorio_inicial:
        comando.append(str(diretorio_inicial))
    try:
        resultado = subprocess.run(comando, capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as erro:
        raise TasmafileIndisponivel(str(erro)) from erro
    if resultado.returncode == 0 and resultado.stdout.strip():
        return resultado.stdout.strip().splitlines()[0]
    if resultado.returncode == 2:
        return None
    raise TasmafileIndisponivel(
        f"tasmafile saiu com código {resultado.returncode}: {resultado.stderr.strip()}"
    )
