# Adversarial review harness (global)

Pipeline de revisão adversarial que dispara via Stop hook do Claude Code.
Roda Codex CLI, Gemini CLI e DeepSeek (API direta) em paralelo como revisores
adversariais, agrega os achados via jq com política de severidade explícita, e
devolve bloqueadores pro próprio Claude Code resolver no próximo turno.

Reviewers:
- Codex (CLI): regressão local, contratos implícitos.
- Gemini (CLI): impacto cross-file via janela longa.
- DeepSeek (API): revisa o diff inline — key vem de ~/.claude/.adversarial.env,
  DEEPSEEK_API_KEY ou ~/.continue/config.yaml (config do Continue/VSCode).
- Reversa: slot futuro, no-op até o CLI existir.

Quando reviewers divergem: achado visto por 2+ no mesmo (file,line,category) é
CONSENSO (alta confiança); achado solo é marcado [SOLO] no verdict — ainda
bloqueia, mas o Claude Code adjudica em vez de obedecer cego.

## Como ativar num projeto

```bash
cd /caminho/do/projeto
touch .adversarial-review.yml
```

O hook é global mas só roda em projetos com esse arquivo sentinela na raiz
(ou com `CLAUDE_ADVERSARIAL_REVIEW=1` no env).

## Como rodar manualmente em qualquer projeto

Dentro de uma sessão do Claude Code:

```
/adversarial-review
```

Ou via shell:

```bash
CLAUDE_ADVERSARIAL_REVIEW=1 bash ~/.claude/scripts/adversarial_review.sh < /dev/null
```

## Logs

Cada execução cria `~/.claude/logs/adversarial/<timestamp>/` contendo:
- `verdict.json` — decisão final agregada (inclui `reviewers_ran` com status de cada reviewer)
- `codex.json`, `gemini.json`, `reversa.json` — saídas individuais
- `hook_input.json` — metadata do turno do Claude
- `*.raw`, `*.err` — saídas cruas (debug)

## Gates ativos

- **Opt-in**: só roda se `.adversarial-review.yml` existir na raiz do repo OU `CLAUDE_ADVERSARIAL_REVIEW=1` no env
- **Size**: pula se diff < 10 linhas ou > 2000 linhas
- **Throttle**: pula se rodou nos últimos 30s
- **Timeout total**: 180s (watchdog mata reviewers ainda em execução)

## Tratamento de exceções

| Falha | Comportamento |
|---|---|
| CLI ausente | reviewer vira no-op `{findings:[]}`, status `skipped_no_cli` |
| Auth ausente | no-op, status `skipped_no_auth` |
| Erro de API transitório (429/5xx/rede) | retry até 2x com backoff; se persistir, status `failed_api` |
| Erro de auth (401/403) | sem retry, status `failed_api` |
| Quota/limite/crédito esgotado | sem retry, marca cooldown 6h, status `failed_quota` |
| Cooldown ativo (<6h desde quota esgotada) | pula reviewer, status `skipped_quota_cooldown` |
| Contexto estourado | sem retry, status `failed_context_overflow` |
| Reviewer travado | watchdog mata em 180s, status `failed_timeout` |
| JSON malformado do reviewer | fallback `{findings:[]}`, status `failed_parse` |
| Agregador (jq) quebra | fallback `{decision:pass}` — nunca bloqueia por erro de infra |
| `git diff` falha / não é repo | exit 0 silencioso |
| Todos os reviewers falham | verdict `pass` + summary "nenhum reviewer rodou" |

Erro de API/quota **nunca** vira `block` e **nunca** trava o Claude Code.

## Status possíveis (campo `reviewers_ran` no verdict)

```
ran                      reviewer rodou e produziu output
skipped_no_cli           CLI não instalado
skipped_no_auth          sem credencial
skipped_quota_cooldown   cooldown ativo (quota esgotada recentemente)
skipped_size_gate        diff fora de [ADV_SIZE_MIN, ADV_SIZE_MAX] (só codex/gemini/reversa)
failed_api               erro de API após retries
failed_quota             quota/limite/crédito esgotado
failed_context_overflow  diff grande demais pro modelo
failed_timeout           morto pelo watchdog
failed_parse             output não-parseável
```

## Tunables (edite os arquivos)

- Política de severidade: `~/.claude/scripts/aggregate.jq`
- Prompts: `~/.claude/prompts/*.md`
- Modelos: edite as chamadas `codex exec -m <model>` / `gemini -m <model>` em `lib/reviewer_runners.sh`
- Gates de tamanho/throttle: variáveis no topo de `adversarial_review.sh`
- Retry/cooldown: variáveis no topo de `lib/reviewer_runners.sh`

## Desativar temporariamente

```bash
mv ~/.claude/settings.json ~/.claude/settings.json.disabled
```

Ou rode o installer com `--uninstall` (remove só o bloco Stop + payload, mantém backups).
