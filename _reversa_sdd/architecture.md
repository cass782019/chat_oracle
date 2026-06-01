# Architecture — chat_oracle

> Gerado por reversa-architect em 2026-06-01. Nível: essencial.
> Escala: 🟢 CONFIRMADO · 🟡 INFERIDO · 🔴 LACUNA.
> Cobre o código existente (`proxyclaude`, `adversarial-harness`) e o relaciona
> aos componentes forward planejados do Chat Oracle (`_reversa_sdd/sdd/`).

---

## 1. Visão geral

O repositório `chat_oracle` hoje contém **dois sistemas independentes** que
servirão de fundação ao Chat Oracle:

- **proxyclaude** — proxy HTTP local compatível com OpenAI que dá acesso ao
  Claude (Pro/Max) sem custo de API.
- **adversarial-harness** — orquestrador de revisão adversarial multi-agente
  (referência viva do protocolo de debate do Chat Oracle).

Ambos compartilham um princípio arquitetural central: **degradação graciosa** —
nenhuma falha de uma parte derruba o todo (RN-01 em `domain.md`).

---

## 2. C4 — Nível 1: Contexto 🟢

```mermaid
C4Context
    title Contexto — chat_oracle (estado atual)

    Person(dev, "Desenvolvedor / Power user", "Usa IA para tarefas e revisão")

    System(proxy, "proxyclaude", "Proxy FastAPI OpenAI-compat")
    System(harness, "adversarial-harness", "Revisão adversarial multi-agente (Stop hook)")

    System_Ext(claudecli, "Claude Code CLI", "OAuth Claude.ai Pro/Max")
    System_Ext(deepseek, "API DeepSeek", "deepseek-chat")
    System_Ext(codex, "Codex CLI", "Reviewer")
    System_Ext(gemini, "Gemini CLI", "Reviewer")

    Rel(dev, proxy, "POST /v1/chat/completions", "HTTP/JSON")
    Rel(proxy, claudecli, "query() via claude-agent-sdk", "subprocess/OAuth")
    Rel(dev, harness, "fim de turno do Claude Code", "Stop hook")
    Rel(harness, deepseek, "revisão de diff", "HTTPS REST")
    Rel(harness, codex, "revisão de diff", "subprocess")
    Rel(harness, gemini, "revisão de diff", "subprocess")
```

(Versão isolada em `_reversa_sdd/c4-context.md`.)

---

## 3. C4 — Nível 2: Containers 🟢

| Container | Tecnologia | Responsabilidade |
|-----------|-----------|------------------|
| proxyclaude API | Python, FastAPI, uvicorn | Expor OpenAI-compat em `localhost:8000`; traduzir para o SDK |
| proxyclaude WebUI | Python (`webui.py`) | Interface web sobre o proxy 🟡 |
| harness orchestrator | Bash (`adversarial_review.sh`) | Gates, fan-out paralelo, watchdog |
| harness aggregator | jq (`aggregate.jq`) | Política de severidade/consenso → verdict |
| harness reviewers | Bash runners + CLIs/REST | Executar codex/gemini/deepseek/deepseek-qa |

Comunicação proxy↔SDK: subprocess isolado em thread (RN-13). Comunicação
orchestrator↔reviewers: processos em background com arquivos JSON em `/tmp`.

---

## 4. C4 — Nível 3: Componentes (proxyclaude) 🟢

| Componente | Responsabilidade |
|------------|------------------|
| Endpoints FastAPI | `root`, `list_models`, `chat_completions`, `health` |
| Tradutor OpenAI→SDK | Monta `system_prompt` + `user_parts`; valida modelo |
| Workaround F009 | tempfile para system_prompt com newline/>25k (RN-12) |
| Bridge do SDK | Thread isolada + `asyncio.run` (RN-13); resolução de CLI |
| Stream SSE | `_stream_completion`: frames `chat.completion.chunk` + `[DONE]` |

---

## 5. Modelo de dados (ERD resumido) 🟢

Sem banco de dados. Entidades são DTOs em memória.

```mermaid
erDiagram
    ChatRequest ||--o{ ChatMessage : contem
    ChatResponse ||--o{ Choice : contem
    Choice ||--|| ChatMessage : message
    ChatResponse ||--|| Usage : usage
    Verdict ||--o{ Finding : all_findings
    Verdict ||--o{ ReviewerRan : reviewers_ran
```

| Entidade | Origem | Persistência |
|----------|--------|--------------|
| ChatMessage, ChatRequest, ChatResponse, Choice, Usage | proxyclaude | efêmera (request/response) |
| Finding, ReviewerRan, Verdict | adversarial-harness | efêmera (`/tmp` + logs `~/.claude/logs/adversarial/`) |

> 🔴 `Usage` não computa tokens (RN-14). O Chat Oracle precisará medir tokens de
> verdade (métrica de eficiência + caveman-layer).

---

## 6. Integrações externas 🟢

| Integração | Direção | Protocolo | Falha → comportamento |
|------------|---------|-----------|------------------------|
| Claude Code CLI (Pro/Max) | proxy → externo | subprocess/OAuth | HTTP 500 no proxy |
| API DeepSeek | harness → externo | HTTPS REST | retry→`failed_api` / `failed_quota` |
| Codex CLI | harness → externo | subprocess | `skipped_no_cli`/`skipped_no_auth` |
| Gemini CLI | harness → externo | subprocess | idem |

---

## 7. Dívidas técnicas 🟡

| Dívida | Severidade | Observação |
|--------|-----------|-----------|
| `Usage` não computa tokens | MEDIUM | impacta métrica de eficiência do Chat Oracle |
| CORS `*` + escuta `0.0.0.0` sem auth | MEDIUM | ok local, risco se exposto |
| Versões de deps todas `>=` (sem lock) | LOW | exposição a quebra upstream |
| `webui.py` sem testes nem análise profunda | LOW | 609 linhas não cobertas |
| Sem repositório git | LOW | impede arqueologia de decisões |

---

## 8. Spec Impact Matrix — legado → forward 🟢

Como cada ativo existente alimenta os componentes planejados do Chat Oracle
(`_reversa_sdd/sdd/`):

| Componente forward | Deriva de / reusa | Tipo de relação |
|--------------------|-------------------|-----------------|
| `secrets-config` | RN-08 (precedência de credencial DeepSeek do harness) | deriva-direto |
| `gateway-ias` | proxyclaude (voz Claude) + API DeepSeek + CLIs (codex/gemini) | reusa + generaliza |
| `orquestrador-debate` | adversarial-harness (gates, fan-out, watchdog, aggregate.jq, reviewers_ran) | espelha-padrão |
| `caveman-layer` | (novo) — mas resolve RN-14 (tokens) ao medir economia | complementa-lacuna |
| `memoria-sqlite` | (novo) — introduz o banco ausente hoje | componente-novo |
| `grounding-search` | (novo) — consome `secrets-config` para chaves de busca | componente-novo |
| `frontend-react` | (novo) — pode evoluir do `webui.py` 🟡 | inspira-se |
| `export-metricas` | métricas de consenso/discordância do aggregate.jq | espelha-padrão |
| `papers-integracao` | (novo) | componente-novo |

> Esta matriz confirma a coerência do projeto: os dois sistemas existentes não
> são descartáveis — são a **fundação** do Chat Oracle. O `orquestrador-debate`
> e o `secrets-config` têm âncora direta no `adversarial-harness`.

---

## 9. Lacunas (🔴)

- 🔴 Medição real de tokens (RN-14).
- 🔴 Decisões históricas (sem git).
- 🔴 Profundidade de `webui.py`.

---

## 10. Re-extração 2026-06-01 — arquitetura do Chat Oracle 🟢

O Chat Oracle (features 001-005) está implementado. A arquitetura do repositório
deixou de ser só "proxyclaude + harness".

**Atualização crítica de estado:** o projeto **agora TEM banco de dados** (SQLite,
`backend/memoria_sqlite/`), contrariando a seção 5 e a 1ª lacuna originais
("sem banco / entidades efêmeras"). E **agora há uma segunda aplicação HTTP** (a
API do Chat Oracle, `backend/api/`, além do proxyclaude) **e um frontend React**.

### Containers novos

| Container | Tecnologia | Responsabilidade |
|-----------|-----------|------------------|
| Chat Oracle API | Python, FastAPI, SSE | `GET /debate/stream` (ao vivo), `/debate/{id}`, `/conversas` |
| Backend de debate | Python | secrets_config → gateway_ias → orquestrador_debate → memoria_sqlite |
| Banco | SQLite (arquivo) | 6 tabelas; trilha do debate persistida |
| Frontend | Vite + React + TS | UI Modo Engenharia (consome o SSE) |

### Fluxo runtime (novo)

```
React (EventSource) → GET /debate/stream → debate_service (thread)
   → orquestrador_debate.run_debate → gateway_ias.invoke_many → 4 vozes
   → FanoutSink(QueueSink → SSE, SqliteSink → memoria_sqlite)
   → veredito + participação (transmitidos e persistidos)
```

### Spec Impact Matrix — confirmada na prática

Os componentes forward que o `architecture.md#8` previa **foram construídos** e
respeitam o mapeamento: `secrets-config`, `gateway-ias` (reusa proxyclaude +
DeepSeek + CLIs), `orquestrador-debate` (espelha o `aggregate.jq`),
`memoria-sqlite` (criou o banco antes ausente), `frontend-react` (espelha o
padrão SSE+thread do proxyclaude). Pendentes do roadmap: grounding-search,
papers-integracao, caveman-layer, export-metricas, 3 modos de UI.
