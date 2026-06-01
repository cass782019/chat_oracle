# Legacy Impact — 003-orquestrador-debate

> Gerado por reversa-coding em 2026-06-01.
> Feature: `003-orquestrador-debate`. Âncora: `_reversa_sdd/architecture.md`,
> `_reversa_sdd/domain.md`, `_reversa_sdd/code-analysis.md#2.3` (aggregate.jq).

## 1. Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|-----------------|-----------|------|------------|---------------|
| `backend/orquestrador_debate/__init__.py` | orquestrador-debate | componente-novo | LOW | API pública run_debate |
| `backend/orquestrador_debate/models.py` | orquestrador-debate | componente-novo | LOW | Evento, Veredito, Participacao, ResultadoDebate, enums |
| `backend/orquestrador_debate/eventsink.py` | orquestrador-debate | componente-novo | LOW | EventSink (injetável) + InMemorySink |
| `backend/orquestrador_debate/papeis.py` | orquestrador-debate | regra-nova | LOW | Prompts por papel |
| `backend/orquestrador_debate/juiz.py` | orquestrador-debate | regra-nova | MEDIUM | Consenso por juiz-LLM com parser tolerante |
| `backend/orquestrador_debate/engine.py` | orquestrador-debate | componente-novo | MEDIUM | Máquina de estados; degradação graciosa; participação |
| `backend/orquestrador_debate/README.md` | orquestrador-debate | componente-novo | LOW | Doc do módulo |
| `backend/tests/test_orquestrador_debate.py` | orquestrador-debate | regra-nova | LOW | 5 cenários Gherkin |
| `backend/tests/smoke_debate.py` | orquestrador-debate | regra-nova | LOW | Smoke determinístico |

## 2. Diff conceitual por componente

**orquestrador-debate (componente-novo):** o coração do Chat Oracle. **Espelha** o
padrão do `aggregate.jq` do harness (`_reversa_sdd/code-analysis.md#2.3`),
adaptando-o de achados sintáticos `(file,line,category)` para **consenso
declarado por um juiz-LLM** sobre texto livre — preservando o espírito (consenso
= corroboração, veredito agregado). Reaplica RN-01 (nunca trava): voz que falha
vira ausência e o debate segue. **Consome** o `gateway-ias` (feature 002,
`invoke_many`) e emite eventos a um `EventSink` injetável, deixando a
persistência para o `SqliteSink` (feature 004) sem acoplamento.

Nenhum arquivo de `proxyclaude/`, `adversarial-harness/` ou das features 001/002
foi modificado. O consumo do `gateway-ias` é por import, sem alteração.

## 3. Preservadas (regras 🟢 do domain.md intactas)

- RN-01 (nunca trava) — **reaplicada**: falha de voz vira ausência, debate segue.
- RN-02 (decisão de bloqueio por consenso) — **espelhada** como consenso do juiz.
- RN-03 (solo vs consenso) — espírito preservado (juiz declara consenso explícito).
- RN-04 a RN-13 — intactas; o harness e o proxyclaude não foram tocados.

## 4. Modificadas (regras 🟢 alteradas ou removidas)

Nenhuma regra 🟢 do legado foi alterada ou removida. Feature puramente aditiva.

> Nota: a "tradução" de consenso sintático (aggregate.jq) para consenso
> semântico (juiz-LLM) é uma **adaptação de paradigma**, não uma alteração da
> regra do legado — o `aggregate.jq` permanece intacto no harness.
