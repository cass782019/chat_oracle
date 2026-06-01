# orquestrador_debate

Coração do Chat Oracle: conduz o debate adversarial entre as vozes de IA.
Componente 3 do vertical slice (feature `003-orquestrador-debate`). Consome o
`gateway_ias` (feature 002) e emite eventos a um `EventSink` injetável.

## Uso

```python
from orquestrador_debate import run_debate
from orquestrador_debate.eventsink import InMemorySink

sink = InMemorySink()
r = run_debate(
    pergunta="Qual a melhor abordagem para X?",
    vozes=["claude", "deepseek", "gemini", "codex"],
    papeis={"juiz": "deepseek", "sintetizador": "claude"},
    rodadas_max=2,
    sink=sink,
)
print(r.veredito.texto, r.veredito.consenso)
for p in r.participacao:
    print(p.voz, "presente" if p.presente else f"ausente ({p.motivo})")
print(len(sink.eventos), "eventos")
```

## Fluxo (máquina de estados)

```
proposta(rodada 1) → critica(rodada 2..N) → juiz → parada? → sintese
parada = consenso (declarado pelo juiz) OU rodadas_max atingido
```

## Papéis

| Papel | Função |
|-------|--------|
| proponente | Cada voz ativa propõe na rodada 1 |
| critico | Cada voz ativa refuta as outras nas rodadas seguintes |
| revisor_factual | Verifica afirmações (sem busca externa no MVP) |
| juiz | Declara consenso e conflitos em JSON (parser tolerante) |
| sintetizador | Consolida o veredito final em prosa |

`papeis` define quais vozes assumem `juiz` e `sintetizador` (default: a primeira voz).

## EventSink (persistência injetável)

```python
class EventSink(Protocol):
    def on_event(self, evento: Evento) -> None: ...
```

- `InMemorySink` (MVP): acumula eventos numa lista.
- `SqliteSink` (feature 004 `memoria-sqlite`): grava no banco, mesmo contrato.

## Garantias

- Voz que falha vira ausência registrada; o debate **nunca trava** (RN-01).
- O resultado sempre traz a **participação por voz** (presente/ausente + motivo).
- Parada determinística por consenso ou limite de rodadas.

## Não-objetivos do MVP

- Busca externa no revisor factual (grounding-search, feature futura).
- Persistência real (SqliteSink, feature 004).
- Compressão de tokens (caveman-layer, feature futura).
