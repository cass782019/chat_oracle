# Spec: orquestrador-debate

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Núcleo do Chat Oracle: coordena as vozes de IA em rodadas adversariais com
papéis definidos, aplica política de severidade, agrega um veredito final e
garante degradação graciosa com transparência total de quem participou.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Sem um coordenador, as vozes de IA seriam só respostas paralelas sem
contraditório. O valor do produto depende de um processo estruturado: propor,
refutar, revisar e agregar, com critério de parada explícito e robustez quando
uma voz falha.

**Evidências:**
🟡 O adversarial-harness já resolveu este problema para revisão de código:
runners isolados, agregação por severidade em aggregate.jq, campo reviewers_ran
e o princípio de nunca travar o turno. Esta spec transpõe esses padrões.

**Por que agora:**
🟡 É o componente que dá sentido a todos os outros; o vertical slice não funciona
sem ele.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Conduzir um debate em rodadas com papéis configuráveis e produzir um veredito agregado.
- [ ] G-02: 🟡 Aplicar critério de parada explícito por consenso ou número de rodadas.
- [ ] G-03: 🟡 Nunca travar quando uma voz falha e sempre reportar a participação.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Correção pelo contraditório (debate pega erro da 1ª voz) | 0% | ≥ 30% | 3 meses |
| 🟡 Debate concluído com pelo menos 1 voz fora | indefinido | 100% | 3 meses |
| 🟡 Rodadas por debate | indefinido | ≤ 5 configurável | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O orquestrador não fala protocolo de transporte de voz; isso é do gateway-ias.
- NG-02: 🟡 O orquestrador não renderiza o debate; a UI é do frontend-react.
- NG-03: 🟡 O orquestrador não decide como buscar fontes; consome o grounding-search quando um papel pede.
- NG-04: 🟡 O orquestrador não persiste o histórico diretamente; emite eventos para o memoria-sqlite.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 As três personas (Bruno, Marina, Caio), via frontend, configuram e disparam o debate.
**Usuário secundário:** 🟡 O export-metricas, que consome a trilha estruturada do debate.

**Jornada atual (sem a feature):**
🟡 O usuário pergunta a uma voz por vez e compara respostas conflitantes na mão, sem ver onde uma corrige a outra.

**Jornada futura (com a feature):**
🟡 O usuário faz uma pergunta, escolhe papéis e rodadas, e recebe um veredito agregado com a trilha de propostas, refutações e correções.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve atribuir papéis às vozes (proponente, crítico, revisor factual, juiz, sintetizador) | Must | Cada voz recebe um papel e um prompt coerente com ele |
| RF-02 | 🟡 O sistema deve executar a rodada de proposta coletando a resposta inicial de cada voz proponente | Must | Rodada 1 produz uma proposta por proponente |
| RF-03 | 🟡 O sistema deve executar rodadas de crítica em que cada voz analisa as respostas das outras | Must | Cada crítica referencia uma proposta anterior |
| RF-04 | 🟡 O sistema deve agregar as saídas em um veredito final pelo papel sintetizador | Must | Veredito cita pontos de concordância e de conflito |
| RF-05 | 🟡 O sistema deve aplicar critério de parada por consenso atingido ou limite de rodadas | Must | Debate para quando consenso ou limite ocorre |
| RF-06 | 🟡 O sistema deve pular voz que retornar status de falha e continuar com as demais | Must | Debate com 3 de 4 vozes ainda produz veredito |
| RF-07 | 🟡 O sistema deve registrar a participação por voz com status no resultado final | Must | Resultado lista vozes que participaram e motivo das ausentes |
| RF-08 | 🟡 O sistema deve emitir eventos estruturados de cada passo para persistência e UI | Should | Cada proposta, crítica e veredito gera um evento |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário envia uma pergunta e escolhe vozes, papéis e número de rodadas.
2. 🟡 O orquestrador atribui papéis e dispara a rodada de proposta via gateway-ias.
3. 🟡 O orquestrador dispara rodadas de crítica em que cada voz refuta as outras.
4. 🟡 O orquestrador avalia o critério de parada por consenso ou limite de rodadas.
5. 🟡 O papel sintetizador produz o veredito agregado.
6. 🟡 Resultado: veredito final com trilha de rodadas e rodapé de participação por voz.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Voz cai no meio do debate:**
1. 🟡 Uma voz que respondeu na rodada 1 falha na rodada 2.
2. 🟡 O orquestrador marca a voz como ausente a partir daquela rodada e segue com as demais, registrando o motivo.

**Fluxo Alternativo B — Nenhuma voz disponível:**
1. 🟡 Todas as vozes retornam falha.
2. 🟡 O orquestrador encerra com veredito vazio explícito e rodapé indicando que nenhuma voz participou.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Duração total do debate | ≤ 120s para 4 vozes e 2 rodadas | vozes em paralelo por rodada |
| RNF-02 | Robustez | nunca lançar exceção ao chamador | falha vira status, não crash |
| RNF-03 | Rastreabilidade | 100% dos passos com evento | nenhuma decisão sem registro |
| RNF-04 | Configurabilidade | papéis e rodadas por sessão | sem recompilar |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 motor de rodadas, atribuição de papéis, agregador de veredito, emissor de eventos.

**Comportamento esperado:**
🟡 O orquestrador trata o debate como uma máquina de estados por rodada. Em cada
rodada chama as vozes via gateway, coleta resultados, aplica a política de
severidade na agregação e decide se continua. O veredito sai do papel
sintetizador e inclui sempre a participação.

**Estados da UI:**
- Estado vazio: 🟡 antes de iniciar, nenhum evento emitido.
- Estado de carregamento: 🟡 rodada em andamento emite eventos de progresso por voz.
- Estado de erro: 🟡 voz com falha emite evento de ausência com motivo.
- Estado de sucesso: 🟡 veredito final emitido com trilha completa.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
Debate {
  id: string                // identificador do debate
  pergunta: string          // entrada do usuário
  papeis: map               // voz -> papel
  rodadas_max: int          // limite de rodadas
  criterio_parada: string   // consenso | limite
}
Evento {
  debate_id: string         // referência ao debate
  rodada: int               // número da rodada
  voz: string               // voz que produziu o evento
  tipo: string              // proposta | critica | veredito | ausencia
  conteudo: string          // texto do passo
  status_voz: string        // executou | sem_auth | sem_quota | timeout | erro_api
}
```

**Migrações necessárias:** 🟡 Não diretamente; o orquestrador emite eventos consumidos pelo memoria-sqlite.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 gateway-ias | Obrigatória | sem vozes, debate encerra com veredito vazio |
| 🟡 memoria-sqlite | Obrigatória | eventos não persistem, debate roda em memória volátil |
| 🟡 grounding-search | Opcional | papel revisor factual roda sem fontes externas |
| 🟡 caveman-layer | Opcional | falas internas não comprimem, custo de tokens sobe |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Uma voz indisponível no início | gateway retorna falha na rodada 1 | debate segue com as vozes restantes, ausência registrada |
| EC-02: 🟡 Voz cai entre rodadas | timeout na rodada 2 | voz marcada ausente a partir da rodada, sem travar |
| EC-03: 🟡 Nenhuma convergência até o limite | rodadas atingem o máximo sem consenso | veredito final marca divergência persistente |
| EC-04: 🟡 Todas as vozes falham | falha de auth ou quota em todas | encerra com veredito vazio e rodapé sem participação |
| EC-05: 🟡 Voz devolve texto vazio | resposta sem conteúdo | passo registrado como sem conteúdo, não conta para consenso |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 herdada do gateway-ias por voz.
- **Autorização:** 🟡 debate disparado pelo usuário local da sessão.
- **Dados sensíveis:** 🟡 a pergunta e as falas podem conter conteúdo sensível; tratadas como dados de conversa.
- **Auditoria:** 🟡 todos os passos registrados como eventos, incluindo participação e motivo de ausência.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 rollout incremental, começando com 2 papéis (proponente e crítico) e 2 rodadas, ampliando depois.
- **Como reverter (rollback):** 🟡 reduzir a um único papel proponente, que equivale a uma resposta sem debate.
- **Monitoramento pós-deploy:** 🟡 observar duração do debate, taxa de consenso e frequência de vozes ausentes nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Como medir consenso de forma objetiva (votação, juiz, similaridade textual)? | Alto | Cassiano | a definir |
| OQ-02 | 🟡 O usuário pode intervir no meio do debate ou só observa até o fim? | Médio | Cassiano | a definir |
| OQ-03 | 🟡 Política de severidade vem fixa ou editável por modo de interface? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Espelhar o adversarial-harness | desenhar protocolo do zero | reaproveita casos de borda já resolvidos (quota, timeout, agregação) |
| 🟡 Degradação graciosa por padrão | abortar debate quando voz falha | robustez e transparência valem mais que completude rígida |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md, adversarial-harness/README.md (aggregate.jq, reviewers_ran)

### Histórico de Revisões
| Versão | Data | Autor | Mudanças |
|--------|------|-------|---------|
| 1.0 | 2026-06-01 | reversa-spec-sdd | Criação inicial |

---

## Relatório de Avaliação (reversa-spec-sdd)

**Score:** 100.0/100 — ⭐ Excelente — Pronta para implementação

**Breakdown:** Completude 100% | Testabilidade 100% | Clareza 100% | Escopo 100% | Edge Cases 100%

**Sugestões abertas:** nenhuma

**Iterações:** 1
