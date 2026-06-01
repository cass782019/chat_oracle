#!/usr/bin/env bash
# Detecção de OS e dependências. Sourced pelo install.sh.
# Não tem efeitos colaterais — só define variáveis e funções.

# --- OS ---
# Define: ADV_OS = windows | macos | linux | unknown
#         ADV_PKG = winget | brew | apt | dnf | pacman | none
detect_os() {
  local u
  u=$(uname -s 2>/dev/null | tr 'A-Z' 'a-z')
  case "$u" in
    *mingw*|*msys*|*cygwin*) ADV_OS="windows" ;;
    darwin*)                 ADV_OS="macos" ;;
    linux*)                  ADV_OS="linux" ;;
    *)                       ADV_OS="unknown" ;;
  esac

  ADV_PKG="none"
  case "$ADV_OS" in
    windows)
      command -v winget >/dev/null 2>&1 && ADV_PKG="winget"
      command -v scoop  >/dev/null 2>&1 && ADV_PKG="scoop"
      command -v choco  >/dev/null 2>&1 && ADV_PKG="choco"
      ;;
    macos)
      command -v brew >/dev/null 2>&1 && ADV_PKG="brew"
      ;;
    linux)
      command -v apt-get >/dev/null 2>&1 && ADV_PKG="apt"
      command -v dnf     >/dev/null 2>&1 && ADV_PKG="dnf"
      command -v pacman  >/dev/null 2>&1 && ADV_PKG="pacman"
      ;;
  esac
}

# --- Checa um comando. Ecoa "ok" ou "missing". ---
have() { command -v "$1" >/dev/null 2>&1 && echo "ok" || echo "missing"; }

# --- Acha jq em locais onde winget/scoop instalam mas não dão shim no PATH.
#     Se achar, prepende o dir no PATH (efeito só no processo do installer).
#     Retorna 0 se jq ficou disponível. ---
ensure_jq_path() {
  command -v jq >/dev/null 2>&1 && return 0
  local found=""
  local search=(
    "$HOME/AppData/Local/Microsoft/WinGet/Packages"
    "$HOME/scoop/apps/jq"
    "$HOME/AppData/Local/Microsoft/WinGet/Links"
    "/c/ProgramData/chocolatey/bin"
  )
  local d hit
  for d in "${search[@]}"; do
    [[ -d "$d" ]] || continue
    hit=$(find "$d" -maxdepth 4 \( -name 'jq.exe' -o -name 'jq' \) -type f 2>/dev/null | head -1)
    if [[ -n "$hit" ]]; then found="$hit"; break; fi
  done
  if [[ -n "$found" ]]; then
    PATH="$(dirname "$found"):$PATH"
    export PATH
    command -v jq >/dev/null 2>&1 && return 0
  fi
  return 1
}

# --- Instala jq via gerenciador detectado. Retorna 0 se sucesso. ---
install_jq() {
  case "$ADV_PKG" in
    winget) winget install --id jqlang.jq --silent --accept-package-agreements --accept-source-agreements >/dev/null 2>&1 ;;
    scoop)  scoop install jq >/dev/null 2>&1 ;;
    choco)  choco install jq -y >/dev/null 2>&1 ;;
    brew)   brew install jq >/dev/null 2>&1 ;;
    apt)    sudo apt-get update -qq >/dev/null 2>&1 && sudo apt-get install -y jq >/dev/null 2>&1 ;;
    dnf)    sudo dnf install -y jq >/dev/null 2>&1 ;;
    pacman) sudo pacman -S --noconfirm jq >/dev/null 2>&1 ;;
    *)      return 1 ;;
  esac
}

# --- Hint de instalação manual por dep ---
install_hint() {
  case "$1" in
    jq)
      case "$ADV_OS" in
        windows) echo "winget install jqlang.jq  (ou: scoop install jq)" ;;
        macos)   echo "brew install jq" ;;
        linux)   echo "sudo apt install jq  (ou dnf/pacman)" ;;
        *)       echo "https://jqlang.github.io/jq/download/" ;;
      esac ;;
    claude)
      echo "https://docs.claude.com/claude-code  (npm i -g @anthropic-ai/claude-code ou winget)" ;;
    codex)
      echo "npm install -g @openai/codex  (depois: codex login)" ;;
    gemini)
      echo "npm install -g @google/gemini-cli  (depois: gemini)" ;;
    git)
      case "$ADV_OS" in
        windows) echo "winget install Git.Git" ;;
        macos)   echo "xcode-select --install  (ou brew install git)" ;;
        linux)   echo "sudo apt install git" ;;
        *)       echo "https://git-scm.com/downloads" ;;
      esac ;;
    *) echo "(sem hint)" ;;
  esac
}
