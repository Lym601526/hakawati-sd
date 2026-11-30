"""Run once by START_HAKAWATI.bat: puts an ffmpeg.exe next to python and checks everything is ready."""
import os, shutil, sys

ok = True
for mod in ("cairo", "PIL", "numpy", "edge_tts", "arabic_reshaper", "bidi"):
    try:
        __import__(mod)
    except Exception as e:
        ok = False
        print("[X] missing python package:", mod, "-", e)

try:
    import imageio_ffmpeg
    src = imageio_ffmpeg.get_ffmpeg_exe()
    dst = os.path.join(os.path.dirname(sys.executable), "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
    if not os.path.exists(dst):
        shutil.copyfile(src, dst)
    print("[OK] ffmpeg ready:", dst)
except Exception as e:
    ok = False
    print("[X] ffmpeg could not be prepared:", e)

wf = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
if os.name == "nt":
    fonts = [n for n in ("tahomabd.ttf", "arialbd.ttf", "segoeuib.ttf") if os.path.exists(os.path.join(wf, n))]
    print("[OK] caption font:" if fonts else "[X] no Arabic caption font found in", fonts[0] if fonts else wf)
    ok = ok and bool(fonts)
sys.exit(0 if ok else 1)
