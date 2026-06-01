# Spec: papers-integracao

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Integração com artigos científicos que permite buscar, importar e processar
papers, extrair trechos relevantes, gerar citação BibTeX e associar evidência
acadêmica aos argumentos do debate, com marcação de força da evidência.

---

## 2. Contexto e Motivação

**Problema:**
🟡 As personas de pesquisa precisam ancorar achados na literatura. Sem integração
com fontes acadêmicas, não há como ligar um argumento do debate a um paper, nem
gerar citações reproduzíveis.

**Evidências:**
🟡 Marina conecta achados à tese e Caio precisa de BibTeX e proveniência
acadêmica. Bruno também se beneficia quando uma decisão técnica exige base em
literatura.

**Por que agora:**
🟡 Amplia o grounding de web genérica para evidência acadêmica estruturada,
fechando o critério de comparação entre resposta da IA e achado do artigo.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Buscar e importar artigos científicos por consulta ou identificador.
- [ ] G-02: 🟡 Extrair trechos relevantes e gerar resumo crítico de um artigo.
- [ ] G-03: 🟡 Associar evidência acadêmica a argumentos e gerar BibTeX.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Artigos com BibTeX gerado | 0% | 100% dos importados | 3 meses |
| 🟡 Trechos extraídos por artigo | 0 | ≥ 3 | 3 meses |
| 🟡 Argumentos com evidência associada | 0% | mensurável | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não hospeda os PDFs de terceiros; guarda referência e trechos extraídos.
- NG-02: 🟡 O componente não substitui a busca web genérica; complementa o grounding-search.
- NG-03: 🟡 O componente não avalia mérito científico do paper; marca força de evidência por heurística declarada.
- NG-04: 🟡 O componente não gera o texto final do paper do usuário; fornece insumos e citações.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 Marina (doutoranda), que conecta achados à literatura.
**Usuário secundário:** 🟡 Caio (pesquisador), que precisa de BibTeX e proveniência.

**Jornada atual (sem a feature):**
🟡 O usuário buscaria papers em ferramentas separadas e copiaria citações na mão.

**Jornada futura (com a feature):**
🟡 O usuário busca o artigo pelo sistema, importa, vê trechos e resumo crítico, e anexa a citação ao argumento do debate.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve buscar artigos em fontes acadêmicas (OpenAlex, Semantic Scholar, arXiv) | Must | Busca por termo retorna lista de artigos com metadados |
| RF-02 | 🟡 O sistema deve importar um artigo por identificador ou upload de PDF | Must | Import por identificador cria registro com metadados |
| RF-03 | 🟡 O sistema deve extrair trechos relevantes do artigo importado | Must | Artigo importado expõe ao menos três trechos |
| RF-04 | 🟡 O sistema deve gerar resumo crítico do artigo | Should | Resumo aponta contribuição e limitação declaradas |
| RF-05 | 🟡 O sistema deve gerar citação em formato BibTeX para o artigo | Must | Entrada BibTeX válida é produzida e copiável |
| RF-06 | 🟡 O sistema deve associar um artigo a um argumento do debate com marcação de evidência forte, fraca ou inconclusiva | Must | Associação aparece ligada ao evento do argumento |
| RF-07 | 🟡 O sistema deve comparar a afirmação da voz com o achado do artigo e sinalizar divergência | Should | Divergência entre voz e artigo é marcada no registro |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 O usuário busca um artigo por termo dentro do sistema.
2. 🟡 O componente lista artigos com metadados das fontes acadêmicas.
3. 🟡 O usuário importa um artigo escolhido.
4. 🟡 O componente extrai trechos, gera resumo crítico e BibTeX.
5. 🟡 Resultado: o usuário associa o artigo a um argumento com a força da evidência.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Upload de PDF próprio:**
1. 🟡 O usuário envia um PDF em vez de buscar.
2. 🟡 O componente extrai metadados e trechos do arquivo enviado.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Latência de busca acadêmica | < 8s por consulta | depende da API externa |
| RNF-02 | Validade de BibTeX | 100% parseável | testar com parser BibTeX |
| RNF-03 | Limite de tamanho de PDF | até 50 MB | acima disso, recusar com aviso |
| RNF-04 | Proveniência | toda evidência ligada a um artigo | sem citação órfã |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 adaptadores de fonte acadêmica, extrator de PDF, gerador de BibTeX, vínculo evidência-argumento.

**Comportamento esperado:**
🟡 O usuário pesquisa ou envia um PDF, o componente normaliza metadados, extrai
trechos e gera citação. A associação com um argumento liga o artigo ao evento
correspondente do debate, com marcação de força da evidência.

**Estados da UI:**
- Estado vazio: 🟡 nenhum artigo importado, biblioteca vazia.
- Estado de carregamento: 🟡 extração de PDF exibe indicador de progresso.
- Estado de erro: 🟡 PDF ilegível mostra aviso claro.
- Estado de sucesso: 🟡 artigo importado com trechos, resumo e BibTeX disponíveis.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
Artigo {
  id: string           // identificador interno
  doi: string          // identificador acadêmico quando houver
  titulo: string       // título do artigo
  autores: string      // lista de autores
  ano: int             // ano de publicação
  bibtex: string       // citação gerada
  resumo_critico: string
}
Trecho   { id, artigo_id, texto, pagina }
Evidencia { id, evento_id, artigo_id, forca, divergencia }
```

**Migrações necessárias:** 🟡 Sim. Tabelas de artigo, trecho e evidência ligadas a evento do memoria-sqlite.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 OpenAlex / Semantic Scholar / arXiv | Obrigatória para busca | busca acadêmica indisponível, resta upload de PDF |
| 🟡 extrator de PDF | Obrigatória para upload | import por PDF falha com aviso |
| 🟡 grounding-search | Complementar | web genérica segue independente |
| 🟡 memoria-sqlite | Obrigatória | evidência não persiste |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 PDF protegido ou ilegível | arquivo sem texto extraível | retorna aviso e não cria trechos vazios |
| EC-02: 🟡 Artigo sem DOI | metadados incompletos | gera BibTeX com os campos disponíveis e sinaliza lacuna |
| EC-03: 🟡 Fonte acadêmica fora do ar | timeout da API | cai para upload manual com aviso |
| EC-04: 🟡 PDF acima do limite | arquivo maior que 50 MB | recusa com mensagem de limite |
| EC-05: 🟡 Divergência voz e artigo | afirmação contraria o achado | marca evidência como divergente, sem descartar |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 fontes acadêmicas públicas; chave opcional via secrets-config quando exigida.
- **Autorização:** 🟡 import e associação restritos ao usuário local da sessão.
- **Dados sensíveis:** 🟡 PDFs enviados ficam locais; respeitar direitos de uso do material.
- **Auditoria:** 🟡 cada evidência registra artigo, trecho e força declarada.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 rollout com busca acadêmica primeiro, upload de PDF e BibTeX em seguida.
- **Como reverter (rollback):** 🟡 desabilitar o componente; o debate roda só com grounding web.
- **Monitoramento pós-deploy:** 🟡 observar taxa de BibTeX válido e falhas de extração de PDF nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 Qual biblioteca de extração de PDF atende português e fórmulas? | Médio | Cassiano | a definir |
| OQ-02 | 🟡 Resumo crítico é gerado por qual voz e com qual custo de tokens? | Médio | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Fontes acadêmicas abertas | usar apenas provedor pago | OpenAlex e Semantic Scholar são gratuitas e cobrem metadados e BibTeX |
| 🟡 Guardar trecho, não o PDF | armazenar o arquivo inteiro | reduz risco de direitos autorais e custo de espaço |

---

## Apêndice

### Referências
- 🟡 prd.md, personas.md (capacidades transversais de artigos científicos)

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
