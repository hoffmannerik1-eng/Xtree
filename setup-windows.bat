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
echo Vorhandene Ollama-Modelle:
ollama list
echo XTREE verwendet deine bereits installierten Modelle.
if not exist config.json (
  echo Erzeuge ein privates XTREE-Passwort ...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "$bytes=New-Object byte[] 24; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes); $pw=[Convert]::ToBase64String($bytes).Replace('+','X').Replace('/','Y').TrimEnd('='); @{password=$pw;default_model=''} | ConvertTo-Json | Set-Content -Encoding UTF8 config.json; Write-Host ''; Write-Host 'DEIN XTREE-PASSWORT:' -ForegroundColor Yellow; Write-Host $pw -ForegroundColor White; Write-Host 'Speichere es sicher. Es wird nicht in GitHub hochgeladen.'"
) else (
  echo Eine lokale config.json existiert bereits; Passwort bleibt unveraendert.
)
if not exist .gitignore echo config.json>>.gitignore
findstr /x /c:"config.json" .gitignore >nul
if errorlevel 1 echo config.json>>.gitignore
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$p='config.json'; $c=Get-Content $p -Raw | ConvertFrom-Json; if (-not $c.relay_key) { $b=New-Object byte[] 32; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); $k=[BitConverter]::ToString($b).Replace('-','').ToLower(); $c | Add-Member -NotePropertyName relay_key -NotePropertyValue $k -Force; $c | ConvertTo-Json | Set-Content -Encoding UTF8 $p } else { $k=$c.relay_key }; Set-Content -Encoding ASCII relay-key.txt $k; Write-Host 'RELAY-SCHLUESSEL in relay-key.txt gespeichert.' -ForegroundColor Yellow"
findstr /x /c:"relay-key.txt" .gitignore >nul
if errorlevel 1 echo relay-key.txt>>.gitignore
echo.
echo WICHTIG: Einmalig im Cloudflare Worker xtree-relay unter Settings ^> Variables and Secrets
echo ein Secret mit Name RELAY_KEY anlegen. Den Inhalt aus relay-key.txt hineinkopieren.
echo Danach start-xtree.bat starten.
echo.
echo Setup abgeschlossen. Starte jetzt start-xtree.bat.
pause
