$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
py -3 -m venv .venv_sentinel
if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno virtual' }
$python = Join-Path (Get-Location) '.venv_sentinel\Scripts\python.exe'
$req = & $python -c "import sys; print('requirements-py310.txt' if sys.version_info[:2]==(3,10) else 'requirements.txt')"
& $python -m pip install -r $req
if ($LASTEXITCODE -ne 0) { throw 'Fallo de dependencias' }
& $python scripts/run_all.py @args
if ($LASTEXITCODE -ne 0) { throw 'Fallo de reproduccion' }
