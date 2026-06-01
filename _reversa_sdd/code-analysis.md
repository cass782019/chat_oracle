# Code Analysis — chat_oracle (código existente)

> Gerado por reversa-archaeologist em 2026-06-01. Nível: essencial.
> Escala: 🟢 CONFIRMADO (lido do código) · 🟡 INFERIDO · 🔴 LACUNA.
> Escopo: `proxyclaude/` e `adversarial-harness/`. Não cobre os componentes
> forward do Chat Oracle (ainda não implementados).

---

## Módulo 1: proxyclaude

### 1.1 Propósito 🟢

Proxy HTTP local **compatível com a API OpenAI** que roteia requisições para o
Claude Code CLI (autenticado por OAuth na assinatura Pro/Max) através do
`claude-agent-sdk`. Entrega "uma voz Claude sem custo de API". Núcleo em
`proxyclaude/server.py`.

### 1.2 Fluxo de controle 🟢

**Endpoints (FastAPI, `server.py`):**

| Função | Rota | Retorno |
|--------|------|---------|
| `root()` | `GET /` | metadados do servidor |
| `list_models()` | `GET /v1/models` | lista de `AVAILABLE_MODELS` |
| `chat_completions(request)` | `POST /v1/chat/completions` | `ChatResponse` ou `StreamingResponse` |
| `health()` | `GET /health` | `{status, default_model}` |

**`chat_completions` (caminho não-stream):**
1. Se `request.stream` → delega a `_stream_completion` via `StreamingResponse` (SSE).
2. Concatena mensagens: `system` vira `system_prompt`; `user` e `assistant` viram `user_parts` (assistant prefixado com `[Previous assistant response]:`).
3. Erro 400 se não houver mensagem de usuário.
4. Valida `model` contra `AVAILABLE_MODELS`; fora da lista cai para `DEFAULT_MODEL`.
5. **Workaround F009** (ver 1.3): se `system_prompt` tem `\n` ou > 25000 chars, grava em tempfile e usa `{"type":"file","path":...}`.
6. Chama o SDK em **thread isolada** via `loop.run_in_executor` + `asyncio.run` interno.
7. Erro 500 em exceção do SDK; sempre apaga o tempfile no `finally`.
8. Junta os blocos de texto; resposta vazia vira `"(empty response)"`.

**`_stream_completion` (SSE):** emite frames `chat.completion.chunk` — primeiro `{"role":"assistant"}`, depois um frame por bloco de texto, e fecha com `finish_reason:"stop"` + `data: [DONE]`.

### 1.3 Algoritmos e workarounds não-triviais 🟢

- **F009 — system_prompt via tempfile:** o CLI `claude` no Windows **trava no handshake do canal de controle** quando o `system_prompt` é passado como argv (`--system-prompt`) e contém newlines. O caminho `--system-prompt-file` funciona em ~4s. Por isso usa tempfile sempre que há `\n` no prompt, ou quando excede ~25k (limite de ~32k da linha de comando do Windows). 🟢
- **Thread isolada para o SDK:** o SDK + CLI trava com "Control request timeout: initialize" quando chamado dentro do event loop do uvicorn (ProactorEventLoop no Windows interage mal com subprocess/pipes). A chamada roda em thread própria com `asyncio.run()`. 🟢
- **Resolução do CLI (`_resolve_cli_path`):** ordem `CLAUDE_CLI_PATH` (env) → `shutil.which("claude")` (PATH) → caminho WinGet conhecido → `None` (SDK usa binário bundled). 🟢
- **Isolamento do SDK:** `setting_sources=[]` e `skills=[]` para não descobrir `.claude/settings.json`/`CLAUDE.md` e acelerar o initialize; `max_turns=1`, `allowed_tools=[]`. 🟢

### 1.4 Estruturas de dados (dicionário embutido) 🟢

| Entidade | Campo | Tipo | Default | Observação |
|----------|-------|------|---------|------------|
| ChatMessage | role | str | — | system / user / assistant |
| ChatMessage | content | str | — | texto |
| ChatRequest | model | str | `claude-opus-4-6` | validado contra AVAILABLE_MODELS |
| ChatRequest | messages | list[ChatMessage] | `[]` | — |
| ChatRequest | temperature | float? | 1.0 | repassado |
| ChatRequest | max_tokens | int? | 4096 | repassado |
| ChatRequest | stream | bool | false | ativa SSE |
| Choice | index | int | 0 | — |
| Choice | message | ChatMessage | — | resposta |
| Choice | finish_reason | str | `stop` | — |
| Usage | prompt_tokens / completion_tokens / total_tokens | int | 0 | **não computado de verdade** (sempre 0) 🟡 |
| ChatResponse | id | str | `chatcmpl-<uuid12>` | — |
| ChatResponse | object | str | `chat.completion` | — |
| ChatResponse | created | int | epoch | — |
| ChatResponse | model / choices / usage | — | — | — |

**Constantes de domínio:** `AVAILABLE_MODELS` = opus-4-6 / sonnet-4-6 / haiku-4-5; `DEFAULT_MODEL` = `claude-opus-4-6`. Porta via env `PORT` (default 8000).

### 1.5 Arquivos auxiliares 🟡

- `webui.py` (609 linhas) — interface web (não inspecionada em profundidade neste nível).
- `diag_chars.py`, `diag_file.py`, `diag_real.py`, `diag_sdk.py` — diagnósticos que sustentaram o workaround F009.
- `example_client.py`, `test_proxy.py` — exemplos e teste do proxy.

---

## Módulo 2: adversarial-harness

### 2.1 Propósito 🟢

Orquestrador **bash** de revisão adversarial multi-agente, instalado como **Stop
hook** do Claude Code. Ao fim de cada turno, dispara reviewers em paralelo
(Codex, Gemini, DeepSeek, DeepSeek-QA, slot Reversa), agrega por severidade e
bloqueia o turno (`exit 2`) só quando há bloqueador real. Núcleo em
`payload/scripts/adversarial_review.sh` + `aggregate.jq`.

### 2.2 Fluxo de controle 🟢 (`adversarial_review.sh`)

1. **Fail-safe global:** `trap ERR/EXIT → exit 0`. Garantia central: **nunca trava o Claude Code**; qualquer erro de infra vira `exit 0` silencioso (`panic.txt`).
2. **Carrega libs:** `locate_tools.sh`, `opt_in_check.sh`, `reviewer_runners.sh`; lib ausente → panic exit 0.
3. **`ensure_tools_path`:** re-descobre `jq/codex/gemini/curl` (PATH pode estar stale no hook).
4. **Dependências duras:** `jq` e `git` obrigatórios; `aggregate.jq` presente.
5. **Gates (skip = exit 0):**
   - opt-in: exige `.adversarial-review.yml` no repo (ou `CLAUDE_ADVERSARIAL_REVIEW=1`);
   - é repositório git;
   - `git diff HEAD` (ou `--cached`) não-vazio;
   - **size gate (soft):** diff fora de `[SIZE_MIN=10, SIZE_MAX=2000]` → `DEEPSEEK_ONLY=1` (só DeepSeek + DeepSeek-QA rodam; codex/gemini/reversa ficam `skipped_size_gate`);
   - throttle: pulou se rodou nos últimos `THROTTLE_SECS=30`.
6. **Fan-out paralelo:** dispara cada reviewer como processo em background (`&`), guardando PIDs.
7. **Watchdog:** após `WATCHDOG_SECS=180`, mata reviewers vivos (`kill -9`) e marca `.watchdog_fired`; reviewers mortos viram `failed_timeout`.
8. **Sanitização:** cada saída ausente/JSON inválido vira `{findings:[], reviewers_ran:[{status:"failed_parse"}]}`.
9. **Agrega** via `jq -s -f aggregate.jq`; agregador falho → fail-safe `pass`.
10. **Resposta:** `decision=block` → emite JSON de bloqueio + `exit 2`; senão `pass` + `exit 0`.

### 2.3 Algoritmo de agregação (regra de negócio central) 🟢 (`aggregate.jq`)

- **`collect`:** achata os findings de todos os reviewers, anotando `source`.
- **`annotate`:** agrupa por `(file, line, category)`; grupo com **≥2 reviewers** → `confidence: "consensus"`, senão `"solo"`.
- **`decide`:** decisão = `block` se houver **qualquer** finding `severity=block`, **ou** se houver **consenso** (≥2) com `warn`/`block` no mesmo ponto; caso contrário `pass`.
- **Política SOLO vs CONSENSO:** um `block` solo ainda bloqueia (default seguro), mas o `reason` marca `[SOLO ... ADJUDIQUE]` para o Claude verificar em vez de obedecer cego; `[CONSENSO block]` é alta confiança.
- **`reviewers_ran`:** consolida o status de cada reviewer (`ran`, `skipped_*`, `failed_*`), tornando visível quem participou.

### 2.4 Estruturas de dados (dicionário embutido) 🟢

| Entidade | Campo | Tipo | Observação |
|----------|-------|------|------------|
| Finding | file | str | caminho do achado |
| Finding | line | int? | linha (pode faltar) |
| Finding | category | str | chave de agrupamento |
| Finding | severity | enum | `block` / `warn` / `info` |
| Finding | rationale | str | justificativa |
| Finding | source/confidence | str | injetados pela agregação (`consensus`/`solo`) |
| ReviewerRan | reviewer | str | codex/gemini/deepseek/deepseek-qa/reversa |
| ReviewerRan | status | enum | ran, skipped_no_cli, skipped_no_auth, skipped_quota_cooldown, skipped_size_gate, failed_api, failed_quota, failed_context_overflow, failed_timeout, failed_parse |
| Verdict | decision | enum | `block` / `pass` |
| Verdict | summary / reason / reviewers_ran / all_findings | — | saída agregada |

**Tunables (env):** `ADV_SIZE_MIN=10`, `ADV_SIZE_MAX=2000`, `ADV_THROTTLE_SECS=30`, `ADV_WATCHDOG_SECS=180`, `ADV_MAX_RETRIES`, `ADV_BACKOFF_BASE`, `ADV_COOLDOWN_SECS`.

### 2.5 Resolução de credencial DeepSeek 🟢

Ordem de precedência (README + runners): `DEEPSEEK_API_KEY` (env) → `~/.claude/.adversarial.env` → `~/.continue/config.yaml` (primeira entrada `provider: deepseek`). Opcionais: `DEEPSEEK_MODEL` (default `deepseek-chat`), `DEEPSEEK_API_BASE` (default `https://api.deepseek.com/v1`). **Esta é a fonte direta do componente forward `secrets-config`.**

### 2.6 Tratamento de erro / resiliência 🟢

- Erro transitório (429/5xx/rede): retry com backoff até 2x → `failed_api`.
- Erro de auth (401/403): sem retry → `failed_api`.
- Quota esgotada: sem retry → `failed_quota` + marker de **cooldown 6h**; cooldown ativo → `skipped_quota_cooldown`.
- Contexto estourado: `failed_context_overflow`.
- Todos os reviewers falharem: verdict `pass`, summary marca "nenhum reviewer rodou".

---

## Resumo para os próximos agentes

- **Entidades de domínio confirmadas:** ChatMessage/Request/Response, Choice, Usage (proxyclaude); Finding, ReviewerRan, Verdict (harness). Total: 8.
- **Regras de negócio centrais** (para o Detetive): degradação graciosa nunca trava; consenso ≥2 = alta confiança; size gate soft; precedência de credencial; F009 (tempfile/thread).
- **Sem banco de dados.** Estado é efêmero (proxy) ou em arquivos `/tmp` e logs (harness).
- **Lacuna 🔴:** `Usage` do proxy reporta tokens sempre 0 (não computa consumo real).
