"""Parser próprio de arquivos .env (formato CHAVE=valor).

Compatível com o ~/.claude/.adversarial.env reaproveitado do adversarial-harness
(decisão D-03 do roadmap). Regras:
- ignora linhas em branco e comentários iniciados por '#';
- faz trim de chave e valor;
- aceita aspas simples ou duplas opcionais ao redor do valor;
- normaliza CRLF;
- linha malformada (sem '=') gera aviso e é ignorada (EC-02), nunca derruba a
  leitura das demais linhas.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, Union

logger = logging.getLogger("secrets_config.dotenv")


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def parse_text(text: str) -> Dict[str, str]:
    """Faz o parse do conteúdo de um .env e devolve um dict chave→valor."""
    result: Dict[str, str] = {}
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            logger.warning("linha .env malformada ignorada: %r", raw)
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if not key:
            logger.warning("linha .env sem chave ignorada: %r", raw)
            continue
        result[key] = _strip_quotes(value.strip())
    return result


def parse_file(path: Union[str, Path]) -> Dict[str, str]:
    """Lê e faz o parse de um arquivo .env.

    Retorna dict vazio se o arquivo não existir. Propaga apenas erros de IO
    inesperados (ex.: permissão), que o chamador trata como erro_fonte.
    """
    p = Path(path).expanduser()
    if not p.is_file():
        return {}
    text = p.read_text(encoding="utf-8")
    return parse_text(text)
