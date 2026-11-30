"""Simple props in the plain thick-line style: minibus, bag, burger, lift, bucket, puddle.

Story:  "props": {"bus": {"type": "minibus", "x": 1.3}}      (x is a fraction of the width, 1.3 = off screen right)
Beat:   "props": {"bus": {"x": 0.6, "move": 2.0}}             (drives in, wheels turn, body bounces; then it stops)
Also: minibus_inside (interior with seats and passing scenery, "moving": true scrolls it). "splash": true in a beat splashes a puddle ("splash_at": delay in seconds).
Keys per prop: type, x, face (1 right / -1 left), scale, dy (lift in pixels), color, show/hidden, front (draw in front of actors),
bounce (idle shake while stopped), open (lift doors 0..1), water (bucket 0..1), floor (lift number).
"""
import math

INK = (0.05, 0.05, 0.07, 1)
LWP = 7


def _stroke(ctx, fill=None, w=LWP):
    if fill is not None:
        ctx.set_source_rgba(*fill); ctx.fill_preserve()
    ctx.set_source_rgba(*INK); ctx.set_line_width(w); ctx.set_line_join(1); ctx.set_line_cap(1); ctx.stroke()


def _rrect(ctx, x, y, w, h, r):
    ctx.new_path()
    ctx.move_to(x + r, y); ctx.line_to(x + w - r, y); ctx.curve_to(x + w, y, x + w, y, x + w, y + r)
    ctx.line_to(x + w, y + h - r); ctx.curve_to(x + w, y + h, x + w, y + h, x + w - r, y + h)
    ctx.line_to(x + r, y + h); ctx.curve_to(x, y + h, x, y + h, x, y + h - r)
    ctx.line_to(x, y + r); ctx.curve_to(x, y, x, y, x + r, y); ctx.close_path()


def _wheel(ctx, cx, cy, r, spin):
    ctx.new_path(); ctx.arc(cx, cy, r, 0, 7); _stroke(ctx, (0.12, 0.12, 0.14, 1))
    ctx.new_path(); ctx.arc(cx, cy, r * 0.5, 0, 7); _stroke(ctx, (0.9, 0.9, 0.92, 1), 5)
    ctx.set_source_rgba(*INK); ctx.set_line_width(4)
    for i in range(4):
        a = spin + i * math.pi / 2
        ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5); ctx.stroke()


def minibus(ctx, st, t, moving):
    col = tuple(st.get("color", (0.95, 0.78, 0.15)))
    spin = (t * 14) if moving else 0.0
    bob = math.sin(t * 22) * 3 if moving else (math.sin(t * 16) * 2.5 if st.get("bounce") else 0)
    ctx.save(); ctx.translate(0, bob)
    # body (side view, front on the right)
    ctx.new_path()
    ctx.move_to(-250, -40); ctx.line_to(-250, -190); ctx.curve_to(-250, -212, -236, -222, -214, -222)
    ctx.line_to(120, -222); ctx.curve_to(170, -222, 200, -190, 232, -130)
    ctx.curve_to(246, -104, 252, -90, 252, -70); ctx.line_to(252, -40); ctx.close_path()
    _stroke(ctx, col)
    # stripe
    ctx.new_path(); ctx.move_to(-249, -92); ctx.line_to(251, -92); ctx.line_to(251, -66); ctx.line_to(-249, -66); ctx.close_path()
    ctx.set_source_rgba(0.1, 0.35, 0.7, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(-250, -40); ctx.line_to(-250, -190); ctx.curve_to(-250, -212, -236, -222, -214, -222)
    ctx.line_to(120, -222); ctx.curve_to(170, -222, 200, -190, 232, -130); ctx.curve_to(246, -104, 252, -90, 252, -70); ctx.line_to(252, -40); ctx.close_path()
    ctx.set_source_rgba(*INK); ctx.set_line_width(LWP); ctx.stroke()
    # windows
    win = (0.62, 0.82, 0.95, 1)
    for i in range(4):
        _rrect(ctx, -228 + i * 82, -200, 70, 66, 8); _stroke(ctx, win, 6)
    ctx.new_path(); ctx.move_to(112, -200); ctx.line_to(150, -200); ctx.curve_to(172, -196, 186, -170, 206, -134); ctx.line_to(112, -134); ctx.close_path(); _stroke(ctx, win, 6)
    # door line and handle
    ctx.set_source_rgba(*INK); ctx.set_line_width(5)
    ctx.move_to(74, -134); ctx.line_to(74, -44); ctx.stroke()
    ctx.move_to(74 + 56, -134); ctx.line_to(74 + 56, -44); ctx.stroke()
    ctx.move_to(74 + 12, -88); ctx.line_to(74 + 12, -74); ctx.stroke()
    # lights, bumper, plate
    ctx.new_path(); ctx.arc(240, -82, 9, 0, 7); _stroke(ctx, (1, 0.95, 0.6, 1), 4)
    ctx.new_path(); ctx.arc(-244, -82, 7, 0, 7); _stroke(ctx, (0.9, 0.2, 0.2, 1), 4)
    ctx.set_source_rgba(*INK); ctx.set_line_width(9); ctx.move_to(214, -36); ctx.line_to(260, -36); ctx.stroke()
    ctx.move_to(-258, -36); ctx.line_to(-214, -36); ctx.stroke()
    # roof sign
    _rrect(ctx, 20, -246, 70, 26, 5); _stroke(ctx, (1, 1, 1, 1), 5)
    # wheels (over the arches)
    for cx in (-150, 140):
        ctx.new_path(); ctx.arc(cx, -38, 46, math.pi, 0); ctx.close_path(); ctx.set_source_rgba(0.2, 0.2, 0.22, 1); ctx.fill()
        _wheel(ctx, cx, -34, 36, spin)
    ctx.restore()


def bag(ctx, st, t, moving):
    col = tuple(st.get("color", (0.75, 0.3, 0.2)))
    ctx.new_path(); ctx.move_to(-26, -52); ctx.curve_to(-26, -92, 26, -92, 26, -52); _stroke(ctx, None, 7)
    _rrect(ctx, -42, -62, 84, 62, 10); _stroke(ctx, col)
    ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.move_to(-42, -44); ctx.line_to(42, -44); ctx.stroke()
    ctx.new_path(); ctx.arc(0, -44, 6, 0, 7); _stroke(ctx, (0.95, 0.85, 0.3, 1), 4)


def burger(ctx, st, t, moving):
    ctx.new_path(); ctx.move_to(-44, -42); ctx.curve_to(-46, -92, 46, -92, 44, -42); ctx.close_path(); _stroke(ctx, (0.9, 0.6, 0.25, 1))
    for i, (x, y) in enumerate(((-18, -66), (4, -74), (22, -62))):
        ctx.new_path(); ctx.arc(x, y, 3, 0, 7); ctx.set_source_rgba(1, 0.95, 0.8, 1); ctx.fill()
    ctx.new_path(); ctx.move_to(-48, -42); ctx.curve_to(-30, -30, -20, -48, 0, -38); ctx.curve_to(20, -48, 30, -30, 48, -42); ctx.line_to(48, -34); ctx.line_to(-48, -34); ctx.close_path(); _stroke(ctx, (0.35, 0.8, 0.3, 1), 5)
    _rrect(ctx, -46, -34, 92, 16, 7); _stroke(ctx, (0.45, 0.25, 0.15, 1), 5)
    ctx.new_path(); ctx.move_to(-44, -18); ctx.curve_to(-40, 2, 40, 2, 44, -18); ctx.close_path(); _stroke(ctx, (0.9, 0.6, 0.25, 1))


def lift(ctx, st, t, moving):
    op = max(0.0, min(1.0, float(st.get("open", 0.0))))
    W_, H_ = 190, 340
    _rrect(ctx, -W_ / 2 - 14, -H_ - 14, W_ + 28, H_ + 14, 6); _stroke(ctx, (0.6, 0.6, 0.64, 1))
    ctx.new_path(); ctx.rectangle(-W_ / 2, -H_, W_, H_); ctx.set_source_rgba(0.95, 0.92, 0.8, 1); ctx.fill()
    half = W_ / 2
    for sgn in (-1, 1):
        x0 = sgn * (half * op) if sgn > 0 else -half - half * op * 0
        ctx.new_path()
        if sgn < 0: ctx.rectangle(-half - half * op, -H_, half, H_)
        else: ctx.rectangle(half * op, -H_, half, H_)
        _stroke(ctx, (0.78, 0.8, 0.84, 1))
    _rrect(ctx, -34, -H_ - 52, 68, 34, 6); _stroke(ctx, (0.1, 0.1, 0.12, 1), 5)
    ctx.set_source_rgba(1, 0.4, 0.2, 1); ctx.select_font_face("DejaVu Sans", 0, 1); ctx.set_font_size(24)
    f = str(st.get("floor", 3)); ext = ctx.text_extents(f); ctx.move_to(-ext.width / 2, -H_ - 27); ctx.show_text(f)


def bucket(ctx, st, t, moving):
    col = tuple(st.get("color", (0.3, 0.55, 0.85)))
    ctx.new_path(); ctx.move_to(-34, -80); ctx.curve_to(-34, -128, 34, -128, 34, -80); _stroke(ctx, None, 5)
    ctx.new_path(); ctx.move_to(-40, -76); ctx.line_to(40, -76); ctx.line_to(30, 0); ctx.line_to(-30, 0); ctx.close_path(); _stroke(ctx, col)
    w = float(st.get("water", 0.0))
    if w > 0:
        ctx.new_path(); ctx.save(); ctx.translate(0, -76); ctx.scale(40, 9); ctx.arc(0, 0, 1, 0, 7); ctx.restore(); _stroke(ctx, (0.55, 0.8, 0.95, 1), 4)
    ctx.set_source_rgba(*INK); ctx.set_line_width(5); ctx.move_to(-38, -62); ctx.line_to(38, -62); ctx.stroke()


def puddle(ctx, st, t, moving):
    ctx.save(); ctx.scale(1, 0.22)
    ctx.new_path(); ctx.arc(0, 0, 120, 0, 7); _stroke(ctx, (0.55, 0.78, 0.95, 0.9), 6)
    r = 30 + (t * 20) % 60
    ctx.new_path(); ctx.arc(10, 0, r, 0, 7); ctx.set_source_rgba(1, 1, 1, max(0, 0.9 - r / 90)); ctx.set_line_width(5); ctx.stroke()
    ctx.restore()
    u = st.get("_splash")          # seconds since the splash started (set with "splash": true in a beat; "splash_at": delay)
    if u is not None and 0 <= u < 1.1:
        ctx.save()
        ring = 30 + u * 150
        ctx.save(); ctx.scale(1, 0.22); ctx.new_path(); ctx.arc(0, 0, ring, 0, 7); ctx.set_source_rgba(0.35, 0.6, 0.85, max(0, 1 - u)); ctx.set_line_width(7); ctx.stroke(); ctx.restore()
        for i in range(11):
            ang = (i - 5) * 0.28
            vx = math.sin(ang) * 230 * (1 + (i % 3) * 0.15); vy = -300 - (i % 4) * 40
            x = vx * u * 0.7; y = vy * u + 520 * u * u
            ctx.new_path(); ctx.arc(x, min(y, 0), max(3, 9 - u * 4), 0, 7); ctx.set_source_rgba(0.55, 0.8, 0.97, max(0, 1 - u * 0.8)); ctx.fill_preserve()
            ctx.set_source_rgba(*INK); ctx.set_line_width(3.5); ctx.stroke()
        ctx.restore()


def minibus_inside(ctx, st, t, moving):
    """Interior, side view: window wall with passing scenery, seats with headrests, roof rail with handles, floor."""
    col = tuple(st.get("color", (0.78, 0.2, 0.25)))
    sway = math.sin(t * 20) * 3 if (moving or st.get("bounce")) else 0
    ctx.save(); ctx.translate(0, sway)
    ctx.new_path(); ctx.rectangle(-560, -420, 1120, 420); ctx.set_source_rgba(0.93, 0.9, 0.82, 1); ctx.fill()
    ctx.new_path(); ctx.rectangle(-560, -90, 1120, 90); ctx.set_source_rgba(0.38, 0.38, 0.42, 1); ctx.fill()
    ctx.set_source_rgba(*INK); ctx.set_line_width(LWP); ctx.move_to(-560, -90); ctx.line_to(560, -90); ctx.stroke()
    ctx.move_to(-560, -420); ctx.line_to(560, -420); ctx.stroke()
    for i in range(4):
        x0 = -520 + i * 265
        ctx.save(); ctx.new_path(); ctx.rectangle(x0, -370, 240, 150); ctx.clip()
        ctx.set_source_rgba(0.62, 0.82, 0.95, 1); ctx.paint()
        sp = (t * 260) % 120 if moving else 0
        ctx.set_source_rgba(0.45, 0.62, 0.4, 1)
        for q in range(5): ctx.rectangle(x0 - 120 + q * 120 + sp, -265, 60, 45)
        ctx.fill(); ctx.restore()
        ctx.new_path(); ctx.rectangle(x0, -370, 240, 150); _stroke(ctx, None, 6)
    dark = tuple(c * 0.85 for c in col[:3]) + (1,)
    for i in range(3):
        x0 = -420 + i * 330
        _rrect(ctx, x0, -230, 120, 150, 18); _stroke(ctx, col)
        _rrect(ctx, x0 - 20, -110, 200, 40, 12); _stroke(ctx, dark)
        _rrect(ctx, x0 + 25, -262, 70, 34, 10); _stroke(ctx, dark, 5)
    ctx.set_source_rgba(*INK); ctx.set_line_width(8); ctx.move_to(-540, -395); ctx.line_to(540, -395); ctx.stroke()
    for i in range(6):
        x = -450 + i * 180; ctx.set_line_width(5); ctx.move_to(x, -395); ctx.line_to(x, -360); ctx.stroke()
        ctx.new_path(); ctx.arc(x, -346, 15, 0, 7); _stroke(ctx, None, 5)
    ctx.restore()


PROPS = {"minibus": minibus, "minibus_inside": minibus_inside, "bag": bag, "burger": burger, "lift": lift, "bucket": bucket, "puddle": puddle}


def draw_prop(ctx, st, x, ground, scale, t, moving):
    fn = PROPS.get(st.get("type"))
    if not fn: return
    ctx.save()
    ctx.translate(x, ground + float(st.get("dy", 0)))
    sc = scale * float(st.get("scale", 1.0))
    ctx.scale(sc * st.get("face", 1), sc)
    fn(ctx, st, t, moving)
    ctx.restore()
