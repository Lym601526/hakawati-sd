# حكواتي Hakawati SD

Free stickman story-video generator. Write a short JSON script, get a vertical (720x1280, 30 fps) MP4 with animated stickman actors, painted-style backgrounds, expressive faces, effects, sound effects, a voice-over and burned-in captions (Arabic and Latin).

No paid APIs, no accounts, no GPU. Everything is drawn by code (pycairo + Pillow), encoded with ffmpeg (H.264 Baseline, yuv420p, so it plays everywhere, including YouTube Shorts and WhatsApp), and the voice uses the free Edge neural voices through `edge-tts` (many Arabic voices, including Egyptian and Saudi).


## Install

Needs Python 3.9+, ffmpeg, and the cairo system library.

```bash
# Ubuntu / Debian / Colab
sudo apt-get install -y ffmpeg libcairo2-dev pkg-config fonts-noto-core fonts-dejavu-core
pip install -r requirements.txt
```

## Use

```bash
python -m hakawati render examples/office_comedy.json -o story.mp4
python -m hakawati render examples/office_comedy.json -o quick.mp4 --preview   # half size, 15 fps
python -m hakawati render examples/silent_demo.json -o demo.mp4 --no-tts       # no internet needed
python -m hakawati list                                                         # all poses, faces, scenes, fx, sfx
```

## Graphical interface (Arabic / English)

```bash
python -m hakawati gui        # opens http://127.0.0.1:8765
```

Pick a scene, add up to 4 characters (name, voice, look), write the story one line per row with a mood, or paste text like `Ali: Hello! | happy`. Optionally upload your own recording for any line, or paste a free Gemini key (aistudio.google.com/apikey, kept in memory only) to use natural AI voices. Press the big button, preview and download the MP4 (saved in `~/hakawati-videos`). Switch Arabic/English at the top.

## Natural voices

Edge voices are free but sound synthetic. For natural speech either give a beat your own recording, `"audio": "line1.wav"` (any wav/mp3/ogg/m4a, lip sync follows it, `say` becomes the caption), or set `export GEMINI_API_KEY=...` (free key) and use voices like `"voice": "gemini:Charon"` (also `Sadaltager`, `Alnilam`, `Kore`...). Optional `"style"` per beat steers delivery.

## Script format

```json
{
  "scene": "office",
  "voice": "ar-EG-ShakirNeural",
  "voices": {"boss": "ar-EG-SalmaNeural"},
  "music": "calm",
  "actors": {
    "boss": {"x": 0.72, "face": -1, "accessory": "tie", "scale": 1.05},
    "ali":  {"x": 0.25, "accessory": "hair"}
  },
  "beats": [
    {"say": "Hello!", "who": "ali",
     "actors": {"ali": {"pose": "talk", "expr": "happy", "x": 0.45}},
     "camera": {"zoom": 1.3, "x": 0.4, "y": 0.55},
     "fx": "sparkle", "sfx": ["pop"], "shake": 0.4}
  ]
}
```

A story is a list of **beats**. Each beat lasts `dur` seconds, or as long as the spoken line when `say` is set. In a beat you only list what changes.

| Beat key | Meaning |
|---|---|
| `say`, `who` | voice-over line and the speaking actor (mouth moves, caption shown) |
| `caption` | caption text if different from `say` |
| `actors` | per actor: `pose`, `expr`, `x` (0..1 across the screen), `face` (1 right, -1 left), `dy` |
| `camera` | `zoom`, `x`, `y` (focus point, 0..1), eased over `cam_time` seconds |
| `fx` | one effect or a list: coins, rain, exclaim, question, hearts, anger, sparkle, zzz, flash, speedlines |
| `sfx` | list of sound names, or `[name, offset_seconds]` pairs |
| `shake` | screen shake strength, fades out |
| `move` | seconds to transition into the new poses (default 0.5); moving in `x` makes the actor walk |
| `scene` | switch background mid-story |
| `audio` | path to your own audio file instead of TTS |
| `rate`, `pitch`, `pad` | TTS speed/pitch and trailing pause |

Top level: `size`, `fps`, `scene`, `voice`, `voices`, `actors`, `music` (`calm` or `tense`), `captions`, `seed`, `char_scale`, `ground`, `fade`, `tail`.

**Poses:** stand, talk, point, shock, cheer, sad, cry, angry, laugh, think, shrug, sit, run, fall.
**Faces:** neutral, happy, laugh, sad, cry, shock, angry, sweat, smug, think, sleepy.
**Scenes:** office, garden, street, room. **Accessories:** tie, cap, glasses, hair.
**Sound effects:** pop, whoosh, boing, coin, thud, ding, gasp, sad, fail, tada, laugh, knock.

## Changelog

- **0.3.0**: graphical interface (bilingual Arabic/English local web UI: `python -m hakawati gui`), natural AI voices through an optional free Gemini key (`GEMINI_API_KEY`, voice `gemini:Charon`), per-line external audio (`"audio": "file.wav"`, the mouth follows your recording), upload a recording per line in the UI.
- **0.2.2**: clearer voice. Removed the echo and low-mid boost that muddied speech, music and effects now duck under the voice, no soft clipping (peak-safe limiter instead), true stereo output (both ears), AAC 192k.
- **0.2.1**: all example voices are Egyptian Arabic (the cleanest Edge voices; the boss uses a lower pitch, the second voice is `ar-EG-SalmaNeural`), Arabic captions reviewed.
- **0.2.0**: real lip sync (mouth follows the loudness of each spoken line), polished voice (warm EQ, light compression, small room), per-actor voices and per-beat `rate`/`pitch` in the example, faster long-video audio mixing.
- **0.1.0**: first release.

## Length and speed

No hard length limit. Rendering runs at roughly real time or a bit faster on a normal CPU (about 0.5 to 1 second of work per second of video at 720x1280), frames are streamed to ffmpeg so memory stays flat, and the audio mix takes about 20 MB of RAM per minute of video. A 10-minute video is fine; split very long stories into chapters and join them with ffmpeg. `--preview` renders at half size and 15 fps for quick checks.

## Honest limits

- This is a procedural 2D rig, not an AI video model. Motion is clean and readable (walking, posing, expressions, squash, shake, camera moves) but it is not photoreal or hand-painted animation.
- The free voice service needs internet and can be flaky; the tool retries. Use `--no-tts` for fully offline silent renders.
- Backgrounds are generated in code. Add your own by extending `hakawati/scenes.py`.

## Extend

- New background: add a function to `SCENES` in `hakawati/scenes.py`.
- New pose: add an entry to `POSES` in `hakawati/rig.py` (angles in degrees from hanging-down).
- New effect: add a branch in `hakawati/fx.py`.

MIT licensed. Contributions welcome.

## Windows

تشغيل على ويندوز: فك الضغط ثم دبل كليك على `windows\START_HAKAWATI.bat`. الشرح الكامل بالعربي في [README_WINDOWS_AR.md](README_WINDOWS_AR.md). (متجرّب على لينكس فقط، مش على ويندوز حقيقي.)

Windows: extract the project and double-click `windows\START_HAKAWATI.bat`. Full Arabic guide: [README_WINDOWS_AR.md](README_WINDOWS_AR.md). Tested on Linux only.
