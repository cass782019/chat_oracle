# Onboarding: secrets-config

> Feature: `001-secrets-config` — passo a passo para testar pela primeira vez.
> Data: 2026-06-01

## Pré-requisitos

- Python 3.10+ (a máquina já tem 3.13).
- Acesso de leitura a `~/.claude/.adversarial.env` (já existe, do harness).

## Passo a passo

1. **Garanta as chaves no arquivo fora do repo.** Confirme que
   `~/.claude/.adversarial.env` contém ao menos:
   ```
   DEEPSEEK_API_KEY=sk-...
   ```
   (Não versionar este arquivo. Ele vive fora do repositório, no home.)

2. **Suba o módulo num REPL.** Importe o `secrets_config` e resolva uma chave:
   ```python
   from secrets_config import get_secret
   print(get_secret("DEEPSEEK_API_KEY").estado)   # esperado: presente
   ```

3. **Teste a precedência (env vence o arquivo).** Defina a variável de ambiente
   com um valor diferente e confirme que ela prevalece:
   ```
   # PowerShell
   $env:DEEPSEEK_API_KEY = "sk-da-env"
   ```
   ```python
   print(get_secret("DEEPSEEK_API_KEY").origem)   # esperado: ambiente
   ```

4. **Teste a ausência sem travar.** Peça uma chave que não existe em nenhuma
   fonte:
   ```python
   r = get_secret("BRAVE_API_KEY")
   print(r.estado)    # esperado: ausente
   print(r.valor)     # esperado: None
   ```
   O processo deve continuar de pé.

5. **Verifique o mascaramento em log.** Acione a inicialização com log ligado e
   confirme que o valor da chave NÃO aparece — apenas a forma mascarada
   (ex.: `sk-***…cd`).

6. **Teste arquivo malformado.** Adicione uma linha inválida ao `.env`
   (ex.: `LINHA SEM IGUAL`) e confirme que o módulo emite aviso, ignora a linha
   e ainda resolve as demais chaves.

## Resultado esperado

- Chave presente resolve com `origem` correta.
- Variável de ambiente tem precedência sobre o arquivo.
- Chave ausente retorna `estado = ausente` sem crash.
- Nenhum valor sensível aparece em log.
- Arquivo malformado não derruba a resolução.

## Como reverter

Remover/limpar a variável de ambiente de teste:
```
# PowerShell
Remove-Item Env:DEEPSEEK_API_KEY
```
O arquivo `~/.claude/.adversarial.env` permanece intocado.
