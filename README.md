# XTREE

XTREE ist eine lokale KI-Weboberfläche mit einer neuronalen Task-Map. Chat-Anfragen laufen über Ollama auf dem Laptop. Das Handy benötigt keine App.

## Einmalige Einrichtung auf dem Laptop
1. Installiere **Python 3** von https://www.python.org/downloads/ und aktiviere **Add Python to PATH**.
2. Installiere **Ollama** von https://ollama.com/download und starte es.
3. Lade dieses Repository als ZIP herunter und entpacke es.
4. Doppelklicke **setup-windows.bat**. Das Skript prüft die Voraussetzungen, kann `qwen3:4b` herunterladen und erzeugt dein privates XTREE-Passwort.
5. Das Setup lädt automatisch das vollständige Ai-pro-Projekt in `modules/ai-pro` herunter. Das Original-Repository bleibt unverändert.
6. Doppelklicke **start-xtree.bat**. XTREE startet und zeigt die WLAN-Adresse an.
7. Nach der Anmeldung kannst du oben rechts das **AI PRO**-Modul öffnen. Der XTREE-Chat bleibt die generative Ollama-KI; AI PRO bleibt das separate Lern-/Intent-System.

## Auf dem Handy
1. Handy und Laptop müssen mit demselben WLAN verbunden sein.
2. Öffne Safari/Chrome und gib die vom Startfenster angezeigte Adresse ein, zum Beispiel `http://192.168.178.25:8765`.
3. Melde dich mit dem XTREE-Passwort an, das beim Setup angezeigt wurde.

## Sicherheit und Grenzen
- XTREE ist nur für dein lokales Netzwerk gedacht; es wird kein öffentlicher Tunnel gestartet.
- Ollama bleibt ausschließlich auf `127.0.0.1:11434`; nur der XTREE-Webserver ist im Heim-WLAN erreichbar.
- API-Routen und das AI-PRO-Untermodul sind durch ein zufälliges Passwort und Sitzungstokens geschützt.
- Gespräche werden lokal in `data/sessions.json` gespeichert und nach erneutem Start wieder geladen.
- `config.json` enthält dein Passwort; `data/` enthält lokale Sitzungen und Chats. Beides ist in `.gitignore` eingetragen. Niemals hochladen oder teilen.
- Windows kann beim ersten Start nach einer Firewall-Freigabe fragen. Erlaube Python nur für **private Netzwerke**, wenn Windows danach fragt.
- Laptop muss eingeschaltet bleiben und XTREE muss laufen, damit das Handy chatten kann.
- Beide Geräte müssen im selben WLAN sein. Mobilfunk außerhalb des WLANs funktioniert mit dieser Variante nicht.

## Funktionsweise
Die Task-Map zeigt nur beobachtbare Ereignisse: Anfrage angenommen, lokales Modell arbeitet, Antwort empfangen oder Fehler. Sie zeigt keine verborgenen Gedanken des Modells. Die installierten Modelle werden live von Ollama geladen.

## Voraussetzungen
Windows 10/11, Python 3 und Ollama. Keine zusätzlichen Python-Pakete, Domain, Cloud-Dienste oder monatlichen Kosten erforderlich. Beim Setup wird das AI-PRO-Quellarchiv einmalig von GitHub geladen.
