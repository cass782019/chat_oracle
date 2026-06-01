# Data-Delta: orquestrador-debate

> Feature `003-orquestrador-debate`. Data: 2026-06-01.

## Resumo

Sem banco nesta feature. DTOs em memória representam o debate e a trilha. A
persistência real fica no `SqliteSink` (feature 004), plugável via `EventSink`.

## Modelo conceitual em memória

```
TipoEvento = proposta | critica | veredito | juiz | ausencia

Evento {
  rodada: int
  voz: str|None        // None para eventos do orquestrador (ex.: veredito)
  tipo: TipoEvento
  conteudo: str        // texto do passo
  status_voz: str|None // status do ResultadoVoz quando aplicável
}

ParticipacaoVoz {
  voz: str
  presente: bool
  ultimo_status: str   // executou | sem_auth | ... | ausente
  motivo: str|None
}

Veredito {
  texto: str           // síntese final
  consenso: bool       // declarado pelo juiz
  conflitos: list      // pontos de divergência
}

ResultadoDebate {
  pergunta: str
  veredito: Veredito
  participacao: list[ParticipacaoVoz]
  rodadas_executadas: int
  eventos: list[Evento]    // também entregues ao sink
}
```

## Interface de persistência (injetável)

```
EventSink (protocolo):
  on_event(evento: Evento) -> None

InMemorySink:  guarda os eventos numa lista (MVP)
SqliteSink:    (feature 004) grava no memoria-sqlite, mesmo contrato
```

## Novos campos / migrações

n/a — nada persistido nesta feature. As tabelas reais (Conversa, Debate, Evento,
Fonte, Participacao) serão criadas pelo `memoria-sqlite` (data-delta da feature
004), e o `SqliteSink` mapeará `Evento`/`Participacao` daqui para lá.

## Relação com entidades já extraídas

- `Evento`/`Participacao` espelham `reviewers_ran` e a trilha do harness
  (`_reversa_sdd/domain.md#3`).
- `Veredito.consenso/conflitos` é a versão "texto livre" do `decide` do
  `aggregate.jq` (consenso declarado pelo juiz em vez de agrupamento sintático).
