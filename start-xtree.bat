@echo off
setlocal
title XTREE - Remote Start
cd /d "%~dp0"
where python >nul 2>nul || (echo Python fehlt. Bitte setup-windows.bat ausfuehren.&pause&exit /b 1)
where ollama >nul 2>nul || (echo Ollama fehlt.&pause&exit /b 1)
if not exist config.json (echo Bitte zuerst setup-windows.bat ausfuehren.&pause&exit /b 1)
powershell -NoProfile -Command "$c=Get-Content config.json -Raw | ConvertFrom-Json; if (-not $c.relay_key) { exit 1 }"
if errorlevel 1 (echo Bitte setup-windows.bat erneut ausfuehren.&pause&exit /b 1)
where cloudflared >nul 2>nul
if errorlevel 1 (
  echo Cloudflare Tunnel wird installiert ...
  where winget >nul 2>nul || (echo winget fehlt. Installiere cloudflared manuell und starte erneut.&pause&exit /b 1)
  winget install --id Cloudflare.cloudflared -e --silent --accept-package-agreements --accept-source-agreements
  set "PATH=%PATH%;%LOCALAPPDATA%\Microsoft\WinGet\Links"
  where cloudflared >nul 2>nul || (echo Installation nicht gefunden. Starte das Fenster neu und versuche es erneut.&pause&exit /b 1)
)
echo.
echo XTREE wird gestartet. Dieses Fenster offen lassen.
start "XTREE Server" /min cmd /c "cd /d ""%~dp0"" && python server.py"
timeout /t 3 /nobreak >nul
start "" http://127.0.0.1:8765
set "TUNNELLOG=%TEMP%\xtree-cloudflared-out.log"
set "TUNNELERR=%TEMP%\xtree-cloudflared-err.log"
del "%TUNNELLOG%" >nul 2>nul
del "%TUNNELERR%" >nul 2>nul
powershell -NoProfile -ExecutionPolicy Bypass -Command "$p=Start-Process -FilePath 'cloudflared' -ArgumentList @('tunnel','--url','http://127.0.0.1:8765','--no-autoupdate') -PassThru -RedirectStandardOutput '%TUNNELLOG%' -RedirectStandardError '%TUNNELERR%'; $u=$null; for($i=0;$i -lt 60;$i++){ Start-Sleep -Seconds 1; $s=(Get-Content '%TUNNELLOG%' -Raw -ErrorAction SilentlyContinue)+(Get-Content '%TUNNELERR%' -Raw -ErrorAction SilentlyContinue); if($s -match 'https://[a-z0-9-]+\.trycloudflare\.com'){ $u=$Matches[0]; break } }; if(-not $u){ Write-Host 'Tunnel-Link konnte nicht gefunden werden. Pruefe cloudflared.'; exit 2 }; $c=Get-Content 'config.json' -Raw | ConvertFrom-Json; try { Invoke-RestMethod -Method Post -Uri 'https://xtree-relay.hoffmann-erik1.workers.dev/register' -Headers @{Authorization=('Bearer '+$c.relay_key)} -ContentType 'application/json' -Body (@{url=$u}|ConvertTo-Json) | Out-Null; Write-Host ('XTREE Remote verbunden: '+$u) -ForegroundColor Green } catch { Write-Host ('Registrierung fehlgeschlagen: '+$_.Exception.Message); exit 3 }"
if errorlevel 1 (
  echo.
  echo Tunnel oder Registrierung fehlgeschlagen.
  echo Pruefe, ob das Secret RELAY_KEY im Cloudflare Worker gesetzt wurde.
  pause
  exit /b 1
)
echo.
echo XTREE ist jetzt ueber GitHub Pages erreichbar - auch ueber Mobilfunk.
echo PC muss eingeschaltet bleiben. Zum Beenden STRG+C druecken.
pause
