#!/usr/bin/env bash
# Claude Pro/Max Proxy - Start Server (Linux/macOS)

set -e

# Activate venv
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "ERRO: Execute ./setup.sh primeiro!"
    exit 1
fi

# Check auth
if ! claude auth status 2>/dev/null | grep -q '"loggedIn": true'; then
    echo "Autenticacao necessaria. Abrindo navegador..."
    claude auth login
fi

# Allow nested sessions
unset CLAUDECODE

echo "Iniciando servidor na porta ${PORT:-8000}..."
echo "Pressione Ctrl+C para parar."
echo
python server.py
