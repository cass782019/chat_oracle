"""Testes da API do Chat Oracle (feature 005).

Usa TestClient + vozes fake (register_adapter). Banco em arquivo temporário
(CHAT_ORACLE_DB) para que as conexões por-thread/handler vejam os mesmos dados.

Roda: python -m unittest tests.test_api  (a partir de backend/)
"""

from __future__ import annotations

import importlib
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))


class _Fake:
    def __init__(self, voz, resposta):
        self.voz = voz
        self.resposta = resposta

    def call(self, prompt, params=None):
        return self.resposta, 2


def _parse_sse(text):
    """Devolve lista de (event, data_dict) a partir do corpo SSE."""
    out = []
    for bloco in text.split("\n\n"):
        ev = re.search(r"^event: (.+)$", bloco, re.M)
        da = re.search(r"^data: (.+)$", bloco, re.M)
        if ev and da:
            try:
                out.append((ev.group(1).strip(), json.loads(da.group(1))))
            except json.JSONDecodeError:
                out.append((ev.group(1).strip(), {}))
    return out


class TestApi(unittest.TestCase):
    def setUp(self):
        fd, self.dbpath = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.environ["CHAT_ORACLE_DB"] = self.dbpath

        import gateway_ias
        from gateway_ias.models import Voz
        gateway_ias.register_adapter(Voz.CLAUDE, _Fake(Voz.CLAUDE, "VEREDITO FINAL"))
        gateway_ias.register_adapter(Voz.DEEPSEEK, _Fake(Voz.DEEPSEEK, '{"consenso": false, "conflitos": []}'))
        gateway_ias.register_adapter(Voz.GEMINI, _Fake(Voz.GEMINI, "g"))
        gateway_ias.register_adapter(Voz.CODEX, _Fake(Voz.CODEX, "c"))

    def tearDown(self):
        import gateway_ias
        importlib.reload(gateway_ias)
        os.environ.pop("CHAT_ORACLE_DB", None)
        try:
            os.remove(self.dbpath)
        except OSError:
            pass

    def _client(self):
        from fastapi.testclient import TestClient
        from api.app import app
        return TestClient(app)

    def test_stream_emite_eventos_e_persiste(self):
        client = self._client()
        resp = client.get("/debate/stream", params={
            "pergunta": "A ou B?",
            "vozes": "claude,deepseek,gemini,codex",
            "juiz": "deepseek",
            "sintetizador": "claude",
            "rodadas_max": 2,
        })
        self.assertEqual(resp.status_code, 200)
        frames = _parse_sse(resp.text)
        nomes = [n for n, _ in frames]
        self.assertIn("debate_iniciado", nomes)
        self.assertIn("evento", nomes)
        self.assertIn("veredito", nomes)
        self.assertIn("fim", nomes)

        # debate_id do primeiro frame e recuperação via GET /debate/{id}
        debate_id = next(d["debate_id"] for n, d in frames if n == "debate_iniciado")
        got = client.get(f"/debate/{debate_id}")
        self.assertEqual(got.status_code, 200)
        body = got.json()
        self.assertGreater(len(body["eventos"]), 0)
        self.assertEqual(len(body["participacao"]), 4)
        self.assertTrue(body["veredito"]["texto"].startswith("VEREDITO FINAL"))

    def test_debate_inexistente_404(self):
        client = self._client()
        self.assertEqual(client.get("/debate/99999").status_code, 404)

    def test_conversas_lista(self):
        client = self._client()
        # roda um debate para criar uma conversa
        client.get("/debate/stream", params={"pergunta": "P", "vozes": "claude", "rodadas_max": 1})
        convs = client.get("/conversas").json()
        self.assertGreaterEqual(len(convs), 1)


if __name__ == "__main__":
    unittest.main()
