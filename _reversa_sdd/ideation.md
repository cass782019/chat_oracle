# Ideation, Chat Oracle (debate adversarial multi-IA)

> Selo 🟡 PLANEJADO em todos os itens, sujeito a validação.

## Brief original

Criar um **chat web com memória e banco SQLite**, onde várias IAs são conectadas
para **discutir de forma adversária e revisar as respostas umas das outras**.
Frontend em **React**. Reutiliza os ativos legados do projeto: `proxyclaude`
(Claude Pro/Max via proxy local), `adversarial-harness` (blueprint do protocolo
adversarial), API DeepSeek e `caveman` (compressão de tokens). Quatro vozes
debatedoras: Claude, DeepSeek, Gemini, Codex. Se uma IA falhar, pular sem travar
e informar na resposta quem participou.

## Problema

🟡 **Falta de contraditório.** Uma IA sozinha alucina e erra com confiança — não
há quem a confronte. Quem sente: quem usa IA para **decisões e análises que
importam** (técnicas, código, pesquisa) e não confia numa voz só. O momento da
dor é exatamente quando a resposta precisa ser sólida: hoje o usuário teria que
abrir 4 abas (ChatGPT/Claude/Gemini/DeepSeek), copiar/colar e comparar na mão,
sem que os modelos realmente se confrontem.

## Valor entregue

🟡 O usuário passa a **confiar numa resposta de IA porque ela sobreviveu ao
ataque de outras três** — faz **uma única pergunta** e recebe uma resposta já
refinada pelo contraditório de 4 IAs (que debateram, se refutaram e revisaram
entre si), com transparência de quem concordou, discordou e participou — sem
abrir 4 abas nem comparar manualmente.

## Alternativas existentes

🟡 As soluções atuais não bastam:

- **Abrir 4 abas na mão** (ChatGPT, Claude, Gemini, DeepSeek) — trabalhoso, sem
  debate real, o usuário é quem compara e julga.
- **Chatbots multi-modelo** (Poe, OpenRouter, LMArena) — trocam de modelo ou
  mostram lado-a-lado, mas as IAs **não se confrontam nem se revisam**.
- **Frameworks Mixture-of-Agents** (LangGraph, CrewAI, AutoGen) — exigem montar
  tudo do zero, sem chat pronto com memória, e geralmente são colaborativos e
  não adversariais de verdade.
- **Self-consistency / IA se auto-criticando** — é a mesma voz herdando os
  mesmos vieses, sem diversidade de fornecedor.

Diferencial do Chat Oracle: **debate adversarial real + diversidade de
fornecedor + chat pronto com memória**.

## Público-alvo (bruto)

🟡 Público técnico e orientado a pesquisa em IA:

- **Engenheiro de IA** — constrói sistemas com LLMs, quer ver e ajustar o
  protocolo de debate.
- **Doutorando em IA** — quer estudar o próprio fenômeno (concordância/
  discordância entre modelos, qualidade do contraditório).
- **Pesquisador de IA** — interessado em observar o conflito entre modelos como
  objeto de estudo, não só consumir o veredito.

Implicação: esse público quer **transparência total do debate** (cada rodada,
cada refutação, logs, export) — não só a resposta final. (Aprofundar em
`/reversa-researcher`.)

## Métricas de sucesso

🟡 Quatro métricas, uma por eixo:

1. **Correção pelo contraditório** — % de respostas em que o debate corrigiu um
   erro que a 1ª IA cometeu sozinha (alvo provisório ≥30%).
2. **Adoção real** — nº de perguntas/semana que o usuário prefere ao invés de
   uma IA só (unidade: perguntas/semana).
3. **Eficiência (caveman)** — % de redução de tokens por debate mantendo o
   veredito (alvo provisório ≥60%).
4. **Sinal de pesquisa** — taxa de discordância entre modelos, medida e
   exportável (% + export CSV/JSON).

## Premissas a validar

🟡 Três premissas mortais (se erradas, matam o projeto):

1. **O debate adversarial realmente melhora a resposta** — e não gera só ruído/
   discordância sem convergência útil. Se o veredito final não fica melhor que a
   melhor IA sozinha, o projeto perde sentido.
2. **Dá para orquestrar 4 vozes (proxy + API + 2 CLIs) de forma confiável e em
   tempo aceitável** — a latência somada de 4 IAs × rodadas pode tornar o chat
   lento demais para uso real.
3. **O caveman comprime sem destruir o sinal** — se a compressão terse faz as
   IAs se entenderem mal, o debate degrada.

## Notas

🟡 Decisões já ancoradas no brief, relevantes para os próximos agentes:

- **Elenco do debate:** Claude (proxyclaude, sem custo de API), DeepSeek (API
  direta), Gemini (CLI), Codex (CLI) — quatro fornecedores diferentes para
  diversidade adversarial real.
- **Degradação graciosa + transparência:** se uma IA falhar, o chat não trava;
  pula a IA e a resposta sempre informa quem participou e o motivo dos ausentes
  (espelha o campo `reviewers_ran` do adversarial-harness).
- **caveman não é voz:** é camada transversal de compressão de tokens (~65-75%)
  sobre as falas internas do debate.
- **Protocolo:** espelhar o `adversarial-harness` (papéis, política de
  severidade, agregação, retry/quota-cooldown, watchdog).
- **Segredos fora do repo** (padrão `~/.claude/.adversarial.env`).
- **Export do debate** como dado de pesquisa é requisito, não enfeite.

---
Gerado por reversa-ideator em 2026-06-01
Fonte: newproject-brief.md
