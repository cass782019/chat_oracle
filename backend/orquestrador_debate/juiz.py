"""Parse tolerante da saída do juiz (decisão D-03).

O juiz-LLM deve responder JSON {consenso, resumo_consenso, conflitos}, mas pode
devolver texto extra ao redor. Extraímos o primeiro bloco {...} balanceado e
fazemos json.loads; em qualquer falha, assumimos "sem consenso".
"""

from __future__ import annotations

import json
from typing import Tuple


def _primeiro_bloco_json(texto: str) -> str:
    inicio = texto.find("{")
    if inicio == -1:
        return ""
    profundidade = 0
    for i in range(inicio, len(texto)):
        c = texto[i]
        if c == "{":
            profundidade += 1
        elif c == "}":
            profundidade -= 1
            if profundidade == 0:
                return texto[inicio : i + 1]
    return ""


def parse_juiz(texto: str) -> Tuple[bool, list]:
    """Devolve (consenso, conflitos). Tolerante a texto não-JSON."""
    bloco = _primeiro_bloco_json(texto or "")
    if not bloco:
        return False, []
    try:
        data = json.loads(bloco)
    except (json.JSONDecodeError, ValueError):
        return False, []
    consenso = bool(data.get("consenso", False))
    conflitos = data.get("conflitos") or []
    if not isinstance(conflitos, list):
        conflitos = []
    return consenso, conflitos
