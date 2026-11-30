"""Procedurally painted backgrounds (cairo + soft painterly post-process)."""
import math, random
import cairo
import numpy as np
from PIL import Image, ImageFilter


def _grad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c)
    ctx.set_source(g)


def _rect(ctx, x, y, w, h, col):
    ctx.set_source_rgba(*col); ctx.rectangle(x, y, w, h); ctx.fill()


def _tree(ctx, x, base, h, rnd, leaf=(0.2, 0.5, 0.2)):
    _rect(ctx, x - 14, base - h * 0.5, 28, h * 0.5, (0.35, 0.22, 0.12, 1))
    for i in range(7):
        ctx.set_source_rgba(leaf[0] * rnd.uniform(.8, 1.2), leaf[1] * rnd.uniform(.8, 1.2), leaf[2], 1)
        ctx.arc(x + rnd.uniform(-70, 70), base - h * 0.6 - rnd.uniform(-30, 90), rnd.uniform(55, 90), 0, 7)
        ctx.fill()


def _office(ctx, W, H, rnd):
    _grad(ctx, 0, 0, 0, H * 0.78, [(0, (0.86, 0.80, 0.68, 1)), (1, (0.74, 0.66, 0.55, 1))])
    ctx.rectangle(0, 0, W, H * 0.78); ctx.fill()
    # window
    wx, wy, ww, wh = W * 0.08, H * 0.12, W * 0.44, H * 0.30
    _grad(ctx, 0, wy, 0, wy + wh, [(0, (0.45, 0.72, 0.95, 1)), (1, (0.85, 0.93, 1, 1))])
    ctx.rectangle(wx, wy, ww, wh); ctx.fill()
    for i in range(4):
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.arc(wx + rnd.uniform(0, ww), wy + rnd.uniform(20, wh * .6), rnd.uniform(25, 45), 0, 7); ctx.fill()
    ctx.set_source_rgba(0.3, 0.22, 0.16, 1); ctx.set_line_width(14); ctx.rectangle(wx, wy, ww, wh); ctx.stroke()
    ctx.move_to(wx + ww / 2, wy); ctx.line_to(wx + ww / 2, wy + wh); ctx.stroke()
    # floor
    _grad(ctx, 0, H * 0.78, 0, H, [(0, (0.55, 0.36, 0.2, 1)), (1, (0.35, 0.21, 0.12, 1))])
    ctx.rectangle(0, H * 0.78, W, H * 0.22); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.12); ctx.set_line_width(3)
    for i in range(1, 9):
        ctx.move_to(W * i / 9, H * 0.78); ctx.line_to(W * (i - 4) / 2.2 + W / 2, H); ctx.stroke()
    # desk
    _rect(ctx, W * 0.55, H * 0.64, W * 0.5, 22, (0.42, 0.26, 0.14, 1))
    _rect(ctx, W * 0.58, H * 0.64 + 22, 18, H * 0.14, (0.34, 0.2, 0.1, 1))
    _rect(ctx, W * 0.55 + W * 0.45 - 20, H * 0.64 + 22, 18, H * 0.14, (0.34, 0.2, 0.1, 1))
    # laptop on desk
    _rect(ctx, W * 0.68, H * 0.64 - 70, 120, 70, (0.18, 0.2, 0.25, 1))
    _rect(ctx, W * 0.68 + 8, H * 0.64 - 62, 104, 54, (0.55, 0.8, 1, 1))
    # plant
    _rect(ctx, W * 0.9, H * 0.7, 40, 52, (0.6, 0.3, 0.2, 1))
    for i in range(6):
        ctx.set_source_rgba(0.2, 0.55, 0.25, 1); ctx.arc(W * 0.9 + 20 + rnd.uniform(-30, 30), H * 0.7 - rnd.uniform(0, 70), 24, 0, 7); ctx.fill()
    # frame
    _rect(ctx, W * 0.6, H * 0.16, 150, 100, (0.35, 0.25, 0.15, 1))
    _rect(ctx, W * 0.6 + 8, H * 0.16 + 8, 134, 84, (0.6, 0.75, 0.55, 1))


def _garden(ctx, W, H, rnd):
    _grad(ctx, 0, 0, 0, H * 0.6, [(0, (0.35, 0.65, 0.95, 1)), (1, (0.85, 0.94, 1, 1))])
    ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.set_source_rgba(1, 0.95, 0.7, 1); ctx.arc(W * 0.8, H * 0.1, 55, 0, 7); ctx.fill()
    for i in range(5):
        ctx.set_source_rgba(1, 1, 1, 0.9); cx, cy = rnd.uniform(0, W), rnd.uniform(60, H * .3)
        for j in range(4): ctx.arc(cx + j * 28, cy + rnd.uniform(-8, 8), 32, 0, 7); ctx.fill()
    ctx.set_source_rgba(0.35, 0.6, 0.35, 1)
    ctx.move_to(0, H * 0.55)
    ctx.curve_to(W * 0.3, H * 0.45, W * 0.6, H * 0.6, W, H * 0.5); ctx.line_to(W, H); ctx.line_to(0, H); ctx.fill()
    _grad(ctx, 0, H * 0.6, 0, H, [(0, (0.35, 0.65, 0.3, 1)), (1, (0.2, 0.45, 0.2, 1))])
    ctx.rectangle(0, H * 0.6, W, H * 0.4); ctx.fill()
    for x in (W * 0.15, W * 0.85): _tree(ctx, x, H * 0.66, 380, rnd)
    for i in range(14):
        x, y = rnd.uniform(0, W), rnd.uniform(H * 0.66, H)
        ctx.set_source_rgba(*rnd.choice([(1, .3, .4, 1), (1, .85, .2, 1), (1, 1, 1, 1)])); ctx.arc(x, y, 7, 0, 7); ctx.fill()
    # fence
    for i in range(10):
        _rect(ctx, i * W / 9, H * 0.58, 22, 90, (0.9, 0.85, 0.75, 1))
    _rect(ctx, 0, H * 0.6, W, 12, (0.85, 0.8, 0.7, 1))


def _street(ctx, W, H, rnd):
    _grad(ctx, 0, 0, 0, H * 0.6, [(0, (0.98, 0.6, 0.4, 1)), (1, (1, 0.88, 0.7, 1))])
    ctx.rectangle(0, 0, W, H); ctx.fill()
    for i in range(7):
        bw, bh = rnd.uniform(90, 170), rnd.uniform(250, 600)
        x = i * W / 6 - 40
        shade = rnd.uniform(.35, .55)
        _rect(ctx, x, H * 0.7 - bh, bw, bh, (shade, shade * .85, shade * 1.1, 1))
        for r in range(int(bh // 55)):
            for c in range(int(bw // 40)):
                on = rnd.random() > .4
                _rect(ctx, x + 12 + c * 40, H * 0.7 - bh + 18 + r * 55, 22, 32, (1, .9, .5, 1) if on else (.2, .25, .35, 1))
    _grad(ctx, 0, H * 0.7, 0, H, [(0, (0.3, 0.3, 0.33, 1)), (1, (0.18, 0.18, 0.2, 1))])
    ctx.rectangle(0, H * 0.7, W, H * 0.3); ctx.fill()
    _rect(ctx, 0, H * 0.7, W, 24, (0.62, 0.6, 0.58, 1))
    for i in range(5): _rect(ctx, i * W / 4.5, H * 0.9, 90, 12, (0.9, 0.85, 0.5, 1))


def _room(ctx, W, H, rnd):
    _grad(ctx, 0, 0, 0, H * 0.8, [(0, (0.6, 0.72, 0.85, 1)), (1, (0.45, 0.58, 0.74, 1))])
    ctx.rectangle(0, 0, W, H * 0.8); ctx.fill()
    _grad(ctx, 0, H * 0.8, 0, H, [(0, (0.6, 0.5, 0.4, 1)), (1, (0.4, 0.32, 0.25, 1))])
    ctx.rectangle(0, H * 0.8, W, H * 0.2); ctx.fill()
    _rect(ctx, W * 0.1, H * 0.62, W * 0.55, 150, (0.7, 0.3, 0.3, 1))
    _rect(ctx, W * 0.1, H * 0.58, W * 0.55, 40, (0.8, 0.38, 0.38, 1))
    _rect(ctx, W * 0.72, H * 0.15, 150, 220, (0.95, 0.9, 0.7, 1))


SCENES = {"office": _office, "garden": _garden, "street": _street, "room": _room}


def paint(name, W, H, seed=7):
    rnd = random.Random(seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    SCENES[name](ctx, W, H, rnd)
    buf = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)[:, :, [2, 1, 0]]
    img = Image.fromarray(buf.copy())
    img = img.filter(ImageFilter.GaussianBlur(2.2)).filter(ImageFilter.UnsharpMask(4, 60, 2))
    a = np.asarray(img).astype(np.float32)
    # warm light + paper grain + vignette
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .42) / (H * .7)) ** 2)
    vig = np.clip(1.15 - d * 0.55, 0.55, 1.1)[..., None]
    rng = np.random.default_rng(seed)
    grain = rng.normal(0, 4.5, (H, W, 1))
    a = a * vig * np.array([1.04, 1.0, 0.94]) + grain
    a = np.clip(a, 0, 255).astype(np.uint8)
    return a  # RGB HxWx3
