# Requirements: secrets-config — resolução segura de segredos e configuração

> Identificador: `001-secrets-config`
> Data: `2026-06-01`
> Pasta da extração reversa: `_reversa_sdd/`
> Confidência: 🟢 CONFIRMADO, 🟡 INFERIDO, 🔴 LACUNA / DÚVIDA

## 1. Resumo executivo

Componente de base do Chat Oracle que carrega chaves de API e parâmetros de
ambiente a partir de fontes **fora do repositório**, resolvendo cada segredo por
uma ordem de precedência explícita, mascarando qualquer valor sensível em log e
reportando ausência de chave sem travar o sistema. É **pré-requisito** do
gateway-ias (as 4 vozes) e do grounding-search (provedores de busca). Entrega ao
restante do sistema credenciais e configuração sem nunca expor segredo em código
versionado.

## 2. Contexto a partir do legado

> Projeto greenfield: não há extração de legado (`architecture.md`, `domain.md`
> etc. ausentes). O contexto âncora são as specs SDD geradas pelo pipeline
> `/reversa-new` e os ativos reutilizados do projeto.

| Fonte | Trecho relevante | Confidência |
|-------|------------------|-------------|
| `_reversa_sdd/sdd/secrets-config.md#1-resumo` | Resolução de segredos fora do repo, precedência, mascaramento, ausência não trava | 🟢 |
| `_reversa_sdd/sdd/secrets-config.md#6-requisitos-funcionais` | RF-01 a RF-06 da spec (precedência, config não sensível, mascaramento, ausência, recarga) | 🟢 |
| `_reversa_sdd/prd.md#6-restrições` | Chave de API nunca no repositório; padrão `~/.claude/.adversarial.env` / variáveis de ambiente | 🟢 |
| `_reversa_sdd/sdd/gateway-ias.md#10-integrações-e-dependências` | gateway-ias depende de secrets-config; sem chave a voz retorna `sem_auth` | 🟢 |
| `adversarial-harness/README.md` (ativo legado) | Ordem de resolução da key DeepSeek: env → `.adversarial.env` → config externa | 🟡 |

## 3. Personas e cenários de uso

| Persona | Objetivo | Cenário-chave |
|---------|----------|---------------|
| Bruno (engenheiro de IA) | Configurar as chaves uma vez na instalação | Coloca a key do DeepSeek em arquivo fora do repo e o sistema a resolve sozinho |
| gateway-ias (consumidor interno) | Obter credencial de uma voz sob demanda | Pede a chave; recebe o valor ou um status de ausência |
| grounding-search (consumidor interno) | Obter chave de provedor de busca pago | Sem chave do Brave/Exa, o provedor pago fica desabilitado e cai para o default |

## 4. Regras de negócio novas ou alteradas

1. **RN-01:** Nenhum segredo pode existir em arquivo versionado do repositório. 🟢
   - Origem no legado: n/a (regra de projeto, `_reversa_sdd/prd.md#6-restrições`)
   - Tipo: nova
2. **RN-02:** A resolução de um segredo segue a precedência: variável de ambiente → arquivo `~/.claude/.adversarial.env` (reaproveitado do harness) → config externa do harness. O primeiro valor encontrado vence. 🟢
   - Tipo: nova
   - Decisão: Esclarecimentos, Sessão 2026-06-01
3. **RN-03:** A ausência de um segredo exigido nunca trava o sistema; apenas desabilita o provedor dependente, que passa a reportar indisponibilidade. 🟢
   - Tipo: nova
4. **RN-04:** Qualquer valor marcado como sensível deve ser mascarado antes de chegar a qualquer log ou saída. 🟢
   - Tipo: nova

## 5. Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de aceite | Confidência |
|----|-----------|------------|--------------------|-------------|
| RF-01 | Resolver um segredo na ordem: variável de ambiente, arquivo dedicado fora do repo, config externa | Must | Com a chave definida em env e em arquivo, prevalece o valor da env | 🟢 |
| RF-02 | Carregar parâmetros de configuração não sensíveis junto com os segredos | Must | Parâmetro de modelo default é lido na inicialização | 🟢 |
| RF-03 | Mascarar qualquer segredo em qualquer saída de log | Must | Log de inicialização nunca mostra o valor da chave; mostra forma mascarada | 🟢 |
| RF-04 | Reportar de forma clara quando um segredo exigido está ausente | Must | Consulta de chave ausente retorna estado `ausente` distinto de valor vazio | 🟢 |
| RF-05 | Permitir que segredo ausente não trave a inicialização | Must | Sistema inicia mesmo sem a key do DeepSeek; só o provedor dependente fica desabilitado | 🟢 |
| RF-06 | Expor consulta por nome de segredo e por parâmetro aos demais componentes | Must | gateway-ias obtém a credencial de uma voz chamando a interface | 🟢 |
| RF-07 | Recarregar a configuração sob demanda sem reiniciar o processo | Should | Após adicionar a chave e pedir recarga, a nova chave passa a resolver | 🟡 |

## 6. Requisitos Não Funcionais

| Tipo | Requisito | Evidência ou justificativa | Confidência |
|------|-----------|----------------------------|-------------|
| Desempenho | Resolução de configuração na inicialização em menos de 200ms | `_reversa_sdd/sdd/secrets-config.md#3-goals` (leitura local) | 🟡 |
| Segurança | Zero ocorrência de segredo em log ou em arquivo versionado | RN-01, RN-04; `_reversa_sdd/prd.md#6-restrições` | 🟢 |
| Segurança | Precedência determinística: mesma entrada, mesma resolução | `_reversa_sdd/sdd/secrets-config.md#7-requisitos-não-funcionais` | 🟢 |
| Robustez | Ausência de chave degrada apenas o provedor dependente, sem crash | RN-03 | 🟢 |
| Observabilidade | Registrar presença ou ausência de cada segredo, nunca o valor | `_reversa_sdd/sdd/secrets-config.md#12-segurança-e-privacidade` | 🟡 |

## 7. Critérios de Aceitação

```gherkin
Cenário: precedência da variável de ambiente sobre o arquivo
  Dado que a chave DEEPSEEK existe na variável de ambiente e no arquivo dedicado
  Quando um componente solicita a chave DEEPSEEK
  Então o sistema retorna o valor vindo da variável de ambiente

Cenário: resolução pelo arquivo fora do repo quando não há variável de ambiente
  Dado que a chave DEEPSEEK existe apenas no arquivo dedicado fora do repositório
  Quando um componente solicita a chave DEEPSEEK
  Então o sistema retorna o valor vindo do arquivo

Cenário: ausência de segredo não trava o sistema
  Dado que nenhuma fonte fornece a chave do provedor de busca pago
  Quando o sistema inicializa
  Então o sistema inicia normalmente e marca o provedor pago como desabilitado

Cenário: segredo nunca aparece em log
  Dado que uma chave de API foi resolvida com sucesso
  Quando o sistema registra a inicialização em log
  Então o valor da chave não aparece e é exibida apenas a forma mascarada

Cenário: arquivo de configuração malformado
  Dado que o arquivo dedicado de segredos tem sintaxe inválida
  Quando o sistema tenta resolver os segredos
  Então o sistema ignora o arquivo com aviso e segue pelas demais fontes
```

## 8. Prioridade MoSCoW

| Item | MoSCoW | Justificativa |
|------|--------|---------------|
| RF-01 | Must | Precedência é o núcleo do componente |
| RF-03 | Must | Mascaramento é requisito de segurança inegociável |
| RF-04 | Must | Sem reportar ausência, o gateway não sabe degradar a voz |
| RF-05 | Must | Degradação graciosa é princípio do produto inteiro |
| RF-06 | Must | Sem a interface de consulta, nenhum consumidor funciona |
| RF-02 | Must | Configuração não sensível é necessária na inicialização |
| RF-07 | Should | Recarga a quente melhora a operação, não bloqueia o MVP |
| RNF de desempenho | Should | 200ms é alvo, não bloqueador |

## 9. Esclarecimentos

### Sessão 2026-06-01

- **Q:** O arquivo dedicado de segredos reaproveita `~/.claude/.adversarial.env` do harness ou cria um próprio?
  **R:** Reaproveita o `~/.claude/.adversarial.env` do adversarial-harness. Sem config extra: a key do DeepSeek já presente ali funciona de imediato. (Fecha RF-01 e RN-02 com caminho concreto.)
- **Q:** Criptografia em repouso do arquivo de segredos entra nesta feature ou no roadmap?
  **R:** Roadmap. O MVP lê o arquivo em texto plano fora do repo (padrão `.env`, igual ao harness). Cripto em repouso permanece non-goal do MVP, conforme `_reversa_sdd/sdd/secrets-config.md#4-non-goals`.

## 10. Lacunas

> Nenhuma lacuna pendente. As duas dúvidas iniciais foram resolvidas na Sessão 2026-06-01 (ver Esclarecimentos).

## 11. Histórico de alterações

| Data | Alteração | Autor |
|------|-----------|-------|
| 2026-06-01 | Versão inicial gerada por `/reversa-requirements` | reversa |
