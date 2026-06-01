# Requirements: frontend-react — interface do Chat Oracle (Modo Engenharia)

> Identificador: `005-frontend-react`
> Data: `2026-06-01`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Interface web em React que dá a cara ao Chat Oracle. No MVP entrega o **Modo
Engenharia**: o usuário faz uma pergunta, configura vozes/rodadas, acompanha o
debate **ao vivo por rodada** (proposta → crítica → juiz) e lê o **veredito
final** com um **rodapé de participação** mostrando quais vozes responderam e o
motivo das ausentes. Consome o backend (features 002/003/004) através de uma API
HTTP. Fecha o vertical slice ponta a ponta.

## 2. Contexto a partir do legado

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/frontend-react.md#6` | RF-01..RF-08 (pergunta, debate ao vivo, rodapé, modos, histórico) | 🟢 |
| `_reversa_sdd/personas.md` | Bruno (Modo Engenharia) — veredito acionável + participação | 🟢 |
| `backend/orquestrador_debate/` (feature 003) | `run_debate` → ResultadoDebate (eventos, participação, veredito) | 🟢 |
| `backend/memoria_sqlite/` (feature 004) | `carregar_debate`, `listar_conversas` para histórico | 🟢 |
| `proxyclaude/server.py` (legado) | Padrão FastAPI + SSE já existente no repo — referência para a API | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Bruno (engenheiro de IA) | Veredito técnico defensável | Pergunta → vê o debate ao vivo → lê veredito + quem participou |
| Observador | Reler um debate | Abre o histórico e revê as rodadas de um debate salvo |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** O Modo Engenharia é o único entregue no MVP; Pesquisa Qualitativa e Experimento ficam no roadmap. 🟢
   - Tipo: nova (alinha ao Risco nº1 do PRD: vertical slice)
2. **RN-02:** A interface não acessa as vozes diretamente; tudo passa pelo backend via API HTTP. 🟢
   - Origem no legado: `_reversa_sdd/sdd/frontend-react.md#4`
   - Tipo: nova
3. **RN-03:** O rodapé de participação é sempre exibido no veredito (presentes + ausentes com motivo). 🟢
   - Origem no legado: feature 003 (participação)
   - Tipo: nova
4. **RN-04:** Segredos nunca chegam ao navegador; a API intermedia as credenciais (secrets-config). 🟢
   - Origem no legado: `_reversa_sdd/domain.md#RN-08`
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | O usuário deve digitar uma pergunta e iniciar um debate | Must | Enviar cria um debate no backend e retorna um id | 🟢 |
| RF-02 | O usuário deve escolher vozes e número de rodadas antes de iniciar | Must | Configuração escolhida chega ao backend | 🟢 |
| RF-03 | A interface deve exibir o debate por rodada (proposta, crítica, juiz, veredito) | Must | Cada evento aparece na rodada correta | 🟢 |
| RF-04 | A interface deve exibir o rodapé de participação com status por voz | Must | Voz ausente aparece com o motivo | 🟢 |
| RF-05 | A interface deve exibir o veredito final destacado do debate | Must | Veredito separado visualmente das rodadas | 🟢 |
| RF-06 | O usuário deve abrir um debate do histórico e revê-lo | Should | Debate antigo reabre com todas as rodadas | 🟡 |
| RF-07 | A interface deve indicar estados (vazio, carregando, erro, sucesso) | Must | Falha do backend mostra aviso sem quebrar a tela | 🟢 |
| RF-08 | A API FastAPI deve expor `POST /debate` (SSE), `GET /debate/{id}`, `GET /conversas` | Must | Endpoints respondem ao React; `POST /debate` é `text/event-stream` | 🟢 |
| RF-09 | A API deve transmitir cada evento do debate ao vivo via SSE, persistindo em paralelo (QueueSink + SqliteSink) | Must | Front recebe proposta/crítica/juiz/veredito conforme ocorrem; debate fica salvo | 🟢 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Render do veredito após resposta do backend em < 500ms | `_reversa_sdd/sdd/frontend-react.md#7` | 🟡 |
| Usabilidade | Tempo até o primeiro debate por novo usuário < 2min | `_reversa_sdd/sdd/frontend-react.md#3` | 🟡 |
| Segurança | Credenciais nunca no cliente; CORS restrito ao front local | RN-04 | 🟢 |
| Acessibilidade | Navegação por teclado e contraste nos fluxos principais | `_reversa_sdd/sdd/frontend-react.md#7` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: disparar um debate e ver o veredito
  Dado o Modo Engenharia aberto e o backend disponível
  Quando o usuário envia uma pergunta com 4 vozes e 2 rodadas
  Então a interface mostra as rodadas e o veredito final com o rodapé de participação

Cenário: voz ausente aparece no rodapé
  Dado que uma das vozes está indisponível
  Quando o debate termina
  Então o rodapé lista a voz como ausente com o motivo, sem quebrar a tela

Cenário: backend indisponível
  Dado que a API HTTP não responde
  Quando o usuário tenta iniciar um debate
  Então a interface mostra um estado de erro claro e permite tentar de novo

Cenário: reabrir um debate do histórico
  Dado um debate persistido
  Quando o usuário o abre no histórico
  Então a interface reconstrói as rodadas e o veredito
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01..RF-05, RF-07, RF-08 | Must | Núcleo do Modo Engenharia + API que o habilita |
| RF-06 | Should | Histórico melhora muito, mas não bloqueia o slice |

## 9. Esclarecimentos

### Sessão 2026-06-01

- **Q:** Como o React fala com o backend Python?
  **R:** **API FastAPI mínima nesta feature** (`backend/api/`): `POST /debate` (inicia debate via SSE), `GET /debate/{id}` (carrega do memoria-sqlite), `GET /conversas`. Reaproveita o padrão do `proxyclaude`. Fecha o slice ponta a ponta. (Fecha RF-08.)
- **Q:** Ferramenta e linguagem do front?
  **R:** **Vite + React + TypeScript.** DX rápida e tipos para os modelos de evento/veredito.
- **Q:** "Ao vivo" no MVP?
  **R:** **SSE real.** A API expõe `POST /debate` como `text/event-stream`. Um `QueueSink` (EventSink) empurra cada evento do `run_debate` para a fila; um `FanoutSink` combina `QueueSink` + `SqliteSink` para emitir E persistir ao mesmo tempo. O front renderiza rodada a rodada. Viável porque o orquestrador (feature 003) já emite cada evento ao sink em tempo real.

## 10. Lacunas

> Nenhuma lacuna pendente. Decidido: API FastAPI mínima nesta feature; Vite+React+TypeScript; SSE real via QueueSink+FanoutSink sobre o EventSink já existente.

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-requirements` | reversa |
