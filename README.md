# XTREE

XTREE ist eine lokale KI-Weboberfläche mit einer neuronalen Task-Map. Chat-Anfragen laufen über Ollama auf dem Laptop. Das Handy benötigt keine App.

## Einmalige Einrichtung auf dem Laptop
1. Installiere **Python 3** von https://www.python.org/downloads/ und aktiviere **Add Python to PATH**.
2. Installiere **Ollama** von https://ollama.com/download und starte es.
3. Lade dieses Repository als ZIP herunter und entpacke es.
4. Doppelklicke **setup-windows.bat**. Das Skript prüft Python und Ollama, zeigt deine bereits installierten Modelle an und erzeugt dein privates XTREE-Passwort. Es lädt keine KI-Modelle oder Zusatzmodule herunter.
6. Doppelklicke **start-xtree.bat**. XTREE startet und zeigt die WLAN-Adresse an.

## Auf dem Handy
1. Handy und Laptop müssen mit demselben WLAN verbunden sein.
2. Öffne Safari/Chrome und gib die vom Startfenster angezeigte Adresse ein, zum Beispiel `http://192.168.178.25:8765`.
3. Melde dich mit dem XTREE-Passwort an, das beim Setup angezeigt wurde.

## Sicherheit und Grenzen
- XTREE ist nur für dein lokales Netzwerk gedacht; es wird kein öffentlicher Tunnel gestartet.
- Ollama bleibt ausschließlich auf `127.0.0.1:11434`; nur der XTREE-Webserver ist im Heim-WLAN erreichbar.
- API-Routen sind durch ein zufälliges Passwort und Sitzungstokens geschützt.
- Gespräche werden lokal in `data/sessions.json` gespeichert und nach erneutem Start wieder geladen.
- `config.json` enthält dein Passwort; `data/` enthält lokale Sitzungen und Chats. Beides ist in `.gitignore` eingetragen. Niemals hochladen oder teilen.
- Windows kann beim ersten Start nach einer Firewall-Freigabe fragen. Erlaube Python nur für **private Netzwerke**, wenn Windows danach fragt.
- Laptop muss eingeschaltet bleiben und XTREE muss laufen, damit das Handy chatten kann.
- Beide Geräte müssen im selben WLAN sein. Mobilfunk außerhalb des WLANs funktioniert mit dieser Variante nicht.

## Funktionsweise
Die Task-Map zeigt nur beobachtbare Ereignisse: Anfrage angenommen, lokales Modell arbeitet, Antwort empfangen oder Fehler. Sie zeigt keine verborgenen Gedanken des Modells. XTREE erkennt installierte Modelle automatisch und wählt anhand der Modellgröße das stärkste installierte Modell aus. Antworten werden live gestreamt; Ollama hält das verwendete Modell zehn Minuten geladen, damit Folgeanfragen schneller starten.

## Voraussetzungen
Windows 10/11, Python 3 und Ollama. Keine zusätzlichen Python-Pakete, Domain, Cloud-Dienste oder monatlichen Kosten erforderlich. Das Setup benötigt eine Internetverbindung nur zum Herunterladen von XTREE selbst.


## Aufgaben-Agent
Neben dem normalen Chat gibt es **Agent starten**. XTREE zerlegt einen Auftrag in Arbeitsschritte und führt erlaubte Aktionen nacheinander aus. Der Fortschritt erscheint live in der Task-Map; nach Abschluss verschwinden die Punkte nach einigen Sekunden wieder.

Der Agent kann:
- Dateien und Ordner im eigenen Ordner `workspace/` auflisten, lesen, erstellen und ändern
- im Web suchen
- Websites im Standardbrowser öffnen
- Browser, Rechner und Editor starten
- die lokale Uhrzeit abfragen

**Sicherheitsgrenzen:** XTREE darf nicht automatisch außerhalb von `workspace/` auf Dateien zugreifen, nichts löschen, keine Windows-Einstellungen ändern und keine beliebigen Shell-Befehle ausführen. Es installiert keine Programme. Diese Beschränkungen schützen deine Dateien und deinen Laptop.
