#!/usr/bin/env python3
"""XTREE local bridge: serves the UI and securely proxies chat to local Ollama."""
import json, os, secrets, time, threading, mimetypes, urllib.request, urllib.error, urllib.parse, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from http.cookies import SimpleCookie
from agent_engine import run_task, ACTIONS
BASE = Path(__file__).resolve().parent
CONFIG = BASE / "config.json"
if not CONFIG.exists():
    raise SystemExit("config.json fehlt. Bitte zuerst setup-windows.bat ausführen.")
cfg = json.loads(CONFIG.read_text(encoding="utf-8-sig"))
PASSWORD = str(cfg.get("password", ""))
if len(PASSWORD) < 16:
    raise SystemExit("XTREE-Passwort fehlt oder ist zu kurz. setup-windows.bat erneut ausführen.")
OLLAMA = "http://127.0.0.1:11434"
STATE_DIR = BASE / "data"
STATE_DIR.mkdir(exist_ok=True)
STATE_FILE = STATE_DIR / "sessions.json"
sessions = {}
histories = {}
attempts = {}
lock = threading.Lock()
try:
    saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    sessions = {str(k): float(v) for k, v in saved.get("sessions", {}).items()}
    histories = saved.get("histories", {})
except Exception:
    sessions, histories = {}, {}
def save_state():
    temp = STATE_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps({"sessions": sessions, "histories": histories}, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, STATE_FILE)

def choose_model(entries, prompt):
    """Choose an installed model by task intent and model metadata; never downloads models."""
    if not entries: raise ValueError("Keine installierten Ollama-Modelle gefunden.")
    text=str(prompt).lower()
    code=bool(re.search(r"(code|coding|python|javascript|typescript|html|css|programm|skript|debug|fehler im code|entwickle|software)",text))
    complex_task=bool(re.search(r"(analy[sz]|erklär|beweis|mathe|mathematik|strategie|vergleich|plan|projekt|aufgab|agent|recherch|ausführlich|schwierig|komplex|warum|entwickl|erstelle|übersetz|schreib|zusammenfass)",text))
    quick=not code and not complex_task and len(text)<180
    def size(item):
        details=item.get("details",{}) or {}
        raw=str(details.get("parameter_size","")).upper()
        match=re.search(r"(\d+(?:\.\d+)?)\s*([BM])",raw)
        if match: return float(match.group(1))*(1_000_000_000 if match.group(2)=="B" else 1_000_000)
        return int(item.get("size",0))
    def score(item):
        name=str(item.get("name","")).lower()
        value=size(item)
        if code and any(k in name for k in ("coder","code","starcoder","codestral","deepseek-coder")): value*=2.5
        if not code and any(k in name for k in ("coder","code","starcoder","codestral")): value*=0.75
        if any(k in name for k in ("instruct","chat")): value*=1.08
        if quick: value=1_000_000_000_000/(max(value,1)**0.35)
        return value
    return max(entries,key=score)["name"]

def ollama(path, payload=None, timeout=300):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(OLLAMA + path, data=data, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))
class Handler(BaseHTTPRequestHandler):
    server_version = "XTREE/1.0"
    def log_message(self, fmt, *args):
        print("[XTREE] " + (fmt % args))
    def send_json(self, code, obj, cookie=None):
        raw = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(raw)))
        if cookie: self.send_header("Set-Cookie", cookie)
        self.send_header("X-Content-Type-Options","nosniff"); self.end_headers(); self.wfile.write(raw)
    def body(self):
        size = int(self.headers.get("Content-Length","0"))
        if size < 1 or size > 100000: raise ValueError("Ungültige Anfragegröße.")
        return json.loads(self.rfile.read(size))
    def session_key(self):
        auth = self.headers.get("Authorization","")
        key = auth[7:] if auth.startswith("Bearer ") else ""
        if not key:
            jar = SimpleCookie()
            try: jar.load(self.headers.get("Cookie", ""))
            except Exception: pass
            if "xtree_session" in jar: key = jar["xtree_session"].value
        if not key: return None
        with lock:
            expiry = sessions.get(key, 0)
            if expiry < time.time():
                sessions.pop(key, None); histories.pop(key, None); save_state(); return None
            sessions[key] = time.time() + 30*24*3600
            histories.setdefault(key, {})
            save_state()
            return key
    def authorized(self):
        return self.session_key() is not None
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            try: raw=(BASE/"index.html").read_bytes()
            except OSError: return self.send_error(404)
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(raw)))
            self.send_header("X-Content-Type-Options","nosniff"); self.end_headers(); self.wfile.write(raw); return
        if self.path == "/ai-pro":
            self.send_response(302); self.send_header("Location","/ai-pro/"); self.end_headers(); return
        if self.path.startswith("/ai-pro/"):
            if not self.authorized(): return self.send_json(401,{"error":"Bitte zuerst in XTREE anmelden."})
            root = (BASE / "modules" / "ai-pro").resolve()
            rel = urllib.parse.unquote(self.path[len("/ai-pro/"):]).split("?",1)[0]
            if not rel: rel = "index.html"
            target = (root / rel).resolve()
            if not target.is_relative_to(root) or not target.is_file(): return self.send_error(404)
            try: raw = target.read_bytes()
            except OSError: return self.send_error(404)
            mime = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
            self.send_response(200); self.send_header("Content-Type",mime + ("; charset=utf-8" if mime.startswith(("text/","application/javascript","application/json")) else ""))
            self.send_header("Cache-Control","no-store"); self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        if not self.authorized(): return self.send_json(401,{"error":"Bitte anmelden."})
        route = urllib.parse.urlparse(self.path)
        if route.path == "/api/plugins":
            plugins=[
              {"name":name.replace("_"," ").title(),"description":description,"enabled":True}
              for name,description in ACTIONS.items()
            ]
            return self.send_json(200,{"plugins":plugins})
        if route.path == "/api/history":
            model = urllib.parse.parse_qs(route.query).get("model", [""])[0]
            key = self.session_key()
            with lock:
                items = list(histories.get(key, {}).get(model, []))
            return self.send_json(200, {"messages": items})
        if route.path == "/api/models":
            try:
                result=ollama("/api/tags",timeout=10)
                entries=[m for m in result.get("models",[]) if m.get("name")]
                models=[m["name"] for m in entries]
                def model_score(item):
                    details=item.get("details",{}) or {}
                    raw=str(details.get("parameter_size",""))
                    match=re.search(r"(\d+(?:\.\d+)?)\s*([BM])",raw.upper())
                    if match:
                        return float(match.group(1)) * (1_000_000_000 if match.group(2)=="B" else 1_000_000)
                    return int(item.get("size",0))
                best=max(entries,key=model_score)["name"] if entries else ""
                preferred=best
                return self.send_json(200,{"models":models,"default_model":preferred,"best_model":best})
            except Exception as e: return self.send_json(503,{"error":"Ollama nicht erreichbar. Starte Ollama auf dem Laptop. Details: "+str(e)[:180]})
        return self.send_json(404,{"error":"Nicht gefunden."})
    def do_POST(self):
        try: data=self.body()
        except Exception as e: return self.send_json(400,{"error":str(e)})
        if self.path == "/api/login":
            ip=self.client_address[0]; now=time.time()
            with lock:
                recent=[t for t in attempts.get(ip,[]) if now-t<600]
                if len(recent)>=8:
                    attempts[ip]=recent; return self.send_json(429,{"error":"Zu viele Versuche. Bitte 10 Minuten warten."})
                attempts[ip]=recent+[now]
            import hmac
            if not hmac.compare_digest(str(data.get("password","")),PASSWORD):
                return self.send_json(401,{"error":"Passwort stimmt nicht."})
            key=secrets.token_urlsafe(32)
            with lock:
                sessions[key]=time.time()+30*24*3600
                histories[key]={}
                save_state()
            return self.send_json(200,{"token":key},f"xtree_session={key}; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000")
        if not self.authorized(): return self.send_json(401,{"error":"Sitzung abgelaufen. Bitte neu anmelden."})
        if self.path == "/api/agent":
            task=str(data.get("task","")).strip()
            if not task or len(task)>6000: return self.send_json(400,{"error":"Aufgabe fehlt oder ist zu lang."})
            try:
                available=ollama("/api/tags",timeout=10).get("models",[])
                entries=[m for m in available if m.get("name")]
                if not entries: return self.send_json(503,{"error":"Keine installierten Ollama-Modelle gefunden."})
                requested=str(data.get("model","")).strip()
                model=requested if requested in {m.get("name") for m in entries} else choose_model(entries,task)
                session_key=self.session_key()
                self.send_response(200)
                self.send_header("Content-Type","application/x-ndjson; charset=utf-8")
                self.send_header("Cache-Control","no-store")
                self.send_header("X-Content-Type-Options","nosniff")
                self.end_headers()
                self.wfile.write((json.dumps({"type":"start","model":model},ensure_ascii=False)+"\n").encode()); self.wfile.flush()
                with lock:
                    history=histories.setdefault(session_key,{}).setdefault("agent",[])
                    history.append({"role":"user","content":task})
                    if len(history)>40: del history[:-40]
                    save_state()
                final_text=""
                try:
                    for event in run_task(model,task):
                        if event.get("type")=="done": final_text=event.get("text","")
                        self.wfile.write((json.dumps(event,ensure_ascii=False)+"\n").encode())
                        self.wfile.flush()
                    with lock:
                        histories[session_key]["agent"].append({"role":"assistant","content":final_text})
                        save_state()
                except Exception as e:
                    self.wfile.write((json.dumps({"type":"error","text":str(e)[:300]},ensure_ascii=False)+"\n").encode()); self.wfile.flush()
                return
            except urllib.error.URLError as e: return self.send_json(503,{"error":"Ollama ist nicht erreichbar: "+str(e)[:160]})
            except Exception as e: return self.send_json(500,{"error":"Agentenfehler: "+str(e)[:180]})
        if self.path == "/api/chat":
            message=str(data.get("message","")).strip()
            if not message or len(message)>12000: return self.send_json(400,{"error":"Nachricht fehlt oder ist zu lang."})
            try:
                available=ollama("/api/tags",timeout=10).get("models",[])
                entries=[m for m in available if m.get("name")]
                if not entries: return self.send_json(503,{"error":"Keine installierten Ollama-Modelle gefunden."})
                requested=str(data.get("model","")).strip()
                model=requested if requested in {m.get("name") for m in entries} else choose_model(entries,message)
                session_key=self.session_key()
                with lock:
                    history=histories.setdefault(session_key,{}).setdefault(model,[])
                    history.append({"role":"user","content":message})
                    if len(history)>40: del history[:-40]
                    messages=[{"role":"system","content":"Du bist XTREE. Antworte auf Deutsch, wenn der Nutzer Deutsch schreibt. Wenn du Code erstellst, liefere immer den vollständigen, direkt nutzbaren Code in einem Markdown-Codeblock mit passender Sprachkennung. Keine ausgelassenen Teile oder Platzhalter, außer der Nutzer verlangt ausdrücklich ein Beispiel."}]+list(history)
                    save_state()
                req=urllib.request.Request(
                    OLLAMA+"/api/chat",
                    data=json.dumps({"model":model,"messages":messages,"stream":True,"keep_alive":"10m"}).encode(),
                    headers={"Content-Type":"application/json"}
                )
                try:
                    upstream=urllib.request.urlopen(req,timeout=300)
                    self.send_response(200)
                    self.send_header("Content-Type","application/x-ndjson; charset=utf-8")
                    self.send_header("Cache-Control","no-store")
                    self.send_header("X-Content-Type-Options","nosniff")
                    self.end_headers()
                    self.wfile.write((json.dumps({"xtree_model":model},ensure_ascii=False)+"\n").encode())
                    self.wfile.flush()
                    answer=[]
                    for line in upstream:
                        if not line.strip(): continue
                        try:
                            part=json.loads(line.decode("utf-8"))
                            piece=part.get("message",{}).get("content","")
                            if piece: answer.append(piece)
                            self.wfile.write(line)
                            self.wfile.flush()
                            if part.get("done"): break
                        except (ValueError,UnicodeDecodeError):
                            continue
                    upstream.close()
                    with lock:
                        histories[session_key][model].append({"role":"assistant","content":"".join(answer)})
                        save_state()
                    return
                except Exception:
                    with lock:
                        current=histories.get(session_key,{}).get(model,[])
                        if current and current[-1].get("role")=="user": current.pop()
                        save_state()
                    raise
            except urllib.error.URLError as e: return self.send_json(503,{"error":"Ollama ist nicht erreichbar. Läuft Ollama auf dem Laptop? "+str(e)[:160]})
            except Exception as e:
                try: return self.send_json(500,{"error":"Lokale KI-Anfrage fehlgeschlagen: "+str(e)[:180]})
                except Exception: return
        return self.send_json(404,{"error":"Nicht gefunden."})
if __name__ == "__main__":
    print("XTREE ist im lokalen Netzwerk auf Port 8765 erreichbar.")
    print("Ollama bleibt ausschließlich lokal auf 127.0.0.1:11434.")
    ThreadingHTTPServer(("0.0.0.0",8765),Handler).serve_forever()
