"""Look layer for Hakawati (Free): clothes, hair and accessories on the plain white-face stickman.
Everything here is only used when an actor has a `look`; stories without one render exactly as before."""
import math
_CUR = {}


def draw_hair(ctx, hx, hy, r, style, c):
    ctx.set_source_rgba(*c, 1)
    if style == "short":
        ctx.arc(hx, hy, r + 3, math.pi * 1.04, math.pi * 1.96); ctx.arc_negative(hx, hy - 8, r - 6, math.pi * 1.9, math.pi * 1.1); ctx.fill()
    elif style == "long":
        ctx.arc(hx, hy, r + 5, math.pi * 0.95, math.pi * 2.05); ctx.line_to(hx + r + 4, hy + r + 40); ctx.line_to(hx + r - 14, hy + r + 40); ctx.line_to(hx + r - 14, hy - 4)
        ctx.arc_negative(hx, hy - 6, r - 6, math.pi * 1.95, math.pi * 1.05); ctx.line_to(hx - r + 14, hy + r + 40); ctx.line_to(hx - r - 4, hy + r + 40); ctx.close_path(); ctx.fill()
    elif style == "curly":
        for i in range(9):
            a = math.pi * (1.0 + i / 8.0)
            ctx.arc(hx + math.cos(a) * (r + 3), hy + math.sin(a) * (r + 3), 15, 0, 7); ctx.fill()
    elif style == "afro":
        ctx.arc(hx, hy - 8, r + 22, math.pi * 0.95, math.pi * 2.05); ctx.arc_negative(hx, hy - 4, r - 4, math.pi * 1.95, math.pi * 1.05); ctx.fill()
    elif style == "bald_sides":
        for s in (-1, 1):
            ctx.arc(hx + s * (r - 4), hy - 4, 16, 0, 7); ctx.fill()
    elif style == "mohawk":
        ctx.move_to(hx - 16, hy - r + 4); ctx.line_to(hx - 8, hy - r - 36); ctx.line_to(hx + 2, hy - r - 14); ctx.line_to(hx + 12, hy - r - 40); ctx.line_to(hx + 18, hy - r + 4); ctx.close_path(); ctx.fill()
    elif style == "combover":
        ctx.arc(hx, hy, r + 2, math.pi * 1.15, math.pi * 1.85); ctx.arc_negative(hx + 6, hy - 22, r - 4, math.pi * 1.8, math.pi * 1.2); ctx.fill()
    elif style == "bob":
        ctx.arc(hx, hy, r + 5, math.pi * 0.9, math.pi * 2.1); ctx.line_to(hx + r + 5, hy + 14); ctx.line_to(hx + r - 12, hy + 14); ctx.line_to(hx + r - 12, hy - 8)
        ctx.arc_negative(hx, hy - 6, r - 8, math.pi * 1.95, math.pi * 1.05); ctx.line_to(hx - r + 12, hy + 14); ctx.line_to(hx - r - 5, hy + 14); ctx.close_path(); ctx.fill()
    elif style == "ponytail":
        ctx.arc(hx, hy, r + 3, math.pi * 1.04, math.pi * 1.96); ctx.arc_negative(hx, hy - 8, r - 6, math.pi * 1.9, math.pi * 1.1); ctx.fill()
        ctx.move_to(hx - r + 2, hy - 20); ctx.curve_to(hx - r - 46, hy - 30, hx - r - 40, hy + 40, hx - r - 14, hy + 50); ctx.curve_to(hx - r - 14, hy + 20, hx - r - 10, hy, hx - r + 6, hy - 6); ctx.fill()
    elif style == "bun":
        ctx.arc(hx, hy, r + 3, math.pi * 1.04, math.pi * 1.96); ctx.arc_negative(hx, hy - 8, r - 6, math.pi * 1.9, math.pi * 1.1); ctx.fill()
        ctx.arc(hx, hy - r - 14, 20, 0, 7); ctx.fill()




def _glasses(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.05, 0.05, 0.07, 1); ctx.set_line_width(4)
    for s in (-1, 1):
        ctx.arc(hx + s * r * 0.38, hy - r * 0.1, 15, 0, 7); ctx.stroke()
    ctx.move_to(hx - 8, hy - r * 0.1); ctx.line_to(hx + 8, hy - r * 0.1); ctx.stroke()


def _hair(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.1, 0.07, 0.05, 1)
    ctx.arc(hx, hy, r + 3, math.pi * 1.08, math.pi * 1.92); ctx.arc_negative(hx, hy - 14, r - 2, math.pi * 1.9, math.pi * 1.1); ctx.fill()


def _hijab(ctx, hx, hy, r, sh, hip):
    """head scarf framing the face and draping over the shoulders; colour from look.scarf_color."""
    c = tuple(_CUR.get("scarf_color", (0.55, 0.2, 0.55))); ink = (0.05, 0.05, 0.07, 1)
    ctx.set_line_join(1)
    ctx.new_path(); ctx.set_fill_rule(1)
    ctx.arc(hx, hy - 2, r + 9, math.pi * 0.78, math.pi * 2.22)
    ctx.curve_to(hx + r + 14, hy + r + 18, hx + r + 4, hy + r + 40, hx + 4, hy + r + 46)
    ctx.curve_to(hx - r - 4, hy + r + 40, hx - r - 14, hy + r + 18, hx - r - 8, hy + r * 0.5); ctx.close_path()
    ctx.new_sub_path(); ctx.save(); ctx.translate(hx, hy + 6); ctx.scale(0.80, 0.90); ctx.arc(0, 0, r - 4, 0, 7); ctx.restore()
    ctx.set_source_rgba(*c, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(7); ctx.stroke(); ctx.set_fill_rule(0)


def _sunglasses(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.04, 0.04, 0.06, 1)
    for s_ in (-1, 1):
        ctx.save(); ctx.translate(hx + s_ * r * 0.4, hy - r * 0.08); ctx.scale(1, 0.75); ctx.arc(0, 0, 19, 0, 7); ctx.restore(); ctx.fill()
    ctx.set_line_width(4); ctx.move_to(hx - 8, hy - r * 0.1); ctx.line_to(hx + 8, hy - r * 0.1); ctx.stroke()


def _police_cap(ctx, hx, hy, r, sh, hip):
    ink = (0.04, 0.05, 0.1, 1); navy = (0.1, 0.16, 0.36, 1)
    ctx.set_line_join(1)
    ctx.new_path(); ctx.move_to(hx - r - 4, hy - r * 0.42); ctx.curve_to(hx - r - 8, hy - r * 1.5, hx + r + 8, hy - r * 1.5, hx + r + 4, hy - r * 0.42); ctx.close_path()
    ctx.set_source_rgba(*navy); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(7); ctx.stroke()
    ctx.rectangle(hx - r - 8, hy - r * 0.5, 2 * r + 16, 13); ctx.set_source_rgba(0.04, 0.06, 0.18, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.stroke()
    ctx.move_to(hx + r + 4, hy - r * 0.38); ctx.curve_to(hx + r + 40, hy - r * 0.3, hx + r + 50, hy - r * 0.15, hx + r + 44, hy - r * 0.1)
    ctx.line_to(hx + r - 8, hy - r * 0.3); ctx.close_path(); ctx.set_source_rgba(0.04, 0.06, 0.18, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.stroke()
    ctx.arc(hx, hy - r * 0.9, 8, 0, 7); ctx.set_source_rgba(1, 0.8, 0.1, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(3); ctx.stroke()


def _stethoscope(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.set_line_width(5); ctx.set_line_cap(1)
    ctx.move_to(sh[0] - 18, sh[1] - 2); ctx.curve_to(sh[0] - 22, sh[1] + 60, sh[0] + 22, sh[1] + 60, sh[0] + 18, sh[1] - 2); ctx.stroke()
    ctx.set_source_rgba(0.6, 0.62, 0.66, 1); ctx.arc(sh[0] + 4, sh[1] + 58, 8, 0, 7); ctx.fill_preserve(); ctx.set_source_rgba(0.1, 0.1, 0.12, 1); ctx.set_line_width(3); ctx.stroke()


def _apron(ctx, hx, hy, r, sh, hip):
    c = tuple(_CUR.get("apron_color", (0.12, 0.45, 0.3)))
    ctx.set_source_rgba(*c, 1); ctx.set_line_width(6)
    ctx.move_to(sh[0] - 22, sh[1] + 30); ctx.line_to(sh[0] + 22, sh[1] + 30); ctx.line_to(sh[0] + 34, hip[1] + 52); ctx.line_to(sh[0] - 34, hip[1] + 52); ctx.close_path()
    ctx.fill_preserve(); ctx.set_source_rgba(0.05, 0.05, 0.07, 1); ctx.stroke()


def _turban(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.97, 0.97, 0.94, 1)
    ctx.arc(hx, hy - 10, r + 5, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.75, 0.75, 0.7, 1); ctx.set_line_width(3)
    for i in range(3):
        ctx.arc(hx, hy - 10, r - 4 + i * 4, math.pi * 1.05, math.pi * 1.95); ctx.stroke()


def _crown(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(1, 0.8, 0.1, 1)
    ctx.move_to(hx - r * .7, hy - r + 6); ctx.line_to(hx - r * .7, hy - r - 28); ctx.line_to(hx - r * .3, hy - r - 8)
    ctx.line_to(hx, hy - r - 34); ctx.line_to(hx + r * .3, hy - r - 8); ctx.line_to(hx + r * .7, hy - r - 28); ctx.line_to(hx + r * .7, hy - r + 6); ctx.close_path(); ctx.fill()


def _beard(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(*(tuple(_CUR.get('beard_color', (0.12, 0.08, 0.06))) + (1,)))
    ctx.arc(hx, hy + 4, r + 2, math.pi * 0.1, math.pi * 0.9); ctx.arc_negative(hx, hy - 12, r - 6, math.pi * 0.85, math.pi * 0.15); ctx.fill()


def _chef(ctx, hx, hy, r, sh, hip):
    ink = (0.05, 0.05, 0.07, 1); ctx.set_line_join(1)
    for dx, dy, rr in ((-r * .5, 6, .42), (r * .5, 6, .42), (0, -8, .52)):
        ctx.new_path(); ctx.arc(hx + dx, hy - r - 14 + dy, r * rr, 0, 7); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.set_line_width(7); ctx.stroke()
    ctx.new_path(); ctx.rectangle(hx - r * .72, hy - r - 6, r * 1.44, 24); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgba(*ink); ctx.stroke()


def _bowtie(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.75, 0.1, 0.15, 1)
    ctx.move_to(sh[0], sh[1] + 6); ctx.line_to(sh[0] - 16, sh[1] - 2); ctx.line_to(sh[0] - 16, sh[1] + 14); ctx.close_path(); ctx.fill()
    ctx.move_to(sh[0], sh[1] + 6); ctx.line_to(sh[0] + 16, sh[1] - 2); ctx.line_to(sh[0] + 16, sh[1] + 14); ctx.close_path(); ctx.fill()


def _hat(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.15, 0.12, 0.1, 1)
    ctx.rectangle(hx - r - 14, hy - r + 6, 2 * r + 28, 9); ctx.fill()
    ctx.rectangle(hx - r * .62, hy - r - 38, r * 1.24, 46); ctx.fill()


def _scarf(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.8, 0.25, 0.2, 1); ctx.set_line_width(14)
    ctx.move_to(sh[0] - 24, sh[1] + 2); ctx.line_to(sh[0] + 24, sh[1] + 2); ctx.stroke()
    ctx.rectangle(sh[0] + 6, sh[1], 14, 40); ctx.fill()


def _headband(ctx, hx, hy, r, sh, hip):
    ctx.set_source_rgba(0.9, 0.2, 0.2, 1); ctx.set_line_width(9)
    ctx.arc(hx, hy - 8, r - 1, math.pi * 1.04, math.pi * 1.96); ctx.stroke()


ACC_EXTRA = {"glasses": _glasses, "hair": _hair, "hijab": _hijab, "turban": _turban, "crown": _crown, "beard": _beard, "chef": _chef,
             "bowtie": _bowtie, "hat": _hat, "scarf": _scarf, "headband": _headband, "sunglasses": _sunglasses,
             "police_cap": _police_cap, "stethoscope": _stethoscope, "apron": _apron}


def set_look(look):
    global _CUR
    _CUR = look
