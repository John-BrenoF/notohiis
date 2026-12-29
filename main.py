import sys
import os
import importlib.util
import time

try:
    import notohiis_core
except ModuleNotFoundError as erro:
    raise SystemExit(
        "Core nativo (Rust) não compilado — rode: bash core/native/build.sh"
    ) from erro

RAIZ_DO_PROJETO = os.path.dirname(os.path.abspath(__file__))
notohiis_core.set_project_root(RAIZ_DO_PROJETO)

NOVA_SESSAO = "--nova-sessao" in sys.argv
if NOVA_SESSAO:
    sys.argv.remove("--nova-sessao")

from notohiis_core import ActivityLog

QUANTIDADE_LOG = 200


def log_de_atividade(argv):
    ActivityLog.start()
    ActivityLog.record("solicitou", "infor", 0.0, "nth --log")
    quantidade = QUANTIDADE_LOG
    if len(argv) > 2:
        try:
            quantidade = int(argv[2])
        except ValueError:
            ActivityLog.record("alerta", "alerta", 0.0, f"nth --log {argv[2]}")
    for linha in ActivityLog.read(quantidade):
        print(linha)
    return 0


if len(sys.argv) > 1 and sys.argv[1] == "--log":
    sys.exit(log_de_atividade(sys.argv))

from ui.window import MainWindow
from notohiis_core import AppContext
from notohiis_core import AutocompleteEngine
from block_plugin_loader import load_block_plugins
from core.plugin_registry import PASTA_USUARIO, PluginRegistry

PLUGIN_LOAD_DELAY_MS = 150

AppContext().plugin_registry = PluginRegistry(RAIZ_DO_PROJETO)

def load_plugins():
    inicio = time.perf_counter()
    try:
        ctx = AppContext()
        try:
            from core.core_plugin.git_plugin import GitPlugin
            ctx.git_plugin = GitPlugin()
        except Exception as e:
            ctx.git_plugin = None
            print(f"[CORE] Git Plugin indisponível: {e}")

        try:
            from core.core_plugin.markdown_viewer import MarkdownPlugin
            ctx.md_plugin = MarkdownPlugin()
        except ImportError:
            print("[CORE] Markdown Plugin não encontrado.")


        try:
            from core.core_plugin.python_syntax import PythonSyntaxPlugin
            ctx.py_plugin = PythonSyntaxPlugin()
        except ImportError:
            print("[CORE] Python Syntax Plugin não encontrado.")

        try:
            from core.core_plugin.tagpoints_plugin import TagPointsPlugin
            ctx.tp_plugin = TagPointsPlugin()
            ctx.tp_plugin.setup(ctx)
        except ImportError:
            print("[CORE] Tag Points Plugin não encontrado.")

        try:
            from core.core_plugin.global_search_engine import GlobalSearchEngine
            ctx.global_search_engine = GlobalSearchEngine()
        except ImportError:
            print("[CORE] Global Search Engine não encontrado.")

        try:
            caminho_tasmafile = os.path.join(
                RAIZ_DO_PROJETO, "core", "core_plugin", "NTH-tasmafile.toll", "plugin.py"
            )
            spec_tasmafile = importlib.util.spec_from_file_location(
                "nth_tasmafile", caminho_tasmafile
            )
            modulo_tasmafile = importlib.util.module_from_spec(spec_tasmafile)
            spec_tasmafile.loader.exec_module(modulo_tasmafile)
            ctx.tasmafile = modulo_tasmafile
        except Exception as e:
            ctx.tasmafile = None
            print(f"[CORE] Tasmafile indisponível: {e}")
    except Exception as erro:
        ActivityLog.record_plugin_load(
            "core", "core plugins", time.perf_counter() - inicio, erro
        )
        raise
    ActivityLog.record_plugin_load("core", "core plugins", time.perf_counter() - inicio)

def load_external_plugins():
    ctx = AppContext()
    plugins_dir = os.path.join(RAIZ_DO_PROJETO, PASTA_USUARIO)

    for nome in ctx.plugin_registry.modulos_de_usuario_ativos():
        module_name = f"plugins.{nome}"
        inicio = time.perf_counter()
        try:
            spec = importlib.util.spec_from_file_location(
                module_name, os.path.join(plugins_dir, f"{nome}.py")
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "setup"):
                module.setup(ctx)
        except Exception as e:
            print(f"[PLUGIN] Falha ao carregar {nome}.py: {e}")
            ActivityLog.record_plugin_load(
                "usuario", nome, time.perf_counter() - inicio, e
            )
        else:
            ActivityLog.record_plugin_load(
                "usuario", nome, time.perf_counter() - inicio
            )

    load_block_plugins(ctx)

def open_startup_file():
    if len(sys.argv) < 2 or not sys.argv[1]:
        return

    file_path = os.path.abspath(sys.argv[1])
    if not os.path.isfile(file_path):
        return

    from notohiis_core import BufferManager
    ctx = AppContext()
    if hasattr(ctx, 'tab_bridge') and ctx.tab_bridge:
        ctx.tab_bridge.open_file(file_path)
    else:
        ctx.current_file = file_path
        ctx.is_dirty = False
        content = BufferManager.read_file(file_path)
        if ctx.editor:
            ctx.editor.set_text(content)

        # Atualiza UI após carregar
        if ctx.status_bar:
            ctx.status_bar.update_status(1, 0, file_path)
        if ctx.py_plugin:
            ctx.py_plugin.highlight()

def start_after_open():
    load_external_plugins()
    open_startup_file()

if __name__ == "__main__":
    import customtkinter as ctk

    # Configuração de tema do CustomTkinter
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    ActivityLog.start()
    ActivityLog.record("iniciou", "okay", 0.0, "editor NTH", "+")
    inicio_boot = time.perf_counter()

    # Inicializa Engine de Autocomplete no Contexto Global
    AppContext().autocomplete_engine = AutocompleteEngine()

    # Inicializa a Janela (UI)
    app = MainWindow(nova_sessao=NOVA_SESSAO)

    load_plugins()

    app.after(PLUGIN_LOAD_DELAY_MS, start_after_open)

    ActivityLog.record(
        "abriu",
        "okay",
        time.perf_counter() - inicio_boot,
        "janela principal",
        "+",
    )

    try:
        app.mainloop()
    finally:
        ActivityLog.record("saiu", "infor", 0.0, "encerramento", "-")