# Regression Watch — 003-orquestrador-debate

> Gerado por reversa-coding em 2026-06-01.
> Verificado por `/reversa` (re-extração) em execuções futuras.

## Watch items (peso de regressão — regras 🟢)

> Feature aditiva: nenhuma regra 🟢 do legado modificada/removida. Os itens
> cobrem invariantes 🟢 do novo componente `orquestrador-debate`.

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|--------------------------|------------------------------|---------------------|-------------------|
| W012 | `backend/orquestrador_debate/engine.py` | Voz com status != executou vira ausência; debate nunca trava (RN-01) | presença | run_debate lança exceção ou trava quando uma voz falha |
| W013 | `backend/orquestrador_debate/engine.py` | Parada por consenso (juiz) OU rodadas_max, o que ocorrer primeiro (RN-04) | presença | Debate ignora consenso ou ultrapassa rodadas_max |
| W014 | `backend/orquestrador_debate/engine.py` | ResultadoDebate sempre traz participação por voz (presente/ausente + motivo) | presença | Resultado sem participação ou sem motivo de ausência |
| W015 | `backend/orquestrador_debate/juiz.py` | Saída do juiz parseada de forma tolerante; falha → sem consenso, sem crash | presença | JSON inválido do juiz derruba o debate |
| W016 | `backend/orquestrador_debate/eventsink.py` | Persistência via EventSink injetável; orquestrador não depende do memoria-sqlite | ausência | Engine importa/grava direto no SQLite |
| W017 | `engine.py` + `gateway_ias` | Rodadas consomem gateway_ias.invoke_many (reusa robustez da feature 002) | presença | Engine chama vozes por transporte próprio em vez do gateway |

## Observações (regras 🟡 / 🔴 — sem peso de regressão)

- 🟡 Consenso por juiz-LLM substitui o agrupamento sintático do aggregate.jq
  (adaptação de paradigma para texto livre) — verificar coerência semântica em
  re-extrações.
- 🔴 RN-14 (tokens=0): herdada; medição real virá com caveman-layer/export-metricas.
- 🟡 Histórico de crítica cresce por rodada — caveman-layer comprimirá depois.

## Histórico de re-extrações

### Re-extração 2026-06-01

| ID | Veredito | Observação |
|----|----------|------------|
| W012 | 🟢 verde | Voz que falha vira ausência; debate nunca trava (`engine.py`; test_voz_cai verde) |
| W013 | 🟢 verde | Parada por consenso OU rodadas_max (test_parada_por_consenso/limite verdes) |
| W014 | 🟢 verde | ResultadoDebate sempre traz participação por voz (com motivo) |
| W015 | 🟢 verde | Parser do juiz tolerante; falha → sem consenso, sem crash (`juiz.py`) |
| W016 | 🟢 verde | Persistência via EventSink injetável; engine não depende do memoria-sqlite |
| W017 | 🟢 verde | Rodadas consomem gateway_ias.invoke_many |

## Arquivadas

_(vazio)_
