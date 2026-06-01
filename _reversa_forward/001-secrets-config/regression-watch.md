# Regression Watch — 001-secrets-config

> Gerado por reversa-coding em 2026-06-01.
> Verificado por `/reversa` (re-extração) em execuções futuras.

## Watch items (peso de regressão — regras 🟢)

> Esta feature é aditiva e não modificou nem removeu regras 🟢 do legado. Como
> não há regras "Modificadas" no `legacy-impact.md`, não há watch items de
> regressão sobre o legado. Os itens abaixo cobrem invariantes 🟢 do novo
> componente `secrets-config`, para que uma re-extração futura confirme que
> continuam verdadeiros.

| ID | Origem (arquivo, seção) | Regra esperada após mudança | Tipo de verificação | Sinal de violação |
|----|--------------------------|------------------------------|---------------------|-------------------|
| W001 | `backend/secrets_config/resolver.py` (resolve) | Precedência ambiente → arquivo → config externa; primeiro valor não-vazio vence | presença | Arquivo passa a ter precedência sobre a env, ou ordem alterada |
| W002 | `backend/secrets_config/resolver.py` (resolve) | Chave ausente retorna `Estado.AUSENTE` com `valor=None`, sem lançar exceção | presença | Resolução de chave inexistente lança erro ou retorna string vazia ambígua |
| W003 | `backend/secrets_config/masking.py` (SecretMasker) | Valor sensível registrado é mascarado em qualquer LogRecord | presença | Segredo aparece em texto claro no log |
| W004 | `backend/secrets_config/dotenv_parser.py` (parse_text) | Linha `.env` malformada é ignorada com aviso; demais chaves resolvem | presença | Linha malformada derruba o parse inteiro |
| W005 | `backend/secrets_config/__init__.py` (get_secret) | Segredo nunca lido de arquivo versionado do repositório | ausência | Chave de API encontrada em arquivo dentro do repo |

## Observações (regras 🟡 / 🔴 — sem peso de regressão)

- 🔴 RN-14 (proxyclaude `Usage` não computa tokens): permanece aberta; será
  endereçada por componentes futuros (caveman-layer, export-metricas).
- 🟡 Criptografia em repouso do arquivo de segredos: non-goal do MVP, no roadmap.

## Histórico de re-extrações

### Re-extração 2026-06-01

| ID | Veredito | Observação |
|----|----------|------------|
| W001 | 🟢 verde | Precedência env→arquivo→config externa presente em `backend/secrets_config/resolver.py` (test_env_vence_arquivo verde) |
| W002 | 🟢 verde | Chave ausente → `Estado.AUSENTE`/None sem exceção (test_ausencia_nao_trava verde) |
| W003 | 🟢 verde | `SecretMasker` redige segredo em log (test_segredo_mascarado verde) |
| W004 | 🟢 verde | `.env` malformado ignorado com aviso (test_arquivo_malformado verde) |
| W005 | 🟢 verde | Segredos lidos de fontes fora do repo; nenhuma chave versionada |

## Arquivadas

_(vazio)_
