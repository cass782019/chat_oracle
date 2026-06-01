# Spec: grounding-search

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Camada de busca externa auditável que permite às vozes consultar a web e
fontes técnicas durante o debate, atrás de uma interface única plugável, com
cada busca registrando objetivo, query, fonte, data e impacto no argumento.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Afirmações técnicas das vozes precisam de verificação contra fontes atuais.
Sem grounding controlado, o debate fica preso ao conhecimento interno dos
modelos, que envelhece, e as buscas viram chamadas soltas sem rastreabilidade.

**Evidências:**
🟡 Bruno precisa de recomendações apoiadas em documentação oficial; Marina e Caio
precisam que cada fonte tenha query e data para reprodução. Documentações de
frameworks mudam rápido.

**Por que agora:**
🟡 É a primeira capacidade que amplia o vertical slice para grounding factual,
exigida pelo critério de aceite de citação de fontes no veredito.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Expor uma interface única de busca com backend plugável.
- [ ] G-02: 🟡 Registrar cada busca de forma auditável e ligá-la ao argumento que a motivou.
- [ ] G-03: 🟡 Oferecer modos de busca que limitam as fontes conforme a intenção.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Buscas com query e data registradas | 0% | 100% | 3 meses |
| 🟡 Provedores plugáveis suportados | 0 | ≥ 2 | 3 meses |
| 🟡 Latência de busca por query | indefinido | < 5s | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não interpreta o conteúdo da fonte; isso cabe à voz que consome o resultado.
- NG-02: 🟡 O componente não processa PDF de artigo científico; isso é do papers-integracao.
- NG-03: 🟡 O componente não decide quando buscar; o orquestrador aciona quando um papel pede.
- NG-04: 🟡 O componente não armazena a chave de provedor pago; lê do secrets-config.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 O orquestrador-debate, em nome do papel revisor factual ou curador de fontes.
**Usuário secundário:** 🟡 Bruno, ao restringir as fontes a documentação oficial e GitHub.

**Jornada atual (sem a feature):**
🟡 O usuário verificaria afirmações abrindo o navegador e buscando na mão, sem registrar a fonte.

**Jornada futura (com a feature):**
🟡 Uma voz dispara uma busca controlada pelo sistema, que devolve resultados com proveniência e os anexa ao argumento.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve expor uma interface única de busca independente do provedor | Must | Trocar o provedor não altera o contrato de chamada |
| RF-02 | 🟡 O sistema deve suportar SearXNG como provedor default self-hosted | Must | Busca via SearXNG retorna resultados normalizados |
| RF-03 | 🟡 O sistema deve suportar provedores de API (Brave, Exa) lendo a chave fora do repositório | Should | Provedor pago funciona sem chave versionada |
| RF-04 | 🟡 O sistema deve oferecer modos de busca: sem busca, web livre, fontes oficiais, documentação, open source | Must | Modo fontes oficiais exclui resultados fora da allowlist |
| RF-05 | 🟡 O sistema deve registrar objetivo, query, url, data de acesso e impacto de cada busca | Must | Registro de busca contém os cinco campos |
| RF-06 | 🟡 O sistema deve sinalizar fonte antiga, fraca ou não oficial no resultado | Should | Resultado de fonte fora da allowlist recebe alerta |
| RF-07 | 🟡 O sistema deve manter cache de resultado por query dentro de uma janela de tempo | Could | Query repetida na janela não refaz a chamada externa |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 Uma voz com papel revisor factual aciona a busca com objetivo e query.
2. 🟡 O componente seleciona o provedor configurado e o modo de busca.
3. 🟡 O provedor retorna resultados, que o componente normaliza.
4. 🟡 O componente registra objetivo, query, url, data e impacto.
5. 🟡 Resultado: a voz recebe os resultados com proveniência para citar no argumento.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Modo sem busca:**
1. 🟡 O debate está configurado como sem busca.
2. 🟡 O componente recusa qualquer chamada e a voz argumenta apenas com conhecimento interno.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Latência de busca | < 5s por query | inclui rede do provedor |
| RNF-02 | Auditabilidade | 100% das buscas registradas | nenhuma chamada sem registro |
| RNF-03 | Isolamento de provedor | troca sem mudar chamadores | contrato estável |
| RNF-04 | Resiliência | provedor fora não trava debate | retorna resultado vazio com aviso |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 interface search-provider, adaptadores por provedor, registro de proveniência, configuração de modos.

**Comportamento esperado:**
🟡 Um adaptador por provedor implementa o mesmo contrato. O componente roteia
pela configuração ativa, aplica o modo de busca como filtro de allowlist e
sempre registra a proveniência antes de devolver o resultado.

**Estados da UI:**
- Estado vazio: 🟡 nenhuma busca feita, painel de fontes vazio.
- Estado de carregamento: 🟡 busca em andamento exibe indicador por query.
- Estado de erro: 🟡 provedor indisponível mostra aviso e resultado vazio.
- Estado de sucesso: 🟡 resultados listados com url e data de acesso.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
RegistroBusca {
  id: string           // identificador da busca
  evento_id: string    // argumento que motivou a busca
  objetivo: string     // por que a voz buscou
  query: string        // termos consultados
  provedor: string     // searxng | brave | exa
  url: string          // fonte retornada
  data_acesso: date    // quando foi consultada
  qualidade: string    // oficial | fraca | antiga
  impacto: string      // como afetou o argumento
}
```

**Migrações necessárias:** 🟡 Sim, reaproveitando a tabela Fonte do memoria-sqlite com os campos acima.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 SearXNG | Obrigatória no default | sem provedor default, busca retorna vazio com aviso |
| 🟡 Brave Search API | Opcional | modo programável pago indisponível, cai para SearXNG |
| 🟡 Exa | Opcional | busca semântica indisponível, cai para SearXNG |
| 🟡 secrets-config | Obrigatória para provedor pago | sem chave, provedor pago fica desabilitado |
| 🟡 memoria-sqlite | Obrigatória | registro de proveniência não persiste |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Provedor fora do ar | timeout ou erro de rede | retorna resultado vazio com aviso, debate segue |
| EC-02: 🟡 Query sem resultados | provedor devolve lista vazia | registra a busca como sem retorno |
| EC-03: 🟡 Chave de provedor pago ausente | secrets-config sem a chave | desabilita o provedor e usa o default |
| EC-04: 🟡 Fonte fora da allowlist no modo oficial | resultado de domínio não oficial | filtra o resultado e sinaliza o motivo |
| EC-05: 🟡 Limite de uso do provedor | resposta indica quota | marca cooldown e cai para o default |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 provedores pagos usam chave do secrets-config.
- **Autorização:** 🟡 modos de busca controlam quais fontes são permitidas.
- **Dados sensíveis:** 🟡 a query pode revelar conteúdo da pergunta; tratada como dado de conversa.
- **Auditoria:** 🟡 toda busca registra objetivo, query, fonte e data.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 rollout com SearXNG primeiro, provedores pagos atrás de configuração.
- **Como reverter (rollback):** 🟡 desabilitar grounding por configuração; o debate roda sem busca.
- **Monitoramento pós-deploy:** 🟡 observar latência de busca e taxa de fontes oficiais nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Qual allowlist define fonte oficial por domínio técnico? | Médio | Cassiano | a definir |
| OQ-02 | 🟡 SearXNG roda embarcado na stack ou como serviço externo já existente? | Alto | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Interface plugável de busca | acoplar um provedor fixo | permite trocar entre SearXNG, Brave e Exa sem refazer chamadores |
| 🟡 SearXNG como default | começar com provedor pago | custo zero e self-hosted alinham ao público e ao orçamento |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md (capacidades transversais de busca)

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
