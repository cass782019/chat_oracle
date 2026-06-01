# Legacy Impact — 001-secrets-config

> Gerado por reversa-coding em 2026-06-01.
> Feature: `001-secrets-config`. Âncora: `_reversa_sdd/architecture.md`,
> `_reversa_sdd/domain.md`.

## 1. Arquivos afetados

| Arquivo afetado | Componente | Tipo | Severidade | Justificativa |
|-----------------|-----------|------|------------|---------------|
| `backend/secrets_config/__init__.py` | secrets-config | componente-novo | LOW | API pública get_secret/get_param/reload/log_presenca |
| `backend/secrets_config/models.py` | secrets-config | componente-novo | LOW | Enums Origem/Estado e dataclass EntradaConfig |
| `backend/secrets_config/dotenv_parser.py` | secrets-config | componente-novo | LOW | Parser .env próprio |
| `backend/secrets_config/masking.py` | secrets-config | componente-novo | MEDIUM | Mascaramento de segredos em log (segurança) |
| `backend/secrets_config/providers.py` | secrets-config | componente-novo | LOW | Cadeia de provedores (precedência) |
| `backend/secrets_config/resolver.py` | secrets-config | componente-novo | LOW | Resolução tri-estado |
| `backend/secrets_config/README.md` | secrets-config | componente-novo | LOW | Doc do módulo |
| `backend/tests/test_secrets_config.py` | secrets-config | regra-nova | LOW | Testes dos 5 cenários Gherkin |
| `backend/tests/smoke_secrets.py` | secrets-config | regra-nova | LOW | Smoke de resolução |

## 2. Diff conceitual por componente

**secrets-config (componente-novo):** primeiro componente real do Chat Oracle. Não
modifica `proxyclaude` nem `adversarial-harness` — é código novo em `backend/`,
isolado. **Generaliza** a regra RN-08 do `domain.md` (precedência de credencial
DeepSeek do harness: env → `~/.claude/.adversarial.env` → config externa) de uma
única chave para qualquer segredo/parâmetro, com retorno tri-estado e
mascaramento central.

Nenhum arquivo dos módulos legados (`proxyclaude/`, `adversarial-harness/`) foi
lido para escrita, modificado ou removido. O acoplamento é apenas conceitual
(reaproveita o mesmo arquivo `~/.claude/.adversarial.env` em runtime, sem tocá-lo).

## 3. Preservadas (regras 🟢 do domain.md intactas)

- RN-01 (orquestrador nunca trava) — preservada; o novo componente segue o mesmo
  princípio (ausência de chave não trava).
- RN-02, RN-03 (agregação/consenso do harness) — intactas, não tocadas.
- RN-04 a RN-07 (opt-in, size gate, throttle, watchdog) — intactas.
- RN-08 (precedência de credencial) — **preservada e reutilizada** como base
  conceitual; o arquivo `.adversarial.env` continua sendo lido na mesma ordem.
- RN-09 (quota/cooldown) — intacta.
- RN-10 a RN-13 (proxyclaude) — intactas.

## 4. Modificadas (regras 🟢 alteradas ou removidas)

Nenhuma regra 🟢 do legado foi alterada ou removida. Esta feature é puramente
aditiva (componente-novo em `backend/`).

> Observação sobre RN-14 (🔴 LACUNA): `Usage` do proxy não computa tokens. Não é
> alterada por esta feature, mas permanece relevante para componentes futuros
> (caveman-layer, export-metricas).
