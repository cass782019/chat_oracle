# Personas e Jornadas

> Selo 🟡 PLANEJADO em todos os itens.
>
> Produto: **Chat Oracle** — plataforma de debate multi-IA para engenharia,
> pesquisa e avaliação de LLMs. Combina múltiplos modelos, papéis
> especializados, busca web auditável, artigos científicos, software open
> source, memória e exportação estruturada, para produzir respostas mais
> confiáveis, explicáveis e reprodutíveis.

## Persona 1: Bruno, o engenheiro de IA

- **Perfil:** 🟡 Engenheiro que integra LLMs em produtos reais e quer um harness
  de validação técnica, não só um chat.
- **Contexto:** 🟡 Trabalha com modelos via API e CLIs locais (Gemini, Codex,
  Claude). Frustra-se quando uma IA sozinha erra com confiança, omite riscos ou
  propõe arquitetura frágil em produção. Aciona o sistema em decisões de
  arquitetura, código, integrações, cloud, segurança, APIs, RAG, agentes e MLOps.
- **Nível técnico:** 🟡 Avançado, em LLMs/APIs/prompt, orquestração de agentes,
  cloud/Docker/observabilidade e avaliação de respostas técnicas; intermediário
  a avançado em pesquisa aplicada (papers, benchmarks, docs oficiais).
- **Dor principal:** 🟡 Transformar respostas de IA em **decisões técnicas
  defensáveis** — saber se uma recomendação veio de conhecimento real, inferência
  ou alucinação, com documentação que muda rápido.
- **Objetivo final:** 🟡 Confiar mais nas respostas de IA usadas em decisões
  técnicas, reduzindo hallucination, resposta incompleta ou arquitetura mal
  justificada.

### Jornada principal
1. 🟡 Criar sessão de debate técnico e digitar pergunta difícil (ex.: arquitetura RAG multi-tenant)
2. 🟡 Selecionar modo "Engenharia", participantes e papéis (proponente, crítico, segurança, sintetizador)
3. 🟡 Ativar busca web limitada a fontes confiáveis (docs oficiais, GitHub, papers) e definir rodadas/severidade
4. 🟡 Acompanhar ao vivo propostas, refutações e validação de afirmações por fontes
5. 🟡 Ver pontos de conflito destacados (trade-offs, riscos, custo, escalabilidade)
6. 🟡 Receber veredito agregado com recomendação, justificativa, riscos, fontes e próximos passos
7. 🟡 Marcar trechos (útil/duvidoso/validar) e retomar depois com memória do debate

---

## Persona 2: Marina, a doutoranda de IA

- **Perfil:** 🟡 Doutoranda escrevendo tese sobre comportamento, desacordo e
  correção entre LLMs.
- **Contexto:** 🟡 Quer estudar como modelos diferentes respondem a perguntas
  ambíguas, técnicas, factuais, éticas ou de raciocínio. Precisa de um ambiente
  controlado, repetível e observável para criar perguntas-sonda, executar
  debates com configurações distintas e comparar resultados.
- **Nível técnico:** 🟡 Avançado em teoria de ML, NLP, avaliação de LLMs,
  desenho experimental e métricas; intermediário em deploy/engenharia/infra.
  Usa notebooks e APIs, mas prefere que o sistema esconda complexidade operacional.
- **Dor principal:** 🟡 Reproduzir exatamente uma interação com LLMs — pequenas
  mudanças de prompt/temperatura/modelo alteram tudo, chats comuns não preservam
  logs por rodada, e o desacordo fica escondido na resposta final.
- **Objetivo final:** 🟡 Gerar evidências para a tese sobre desacordo,
  contraditório, autocorreção e melhoria de qualidade no debate entre LLMs.

### Jornada principal
1. 🟡 Criar projeto de pesquisa e registrar hipótese (ex.: "o contraditório reduz erro factual?")
2. 🟡 Cadastrar perguntas-sonda por categoria (lógica, factualidade, código, segurança, interpretação de artigo)
3. 🟡 Escolher modo "Pesquisa Qualitativa", modelos e papéis fixos, com parâmetros controlados (seed, temperatura, rodadas, fontes)
4. 🟡 Executar o debate e observar em detalhe como os modelos propõem, discordam, corrigem e convergem
5. 🟡 Reexecutar a mesma pergunta com outro elenco e comparar execuções lado a lado
6. 🟡 Taguear fenômenos (discordância factual, correção por fonte, convergência após refutação, erro persistente)
7. 🟡 Conectar achados à literatura, exportar logs estruturados e recuperar execuções por tag/hipótese

---

## Persona 3: Caio, o pesquisador de IA

- **Perfil:** 🟡 Pesquisador que produz papers, relatórios e benchmarks;
  transforma debates em dados estruturados, analisáveis e publicáveis.
- **Contexto:** 🟡 Não quer só ler a conversa na tela — vê o sistema como
  plataforma de **avaliação empírica de LLMs**, gerando logs completos, métricas
  de discordância, autocorreção, qualidade de veredito, uso de fontes,
  estabilidade entre execuções e evolução dos modelos no tempo.
- **Nível técnico:** 🟡 Avançado em estatística, ciência de dados, avaliação de
  modelos, experimentos controlados, notebooks e visualização; intermediário em
  front-end, arquitetura de agentes e infra de produção.
- **Dor principal:** 🟡 Chats comuns não geram dados experimentais limpos; saída
  de LLM é pouco estruturada e difícil de comparar; experimentos sem parâmetros
  suficientes não reproduzem. Precisa defender a validade metodológica.
- **Objetivo final:** 🟡 Publicar resultados reproduzíveis sobre o comportamento
  de LLMs em debate, contraditório, verificação e julgamento agregado.

### Jornada principal
1. 🟡 Criar experimento e importar dataset de perguntas em lote (CSV/JSONL)
2. 🟡 Definir protocolo (modelos, papéis, rodadas, critérios de julgamento, fontes) e tipo (exploratório/controlado/benchmark)
3. 🟡 Rodar os debates em lote no modo "Experimento/Benchmark"
4. 🟡 Acompanhar dashboard com progresso, falhas, custo, latência e tokens
5. 🟡 Acessar métricas consolidadas (discordância, convergência, correção por modelo/fonte, estabilidade, custo)
6. 🟡 Filtrar casos extremos, exportar para CSV/JSON/Parquet e abrir em notebook
7. 🟡 Versionar o experimento e reexecutar semanas depois para comparar versões de modelos

---

## Capacidades transversais (🟡 entrada para o PRD decidir MVP vs. roadmap)

> Material rico fornecido pelo usuário. O `reversa-drafter` deve classificar cada
> item como MVP ou roadmap futuro — o escopo total vai além do brief original
> (debate + memória + React) e não cabe inteiro num MVP.

### Modos de interface (incremento aprovado na ideação)
- 🟡 **Modo Engenharia** (Bruno): veredito acionável, ADR, checklist, comparação de arquiteturas, riscos.
- 🟡 **Modo Pesquisa Qualitativa** (Marina): trilha detalhada por rodada, tags de discordância, comparação entre execuções, notas de literatura.
- 🟡 **Modo Experimento/Benchmark** (Caio): logs estruturados, métricas, export CSV/JSON/Parquet, dashboard, pacote reprodutível.
- 🟡 Arquitetura sugerida: **um único motor de debate**; o modo é preset de parâmetros/papéis + camada de visualização/export. MVP pode entregar o Modo Engenharia primeiro.

### Papéis dos agentes
- 🟡 Proponente · Crítico técnico · Revisor factual · Especialista de domínio · Red team · Juiz metodológico · Sintetizador · Curador de fontes.

### Grounding e busca (auditável)
- 🟡 Modos de busca: sem busca · web livre · só fontes oficiais · artigos e documentação · open source/GitHub.
- 🟡 Cada busca registra objetivo, query, fonte, data de acesso e impacto no argumento; citação no veredito; alerta de fonte antiga/fraca/não-oficial.
- 🟡 Provedores avaliados: **SearXNG** (self-hosted, grátis — default MVP), **Brave Search API** e **Exa** (APIs para agentes, pagas), **OpenAlex/Semantic Scholar/arXiv** (APIs acadêmicas grátis, papers + BibTeX). Recomendação: interface `search-provider` plugável, análoga ao `gateway-ias`.

### Artigos científicos
- 🟡 Busca acadêmica, importação de PDF, extração de trechos, resumo crítico, associação argumento↔referência, geração de BibTeX, comparação resposta vs. achado, marcação de evidência (forte/fraca/inconclusiva).

### Software open source
- 🟡 Conectores para frameworks de agentes, import/export de config YAML/JSON, avaliação automatizada, versionamento de prompts/datasets, experiment tracking, logs compatíveis com data science, modelos locais, integração GitHub.

### Métricas recomendadas
- 🟡 Discordância · convergência pós-debate · correções por outro modelo · correções por fonte externa · estabilidade do veredito · custo/pergunta · latência/rodada · tokens · taxa de fontes oficiais · argumentos sem evidência · confiança declarada vs. evidência · mudança de posição · qualidade do veredito.

### Saídas por persona
- 🟡 Bruno: recomendação técnica, ADR, checklist, comparação de arquiteturas, riscos.
- 🟡 Marina: trilha de debate, tags de discordância, comparação entre execuções, evidências para tese, notas de literatura.
- 🟡 Caio: CSV/JSON/Parquet, notebook, gráficos/tabelas, relatório metodológico, pacote reprodutível.

---
Gerado por reversa-researcher em 2026-06-01
Fonte: ideation.md
