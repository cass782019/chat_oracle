"""Modelos de dados do secrets_config.

Representação em memória do resultado de resolução de um segredo ou parâmetro.
Nenhum dado é persistido (ver _reversa_forward/001-secrets-config/data-delta.md).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Origem(str, Enum):
    """De onde um valor foi resolvido."""

    AMBIENTE = "ambiente"
    ARQUIVO = "arquivo"
    CONFIG_EXTERNA = "config_externa"
    NENHUMA = "nenhuma"


class Estado(str, Enum):
    """Estado tri-estado da resolução (decisão D-06 do roadmap)."""

    PRESENTE = "presente"
    AUSENTE = "ausente"
    ERRO_FONTE = "erro_fonte"


@dataclass(frozen=True)
class EntradaConfig:
    """Resultado da resolução de uma chave de segredo ou parâmetro."""

    chave: str
    valor: Optional[str]
    origem: Origem
    sensivel: bool
    estado: Estado

    @property
    def presente(self) -> bool:
        return self.estado is Estado.PRESENTE
