from ui.sidebar import SIDEBAR_BUTTONS_ADDED

ID_BOTAO = "githiis-clonar"
LABEL_BOTAO = "󰊢  Clonar repositório"


def registrar(ctx, comando):
    ctx.events.emit(SIDEBAR_BUTTONS_ADDED, {
        "id": ID_BOTAO,
        "label": LABEL_BOTAO,
        "comando": comando,
    })
