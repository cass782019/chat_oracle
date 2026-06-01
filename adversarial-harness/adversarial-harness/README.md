# Adversarial Review Harness

Pipeline de revisão adversarial multi-agente para Claude Code. O Claude Code
age como orquestrador: ao final de cada turno, um Stop hook dispara **Codex CLI**
e **Gemini CLI** em paralelo como revisores adversariais, agrega os achados com
política de severidade explícita e, havendo bloqueadores, devolve a decisão pro
próprio Claude Code resolver no turno seguinte.

- **Codex** (CLI) foca em regressão local e contratos implícitos.
- **Gemini** (CLI) foca em impacto cross-file via janela longa.
- **DeepSeek** (API direta) revisa o diff inline — lógica/contrato/regressão visíveis no próprio diff. Lê a key de `~/.claude/.adversarial.env`, `DEEPSEEK_API_KEY` ou da config do Continue (`~/.continue/config.yaml`).
- **DeepSeek-QA** (API direta) atua como QA — ataca lacunas de teste: mudança sem teste, edge cases não cobertos, asserts fracos, contrato não verificado. Mesma key do DeepSeek.
- **Reversa** (slot futuro) entra como validador de spec quando disponível.

Tudo é instalado no nível do usuário (`~/.claude/`), uma vez. É **opt-in por
projeto**: só roda onde existir o arquivo sentinela `.adversarial-review.yml`.

---

## Instalação

### Pré-requisitos

| Dependência | Obrigatória | Se faltar |
|---|---|---|
| `bash`, `git`, `claude` | sim | installer aborta |
| `jq` | sim | installer tenta auto-instalar (winget/scoop/brew/apt/dnf/pacman) |
| `codex` | não | reviewer vira no-op gracioso |
| `gemini` | não | reviewer vira no-op gracioso |
| `curl` + key DeepSeek | não | reviewer DeepSeek vira no-op se faltar |
| `reversa` | não | slot futuro, no-op |

### Configurar o reviewer DeepSeek

O reviewer DeepSeek usa a API direta (não precisa de CLI). A key é resolvida
nesta ordem:

1. variável de ambiente `DEEPSEEK_API_KEY`
2. `~/.claude/.adversarial.env` (criado pelo installer — preencha `DEEPSEEK_API_KEY=`)
3. `~/.continue/config.yaml` — primeira entrada `provider: deepseek` com `apiKey`
   (assim o harness reaproveita a config do Continue/VSCode automaticamente)

Opcionais no `.adversarial.env`: `DEEPSEEK_MODEL` (default `deepseek-chat`),
`DEEPSEEK_API_BASE` (default `https://api.deepseek.com/v1`).

### Linux / macOS / Git-Bash

```bash
cd adversarial-harness
bash install.sh
```

### Windows (PowerShell)

```powershell
cd adversarial-harness
.\install.ps1
```

O `install.ps1` localiza o git-bash automaticamente e delega pro `install.sh`.
Se não houver git-bash: `winget install Git.Git`.

### Flags do installer

| Flag | Efeito |
|---|---|
| `--dry-run` | mostra o que faria, não escreve nada |
| `--force` | sobrescreve arquivos do payload mesmo se diferentes |
| `--no-smoke` | pula o smoke test final |
| `--uninstall` | remove o Stop hook + payload (mantém backups e logs) |
| `--help` | ajuda |

PowerShell: `-DryRun`, `-Force`, `-NoSmoke`, `-Uninstall`, `-Help`.

O installer é **idempotente**: rodar 2x não duplica o hook nem corrompe o
`settings.json`. Cada alteração no `settings.json` gera backup `*.bak.<timestamp>`.

### Usar em outro PC

Copie a pasta `adversarial-harness/` inteira (pendrive, git clone, zip) e rode
o installer. É self-contained — não baixa nada da rede além do `jq` se faltar.

---

## Uso

### Ativar num projeto

```bash
cd /caminho/do/projeto
touch .adversarial-review.yml
```

A partir daí, todo fim-de-turno do Claude Code nesse projeto dispara a revisão.

### Rodar manualmente

Dentro de uma sessão do Claude Code:

```
/adversarial-review
```

Ignora opt-in e throttle. Ou via shell, em qualquer projeto:

```bash
CLAUDE_ADVERSARIAL_REVIEW=1 bash ~/.claude/scripts/adversarial_review.sh < /dev/null
```

### Logs

Cada execução cria `~/.claude/logs/adversarial/<timestamp>/`:

| Arquivo | Conteúdo |
|---|---|
| `verdict.json` | decisão final agregada + `reviewers_ran` (status de cada reviewer) |
| `codex.json` `gemini.json` `reversa.json` | saídas individuais |
| `hook_input.json` | metadata do turno do Claude |
| `*.raw` `*.err` | saídas cruas (debug) |
| `skipped.txt` / `passed.txt` / `panic.txt` | motivo da terminação |

### Desativar

```bash
bash install.sh --uninstall          # remove hook + payload
# ou temporário:
mv ~/.claude/settings.json ~/.claude/settings.json.disabled
```

### Tunables

| Onde | O quê |
|---|---|
| `~/.claude/scripts/aggregate.jq` | política de severidade / consenso |
| `~/.claude/prompts/*.md` | prompts adversariais e schema |
| topo de `adversarial_review.sh` | `ADV_SIZE_MIN/MAX`, `ADV_THROTTLE_SECS`, `ADV_WATCHDOG_SECS` |
| topo de `lib/reviewer_runners.sh` | `ADV_MAX_RETRIES`, `ADV_BACKOFF_BASE`, `ADV_COOLDOWN_SECS` |

---

## Gates (quando NÃO roda)

| Gate | Condição de skip | Escopo |
|---|---|---|
| Opt-in | sem `.adversarial-review.yml` na raiz do repo e sem `CLAUDE_ADVERSARIAL_REVIEW=1` | tudo |
| Não-repo | diretório não é repositório git | tudo |
| Diff vazio | `git diff HEAD` (ou staged) sem mudanças | tudo |
| Tamanho (soft) | diff < 10 linhas ou > 2000 linhas | **só codex/gemini/reversa** — deepseek + deepseek-qa rodam sempre |
| Throttle | rodou nos últimos 30s | tudo |

Skips de escopo "tudo" = `exit 0` silencioso, registrado em `skipped.txt`. Nunca trava o turno.
Gate de tamanho fora de range = registrado em `size_gate.txt`; a rodada acontece (DeepSeek + DeepSeek-QA), só os reviewers caros (codex/gemini/reversa) ficam de fora com status `skipped_size_gate`.

---

## Tratamentos de exceção

Princípio central: **o orquestrador nunca trava o Claude Code**. Qualquer falha
de infra resulta em `exit 0` (turno segue) ou `exit 2` (bloqueio legítimo por
achado real) — jamais um erro não tratado. Erro de API/quota **nunca** vira
`block`.

### Falhas de dependência / ambiente

| Situação | Tratamento |
|---|---|
| `jq` ausente do PATH (winget/scoop não dão shim) | installer faz autodiscovery em locais conhecidos e adiciona ao PATH |
| `jq` realmente não instalado | installer auto-instala via pkg manager do OS |
| `jq` ou `git` ausente em runtime | orquestrador faz `exit 0` + `panic.txt` |
| lib do payload ausente/corrompida | `exit 0` + `panic.txt`, não executa parcial |
| `bash`/`git`/`claude` ausente | installer aborta com hint de instalação |
| CRLF em scripts (pendrive Windows→Linux) | installer normaliza para LF no staging |
| symlink `/tmp/adv_review/CURRENT` falha (privilégio Windows) | fallback para cópia |

### Falhas de reviewer (CLI)

| Situação | Status reportado | Comportamento |
|---|---|---|
| CLI não instalado | `skipped_no_cli` | no-op `{findings:[]}` |
| Sem credencial/auth | `skipped_no_auth` | no-op |
| Prompt file ausente | `failed_parse` | no-op |
| Reviewer travado | `failed_timeout` | watchdog mata em 180s, agregação segue |
| Output não-parseável (exit 0) | `failed_parse` | fallback `{findings:[]}` |
| Arquivo de saída ausente/JSON inválido | `failed_parse` | orquestrador sanitiza antes de agregar |

### Falhas de API

| Situação | Detecção | Tratamento |
|---|---|---|
| Erro transitório (429, 5xx, timeout, rede, DNS) | classificação do stderr | retry até 2x com backoff (2s, 4s); se persistir → `failed_api` |
| Erro de auth (401, 403, invalid api key) | classificação do stderr | sem retry → `failed_api` |
| Erro desconhecido | exit code ≠ 0 | 1 retry de cortesia → `failed_api` |

### Limite de uso / tokens esgotados

| Situação | Detecção | Tratamento |
|---|---|---|
| Quota/limite/crédito esgotado | `insufficient_quota`, `usage limit`, `billing`, `out of credit` | sem retry → `failed_quota`; grava marker de **cooldown 6h** |
| Cooldown ativo (< 6h desde quota esgotada) | marker file | reviewer é pulado direto → `skipped_quota_cooldown` (não desperdiça 180s de watchdog num reviewer morto) |
| Marker de cooldown expirado (> 6h) | timestamp do marker | marker removido, reviewer volta a ser tentado |
| Contexto estourado (diff > janela do modelo) | `context length`, `too many tokens` | sem retry → `failed_context_overflow` (gate de tamanho já pega a maioria antes) |

### Falhas de agregação

| Situação | Tratamento |
|---|---|
| `aggregate.jq` quebra ou produz JSON inválido | fallback `{"decision":"pass","summary":"agg_error..."}` |
| `jq -n` falha no bloco de resposta final | `exit 0` + `passed.txt`, não bloqueia |
| Todos os reviewers falharam/no-op | verdict `pass`, summary marca "nenhum reviewer rodou" — visível no log |

### Falhas do installer

| Situação | Tratamento |
|---|---|
| `settings.json` pré-existente malformado | **aborta** — não sobrescreve nem adivinha; pede correção manual |
| `settings.json` válido | mescla só `.hooks.Stop`, preserva todas as outras chaves, backup antes |
| Re-execução do installer | idempotente — hook não duplica, arquivos iguais são pulados |
| Arquivo do payload já existe e difere | backup `*.bak.<ts>` antes de atualizar |
| Deploy parcial falha | aborta com erro explícito, lista o que falhou |
| Erro de sintaxe num script deployado | verify pós-install detecta via `bash -n` e aborta |

### Visibilidade

Todo reviewer reporta seu status no campo `reviewers_ran` do `verdict.json`:

```
ran                      rodou e produziu output
skipped_no_cli           CLI não instalado
skipped_no_auth          sem credencial
skipped_quota_cooldown   cooldown ativo (quota esgotada recentemente)
skipped_size_gate        diff fora de [ADV_SIZE_MIN, ADV_SIZE_MAX] (só codex/gemini/reversa)
failed_api               erro de API após retries
failed_quota             quota/limite/crédito esgotado
failed_context_overflow  diff grande demais pro modelo
failed_timeout           morto pelo watchdog
failed_parse             output não-parseável ou arquivo inválido
```

Sem isso, uma falha de auth/quota seria silenciosa (você só veria menos
achados). Com `reviewers_ran`, o verdict mostra exatamente quem rodou de verdade
e por que cada reviewer ausente não rodou.

---

## Testes

```bash
bash tests/run_all.sh       # T1-T10, com stubs, determinístico, não custa tokens
bash tests/smoke.sh         # T4 E2E, usa o orquestrador instalado
```

Cobertura: agregador isolado, gates, runners com stub, degradação graciosa,
erros de API (retry/no-retry), quota + cooldown, falso positivo, installer
idempotente.

---

## Estrutura

```
adversarial-harness/
├── install.sh              installer portátil (bash)
├── install.ps1             wrapper Windows
├── VERSION
├── lib/detect.sh           detecção de OS/pkg-manager + autodiscovery de jq
├── payload/                deployado para ~/.claude/
│   ├── scripts/
│   │   ├── adversarial_review.sh    orquestrador (Stop hook)
│   │   ├── aggregate.jq             política de severidade
│   │   └── lib/
│   │       ├── opt_in_check.sh
│   │       └── reviewer_runners.sh  runners + retry/quota/cooldown
│   ├── prompts/            codex / gemini / schema
│   ├── commands/           /adversarial-review
│   └── README-adversarial.md
└── tests/
    ├── smoke.sh            T4 E2E
    └── run_all.sh          T1-T10
```
