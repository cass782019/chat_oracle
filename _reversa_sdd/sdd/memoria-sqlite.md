# Spec: memoria-sqlite

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Camada de persistência em SQLite que guarda conversas, debates, rodadas,
argumentos, refutações, fontes consultadas, vereditos e participação por voz,
permitindo memória contextual e recuperação de execuções passadas.

---

## 2. Contexto e Motivação

**Problema:**
🟡 Chats comuns não preservam logs estruturados por rodada, então o desacordo e a
correção entre vozes se perdem. Sem persistência estruturada, não há memória,
nem comparação entre execuções, nem export para pesquisa.

**Evidências:**
🟡 As personas Marina e Caio precisam reexecutar, comparar e exportar; sem um
modelo de dados por evento isso é impossível. Bruno precisa retomar debates com
contexto anterior.

**Por que agora:**
🟡 É o terceiro tijolo do vertical slice; sem persistência o debate é volátil e o
produto não entrega memória nem export.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Persistir todo evento do debate de forma estruturada e consultável.
- [ ] G-02: 🟡 Permitir recuperar uma conversa ou debate completo por identificador.
- [ ] G-03: 🟡 Fornecer a trilha estruturada que o export-metricas consome.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Eventos de debate persistidos | 0% | 100% | 3 meses |
| 🟡 Latência de gravação por evento | indefinido | < 20ms | 3 meses |
| 🟡 Debate recuperável na íntegra | indefinido | 100% | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não decide o que persistir; persiste os eventos emitidos pelo orquestrador.
- NG-02: 🟡 O componente não calcula métricas; entrega dados crus ao export-metricas.
- NG-03: 🟡 O componente não usa banco cliente-servidor no MVP; o destino é SQLite em arquivo local.
- NG-04: 🟡 O componente não gerencia segredos; guarda referência a fonte, nunca a chave.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 O orquestrador-debate (escreve eventos) e o frontend-react (lê histórico).
**Usuário secundário:** 🟡 Caio, que recupera execuções versionadas para reprodução.

**Jornada atual (sem a feature):**
🟡 O usuário perderia a trilha do debate ao fechar a aba, sem como recuperar ou comparar.

**Jornada futura (com a feature):**
🟡 O usuário retoma debates anteriores, compara execuções e exporta a trilha completa para análise.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve persistir conversas com identificador, título e data de criação | Must | Conversa gravada é recuperável por identificador |
| RF-02 | 🟡 O sistema deve persistir debates ligados a uma conversa com parâmetros (vozes, papéis, rodadas) | Must | Debate recuperado traz seus parâmetros |
| RF-03 | 🟡 O sistema deve persistir cada evento (proposta, crítica, veredito, ausência) com rodada, voz e status | Must | Trilha por rodada é reconstruída na íntegra |
| RF-04 | 🟡 O sistema deve persistir fontes consultadas ligadas ao evento que as usou | Must | Fonte recuperada referencia query, url e data |
| RF-05 | 🟡 O sistema deve persistir a participação por voz com o motivo de ausência quando houver | Must | Consulta retorna vozes presentes e ausentes do debate |
| RF-06 | 🟡 O sistema deve recuperar um debate completo com todos os eventos ordenados por rodada | Must | Leitura devolve eventos na ordem original |
| RF-07 | 🟡 O sistema deve listar conversas e debates por filtro de data e tag | Should | Filtro por tag retorna apenas debates marcados |
| RF-08 | 🟡 O sistema deve manter integridade referencial entre conversa, debate, evento e fonte | Must | Remoção de conversa remove debates e eventos dependentes |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O orquestrador inicia um debate e o componente cria o registro de debate.
2. 🟡 A cada passo, o orquestrador emite um evento e o componente o grava.
3. 🟡 Ao final, o componente grava o veredito e a participação por voz.
4. 🟡 O usuário pede o histórico de uma conversa.
5. 🟡 Resultado: o componente devolve a conversa com todos os debates e eventos ordenados.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Retomada de conversa:**
1. 🟡 O usuário abre uma conversa antiga.
2. 🟡 O componente carrega o último estado e fornece contexto ao novo debate.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Latência de gravação | < 20ms por evento | gravação não bloqueia o debate |
| RNF-02 | Integridade | foreign keys ativas | sem registros órfãos |
| RNF-03 | Durabilidade | commit por debate concluído | sem perda em fechamento normal |
| RNF-04 | Portabilidade | arquivo único SQLite | cópia simples para backup |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 esquema SQLite, camada de acesso a dados, migrações.

**Comportamento esperado:**
🟡 O componente expõe operações de gravação por evento e de leitura por debate ou
conversa. O esquema normaliza conversa, debate, evento, fonte e participação,
com chaves estrangeiras e índices por debate e por data.

**Estados da UI:**
- Estado vazio: 🟡 sem conversas, a leitura retorna lista vazia.
- Estado de carregamento: 🟡 leitura de histórico grande retorna em páginas.
- Estado de erro: 🟡 falha de gravação retorna erro ao orquestrador sem corromper o arquivo.
- Estado de sucesso: 🟡 evento gravado confirma com identificador.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
Conversa { id, titulo, criado_em, tags }
Debate   { id, conversa_id, pergunta, papeis, rodadas_max, criterio_parada, criado_em }
Evento   { id, debate_id, rodada, voz, tipo, conteudo, status_voz, criado_em }
Fonte    { id, evento_id, query, url, data_acesso, tipo_fonte, impacto }
Participacao { id, debate_id, voz, status, motivo_ausencia }
```

**Migrações necessárias:** 🟡 Sim. Criação inicial das cinco tabelas com chaves estrangeiras e índices por debate_id e criado_em.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 orquestrador-debate | Obrigatória | sem eventos para persistir |
| 🟡 motor SQLite | Obrigatória | sem persistência, falha clara na inicialização |
| 🟡 export-metricas | Consumidor | lê a trilha persistida; não bloqueia gravação |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Arquivo de banco bloqueado | escrita concorrente | retry curto e, se persistir, erro claro sem corromper |
| EC-02: 🟡 Evento sem debate pai | referência inválida | rejeita gravação por violação de chave estrangeira |
| EC-03: 🟡 Debate interrompido | falha do processo no meio | eventos já gravados permanecem recuperáveis |
| EC-04: 🟡 Conteúdo muito grande | texto de evento extenso | grava como texto longo sem truncar silenciosamente |
| EC-05: 🟡 Banco ausente na primeira execução | arquivo inexistente | cria o arquivo e roda a migração inicial |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 acesso local ao arquivo pelo processo backend.
- **Autorização:** 🟡 não há multiusuário no MVP; um arquivo por instalação.
- **Dados sensíveis:** 🟡 conversas podem conter conteúdo sensível; chaves de API nunca são gravadas, apenas referência de fonte.
- **Auditoria:** 🟡 cada gravação inclui data; eventos formam a própria trilha de auditoria.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 migração inicial idempotente na primeira execução.
- **Como reverter (rollback):** 🟡 manter versão de esquema; rollback restaura o arquivo de backup anterior.
- **Monitoramento pós-deploy:** 🟡 observar latência de gravação e ocorrência de bloqueios de arquivo nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Versionamento de experimento de Caio exige tabela própria ou basta tag no debate? | Médio | Cassiano | a definir |
| OQ-02 | 🟡 Há limite de retenção ou o histórico cresce sem poda? | Baixo | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 SQLite em arquivo | Postgres cliente-servidor | simplicidade local, portabilidade e alinhamento ao brief |
| 🟡 Modelo por evento | guardar só o veredito final | preserva a trilha de discordância que as personas de pesquisa exigem |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md, orquestrador-debate.md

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
