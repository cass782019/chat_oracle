# Regression Watch — 004-memoria-sqlite

> Gerado por reversa-coding em 2026-06-01.
> Verificado por `/reversa` (re-extração) em execuções futuras.

## Watch items (peso de regressão — regras 🟢)

> Feature aditiva. Itens cobrem invariantes 🟢 do novo componente e a mudança de
> estado "agora existe banco" que a re-extração deve refletir.

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|--------------------------|------------------------------|---------------------|-------------------|
| W018 | `_reversa_sdd/architecture.md#5` + `backend/memoria_sqlite/` | O projeto passa a TER banco SQLite (6 tabelas); architecture deve refletir na re-extração | presença | Re-extração continua afirmando "sem banco" |
| W019 | `backend/memoria_sqlite/db.py` | PRAGMA foreign_keys=ON ativado por conexão → cascata real | presença | Conexão sem o pragma; cascata não funciona |
| W020 | `backend/memoria_sqlite/db.py` | Migração idempotente (CREATE IF NOT EXISTS); rodar 2x não falha | presença | Segunda init lança erro |
| W021 | `backend/memoria_sqlite/sink.py` | SqliteSink implementa EventSink.on_event do orquestrador sem alterar a feature 003 | presença | engine modificado para gravar direto, ou sink fora do contrato |
| W022 | `backend/memoria_sqlite/repo.py` | carregar_debate retorna eventos ordenados por rodada + participação + veredito | presença | Eventos fora de ordem ou seções faltando |

## Observações (regras 🟡 / 🔴 — sem peso de regressão)

- 🟡 Tabela `fonte` existe mas fica vazia até o `grounding-search` (feature futura).
- 🔴 RN-14 (tokens=0): persistido como vier; medição real virá com export-metricas.

## Histórico de re-extrações

### Re-extração 2026-06-01

| ID | Veredito | Observação |
|----|----------|------------|
| W018 | 🟢 verde | `architecture.md#10` e `domain.md#6` atualizados: projeto AGORA tem banco SQLite (lacuna "sem banco" resolvida) |
| W019 | 🟢 verde | `PRAGMA foreign_keys=ON` por conexão em `db.py`; cascata real (test_cascata verde) |
| W020 | 🟢 verde | Migração idempotente CREATE IF NOT EXISTS (test_migracao_idempotente verde) |
| W021 | 🟢 verde | SqliteSink implementa EventSink sem alterar a feature 003 (test_e2e verde) |
| W022 | 🟢 verde | carregar_debate retorna eventos ordenados + participação + veredito |

## Arquivadas

_(vazio)_
