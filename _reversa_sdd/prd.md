# PRD: Chat Oracle — plataforma de debate adversarial multi-IA

> Selo 🟡 PLANEJADO. Documento gerado a partir de ideation + personas.

**Versão:** 1.0
**Data:** 2026-06-01
**Autor:** reversa-drafter
**Status:** rascunho

---

## 1. Problema

🟡 Uma única IA alucina e erra com confiança: omite riscos, produz soluções
convincentes mas frágeis, e não há quem a confronte. Para decisões e análises
que importam (técnicas, de código, de pesquisa), o usuário não sabe se a
resposta é sólida ou apenas plausível. A alternativa atual — abrir várias abas
(ChatGPT, Claude, Gemini, DeepSeek) e comparar na mão — é trabalhosa e não
produz **contraditório real**: os modelos não se confrontam, não se refutam, não
se revisam, e o desacordo entre eles fica escondido.

O Chat Oracle organiza um processo estruturado de contraditório: múltiplos
modelos assumem papéis, propõem respostas, refutam argumentos, consultam fontes
externas, citam evidências, revisam hipóteses e produzem um veredito agregado —
com rastreabilidade total de cada rodada, fonte e mudança de posição.

### Quem sente
🟡 Público técnico e orientado a pesquisa em IA, em três perfis (detalhe em
[`personas.md`](./personas.md)):
- **Engenheiro de IA** — no momento de transformar resposta de IA em decisão
  técnica defensável (arquitetura, código, segurança, RAG, MLOps).
- **Doutorando de IA** — ao precisar estudar/observar quando e por que modelos
  discordam, de forma controlada e repetível.
- **Pesquisador de IA** — ao precisar transformar debates em dados estruturados,
  métricas e evidência publicável.

---

## 2. Personas-alvo

🟡 Referência completa em [`personas.md`](./personas.md). Resumo:

- **Bruno (engenheiro de IA)**: 🟡 integra LLMs em produtos; dor = transformar
  respostas de IA em decisões técnicas defensáveis, sem hallucination nem
  arquitetura mal justificada. Modo Engenharia.
- **Marina (doutoranda de IA)**: 🟡 estuda desacordo/correção entre LLMs; dor =
  reproduzir interações e expor o desacordo que fica escondido na resposta final.
  Modo Pesquisa Qualitativa.
- **Caio (pesquisador de IA)**: 🟡 produz papers/benchmarks; dor = chats comuns
  não geram dados experimentais limpos, estruturados e reproduzíveis. Modo
  Experimento/Benchmark.

---

## 3. Métricas de sucesso

🟡 Quatro métricas-âncora (do ideation), mais métricas internas do debate
(das capacidades transversais):

| Métrica | Unidade | Alvo | Prazo |
|---|---|---|---|
| 🟡 Correção pelo contraditório (debate pegou erro da 1ª IA) | % das respostas | ≥30% (a calibrar) | 3 meses |
| 🟡 Adoção real (preferência sobre IA única) | perguntas/semana | crescente; baseline na 1ª semana | 3 meses |
| 🟡 Eficiência (compressão caveman mantendo veredito) | % de redução de tokens | ≥60% | 3 meses |
| 🟡 Sinal de pesquisa (discordância medida e exportável) | % + export CSV/JSON | mensurável e reproduzível | 3 meses |
| 🟡 Estabilidade do veredito entre reexecuções | % de execuções estáveis | [INDEFINIDO] | roadmap |
| 🟡 Taxa de fontes oficiais nos argumentos com grounding | % | [INDEFINIDO] | roadmap |

---

## 4. Escopo (in)

🟡 Decisão do usuário (2026-06-01): **escopo completo no MVP** (todas as
capacidades). Recomenda-se fatiamento vertical interno na execução — ver Risco 1.

- 🟡 **Chat web** com frontend **React** e memória de conversa persistente.
- 🟡 **Persistência em SQLite** — conversas, turnos, rodadas, argumentos,
  refutações, fontes, vereditos, participação por IA, metadados de execução.
- 🟡 **Debate adversarial multi-IA** com 4 vozes de fornecedores distintos:
  Claude (via `proxyclaude`, `localhost:8000`), DeepSeek (API direta),
  Gemini (CLI), Codex (CLI).
- 🟡 **Papéis configuráveis dos agentes**: proponente, crítico técnico, revisor
  factual, especialista de domínio, red team, juiz metodológico, sintetizador,
  curador de fontes.
- 🟡 **Protocolo de debate** espelhando o `adversarial-harness`: rodadas,
  política de severidade, agregação de veredito, retry/backoff, quota-cooldown,
  watchdog/timeout.
- 🟡 **Degradação graciosa + transparência de participação**: se uma IA falhar
  (offline, sem auth, sem quota, timeout), o sistema não trava — pula a IA e a
  resposta sempre informa quem participou e o motivo dos ausentes (campo análogo
  a `reviewers_ran`). Render no React como rodapé de participação por IA.
- 🟡 **Compressão de tokens (caveman)** como camada transversal sobre as falas
  internas do debate (~65-75%), preservando o veredito final em prosa normal.
- 🟡 **Grounding e busca web auditável**: modos sem busca / web livre / só fontes
  oficiais / artigos e documentação / open source e GitHub. Cada busca registra
  objetivo, query, fonte, data e impacto; citação no veredito; alerta de fonte
  fraca. Provedores: SearXNG (default self-hosted), Brave/Exa (upgrade),
  OpenAlex/Semantic Scholar/arXiv (acadêmico).
- 🟡 **Integração com artigos científicos**: busca, import de PDF, extração de
  trechos, resumo crítico, associação argumento↔referência, BibTeX, marcação de
  evidência.
- 🟡 **Integração com software open source**: conectores de frameworks de
  agentes, import/export YAML/JSON, versionamento de prompts/datasets,
  experiment tracking, modelos locais, integração GitHub.
- 🟡 **Três modos de interface** sobre um único motor de debate:
  Modo Engenharia (veredito acionável/ADR/checklist), Modo Pesquisa Qualitativa
  (trilha por rodada/tags/comparação/literatura), Modo Experimento/Benchmark
  (lote/dashboard/métricas/export).
- 🟡 **Métricas e export**: discordância, convergência, correção por
  modelo/fonte, estabilidade, custo, latência, tokens; export CSV/JSON/Parquet e
  Markdown; pacote reprodutível por experimento.

---

## 5. Não-objetivos (out)

🟡 Itens deixados explicitamente fora (parcialmente [INDEFINIDO] — usuário optou
por escopo completo; estes são limites técnicos naturais, confirmar):

- 🟡 Não é um provedor de modelos próprio — depende das IAs/contas existentes do
  usuário (proxyclaude, DeepSeek, CLIs).
- 🟡 Não treina nem faz fine-tuning de modelos.
- 🟡 Não é um produto multiusuário/SaaS com billing na v1 (uso local/single-user;
  multi-tenant é [INDEFINIDO]).
- 🟡 [INDEFINIDO] Demais não-objetivos a validar com o usuário.

---

## 6. Restrições

| Tipo | Descrição |
|---|---|
| 🟡 Técnica (stack) | 🟡 [INDEFINIDO] — usuário sem preferência; decidir por componente em `/reversa-spec-sdd`/forward. Âncoras de fato: `proxyclaude` é FastAPI/Python; front é React; persistência é SQLite. |
| 🟡 Técnica (integração) | 🟡 Depende de CLIs instaladas (gemini, codex, claude) e do proxyclaude rodando em `localhost:8000`; DeepSeek via API. |
| 🟡 Técnica (segredos) | 🟡 Chaves de API NUNCA no repositório — resolvidas fora do repo (padrão `~/.claude/.adversarial.env` / variáveis de ambiente). |
| 🟡 Prazo | 🟡 [INDEFINIDO] |
| 🟡 Compliance | 🟡 [INDEFINIDO] — dados de debate podem conter conteúdo sensível; LGPD a avaliar se houver multiusuário. |
| 🟡 Orçamento | 🟡 [INDEFINIDO] — preferência por custo baixo: Claude via assinatura (sem custo de API), SearXNG e APIs acadêmicas grátis; DeepSeek/Brave/Exa têm custo por uso. |

---

## 7. Dependências externas

🟡 Lista de dependências:

- 🟡 **proxyclaude** (`localhost:8000/v1`) — voz Claude via assinatura Pro/Max.
- 🟡 **API DeepSeek** (`deepseek-chat`) — voz via API direta (key fora do repo).
- 🟡 **Gemini CLI** e **Codex CLI** — vozes via linha de comando (instaladas).
- 🟡 **caveman** (github.com/JuliusBrussee/caveman) — compressão de tokens.
- 🟡 **SearXNG** (self-hosted) — busca web default; **Brave Search API** / **Exa**
  — busca programável (upgrade, pagas).
- 🟡 **OpenAlex / Semantic Scholar / arXiv** — metadados acadêmicos e BibTeX.
- 🟡 **GitHub** (API) — análise de repositórios, issues, docs.
- 🟡 **adversarial-harness** — referência arquitetural do protocolo (não runtime).

---

## 8. Riscos

| Risco | Impacto | Probabilidade | Mitigação proposta |
|---|---|---|---|
| 🟡 **Escopo completo no MVP** — produto grande demais, nunca conclui / dilui validação | Alto | Alta | Fatiar verticalmente: entregar um *vertical slice* ponta-a-ponta (1 pergunta → debate de 4 IAs → veredito + participação → memória) ANTES de alargar grounding/papers/3 modos/benchmark. Tratar capacidades como fases internas. |
| 🟡 Debate adversarial pode não melhorar a resposta (só gerar ruído sem convergência) | Alto | Média | Medir métrica de correção pelo contraditório desde cedo; critério de parada/consenso explícito (espelhar `aggregate.jq`). |
| 🟡 Latência somada de 4 vozes × rodadas torna o chat lento demais | Alto | Média | Paralelizar vozes, limitar rodadas, watchdog/timeout, streaming ao vivo; caveman reduz tokens por rodada. |
| 🟡 Compressão caveman destrói o sinal do debate | Médio | Média | Nível de compressão ajustável; manter veredito final sem compressão; A/B com/sem caveman. |
| 🟡 Orquestrar proxy + API + 2 CLIs de forma confiável | Médio | Média | Interface `gateway-ias` única por voz; degradação graciosa + `reviewers_ran` já cobrem falhas. |
| 🟡 Custo de API (DeepSeek/Brave/Exa) cresce com lote/benchmark | Médio | Média | Registrar custo/tokens por execução; defaults grátis (Claude assinatura, SearXNG, APIs acadêmicas); orçamento por experimento. |
| 🟡 Stack indefinida pode gerar retrabalho entre componentes | Baixo | Média | Decidir stack por componente cedo em `/reversa-spec-sdd`; ancorar em Python(proxyclaude)+React(front)+SQLite. |

---

## 9. Critérios de aceite (alto nível)

🟡 Um critério por persona principal, mais o requisito-âncora de robustez:

- 🟡 **Dado** que Bruno faz uma pergunta técnica no Modo Engenharia, **Quando** o
  debate das 4 IAs termina, **Então** ele recebe um veredito agregado acionável
  com justificativa, riscos, fontes citadas e rodapé de quais IAs participaram.
- 🟡 **Dado** que Marina reexecuta a mesma pergunta com elenco diferente no Modo
  Pesquisa Qualitativa, **Quando** compara as execuções, **Então** vê a trilha
  por rodada, os pontos de discordância tagueados e a (não)convergência do veredito.
- 🟡 **Dado** que Caio roda um dataset em lote no Modo Experimento/Benchmark,
  **Quando** o lote conclui, **Então** ele exporta logs estruturados
  (CSV/JSON/Parquet) com métricas de discordância/correção e parâmetros para
  reprodução.
- 🟡 **Dado** que uma das 4 IAs está indisponível (offline/sem quota/timeout),
  **Quando** o debate roda, **Então** o sistema NÃO trava, entrega o veredito com
  as IAs restantes e informa explicitamente a IA ausente e o motivo.

---

## Pendências de cobertura

🟡 Seções a validar com o usuário antes/durante o próximo passo:

- 🟡 **Stack de backend** [INDEFINIDO] — decidir em `/reversa-spec-sdd` por
  componente (âncoras: Python/FastAPI, React, SQLite).
- 🟡 **Não-objetivos** [INDEFINIDO] — confirmar limites (multiusuário? billing?).
- 🟡 **Prazo, compliance, orçamento** [INDEFINIDO].
- 🟡 **Alvos de métricas de roadmap** (estabilidade, taxa de fontes oficiais).
- 🟡 **Decisão de fatiamento** — embora o escopo seja "completo", recomenda-se
  confirmar a ordem do vertical slice (Risco 1).

---

Gerado por reversa-drafter em 2026-06-01
Fontes: ideation.md, personas.md
