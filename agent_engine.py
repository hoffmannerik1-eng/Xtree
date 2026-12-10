"""Safe, local XTREE task agent. All file operations are confined to ./workspace."""
import json, os, re, subprocess, sys, time, urllib.parse, urllib.request, webbrowser
from pathlib import Path

BASE = Path(__file__).resolve().parent
WORKSPACE = (BASE / "workspace").resolve()
WORKSPACE.mkdir(exist_ok=True)
OLLAMA = "http://127.0.0.1:11434"

def _safe_path(value):
    p = (WORKSPACE / str(value or ".")).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError("Zugriff außerhalb des XTREE-Arbeitsordners ist gesperrt.")
    return p

def _search(query):
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 XTREE/1.0"})
    with urllib.request.urlopen(req, timeout=12) as r:
        html = r.read(350000).decode("utf-8", "replace")
    links = re.findall(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', html, re.I|re.S)
    snippets = re.findall(r'<a[^>]+class="result__snippet"[^>]*>(.*?)</a>', html, re.I|re.S)
    clean = lambda s: re.sub(r"<[^>]+>", "", s).replace("&amp;","&").replace("&quot;",'"')
    return [{"url":clean(u), "title":clean(t), "snippet":clean(snippets[i]) if i<len(snippets) else ""} for i,(u,t) in enumerate(links[:5])]

def execute(action, args):
    if action == "list_files":
        p = _safe_path(args.get("path", "."))
        if not p.exists(): return {"items":[]}
        return {"items":[{"name":x.name,"type":"folder" if x.is_dir() else "file"} for x in sorted(p.iterdir())[:100]]}
    if action == "read_file":
        p = _safe_path(args.get("path"))
        if not p.is_file(): raise ValueError("Datei nicht gefunden.")
        if p.stat().st_size > 200000: raise ValueError("Datei ist für die Vorschau zu groß.")
        return {"content":p.read_text(encoding="utf-8", errors="replace")[:30000]}
    if action == "write_file":
        p = _safe_path(args.get("path"))
        if p.suffix.lower() in {".bat",".cmd",".ps1",".exe",".dll",".com",".msi"}:
            raise ValueError("Ausführbare Dateien und Skripte dieser Art darf XTREE nicht automatisch erstellen.")
        p.parent.mkdir(parents=True, exist_ok=True)
        content = str(args.get("content",""))
        if len(content)>100000: raise ValueError("Dateiinhalt ist zu groß.")
        p.write_text(content, encoding="utf-8")
        return {"saved":str(p.relative_to(WORKSPACE))}
    if action == "create_folder":
        p = _safe_path(args.get("path"))
        p.mkdir(parents=True, exist_ok=True)
        return {"created":str(p.relative_to(WORKSPACE))}
    if action == "search_web":
        return {"results":_search(str(args.get("query","")))}
    if action == "open_website":
        url = str(args.get("url","")).strip()
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme not in ("http","https") or not parsed.netloc: raise ValueError("Nur vollständige HTTP/HTTPS-Adressen sind erlaubt.")
        webbrowser.open(url)
        return {"opened":url}
    if action == "open_app":
        app = str(args.get("app","")).lower()
        allowed = {"browser":None, "calculator":"calc.exe", "notepad":"notepad.exe"}
        if app not in allowed: raise ValueError("Erlaubte Programme: browser, calculator, notepad.")
        if app == "browser": webbrowser.open("about:blank")
        else: subprocess.Popen([allowed[app]], shell=False)
        return {"opened":app}
    if action == "google_maps_route":
        origin = str(args.get("origin", "")).strip()
        destination = str(args.get("destination", "")).strip()
        mode = str(args.get("mode", "driving")).lower()
        if not destination: raise ValueError("Bitte gib ein Ziel für die Route an.")
        if mode not in {"driving", "walking", "bicycling", "transit"}: mode = "driving"
        params = {"api": "1", "destination": destination, "travelmode": mode}
        if origin: params["origin"] = origin
        url = "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(params)
        return {"google_maps_url": url, "origin": origin or "Startpunkt in Google Maps wählen", "destination": destination, "mode": mode}
    if action == "get_time":
        return {"local_time":time.strftime("%Y-%m-%d %H:%M:%S")}
    raise ValueError("Unbekannte oder nicht erlaubte Aktion: "+str(action))

ACTIONS = {
 "list_files":"Dateien und Ordner im XTREE-Arbeitsordner auflisten. args: path",
 "read_file":"Eine Textdatei im XTREE-Arbeitsordner lesen. args: path",
 "write_file":"Eine Textdatei im XTREE-Arbeitsordner erstellen oder überschreiben. args: path, content",
 "create_folder":"Einen Ordner im XTREE-Arbeitsordner erstellen. args: path",
 "search_web":"Im Internet suchen. args: query",
 "open_website":"Eine Website im Standardbrowser öffnen. args: url",
 "open_app":"Nur browser, calculator oder notepad öffnen. args: app",
 "google_maps_route":"Google-Maps-Route als Link erstellen. args: origin (optional), destination, mode (driving/walking/bicycling/transit)",
 "get_time":"Lokale Uhrzeit abfragen. args: {}"
}

def run_task(model, task):
    messages = [
      {"role":"system","content":(
       "Du bist XTREE, ein lokaler Aufgaben-Agent. Arbeite die Nutzeraufgabe in kleinen Schritten ab. "
       "Antworte IMMER exakt als JSON-Objekt mit Feldern action,args,status,final. "
       "Wähle action aus: "+", ".join(ACTIONS)+", done. "
       "Bei einer Aktion: action ist der Aktionsname, args ein Objekt, status eine kurze sichtbare Statusmeldung, final leer. "
       "Wenn fertig: action='done', final enthält das Ergebnis. "
       "Nutze nur die erlaubten Aktionen. Schreibe Dateien nur in den Arbeitsordner 'workspace'. "
       "Keine Befehlszeilen, keine Shell-Kommandos, keine Löschungen, keine Systemänderungen, keine Passwörter. Für Routen nutze google_maps_route und gib den zurückgegebenen Google-Maps-Link im finalen Ergebnis aus. "
       "Erfinde keine Tool-Ergebnisse. Nach jedem Tool-Ergebnis entscheide den nächsten Schritt. "
       "Wenn die Aufgabe Code verlangt, liefere im finalen Ergebnis den vollständigen Code in einem Markdown-Codeblock mit Sprachkennung, ohne Auslassungen. Gib keine verborgenen Gedankengänge aus; status ist nur eine kurze Fortschrittsmeldung."
      )},
      {"role":"user","content":task}
    ]
    for step in range(10):
        payload={"model":model,"messages":messages,"stream":False,"format":"json","options":{"temperature":0.2}}
        req=urllib.request.Request(OLLAMA+"/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=240) as r: result=json.loads(r.read().decode())
        raw=result.get("message",{}).get("content","{}")
        try: decision=json.loads(raw)
        except Exception: raise RuntimeError("Das Modell hat keinen gültigen Aktionsplan geliefert: "+raw[:300])
        action=decision.get("action","done")
        status=str(decision.get("status","Arbeite an deiner Aufgabe."))[:180]
        if action=="done":
            yield {"type":"done","text":str(decision.get("final","Aufgabe abgeschlossen."))[:5000]}
            return
        if action not in ACTIONS:
            yield {"type":"error","text":"Das Modell hat eine nicht erlaubte Aktion angefordert."}
            return
        yield {"type":"step","text":status,"action":action}
        try:
            result_data=execute(action,decision.get("args") or {})
            messages.append({"role":"assistant","content":raw})
            messages.append({"role":"user","content":"TOOL_RESULT "+json.dumps(result_data,ensure_ascii=False)[:12000]})
            yield {"type":"result","text":status,"action":action}
        except Exception as e:
            messages.append({"role":"assistant","content":raw})
            messages.append({"role":"user","content":"TOOL_ERROR "+str(e)[:1000]+". Wähle eine sichere Alternative oder beende mit einer Erklärung."})
            yield {"type":"warning","text":str(e)[:300]}
    yield {"type":"done","text":"XTREE hat das Schrittlimit erreicht. Bitte prüfe den bisherigen Fortschritt und gib gegebenenfalls einen Folgeauftrag."}
