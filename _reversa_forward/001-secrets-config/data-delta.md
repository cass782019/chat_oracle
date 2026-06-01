# Data-Delta: secrets-config

> Feature: `001-secrets-config`
> Data: 2026-06-01

## Resumo

O componente **não persiste dados em banco**. Não há tabelas, migrações nem
índices. A "fonte de dados" é externa ao repositório: variáveis de ambiente e o
arquivo `~/.claude/.adversarial.env`. O único modelo é conceitual e vive em
memória durante a execução.

## Modelo conceitual em memória

```
EntradaConfig {
  chave: string        // nome do segredo ou parâmetro (ex.: DEEPSEEK_API_KEY)
  valor: string|null   // valor resolvido, ou null quando ausente
  origem: enum         // ambiente | arquivo | config_externa | nenhuma
  sensivel: bool       // se deve ser mascarado em log
  estado: enum         // presente | ausente | erro_fonte
}
```

## Novos campos

n/a — não há esquema persistido. Os campos acima são representação em memória do
resultado de resolução, não colunas.

## Campos removidos

n/a.

## Migrações necessárias

Nenhuma. Diferença explícita frente ao `memoria-sqlite`: aquele componente cria
as tabelas SQLite; este NÃO toca em banco.

## Fontes de configuração (fora do repo)

| Origem | Precedência | Formato | Sensível |
|--------|-------------|---------|----------|
| Variável de ambiente | 1 (maior) | `CHAVE=valor` no ambiente do processo | sim p/ chaves |
| `~/.claude/.adversarial.env` | 2 | arquivo `.env` (`CHAVE=valor`, `#` comentário) | sim p/ chaves |
| Config externa do harness | 3 (menor) | conforme o harness | sim p/ chaves |

## Parâmetros não sensíveis previstos (exemplos)

- `DEEPSEEK_MODEL` (default `deepseek-chat`)
- `DEEPSEEK_API_BASE` (default `https://api.deepseek.com/v1`)
- Flags de modo default do debate (quando outros componentes precisarem)

Esses parâmetros são lidos pela mesma cadeia, mas marcados `sensivel = false`,
logo não são mascarados em log.
