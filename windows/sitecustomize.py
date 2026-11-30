"""Windows helper, loaded automatically by START_HAKAWATI.bat (through PYTHONPATH).

It does not change Hakawati itself. It only (1) points the caption fonts at fonts that ship with
Windows and (2) draws Arabic captions with arabic-reshaper + python-bidi when Pillow on this
machine has no Raqm/FriBiDi text layout. On Linux/macOS it does nothing.
"""
import os
import sys


def _patch():
    from PIL import Image, ImageDraw, ImageFont, features
    import hakawati.engine as E

    wf = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    pick = lambda names: next((os.path.join(wf, n) for n in names if os.path.exists(os.path.join(wf, n))), None)
    arab = pick(["tahomabd.ttf", "arialbd.ttf", "segoeuib.ttf", "tahoma.ttf", "arial.ttf"])
    latin = pick(["arialbd.ttf", "segoeuib.ttf", "tahomabd.ttf", "arial.ttf"])
    if arab: E.ARABIC_FONT = arab
    if latin: E.LATIN_FONT = latin

    native = features.check("raqm") and features.check("fribidi")
    if native and not os.environ.get("HAKAWATI_FORCE_SHAPER"):
        return
    import arabic_reshaper
    from bidi.algorithm import get_display

    def _font(size, text):
        # basic layout: the text we hand over is already shaped and in visual order
        for c in (E.ARABIC_FONT if any("\u0600" <= ch <= "\u06ff" for ch in text) else None, E.LATIN_FONT, E.ARABIC_FONT):
            if c and os.path.exists(c):
                return ImageFont.truetype(c, size, layout_engine=ImageFont.Layout.BASIC)
        return ImageFont.load_default()

    E._font = _font

    def shape(s):
        return get_display(arabic_reshaper.reshape(s))

    def caption_image(text, W, H):
        S = W / 720 if H >= W else H / 1280 * 1.45
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        size = int(54 * S)
        f = E._font(size, text)
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(shape(t), font=f) > W - 120 * S and cur:
                lines.append(cur); cur = w
            else:
                cur = t
        lines.append(cur)
        y = int(H * 0.80)
        for ln in lines:
            vis = shape(ln)
            wd = d.textlength(vis, font=f)
            d.text(((W - wd) / 2, y), vis, font=f, fill=(255, 255, 255, 255),
                   stroke_width=max(2, int(7 * S)), stroke_fill=(0, 0, 0, 255))
            y += size + int(14 * S)
        return img

    E.caption_image = caption_image


if sys.platform == "win32" or os.environ.get("HAKAWATI_FORCE_SHAPER"):
    try:
        _patch()
    except Exception:
        pass
