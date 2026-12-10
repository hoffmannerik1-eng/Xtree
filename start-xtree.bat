@echo off
setlocal
title XTREE - Laptop Server und Handy-Link
cd /d "%~dp0"
where python >nul 2>nul || (echo Python fehlt. Bitte setup-windows.bat ausfuehren.&pause&exit /b 1)
where ollama >nul 2>nul || (echo Ollama fehlt.&pause&exit /b 1)
if not exist config.json (echo Bitte zuerst setup-windows.bat ausfuehren.&pause&exit /b 1)
echo.
echo XTREE wird gestartet. Lass dieses Fenster geoeffnet.
echo Das lokale Ollama wird NICHT direkt ins Internet gestellt.
echo.
start "XTREE Local Server" /min cmd /c "cd /d ""%~dp0"" && python server.py"
timeout /t 3 /nobreak >nul
where cloudflared >nul 2>nul
if errorlevel 1 (
  echo cloudflared fehlt. Versuche Installation mit winget ...
  where winget >nul 2>nul
  if errorlevel 1 (
    echo winget nicht verfuegbar. Installiere cloudflared manuell: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
    pause
    exit /b 1
  )
  winget install --id Cloudflare.cloudflared --exact --accept-package-agreements --accept-source-agreements
)
echo.
echo Dein privater XTREE-Link wird gleich hier angezeigt.
echo Oeffne ihn auf dem Handy im Browser und melde dich mit deinem Passwort an.
echo Der Link ist temporaer und aendert sich beim Neustart.
echo.
cloudflared tunnel --url http://127.0.0.1:8765
pause
