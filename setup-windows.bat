@echo off
setlocal
title XTREE Setup
cd /d "%~dp0"
echo.
echo  XTREE - Laptop Einrichtung
echo  =========================
where python >nul 2>nul
if errorlevel 1 (
  echo Python 3 wurde nicht gefunden.
  echo Installiere Python 3 von https://www.python.org/downloads/ und aktiviere "Add Python to PATH".
  pause
  exit /b 1
)
python --version
where ollama >nul 2>nul
if errorlevel 1 (
  echo Ollama wurde nicht gefunden. Installiere es von https://ollama.com/download
  pause
  exit /b 1
)
echo.
echo Pruefe Standardmodell qwen3:4b ...
ollama list | findstr /i "qwen3:4b" >nul
if errorlevel 1 (
  choice /m "Qwen3 4B jetzt herunterladen"
  if errorlevel 2 (
    echo Du kannst spaeter ollama pull qwen3:4b ausfuehren.
  ) else (
    ollama pull qwen3:4b
  )
)
if not exist config.json (
  echo Erzeuge ein privates XTREE-Passwort ...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$bytes=New-Object byte[] 24; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes); $pw=[Convert]::ToBase64String($bytes).Replace('+','X').Replace('/','Y').TrimEnd('='); @{password=$pw;default_model='qwen3:4b'} | ConvertTo-Json | Set-Content -Encoding UTF8 config.json; Write-Host ''; Write-Host 'DEIN XTREE-PASSWORT:' -ForegroundColor Yellow; Write-Host $pw -ForegroundColor White; Write-Host 'Speichere es sicher. Es wird nicht in GitHub hochgeladen.'"
) else (
  echo Eine lokale config.json existiert bereits; Passwort bleibt unveraendert.
)
if not exist .gitignore echo config.json>>.gitignore
findstr /x /c:"config.json" .gitignore >nul
if errorlevel 1 echo config.json>>.gitignore
if not exist modules\ai-pro\index.html (
  echo Lade das vollstaendige AI-PRO-Modul herunter ...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $tmp=Join-Path $env:TEMP ('xtree-aipro-'+[guid]::NewGuid().ToString('N')); New-Item -ItemType Directory -Path $tmp | Out-Null; try { Invoke-WebRequest -UseBasicParsing 'https://github.com/hoffmannerik1-eng/Ai-pro/archive/refs/heads/main.zip' -OutFile (Join-Path $tmp 'source.zip'); Expand-Archive -LiteralPath (Join-Path $tmp 'source.zip') -DestinationPath $tmp; New-Item -ItemType Directory -Force 'modules\ai-pro' | Out-Null; Copy-Item -Path (Join-Path $tmp 'Ai-pro-main\*') -Destination 'modules\ai-pro' -Recurse -Force; Write-Host 'AI-PRO-Modul vollstaendig uebernommen.' } finally { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue }"
  if errorlevel 1 (
    echo AI-PRO-Download fehlgeschlagen. Die Vollinstallation ist nicht abgeschlossen.
    echo Pruefe deine Internetverbindung und starte setup-windows.bat erneut.
    pause
    exit /b 1
  )
) else (
  echo AI-PRO-Modul ist bereits vorhanden.
)
echo.
echo Setup abgeschlossen. Starte jetzt start-xtree.bat.
pause
