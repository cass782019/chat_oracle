"""Testes do gateway_ias — 5 cenários Gherkin com adapters mockados (sem rede).

Roda: python -m unittest tests.test_gateway_ias  (a partir de backend/)
"""

from __future__ import annotations

import sys
import time
import unittest
from pathlib import Path

_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

import gateway_ias  # noqa: E402
from gateway_ias.base import AdapterError, VoiceAdapter  # noqa: E402
from gateway_ias.models import StatusVoz, Voz  # noqa: E402


class _FakeOk(VoiceAdapter):
    def __init__(self, voz):
        self.voz = voz

    def call(self, prompt, params=None):
        return f"resposta de {self.voz.value}", 7


class _FakeSemAuth(VoiceAdapter):
    def __init__(self, voz):
        self.voz = voz

    def call(self, prompt, params=None):
        raise AdapterError(StatusVoz.SEM_AUTH, "sem chave")


class _FakeLento(VoiceAdapter):
    def __init__(self, voz):
        self.voz = voz

    def call(self, prompt, params=None):
        time.sleep(2)
        return "tarde demais", 0


class _FakeTransiente(VoiceAdapter):
    """Falha transitória nas 2 primeiras vezes, depois funciona."""

    def __init__(self, voz):
        self.voz = voz
        self.tentativas = 0

    def call(self, prompt, params=None):
        self.tentativas += 1
        if self.tentativas <= 1:
            raise AdapterError(StatusVoz.ERRO_API, "429", transient=True)
        return "ok apos retry", 1


class TestGatewayIas(unittest.TestCase):
    def tearDown(self):
        # restaura registry padrão entre testes
        import importlib
        importlib.reload(gateway_ias)

    # Cenário 1: invocação uniforme de uma voz
    def test_invocacao_uniforme(self):
        gateway_ias.register_adapter(Voz.CLAUDE, _FakeOk(Voz.CLAUDE))
        r = gateway_ias.invoke("claude", "oi")
        self.assertEqual(r.status, StatusVoz.EXECUTOU)
        self.assertIn("claude", r.texto)
        self.assertEqual(r.tokens, 7)

    # Cenário 2: voz sem credencial não derruba o gateway
    def test_sem_auth_nao_derruba(self):
        gateway_ias.register_adapter(Voz.DEEPSEEK, _FakeSemAuth(Voz.DEEPSEEK))
        r = gateway_ias.invoke("deepseek", "oi")
        self.assertEqual(r.status, StatusVoz.SEM_AUTH)
        self.assertEqual(r.texto, "")

    # Cenário 3: timeout de uma voz
    def test_timeout(self):
        gateway_ias.register_adapter(Voz.GEMINI, _FakeLento(Voz.GEMINI))
        r = gateway_ias.invoke("gemini", "oi", timeout_s=0.2)
        self.assertEqual(r.status, StatusVoz.TIMEOUT)

    # Cenário 4: isolamento de falha entre vozes (invoke_many)
    def test_isolamento_de_falha(self):
        gateway_ias.register_adapter(Voz.CLAUDE, _FakeOk(Voz.CLAUDE))
        gateway_ias.register_adapter(Voz.DEEPSEEK, _FakeOk(Voz.DEEPSEEK))
        gateway_ias.register_adapter(Voz.GEMINI, _FakeOk(Voz.GEMINI))
        gateway_ias.register_adapter(Voz.CODEX, _FakeSemAuth(Voz.CODEX))
        resultados = gateway_ias.invoke_many(
            ["claude", "deepseek", "gemini", "codex"], "oi"
        )
        por_voz = {r.voz: r.status for r in resultados}
        self.assertEqual(por_voz[Voz.CLAUDE], StatusVoz.EXECUTOU)
        self.assertEqual(por_voz[Voz.DEEPSEEK], StatusVoz.EXECUTOU)
        self.assertEqual(por_voz[Voz.GEMINI], StatusVoz.EXECUTOU)
        self.assertEqual(por_voz[Voz.CODEX], StatusVoz.SEM_AUTH)

    # Cenário 5: erro transitório dispara retry e depois sucede
    def test_retry_em_erro_transitorio(self):
        fake = _FakeTransiente(Voz.DEEPSEEK)
        gateway_ias.register_adapter(Voz.DEEPSEEK, fake)
        # backoff real tornaria o teste lento; usamos o adapter que sucede na 2a.
        import gateway_ias.executor as ex
        orig = ex.BACKOFF_BASE_S
        ex.BACKOFF_BASE_S = 0.0
        try:
            r = gateway_ias.invoke("deepseek", "oi")
        finally:
            ex.BACKOFF_BASE_S = orig
        self.assertEqual(r.status, StatusVoz.EXECUTOU)
        self.assertGreaterEqual(fake.tentativas, 2)


if __name__ == "__main__":
    unittest.main()
