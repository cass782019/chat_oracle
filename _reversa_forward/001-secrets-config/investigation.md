# Investigation: secrets-config

> Feature: `001-secrets-config` — pesquisa de fundo e alternativas.
> Data: 2026-06-01

## 1. Problema técnico

Resolver segredos (chaves de API) e parâmetros de configuração de fontes fora do
repositório, com precedência determinística, mascaramento em log e degradação
graciosa quando uma chave falta. Base do vertical slice do Chat Oracle.

## 2. Padrão de referência no projeto

O `adversarial-harness` já resolve a key do DeepSeek por uma cadeia de
precedência (ver `adversarial-harness/README.md`):

1. variável de ambiente `DEEPSEEK_API_KEY`
2. arquivo `~/.claude/.adversarial.env` (formato `CHAVE=valor`)
3. config externa (Continue `~/.continue/config.yaml`)

Esta feature transpõe o mesmo padrão para um módulo Python reutilizável,
generalizando de uma chave (DeepSeek) para qualquer segredo/parâmetro.

## 3. Alternativas avaliadas

| Alternativa | Prós | Contras | Decisão |
|-------------|------|---------|---------|
| Arquivo próprio `~/.chat-oracle/.env` | Desacopla do harness, conceitualmente limpo | Exige duplicar/manter chaves em dois lugares | Descartada (decisão do usuário) |
| Reusar `~/.claude/.adversarial.env` | Zero config extra; key do DeepSeek já presente | Acopla ao harness | **Escolhida** |
| Ler de ambos com fallback | Flexível | Mais código sem ganho imediato | Adiada (cadeia de provedores deixa fácil somar depois) |
| Cofre remoto (Vault, AWS Secrets Manager) | Robusto para produção | Excesso para uso local single-user no MVP | Roadmap |
| Cripto em repouso no MVP (keyring do OS / arquivo cifrado) | Mais seguro | Complexidade de chave mestra | Roadmap (non-goal MVP) |

## 4. Formato do arquivo de segredos

Formato `.env` simples, compatível com o `.adversarial.env`:

```
# comentário
DEEPSEEK_API_KEY=sk-xxxx
DEEPSEEK_MODEL=deepseek-chat
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
```

Considerações de parsing: ignorar linhas em branco e comentários (`#`), aceitar
aspas opcionais no valor, normalizar CRLF, fazer trim. Avaliar `python-dotenv`
versus parser próprio mínimo — preferir parser próprio para não acoplar a uma
dependência por algo trivial, salvo se `python-dotenv` já entrar por outro
motivo na stack.

## 5. Mascaramento de segredos em log

Padrão: registrar um `logging.Filter` central que conhece o conjunto de valores
sensíveis resolvidos e os substitui por uma forma mascarada (ex.: `sk-***…cd`)
em qualquer record antes da emissão. Evita depender de disciplina de chamada a
chamada. Referência: práticas comuns de redaction em logging Python.

## 6. Provedores de busca que consumirão este componente

Do `_reversa_sdd/sdd/grounding-search.md`: SearXNG (sem chave), Brave Search API
e Exa (com chave, lidas por este componente). Fontes acadêmicas OpenAlex /
Semantic Scholar / arXiv são majoritariamente abertas (chave opcional).

## 7. Fontes externas

- `adversarial-harness/README.md` (seção "Configurar o reviewer DeepSeek").
- `_reversa_sdd/sdd/secrets-config.md` (spec-fonte, score 100).
- `_reversa_sdd/prd.md#6-restrições` (chave nunca no repositório).
