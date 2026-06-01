@echo off
chcp 65001 >nul 2>&1
title Claude Proxy Server

echo ============================================================
echo   Claude Pro/Max Proxy Server
echo   Endpoint: http://localhost:8000/v1/chat/completions
echo ============================================================
echo.

:: Activate venv
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo ERRO: Execute setup.bat primeiro!
    pause
    exit /b 1
)

:: Check auth
claude auth status 2>nul | findstr /C:"true" >nul 2>&1
if %errorlevel% neq 0 (
    echo Autenticacao necessaria. Abrindo navegador...
    claude auth login
)

:: Unset CLAUDECODE to allow nested sessions
set CLAUDECODE=

echo Iniciando servidor na porta 8000...
echo Pressione Ctrl+C para parar.
echo.
python server.py
pause
