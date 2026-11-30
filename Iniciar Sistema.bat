@echo off
title Rede Easy Saude
cd /d "%~dp0"

:: Mata processo anterior na porta 8000 (se existir)
for /f "tokens=5" %%a in ('netstat -aon 2^>nul ^| findstr ":8000 "') do (
    taskkill /f /pid %%a >nul 2>&1
)

:: Inicia Django em background
start /B python manage.py runserver 127.0.0.1:8000 >nul 2>&1

:: Aguarda servidor estar pronto (máx 20 tentativas)
set tentativa=0
:aguarda
set /a tentativa+=1
if %tentativa% gtr 20 goto abre
ping -n 2 127.0.0.1 >nul 2>&1
curl -s --max-time 1 -o nul http://127.0.0.1:8000/login/ 2>nul
if errorlevel 1 goto aguarda

:abre
:: Abre direto no login
start "" "http://127.0.0.1:8000/login/"

:: Mantém servidor vivo em primeiro plano
python manage.py runserver 127.0.0.1:8000
