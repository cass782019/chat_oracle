"""Testes do orquestrador_debate — 5 cenários Gherkin.

gateway_ias é mockado registrando adapters fake; o juiz é determinístico (a voz
juiz devolve um JSON canônico). Sem rede.

Roda: python -m unittest tests.test_orquestrador_debate  (a partir de backend/)
"""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

import gateway_ias  # noqa: E402
from gateway_ias.base import AdapterError, VoiceAdapter  # noqa: E402
from gateway_ias.models import StatusVoz, Voz  # noqa: E402

import orquestrador_debate as od  # noqa: E402
from orquestrador_debate.eventsink import InMemorySink  # noqa: E402


class _Fake(VoiceAdapter):
    def __init__(self, voz, resposta="resposta", erro=None):
        self.voz = voz
        self.resposta = resposta
        self.erro = erro

    def call(self, prompt, params=None):
        if self.erro is not None:
            raise AdapterError(self.erro, "fake")
        return self.resposta, 3


JSON_SEM_CONSENSO = '{"consenso": false, "conflitos": [{"tema": "t", "posicoes": ["a", "b"]}]}'
JSON_CONSENSO = '{"consenso": true, "resumo_consenso": "ok", "conflitos": []}'


def _registrar(mapa):
    for voz, fake in mapa.items():
        gateway_ias.register_adapter(voz, fake)


class TestOrquestradorDebate(unittest.TestCase):
    def tearDown(self):
        importlib.reload(gateway_ias)

    # Cenário 1: debate completo produz veredito com participação
    def test_debate_completo(self):
        _registrar({
            Voz.CLAUDE: _Fake(Voz.CLAUDE, "VEREDITO FINAL: use X"),
            Voz.DEEPSEEK: _Fake(Voz.DEEPSEEK, JSON_SEM_CONSENSO),
            Voz.GEMINI: _Fake(Voz.GEMINI, "proposta gemini"),
            Voz.CODEX: _Fake(Voz.CODEX, "proposta codex"),
        })
        sink = InMemorySink()
        r = od.run_debate(
            "Qual a melhor abordagem?",
            ["claude", "deepseek", "gemini", "codex"],
            papeis={"juiz": "deepseek", "sintetizador": "claude"},
            rodadas_max=2,
            sink=sink,
        )
        self.assertTrue(r.veredito.texto.startswith("VEREDITO FINAL"))
        self.assertEqual(len(r.participacao), 4)
        self.assertTrue(all(p.presente for p in r.participacao))
        self.assertGreater(len(sink.eventos), 0)
        self.assertEqual(r.rodadas_executadas, 2)

    # Cenário 2: voz cai e o debate não trava
    def test_voz_cai_nao_trava(self):
        _registrar({
            Voz.CLAUDE: _Fake(Voz.CLAUDE, "VEREDITO FINAL"),
            Voz.DEEPSEEK: _Fake(Voz.DEEPSEEK, JSON_SEM_CONSENSO),
            Voz.GEMINI: _Fake(Voz.GEMINI, "ok"),
            Voz.CODEX: _Fake(Voz.CODEX, erro=StatusVoz.SEM_AUTH),
        })
        r = od.run_debate(
            "Pergunta",
            ["claude", "deepseek", "gemini", "codex"],
            papeis={"juiz": "deepseek", "sintetizador": "claude"},
            rodadas_max=2,
        )
        por_voz = {p.voz: p.presente for p in r.participacao}
        self.assertFalse(por_voz["codex"])
        self.assertTrue(por_voz["claude"])
        self.assertTrue(por_voz["gemini"])
        self.assertTrue(r.veredito.texto.startswith("VEREDITO FINAL"))

    # Cenário 3: parada por limite de rodadas sem consenso
    def test_parada_por_limite(self):
        _registrar({
            Voz.CLAUDE: _Fake(Voz.CLAUDE, "v"),
            Voz.DEEPSEEK: _Fake(Voz.DEEPSEEK, JSON_SEM_CONSENSO),
            Voz.GEMINI: _Fake(Voz.GEMINI, "g"),
            Voz.CODEX: _Fake(Voz.CODEX, "c"),
        })
        r = od.run_debate(
            "P",
            ["claude", "deepseek", "gemini", "codex"],
            papeis={"juiz": "deepseek", "sintetizador": "claude"},
            rodadas_max=3,
        )
        self.assertFalse(r.veredito.consenso)
        self.assertEqual(r.rodadas_executadas, 3)

    # Cenário 4: parada por consenso antecipado
    def test_parada_por_consenso(self):
        _registrar({
            Voz.CLAUDE: _Fake(Voz.CLAUDE, "v"),
            Voz.DEEPSEEK: _Fake(Voz.DEEPSEEK, JSON_CONSENSO),
            Voz.GEMINI: _Fake(Voz.GEMINI, "g"),
            Voz.CODEX: _Fake(Voz.CODEX, "c"),
        })
        r = od.run_debate(
            "P",
            ["claude", "deepseek", "gemini", "codex"],
            papeis={"juiz": "deepseek", "sintetizador": "claude"},
            rodadas_max=5,
        )
        self.assertTrue(r.veredito.consenso)
        self.assertEqual(r.rodadas_executadas, 2)  # parou na 1a rodada de critica

    # Cenário 5: nenhuma voz disponível
    def test_nenhuma_voz(self):
        _registrar({
            Voz.CLAUDE: _Fake(Voz.CLAUDE, erro=StatusVoz.SEM_AUTH),
            Voz.DEEPSEEK: _Fake(Voz.DEEPSEEK, erro=StatusVoz.SEM_AUTH),
            Voz.GEMINI: _Fake(Voz.GEMINI, erro=StatusVoz.SEM_AUTH),
            Voz.CODEX: _Fake(Voz.CODEX, erro=StatusVoz.SEM_AUTH),
        })
        r = od.run_debate(
            "P",
            ["claude", "deepseek", "gemini", "codex"],
            papeis={"juiz": "deepseek", "sintetizador": "claude"},
            rodadas_max=2,
        )
        self.assertIn("Nenhuma voz", r.veredito.texto)
        self.assertTrue(all(not p.presente for p in r.participacao))


if __name__ == "__main__":
    unittest.main()
