@echo off
chcp 65001 >nul
set PYTHONUTF8=1
cd /d "%~dp0.."
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
uv run --project policy python tools_local\07_from_ft13.py %*
if errorlevel 1 pause
