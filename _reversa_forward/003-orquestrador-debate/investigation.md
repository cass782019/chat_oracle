# Investigation: orquestrador-debate

> Feature `003-orquestrador-debate`. Data: 2026-06-01.

## 1. Problema técnico

Conduzir um debate adversarial entre vozes de IA heterogêneas, com papéis,
rodadas, consenso sobre texto livre e degradação graciosa, emitindo uma trilha
estruturada — sem acoplar a persistência nem o transporte das vozes.

## 2. Padrão de referência: aggregate.jq

O `aggregate.jq` do harness (`_reversa_sdd/code-analysis.md#2.3`) define:
- `collect`: achata achados de todos os reviewers;
- `annotate`: agrupa por `(file,line,category)`; ≥2 fontes = `consensus`;
- `decide`: `block` se algum `block` OU consenso com `warn/block`; senão `pass`.

No chat **não há** `(file,line,category)` — as respostas são texto livre. Por isso
o consenso é declarado por um **juiz-LLM** (D-02), não por agrupamento sintático.
O espírito (consenso = corroboração; veredito agregado) é preservado.

## 3. Saída estruturada do juiz

Contrato JSON esperado do papel `juiz` (por rodada):

```json
{
  "consenso": true,
  "resumo_consenso": "as vozes concordam que X",
  "conflitos": [
    {"tema": "abordagem Y", "posicoes": ["voz A: ...", "voz B: ..."]}
  ]
}
```

Parser tolerante (D-03): localizar o primeiro bloco balanceado `{...}` no texto,
`json.loads`; em falha → `{consenso:false, conflitos:[]}` e um evento de aviso.

## 4. Máquina de estados do debate

```
[inicio] -> proposta(rodada=1)
proposta -> critica(rodada=2)
critica  -> juiz
juiz     -> [consenso?] sim -> sintese
         -> [consenso?] nao e rodada<max -> critica(rodada+1)
         -> [consenso?] nao e rodada=max -> sintese (marca divergencia)
sintese  -> [fim] (veredito + participacao)
```

## 5. Papéis e prompts (papeis.py)

| Papel | Função no prompt |
|-------|------------------|
| proponente | Responde a pergunta com sua melhor solução |
| crítico | Aponta falhas/riscos nas respostas das outras vozes |
| revisor-factual | Verifica afirmações (no MVP sem busca externa; grounding entra depois) |
| juiz | Declara consenso e conflitos em JSON |
| sintetizador | Consolida o veredito final em prosa |

> No MVP, papéis podem ser atribuídos por configuração; uma mesma voz pode
> acumular papéis (ex.: a voz mais forte como sintetizadora).

## 6. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| Juiz-LLM (consenso declarado) | lida com semântica/texto livre | 1 chamada extra/rodada | **Escolhida** |
| Similaridade textual | barato, determinístico | mede forma, não concordância | Descartada |
| Voto estruturado por voz | sem juiz central | depende de cada voz seguir formato | Complemento futuro |
| Persistir direto no SQLite | menos abstração | acopla à feature 004, quebra o slice | Descartada |
| EventSink injetável | desacopla, testável | uma interface a mais | **Escolhida** |

## 7. Consumo do gateway-ias

`from gateway_ias import invoke, invoke_many`. Cada rodada chama `invoke_many`
com as vozes ativas e o prompt do papel; o `ResultadoVoz.status` alimenta a
participação. Vozes ausentes (status != executou) saem das rodadas seguintes.

## 8. Fontes

- `_reversa_sdd/code-analysis.md#2.3` (aggregate.jq), `_reversa_sdd/domain.md`
  (RN-01/02/03), `backend/gateway_ias/` (feature 002).
