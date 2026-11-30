import json, os, subprocess, sys, tempfile

def test_silent_render():
    story = {"scene": "garden", "actors": {"a": {"x": 0.5}},
             "beats": [{"dur": 0.6, "actors": {"a": {"pose": "cheer", "expr": "happy"}}, "fx": "sparkle"}]}
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.json"); json.dump(story, open(p, "w"))
    out = os.path.join(d, "o.mp4")
    subprocess.check_call([sys.executable, "-m", "hakawati", "render", p, "-o", out, "--no-tts", "--preview"])
    assert os.path.getsize(out) > 1000
