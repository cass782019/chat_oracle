@echo off
chcp 65001 >nul 2>&1
title Claude Proxy - Setup

echo ============================================================
echo   Claude Pro/Max Proxy - Setup Automatico
echo ============================================================
echo.

:: -----------------------------------------------------------
:: 1. Check Python
:: -----------------------------------------------------------
echo [1/5] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado. Instale em https://python.org
    pause
    exit /b 1
)
python --version
echo.

:: -----------------------------------------------------------
:: 2. Create venv
:: -----------------------------------------------------------
echo [2/5] Criando ambiente virtual...
if not exist "venv" (
    python -m venv venv
    echo Ambiente virtual criado.
) else (
    echo Ambiente virtual ja existe.
)
call venv\Scripts\activate.bat
echo.

:: -----------------------------------------------------------
:: 3. Install dependencies
:: -----------------------------------------------------------
echo [3/5] Instalando dependencias...
pip install -r requirements.txt --quiet
echo Dependencias instaladas.
echo.

:: -----------------------------------------------------------
:: 4. Check / Install Claude Code CLI
:: -----------------------------------------------------------
echo [4/5] Verificando Claude Code CLI...
where claude >nul 2>&1
if %errorlevel% neq 0 (
    echo Claude Code CLI nao encontrado. Instalando via npm...
    where npm >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERRO: npm nao encontrado. Instale Node.js em https://nodejs.org
        pause
        exit /b 1
    )
    npm install -g @anthropic-ai/claude-code
)
claude --version
echo.

:: -----------------------------------------------------------
:: 5. Authenticate with Claude.ai
:: -----------------------------------------------------------
echo [5/5] Verificando autenticacao...
claude auth status 2>nul | findstr /C:"loggedIn" /C:"true" >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ============================================================
    echo   Voce precisa fazer login com sua conta Claude.ai
    echo   O navegador sera aberto para autenticacao...
    echo ============================================================
    echo.
    claude auth login
) else (
    echo Ja autenticado!
    claude auth status
)

echo.
echo ============================================================
echo   Setup concluido! Para iniciar o proxy:
echo.
echo     start.bat
echo ============================================================
echo.
pause
