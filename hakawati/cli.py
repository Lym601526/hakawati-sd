import argparse, json, sys
from . import engine, rig, audio, scenes


def main(argv=None):
    ap = argparse.ArgumentParser(prog="hakawati", description="Free stickman story-video generator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="render a story JSON to mp4")
    r.add_argument("story"); r.add_argument("-o", "--out", default="out.mp4")
    r.add_argument("--voice"); r.add_argument("--no-tts", action="store_true", help="skip voice (silent beats use dur)")
    r.add_argument("--preview", action="store_true", help="half-size 15fps quick render")
    r.add_argument("--workdir")
    g = sub.add_parser("gui", help="open the local web UI (Arabic/English)")
    g.add_argument("--port", type=int, default=8765); g.add_argument("--no-browser", action="store_true")
    sub.add_parser("list", help="list poses, expressions, scenes, fx, sfx")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        from . import fx
        print("poses:", ", ".join(rig.POSES)); print("expressions:", ", ".join(rig.EXPRS))
        print("scenes:", ", ".join(scenes.SCENES)); print("accessories:", ", ".join(rig.ACCESSORIES))
        print("fx: coins rain exclaim question hearts anger sparkle zzz flash speedlines")
        print("sfx:", ", ".join(audio.SFX_NAMES)); return 0
    if a.cmd == "gui":
        from . import gui
        gui.serve(a.port, not a.no_browser); return 0
    engine.build(a.story, a.out, a.voice, a.no_tts, a.preview, a.workdir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
