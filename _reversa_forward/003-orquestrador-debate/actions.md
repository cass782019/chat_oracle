# Actions: orquestrador-debate

> Identificador: `003-orquestrador-debate`
> Data: `2026-06-01`
> Roadmap: `_reversa_forward/003-orquestrador-debate/roadmap.md`

## Resumo

| Métrica | Valor |
|---------|-------|
| Total de ações | 13 |
| Paralelizáveis (`[//]`) | 4 |
| Maior cadeia de dependência | 8 (T001→T002→T003→T006→T007→T008→T010→T011) |

## Fase 1, Preparação

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T001 | Criar o pacote `backend/orquestrador_debate/` com `__init__.py` inicial | - | - | `backend/orquestrador_debate/__init__.py` | 🟢 | `[X]` |
| T002 | Definir `models.py`: enums `Papel` e `TipoEvento`; dataclasses `Evento`, `ParticipacaoVoz`, `Veredito`, `ResultadoDebate` | T001 | - | `backend/orquestrador_debate/models.py` | 🟢 | `[X]` |

## Fase 2, Testes

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T003 | Escrever os testes dos 5 cenários Gherkin com gateway_ias e juiz mockados: debate completo, voz que cai, parada por limite, parada por consenso, nenhuma voz disponível | T002 | `[//]` | `backend/tests/test_orquestrador_debate.py` | 🟢 | `[X]` |

## Fase 3, Núcleo

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T004 | Implementar `eventsink.py`: protocolo `EventSink` (`on_event`) e `InMemorySink` (acumula eventos numa lista) | T002 | `[//]` | `backend/orquestrador_debate/eventsink.py` | 🟢 | `[X]` |
| T005 | Implementar `papeis.py`: prompts por papel (proponente, crítico, revisor-factual, juiz, sintetizador) e `prompt_para(papel, pergunta, historico)` | T002 | `[//]` | `backend/orquestrador_debate/papeis.py` | 🟢 | `[X]` |
| T006 | Implementar `juiz.py`: parse tolerante da saída do juiz — extrai o 1º bloco `{...}`, `json.loads`, fallback `{consenso:false, conflitos:[]}` em erro | T002 | - | `backend/orquestrador_debate/juiz.py` | 🟡 | `[X]` |
| T007 | Implementar `engine.py`: rodada de proposta e de crítica via `gateway_ias.invoke_many`; monta histórico; deriva participação por voz (status != executou → ausente); emite eventos | T004, T005, T006 | - | `backend/orquestrador_debate/engine.py` | 🟢 | `[X]` |
| T008 | No `engine.py`: laço de rodadas com chamada ao juiz e critério de parada (consenso OU rodadas_max); marca divergência persistente no limite | T007 | - | `backend/orquestrador_debate/engine.py` | 🟢 | `[X]` |
| T009 | No `engine.py`: síntese final (papel sintetizador) montando `Veredito` e `ResultadoDebate`; caso "nenhuma voz" → veredito vazio explícito | T008 | - | `backend/orquestrador_debate/engine.py` | 🟢 | `[X]` |

## Fase 4, Integração

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T010 | Expor `run_debate(pergunta, vozes, papeis, rodadas_max, sink=None)` no `__init__.py`, ligando ao engine; sink default `InMemorySink` | T009 | - | `backend/orquestrador_debate/__init__.py` | 🟢 | `[X]` |

## Fase 5, Polimento

| ID | Descrição | Dependências | Paralelismo | Arquivo alvo | Confidência | Status |
|----|-----------|--------------|-------------|--------------|-------------|--------|
| T011 | Rodar os testes (T003) e garantir os 5 cenários verdes; ajustar o engine se algum falhar | T010 | - | `backend/tests/test_orquestrador_debate.py` | 🟢 | `[X]` |
| T012 | Smoke: `smoke_debate.py` roda um debate com vozes fake + InMemorySink e imprime veredito/participação/nº de eventos | T010 | `[//]` | `backend/tests/smoke_debate.py` | 🟢 | `[X]` |
| T013 | README do módulo: uso de `run_debate`, papéis, EventSink, critério de parada | - | `[//]` | `backend/orquestrador_debate/README.md` | 🟢 | `[X]` |

## Notas de execução

<!-- Reservado para /reversa-coding registrar avisos durante a execução. -->

## Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-to-do` | reversa |
