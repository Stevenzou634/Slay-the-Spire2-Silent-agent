@echo off
rem Double-click to let my agent fight 30 Act 1 bosses. Change the numbers in score.py first.
title My agent
cd /d "%~dp0.."
wsl.exe -d Ubuntu-24.04 --cd "%cd%" -- bash -c "exec ~/sts2-ai/.venv/bin/python -B my_agent/run_fights.py --fights 30"
if not "%1"=="nopause" pause
