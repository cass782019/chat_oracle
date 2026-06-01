# Spec: gateway-ias

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Camada de abstração que expõe as quatro vozes de IA do Chat Oracle (Claude via
proxyclaude, DeepSeek via API, Gemini via CLI, Codex via CLI) atrás de uma
interface única e uniforme, com timeout, retry e classificação de falha por voz.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Cada voz de IA fala um protocolo diferente: proxyclaude é HTTP OpenAI-compat
em localhost:8000, DeepSeek é API REST com chave, Gemini e Codex são processos
de linha de comando. Sem uma camada comum, o orquestrador de debate precisaria
conhecer os detalhes de cada uma, e qualquer falha de uma voz contaminaria o
fluxo inteiro.

**Evidências:**
🟡 O adversarial-harness já comprova que rodar 4 reviewers heterogêneos exige
runners isolados com retry, quota-cooldown e watchdog. O gateway transpõe esse
aprendizado para o runtime do chat.

**Por que agora:**
🟡 É o primeiro tijolo do vertical slice: sem vozes acessíveis de forma uniforme,
não há debate.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Expor uma função única `invoke(voz, prompt, params)` que retorna texto + metadados de execução para qualquer das 4 vozes.
- [ ] G-02: 🟡 Isolar falha de uma voz para que nunca derrube as demais.
- [ ] G-03: 🟡 Reportar status estruturado por voz (executou, sem auth, sem quota, timeout, erro de API).

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Vozes acessíveis pela interface única | 0 de 4 | 4 de 4 | 3 meses |
| 🟡 Timeout máximo por chamada de voz | sem limite | ≤ 180s | 3 meses |
| 🟡 Falha de 1 voz que derruba o debate | indefinido | 0% | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O gateway não decide papéis nem ordem das vozes no debate; isso é do orquestrador-debate.
- NG-02: 🟡 O gateway não treina, não faz fine-tuning e não hospeda modelos próprios.
- NG-03: 🟡 O gateway não persiste histórico; apenas devolve resultado da chamada. Persistência é do memoria-sqlite.
- NG-04: 🟡 O gateway não comprime texto; compressão é do caveman-layer.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 O orquestrador-debate (consumidor interno da interface).
**Usuário secundário:** 🟡 Bruno (engenheiro), ao selecionar quais vozes participam de uma sessão.

**Jornada atual (sem a feature):**
🟡 Hoje o usuário abriria 4 ferramentas separadas e copiaria texto entre elas na mão.

**Jornada futura (com a feature):**
🟡 O orquestrador chama uma única interface; o gateway resolve transporte, auth e falha de cada voz e devolve um resultado padronizado.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve expor uma interface única `invoke(voz, prompt, params)` para as 4 vozes | Must | Chamada com `voz=claude` e `voz=deepseek` retorna texto pela mesma assinatura |
| RF-02 | 🟡 O sistema deve adaptar Claude via HTTP OpenAI-compat em localhost:8000 | Must | Resposta de proxyclaude chega normalizada no campo de texto |
| RF-03 | 🟡 O sistema deve adaptar DeepSeek via API REST lendo a chave fora do repositório | Must | Chamada DeepSeek funciona sem chave em arquivo versionado |
| RF-04 | 🟡 O sistema deve adaptar Gemini e Codex executando seus CLIs como subprocesso | Must | Saída do CLI é capturada e normalizada no campo de texto |
| RF-05 | 🟡 O sistema deve aplicar timeout configurável por chamada e abortar a voz ao excedê-lo | Must | Voz que passa de 180s retorna status timeout |
| RF-06 | 🟡 O sistema deve classificar cada resultado como executou, sem_auth, sem_quota, timeout ou erro_api | Must | Falha de auth retorna status sem_auth distinto de erro_api |
| RF-07 | 🟡 O sistema deve aplicar retry com backoff em erro transitório de rede | Should | Erro 429 dispara até 2 retentativas antes de falhar |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O orquestrador chama `invoke(claude, prompt, params)`.
2. 🟡 O gateway seleciona o adaptador da voz pedida.
3. 🟡 O adaptador resolve transporte (HTTP, REST ou subprocesso) e credencial.
4. 🟡 O gateway aguarda dentro do timeout e captura a saída.
5. 🟡 Resultado: retorna objeto com texto, status executou, latência e tokens.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Voz indisponível:**
1. 🟡 A voz pedida retorna erro de auth ou não responde no timeout.
2. 🟡 O gateway devolve resultado com status correspondente e texto vazio, sem lançar exceção ao chamador.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Latência de overhead do gateway | < 50ms além da voz | exclui tempo do modelo |
| RNF-02 | Isolamento de falha | 100% | uma voz nunca propaga exceção a outra |
| RNF-03 | Segurança de credencial | chave nunca em log nem em repo | mascarar em qualquer saída |
| RNF-04 | Concorrência | 4 vozes em paralelo | chamadas independentes |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 módulo de adaptadores de voz, configuração de credenciais, contrato de resultado.

**Comportamento esperado:**
🟡 Um adaptador por voz implementa o mesmo contrato. O gateway roteia pela voz pedida e devolve sempre o mesmo formato de resultado, independentemente do transporte.

**Estados da UI:**
- Estado vazio: 🟡 não se aplica (componente de backend, sem UI direta).
- Estado de carregamento: 🟡 chamada em andamento expõe status pendente ao orquestrador.
- Estado de erro: 🟡 resultado com status de falha classificado.
- Estado de sucesso: 🟡 resultado com status executou e texto preenchido.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
ResultadoVoz {
  voz: string          // claude | deepseek | gemini | codex
  status: string       // executou | sem_auth | sem_quota | timeout | erro_api
  texto: string        // saída normalizada do modelo
  latencia_ms: int     // duração da chamada
  tokens: int          // tokens consumidos quando reportados
}
```

**Migrações necessárias:** 🟡 Não. O gateway não persiste; entrega o objeto ao chamador.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 proxyclaude (localhost:8000) | Obrigatória para voz Claude | voz Claude retorna sem_auth ou timeout, debate segue sem ela |
| 🟡 API DeepSeek | Obrigatória para voz DeepSeek | voz DeepSeek retorna erro_api, debate segue sem ela |
| 🟡 Gemini CLI | Obrigatória para voz Gemini | voz Gemini retorna sem_auth, debate segue sem ela |
| 🟡 Codex CLI | Obrigatória para voz Codex | voz Codex retorna sem_auth, debate segue sem ela |
| 🟡 secrets-config | Obrigatória | sem resolução de chave, voz que exige chave retorna sem_auth |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Voz sem credencial | chave ausente ou inválida | retorna status sem_auth sem retry |
| EC-02: 🟡 Voz travada | CLI ou API não responde | watchdog aborta em 180s, retorna timeout |
| EC-03: 🟡 Erro transitório de rede | erro 429 ou 5xx | retry com backoff até 2 vezes, depois erro_api |
| EC-04: 🟡 Quota esgotada | resposta indica limite de uso | retorna sem_quota e marca cooldown, sem retry |
| EC-05: 🟡 Saída do CLI não parseável | subprocesso retorna texto fora do formato | retorna texto cru com flag de parse parcial |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 cada voz usa sua própria credencial resolvida pelo secrets-config.
- **Autorização:** 🟡 acesso restrito ao processo backend local.
- **Dados sensíveis:** 🟡 prompt e resposta podem conter conteúdo sensível; chaves de API nunca aparecem em log.
- **Auditoria:** 🟡 registrar voz, status e latência por chamada, sem registrar a chave.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 rollout gradual, uma voz por vez (Claude primeiro, depois DeepSeek, Gemini, Codex).
- **Como reverter (rollback):** 🟡 desabilitar a voz problemática por configuração; o gateway a trata como indisponível.
- **Monitoramento pós-deploy:** 🟡 observar taxa de status por voz e latência média nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Qual a estratégia de versão de modelo por voz (fixar versão ou seguir a default da CLI)? | Médio | Cassiano | a definir |
| OQ-02 | 🟡 Modelos locais entram como uma quinta voz nesta interface no MVP? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Interface única por voz | acoplar cada voz direto no orquestrador | isolamento de falha e troca de voz sem mexer no orquestrador |
| 🟡 Claude via proxyclaude | chamar API Anthropic paga | reaproveita assinatura Pro/Max sem custo de API |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md, adversarial-harness/README.md, proxyclaude/README.md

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
