#!/usr/bin/env bash
# Descoberta de ferramentas em runtime.
#
# PERSISTÊNCIA: o Stop hook pode disparar num processo cujo PATH está "stale"
# — ex: Claude Code foi iniciado antes do jq/codex/gemini serem instalados, ou
# o git-bash não herdou a atualização do PATH do Windows. Sem isto, o
# orquestrador faria panic-exit ("jq ausente") e o harness viraria no-op
# silencioso pra sempre.
#
# ensure_tools_path() re-descobre jq/codex/gemini/curl em locais de instalação
# conhecidos e os prepende ao PATH do processo. Idempotente, barato (find com
# -maxdepth), sem efeito colateral fora do processo.

_lt_have() { command -v "$1" >/dev/null 2>&1; }

# _lt_find_and_add <nome-do-binario> <dir1> <dir2> ...
# Se o binário não está no PATH, procura nos dirs dados e prepende o que achar.
_lt_find_and_add() {
  local bin="$1"; shift
  _lt_have "$bin" && return 0
  local d hit
  for d in "$@"; do
    [[ -d "$d" ]] || continue
    # match bin exato ou bin.exe / bin.cmd (Windows)
    hit=$(find "$d" -maxdepth 4 \
            \( -name "$bin" -o -name "$bin.exe" -o -name "$bin.cmd" \) \
            -type f 2>/dev/null | head -1)
    if [[ -n "$hit" ]]; then
      PATH="$(dirname "$hit"):$PATH"
      export PATH
      return 0
    fi
  done
  return 1
}

ensure_tools_path() {
  # jq — winget/scoop/choco
  _lt_find_and_add jq \
    "$HOME/AppData/Local/Microsoft/WinGet/Packages" \
    "$HOME/AppData/Local/Microsoft/WinGet/Links" \
    "$HOME/scoop/apps/jq" \
    "$HOME/scoop/shims" \
    "/c/ProgramData/chocolatey/bin" \
    "/usr/local/bin" "/usr/bin" "/opt/homebrew/bin"

  # node — codex/gemini são CLIs node; o shim npm precisa achar o node
  _lt_find_and_add node \
    "/c/Program Files/nodejs" \
    "$HOME/AppData/Roaming/nvm" \
    "$HOME/AppData/Local/Volta/bin" \
    "/usr/local/bin" "/usr/bin" "/opt/homebrew/bin"

  # codex / gemini — npm global (Windows e POSIX)
  local npm_win="$HOME/AppData/Roaming/npm"
  local npm_posix1="$HOME/.npm-global/bin"
  local npm_posix2="/usr/local/lib/node_modules/.bin"
  _lt_find_and_add codex  "$npm_win" "$npm_posix1" "$npm_posix2" "/usr/local/bin"
  _lt_find_and_add gemini "$npm_win" "$npm_posix1" "$npm_posix2" "/usr/local/bin"

  # curl — normalmente presente; só procura se faltar
  _lt_find_and_add curl \
    "/mingw64/bin" "/usr/bin" "/c/Windows/System32" "/usr/local/bin"

  return 0
}
