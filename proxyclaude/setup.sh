#!/usr/bin/env bash
# Claude Pro/Max Proxy - Setup (Linux/macOS)

set -e

echo "============================================================"
echo "  Claude Pro/Max Proxy - Setup Automatico"
echo "============================================================"
echo

# 1. Python
echo "[1/5] Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python3 nao encontrado. Instale em https://python.org"
    exit 1
fi
python3 --version
echo

# 2. Venv
echo "[2/5] Criando ambiente virtual..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Ambiente virtual criado."
else
    echo "Ambiente virtual ja existe."
fi
source venv/bin/activate
echo

# 3. Dependencies
echo "[3/5] Instalando dependencias..."
pip install -r requirements.txt --quiet
echo "Dependencias instaladas."
echo

# 4. Claude Code CLI
echo "[4/5] Verificando Claude Code CLI..."
if ! command -v claude &> /dev/null; then
    echo "Claude Code CLI nao encontrado. Instalando via npm..."
    if ! command -v npm &> /dev/null; then
        echo "ERRO: npm nao encontrado. Instale Node.js em https://nodejs.org"
        exit 1
    fi
    npm install -g @anthropic-ai/claude-code
fi
claude --version
echo

# 5. Auth
echo "[5/5] Verificando autenticacao..."
if claude auth status 2>/dev/null | grep -q '"loggedIn": true'; then
    echo "Ja autenticado!"
    claude auth status
else
    echo
    echo "============================================================"
    echo "  Voce precisa fazer login com sua conta Claude.ai"
    echo "  O navegador sera aberto para autenticacao..."
    echo "============================================================"
    echo
    claude auth login
fi

echo
echo "============================================================"
echo "  Setup concluido! Para iniciar o proxy:"
echo
echo "    ./start.sh"
echo "============================================================"
