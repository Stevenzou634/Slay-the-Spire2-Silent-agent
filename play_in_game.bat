@echo off
rem Double-click before you start the game: my agent then gives suggestions in the game. Keep this window open.
title My agent in the game
cd /d "%~dp0"
wsl.exe -d Ubuntu-24.04 --cd "%cd%" -- bash -c "exec ~/sts2-ai/.venv/bin/python -B ingame/server.py"
pause
