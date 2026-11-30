"""Free audio: edge-tts voices (optional, needs internet), synthesized SFX, mixing."""
import asyncio, os, subprocess, wave
import numpy as np

SR = 44100


def _env(n, a=0.005, r=0.1):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def _t(d): return np.arange(int(d * SR)) / SR


def sfx(name):
    rng = np.random.default_rng(1)
    if name == "pop":
        t = _t(.14); return np.sin(2 * np.pi * (900 - 4500 * t) * t) * np.exp(-t * 30) * .9
    if name == "whoosh":
        t = _t(.5); n = rng.normal(0, 1, len(t)); k = np.hanning(len(t))
        return np.convolve(n, np.ones(60) / 60, "same") * k * 1.8
    if name == "boing":
        t = _t(.5); return np.sin(2 * np.pi * (300 + 150 * np.sin(t * 40)) * t) * np.exp(-t * 6) * .7
    if name == "coin":
        t = _t(.35); return (np.sin(2 * np.pi * 1318 * t) + np.sin(2 * np.pi * 1760 * t) * (t > .08)) * np.exp(-t * 9) * .4
    if name == "thud":
        t = _t(.35); return np.sin(2 * np.pi * 60 * t) * np.exp(-t * 14) * 1.2 + rng.normal(0, .15, len(t)) * np.exp(-t * 40)
    if name == "ding":
        t = _t(.9); return np.sin(2 * np.pi * 1046 * t) * np.exp(-t * 4) * .6
    if name == "gasp":
        t = _t(.35); n = rng.normal(0, 1, len(t)); return np.convolve(n, np.ones(25) / 25, "same") * np.sin(np.pi * t / .35) ** 2 * 1.4
    if name == "sad":
        t = _t(1.2); f = 440 * np.exp(-t * .35); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.5) * .5
    if name == "fail":
        out = []
        for f, d in ((392, .25), (370, .25), (349, .25), (311, .7)):
            t = _t(d); out.append(np.sign(np.sin(2 * np.pi * f * t * (1 + .01 * np.sin(t * 40)))) * .25 * _env(len(t), .01, .08))
        return np.concatenate(out)
    if name == "tada":
        out = []
        for f, d in ((523, .12), (659, .12), (784, .5)):
            t = _t(d); out.append(np.sin(2 * np.pi * f * t) * _env(len(t), .005, .05) * .5)
        return np.concatenate(out)
    if name == "laugh":
        parts = []
        for i in range(5):
            t = _t(.14); f = 520 - i * 25
            parts.append(np.sin(2 * np.pi * f * t) * np.hanning(len(t)) * .4); parts.append(np.zeros(int(.08 * SR)))
        return np.concatenate(parts)
    if name == "knock":
        parts = []
        for i in range(3):
            t = _t(.1); parts.append(np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40)); parts.append(np.zeros(int(.12 * SR)))
        return np.concatenate(parts)
    raise ValueError(f"unknown sfx {name}; options: {', '.join(SFX_NAMES)}")


SFX_NAMES = ["pop", "whoosh", "boing", "coin", "thud", "ding", "gasp", "sad", "fail", "tada", "laugh", "knock"]


def gemini_tts(text, voice, path, style=""):
    """Natural AI voice via Google Gemini TTS (free tier key from aistudio.google.com).
    The key is read from the GEMINI_API_KEY environment variable. Writes a 24 kHz mono wav."""
    import base64, json, time, urllib.request, urllib.error
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key: raise RuntimeError("GEMINI_API_KEY is not set (free key: https://aistudio.google.com/apikey)")
    model = os.environ.get("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    prompt = (style + ": " if style else "") + text
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}).encode()
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": key})
            with urllib.request.urlopen(req, timeout=120) as r: d = json.load(r)
            pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with wave.open(path, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            return path
        except Exception as e:
            last = e; time.sleep(2 + 3 * i)
    raise RuntimeError(f"Gemini TTS failed: {last}")


def tts(text, voice, path, rate="+0%", pitch="+0Hz"):
    import edge_tts
    import time
    last = None
    for attempt in range(6):
        try:
            async def go():
                await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)
            asyncio.run(go())
            if os.path.getsize(path) > 0:
                return
        except Exception as e:  # the free endpoint is flaky; retry
            last = e
            time.sleep(1.0 + attempt)
    raise RuntimeError(f"edge-tts failed after retries: {last}")


VOICE_FX = ("highpass=f=90,"
            "equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3000:t=q:w=1:g=2.5,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150:makeup=2,"
            "loudnorm=I=-16:TP=-2:LRA=7")


def duck_curve(voice, hop=441, depth=0.3):
    """Gain for music/effects: lowered while the voice speaks, smooth edges."""
    m = len(voice) // hop
    if m == 0: return np.ones(len(voice))
    e = np.abs(voice[:m * hop]).reshape(m, hop).max(axis=1)
    g = np.where(e > 0.02, depth, 1.0)
    k = np.ones(9) / 9
    g = np.convolve(np.pad(g, 4, mode="edge"), k, mode="valid")
    return np.interp(np.arange(len(voice)), np.arange(m) * hop + hop / 2, g)


def limit(x, ceil=0.89):
    """Peak-safe: scale down if needed, never clip or soft-distort."""
    pk = np.max(np.abs(x)) if len(x) else 0
    return x * (ceil / pk) if pk > ceil else x


def polish(src, dst):
    """Make raw TTS sound less flat: warm EQ, gentle compression, tiny room."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", VOICE_FX, "-ar", str(SR), "-ac", "1", dst], check=True)
    return dst


def load_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def mouth_envelope(clip, fps, offset=0.1):
    """Per-video-frame mouth openness 0..1 from speech loudness (lip sync)."""
    hop = SR // fps
    n = len(clip) // hop
    if n == 0:
        return np.zeros(1), offset
    rms = np.sqrt(np.mean(clip[: n * hop].reshape(n, hop) ** 2, axis=1))
    ref = np.percentile(rms, 92) + 1e-9
    env = np.clip(rms / ref, 0, 1) ** 0.8
    env[env < 0.12] = 0
    sm = env.copy()  # light smoothing so the mouth does not flicker
    sm[1:] = 0.6 * env[1:] + 0.4 * env[:-1]
    return sm, offset


def duration(path):
    return len(load_audio(path)) / SR


def place(track, clip, at):
    i = int(at * SR)
    if i >= len(track): return
    n = min(len(clip), len(track) - i)
    track[i:i + n] += clip[:n]


def music_bed(total, mood="calm"):
    t = _t(total)
    chords = {"calm": [(220, 277, 330), (196, 247, 294), (175, 220, 262), (196, 247, 294)],
              "tense": [(110, 131, 165), (104, 123, 156)] * 2}[mood]
    out = np.zeros(len(t))
    seg = total / len(chords)
    for k, ch in enumerate(chords * int(np.ceil(total / (seg * len(chords))))):
        s, e = int(k * seg * SR), min(len(t), int((k + 1) * seg * SR))
        if s >= len(t): break
        tt = t[s:e]
        for f in ch: out[s:e] += np.sin(2 * np.pi * f * tt) * .03 * _env(e - s, .5, .5)
    return out


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.repeat((x * 32767).astype("<i2"), 2).tobytes())
