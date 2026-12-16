@echo off
cd /d "%~dp0"

echo Starting Spectrix Labs with Waitress...

.venv\Scripts\python.exe -m waitress --listen=127.0.0.1:5000 app:app

pause