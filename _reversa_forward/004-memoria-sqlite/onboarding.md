# Onboarding: memoria-sqlite

> Feature `004-memoria-sqlite` — passo a passo para testar pela primeira vez.
> Data: 2026-06-01.

## Pré-requisitos

- Python 3.10+ (sqlite3 vem na stdlib).
- `orquestrador_debate` e `gateway_ias` disponíveis (features 002/003).

## Passo a passo

1. **Testes unitários (banco temporário):**
   ```
   cd backend
   python -m unittest tests.test_memoria_sqlite -v
   ```
   Esperado: criar/recuperar debate, cascata, migração idempotente, participação
   + veredito — todos verdes.

2. **Verificar o esquema:**
   ```python
   from memoria_sqlite import init
   db = init(":memory:")
   cur = db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
   print([r[0] for r in cur.fetchall()])
   # esperado: conversa, debate, evento, fonte, participacao, veredito
   ```

3. **Integração com o orquestrador (ponta a ponta):**
   ```python
   from memoria_sqlite import init, criar_conversa, criar_debate, salvar_participacao, salvar_veredito, carregar_debate
   from memoria_sqlite.sink import SqliteSink
   from orquestrador_debate import run_debate

   db = init(":memory:")
   conv = criar_conversa(db, "Sessão de teste")
   deb = criar_debate(db, conv, "A ou B?", ["claude","deepseek","gemini","codex"],
                      {"juiz":"deepseek","sintetizador":"claude"}, 2)
   sink = SqliteSink(db, deb)
   r = run_debate("A ou B?", ["claude","deepseek","gemini","codex"],
                  {"juiz":"deepseek","sintetizador":"claude"}, 2, sink=sink)
   salvar_participacao(db, deb, r.participacao)
   salvar_veredito(db, deb, r.veredito)
   carregado = carregar_debate(db, deb)
   print("eventos persistidos:", len(carregado["eventos"]))
   ```
   (Com vozes reais offline elas viram ausência; ainda assim o debate persiste.)

## Resultado esperado

- 6 tabelas criadas (idempotente).
- Eventos do debate gravados e recuperados na ordem das rodadas.
- Participação (presente/ausente + motivo) e veredito persistidos.
- Remover a conversa remove debates e eventos (cascata).

## Como reverter

Apagar o arquivo de banco (`chat_oracle.db`). O componente é novo e isolado em
`backend/memoria_sqlite/`; nada das features anteriores é alterado.
