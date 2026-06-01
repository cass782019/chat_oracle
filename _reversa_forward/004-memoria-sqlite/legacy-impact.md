# Legacy Impact — 004-memoria-sqlite

> Gerado por reversa-coding em 2026-06-01.
> Feature: `004-memoria-sqlite`. Âncora: `_reversa_sdd/architecture.md#5`,
> `_reversa_sdd/domain.md`.

## 1. Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|-----------------|-----------|------|------------|---------------|
| `backend/memoria_sqlite/schema.sql` | memoria-sqlite | delta-de-dados | MEDIUM | DDL das 6 tabelas — introduz o banco |
| `backend/memoria_sqlite/db.py` | memoria-sqlite | componente-novo | MEDIUM | Conexão, PRAGMA FK, migração idempotente |
| `backend/memoria_sqlite/repo.py` | memoria-sqlite | componente-novo | MEDIUM | DAO de escrita/leitura |
| `backend/memoria_sqlite/sink.py` | memoria-sqlite | componente-novo | LOW | SqliteSink (implementa EventSink da feature 003) |
| `backend/memoria_sqlite/__init__.py` | memoria-sqlite | componente-novo | LOW | API pública |
| `backend/memoria_sqlite/README.md` | memoria-sqlite | componente-novo | LOW | Doc do módulo |
| `backend/tests/test_memoria_sqlite.py` | memoria-sqlite | regra-nova | LOW | 5 cenários + e2e |

## 2. Diff conceitual por componente

**memoria-sqlite (componente-novo + delta-de-dados):** introduz o **banco de dados
que o `architecture.md#5` registrava como ausente**. Antes, toda a trilha do
debate era efêmera; agora é persistida em 6 tabelas (conversa, debate, evento,
fonte, participacao, veredito) com FKs `ON DELETE CASCADE`. O `SqliteSink`
satisfaz o contrato `EventSink` da feature 003 — o orquestrador injeta o sink em
`run_debate` e a persistência acontece **sem alterar o engine**.

Nenhum arquivo das features 001/002/003 ou dos módulos legados foi modificado. O
acoplamento ao orquestrador é apenas via o contrato `EventSink` (consumo).

## 3. Preservadas (regras 🟢 do domain.md intactas)

- RN-01 a RN-13 — intactas; nenhuma regra do harness/proxyclaude tocada.
- O modelo por evento (RN-02 desta feature) realiza o que `domain.md#5`
  apontava como lacuna 🔴 (sem banco) — **a lacuna é endereçada, não uma regra
  alterada**.

## 4. Modificadas (regras 🟢 alteradas ou removidas)

Nenhuma regra 🟢 do legado foi alterada ou removida. Feature aditiva.

> Atualização de estado relevante para a re-extração: `architecture.md#5` e
> `domain.md#5` afirmam "sem banco de dados / Usage efêmero". Após esta feature,
> **passa a existir** um banco SQLite em `backend/memoria_sqlite/`. Uma
> re-extração (`/reversa`) deve refletir isso — ver regression-watch W018.
