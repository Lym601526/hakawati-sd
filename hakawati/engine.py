"""Story JSON -> mp4."""
import json, math, os, subprocess, sys, tempfile, hashlib
import cairo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import audio, rig, scenes, fx

ARABIC_FONT = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
LATIN_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ease(k):
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


def _font(size, text):
    import glob
    cands = []
    if any("\u0600" <= c <= "\u06ff" for c in text):
        cands += [ARABIC_FONT] + glob.glob("/usr/share/fonts/**/NotoSansArabic*Bold*.ttf", recursive=True) + glob.glob("/usr/share/fonts/**/NotoSansArabic*.ttf", recursive=True)
    cands += [LATIN_FONT] + glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True)
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def caption_image(text, W, H):
    S = W / 720 if H >= W else H / 1280 * 1.45
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    size = int(54 * S)
    f = _font(size, text)
    kw = dict(direction="rtl", language="ar") if any("\u0600" <= c <= "\u06ff" for c in text) else {}
    # wrap
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        try:
            wd = d.textlength(t, font=f, **kw)
        except Exception:
            wd = d.textlength(t, font=f)
        if wd > W - 120 * S and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    y = int(H * 0.80)
    for ln in lines:
        try: wd = d.textlength(ln, font=f, **kw)
        except Exception: wd = d.textlength(ln, font=f)
        x = (W - wd) / 2
        d.text((x, y), ln, font=f, fill=(255, 255, 255, 255), stroke_width=max(2, int(7 * S)), stroke_fill=(0, 0, 0, 255), **kw)
        y += size + int(14 * S)
    return img


def _to_surface(arr_rgba):
    h, w, _ = arr_rgba.shape
    b = np.ascontiguousarray(arr_rgba[:, :, [2, 1, 0, 3]])
    a = b[:, :, 3:4].astype(np.float32) / 255
    b[:, :, :3] = (b[:, :, :3] * a).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_ARGB32, w, h), b


def build(story_path, out_path, voice_override=None, no_tts=False, preview=False, workdir=None):
    story = json.load(open(story_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(story_path))
    W, H = story.get("size", [720, 1280])
    FPS = story.get("fps", 30)
    if preview: W, H, FPS = W // 2 // 2 * 2, H // 2 // 2 * 2, 15
    S = W / 720 if H >= W else H / 1280 * 1.45   # landscape (16:9): scale by height
    voice = voice_override or story.get("voice", "ar-EG-ShakirNeural")
    voices = story.get("voices", {})
    work = workdir or tempfile.mkdtemp(prefix="hakawati_")
    os.makedirs(work, exist_ok=True)

    # ---------- timeline ----------
    beats, t0 = story["beats"], 0.0
    _cur = story.get("scene", "office")   # a scene switch stays until the next switch
    for _b in beats:
        if _b.get("scene"): _cur = _b["scene"]
        else: _b["scene"] = _cur
    tl = []
    for i, b in enumerate(beats):
        dur = float(b.get("dur", 2.0))
        clip = None
        if b.get("audio"):
            # your own recording or any natural-voice file (wav/mp3/ogg/m4a): used as is, lip sync follows it
            clip = audio.load_audio(os.path.join(base, b["audio"]))
            pk = float(np.max(np.abs(clip))) if len(clip) else 0
            if pk > 0: clip = clip * (0.85 / pk)
            dur = max(dur, len(clip) / audio.SR + float(b.get("pad", 0.35)))
        elif b.get("say") and not no_tts and voices.get(b.get("who") or "", voice).startswith("gemini:"):
            v = voices.get(b.get("who") or "", voice)
            key = hashlib.md5((b["say"] + v + b.get("style", "")).encode()).hexdigest()[:12]
            p = os.path.join(work, f"gem_{key}.wav")
            if not os.path.exists(p) or os.path.getsize(p) < 500:
                audio.gemini_tts(b["say"], v.split(":", 1)[1], p, b.get("style", ""))
            clip = audio.load_audio(p)
            pk = float(np.max(np.abs(clip))) if len(clip) else 0
            if pk > 0: clip = clip * (0.85 / pk)
            dur = max(dur, len(clip) / audio.SR + float(b.get("pad", 0.35)))
        elif b.get("say") and not no_tts:
            sp = b.get("who") or ""
            v = voices.get(sp, voice)
            key = hashlib.md5((b["say"] + v + b.get("rate", "")).encode()).hexdigest()[:12]
            p = os.path.join(work, f"tts_{key}.mp3")
            if not os.path.exists(p) or os.path.getsize(p) < 500:
                audio.tts(b["say"], v, p, rate=b.get("rate", "+0%"), pitch=b.get("pitch", "+0Hz"))
            if story.get("voice_fx", True):
                pw = p[:-4] + ".polished.wav"
                if not os.path.exists(pw):
                    audio.polish(p, pw)
                p = pw
            clip = audio.load_audio(p)
            dur = max(dur, len(clip) / audio.SR + float(b.get("pad", 0.35)))
        env = audio.mouth_envelope(clip, FPS)[0] if (clip is not None and (b.get('say') or b.get('audio'))) else None
        tl.append(dict(b=b, t0=t0, t1=t0 + dur, clip=clip, env=env))
        t0 += dur
    total = t0 + float(story.get("tail", 0.5))

    # ---------- audio mix ----------
    n = int(total * audio.SR)
    voice = np.zeros(n + audio.SR); bed = np.zeros(n + audio.SR)
    for e in tl:
        if e["clip"] is not None: audio.place(voice, e["clip"], e["t0"] + 0.1)
        for s in e["b"].get("sfx", []):
            name, off = (s, 0.0) if isinstance(s, str) else (s[0], s[1])
            audio.place(bed, audio.sfx(name) * 0.8, e["t0"] + off)
    if story.get("music"):
        bed[:n] += audio.music_bed(total, story["music"])
    # duck music and effects under the voice so speech stays clear, no clipping
    duck = audio.duck_curve(voice[:n])
    bed[:n] *= duck
    track = voice[:n] * 1.0 + bed[:n] * 0.55
    audio.write_wav(os.path.join(work, "mix.wav"), audio.limit(track))
    wav = os.path.join(work, "mix.wav")

    # ---------- visuals ----------
    bgcache = {}
    def bg_surface(name):
        if name not in bgcache:
            rgb = scenes.paint(name, W, H, seed=story.get("seed", 7))
            rgba = np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
            bgcache[name] = _to_surface(rgba)
        return bgcache[name][0]
    caps = {}
    actors_def = story.get("actors", {})
    ground = H * float(story.get("ground", 0.80))
    cscale = float(story.get("char_scale", 1.25)) * S

    def state_at(i):
        """cumulative actor states at start of beat i."""
        st = {k: dict(pose="stand", expr="neutral", x=v.get("x", .5), face=v.get("face", 1)) for k, v in actors_def.items()}
        for j in range(i + 1):
            for k, v in tl[j]["b"].get("actors", {}).items():
                st.setdefault(k, dict(pose="stand", expr="neutral", x=.5, face=1)).update(v)
        return st

    states = [state_at(i) for i in range(len(tl))]
    cams = []
    cam = dict(zoom=1.0, x=.5, y=.5)
    for e in tl:
        cam = {**cam, **e["b"].get("camera", {})}
        cams.append(dict(cam))

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", wav, "-c:v", "libx264", "-profile:v", "baseline", "-level", "3.1", "-pix_fmt", "yuv420p", "-preset", "medium",
         "-crf", "18", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-shortest", out_path],
        stdin=subprocess.PIPE)
    n = int(total * FPS)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    idx = 0
    for f in range(n):
        t = f / FPS
        while idx < len(tl) - 1 and t >= tl[idx]["t1"]: idx += 1
        e = tl[idx]; b = e["b"]; lt = t - e["t0"]
        prev = states[idx - 1] if idx > 0 else states[0]
        cur = states[idx]
        trans = float(b.get("move", 0.5))
        k = ease(lt / trans) if trans > 0 else 1
        # camera
        pc = cams[idx - 1] if idx > 0 else cams[0]; cc = cams[idx]
        ck = ease(lt / float(b.get("cam_time", 0.8)))
        z = rig.lerp(pc["zoom"], cc["zoom"], ck); cx = rig.lerp(pc["x"], cc["x"], ck); cy = rig.lerp(pc["y"], cc["y"], ck)
        if b.get("zoom_drift"): z += b["zoom_drift"] * lt
        shake = float(b.get("shake", 0)) * max(0, 1 - lt / 0.7)
        sx = math.sin(t * 90) * 14 * shake * S; sy = math.cos(t * 77) * 14 * shake * S

        ctx.save()
        ctx.set_source_rgba(0, 0, 0, 1); ctx.paint()
        ctx.translate(W / 2 + sx, H / 2 + sy); ctx.scale(z, z); ctx.translate(-cx * W, -cy * H)
        bgname = b.get("scene") or story.get("scene", "office")
        ctx.set_source_surface(bg_surface(bgname), 0, 0); ctx.paint()
        anchor = (W * .5, H * .4)
        # draw actors sorted by ground order
        for name in sorted(cur.keys(), key=lambda a: cur[a].get("z", 0)):
            s1 = cur[name]; s0 = prev.get(name, s1)
            p0 = rig.POSES.get(s0["pose"], rig.POSES["stand"]); p1 = rig.POSES.get(s1["pose"], rig.POSES["stand"])
            pose = rig.blend_pose(p0, p1, k)
            x0, x1 = s0["x"] * W, s1["x"] * W
            x = rig.lerp(x0, x1, k)
            moving = abs(x1 - x0) > 4 and k < 1
            facing = s1.get("face", 1)
            if moving:
                facing = 1 if x1 > x0 else -1
                ph = t * 11
                pose = dict(pose)
                pose["ll"] = (30 * math.sin(ph), -20 * max(0, math.sin(ph + 1.2)))
                pose["rl"] = (-30 * math.sin(ph), -20 * max(0, -math.sin(ph + 1.2)))
                pose["la"] = (-28 * math.sin(ph), 12); pose["ra"] = (28 * math.sin(ph), -12)
                pose["torso"] = 6
            # squash on pose change
            sq = 1 + 0.07 * math.exp(-lt * 7) * math.sin(lt * 26) if lt < 0.8 else 1
            talking = bool(b.get("say") or b.get("audio")) and (b.get("who") == name) and lt < (e["t1"] - e["t0"] - 0.3)
            if talking and e.get("env") is not None:
                fi = int((lt - 0.1) * FPS)
                talking = float(e["env"][fi]) if 0 <= fi < len(e["env"]) else 0.0
            elif talking and no_tts:
                talking = True
            jy = 0
            if s1["pose"] in ("laugh", "cheer") : jy = -abs(math.sin(t * 9)) * 14 * S
            ctx.save()
            ctx.translate(x, ground + jy + (s1.get("dy", 0)) * S)
            ctx.scale(1, sq)
            ctx.translate(-x, -ground)
            tint = actors_def.get(name, {})
            rig.draw_character(ctx, x, ground, cscale * float(tint.get("scale", 1)), pose, expr=s1["expr"], t=t,
                               facing=facing, talking=talking, accessory=tint.get("accessory"),
                               color=tuple(tint.get("color", (.05, .05, .07, 1))))
            ctx.restore()
            if b.get("who") == name or anchor == (W * .5, H * .4):
                anchor = (x, ground - 330 * cscale / 1.25 * 1.0)
        for fxn in ([b["fx"]] if isinstance(b.get("fx"), str) else b.get("fx", [])):
            fx.draw_fx(ctx, fxn, lt, W, H, anchor)
        ctx.restore()
        # title card / caption overlay (not affected by camera)
        if story.get("captions", True) and b.get("say"):
            if idx not in caps:
                caps.clear()   # keep only the current caption: long episodes stay in constant memory
                ci = caption_image(b.get("caption", b["say"]), W, H)
                caps[idx] = _to_surface(np.asarray(ci))
            ctx.set_source_surface(caps[idx][0], 0, 0); ctx.paint()
        if b.get("flash"):
            fx.draw_fx(ctx, "flash", lt, W, H, anchor)
        fade = float(story.get("fade", 0.3))
        if t < fade: ctx.set_source_rgba(0, 0, 0, 1 - t / fade); ctx.paint()
        if t > total - fade: ctx.set_source_rgba(0, 0, 0, 1 - (total - t) / fade); ctx.paint()
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
        if f % (FPS * 2) == 0:
            print(f"\r{int(100 * f / n)}%", end="", file=sys.stderr, flush=True)
    ff.stdin.close(); ff.wait()
    print(f"\rdone: {out_path} ({total:.1f}s, {W}x{H}@{FPS})", file=sys.stderr)
    return out_path
