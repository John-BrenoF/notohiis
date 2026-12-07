import json
import os

from conftest import RAIZ
from core.plugin_registry import (
    ARQUIVO_ATIVACAO,
    ORIGEM_BLOCO,
    ORIGEM_CORE,
    ORIGEM_USUARIO,
    PREFIXO_BLOCO,
    PluginRegistry,
    pastas_de_bloco,
)


def _cria_estrutura(raiz):
    nucleo = raiz / "core" / "core_plugin"
    nucleo.mkdir(parents=True)
    (nucleo / "__init__.py").write_text("", encoding="utf-8")
    (nucleo / "git_plugin.py").write_text("", encoding="utf-8")
    (nucleo / "git_ui.py").write_text("", encoding="utf-8")

    plugins = raiz / "plugins"
    plugins.mkdir()
    (plugins / "__init__.py").write_text("", encoding="utf-8")
    (plugins / "auto_close.py").write_text("", encoding="utf-8")
    (plugins / "leia-me.txt").write_text("", encoding="utf-8")
    (plugins / "NTH-depurador").mkdir()
    (plugins / "sem_prefixo_nth").mkdir()

    return PluginRegistry(str(raiz))


def _por_origem(registro, origem):
    return [entrada.nome for entrada in registro.listar() if entrada.origem == origem]


def _desativados(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))["desativados"]


def test_lista_plugins_das_tres_origens(tmp_path):
    registro = _cria_estrutura(tmp_path)

    nomes = {(entrada.origem, entrada.nome) for entrada in registro.listar()}

    assert (ORIGEM_CORE, "git_plugin") in nomes
    assert (ORIGEM_USUARIO, "auto_close") in nomes
    assert (ORIGEM_BLOCO, "NTH-depurador") in nomes


def test_nucleo_lista_modulos_de_plugin_e_ignora_inicializacao(tmp_path):
    registro = _cria_estrutura(tmp_path)

    assert _por_origem(registro, ORIGEM_CORE) == ["git_plugin", "git_ui"]


def test_modulos_de_usuario_ativos_exclui_os_desativados(tmp_path):
    registro = _cria_estrutura(tmp_path)

    assert registro.modulos_de_usuario_ativos() == ["auto_close"]

    registro.definir_ativacao(ORIGEM_USUARIO, "auto_close", False)

    assert registro.modulos_de_usuario_ativos() == []


def test_pastas_de_bloco_de_pasta_inexistente(tmp_path):
    assert pastas_de_bloco(str(tmp_path / "nao_existe")) == []


def test_usuario_ignora_inicializacao_e_arquivos_nao_python(tmp_path):
    registro = _cria_estrutura(tmp_path)

    assert _por_origem(registro, ORIGEM_USUARIO) == ["auto_close"]


def test_somente_pasta_com_prefixo_nth_vira_bloco(tmp_path):
    registro = _cria_estrutura(tmp_path)

    assert _por_origem(registro, ORIGEM_BLOCO) == ["NTH-depurador"]


def test_tudo_habilitado_quando_nao_ha_arquivo_de_ativacao(tmp_path):
    registro = _cria_estrutura(tmp_path)

    assert all(entrada.habilitado for entrada in registro.listar())


def test_nucleo_nao_pode_alterar_e_origens_de_plugin_podem(tmp_path):
    registro = _cria_estrutura(tmp_path)

    por_origem = {entrada.origem: entrada.pode_alterar for entrada in registro.listar()}

    assert por_origem[ORIGEM_CORE] is False
    assert por_origem[ORIGEM_USUARIO] is True
    assert por_origem[ORIGEM_BLOCO] is True


def test_nucleo_sempre_ativado_e_recusa_desativacao(tmp_path):
    caminho_ativacao = tmp_path / ARQUIVO_ATIVACAO
    registro = _cria_estrutura(tmp_path)

    assert registro.definir_ativacao(ORIGEM_CORE, "git_plugin", False) is False
    assert registro.ativado(ORIGEM_CORE, "git_plugin") is True
    assert not caminho_ativacao.exists()


def test_desativar_usuario_persiste_no_arquivo(tmp_path):
    caminho_ativacao = tmp_path / ARQUIVO_ATIVACAO
    registro = _cria_estrutura(tmp_path)

    assert registro.definir_ativacao(ORIGEM_USUARIO, "auto_close", False) is True
    assert registro.ativado(ORIGEM_USUARIO, "auto_close") is False
    assert _desativados(caminho_ativacao) == ["usuario:auto_close"]
    assert PluginRegistry(str(tmp_path)).ativado(ORIGEM_USUARIO, "auto_close") is False


def test_desativar_bloco_persiste_no_arquivo(tmp_path):
    caminho_ativacao = tmp_path / ARQUIVO_ATIVACAO
    registro = _cria_estrutura(tmp_path)

    assert registro.definir_ativacao(ORIGEM_BLOCO, "NTH-depurador", False) is True
    assert _desativados(caminho_ativacao) == ["bloco:NTH-depurador"]


def test_reativar_remove_do_arquivo_e_do_registro(tmp_path):
    caminho_ativacao = tmp_path / ARQUIVO_ATIVACAO
    registro = _cria_estrutura(tmp_path)
    registro.definir_ativacao(ORIGEM_USUARIO, "auto_close", False)

    assert registro.definir_ativacao(ORIGEM_USUARIO, "auto_close", True) is True
    assert _desativados(caminho_ativacao) == []
    assert PluginRegistry(str(tmp_path)).ativado(ORIGEM_USUARIO, "auto_close") is True


def test_listar_reflete_estado_apos_alteracao(tmp_path):
    registro = _cria_estrutura(tmp_path)
    registro.definir_ativacao(ORIGEM_BLOCO, "NTH-depurador", False)

    entrada = next(item for item in registro.listar() if item.nome == "NTH-depurador")

    assert entrada.habilitado is False


def test_arquivo_de_ativacao_corromido_nao_quebra(tmp_path):
    (tmp_path / ARQUIVO_ATIVACAO).write_text("{ sem json valido", encoding="utf-8")

    registro = PluginRegistry(str(tmp_path))

    assert all(entrada.habilitado for entrada in registro.listar())


def test_arquivo_de_ativacao_com_formato_inesperado_nao_quebra(tmp_path):
    (tmp_path / ARQUIVO_ATIVACAO).write_text("[1, 2, 3]", encoding="utf-8")

    registro = PluginRegistry(str(tmp_path))

    assert all(entrada.habilitado for entrada in registro.listar())


def test_estrutura_ausente_nao_quebra(tmp_path):
    registro = PluginRegistry(str(tmp_path))

    assert registro.listar() == []
    assert registro.ativado(ORIGEM_USUARIO, "qualquer") is True


def test_falha_de_gravacao_devolve_false_e_mantem_estado(tmp_path):
    pasta_ocupada = tmp_path / "pasta_ocupada"
    pasta_ocupada.mkdir()
    registro = PluginRegistry(str(tmp_path), caminho_ativacao=str(pasta_ocupada))

    assert registro.definir_ativacao(ORIGEM_USUARIO, "auto_close", False) is False
    assert registro.ativado(ORIGEM_USUARIO, "auto_close") is True


def test_prefixo_dos_blocos_continua_nth():
    assert PREFIXO_BLOCO == "NTH-"


def test_repositorio_real_lista_nucleo_e_usuario_sem_gravar():
    caminho_ativacao = os.path.join(RAIZ, ARQUIVO_ATIVACAO)
    existia = os.path.exists(caminho_ativacao)

    registro = PluginRegistry(RAIZ)
    origens = {entrada.origem for entrada in registro.listar()}

    assert ORIGEM_CORE in origens
    assert ORIGEM_USUARIO in origens
    assert os.path.exists(caminho_ativacao) == existia
