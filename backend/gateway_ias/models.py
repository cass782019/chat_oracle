"""Modelos do gateway_ias.

ResultadoVoz é o DTO padronizado devolvido por toda invocação de voz. Nenhum dado
é persistido (ver _reversa_forward/002-gateway-ias/data-delta.md).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Voz(str, Enum):
    CLAUDE = "claude"
    DEEPSEEK = "deepseek"
    GEMINI = "gemini"
    CODEX = "codex"


class StatusVoz(str, Enum):
    """Espelha o ciclo de vida do Reviewer do harness (domain.md#3.1)."""

    EXECUTOU = "executou"
    SEM_AUTH = "sem_auth"
    SEM_QUOTA = "sem_quota"
    TIMEOUT = "timeout"
    ERRO_API = "erro_api"


@dataclass(frozen=True)
class ResultadoVoz:
    voz: Voz
    status: StatusVoz
    texto: str = ""
    latencia_ms: int = 0
    tokens: int = 0

    @property
    def executou(self) -> bool:
        return self.status is StatusVoz.EXECUTOU
