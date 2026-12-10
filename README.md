# XTREE

XTREE ist eine lokale KI-Weboberfläche mit einer neuronalen Task-Map. Chat-Anfragen laufen über Ollama auf dem Laptop. Das Handy benötigt keine App.

## Schnellstart auf Windows
1. Installiere **Python 3** (python.org) und aktiviere bei der Installation **Add Python to PATH**.
2. Installiere **Ollama** (ollama.com/download) und starte es.
3. Lade dieses Repository auf den Laptop herunter oder klone es mit Git.
4. Doppelklicke `setup-windows.bat`. Das Skript kann `qwen3:4b` herunterladen und erzeugt ein lokales Passwort in `config.json`.
5. Doppelklicke `start-xtree.bat`. Es startet den lokalen Webserver und einen Cloudflare Quick Tunnel.
6. Öffne den angezeigten HTTPS-Link auf dem Handy und melde dich mit dem Passwort an.

## Sicherheit
- Ollama bleibt an `127.0.0.1:11434` gebunden und wird nicht direkt ins Internet gestellt.
- Der XTREE-Server bindet nur an `127.0.0.1:8765`; der Tunnel leitet nur zu diesem Server.
- API-Routen sind durch ein zufällig erzeugtes Passwort und kurzlebige Sitzungstokens geschützt; Login-Versuche werden begrenzt.
- `config.json` enthält das lokale Passwort und ist in `.gitignore` eingetragen. Niemals committen oder teilen.
- Ein Quick-Tunnel-Link ist temporär und ändert sich nach einem Neustart. Halte den Laptop eingeschaltet und mit dem Internet verbunden.
- Teile weder den Link noch das Passwort öffentlich. Beende das Tunnel-Fenster, wenn du den Zugriff nicht mehr brauchst.

## Funktionsweise
Die Task-Map zeigt nur beobachtbare Ereignisse: Anfrage angenommen, lokales Modell arbeitet, Antwort empfangen oder Fehler. Sie zeigt keine verborgenen Gedanken des Modells. Die installierten Modelle werden live von Ollama geladen.

## Voraussetzungen
Windows 10/11, Python 3, Ollama und Cloudflared. Cloudflared wird beim ersten Start nach Möglichkeit mit winget installiert. Die Anwendung benötigt keine Python-Zusatzpakete.
