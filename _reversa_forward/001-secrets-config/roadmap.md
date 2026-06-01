# Roadmap: secrets-config — resolução segura de segredos e configuração

> Identificador: `001-secrets-config`
> Data: `2026-06-01`
> Requirements: `_reversa_forward/001-secrets-config/requirements.md`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA

## 1. Resumo da abordagem

Implementar um módulo Python interno (`secrets_config`) que centraliza a
resolução de segredos e parâmetros de configuração do Chat Oracle. O módulo
expõe uma interface única de consulta por nome (`get_secret(nome)` e
`get_param(nome)`), resolvendo cada segredo por uma cadeia de provedores em
ordem de precedência: variável de ambiente → arquivo `~/.claude/.adversarial.env`
(reaproveitado do harness) → config externa do harness. Um filtro de
mascaramento envolve o logger para garantir que nenhum valor sensível chegue a
qualquer saída. A ausência de um segredo retorna um estado explícito `ausente`
(nunca string vazia ambígua), e os consumidores (gateway-ias, grounding-search)
decidem desabilitar o provedor dependente sem travar. No MVP o arquivo é lido em
texto plano; criptografia em repouso fica no roadmap. O módulo é a primeira
dependência do vertical slice e não tem dependências internas próprias.

## 2. Princípios aplicados

> `.reversa/principles.md` ausente — nenhum princípio formal do projeto a
> verificar nesta feature. Quando `/reversa-principles` for usado, revisitar.

| Princípio | Como a feature se relaciona | Status |
|-----------|------------------------------|--------|
| n/a | Sem princípios formais definidos | n/a |

## 3. Decisões técnicas

| ID | Decisão | Justificativa | Alternativas descartadas | Confidência |
|----|---------|----------------|--------------------------|-------------|
| D-01 | Módulo Python interno, sem framework, importável por qualquer componente | secrets-config é infra de base; não expõe HTTP nem precisa de FastAPI | endpoint HTTP próprio; serviço separado | 🟢 |
| D-02 | Cadeia de provedores com precedência env → arquivo → config externa | Espelha a resolução de key do adversarial-harness; previsível e testável | origem única fixa; ordem invertida | 🟢 |
| D-03 | Reaproveitar `~/.claude/.adversarial.env` como arquivo de segredos | Decisão do usuário (Esclarecimentos 2026-06-01); a key do DeepSeek já vive ali | arquivo próprio `~/.chat-oracle/.env`; ler de ambos | 🟢 |
| D-04 | Parser de `.env` no formato `CHAVE=valor`, comentários com `#` | Mesmo formato do `.adversarial.env`; sem dependência nova | TOML; JSON; YAML | 🟡 |
| D-05 | Mascaramento via filtro de logging que redige valores sensíveis conhecidos | Garante zero segredo em log de forma central, não por disciplina manual | mascarar caso a caso na chamada | 🟡 |
| D-06 | Estado de retorno tri-estado: valor presente, `ausente`, `erro_fonte` | Permite ao gateway distinguir "sem chave" de "falha ao ler" | retornar None para tudo | 🟢 |
| D-07 | Texto plano no MVP; criptografia em repouso adiada | Decisão do usuário; non-goal da spec no MVP | cifrar arquivo já no MVP | 🟢 |

## 4. Premissas

> Nenhuma premissa derivada de `[DÚVIDA]` — o requirements está fechado, as duas
> dúvidas foram resolvidas em `/reversa-clarify` (Sessão 2026-06-01).

| Premissa | Origem (`requirements.md` seção) | Risco se errada |
|----------|----------------------------------|-----------------|
| n/a | — | — |

## 5. Delta arquitetural

> Greenfield: o "legado" é a decomposição SDD em `_reversa_sdd/sdd/`. Esta feature
> cria o primeiro componente do vertical slice.

| Componente | Arquivo de origem no legado | Tipo de mudança | Resumo |
|------------|------------------------------|-----------------|--------|
| secrets-config | `_reversa_sdd/sdd/secrets-config.md` | componente-novo | Módulo de resolução de segredos e config, base do slice |
| gateway-ias | `_reversa_sdd/sdd/gateway-ias.md` | contrato-novo (consumidor) | Passa a obter credenciais via `get_secret`; não implementado nesta feature |
| grounding-search | `_reversa_sdd/sdd/grounding-search.md` | contrato-novo (consumidor) | Passa a obter chave de provedor pago via `get_secret`; fora desta feature |

## 6. Delta no modelo de dados

- Resumo das mudanças: o componente **não usa banco**. Configuração vive em
  ambiente e arquivo local fora do repo. Há apenas um modelo conceitual em
  memória (`EntradaConfig`) para representar a resolução de cada chave.
- Detalhe completo em: `_reversa_forward/001-secrets-config/data-delta.md`

## 7. Delta de contratos externos

> Nenhum contrato externo (HTTP, fila, gRPC, GraphQL) é criado ou alterado. O
> componente expõe apenas uma interface de função interna ao processo. Diretório
> `interfaces/` omitido.

| Contrato | Tipo | Arquivo de detalhe |
|----------|------|--------------------|
| n/a | — | — |

## 8. Plano de migração

n/a — componente novo, sem dado persistido a migrar. A "instalação" se resume a
garantir que `~/.claude/.adversarial.env` exista com as chaves desejadas, o que
o usuário já tem do harness.

## 9. Riscos e mitigações

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| Segredo vazar em log apesar do mascaramento | alto | baixo | Teste que injeta chave conhecida e verifica que não aparece em log; filtro central no logger |
| Acoplar ao `.adversarial.env` do harness amarra ao harness | médio | médio | Cadeia de provedores deixa fácil adicionar arquivo próprio depois sem mudar chamadores |
| Parser de `.env` falhar com aspas/espacos/CRLF | médio | médio | Tratar trim, aspas opcionais e CRLF; teste com arquivo malformado (EC-02) |
| Ausência de chave tratada como string vazia pelo consumidor | médio | baixo | Retorno tri-estado explícito (D-06); contrato documentado para o gateway |

## 10. Critério de pronto

- [ ] Todas as ações do `actions.md` marcadas `[X]`
- [ ] `cross-check.md` (se executado) sem CRITICAL nem HIGH
- [ ] `regression-watch.md` gerado
- [ ] Testes cobrindo os 5 cenários Gherkin do requirements passando
- [ ] gateway-ias consegue obter a key do DeepSeek via a interface (smoke manual)

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-plan` | reversa |
