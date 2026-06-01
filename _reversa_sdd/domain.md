# Domain — chat_oracle (conhecimento de negócio do código existente)

> Gerado por reversa-detective em 2026-06-01. Nível: essencial.
> Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA.
> Fontes: `_reversa_sdd/code-analysis.md`, `.reversa/context/modules.json`,
> `proxyclaude/` e `adversarial-harness/`.
> **Arqueologia Git:** não realizada — o projeto não é um repositório git
> (sem `.git`). ADRs retroativos por commit ficam como 🔴 LACUNA.

---

## 1. Glossário de domínio

| Termo | Significado | Confiança |
|-------|-------------|-----------|
| Voz / Reviewer | Um modelo de IA participante (codex, gemini, deepseek, deepseek-qa, reversa) | 🟢 |
| Finding | Achado de um reviewer: `(file, line, category, severity, rationale)` | 🟢 |
| Severity | Gravidade do finding: `block`, `warn`, `info` | 🟢 |
| Consenso | ≥2 reviewers com finding no mesmo `(file, line, category)` → alta confiança | 🟢 |
| Solo | Apenas 1 reviewer viu o finding → não corroborado, requer adjudicação | 🟢 |
| Verdict | Decisão agregada do turno: `block` ou `pass` | 🟢 |
| reviewers_ran | Registro do status de participação de cada reviewer | 🟢 |
| Gate | Condição que pula a revisão (opt-in, size, throttle, não-repo, diff vazio) | 🟢 |
| Degradação graciosa | Falha de uma parte não derruba o todo; vira no-op com status | 🟢 |
| Proxy OpenAI-compat | API local que fala o protocolo OpenAI roteando para Claude Pro/Max | 🟢 |
| F009 | Diagnóstico que motivou o workaround de system_prompt via tempfile | 🟢 |

---

## 2. Regras de negócio

### adversarial-harness

1. **RN-01 — O orquestrador nunca trava o Claude Code.** 🟢
   Qualquer erro de infra (jq ausente, lib faltando, git quebrado, agregador
   falho) resulta em `exit 0`. Erro de API/quota jamais vira `block`.
   Fonte: `adversarial_review.sh` (trap ERR→exit 0; agg_error→pass).

2. **RN-02 — Decisão de bloqueio.** 🟢
   `decision = block` se existir **qualquer** finding `severity=block`, **ou** se
   houver **consenso** (≥2 reviewers) com `warn`/`block` no mesmo
   `(file, line, category)`. Caso contrário, `pass`.
   Fonte: `aggregate.jq#decide`.

3. **RN-03 — Confiança por corroboração.** 🟢
   Findings agrupados por `(file, line, category)`: ≥2 fontes → `consensus`;
   1 fonte → `solo`. Um `block` solo ainda bloqueia (default seguro), mas é
   marcado `[SOLO ... ADJUDIQUE]` para verificação humana/Claude, em vez de
   obediência cega.
   Fonte: `aggregate.jq#annotate` e bloco `reason`.

4. **RN-04 — Opt-in por projeto.** 🟢
   A revisão só roda onde existe o sentinela `.adversarial-review.yml` na raiz
   do repo, ou com `CLAUDE_ADVERSARIAL_REVIEW=1`. Sem isso, `exit 0` silencioso.

5. **RN-05 — Size gate é soft.** 🟢
   Diff fora de `[ADV_SIZE_MIN=10, ADV_SIZE_MAX=2000]` linhas faz codex/gemini/
   reversa serem pulados (`skipped_size_gate`), mas **DeepSeek e DeepSeek-QA
   rodam sempre** que o diff tem ao menos 1 linha.

6. **RN-06 — Throttle.** 🟢
   Não roda se rodou nos últimos `ADV_THROTTLE_SECS=30`.

7. **RN-07 — Watchdog.** 🟢
   Reviewer vivo após `ADV_WATCHDOG_SECS=180` é morto e marcado `failed_timeout`;
   a agregação segue com os demais.

8. **RN-08 — Precedência de credencial DeepSeek.** 🟢
   Ordem: variável de ambiente `DEEPSEEK_API_KEY` → `~/.claude/.adversarial.env`
   → `~/.continue/config.yaml` (primeira entrada `provider: deepseek`). Defaults:
   `DEEPSEEK_MODEL=deepseek-chat`, `DEEPSEEK_API_BASE=https://api.deepseek.com/v1`.
   **Esta regra é a semente do componente forward `secrets-config`.**

9. **RN-09 — Política de quota com cooldown.** 🟢
   Quota esgotada → `failed_quota` + marker de cooldown de 6h; durante o
   cooldown o reviewer é pulado (`skipped_quota_cooldown`) sem gastar watchdog.

### proxyclaude

10. **RN-10 — Validação de modelo com fallback.** 🟢
    Modelo fora de `AVAILABLE_MODELS` (opus-4-6, sonnet-4-6, haiku-4-5) cai para
    `DEFAULT_MODEL = claude-opus-4-6`, sem erro.

11. **RN-11 — Exigência de mensagem de usuário.** 🟢
    Sem nenhuma mensagem `role=user`, retorna HTTP 400. Resposta vazia do modelo
    vira o texto `"(empty response)"`.

12. **RN-12 — Workaround F009 (system_prompt).** 🟢
    Se o `system_prompt` contém `\n` ou excede ~25000 chars, é gravado em
    tempfile e passado como arquivo, para contornar o travamento do CLI no
    Windows. O tempfile é sempre removido no `finally`.

13. **RN-13 — Isolamento da chamada do SDK.** 🟢
    A chamada ao `claude-agent-sdk` roda em thread isolada com `asyncio.run()`
    para não travar no event loop do uvicorn (ProactorEventLoop no Windows).

14. **RN-14 — Usage não computa tokens.** 🔴 LACUNA
    `Usage` sempre retorna `prompt_tokens=completion_tokens=total_tokens=0`. O
    consumo real não é medido. Relevante para a métrica de eficiência do Chat
    Oracle (que precisará computar tokens de verdade).

---

## 3. Máquinas de estado

### 3.1 Ciclo de vida do Reviewer 🟢

```mermaid
stateDiagram-v2
    [*] --> pendente
    pendente --> ran: produziu output válido
    pendente --> skipped_no_cli: CLI ausente
    pendente --> skipped_no_auth: sem credencial
    pendente --> skipped_quota_cooldown: cooldown ativo (<6h)
    pendente --> skipped_size_gate: diff fora de [10,2000] (codex/gemini/reversa)
    pendente --> failed_api: erro de API após retries
    pendente --> failed_quota: quota esgotada (+marker cooldown 6h)
    pendente --> failed_context_overflow: diff > janela do modelo
    pendente --> failed_timeout: morto pelo watchdog (180s)
    pendente --> failed_parse: output ausente ou JSON inválido
    ran --> [*]
    skipped_no_cli --> [*]
    skipped_no_auth --> [*]
    skipped_quota_cooldown --> [*]
    skipped_size_gate --> [*]
    failed_api --> [*]
    failed_quota --> [*]
    failed_context_overflow --> [*]
    failed_timeout --> [*]
    failed_parse --> [*]
```

> Princípio: qualquer estado terminal que não seja `ran` é uma **ausência
> graciosa** — não derruba a agregação, só reduz o número de fontes.

### 3.2 Decisão do Verdict 🟢

```mermaid
stateDiagram-v2
    [*] --> coletando
    coletando --> agregando: todos os reviewers terminaram (ou watchdog)
    agregando --> block: há finding block OU consenso(>=2) com warn/block
    agregando --> pass: caso contrário
    agregando --> pass: agregador falhou (fail-safe)
    block --> [*]: exit 2 (turno bloqueado)
    pass --> [*]: exit 0 (turno segue)
```

### 3.3 Requisição do proxyclaude 🟢

```mermaid
stateDiagram-v2
    [*] --> recebida
    recebida --> erro_400: sem mensagem de usuário
    recebida --> stream: stream=true
    recebida --> single: stream=false
    single --> erro_500: exceção do SDK
    single --> respondida: texto agregado (ou "(empty response)")
    stream --> respondida: frames SSE + [DONE]
    erro_400 --> [*]
    erro_500 --> [*]
    respondida --> [*]
```

---

## 4. Permissões e papéis

🟡 **Sem RBAC.** Ambos os módulos são de **uso local single-user**: o proxy
escuta em `0.0.0.0:8000` sem autenticação (CORS liberado `*`); o harness roda
como hook local do Claude Code. Não há papéis nem matriz de permissões.
`permissions.md` não gerado (não aplicável neste nível).

> Observação de segurança 🟡: o CORS `allow_origins=["*"]` e a escuta em
> `0.0.0.0` do proxy são adequados a uso local, mas seriam risco se expostos em
> rede. Relevante caso o Chat Oracle venha a expor o backend.

---

## 5. Lacunas (🔴)

- 🔴 Arqueologia Git impossível (sem repositório) — decisões históricas e ADRs
  retroativos não recuperáveis a partir de commits.
- 🔴 `Usage` do proxy não computa tokens (RN-14) — impacta a futura métrica de
  eficiência de tokens do Chat Oracle.
- 🔴 `webui.py` (609 linhas) não teve regras de negócio extraídas em
  profundidade neste nível essencial.

---

## 6. Re-extração 2026-06-01 — regras do Chat Oracle 🟢

Com as features 001-005 implementadas, há regras de negócio novas no código
(`backend/`), e a lacuna 🔴 "sem banco de dados" foi **endereçada**.

| Regra | Onde | Confiança |
|-------|------|-----------|
| Resolução de segredo por precedência env → `~/.claude/.adversarial.env` → config externa; ausência não trava; mascaramento em log | `backend/secrets_config/` | 🟢 |
| Toda voz acessada por `invoke(voz, prompt)`; falha vira status, nunca exceção; timeout/retry por voz | `backend/gateway_ias/` | 🟢 |
| Debate em rodadas (proposta→crítica→juiz→síntese); **consenso declarado por juiz-LLM em JSON**; parada por consenso OU rodadas_max; degradação graciosa + participação por voz | `backend/orquestrador_debate/` | 🟢 |
| Persistência por evento em SQLite (6 tabelas, FK CASCADE); `SqliteSink` pluga no `EventSink` | `backend/memoria_sqlite/` | 🟢 |
| SSE transmite E persiste no mesmo fluxo (QueueSink+SqliteSink); `run_debate` em thread; CORS restrito; credencial nunca no cliente | `backend/api/` | 🟢 |

**Status da lacuna 🔴 "sem banco de dados":** RESOLVIDA — agora existe SQLite
(`backend/memoria_sqlite/schema.sql`).

**Permanece 🔴:** RN-14 (tokens=0 não medidos) — herdada do proxyclaude, ainda
não endereçada; será tratada por caveman-layer/export-metricas (roadmap).
