# Brief inicial, /reversa-new

> Selo 🟡 PLANEJADO. Documento de entrada do time Code New Project Agents.

**Data:** 2026-06-01
**Usuário:** Cassiano

## Ideia original

Criar um **chat web com memória e banco SQLite**, onde várias IAs são conectadas
para **discutir de forma adversária e revisar as respostas umas das outras**.
Frontend em **React**.

## Ativos legados já existentes no projeto (reutilizar, nunca modificar)

- **`proxyclaude/`** — proxy FastAPI local compatível com OpenAI
  (`localhost:8000/v1/chat/completions`) que usa a assinatura Claude Pro/Max.
  Modelos: `claude-opus-4-6`, `claude-sonnet-4-6`, `claude-haiku-4-5-20251001`.
  Serve como uma das "vozes" de IA sem custo de API.
- **`adversarial-harness/`** — pipeline multi-agente de revisão adversarial
  (Codex CLI, Gemini CLI, DeepSeek API, DeepSeek-QA API), com política de
  severidade explícita, agregação via `jq`, retry/backoff, quota-cooldown e
  campo `reviewers_ran` de visibilidade. É a **arquitetura de referência** do
  protocolo de debate + revisão que o chat deve implementar.
- **DeepSeek API (`deepseek-chat`)** — voz de IA adicional via API direta.
  Key resolvida fora do repo (`DEEPSEEK_API_KEY` / `~/.claude/.adversarial.env`).
  NUNCA versionar a key.
- **caveman** (https://github.com/JuliusBrussee/caveman) — skill/plugin +
  middleware MCP que **comprime a saída dos agentes de IA em ~65-75%** mantendo
  precisão técnica (linguagem terse, fragmentada). Node.js >=18. Níveis: lite,
  full, ultra, wenyan. NÃO é um debatedor nem um runner: é uma **camada
  transversal de otimização de tokens** sobre o debate. Papel no chat: reduzir
  drasticamente o custo de um debate multi-IA (muitas rodadas = muitos tokens),
  comprimindo as falas/críticas trocadas entre as IAs.

## Elenco do debate (DECIDIDO pelo usuário em 2026-06-01)

Quatro vozes debatedoras, de fornecedores diferentes (diversidade adversarial):

| Voz | Acesso | Status na máquina |
|-----|--------|-------------------|
| Claude | proxyclaude (`localhost:8000`, Pro/Max, sem custo API) + `claude` CLI | instalado |
| DeepSeek | API direta `deepseek-chat` (key em `~/.claude/.adversarial.env`) | key configurada |
| Gemini | `gemini` CLI | instalado |
| Codex | `codex` CLI | instalado |

caveman NÃO é voz: é camada de compressão de tokens sobre o debate.

## Requisitos-âncora capturados

- Quatro IAs debatedoras (Claude, DeepSeek, Gemini, Codex) — ver tabela acima.
- **Degradação graciosa + transparência de participação (DECIDIDO 2026-06-01):**
  se qualquer IA falhar (offline, sem auth, sem quota, timeout), o chat NÃO
  trava — pula a IA e segue o debate com as que responderam. A resposta final
  SEMPRE informa **quem participou** e o motivo de cada ausente. Espelha o campo
  `reviewers_ran` e o princípio "o orquestrador nunca trava" do
  adversarial-harness. Render no React: rodapé de participação por IA com status
  (✅ participou / ⚠️ pulado + motivo).
- Protocolo adversarial: cada IA propõe, as outras criticam/refutam, há rodadas
  e um critério de parada/consenso (espelhar a política de severidade do harness).
- Memória persistente + banco SQLite.
- Frontend React.

## Pendências para o pipeline resolver

- Definir o que é "caveman" e seu papel.
- Protocolo exato de debate (rodadas, papéis, critério de consenso/parada).
- Modelo de dados da memória/SQLite.
- Segurança de segredos (keys fora do repo).

---
Gerado por /reversa-new em 2026-06-01
