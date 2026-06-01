"""Smoke manual (T014): resolve DEEPSEEK_API_KEY de ~/.claude/.adversarial.env.

Proxy do consumo futuro pelo gateway-ias. NÃO imprime o valor da chave — só o
estado e a origem, com mascaramento ativo.

Uso:  python backend/tests/smoke_secrets.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import secrets_config  # noqa: E402


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    secrets_config.init_logging()

    chave = secrets_config.get_secret("DEEPSEEK_API_KEY")
    print(f"DEEPSEEK_API_KEY -> estado={chave.estado.value} origem={chave.origem.value}")
    print(f"DEEPSEEK_MODEL    -> {secrets_config.get_param('DEEPSEEK_MODEL')}")
    print(f"DEEPSEEK_API_BASE -> {secrets_config.get_param('DEEPSEEK_API_BASE')}")

    # Observabilidade: presença/ausência sem expor valor.
    secrets_config.log_presenca(["DEEPSEEK_API_KEY", "BRAVE_API_KEY"])

    # Smoke considera sucesso se o módulo resolveu sem lançar exceção.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
