"""Testes do secrets_config — cobrem os 5 cenários Gherkin do requirements.

Roda sem pytest:  python -m unittest backend.tests.test_secrets_config
(a partir da raiz do repositório, com backend/ no sys.path)
"""

from __future__ import annotations

import logging
import os
import sys
import tempfile
import unittest
from pathlib import Path

# Garante backend/ no path quando rodado da raiz do repo.
_BACKEND = Path(__file__).resolve().parents[1]
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from secrets_config.masking import SecretMasker, mask_value  # noqa: E402
from secrets_config.models import Estado, Origem  # noqa: E402
from secrets_config.providers import EnvProvider, FileProvider  # noqa: E402
from secrets_config.resolver import Resolver  # noqa: E402


def _write_env(text: str) -> str:
    tf = tempfile.NamedTemporaryFile(
        mode="w", suffix=".env", delete=False, encoding="utf-8"
    )
    tf.write(text)
    tf.close()
    return tf.name


class TestSecretsConfig(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("DEEPSEEK_API_KEY", None)

    # Cenário 1: precedência da variável de ambiente sobre o arquivo
    def test_env_vence_arquivo(self):
        path = _write_env("DEEPSEEK_API_KEY=sk-do-arquivo\n")
        os.environ["DEEPSEEK_API_KEY"] = "sk-da-env"
        resolver = Resolver([EnvProvider(), FileProvider(path)])
        r = resolver.resolve("DEEPSEEK_API_KEY")
        self.assertEqual(r.estado, Estado.PRESENTE)
        self.assertEqual(r.valor, "sk-da-env")
        self.assertEqual(r.origem, Origem.AMBIENTE)

    # Cenário 2: resolução pelo arquivo quando não há variável de ambiente
    def test_resolve_do_arquivo(self):
        path = _write_env("# comentario\nDEEPSEEK_API_KEY = 'sk-do-arquivo'\n")
        resolver = Resolver([EnvProvider(), FileProvider(path)])
        r = resolver.resolve("DEEPSEEK_API_KEY")
        self.assertEqual(r.estado, Estado.PRESENTE)
        self.assertEqual(r.valor, "sk-do-arquivo")
        self.assertEqual(r.origem, Origem.ARQUIVO)

    # Cenário 3: ausência de segredo não trava (estado ausente, valor None)
    def test_ausencia_nao_trava(self):
        resolver = Resolver([EnvProvider(), FileProvider(_write_env(""))])
        r = resolver.resolve("BRAVE_API_KEY")
        self.assertEqual(r.estado, Estado.AUSENTE)
        self.assertIsNone(r.valor)
        self.assertEqual(r.origem, Origem.NENHUMA)

    # Cenário 4: segredo nunca aparece em log (mascaramento)
    def test_segredo_mascarado_em_log(self):
        masker = SecretMasker()
        masker.register("sk-FAKEdeadbeefdeadbeefdeadbeef00cd")
        logger = logging.getLogger("teste.masking")
        logger.addFilter(masker)
        record = logger.makeRecord(
            "teste.masking", logging.INFO, __file__, 0,
            "chave=%s", ("sk-FAKEdeadbeefdeadbeefdeadbeef00cd",), None,
        )
        masker.filter(record)
        self.assertNotIn("sk-FAKEdeadbeefdeadbeefdeadbeef00cd", str(record.args))
        self.assertEqual(mask_value("sk-FAKEdeadbeefdeadbeefdeadbeef00cd"), "sk-***…cd")

    # Cenário 5: arquivo .env malformado é ignorado com aviso, demais chaves resolvem
    def test_arquivo_malformado_nao_derruba(self):
        path = _write_env("LINHA SEM IGUAL\nDEEPSEEK_MODEL=deepseek-chat\n")
        resolver = Resolver([FileProvider(path)])
        r = resolver.resolve("DEEPSEEK_MODEL")
        self.assertEqual(r.estado, Estado.PRESENTE)
        self.assertEqual(r.valor, "deepseek-chat")

    # Extra: get_param cai para o default conhecido
    def test_get_param_default(self):
        resolver = Resolver([FileProvider(_write_env(""))])
        self.assertEqual(resolver.get_param("DEEPSEEK_MODEL"), "deepseek-chat")
        self.assertEqual(
            resolver.get_param("DEEPSEEK_API_BASE"), "https://api.deepseek.com/v1"
        )


if __name__ == "__main__":
    unittest.main()
