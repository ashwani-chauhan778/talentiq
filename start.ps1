$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path backend\venv\Scripts\python.exe)) { py -3.11 -m venv backend\venv }
& backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Python installation failed' }
Push-Location frontend
npm ci
if ($LASTEXITCODE -ne 0) { throw 'npm ci failed' }
npm run build
if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed' }
Pop-Location
Set-Location backend
if (!$env:MATCH_MODE) { $env:MATCH_MODE = 'lexical' }
& venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
