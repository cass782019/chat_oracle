# Dependências — chat_oracle (código existente)

> Gerado por reversa-scout em 2026-06-01.

## proxyclaude (Python)

Fonte: `proxyclaude/requirements.txt`

| Dependência | Versão mínima | Papel |
|-------------|---------------|-------|
| `claude-agent-sdk` | >=0.1.48 | Ponte para o Claude Code CLI (OAuth Pro/Max); núcleo do proxy |
| `fastapi` | >=0.115.0 | Framework HTTP, endpoints OpenAI-compat |
| `uvicorn` | >=0.32.0 | Servidor ASGI |
| `requests` | >=2.31.0 | Cliente HTTP (exemplos/testes) |

Dependências implícitas de runtime (não em requirements):
- **Claude Code CLI** (`claude`) instalado e autenticado — resolvido por `CLAUDE_CLI_PATH` → PATH → WinGet.
- **Pydantic** (transitiva via FastAPI) — schemas `ChatRequest`, `ChatResponse`, etc.

## adversarial-harness (Bash / shell)

Sem gerenciador de pacotes. Dependências de ambiente (do README e `lib/detect.sh`):

| Dependência | Obrigatória | Se faltar |
|-------------|-------------|-----------|
| `bash`, `git`, `claude` | sim | installer aborta |
| `jq` | sim | installer auto-instala (winget/scoop/brew/apt/dnf/pacman) |
| `codex` (CLI) | não | reviewer vira no-op gracioso |
| `gemini` (CLI) | não | reviewer vira no-op gracioso |
| `curl` + key DeepSeek | não | reviewer DeepSeek vira no-op |

## Integrações externas (cross-projeto)

| Integração | Usada por | Acesso |
|------------|-----------|--------|
| Claude.ai Pro/Max (via Claude Code CLI, OAuth) | proxyclaude | `localhost:8000` expõe OpenAI-compat |
| API DeepSeek (`deepseek-chat`) | adversarial-harness | key resolvida fora do repo (`DEEPSEEK_API_KEY` / `~/.claude/.adversarial.env` / Continue config) |
| Codex CLI | adversarial-harness | subprocesso |
| Gemini CLI | adversarial-harness | subprocesso |

## Observações de versão

- `proxyclaude/README.md` cita modelos `claude-opus-4-6`, `claude-sonnet-4-6`,
  `claude-haiku-4-5-20251001` — coerente com `server.py`.
- Nenhuma trava de versão exata (todas `>=`), o que facilita atualização mas
  expõe a quebras de API a montante.
