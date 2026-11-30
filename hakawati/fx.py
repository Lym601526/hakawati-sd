"""Particle / popup effects, deterministic from time."""
import math, random
import cairo


def _rng(seed):
    return random.Random(seed)


def draw_fx(ctx, kind, tl, W, H, anchor):
    """kind: effect name; tl: seconds since effect started; anchor: (x,y) of speaker head."""
    ax, ay = anchor
    if kind == "coins":
        r = _rng(3)
        for i in range(36):
            st = i * 0.07
            k = tl - st
            if k < 0: continue
            x = W * 0.3 + r.uniform(-90, 90) + (r.random() - .5) * 60
            y = -40 + k * 900 * r.uniform(.8, 1.2)
            if y > H * 0.86: y = H * 0.86 + 6 * math.sin(k * 20)
            ctx.set_source_rgba(1, .8, .15, 1); ctx.arc(x, y, 17, 0, 7); ctx.fill_preserve()
            ctx.set_source_rgba(.6, .4, .05, 1); ctx.set_line_width(3); ctx.stroke()
            ctx.arc(x, y, 9, 0, 7); ctx.stroke()
    elif kind == "rain":
        r = _rng(5)
        ctx.set_source_rgba(.75, .85, 1, .65); ctx.set_line_width(3)
        for i in range(110):
            x = r.uniform(-50, W + 50); sp = r.uniform(1300, 1900)
            y = ((tl * sp + r.uniform(0, H + 200)) % (H + 200)) - 100
            ctx.move_to(x, y); ctx.line_to(x - 10, y + 40); ctx.stroke()
        ctx.set_source_rgba(.15, .2, .3, .22); ctx.rectangle(0, 0, W, H); ctx.fill()
    elif kind == "exclaim":
        s = max(0.02, min(1, tl * 6)) * (1 + 0.1 * math.sin(tl * 20))
        ctx.save(); ctx.translate(ax + 70, ay - 120); ctx.scale(s, s)
        ctx.set_source_rgba(1, .85, 0, 1); ctx.rectangle(-9, -50, 18, 55); ctx.fill(); ctx.arc(0, 22, 11, 0, 7); ctx.fill()
        ctx.restore()
    elif kind == "question":
        s = max(0.02, min(1, tl * 6))
        ctx.save(); ctx.translate(ax + 70, ay - 100); ctx.scale(s, s)
        ctx.set_source_rgba(.2, .5, 1, 1); ctx.set_line_width(14); ctx.set_line_cap(1)
        ctx.arc(0, -20, 24, math.pi, 2.4 * math.pi); ctx.line_to(0, 22); ctx.stroke()
        ctx.arc(0, 52, 9, 0, 7); ctx.fill(); ctx.restore()
    elif kind == "hearts":
        r = _rng(9)
        for i in range(8):
            k = (tl * .7 + i / 8) % 1
            x = ax + r.uniform(-90, 90); y = ay - 40 - k * 260
            s = 14 * (1 - k * .5)
            ctx.set_source_rgba(1, .25, .4, 1 - k)
            ctx.move_to(x, y + s); ctx.curve_to(x - 2 * s, y - s * .2, x - s, y - 1.5 * s, x, y - .5 * s)
            ctx.curve_to(x + s, y - 1.5 * s, x + 2 * s, y - s * .2, x, y + s); ctx.fill()
    elif kind == "anger":
        ctx.set_source_rgba(.9, .1, .1, 1); ctx.set_line_width(7)
        x, y = ax + 55, ay - 70
        s = 1 + .15 * math.sin(tl * 16)
        for a in (0, math.pi):
            ctx.arc(x, y, 18 * s, a + .3, a + 1.5 * math.pi * .5 + .3); ctx.stroke()
    elif kind == "sparkle":
        r = _rng(11)
        for i in range(14):
            k = (tl * 1.2 + i / 14) % 1
            x = ax + r.uniform(-130, 130); y = ay + r.uniform(-130, 160)
            s = 18 * math.sin(k * math.pi)
            ctx.set_source_rgba(1, .95, .5, 1)
            ctx.move_to(x, y - s); ctx.line_to(x + s * .25, y - s * .25); ctx.line_to(x + s, y); ctx.line_to(x + s * .25, y + s * .25)
            ctx.line_to(x, y + s); ctx.line_to(x - s * .25, y + s * .25); ctx.line_to(x - s, y); ctx.line_to(x - s * .25, y - s * .25); ctx.fill()
    elif kind == "zzz":
        for i in range(3):
            k = (tl * .5 + i / 3) % 1
            ctx.set_source_rgba(.2, .3, .8, 1 - k); ctx.select_font_face("Sans", 0, 1)
            ctx.set_font_size(30 + 26 * k); ctx.move_to(ax + 50 + k * 60, ay - 60 - k * 130); ctx.show_text("Z")
    elif kind == "flash":
        a = max(0, 1 - tl * 4)
        ctx.set_source_rgba(1, 1, 1, a); ctx.rectangle(0, 0, W, H); ctx.fill()
    elif kind == "speedlines":
        r = _rng(2)
        ctx.set_source_rgba(1, 1, 1, .5); ctx.set_line_width(4)
        for i in range(24):
            y = r.uniform(0, H); x = ((tl * 2400 * r.uniform(.7, 1.3)) % (W + 300)) - 150
            ctx.move_to(W - x, y); ctx.line_to(W - x + 160, y); ctx.stroke()
