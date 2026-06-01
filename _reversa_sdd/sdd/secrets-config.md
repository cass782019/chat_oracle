# Spec: secrets-config

**Versão:** 1.0
**Status:** Rascunho
**Autor:** reversa-spec-sdd
**Data:** 2026-06-01
**Reviewers:** N/A

> Selo 🟡 PLANEJADO em todos os itens.

---

## 1. Resumo

🟡 Componente de configuração e resolução de segredos que carrega chaves de API e
parâmetros de ambiente de fontes fora do repositório, em ordem de precedência
definida, e os entrega aos demais componentes sem nunca expor o valor em log nem
em arquivo versionado.

---

## 2. Contexto e Motivação

**Problema:**
🟡 O sistema usa chaves de provedores (DeepSeek, Brave, Exa, fontes acadêmicas).
Se qualquer chave entrar no repositório, ela vaza no primeiro push. É preciso uma
resolução única e segura de credenciais fora do código.

**Evidências:**
🟡 O adversarial-harness já resolve a chave do DeepSeek por ordem de precedência
(variável de ambiente, arquivo dedicado, config externa). O PRD define que
segredos nunca ficam no repositório.

**Por que agora:**
🟡 É pré-requisito do gateway-ias e do grounding-search; sem ele, nenhuma voz nem
provedor pago funciona com segurança.

---

## 3. Goals (Objetivos)

- [ ] G-01: 🟡 Resolver cada segredo por uma ordem de precedência explícita.
- [ ] G-02: 🟡 Garantir que nenhum segredo apareça em log ou em arquivo versionado.
- [ ] G-03: 🟡 Reportar de forma clara quando um segredo exigido está ausente.

**Métricas de sucesso:**
| Métrica | Baseline atual | Target | Prazo |
|---------|---------------|--------|-------|
| 🟡 Segredos lidos de fora do repositório | indefinido | 100% | 3 meses |
| 🟡 Ocorrências de chave em log | indefinido | 0 | 3 meses |
| 🟡 Tempo de resolução de configuração na inicialização | indefinido | < 200ms | 3 meses |

---

## 4. Non-Goals (Fora do Escopo)

- NG-01: 🟡 O componente não gerencia rotação automática de chaves no MVP.
- NG-02: 🟡 O componente não implementa cofre remoto; lê de ambiente e arquivo local fora do repo.
- NG-03: 🟡 O componente não decide qual provedor usar; só fornece a credencial pedida.
- NG-04: 🟡 O componente não criptografa o arquivo local de segredos no MVP.

---

## 5. Usuários e Personas

**Usuário primário:** 🟡 O gateway-ias e o grounding-search, que pedem credenciais.
**Usuário secundário:** 🟡 Bruno, que configura as chaves uma vez na instalação.

**Jornada atual (sem a feature):**
🟡 O usuário arriscaria colar a chave no código ou em um arquivo versionado.

**Jornada futura (com a feature):**
🟡 O usuário coloca a chave em uma fonte fora do repositório e o sistema a resolve sem expô-la.

---

## 6. Requisitos Funcionais

### 6.1 Requisitos Principais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | 🟡 O sistema deve resolver um segredo na ordem: variável de ambiente, arquivo dedicado fora do repo, config externa | Must | A variável de ambiente tem precedência sobre o arquivo |
| RF-02 | 🟡 O sistema deve carregar parâmetros de configuração não sensíveis junto com os segredos | Must | Parâmetro de modelo default é lido na inicialização |
| RF-03 | 🟡 O sistema deve mascarar qualquer segredo em qualquer saída de log | Must | Log de inicialização nunca mostra o valor da chave |
| RF-04 | 🟡 O sistema deve reportar de forma clara quando um segredo exigido está ausente | Must | Voz que exige chave ausente recebe status sem_auth |
| RF-05 | 🟡 O sistema deve permitir que segredos ausentes não travem a inicialização | Must | Sistema sobe e desabilita só o provedor sem chave |
| RF-06 | 🟡 O sistema deve recarregar a configuração sob demanda sem reiniciar o processo | Should | Recarga aplica nova chave sem reinício |

### 6.2 Fluxo Principal (Happy Path)

1. 🟡 Na inicialização, o componente percorre a ordem de precedência por segredo.
2. 🟡 O componente carrega o primeiro valor encontrado para cada chave.
3. 🟡 O componente carrega os parâmetros não sensíveis de configuração.
4. 🟡 O componente disponibiliza os valores aos consumidores sob demanda.
5. 🟡 Resultado: o gateway e a busca obtêm credenciais sem que o valor apareça em log.

### 6.3 Fluxos Alternativos

**Fluxo Alternativo A — Segredo ausente:**
1. 🟡 Nenhuma fonte fornece a chave pedida.
2. 🟡 O componente marca o segredo como ausente e o provedor dependente fica desabilitado, sem travar o sistema.

---

## 7. Requisitos Não-Funcionais

| ID | Requisito | Valor alvo | Observação |
|----|-----------|-----------|------------|
| RNF-01 | Tempo de resolução | < 200ms na inicialização | leitura local |
| RNF-02 | Sigilo | zero segredo em log ou repo | mascaramento obrigatório |
| RNF-03 | Robustez | ausência de chave não trava | degrada o provedor dependente |
| RNF-04 | Precedência | ordem determinística | mesma entrada, mesma resolução |

---

## 8. Design e Interface

**Componentes afetados:** 🟡 carregador de configuração, resolução por precedência, mascaramento de log.

**Comportamento esperado:**
🟡 O componente expõe uma consulta por nome de segredo e por parâmetro. A
resolução segue a ordem definida e o mascaramento intercepta qualquer tentativa
de registrar um valor sensível.

**Estados da UI:**
- Estado vazio: 🟡 nenhuma chave configurada, provedores pagos desabilitados.
- Estado de carregamento: 🟡 leitura de configuração na inicialização.
- Estado de erro: 🟡 arquivo de configuração malformado gera aviso sem travar.
- Estado de sucesso: 🟡 segredos resolvidos e provedores habilitados conforme disponíveis.

---

## 9. Modelo de Dados

**Entidades novas ou modificadas:**

```
EntradaConfig {
  chave: string        // nome do segredo ou parâmetro
  origem: string       // ambiente | arquivo | config_externa
  sensivel: bool       // se deve ser mascarado em log
  presente: bool       // se foi resolvido
}
```

**Migrações necessárias:** 🟡 Não. A configuração vive fora do banco, em ambiente e arquivo local fora do repositório.

---

## 10. Integrações e Dependências

| Dependência | Tipo | Impacto se indisponível |
|-------------|------|------------------------|
| 🟡 variável de ambiente do sistema | Opcional | cai para o arquivo dedicado |
| 🟡 arquivo dedicado fora do repo | Opcional | cai para a config externa |
| 🟡 config externa do harness | Opcional | provedor sem chave fica desabilitado |
| 🟡 gateway-ias e grounding-search | Consumidores | recebem credencial ou status de ausência |

---

## 11. Edge Cases e Tratamento de Erros

| Cenário | Trigger | Comportamento esperado |
|---------|---------|----------------------|
| EC-01: 🟡 Chave ausente em todas as fontes | nenhuma origem fornece o valor | marca ausência e desabilita o provedor, sem travar |
| EC-02: 🟡 Arquivo de config malformado | sintaxe inválida no arquivo | trata a falha ignorando o arquivo com aviso e segue pelas outras fontes |
| EC-06: 🟡 Config externa lenta | leitura da config externa em timeout | aborta a leitura, segue sem ela e registra fallback para as demais fontes |
| EC-03: 🟡 Tentativa de log de segredo | componente registra um valor sensível | valor é mascarado antes de chegar ao log |
| EC-04: 🟡 Chave inválida no provedor | provedor responde com erro de auth | gateway recebe status sem_auth, sem travar o debate |
| EC-05: 🟡 Conflito de origem | mesma chave em ambiente e arquivo | a variável de ambiente prevalece pela precedência |

---

## 12. Segurança e Privacidade

- **Autenticação:** 🟡 o próprio componente é a base de credenciais dos demais.
- **Autorização:** 🟡 acesso restrito ao processo backend local.
- **Dados sensíveis:** 🟡 chaves de API; nunca em repo, nunca em log, mascaradas sempre.
- **Auditoria:** 🟡 registra presença ou ausência de cada segredo, nunca o valor.

---

## 13. Plano de Rollout

- **Estratégia:** 🟡 entregar precedência ambiente e arquivo primeiro, config externa em seguida.
- **Como reverter (rollback):** 🟡 voltar à leitura só por variável de ambiente.
- **Monitoramento pós-deploy:** 🟡 observar provedores desabilitados por ausência de chave e qualquer alerta de mascaramento nas primeiras 48h.

---

## 14. Open Questions

| # | Pergunta | Impacto | Dono | Prazo |
|---|---------|---------|------|-------|
| OQ-01 | 🟡 O arquivo de segredos reaproveita o padrão do harness ou cria um próprio do Chat Oracle? | Médio | Cassiano | a definir |
| OQ-02 | 🟡 Criptografia em repouso do arquivo entra no roadmap ou fica fora? | Baixo | Cassiano | a definir |

---

## 15. Decisões Tomadas (Decision Log)

| Decisão | Alternativas consideradas | Racional |
|---------|--------------------------|---------|
| 🟡 Precedência ambiente, arquivo, config externa | uma única origem fixa | flexibilidade e reaproveitamento do padrão do adversarial-harness |
| 🟡 Ausência não trava o sistema | abortar quando falta chave | permite rodar o produto só com as vozes disponíveis |

---

## Apêndice

### Referências
- 🟡 prd.md, adversarial-harness/README.md (resolução de chave do DeepSeek)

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
