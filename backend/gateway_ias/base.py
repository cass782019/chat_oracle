"""Contrato dos adaptadores de voz.

Cada adaptador implementa call(prompt, params) -> texto. Falhas são sinalizadas
levantando AdapterError com o StatusVoz correspondente; o executor traduz isso
em ResultadoVoz sem nunca propagar exceção ao chamador (RN-01 do domain.md).
"""

from __future__ import annotations

from typing import Optional

from .models import StatusVoz, Voz


class AdapterError(Exception):
    """Erro de um adaptador, já classificado em um StatusVoz.

    transient=True indica que o executor pode tentar novamente (retry/backoff).
    """

    def __init__(self, status: StatusVoz, mensagem: str = "", transient: bool = False):
        super().__init__(mensagem or status.value)
        self.status = status
        self.transient = transient


class VoiceAdapter:
    """Base de um adaptador de voz."""

    voz: Voz

    def call(self, prompt: str, params: Optional[dict] = None) -> tuple[str, int]:
        """Executa a chamada e devolve (texto, tokens).

        Deve levantar AdapterError(status, ..., transient=?) em falha.
        """
        raise NotImplementedError
