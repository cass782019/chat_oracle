# Data-Delta: gateway-ias

> Feature `002-gateway-ias`. Data: 2026-06-01.

## Resumo

Sem banco de dados. Sem migrações. O componente define um único DTO em memória
para o resultado de uma invocação de voz.

## Modelo conceitual em memória

```
ResultadoVoz {
  voz: enum          // claude | deepseek | gemini | codex
  status: enum       // executou | sem_auth | sem_quota | timeout | erro_api
  texto: string      // saída normalizada do modelo ("" quando não executou)
  latencia_ms: int   // duração da chamada
  tokens: int        // tokens reportados pela voz; 0 quando não disponível
}
```

## Novos campos

n/a — `ResultadoVoz` é representação em memória, não esquema persistido.

## Campos removidos

n/a.

## Migrações necessárias

Nenhuma.

## Relação com entidades já extraídas

- O enum de `status` espelha o ciclo de vida do Reviewer do harness
  (`_reversa_sdd/domain.md#3.1`): `executou` ≈ `ran`; `sem_auth` ≈
  `skipped_no_auth`; `sem_quota` ≈ `failed_quota`/`skipped_quota_cooldown`;
  `timeout` ≈ `failed_timeout`; `erro_api` ≈ `failed_api`.
- `tokens=0` quando a voz não reporta consumo — coerente com a lacuna RN-14
  (proxyclaude `Usage` sempre 0). A medição real fica para caveman-layer/
  export-metricas.

## Parâmetros de configuração consumidos (via secrets-config)

| Chave | Tipo | Origem | Sensível |
|-------|------|--------|----------|
| `DEEPSEEK_API_KEY` | segredo | secrets-config (env/arquivo) | sim |
| `DEEPSEEK_API_BASE` | parâmetro | secrets-config (default `https://api.deepseek.com/v1`) | não |
| `DEEPSEEK_MODEL` | parâmetro | secrets-config (default `deepseek-chat`) | não |
| `CLAUDE_PROXY_URL` | parâmetro | env (default `http://localhost:8000/v1`) | não |
