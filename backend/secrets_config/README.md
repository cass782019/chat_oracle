# secrets_config

Resolução segura de segredos e configuração do Chat Oracle. Componente de base do
vertical slice (feature `001-secrets-config`). Deriva da RN-08 de
`_reversa_sdd/domain.md` (precedência de credencial do adversarial-harness).

## Uso

```python
from secrets_config import get_secret, get_param, reload, init_logging

init_logging()  # instala o mascaramento de segredos no root logger

chave = get_secret("DEEPSEEK_API_KEY")
if chave.presente:
    usar(chave.valor)            # valor disponível
else:
    desabilitar_provedor()       # chave.estado == 'ausente' — NÃO trava

modelo = get_param("DEEPSEEK_MODEL")        # default: deepseek-chat
base = get_param("DEEPSEEK_API_BASE")       # default: https://api.deepseek.com/v1

reload()  # reavalia a cadeia sem reiniciar o processo
```

## Precedência (do maior para o menor)

1. Variável de ambiente do processo.
2. Arquivo `~/.claude/.adversarial.env` (reaproveitado do harness).
3. Config externa do harness (slot opcional).

O primeiro valor não-vazio encontrado vence.

## Formato do arquivo `.env`

```
# comentário
DEEPSEEK_API_KEY=sk-xxxx
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
```

Comentários (`#`) e linhas em branco são ignorados; aspas ao redor do valor são
opcionais; linha malformada é ignorada com aviso.

## Regras invioláveis

- **Nunca** versione o arquivo de segredos. Ele vive fora do repositório, no home.
- Chaves de API são **mascaradas** em qualquer log (ex.: `sk-***…cd`).
- A ausência de uma chave **não trava** o sistema: o provedor dependente fica
  desabilitado e reporta indisponibilidade.

## Estados de `get_secret`

| Estado | Significado |
|--------|-------------|
| `presente` | valor resolvido (ver `.origem`) |
| `ausente` | nenhuma fonte forneceu a chave |
| `erro_fonte` | falha de IO ao ler uma fonte (ignorada, mas reportada) |

## Não-objetivos do MVP

- Criptografia em repouso do arquivo (roadmap).
- Cofre remoto, rotação automática de chaves, multiusuário.
