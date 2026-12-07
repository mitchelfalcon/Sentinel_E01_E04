@echo off
setlocal
cd /d "%~dp0.."
py -3 -m venv .venv_sentinel || exit /b 1
set "PY=.venv_sentinel\Scripts\python.exe"
for /f "delims=" %%i in ('"%PY%" -c "import sys; print('requirements-py310.txt' if sys.version_info[:2]==(3,10) else 'requirements.txt')"') do set "REQ=%%i"
"%PY%" -m pip install -r "%REQ%" || exit /b 1
"%PY%" scripts/run_all.py %* || exit /b 1
