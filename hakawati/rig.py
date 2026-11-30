"""Procedural stickman rig drawn with pycairo.

Angles are in degrees, measured from "hanging straight down", positive swings
toward the character's facing side (right when facing right).
"""
import math

HEAD_R = 54
TORSO = 120
UARM, FARM = 58, 54
THIGH, SHIN = 66, 64
LW = 8

POSES = {
    #            torso  head  Larm(u,f)   Rarm(u,f)    Lleg(u,f)   Rleg(u,f)
    "stand":   dict(torso=0, head=0, la=(8, 6), ra=(-8, -6), ll=(4, 0), rl=(-4, 0)),
    "talk":    dict(torso=0, head=0, la=(10, 40), ra=(-30, -80), ll=(4, 0), rl=(-4, 0)),
    "point":   dict(torso=4, head=4, la=(8, 6), ra=(-95, -95), ll=(4, 0), rl=(-4, 0)),
    "shock":   dict(torso=-8, head=-6, la=(-150, -160), ra=(150, 160), ll=(14, 0), rl=(-14, 0)),
    "cheer":   dict(torso=0, head=0, la=(-165, -170), ra=(165, 170), ll=(10, 0), rl=(-10, 0)),
    "sad":     dict(torso=12, head=22, la=(2, 8), ra=(-2, -8), ll=(2, 0), rl=(-2, 0)),
    "cry":     dict(torso=14, head=24, la=(-60, -150), ra=(60, 150), ll=(2, 0), rl=(-2, 0)),
    "angry":   dict(torso=6, head=6, la=(40, 120), ra=(-40, -120), ll=(10, 0), rl=(-10, 0)),
    "laugh":   dict(torso=-12, head=-14, la=(30, 70), ra=(-20, -60), ll=(8, 0), rl=(-8, 0)),
    "think":   dict(torso=4, head=8, la=(8, 6), ra=(-40, -150), ll=(4, 0), rl=(-4, 0)),
    "shrug":   dict(torso=0, head=8, la=(30, -40), ra=(-30, 40), ll=(4, 0), rl=(-4, 0)),
    "sit":     dict(torso=0, head=0, la=(20, 70), ra=(-20, -70), ll=(92, -92), rl=(80, -80), sit=True),
    "run":     dict(torso=14, head=4, la=(40, 90), ra=(-40, -90), ll=(40, -40), rl=(-40, 10)),
    "fall":    dict(torso=-70, head=-40, la=(120, 100), ra=(-120, -100), ll=(50, 30), rl=(-50, 10)),
}

EXPRS = ["neutral", "happy", "laugh", "sad", "cry", "shock", "angry", "sweat", "smug", "think", "sleepy"]


def lerp(a, b, k):
    return a + (b - a) * k


def blend_pose(p, q, k):
    out = {}
    for key in ("torso", "head"):
        out[key] = lerp(p[key], q[key], k)
    for key in ("la", "ra", "ll", "rl"):
        out[key] = (lerp(p[key][0], q[key][0], k), lerp(p[key][1], q[key][1], k))
    out["sit"] = q.get("sit", False) if k > 0.5 else p.get("sit", False)
    return out


def _pt(x, y, ang, ln):
    a = math.radians(ang)
    return x + math.sin(a) * ln, y + math.cos(a) * ln


def _line(ctx, pts, color, w):
    ctx.set_source_rgba(*color)
    ctx.set_line_width(w)
    ctx.set_line_cap(1)
    ctx.set_line_join(1)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def _talk_mouth(ctx, cx, cy, mo, ink):
    """Open mouth for lip sync: height follows openness mo (0..1)."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(1, (3 + 12 * mo) / 14)
    ctx.arc(0, 0, 13 + 3 * mo, 0, 7)
    ctx.restore()
    ctx.set_source_rgba(0.42, 0.06, 0.08, 1); ctx.fill_preserve()
    ctx.set_source_rgba(*ink); ctx.set_line_width(4); ctx.stroke()


def draw_face(ctx, hx, hy, r, expr, talk, t, tilt):
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(math.radians(tilt))
    blink = (t % 3.1) > 3.0 and expr not in ("shock", "laugh", "cry")
    ink = (0.05, 0.05, 0.07, 1)
    ctx.set_source_rgba(*ink)
    ctx.set_line_width(5)
    ctx.set_line_cap(1)
    ex = r * 0.38
    ey = -r * 0.1

    def eye(cx, cy, big=False, closed=False, arc=None):
        if closed or blink:
            ctx.arc(cx, cy, 10, math.pi * 1.1, math.pi * 1.9) if arc == "up" else (ctx.move_to(cx - 10, cy), ctx.line_to(cx + 10, cy))
            ctx.stroke()
        elif big:
            ctx.set_source_rgba(1, 1, 1, 1)
            ctx.arc(cx, cy, 15, 0, 7); ctx.fill_preserve()
            ctx.set_source_rgba(*ink); ctx.set_line_width(3.5); ctx.stroke()
            ctx.arc(cx, cy, 4, 0, 7); ctx.fill()
        else:
            ctx.arc(cx, cy, 7, 0, 7); ctx.fill()

    def brow(cx, cy, ang, ln=22):
        ctx.set_line_width(6)
        dx = math.cos(math.radians(ang)) * ln / 2
        dy = math.sin(math.radians(ang)) * ln / 2
        ctx.move_to(cx - dx, cy - dy); ctx.line_to(cx + dx, cy + dy); ctx.stroke()

    my = r * 0.42
    # talk: False/None = closed, True = generic flap, float = real lip-sync openness 0..1
    if isinstance(talk, float):
        mo = max(0.0, min(1.0, talk)); talk = mo > 0.06
    else:
        mo = abs(math.sin(t * 14)) if talk else 0
    if expr in ("neutral", "sleepy", "think"):
        eye(-ex, ey, closed=(expr == "sleepy")); eye(ex, ey, closed=(expr == "sleepy"))
        if expr == "think": brow(-ex, ey - 22, -14); brow(ex, ey - 26, 10)
        if talk:
            ctx.arc(0, my, 6 + 8 * mo, 0, 7); ctx.fill()
        else:
            ctx.move_to(-14, my); ctx.line_to(14, my); ctx.stroke()
    elif expr == "happy":
        eye(-ex, ey, closed=True, arc="up"); eye(ex, ey, closed=True, arc="up")
        if talk: _talk_mouth(ctx, 0, my, mo, ink)
        else: ctx.arc(0, my - 8, 20, 0.15, math.pi - 0.15); ctx.stroke()
    elif expr == "smug":
        eye(-ex, ey, closed=True, arc="up"); eye(ex, ey, closed=True, arc="up")
        brow(-ex, ey - 22, 10); brow(ex, ey - 22, -10)
        if talk: _talk_mouth(ctx, 4, my, mo, ink)
        else:
            ctx.move_to(-14, my); ctx.curve_to(0, my + 10, 14, my + 6, 22, my - 8); ctx.stroke()
    elif expr == "laugh":
        eye(-ex, ey - 2, closed=True, arc="up"); eye(ex, ey - 2, closed=True, arc="up")
        o = 18 + 8 * abs(math.sin(t * 16))
        ctx.move_to(-22, my - 10); ctx.curve_to(-18, my + o + 14, 18, my + o + 14, 22, my - 10); ctx.close_path()
        ctx.set_source_rgba(0.55, 0.08, 0.1, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.stroke()
        ctx.set_source_rgba(0.3, 0.7, 1, 0.9)
        for s in (-1, 1):
            ctx.arc(s * (ex + 20), ey + 8 + 4 * math.sin(t * 9), 6, 0, 7); ctx.fill()
    elif expr in ("sad", "cry"):
        eye(-ex, ey + 2); eye(ex, ey + 2)
        brow(-ex, ey - 20, 22); brow(ex, ey - 20, -22)
        if talk: _talk_mouth(ctx, 0, my + 12, mo, ink)
        else: ctx.arc(0, my + 18, 18, math.pi * 1.1, math.pi * 1.9); ctx.stroke()
        if expr == "cry":
            ctx.set_source_rgba(0.35, 0.75, 1, 0.95)
            for s in (-1, 1):
                for i in range(2):
                    k = (t * 1.6 + i * 0.5 + (0.2 if s > 0 else 0)) % 1
                    ctx.arc(s * ex + s * 4, ey + 14 + k * 70, 7 * (1 - 0.4 * k), 0, 7); ctx.fill()
    elif expr == "shock":
        eye(-ex, ey, big=True); eye(ex, ey, big=True)
        brow(-ex, ey - 30, -18); brow(ex, ey - 30, 18)
        ctx.set_source_rgba(0.2, 0.05, 0.06, 1)
        if talk: _talk_mouth(ctx, 0, my + 6, max(mo, 0.35), ink)
        else: ctx.arc(0, my + 8, 13, 0, 7); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.stroke()
    elif expr == "angry":
        eye(-ex, ey); eye(ex, ey)
        brow(-ex, ey - 16, 26, 28); brow(ex, ey - 16, -26, 28)
        if talk:
            ctx.arc(0, my + 6, 10 + 8 * mo, 0, 7); ctx.fill()
        else:
            ctx.arc(0, my + 14, 16, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
        ctx.set_source_rgba(1, 0.2, 0.1, 0.25); ctx.arc(0, 0, r - 3, 0, 7); ctx.fill()
    elif expr == "sweat":
        eye(-ex, ey, big=True); eye(ex, ey, big=True)
        brow(-ex, ey - 28, 18); brow(ex, ey - 28, -18)
        ctx.set_source_rgba(*ink)
        if talk: _talk_mouth(ctx, 0, my + 6, mo, ink)
        else:
            ctx.move_to(-16, my + 8); ctx.curve_to(-6, my, 4, my + 14, 16, my + 4); ctx.stroke()
        ctx.set_source_rgba(0.35, 0.75, 1, 0.95)
        for i in range(3):
            k = (t * 1.3 + i / 3) % 1
            sx = r * (0.55 if i % 2 else -0.6) + i * 3
            sy = -r * 0.7 + k * r * 1.3
            ctx.move_to(sx, sy - 11); ctx.curve_to(sx + 8, sy, sx + 7, sy + 8, sx, sy + 8)
            ctx.curve_to(sx - 7, sy + 8, sx - 8, sy, sx, sy - 11); ctx.fill()
    ctx.restore()


def draw_character(ctx, x, ground_y, scale, pose, expr="neutral", t=0.0, facing=1,
                   talking=False, color=(0.05, 0.05, 0.07, 1), accessory=None, fill=(1, 1, 1, 1), look=None):
    """Draw one stickman with feet near ground_y.

    look (optional) dresses the plain stickman: preset, scale, belly, shoulders, skin, outfit {type: suit|shirt|tshirt|dress|thobe|aline,
    color, pants, shirt, tie, shorts}, hair {style, color}, mustache, brows, cane, shoes, accessory (string or list).
    Without look the drawing is exactly the classic stickman."""
    look = dict(look or {})
    if look.get("preset"):
        from .presets import PRESETS
        base = dict(PRESETS.get(look["preset"], {}))
        base.update({k: v for k, v in look.items() if k != "preset"})
        look = base
    if look:
        from . import look as _lk
        _lk.set_look(look)
        if look.get("skin"): fill = tuple(look["skin"]) + (1,)
    outfit = look.get("outfit"); belly = float(look.get("belly", 0)); shw = float(look.get("shoulders", 1.0))
    oc = tuple(outfit.get("color", (.3, .4, .7))) if outfit else None
    pc = tuple(outfit.get("pants", oc)) if outfit and (outfit.get("pants") or oc) else None
    otype = outfit.get("type") if outfit else None
    if look.get("scale"): scale = scale * float(look["scale"])
    # shadow
    ctx.save()
    ctx.translate(x, ground_y)
    ctx.scale(scale * facing, scale)
    ctx.save()
    ctx.scale(1, 0.22)
    ctx.set_source_rgba(0, 0, 0, 0.28)
    ctx.arc(0, 0, 70, 0, 7)
    ctx.fill()
    ctx.restore()

    sit = pose.get("sit")
    leg_len = THIGH + SHIN
    hip_y = -(SHIN + 6) if sit else -leg_len
    bob = math.sin(t * 2.4) * 2.5
    hip = (0, hip_y + bob)
    tl = pose["torso"]
    neck = _pt(hip[0], hip[1], 180 + tl, TORSO)  # up is angle 180 in down-based frame
    sh = _pt(neck[0], neck[1], 180 + tl, -6)

    def limb(root, a, ln1, ln2, w=LW, sleeve=False, trouser=False):
        p1 = _pt(root[0], root[1], a[0], ln1)
        p2 = _pt(p1[0], p1[1], a[1] + a[0], ln2)
        _line(ctx, [root, p1, p2], color, w)
        if sleeve and outfit and otype in ("suit", "shirt", "tshirt", "dress", "thobe", "aline"):
            k = float(outfit.get("sleeve_k", 0.9 if otype in ("suit", "shirt", "thobe") else 0.45))
            sc = tuple(outfit.get("shirt", oc)) if otype == "shirt" else oc
            mid = (p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k)
            _line(ctx, [root, p1, mid], color, w + 11); _line(ctx, [root, p1, mid], sc, w + 3)
        elif trouser and outfit and pc and otype in ("suit", "shirt", "tshirt"):
            k = 0.3 if outfit.get("shorts") else 0.9
            mid = (p1[0] + (p2[0] - p1[0]) * k, p1[1] + (p2[1] - p1[1]) * k)
            _line(ctx, [root, p1, mid], color, w + 11); _line(ctx, [root, p1, mid], pc, w + 3)
        return p2

    if sit:  # stool
        ctx.set_source_rgba(0.35, 0.22, 0.12, 1); ctx.set_line_width(10)
        ctx.move_to(-45, hip_y + 12); ctx.line_to(45, hip_y + 12); ctx.stroke()
        ctx.set_line_width(8)
        for dx in (-38, 38):
            ctx.move_to(dx, hip_y + 12); ctx.line_to(dx, 0); ctx.stroke()
    # back limbs first
    limb(hip, pose["rl"], THIGH, SHIN, trouser=True)
    limb(sh, pose["ra"], UARM, FARM, sleeve=True)
    _line(ctx, [hip, neck], color, LW + 1)
    limb(hip, pose["ll"], THIGH, SHIN, trouser=True)
    if outfit or belly or look.get('skirt'): _body(ctx, look, outfit, otype, oc, belly, shw, hip, neck, sh, tl, color, fill)
    wl = limb(sh, pose["la"], UARM, FARM, sleeve=True)
    # feet
    for leg in (pose["ll"], pose["rl"]):
        p1 = _pt(hip[0], hip[1], leg[0], THIGH)
        p2 = _pt(p1[0], p1[1], leg[1] + leg[0], SHIN)
        _line(ctx, [p2, (p2[0] + 16, p2[1] + 2)], color, LW)
        if look.get("shoes"):
            shc = tuple(look["shoes"].get("color", (.05, .05, .07))) + (1,)
            ctx.new_path(); ctx.move_to(p2[0] - 8, p2[1] - 8); ctx.curve_to(p2[0] + 14, p2[1] - 10, p2[0] + 30, p2[1] - 6, p2[0] + 38, p2[1] + 2)
            ctx.line_to(p2[0] + 38, p2[1] + 8); ctx.line_to(p2[0] - 8, p2[1] + 8); ctx.close_path()
            ctx.set_source_rgba(*shc); ctx.fill_preserve(); ctx.set_source_rgba(*color); ctx.set_line_width(4); ctx.set_line_join(1); ctx.stroke()
    if look.get("cane"):
        ctx.set_line_cap(1); ctx.set_line_join(1)
        for col_, w_ in ((color, 10), (tuple(look["cane"]) + (1,), 5)):
            ctx.set_source_rgba(*col_); ctx.set_line_width(w_)
            ctx.move_to(wl[0] + 8, 8); ctx.line_to(wl[0] + 8, wl[1] - 6); ctx.curve_to(wl[0] + 8, wl[1] - 24, wl[0] - 14, wl[1] - 24, wl[0] - 14, wl[1] - 8); ctx.stroke()
    # head
    hx, hy = _pt(neck[0], neck[1], 180 + tl + pose["head"], HEAD_R + 4)
    ctx.arc(hx, hy, HEAD_R, 0, 7)
    ctx.set_source_rgba(*fill)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color)
    ctx.set_line_width(LW - 1)
    ctx.stroke()
    # soft shade
    ctx.save()
    ctx.arc(hx, hy, HEAD_R - 3, 0, 7); ctx.clip()
    ctx.set_source_rgba(0.5, 0.45, 0.4, 0.16)
    ctx.arc(hx - 18, hy + 20, HEAD_R + 6, 0, 7); ctx.arc_negative(hx + 8, hy + 8, HEAD_R + 6, 0, -7); ctx.fill()
    ctx.restore()
    draw_face(ctx, hx, hy, HEAD_R, expr, talking, t, pose["head"] + tl)
    if look.get("brows"):
        ctx.set_source_rgba(0.1, 0.07, 0.05, 1); ctx.set_line_width(7)
        for sg in (-1, 1):
            ctx.move_to(hx + sg * HEAD_R * .55, hy - HEAD_R * .5); ctx.line_to(hx + sg * HEAD_R * .15, hy - HEAD_R * .42); ctx.stroke()
    if look.get("blush"):
        ctx.set_source_rgba(1, 0.5, 0.45, 0.5)
        for sg in (-1, 1):
            ctx.save(); ctx.translate(hx + sg * HEAD_R * 0.58, hy + HEAD_R * 0.3); ctx.scale(1, 0.72); ctx.arc(0, 0, HEAD_R * 0.12, 0, 7); ctx.fill(); ctx.restore()
    if look.get("hair"):
        from .look import draw_hair
        draw_hair(ctx, hx, hy, HEAD_R, look["hair"].get("style", "short"), tuple(look["hair"].get("color", (0.1, 0.07, 0.05))))
    if look.get("mustache"):
        ctx.set_source_rgba(0.1, 0.07, 0.05, 1)
        ctx.move_to(hx - HEAD_R * .5, hy + HEAD_R * .42); ctx.curve_to(hx - HEAD_R * .2, hy + HEAD_R * .2, hx + HEAD_R * .2, hy + HEAD_R * .2, hx + HEAD_R * .5, hy + HEAD_R * .42)
        ctx.curve_to(hx + HEAD_R * .2, hy + HEAD_R * .38, hx - HEAD_R * .2, hy + HEAD_R * .38, hx - HEAD_R * .5, hy + HEAD_R * .42); ctx.fill()
    accs = [accessory] if isinstance(accessory, str) else list(accessory or [])
    la = look.get("accessory"); accs += [la] if isinstance(la, str) else list(la or [])
    from .look import ACC_EXTRA
    for ac in accs:
        if ac in ACCESSORIES: ACCESSORIES[ac](ctx, hx, hy, HEAD_R, sh, hip)
        elif ac in ACC_EXTRA: ACC_EXTRA[ac](ctx, hx, hy, HEAD_R, sh, hip)
    ctx.restore()


def _body(ctx, look, outfit, otype, oc, belly, shw, hip, neck, sh, tl, color, fill):
    """Minimal additions on the classic body: a round belly and/or a small skirt, drawn in the same thick black line."""
    pt = lambda p, ang, d: _pt(p[0], p[1], ang, d)
    ctx.set_line_join(1)
    if look.get("skirt"):
        sc = tuple(look["skirt"])
        top = pt(hip, 180 + tl, 26); hem = pt(hip, 180 + tl, -52)
        a1 = pt(top, 270 + tl, 12); a2 = pt(top, 90 + tl, 12); b1 = pt(hem, 270 + tl, 50); b2 = pt(hem, 90 + tl, 50)
        ctx.new_path(); ctx.move_to(*a1); ctx.line_to(*b1); ctx.line_to(*b2); ctx.line_to(*a2); ctx.close_path()
        ctx.set_source_rgba(*sc, 1); ctx.fill_preserve(); ctx.set_source_rgba(*color); ctx.set_line_width(LW - 1); ctx.stroke()
    if belly > 0:
        mid = ((sh[0] + hip[0]) / 2, (sh[1] + hip[1]) / 2)
        c = pt(mid, 90 + tl, 4 + belly * 14); rx = 24 + belly * 14; ry = 36 + belly * 8
        ctx.save(); ctx.translate(c[0], c[1] + 14); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 7); ctx.restore()
        bc = tuple(look.get("belly_color", (1, 1, 1)))
        ctx.set_source_rgba(*bc, 1); ctx.fill_preserve(); ctx.set_source_rgba(*color); ctx.set_line_width(LW - 1); ctx.stroke()


def _tie(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.75, 0.1, 0.12, 1)
    ctx.move_to(sh[0] - 7, sh[1] + 4); ctx.line_to(sh[0] + 7, sh[1] + 4)
    ctx.line_to(sh[0] + 4, sh[1] + 60); ctx.line_to(sh[0], sh[1] + 72); ctx.line_to(sh[0] - 4, sh[1] + 60); ctx.fill()


def _cap(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.15, 0.35, 0.8, 1)
    ctx.arc(hx, hy - 6, r + 2, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    ctx.rectangle(hx - 4, hy - 12, r + 30, 9); ctx.fill()


def _glasses(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.05, 0.05, 0.07, 1); ctx.set_line_width(4)
    for s in (-1, 1):
        ctx.arc(hx + s * r * 0.38, hy - r * 0.1, 15, 0, 7); ctx.stroke()
    ctx.move_to(hx - 8, hy - r * 0.1); ctx.line_to(hx + 8, hy - r * 0.1); ctx.stroke()


def _hair(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1)
    ctx.arc(hx, hy, r + 3, math.pi * 1.08, math.pi * 1.92); ctx.arc_negative(hx, hy - 14, r - 2, math.pi * 1.9, math.pi * 1.1); ctx.fill()


ACCESSORIES = {"tie": _tie, "cap": _cap, "glasses": _glasses, "hair": _hair}
