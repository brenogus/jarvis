@echo off
chcp 65001 >nul
title Jarvis

echo.
echo  ╔══════════════════════════════╗
echo  ║        JARVIS  v2.0          ║
echo  ╚══════════════════════════════╝
echo.

:: Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale em python.org
    pause & exit /b 1
)

:: Verifica Ollama
ollama --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Ollama nao encontrado. Instale em ollama.ai
    pause & exit /b 1
)

:: Cria venv se nao existir
if not exist ".venv" (
    echo [1/3] Criando ambiente virtual...
    python -m venv .venv
)

:: Ativa e instala dependencias
echo [2/3] Instalando dependencias...
call .venv\Scripts\activate
pip install -r backend\requirements.txt -q

:: Inicia Ollama em background
echo [3/3] Iniciando Ollama...
start /B ollama serve >nul 2>&1
timeout /t 2 /nobreak >nul

:: Inicia backend (serve frontend tambem)
echo.
echo  Backend + Frontend: http://localhost:8000
echo  API Docs:           http://localhost:8000/api/docs
echo.
echo  Pressione Ctrl+C para encerrar.
echo.

python -m backend
pause
