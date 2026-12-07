import json
import os
from dataclasses import dataclass

PREFIXO_BLOCO = "NTH-"
ARQUIVO_ATIVACAO = ".plugin_activation"
CHAVE_DESATIVADOS = "desativados"

PASTA_CORE = os.path.join("core", "core_plugin")
PASTA_USUARIO = "plugins"
ARQUIVO_PYTHON = ".py"
ARQUIVO_INICIALIZACAO = "__init__.py"

ORIGEM_CORE = "core"
ORIGEM_USUARIO = "usuario"
ORIGEM_BLOCO = "bloco"

ORIGENS_ATIVAVEIS = (ORIGEM_USUARIO, ORIGEM_BLOCO)


def pastas_de_bloco(pasta_plugins: str) -> list[str]:
    if not os.path.isdir(pasta_plugins):
        return []
    return sorted(
        nome
        for nome in os.listdir(pasta_plugins)
        if nome.startswith(PREFIXO_BLOCO)
        and os.path.isdir(os.path.join(pasta_plugins, nome))
    )


@dataclass(frozen=True)
class PluginInfo:
    nome: str
    origem: str
    habilitado: bool
    pode_alterar: bool


class PluginRegistry:
    def __init__(self, raiz_do_projeto: str, caminho_ativacao: str | None = None):
        self._raiz = raiz_do_projeto
        self._caminho = caminho_ativacao or os.path.join(raiz_do_projeto, ARQUIVO_ATIVACAO)
        self._desativados = self._ler_desativados()

    def listar(self) -> list[PluginInfo]:
        return (
            self._modulos(ORIGEM_CORE, os.path.join(self._raiz, PASTA_CORE))
            + self._modulos(ORIGEM_USUARIO, os.path.join(self._raiz, PASTA_USUARIO))
            + self._blocos()
        )

    def modulos_de_usuario_ativos(self) -> list[str]:
        return [
            entrada.nome
            for entrada in self._modulos(ORIGEM_USUARIO, os.path.join(self._raiz, PASTA_USUARIO))
            if entrada.habilitado
        ]

    def ativado(self, origem: str, nome: str) -> bool:
        if origem == ORIGEM_CORE:
            return True
        return self._chave(origem, nome) not in self._desativados

    def definir_ativacao(self, origem: str, nome: str, ativo: bool) -> bool:
        if origem not in ORIGENS_ATIVAVEIS:
            return False
        chave = self._chave(origem, nome)
        desativado_antes = chave in self._desativados
        self._definir_desativado(chave, not ativo)
        try:
            self._salvar_desativados()
        except OSError:
            self._definir_desativado(chave, desativado_antes)
            return False
        return True

    def _modulos(self, origem: str, pasta: str) -> list[PluginInfo]:
        if not os.path.isdir(pasta):
            return []
        return [
            self._info(origem, os.path.splitext(arquivo)[0])
            for arquivo in sorted(os.listdir(pasta))
            if arquivo.endswith(ARQUIVO_PYTHON) and arquivo != ARQUIVO_INICIALIZACAO
        ]

    def _blocos(self) -> list[PluginInfo]:
        pasta = os.path.join(self._raiz, PASTA_USUARIO)
        return [
            self._info(ORIGEM_BLOCO, nome) for nome in pastas_de_bloco(pasta)
        ]

    def _info(self, origem: str, nome: str) -> PluginInfo:
        return PluginInfo(
            nome=nome,
            origem=origem,
            habilitado=self.ativado(origem, nome),
            pode_alterar=origem in ORIGENS_ATIVAVEIS,
        )

    def _definir_desativado(self, chave: str, desativado: bool) -> None:
        if desativado:
            self._desativados.add(chave)
        else:
            self._desativados.discard(chave)

    def _ler_desativados(self) -> set[str]:
        try:
            with open(self._caminho, encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (OSError, json.JSONDecodeError):
            return set()
        chaves = dados.get(CHAVE_DESATIVADOS) if isinstance(dados, dict) else None
        if not isinstance(chaves, list):
            return set()
        return {chave for chave in chaves if isinstance(chave, str)}

    def _salvar_desativados(self) -> None:
        dados = {CHAVE_DESATIVADOS: sorted(self._desativados)}
        with open(self._caminho, "w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, ensure_ascii=False, indent=2)

    @staticmethod
    def _chave(origem: str, nome: str) -> str:
        return f"{origem}:{nome}"
