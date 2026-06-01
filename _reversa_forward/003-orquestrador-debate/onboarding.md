# Onboarding: orquestrador-debate

> Feature `003-orquestrador-debate` — passo a passo para testar pela primeira vez.
> Data: 2026-06-01.

## Pré-requisitos

- Python 3.10+.
- `gateway_ias` disponível (feature 002, em `backend/`).
- Para um debate real: proxyclaude rodando (voz Claude) e/ou `DEEPSEEK_API_KEY`
  configurada. Sem vozes reais, use o caminho mockado abaixo.

## Passo a passo

1. **Testes unitários (gateway e juiz mockados):**
   ```
   cd backend
   python -m unittest tests.test_orquestrador_debate -v
   ```
   Esperado: debate completo, voz que cai, parada por limite, parada por
   consenso, nenhuma voz disponível — todos verdes.

2. **Smoke com vozes fake + InMemorySink:**
   ```python
   from orquestrador_debate import run_debate
   from orquestrador_debate.eventsink import InMemorySink

   sink = InMemorySink()
   r = run_debate(
       pergunta="Qual a melhor abordagem para X?",
       vozes=["claude", "deepseek", "gemini", "codex"],
       papeis={"sintetizador": "claude", "juiz": "deepseek"},
       rodadas_max=2,
       sink=sink,
   )
   print("veredito:", r.veredito.texto[:80])
   print("consenso:", r.veredito.consenso)
   print("participacao:", [(p.voz, p.presente) for p in r.participacao])
   print("eventos no sink:", len(sink.eventos))
   ```

3. **Debate real (opcional):** com o proxyclaude vivo, rode o mesmo `run_debate`.
   Vozes indisponíveis aparecem como ausentes na participação; o debate não trava.

## Resultado esperado

- Um `ResultadoDebate` com veredito, participação por voz e lista de eventos.
- Voz que falha → ausente, sem derrubar o debate.
- Parada por consenso (juiz) ou por `rodadas_max`.
- Todos os passos refletidos no `InMemorySink`.

## Como reverter

Componente novo e isolado em `backend/orquestrador_debate/`. Nada do
`gateway-ias`, do proxyclaude ou do harness é alterado.
