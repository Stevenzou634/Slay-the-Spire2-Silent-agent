@echo off
rem Double-click to play the agent's boss fights by hand in the browser. Keep this window open while you play.
title Play against my agent
cd /d "%~dp0"
start "" /min cmd /c "timeout /t 8 /nobreak >nul & start http://127.0.0.1:8765"
wsl.exe -d Ubuntu-24.04 --cd "%cd%" -- bash -c "exec ~/sts2-ai/.venv/bin/python -B play/server.py"
pause
