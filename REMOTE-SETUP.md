# XTREE Remote Setup (ohne eigene Domain)

XTREE nutzt GitHub Pages als Oberfläche, einen Cloudflare Worker als festen Relay-Endpunkt und einen Quick Tunnel zum Windows-PC. Der PC führt weiterhin Ollama lokal aus. Der PC muss eingeschaltet sein und `start-xtree.bat` muss laufen.

## Einmalige Einrichtung

1. Lade das ZIP dieses Repositorys herunter und entpacke es auf dem Windows-PC.
2. Starte `setup-windows.bat`. Es legt dein lokales XTREE-Passwort und einen geheimen Relay-Schlüssel an.
3. Öffne die lokale Datei `relay-key.txt` und kopiere ihren Inhalt.
4. Öffne das [Cloudflare Dashboard](https://dash.cloudflare.com/).
5. Gehe zu **Workers & Pages → xtree-relay → Settings → Variables and Secrets**.
6. Füge ein **Secret** hinzu:
   - Name: `RELAY_KEY`
   - Value: der Inhalt von `relay-key.txt`
7. Speichere und deploye die neue Worker-Version.
8. Starte auf dem PC `start-xtree.bat`. Falls nötig, installiert das Skript cloudflared über winget, startet den Tunnel und registriert ihn beim Relay.

## GitHub Pages aktivieren

Falls Pages noch nicht aktiviert ist:

1. Öffne **Settings → Pages** in diesem GitHub-Repository.
2. Unter **Build and deployment** wähle **Deploy from a branch**.
3. Wähle Branch **main** und Ordner **/(root)** und speichere.
4. Öffne anschließend: https://hoffmannerik1-eng.github.io/Xtree/

## Danach

- Auf dem Tablet immer dieselbe GitHub-Pages-Adresse öffnen.
- Bei Mobilfunk oder fremdem WLAN funktioniert es ebenfalls.
- Der PC muss eingeschaltet sein, Ollama muss laufen und das Startfenster muss offen bleiben.
- Der Quick-Tunnel-Link kann sich beim Neustart ändern; das Startskript registriert den neuen Link automatisch. Die GitHub-Pages-Adresse bleibt gleich.
- XTREE wählt im AUTO-Modus anhand der Aufgabe ein passendes bereits installiertes Ollama-Modell. Es lädt keine Modelle automatisch herunter.

## Sicherheit

- Lade `config.json` und `relay-key.txt` niemals in GitHub hoch und teile sie nicht.
- Das XTREE-Passwort schützt die Anmeldung. Der Relay-Schlüssel schützt die Registrierung deines PCs beim Relay.
- XTREEs lokale Dateiaktionen bleiben auf den Ordner `workspace` begrenzt.
