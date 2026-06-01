# Spec: caveman-layer

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Camada transversal de compressão de tokens que reduz o tamanho das falas
internas trocadas entre as vozes durante o debate, preservando o conteúdo
técnico e mantendo o veredito final em prosa normal, com nível de compressão
ajustável.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Um debate de quatro vozes em várias rodadas multiplica o consumo de tokens:
cada proposta, crítica e revisão entra como contexto da próxima chamada. Sem
compressão, o custo e a latência crescem a ponto de inviabilizar uso real.

**Evidências:**
🟡 O projeto caveman demonstra redução de 65 a 75 por cento na saída de agentes
mantendo precisão técnica. O PRD lista o risco de latência somada das vozes e
define a eficiência de tokens como métrica de sucesso.

**Por que agora:**
🟡 Ataca diretamente a premissa perigosa de custo e latência do debate
multiagente, em conjunto com os limites de rodada do orquestrador.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Comprimir falas internas do debate antes de virarem contexto da próxima chamada.
- [ ] G-02: 🟡 Preservar o sinal técnico de forma que a compressão não degrade o debate.
- [ ] G-03: 🟡 Manter o veredito final voltado ao usuário em prosa normal.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Redução de tokens nas falas internas | 0% | ≥ 60% | 3 meses |
| 🟡 Degradação de qualidade do veredito com compressão | indefinido | ≤ 5% | 3 meses |
| 🟡 Níveis de compressão disponíveis | 0 | ≥ 3 | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não comprime o veredito final mostrado ao usuário.
- NG-02: 🟡 O componente não altera a lógica do debate; só transforma texto intermediário.
- NG-03: 🟡 O componente não decide quantas rodadas ocorrem; isso é do orquestrador-debate.
- NG-04: 🟡 O componente não comprime a pergunta original do usuário.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 O orquestrador-debate, que aplica a compressão entre rodadas.
**Usuário secundário:** 🟡 Caio, que mede a economia de tokens por debate.

**Jornada atual (sem a feature):**
🟡 Todo o texto verboso de cada rodada entra inteiro no contexto seguinte, elevando custo e latência.

**Jornada futura (com a feature):**
🟡 As falas internas são comprimidas antes de virar contexto, reduzindo tokens sem o usuário perceber perda no veredito.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve comprimir o texto de uma fala interna antes de inseri-lo no contexto da próxima chamada | Must | Texto comprimido tem menos tokens que o original |
| RF-02 | 🟡 O sistema deve oferecer níveis de compressão configuráveis (leve, padrão, agressivo) | Must | Nível agressivo reduz mais tokens que o leve |
| RF-03 | 🟡 O sistema deve preservar termos técnicos, números e identificadores na compressão | Must | Identificadores e valores numéricos permanecem no texto comprimido |
| RF-04 | 🟡 O sistema deve manter o veredito final sem compressão | Must | Veredito ao usuário aparece em prosa normal |
| RF-05 | 🟡 O sistema deve registrar a contagem de tokens antes e depois por fala | Should | Registro permite medir a economia por debate |
| RF-06 | 🟡 O sistema deve permitir desligar a compressão por configuração | Must | Com compressão desligada, o texto passa intacto |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 Uma voz produz uma fala interna na rodada atual.
2. 🟡 O componente recebe o texto e o nível de compressão configurado.
3. 🟡 O componente comprime preservando termos técnicos e números.
4. 🟡 O componente registra a contagem de tokens antes e depois.
5. 🟡 Resultado: o texto comprimido entra como contexto da próxima rodada.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Compressão desligada:**
1. 🟡 A configuração indica compressão desligada.
2. 🟡 O componente devolve o texto original sem transformação e sem registro de economia.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Overhead de compressão | < 100ms por fala | não anular o ganho de latência |
| RNF-02 | Preservação de sinal | termos técnicos intactos | validar com lista de termos |
| RNF-03 | Reversibilidade de medição | tokens antes e depois registrados | base para a métrica de economia |
| RNF-04 | Configurabilidade | nível por sessão | sem recompilar |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 transformador de texto intermediário, contador de tokens, configuração de nível.

**Comportamento esperado:**
🟡 O componente intercepta a fala interna entre a saída de uma voz e a montagem do
contexto da próxima. Aplica a transformação do nível escolhido, mede tokens e
deixa o veredito final passar sem tocar.

**Estados da UI:**
- Estado vazio: 🟡 sem debate ativo, sem compressão aplicada.
- Estado de carregamento: 🟡 não há espera perceptível ao usuário.
- Estado de erro: 🟡 falha de compressão deixa o texto original passar como fallback.
- Estado de sucesso: 🟡 economia de tokens registrada e exibida no painel do debate.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
RegistroCompressao {
  id: string           // identificador
  evento_id: string    // fala interna comprimida
  nivel: string        // leve | padrao | agressivo
  tokens_antes: int    // contagem original
  tokens_depois: int   // contagem comprimida
}
```

**Migrações necessárias:** 🟡 Sim, tabela de registro de compressão ligada a evento, opcional para a métrica de economia.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 caveman | Obrigatória | sem o motor de compressão, o componente passa o texto intacto |
| 🟡 orquestrador-debate | Obrigatória | sem debate, não há fala para comprimir |
| 🟡 export-metricas | Consumidor | usa os registros de economia de tokens |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Motor de compressão indisponível | caveman ausente ou falha | texto original passa como fallback, sem travar |
| EC-02: 🟡 Texto já curto | fala menor que o limite mínimo | dispensa compressão e passa intacto |
| EC-03: 🟡 Compressão remove termo técnico | termo crítico ausente no resultado | validação rejeita e usa o texto original |
| EC-04: 🟡 Compressão degrada o debate | métrica de qualidade cai além do limite | sistema sugere reduzir o nível de compressão |
| EC-05: 🟡 Conteúdo só de código | fala é um bloco de código | preserva o bloco sem comprimir o conteúdo do código |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 componente interno, sem acesso externo.
- **Autorização:** 🟡 acionado apenas pelo orquestrador.
- **Dados sensíveis:** 🟡 opera sobre texto de debate; não envia conteúdo a serviço externo além do necessário ao motor.
- **Auditoria:** 🟡 registra tokens antes e depois, sem expor a fala em log.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 rollout no nível leve primeiro, com comparação A/B contra debate sem compressão.
- **Como reverter (rollback):** 🟡 desligar a compressão por configuração; o debate roda com texto integral.
- **Monitoramento pós-deploy:** 🟡 observar economia de tokens e métrica de qualidade do veredito nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Como o caveman é invocado no runtime: CLI, middleware MCP ou biblioteca? | Alto | Cassiano | a definir |
| OQ-02 | 🟡 Qual o limite de degradação aceitável antes de reduzir o nível automaticamente? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Comprimir só falas internas | comprimir tudo incluindo o veredito | preserva a leitura do usuário e ataca o custo onde ele se concentra |
| 🟡 Compressão com fallback | falhar quando o motor cai | robustez: melhor texto integral que debate travado |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md, github.com/JuliusBrussee/caveman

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
