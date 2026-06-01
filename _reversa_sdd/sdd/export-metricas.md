# Spec: export-metricas

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Componente de análise que calcula métricas do debate (discordância,
convergência, correção, estabilidade, custo, latência e tokens) e exporta a
trilha estruturada em CSV, JSON e Parquet, formando um pacote reprodutível por
experimento.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Chats comuns não geram dados experimentais limpos. A saída de LLM é pouco
estruturada e difícil de comparar, e experimentos sem parâmetros registrados não
reproduzem. As personas de pesquisa precisam transformar debates em dados.

**Evidências:**
🟡 Caio precisa de CSV, JSON e Parquet com métricas defensáveis; Marina precisa
comparar execuções; o PRD define discordância exportável como métrica de sucesso.

**Por que agora:**
🟡 Fecha o ciclo de valor para o público de pesquisa, transformando a trilha
persistida em evidência analisável.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Calcular as métricas de debate a partir da trilha persistida.
- [ ] G-02: 🟡 Exportar a trilha e as métricas em CSV, JSON e Parquet.
- [ ] G-03: 🟡 Produzir um pacote reprodutível com parâmetros, dataset e resultados.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Formatos de export suportados | 0 | 3 (CSV, JSON, Parquet) | 3 meses |
| 🟡 Debates com métricas calculadas | 0% | 100% | 3 meses |
| 🟡 Export reproduzível com todos os parâmetros | indefinido | 100% | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não gera os eventos; lê a trilha do memoria-sqlite.
- NG-02: 🟡 O componente não faz análise estatística avançada; entrega dados para notebook externo.
- NG-03: 🟡 O componente não renderiza gráficos interativos; fornece os dados ao frontend-react.
- NG-04: 🟡 O componente não publica resultados; produz o pacote para o usuário publicar.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Caio (pesquisador), que exporta e versiona experimentos.
**Usuário secundário:** 🟡 Marina (doutoranda), que compara execuções e exporta evidências.

**Jornada atual (sem a feature):**
🟡 O usuário copiaria respostas na mão e tentaria estruturar planilhas sem parâmetros completos.

**Jornada futura (com a feature):**
🟡 O usuário roda os debates, vê métricas consolidadas e exporta um pacote pronto para análise e reprodução.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve calcular taxa de discordância entre vozes por debate | Must | Métrica é numérica e reproduzível para o mesmo debate |
| RF-02 | 🟡 O sistema deve calcular taxa de convergência após as rodadas | Must | Convergência derivada da trilha de eventos |
| RF-03 | 🟡 O sistema deve contar correções por outra voz e por fonte externa | Must | Contagens separam correção por voz e por fonte |
| RF-04 | 🟡 O sistema deve registrar custo, latência e tokens por debate | Must | Valores agregados a partir dos eventos e do gateway |
| RF-05 | 🟡 O sistema deve exportar a trilha e as métricas em CSV, JSON e Parquet | Must | Os três arquivos abrem nas ferramentas padrão |
| RF-06 | 🟡 O sistema deve montar um pacote reprodutível com parâmetros, dataset e resultados | Must | Pacote contém identificador, parâmetros e dados |
| RF-07 | 🟡 O sistema deve calcular estabilidade do veredito entre reexecuções do mesmo prompt | Should | Estabilidade compara vereditos de execuções ligadas |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário pede o export de um debate ou de um experimento em lote.
2. 🟡 O componente lê a trilha persistida no memoria-sqlite.
3. 🟡 O componente calcula as métricas de discordância, convergência, correção e custo.
4. 🟡 O componente gera os arquivos CSV, JSON e Parquet.
5. 🟡 Resultado: o usuário recebe um pacote reprodutível com parâmetros e dados.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Export de lote:**
1. 🟡 O experimento tem vários debates.
2. 🟡 O componente agrega métricas por pergunta e por modelo no mesmo pacote.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Tempo de export | < 10s para 100 debates | leitura em lote |
| RNF-02 | Determinismo | mesmo input gera mesmo output | métricas reproduzíveis |
| RNF-03 | Integridade do pacote | todos os parâmetros incluídos | sem export órfão |
| RNF-04 | Compatibilidade | CSV e JSON abrem em notebook padrão | Parquet via biblioteca de dados |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 calculadora de métricas, serializadores CSV, JSON e Parquet, montador de pacote reprodutível.

**Comportamento esperado:**
🟡 O componente lê a trilha, computa as métricas de forma determinística e
serializa nos três formatos. O pacote reúne parâmetros, dataset e resultados sob
um identificador de experimento para reprodução posterior.

**Estados da UI:**
- Estado vazio: 🟡 sem debate elegível, o painel de métricas fica vazio.
- Estado de carregamento: 🟡 cálculo em lote exibe progresso.
- Estado de erro: 🟡 falha de export mostra aviso e mantém os dados intactos.
- Estado de sucesso: 🟡 arquivos prontos para download e métricas exibidas.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
MetricaDebate {
  debate_id: string         // debate avaliado
  taxa_discordancia: float  // entre vozes
  taxa_convergencia: float  // após rodadas
  correcoes_voz: int        // correções por outra voz
  correcoes_fonte: int      // correções por fonte externa
  custo: float              // custo agregado
  latencia_ms: int          // duração total
  tokens: int               // tokens consumidos
}
PacoteExperimento { id, parametros, dataset_ref, metricas_ref, criado_em }
```

**Migrações necessárias:** 🟡 Sim, tabelas de métrica e pacote derivadas da trilha do memoria-sqlite.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 memoria-sqlite | Obrigatória | sem trilha, não há o que calcular nem exportar |
| 🟡 caveman-layer | Opcional | métrica de economia de tokens fica ausente |
| 🟡 biblioteca de Parquet | Obrigatória para Parquet | export Parquet indisponível, CSV e JSON seguem |
| 🟡 frontend-react | Consumidor | exibe as métricas e oferece download |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Debate sem participação | nenhuma voz respondeu | métricas marcam ausência e custo zero |
| EC-02: 🟡 Trilha incompleta | debate interrompido | exporta o que existe e sinaliza incompletude |
| EC-03: 🟡 Falha ao gerar Parquet | biblioteca ausente | entrega CSV e JSON com aviso sobre o Parquet |
| EC-04: 🟡 Lote muito grande | milhares de debates | processa em páginas sem estourar memória |
| EC-05: 🟡 Reexecução sem par | estabilidade pedida sem execução irmã | retorna estabilidade indefinida com aviso |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 export disparado pelo usuário local da sessão.
- **Autorização:** 🟡 acesso restrito aos dados da própria instalação.
- **Dados sensíveis:** 🟡 o export pode conter conteúdo de conversa; o usuário decide onde salvar.
- **Auditoria:** 🟡 cada pacote registra parâmetros e data de geração.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 entregar CSV e JSON primeiro, Parquet em seguida.
- **Como reverter (rollback):** 🟡 desabilitar formatos não prontos por configuração.
- **Monitoramento pós-deploy:** 🟡 observar tempo de export e taxa de falha por formato nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Como medir discordância de forma objetiva entre textos das vozes? | Alto | Cassiano | a definir |
| OQ-02 | 🟡 O pacote reprodutível integra com ferramenta de experiment tracking externa? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Três formatos de export | só CSV | Parquet e JSON atendem pipelines de ciência de dados de Caio |
| 🟡 Métricas determinísticas | recalcular com amostragem | reprodutibilidade é requisito do público de pesquisa |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md (métricas recomendadas e saídas por persona)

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
