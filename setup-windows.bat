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
echo.
echo Pruefe Cloudflared fuer den Handy-Zugriff ...
where cloudflared >nul 2>nul
if errorlevel 1 (
  where winget >nul 2>nul
  if errorlevel 1 (
    echo winget fehlt. Installiere cloudflared manuell:
    echo https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
  ) else (
    winget install --id Cloudflare.cloudflared --exact --accept-package-agreements --accept-source-agreements
  )
)
echo.
echo Setup abgeschlossen. Starte jetzt start-xtree.bat.
pause
