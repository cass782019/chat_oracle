"""Modelos do orquestrador_debate.

DTOs em memória do debate e da trilha. Persistência real fica no SqliteSink
(feature 004), via a interface EventSink. Ver data-delta.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class Papel(str, Enum):
    PROPONENTE = "proponente"
    CRITICO = "critico"
    REVISOR_FACTUAL = "revisor_factual"
    JUIZ = "juiz"
    SINTETIZADOR = "sintetizador"


class TipoEvento(str, Enum):
    PROPOSTA = "proposta"
    CRITICA = "critica"
    JUIZ = "juiz"
    VEREDITO = "veredito"
    AUSENCIA = "ausencia"


@dataclass(frozen=True)
class Evento:
    rodada: int
    tipo: TipoEvento
    conteudo: str
    voz: Optional[str] = None          # None para eventos do orquestrador
    status_voz: Optional[str] = None   # status do ResultadoVoz quando aplicável


@dataclass
class ParticipacaoVoz:
    voz: str
    presente: bool
    ultimo_status: str
    motivo: Optional[str] = None


@dataclass
class Veredito:
    texto: str
    consenso: bool
    conflitos: List[dict] = field(default_factory=list)


@dataclass
class ResultadoDebate:
    pergunta: str
    veredito: Veredito
    participacao: List[ParticipacaoVoz]
    rodadas_executadas: int
    eventos: List[Evento] = field(default_factory=list)
