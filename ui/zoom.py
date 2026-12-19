#______________[português]____________________
# Copyright (c) 2026 John-BrenoF
# Este programa é um software livre: você pode redistribuí-lo e/ou modificá-lo
# sob os termos da licença LUMEJ v1.0. Veja o arquivo LICENSE no repositório.
#_____________[english]____________________
# Copyright (c) 2016-2026 John-BrenoF
# This program is free software: you can redistribute it and/or modify it
# under the terms of the LUMEJ v1.0 license. See the LICENSE file in the repository.

from notohiis_core import ActivityLog
from notohiis_core import AppContext
from notohiis_core import SessionManager


class ZoomManager:
    FONTE_BASE = 15
    TAMANHO_MINIMO = 8
    TAMANHO_MAXIMO = 40
    CHAVE = "font_zoom"

    @classmethod
    def nivel(cls) -> int:
        try:
            return int(SessionManager.get_ui_setting(cls.CHAVE, 0) or 0)
        except (TypeError, ValueError):
            return 0

    @classmethod
    def tamanho(cls, nivel: int = None) -> int:
        if nivel is None:
            nivel = cls.nivel()
        base = cls.FONTE_BASE + int(nivel)
        return max(cls.TAMANHO_MINIMO, min(cls.TAMANHO_MAXIMO, base))

    @classmethod
    def aplicar(cls, nivel: int, registrar: bool = True) -> int:
        tamanho = cls.tamanho(nivel)
        SessionManager.set_ui_setting(cls.CHAVE, tamanho - cls.FONTE_BASE)

        ctx = AppContext()
        editor = getattr(ctx, "editor", None)
        if editor is not None and hasattr(editor, "aplicar_zoom"):
            editor.aplicar_zoom(tamanho)
        ponte = getattr(ctx, "tab_bridge", None)
        if ponte is not None and hasattr(ponte, "aplicar_zoom"):
            ponte.aplicar_zoom(tamanho)

        if registrar:
            nivel_atual = tamanho - cls.FONTE_BASE
            simbolo = "+" if nivel_atual > 0 else ("-" if nivel_atual < 0 else "=")
            ActivityLog.record("zoom de fonte", "infor", 0.0, f"{tamanho}pt", simbolo)
        return tamanho

    @classmethod
    def aumentar(cls, event=None) -> str:
        cls.aplicar(cls.nivel() + 1)
        return "break"

    @classmethod
    def diminuir(cls, event=None) -> str:
        cls.aplicar(cls.nivel() - 1)
        return "break"

    @classmethod
    def restaurar(cls, event=None) -> str:
        cls.aplicar(0)
        return "break"

    @classmethod
    def restaurar_sessao(cls) -> None:
        cls.aplicar(cls.nivel(), registrar=False)
