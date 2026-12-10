@echo off
setlocal
title XTREE - WLAN Start
cd /d "%~dp0"
where python >nul 2>nul || (echo Python fehlt. Bitte setup-windows.bat ausfuehren.&pause&exit /b 1)
where ollama >nul 2>nul || (echo Ollama fehlt.&pause&exit /b 1)
if not exist config.json (echo Bitte zuerst setup-windows.bat ausfuehren.&pause&exit /b 1)
echo.
echo XTREE wird fuer dein lokales WLAN gestartet.
echo Laptop und Handy muessen im selben WLAN sein.
echo.
for /f "usebackq delims=" %%I in (`powershell -NoProfile -Command "(Get-NetIPConfiguration ^| Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -eq 'Up' } ^| Select-Object -First 1 -ExpandProperty IPv4Address ^| Select-Object -ExpandProperty IPAddress)"`) do set LANIP=%%I
if not defined LANIP (
  echo Konnte die WLAN-IP nicht automatisch erkennen.
  echo Auf dem Laptop in CMD ipconfig eingeben und die IPv4-Adresse des WLAN-Adapters verwenden.
) else (
  echo -----------------------------------------------
  echo Oeffne auf deinem Handy im Browser:
  echo http://%LANIP%:8765
  echo -----------------------------------------------
)
echo.
echo Anmeldepasswort steht in config.json bzw. wurde beim Setup angezeigt.
echo Lass dieses Fenster offen. Zum Beenden STRG+C druecken.
echo.
start "" /min cmd /c "cd /d ""%~dp0"" && python server.py"
timeout /t 3 /nobreak >nul
start "" http://127.0.0.1:8765
python -c "import socket; s=socket.create_connection(('127.0.0.1',8765),timeout=2); s.close()" >nul 2>nul
if errorlevel 1 (
  echo XTREE Server konnte nicht gestartet werden. Pruefe, ob Port 8765 bereits belegt ist.
  pause
  exit /b 1
)
echo XTREE laeuft. Dieses Fenster offen lassen.
pause
