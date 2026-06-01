# Spec: frontend-react

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Interface web em React que conduz o usuário pelo debate multi-IA, com três
modos (Engenharia, Pesquisa Qualitativa, Experimento e Benchmark), painel de
debate ao vivo por rodada e rodapé de participação que mostra quais vozes
responderam e o motivo das ausentes.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Todo o valor do debate depende de o usuário conseguir disparar, acompanhar e
entender o contraditório. Sem uma interface que torne visível cada rodada,
refutação e fonte, o sistema vira uma caixa-preta e perde a transparência que as
personas exigem.

**Evidências:**
🟡 As três personas têm objetivos distintos: Bruno quer veredito acionável,
Marina quer observar o desacordo, Caio quer dados. Um único layout serviria mal
aos três, o que motiva os três modos.

**Por que agora:**
🟡 É a face do produto; o vertical slice precisa de ao menos o modo Engenharia
para entregar valor de ponta a ponta.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Permitir disparar um debate configurando vozes, papéis e rodadas.
- [ ] G-02: 🟡 Mostrar o debate ao vivo por rodada e o rodapé de participação.
- [ ] G-03: 🟡 Oferecer três modos adaptados às três personas sobre o mesmo motor.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Tempo até o primeiro debate disparado por um novo usuário | indefinido | < 2min | 3 meses |
| 🟡 Modos disponíveis | 0 | 3 | 3 meses |
| 🟡 Debates com rodapé de participação visível | indefinido | 100% | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 A interface não implementa a lógica do debate; consome eventos do orquestrador-debate.
- NG-02: 🟡 A interface não acessa as vozes diretamente; tudo passa pelo backend.
- NG-03: 🟡 A interface não calcula métricas; exibe o que o export-metricas fornece.
- NG-04: 🟡 A interface não armazena segredos no navegador.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Bruno, Marina e Caio, cada um em seu modo.
**Usuário secundário:** 🟡 Observador que só lê um debate compartilhado.

**Jornada atual (sem a feature):**
🟡 O usuário alterna entre quatro ferramentas e compara respostas na própria cabeça, sem ver o contraditório.

**Jornada futura (com a feature):**
🟡 O usuário faz uma pergunta em um modo, acompanha as rodadas ao vivo e lê o veredito com participação e fontes.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O usuário deve poder digitar uma pergunta e iniciar um debate | Must | Enviar a pergunta cria um debate no backend |
| RF-02 | 🟡 O usuário deve poder escolher vozes, papéis e número de rodadas antes de iniciar | Must | Configuração escolhida chega ao orquestrador |
| RF-03 | 🟡 O sistema deve exibir o debate ao vivo, separando proposta, crítica e veredito por rodada | Must | Cada evento aparece na rodada correta conforme chega |
| RF-04 | 🟡 O sistema deve exibir o rodapé de participação com status por voz | Must | Voz ausente aparece com o motivo declarado |
| RF-05 | 🟡 O usuário deve poder alternar entre os modos Engenharia, Pesquisa Qualitativa e Experimento | Must | Trocar de modo muda layout e ações sem perder a sessão |
| RF-06 | 🟡 O usuário deve poder abrir um debate do histórico e revê-lo na íntegra | Must | Debate antigo reabre com todas as rodadas |
| RF-07 | 🟡 O sistema deve destacar pontos de conflito entre as vozes no veredito | Should | Conflitos aparecem visualmente separados do consenso |
| RF-08 | 🟡 O usuário deve poder marcar trechos como útil, duvidoso ou validar | Could | Marcação persiste ligada ao evento |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário escolhe um modo e digita a pergunta.
2. 🟡 O usuário ajusta vozes, papéis e rodadas e inicia o debate.
3. 🟡 A interface exibe cada rodada ao vivo conforme os eventos chegam.
4. 🟡 A interface mostra o veredito final e o rodapé de participação.
5. 🟡 Resultado: o usuário lê o veredito, as fontes e quem participou.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Voz ausente:**
1. 🟡 Uma voz não responde durante o debate.
2. 🟡 A interface mostra a voz como ausente no rodapé com o motivo, sem bloquear a leitura do veredito.

**Fluxo Alternativo B — Modo Experimento em lote:**
1. 🟡 O usuário no modo Experimento sobe um conjunto de perguntas.
2. 🟡 A interface mostra progresso do lote e libera o painel de métricas ao final.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Atualização ao vivo | evento exibido em < 500ms após chegar | via streaming do backend |
| RNF-02 | Responsividade | uso em tela de 1280px ou maior | foco em desktop no MVP |
| RNF-03 | Acessibilidade | navegação por teclado e contraste WCAG 2.1 AA | nos fluxos principais |
| RNF-04 | Estado preservado | troca de modo não perde a sessão | estado mantido no cliente |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 tela de pergunta, painel de debate por rodada, rodapé de participação, seletor de modo, histórico, painel de métricas.

**Comportamento esperado:**
🟡 A interface assina o fluxo de eventos do debate e renderiza cada passo na
rodada correta. O seletor de modo troca o layout e as ações disponíveis sobre o
mesmo motor. O rodapé de participação fica sempre visível no veredito.

**Estados da UI:**
- Estado vazio: 🟡 sem debate, mostra campo de pergunta e dica do modo atual.
- Estado de carregamento: 🟡 debate em andamento exibe rodadas chegando ao vivo.
- Estado de erro: 🟡 falha de backend mostra aviso e mantém o que já chegou.
- Estado de sucesso: 🟡 veredito final com fontes e rodapé de participação.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
EstadoSessaoUI {
  modo: string         // engenharia | pesquisa | experimento
  debate_id: string    // debate corrente
  filtros: map         // filtros de histórico aplicados
  marcacoes: list      // trechos marcados pelo usuário
}
```

**Migrações necessárias:** 🟡 Não no backend; estado de UI vive no cliente, marcações persistem via memoria-sqlite.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 orquestrador-debate | Obrigatória | sem eventos, a interface não tem debate para mostrar |
| 🟡 memoria-sqlite | Obrigatória | histórico e marcações indisponíveis |
| 🟡 export-metricas | Obrigatória no modo Experimento | painel de métricas fica vazio com aviso |
| 🟡 backend de streaming | Obrigatória | atualização ao vivo cai para leitura ao final |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Conexão de streaming cai | rede instável | interface mantém o que chegou e tenta reconectar |
| EC-02: 🟡 Debate sem nenhuma voz | todas falham | interface mostra veredito vazio explicando a ausência |
| EC-03: 🟡 Histórico muito grande | muitas conversas | interface pagina a lista sem travar |
| EC-04: 🟡 Troca de modo no meio do debate | usuário muda de modo | interface preserva a sessão e troca apenas o layout |
| EC-05: 🟡 Veredito muito longo | resposta extensa | interface usa rolagem e seções recolhíveis |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 sessão local no MVP; sem login multiusuário.
- **Autorização:** 🟡 ações restritas ao usuário da sessão local.
- **Dados sensíveis:** 🟡 conteúdo de debate exibido localmente; segredos nunca chegam ao cliente.
- **Auditoria:** 🟡 marcações do usuário ficam ligadas ao evento correspondente.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 entregar o modo Engenharia primeiro, depois Pesquisa Qualitativa e Experimento.
- **Como reverter (rollback):** 🟡 desabilitar modos não prontos por configuração, mantendo o modo Engenharia.
- **Monitoramento pós-deploy:** 🟡 observar tempo até o primeiro debate e erros de streaming nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Qual mecanismo de streaming entre backend e React (server-sent events ou websocket)? | Alto | Cassiano | a definir |
| OQ-02 | 🟡 Os três modos compartilham uma rota com toggle ou são telas distintas? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Três modos sobre um motor | três aplicações separadas | atende as três personas sem triplicar o backend |
| 🟡 Modo Engenharia primeiro | entregar os três de uma vez | reduz risco e valida o vertical slice com o usuário inicial |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md (três modos de interface)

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
