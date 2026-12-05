@echo off
setlocal
set "ROOT_DIR=%~dp0"
title Aevum TOEIC 650+ Mastery Studio
echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8020 ...
start "TOEIC-650-Backend" cmd /k "cd /d ""%ROOT_DIR%backend"" && py -m uvicorn app:app --host 127.0.0.1 --port 8020"
timeout /t 3 /nobreak >nul
echo [2/2] Starting Next.js Frontend on http://127.0.0.1:3020 ...
start "TOEIC-650-Frontend" cmd /k "cd /d ""%ROOT_DIR%frontend"" && npm run start"
timeout /t 3 /nobreak >nul
start http://127.0.0.1:3020
