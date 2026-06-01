"""orquestrador_debate — coração do debate adversarial do Chat Oracle.

API pública:
    run_debate(pergunta, vozes, papeis=None, rodadas_max=2, sink=None) -> ResultadoDebate

Conduz o debate em rodadas (proposta → crítica → juiz → parada → síntese),
consome o gateway_ias e emite eventos a um EventSink injetável. Degradação
graciosa: voz que falha vira ausência; o debate nunca trava (RN-01).
"""

from __future__ import annotations

from typing import Dict, List, Optional

from .engine import executar_debate
from .eventsink import EventSink, InMemorySink
from .models import (
    Evento,
    Papel,
    ParticipacaoVoz,
    ResultadoDebate,
    TipoEvento,
    Veredito,
)

__all__ = [
    "run_debate",
    "ResultadoDebate",
    "Veredito",
    "ParticipacaoVoz",
    "Evento",
    "TipoEvento",
    "Papel",
    "EventSink",
    "InMemorySink",
]


def run_debate(
    pergunta: str,
    vozes: List[str],
    papeis: Optional[Dict[str, str]] = None,
    rodadas_max: int = 2,
    sink: Optional[EventSink] = None,
) -> ResultadoDebate:
    return executar_debate(pergunta, vozes, papeis, rodadas_max, sink)
