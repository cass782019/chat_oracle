"""Smoke do orquestrador_debate (T012).

Usa adapters fake (determinístico, sem rede) para demonstrar um debate completo
com InMemorySink. Para um debate REAL, troque o registro por vozes reais com o
proxyclaude vivo e a key do DeepSeek configurada.

Uso:  python backend/tests/smoke_debate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gateway_ias  # noqa: E402
from gateway_ias.base import VoiceAdapter  # noqa: E402
from gateway_ias.models import Voz  # noqa: E402

import orquestrador_debate as od  # noqa: E402
from orquestrador_debate.eventsink import InMemorySink  # noqa: E402


class _Fake(VoiceAdapter):
    def __init__(self, voz, resposta):
        self.voz = voz
        self.resposta = resposta

    def call(self, prompt, params=None):
        return self.resposta, 5


def main() -> int:
    gateway_ias.register_adapter(Voz.CLAUDE, _Fake(Voz.CLAUDE, "VEREDITO: prefira a opcao A por custo."))
    gateway_ias.register_adapter(Voz.DEEPSEEK, _Fake(Voz.DEEPSEEK, '{"consenso": false, "conflitos": [{"tema": "custo vs robustez", "posicoes": ["A barato", "B robusto"]}]}'))
    gateway_ias.register_adapter(Voz.GEMINI, _Fake(Voz.GEMINI, "Proponho a opcao B por robustez."))
    gateway_ias.register_adapter(Voz.CODEX, _Fake(Voz.CODEX, "Atencao ao risco de regressao na opcao A."))

    sink = InMemorySink()
    r = od.run_debate(
        pergunta="Opcao A ou B para o cache?",
        vozes=["claude", "deepseek", "gemini", "codex"],
        papeis={"juiz": "deepseek", "sintetizador": "claude"},
        rodadas_max=2,
        sink=sink,
    )
    print("veredito :", r.veredito.texto)
    print("consenso :", r.veredito.consenso)
    print("conflitos:", r.veredito.conflitos)
    print("rodadas  :", r.rodadas_executadas)
    print("participa:", [(p.voz, p.presente) for p in r.participacao])
    print("eventos  :", len(sink.eventos), "->", [e.tipo.value for e in sink.eventos])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
