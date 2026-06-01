"""Testes do memoria_sqlite — 5 cenários Gherkin + integração e2e.

Roda: python -m unittest tests.test_memoria_sqlite  (a partir de backend/)
"""

from __future__ import annotations

import importlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

import memoria_sqlite as mem  # noqa: E402
from memoria_sqlite.sink import SqliteSink  # noqa: E402

import gateway_ias  # noqa: E402
from gateway_ias.base import VoiceAdapter  # noqa: E402
from gateway_ias.models import Voz  # noqa: E402

import orquestrador_debate as od  # noqa: E402
from orquestrador_debate.models import Evento, ParticipacaoVoz, TipoEvento, Veredito  # noqa: E402


class _Fake(VoiceAdapter):
    def __init__(self, voz, resposta):
        self.voz = voz
        self.resposta = resposta

    def call(self, prompt, params=None):
        return self.resposta, 2


class TestMemoriaSqlite(unittest.TestCase):
    def tearDown(self):
        importlib.reload(gateway_ias)

    # Cenário: persistir via sink e recuperar
    def test_persistir_e_recuperar(self):
        db = mem.init(":memory:")
        conv = mem.criar_conversa(db, "Sessão A", tags="pesquisa")
        deb = mem.criar_debate(db, conv, "A ou B?", ["claude", "deepseek"], {"juiz": "deepseek"}, 2)
        sink = SqliteSink(db, deb)
        sink.on_event(Evento(rodada=1, tipo=TipoEvento.PROPOSTA, conteudo="proposta", voz="claude", status_voz="executou"))
        sink.on_event(Evento(rodada=2, tipo=TipoEvento.CRITICA, conteudo="critica", voz="deepseek", status_voz="executou"))
        sink.on_event(Evento(rodada=2, tipo=TipoEvento.VEREDITO, conteudo="veredito final", voz=None, status_voz=None))
        carregado = mem.carregar_debate(db, deb)
        self.assertEqual(len(carregado["eventos"]), 3)
        self.assertEqual(carregado["eventos"][0]["tipo"], "proposta")
        self.assertEqual(carregado["eventos"][-1]["tipo"], "veredito")
        self.assertEqual(carregado["pergunta"], "A ou B?")

    # Cenário: participação e veredito persistem
    def test_participacao_e_veredito(self):
        db = mem.init(":memory:")
        conv = mem.criar_conversa(db, "S")
        deb = mem.criar_debate(db, conv, "P", ["claude", "codex"], {}, 2)
        mem.salvar_participacao(db, deb, [
            ParticipacaoVoz(voz="claude", presente=True, ultimo_status="executou"),
            ParticipacaoVoz(voz="codex", presente=False, ultimo_status="sem_auth", motivo="sem_auth"),
        ])
        mem.salvar_veredito(db, deb, Veredito(texto="X", consenso=True, conflitos=[{"tema": "t"}]))
        c = mem.carregar_debate(db, deb)
        por_voz = {p["voz"]: p["presente"] for p in c["participacao"]}
        self.assertEqual(por_voz["claude"], 1)
        self.assertEqual(por_voz["codex"], 0)
        self.assertEqual(c["veredito"]["texto"], "X")
        self.assertEqual(c["veredito"]["consenso"], 1)

    # Cenário: integridade referencial em cascata
    def test_cascata(self):
        db = mem.init(":memory:")
        conv = mem.criar_conversa(db, "S")
        deb = mem.criar_debate(db, conv, "P", ["claude"], {}, 1)
        mem.inserir_evento(db, deb, 1, "proposta", "x", voz="claude")
        mem.remover_conversa(db, conv)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM debate").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM evento").fetchone()[0], 0)

    # Cenário: migração idempotente
    def test_migracao_idempotente(self):
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        try:
            db1 = mem.init(path)
            db1.close()
            db2 = mem.init(path)  # não deve falhar
            tabelas = [r[0] for r in db2.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()]
            for t in ("conversa", "debate", "evento", "fonte", "participacao", "veredito"):
                self.assertIn(t, tabelas)
            db2.close()
        finally:
            os.remove(path)

    # Cenário (e2e): run_debate + SqliteSink persiste o debate inteiro
    def test_e2e_run_debate(self):
        gateway_ias.register_adapter(Voz.CLAUDE, _Fake(Voz.CLAUDE, "VEREDITO FINAL"))
        gateway_ias.register_adapter(Voz.DEEPSEEK, _Fake(Voz.DEEPSEEK, '{"consenso": false, "conflitos": []}'))
        gateway_ias.register_adapter(Voz.GEMINI, _Fake(Voz.GEMINI, "g"))
        gateway_ias.register_adapter(Voz.CODEX, _Fake(Voz.CODEX, "c"))

        db = mem.init(":memory:")
        conv = mem.criar_conversa(db, "E2E")
        vozes = ["claude", "deepseek", "gemini", "codex"]
        papeis = {"juiz": "deepseek", "sintetizador": "claude"}
        deb = mem.criar_debate(db, conv, "A ou B?", vozes, papeis, 2)
        sink = SqliteSink(db, deb)
        r = od.run_debate("A ou B?", vozes, papeis, 2, sink=sink)
        mem.salvar_participacao(db, deb, r.participacao)
        mem.salvar_veredito(db, deb, r.veredito)

        c = mem.carregar_debate(db, deb)
        self.assertGreater(len(c["eventos"]), 0)
        self.assertEqual(len(c["participacao"]), 4)
        self.assertTrue(c["veredito"]["texto"].startswith("VEREDITO FINAL"))


if __name__ == "__main__":
    unittest.main()
