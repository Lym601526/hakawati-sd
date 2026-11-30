"""Local web UI for Hakawati SD. Free, offline except the voice service. Standard library only."""
import json, os, subprocess, sys, threading, time, uuid, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.expanduser("~"), "hakawati-videos")
JOBS = {}

VOICES = [
    ("gemini:Charon", "Natural AI (Gemini) - Charon, male (needs free key)"),
    ("gemini:Sadaltager", "Natural AI (Gemini) - Sadaltager, male (needs free key)"),
    ("gemini:Alnilam", "Natural AI (Gemini) - Alnilam, male (needs free key)"),
    ("gemini:Kore", "Natural AI (Gemini) - Kore, female (needs free key)"),
    ("ar-EG-ShakirNeural", "Arabic (Egypt) male - Shakir"),
    ("ar-EG-SalmaNeural", "Arabic (Egypt) female - Salma"),
    ("ar-SA-HamedNeural", "Arabic (Saudi) male - Hamed"),
    ("ar-SA-ZariyahNeural", "Arabic (Saudi) female - Zariyah"),
    ("en-US-GuyNeural", "English (US) male - Guy"),
    ("en-US-JennyNeural", "English (US) female - Jenny"),
    ("en-GB-RyanNeural", "English (UK) male - Ryan"),
    ("en-GB-SoniaNeural", "English (UK) female - Sonia"),
]

MOODS = {  # mood -> pose, expr, fx, sfx
    "neutral": ("talk", "neutral", None, []),
    "happy": ("cheer", "happy", "sparkle", ["pop"]),
    "laugh": ("laugh", "laugh", None, ["laugh"]),
    "sad": ("sad", "sad", None, ["sad"]),
    "cry": ("cry", "cry", None, []),
    "angry": ("angry", "angry", "anger", []),
    "shock": ("shock", "shock", "exclaim", ["gasp"]),
    "think": ("think", "think", "question", []),
    "smug": ("talk", "smug", None, []),
    "worried": ("talk", "sweat", None, []),
}


def story_from_form(f):
    chars = f["characters"][:4]
    n = len(chars)
    xs = [0.5] if n == 1 else [0.22 + 0.56 * i / (n - 1) for i in range(n)]
    names = {}
    actors = {}
    voices = {}
    for i, c in enumerate(chars):
        key = "c%d" % i
        names[c["name"].strip()] = key
        actors[key] = {"x": xs[i], "face": 1 if xs[i] < 0.5 or (n == 1) else -1,
                       "accessory": c.get("accessory") or "hair"}
        voices[key] = c.get("voice") or VOICES[0][0]
    beats = [{"dur": 1.2, "actors": {k: {"pose": "stand", "expr": "neutral"} for k in actors}}]
    for ln in f["lines"]:
        who = names.get(ln["who"].strip(), "c0")
        text = ln["text"].strip()
        if not text: continue
        pose, expr, fxn, sfx = MOODS.get(ln.get("mood", "neutral"), MOODS["neutral"])
        z = 1.15 if n > 1 else 1.1
        b = {"say": text, "who": who,
             "actors": {k: ({"pose": pose, "expr": expr} if k == who else {"pose": "stand", "expr": "neutral"}) for k in actors},
             "camera": {"zoom": z, "x": min(max(actors[who]["x"], 0.5 / z), 1 - 0.5 / z), "y": 0.55}}
        if fxn: b["fx"] = fxn
        if sfx: b["sfx"] = sfx
        beats.append(b)
    beats.append({"dur": 1.0, "camera": {"zoom": 1.0, "x": 0.5, "y": 0.5}})
    return {"title": f.get("title", "Story"), "scene": f.get("scene", "office"), "voice": voices["c0"],
            "voices": voices, "music": f.get("music") or None, "actors": actors, "beats": beats}


def run_job(jid, form):
    job = JOBS[jid]
    try:
        os.makedirs(OUT, exist_ok=True)
        story = story_from_form(form)
        for ln, b in zip([l for l in form["lines"] if l["text"].strip()], [b for b in story["beats"] if "say" in b]):
            if ln.get("audio"):   # uploaded recording (base64 data URL)
                import base64
                raw = base64.b64decode(ln["audio"].split(",", 1)[-1])
                ap = os.path.join(OUT, "%s_%s.bin" % (jid, uuid.uuid4().hex[:6]))
                open(ap, "wb").write(raw); b["audio"] = ap
        if not any("say" in b for b in story["beats"]): raise ValueError("no lines")
        sp = os.path.join(OUT, jid + ".json")
        json.dump(story, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        outp = os.path.join(OUT, jid + ".mp4")
        cmd = [sys.executable, "-m", "hakawati", "render", sp, "-o", outp]
        if form.get("preview"): cmd.append("--preview")
        env = dict(os.environ)
        if form.get("gemini_key"): env["GEMINI_API_KEY"] = form["gemini_key"].strip()   # kept in memory only
        p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=0)
        buf = b""
        while True:
            ch = p.stdout.read(1)
            if not ch: break
            buf += ch
            if ch == b"%":
                try: job["progress"] = int(buf.split(b"%")[-2][-3:].strip() or 0)
                except Exception: pass
                tail = buf.decode("utf-8", "ignore")
                digits = "".join(c for c in tail[-5:-1] if c.isdigit())
                if digits: job["progress"] = int(digits)
        p.wait()
        if p.returncode != 0 or not os.path.exists(outp):
            job["error"] = buf.decode("utf-8", "ignore")[-400:] or "render failed"
            job["status"] = "error"
        else:
            job["status"] = "done"; job["progress"] = 100
    except Exception as e:
        job["status"] = "error"; job["error"] = str(e)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, body, ctype="application/json"):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str): body = body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        self.path = self.path.split("?")[0]
        if self.path in ("/", "/index.html"):
            html = open(os.path.join(HERE, "web", "index.html"), encoding="utf-8").read()
            from . import scenes, rig
            cfg = {"voices": VOICES, "moods": list(MOODS), "scenes": list(scenes.SCENES), "acc": list(rig.ACCESSORIES)}
            return self._send(200, html.replace("__CONFIG__", json.dumps(cfg)), "text/html; charset=utf-8")
        if self.path.startswith("/api/job/"):
            j = JOBS.get(self.path.split("/")[-1])
            return self._send(200 if j else 404, j or {"error": "unknown"})
        if self.path.startswith("/video/"):
            name = os.path.basename(self.path.split("?")[0])
            fp = os.path.join(OUT, name)
            if name.endswith(".mp4") and os.path.exists(fp):
                data = open(fp, "rb").read()
                self.send_response(200); self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Content-Disposition", "inline; filename=hakawati.mp4"); self.end_headers()
                return self.wfile.write(data)
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path == "/api/render":
            try:
                form = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
                jid = uuid.uuid4().hex[:10]
                JOBS[jid] = {"status": "running", "progress": 0}
                threading.Thread(target=run_job, args=(jid, form), daemon=True).start()
                return self._send(200, {"id": jid})
            except Exception as e:
                return self._send(400, {"error": str(e)})
        self._send(404, {"error": "not found"})


def serve(port=8765, open_browser=True):
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    url = "http://127.0.0.1:%d" % port
    print("Hakawati SD is running at", url, "(Ctrl+C to stop). Videos are saved in", OUT)
    if open_browser: threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
