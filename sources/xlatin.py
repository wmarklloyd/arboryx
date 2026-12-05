"""Extended Latin letters, Latin-1 symbols, IPA subset, spacing modifiers, superscripts."""
import math
import numpy as np
import engine as E
from scipy.ndimage import minimum_filter1d

import glyphs as G
import xfigures
import xcore as X
import xcompose
from xcore import reg, field, shift, mirror_x, mirror_y, rot180, scale, resample, bbox
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, Pen, stroke, empty,
                    keep_right, keep_left, keep_above, keep_below, stroke_end, XX, YY, _win)
from glyphs import (foot, bracket, stem_with_flag, ring, dbowl, diag, dgw, c_stroke, hook_with_ball,
                    n_arch, ustem, userifs, beak, HS, vee, period_dot)

F = lambda ch, p: field(ord(ch), p)


@reg(0x0057)
def g_W_balanced(p):
    # Ease only the left inner diagonal in the narrow Bold Mono W, opening the
    # white channel beside its steep outer-left stroke without changing the
    # proportional silhouette or the opposite valley.
    if p.bold and not p.prop:
        return G.g_W(p, inner_left_factor=0.90)
    return G.g_W(p)


# ------------------------------------------------------------------ helpers
def squeeze(f, sx, x0, x1, dil):
    """Compress horizontally into x0..x1, then thicken vertical strokes by `dil` units each side."""
    b = bbox(f)
    g = resample(f, sx, 1.0, b[0], 0, x0, 0)
    if dil > 0:
        g = minimum_filter1d(g, size=int(2 * dil / E.STEP + 1), axis=1)
    return g


def small_bold(p, k):
    """Extra weight for scaled-down forms (small sizes need relatively heavier strokes). Bold is
    already heavy: the same addition there closes small counters and joins balls to bowls."""
    return p.SC * k * (0.55 if p.bold else 1.0)


def bowl_slash(x0, y0, x1, y1, width, p):
    """Relieve a slash locally where it crosses a Bold round bowl."""
    if not p.bold:
        return diag(x0, y0, x1, y1, width)
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    extension = 80
    ex, ey = dx / length * extension, dy / length * extension
    rs, cs = _win(min(x0 - ex, x1 + ex), min(y0 - ey, y1 + ey),
                  max(x0 - ex, x1 + ex), max(y0 - ey, y1 + ey))
    X, Y = XX[rs, cs], YY[rs, cs]
    t = ((X - x0) * dx + (Y - y0) * dy) / (length * length)
    side = np.abs((X - x0) * dy - (Y - y0) * dx) / length
    lower = np.exp(-0.5 * ((t - 0.18) / 0.075) ** 2)
    upper = np.exp(-0.5 * ((t - 0.82) / 0.075) ** 2)
    local_weight = 1 - 0.14 * np.maximum(lower, upper)
    field = empty()
    field[rs, cs] = side - width * local_weight / 2
    lo, hi = min(y0, y1), max(y0, y1)
    return I(field, keep_above(lo), keep_below(hi))


def sup(f, p, base_y=318, s=0.6, cx=300, embolden_factor=0.075):
    """Superior (raised, scaled, emboldened) version of a field whose baseline is y=0."""
    return scale(f, s, 300, 0, cx, base_y, embolden=small_bold(p, embolden_factor))


def inf(f, p, base_y=-150, s=0.6, cx=300):
    return scale(f, s, 300, 0, cx, base_y, embolden=small_bold(p, 0.075))


def smallcap(f, p):
    s = (p.xh + 8) / p.cap
    return scale(f, s, 300, 0, 300, 0, embolden=(p.S - s * p.SC) / 2)


def bar(p, x0, x1, y, t=None):
    t = p.Hb if t is None else t
    return rect(x0, y - t / 2, x1, y + t / 2)


# ------------------------------------------------------------------ special decompositions
def _sp(cp, base, marks, **ov):
    xcompose.SPECIAL[cp] = {'parts': (base, marks), 'ov': ov}


# Latvian/Livonian: comma below (not cedilla); g takes a turned comma above
for _cp, _b in ((0x0122, 'G'), (0x0136, 'K'), (0x0137, 'k'), (0x013B, 'L'), (0x013C, 'l'),
                (0x0145, 'N'), (0x0146, 'n'), (0x0156, 'R'), (0x0157, 'r')):
    _sp(_cp, ord(_b), [0x0326])
_sp(0x0123, ord('g'), [0x0312])


# apostrophe-style caron on d, l, t, L
def _caronalt(cp, base, x, y):
    def fn(p):
        f = field(ord(base), p)
        m = X.m_caronalt(p, round_factor=0.48 if cp in (0x010F, 0x013E, 0x0165) and p.bold else 0.55)
        # heavier stems and the italic's slanted head crowd the apostrophe: stand it further right
        dx = ((22 if p.bold else 0) + (10 if p.italic else 0)) if x < 500 else 0   # ď: already at the cell edge
        if cp == 0x010F:
            dx = (26 if p.bold else 0) + (10 if p.italic else 0)
        elif cp == 0x013D and p.bold:
            # Keep the side caron clear of the long top serif in the heavier caps.
            dx += 60
        return U(f, shift(m, x + dx - 300, y))
    reg(cp)(fn)


_caronalt(0x010F, 'd', 566, 586)
_caronalt(0x013E, 'l', 420, 590)
_caronalt(0x0165, 't', 372, 536)
_caronalt(0x013D, 'L', 330, 540)


# ------------------------------------------------------------------ Latin-1 punctuation & symbols
@reg(0x00A1)
def g_exclamdown(p):
    return rot180(F('!', p), 262)


@reg(0x00BF)
def g_questiondown(p):
    terminal_ball_scale = 0.9 if p.bold else 1.0
    return rot180(G.g_quest(p, terminal_ball_scale), 262)


@reg(0x00A2)
def g_cent(p):
    c = F('c', p)
    x = 312 + (12 if p.bold else 0)
    return U(c, rect(x - p.OP * 0.34, -90, x + p.OP * 0.34, p.xh + 90))


@reg(0x00A3)
def g_sterling(p):
    S = p.SC
    pen = p.penU
    wt = pen.width(0)
    nodes = [(466, p.cap - 132, 98), (352, p.cap + p.o - wt / 2, 180), (240, p.cap - 150, -90),
             (236, 130, -92), (234, p.Hb * 0.5, -90)]       # the stem runs straight into the base
    st = stroke(nodes, pen, widths=[p.C, wt, S, S, S])
    st = I(st, keep_above(0))
    st = SU(st, circle(450, p.cap - 150, p.ball), p.k)
    base = rect(110, 0, 506, p.Hb + 8)
    bar_weight = p.Hb * (0.78 if p.bold else 1.0)
    xbar = rect(120, 320, 410, 320 + bar_weight)
    return U(SU(st, base, 16), xbar, G.beak(p, 506, 0, 120, "up", "right"))


@reg(0x00A4)
def g_currency(p):
    w = p.OP * 0.85
    c = (300, p.ma)
    ring_weight = p.OP * (0.70 if p.bold else 0.85)
    r = ring(c[0], c[1], 150, 150, ring_weight, ring_weight, n=2, rot=0)
    f = r
    for a in (45, 135, 225, 315):
        aa = math.radians(a)
        f = U(f, line(c[0] + 130 * math.cos(aa), c[1] + 130 * math.sin(aa),
                      c[0] + 220 * math.cos(aa), c[1] + 220 * math.sin(aa), w))
    return f


@reg(0x00A5)
def g_yen(p):
    y = F('Y', p)
    # Keep the two currency strokes distinct at bold weights.
    thickness = min(p.Hb, 40)
    if p.bold:
        # Leave a measured opening on each side of the upright: the rules remain
        # two horizontal strokes, but no longer weld into the heavy Y stem.
        stem = p.SC
        sl = 300 - stem / 2 + 4
        clearance = 16
        def split_bar(ypos):
            return U(bar(p, 130, sl - clearance, ypos, thickness),
                     bar(p, sl + stem + clearance, 470, ypos, thickness))
        return U(y, split_bar(270), split_bar(120))
    return U(y, bar(p, 130, 470, 270, thickness),
             bar(p, 130, 470, 120, thickness))


@reg(0x00A6)
def g_brokenbar(p):
    w = p.OP
    return U(rect(300 - w / 2, p.desc, 300 + w / 2, p.ma - 60), rect(300 - w / 2, p.ma + 60, 300 + w / 2, p.asc + 40))


@reg(0x00A7)
def g_section(p):
    S = p.S
    wt = p.pen.width(0) + 2
    nodes = [(444, 604, 96), (300, 724 - wt / 2, 180), (156 + S * 0.4, 606, -90), (300, 470, -22),
             (454 - S * 0.42, 330, -90), (330, 190, -160)]
    middle_weight = S * (0.64 if p.bold else 0.8)
    a = stroke(nodes, p.pen, widths=[p.C, wt, S * 0.85, middle_weight, S * 0.85, p.C * 1.2])
    a = SU(a, circle(426, 596, p.ball * 0.85), p.k)
    return U(a, rot180(a, 332))


def _spacing_mark(cp, mark_cp, y=None, case=False):
    def fn(p):
        m = X.mark_field(mark_cp, p, case)
        yy = (p.xh + X.TOP_GAP_LC) if y is None else y
        return shift(m, 0, yy)
    reg(cp)(fn)


_spacing_mark(0x00A8, 0x0308)
_spacing_mark(0x00AF, 0x0304)


@reg(0x00B4)
def g_acute_spacing(p):
    # Trim the broad top cut only in Bold spacing acute; combining accents retain the shared mark.
    m = X.m_acute(p, bold_top_factor=0.92 if p.bold else 1.0)
    return shift(m, 0, p.xh + X.TOP_GAP_LC)


_spacing_mark(0x02C6, 0x0302)
@reg(0x02C7)
def g_caron_spacing(p):
    y = p.xh + X.TOP_GAP_LC
    if p.bold:
        # Lengthen only the spacing caron's lower point; compensate its outer-end rise.
        extension = 8
        m = X.m_caron(p, height_factor=(150 + extension) / 150)
        y -= extension
    else:
        m = X.mark_field(0x030C, p)
    return shift(m, 0, y)
@reg(0x02D8)
def g_breve_spacing(p):
    y = p.xh + X.TOP_GAP_LC
    if p.bold:
        m = X.m_breve(p, center_factor=0.62)
    else:
        m = X.mark_field(0x0306, p)
    return shift(m, 0, y)
_spacing_mark(0x02D9, 0x0307)
_spacing_mark(0x02DA, 0x030A)
_spacing_mark(0x02DC, 0x0303)
_spacing_mark(0x02DD, 0x030B)
_spacing_mark(0x02C9, 0x0304)


@reg(0x00A8)
def g_dieresis_spacing(p):
    # Keep the combining diaeresis unchanged; only the Bold Italic spacing mark needs less width.
    r = p.dot * 0.88 * (0.94 if p.bold else 1.0)
    rx = r * (0.88 if p.bold and p.italic else 1.0)
    d = 96
    marks = U(ellipse(300 - d, r, rx, r), ellipse(300 + d, r, rx, r))
    return shift(marks, 0, p.xh + X.TOP_GAP_LC)


@reg(0x00B8)
def g_cedilla_sp(p):
    return X.m_cedilla(p)


@reg(0x02DB)
def g_ogonek_sp(p):
    # Ease the Bold spacing hook's inside bend without changing combining ogonek forms.
    return X.m_ogonek(p, inner_turn_factor=0.90 if p.bold else 1.0)


def _circled_letter(ch, p):
    w = p.OP * 0.72
    r = ring(300, 330, 266, 300, w * 1.05, w * 0.95, n=2, rot=0)
    inner_scale = 0.42 if ch == 'R' else (0.46 if p.bold else 0.5)
    embolden_factor = 0.02 if ch == 'a' and p.bold else 0.05
    if ch == 'a' and p.italic:
        # Shorten only the circled italic a's rising terminal; ordinary italic a is unchanged.
        source = X.ITALIC[ord('a')](p, circled_terminal_shorten=10)
    else:
        source = F(ch, p)
    if ch == 'R' and p.bold:
        inner = resample(source, inner_scale, 0.40, 300, 350, 300, 330,
                         embolden=small_bold(p, embolden_factor))
    elif ch == 'C' and p.bold:
        inner = resample(source, 0.44, inner_scale, 300, 350, 300, 330,
                         embolden=small_bold(p, embolden_factor))
    elif ch == 'P' and p.bold:
        inner = resample(source, 0.44, inner_scale, 300, 350, 300, 330,
                         embolden=small_bold(p, embolden_factor))
    else:
        inner = scale(source, inner_scale, 300, 350, 300, 330,
                      embolden=small_bold(p, embolden_factor))
    if ch == 'A' and p.bold:
        # Ease only the bold circled A's feet away from the lower ring; keep the ring fixed.
        inner = resample(inner, 0.96, 1.0, 300, 330, 300, 330)
    return U(r, inner)


@reg(0x00A9)
def g_copyright(p):
    return _circled_letter('C', p)


@reg(0x00AE)
def g_registered(p):
    return _circled_letter('R', p)


@reg(0x2117)
def g_published(p):
    return _circled_letter('P', p)


@reg(0x00AA)
def g_ordfeminine(p):
    a = sup(F('a', p), p, base_y=352, s=0.58)
    return U(a, _ord_bar(p))


@reg(0x00BA)
def g_ordmasculine(p):
    o_boldness = 0.04 if p.bold else 0.075
    o = scale(F('o', p), 0.58, 300, 0, 300, 352,
              embolden=small_bold(p, o_boldness))
    return U(o, _ord_bar(p))


def _ord_bar(p, base_y=352):
    """The underline of ª º: clear of the letter by a gap that survives at text sizes."""
    t = p.Hb * 0.8
    top = base_y - 44 - (20 if p.bold else 0)
    return rect(170, top - t, 430, top)


def _chev(p, x, y, w, h, left=True, sz=1.0):
    t = p.OP * 0.82
    if left:
        a = line(x + w, y + h, x, y, t)
        b = line(x, y, x + w, y - h, t)
    else:
        a = line(x - w, y + h, x, y, t)
        b = line(x, y, x - w, y - h, t)
    join_r = t * (0.40 if p.bold else 0.5)
    return U(a, b, circle(x, y, join_r))


@reg(0x00AB)
def g_guillemetleft(p):
    y = p.xh / 2
    return U(_chev(p, 150, y, 120, 140), _chev(p, 320, y, 120, 140))


@reg(0x00BB)
def g_guillemetright(p):
    return mirror_x(g_guillemetleft(p))


@reg(0x2039)
def g_guilsinglleft(p):
    return _chev(p, 236, p.xh / 2, 130, 150)


@reg(0x203A)
def g_guilsinglright(p):
    return mirror_x(g_guilsinglleft(p))


@reg(0x00AC)
def g_logicalnot(p):
    w = p.OP
    drop = w * (0.82 if p.bold else 1.0)
    return U(rect(90, p.ma + 40 - w / 2, 510, p.ma + 40 + w / 2),
             rect(510 - drop, p.ma - 130, 510, p.ma + 40))


# U+00AD soft hyphen: not encoded (fontspector soft_hyphen; GF drops it)


@reg(0x00B0)
def g_degree(p):
    w = min(p.OP * 0.85, 50 if p.bold else 65)
    return ring(300, p.cap - 120, 112, 120, w * 1.05, w * 0.95, n=2, rot=0)


@reg(0x00B1)
def g_plusminus(p):
    w = p.OP
    stem_bottom = p.ma - 110 + (25 if p.bold else 0)
    pl = U(rect(110, p.ma + 70 - w / 2, 490, p.ma + 70 + w / 2), rect(300 - w / 2, stem_bottom, 300 + w / 2, p.ma + 250))
    return U(pl, rect(110, p.ma - 190 - w / 2, 490, p.ma - 190 + w / 2))


@reg(0x2213)
def g_minusplus(p):
    w = p.OP
    stem_top = p.ma + (90 if p.bold else 110)
    pl = U(rect(110, p.ma - 70 - w / 2, 490, p.ma - 70 + w / 2), rect(300 - w / 2, p.ma - 250, 300 + w / 2, stem_top))
    return U(pl, rect(110, p.ma + 190 - w / 2, 490, p.ma + 190 + w / 2))


@reg(0x00B5)
def g_micro(p):
    return field(0x03BC, p)


@reg(0x00B6)
def g_pilcrow(p):
    S = p.S
    bowl = ellipse(250, 520, 150, 180)
    stem_w = S * (0.65 if p.bold else 0.75)
    s1 = rect(300, p.desc + 30, 300 + stem_w, p.cap)
    s2 = rect(440, p.desc + 30, 440 + stem_w, p.cap)
    top = rect(250, p.cap - p.Hb, 440 + stem_w, p.cap)
    return U(I(bowl, keep_left(320)), s1, s2, top)


@reg(0x00B7)
def g_middot(p):
    r = p.dot * 0.92
    rx = r * (0.9 if p.bold and p.italic else 1.0)
    return ellipse(300, p.ma, rx, r)


@reg(0x2219)
def g_bullet_op(p):
    return circle(300, p.ma, p.dot * 0.92)


@reg(0x22C5)
def g_dotmath(p):
    r = p.dot * 0.8
    if p.bold and p.italic:
        return ellipse(300, p.ma, r * 0.82, r)
    return circle(300, p.ma, r)


@reg(0x00D7)
def g_multiply(p):
    w = p.OP
    d = 165
    if p.bold:
        def eased_diagonal(x0, y0, x1, y1):
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            zone = 82
            relief = 0.12
            nodes = []
            widths = []
            for i in range(17):
                t = i / 16
                distance = abs(t - 0.5) * length
                u = min(1.0, distance / zone)
                smooth = u * u * (3 - 2 * u)
                factor = 1 - relief * (1 - smooth)
                nodes.append((x0 + dx * t, y0 + dy * t, math.degrees(math.atan2(dy, dx))))
                widths.append(w * factor)
            return stroke(nodes, p.pen, widths=widths)

        return U(eased_diagonal(300 - d, p.ma - d, 300 + d, p.ma + d),
                 eased_diagonal(300 - d, p.ma + d, 300 + d, p.ma - d))
    return U(line(300 - d, p.ma - d, 300 + d, p.ma + d, w), line(300 - d, p.ma + d, 300 + d, p.ma - d, w))


@reg(0x00F7)
def g_divide(p):
    w = p.OP
    return U(rect(100, p.ma - w / 2, 500, p.ma + w / 2), circle(300, p.ma + 175, p.dot * 0.9),
             circle(300, p.ma - 175, p.dot * 0.9))


# ------------------------------------------------------------------ Latin letters
@reg(0x00C6)
def g_AE(p):
    S = p.SC * 0.84
    xs = 268
    st = rect(xs, 0, xs + S, p.cap)
    dg = diag(42, 0, xs + 30, p.cap, p.HC * (1.0 if p.bold else 1.2), ylo=0, yhi=p.cap)
    dg = I(dg, keep_left(xs + S))
    cb = rect(100, 215, xs + 4, 215 + p.Hb)
    top = rect(150, p.cap - p.Hb, 520, p.cap)
    mid = rect(xs, 344, 486, 344 + p.Hb)
    bot = rect(xs, 0, 540, p.Hb + 6)
    f = U(st, dg, cb, top, mid, bot, beak(p, 520, p.cap, 150, 'down', 'right'),
          beak(p, 540, 0, 170, 'up', 'right'),
          poly([(486, 344 - 46), (486, 344 + p.Hb + 46), (462, 344 + p.Hb), (462, 344)]))
    return bracket(p, f, foot(p, 20, 140), foot(p, xs - 40, xs + S, y=0), k=p.k * 0.7)


@reg(0x00E6)
def g_ae(p):
    a = squeeze(F('a', p), 0.56, 52, 0, 8)
    e = squeeze(F('e', p), 0.56, 300, 0, 8)
    a = I(a, keep_left(330))
    return U(a, shift(e, 0 if p.italic else -30, 0))


@reg(0x0152)
def g_OE(p):
    S = p.SC * 0.8
    xs = 300
    o = G.oe_bowl(p, 40, xs, S, p.SC * (0.68 if p.bold else 0.8))
    st = rect(xs, 0, xs + S, p.cap)
    top = rect(xs, p.cap - p.Hb, 540, p.cap)
    bot = rect(xs, 0, 550, p.Hb + 6)
    mid = rect(xs, 344, 500, 344 + p.Hb)
    return U(o, st, top, bot, mid, beak(p, 540, p.cap, 140, 'down', 'right'),
             beak(p, 550, 0, 160, 'up', 'right'),
             poly([(500, 344 - 44), (500, 344 + p.Hb + 44), (476, 344 + p.Hb), (476, 344)]))


@reg(0x0153)
def g_oe(p):
    o = squeeze(F('o', p), 0.56, 46, 0, 8)
    e = squeeze(F('e', p), 0.56, 300, 0, 8)
    return SU(I(o, keep_left(330)), e, 12)


@reg(0x00D8)
def g_Oslash(p):
    o = F('O', p)
    return U(o, bowl_slash(92, -40, 508, p.cap + 40, p.HC * 1.25, p))


@reg(0x00F8)
def g_oslash(p):
    o = F('o', p)
    return U(o, bowl_slash(110, -40, 490, p.xh + 40, p.HC * 1.2, p))


@reg(0x00D0, 0x0110)
def g_Eth(p):
    d = F('D', p)
    bar_end = 252 if p.bold else 230
    return U(d, rect(30, 330, bar_end, 330 + p.Hb))


@reg(0x0111)
def g_dcroat(p):
    d = F('d', p)
    bar_y = p.asc - 160 - (24 if p.bold else 0)
    return U(d, rect(360, bar_y, 540, bar_y + p.Hb))


@reg(0x00F0)
def g_eth(p):
    S = p.S
    o = ring(300, 250, 206, 250 + p.o, S * p.rnd, p.C, rot=8)
    wt = p.pen.width(0)
    nodes = [(250 + 206 - S * 0.5 + (16 if p.bold else 0), 250, 90),
             (420, 560, 112), (230, p.asc - 10, 150)]
    middle_width = S * (0.62 if p.bold else 0.75)
    arm = stroke(nodes, p.pen, widths=[S, middle_width, p.C])
    crs = line(260, 560, 440, 680, p.Hb)
    return U(o, I(arm, keep_above(240)), crs)


@reg(0x00DE)
def g_Thorn(p):
    S = p.SC
    sl, sr = 96, 96 + S
    st = ustem(p, sl, sr)
    bw = dbowl(sl + 10, 140, 560, 520, S * 1.05, p.C, p.C + 4,
               n=2.05 if p.bold else 2.3)
    f = U(st, bw)
    return bracket(p, f, foot(p, sl - 50, sr + 60, y=p.cap, top=True), foot(p, sl - 52, sr + 70))


@reg(0x00FE)
def g_thorn(p):
    S = p.S
    sl, sr = 92, 92 + S
    st = stem_with_flag(p, sl, sr, p.desc, p.asc, 48)
    bw = G.bowl_right(p, sl, sr, 512, 0, p.xh, corner_close=0.30 if p.bold else 0.24)
    f = U(st, bw)
    return bracket(p, shift(f, 13, 0), foot(p, sl - 52 + 13, sr + 64 + 13, y=p.desc))


@reg(0x00DF)
def g_germandbls(p):
    S = p.S
    sl, sr = 96, 96 + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.asc - 170)
    wt = p.pen.width(0) + 4
    up = stroke([(c, p.asc - 180, 90), (300, p.asc + p.o - wt / 2, 0), (450, p.asc - 160, -90),
                 (330, 420, -150), (320, 400, -60)],
                p.pen, widths=[S, wt, S * 0.95, p.C * 1.2, p.C * 1.2])
    lo = stroke([(322, 404, -20), (490 - S * 0.5, 210, -90), (350, -p.o + wt / 2, 180), (286, 56, 140)],
                p.pen, widths=[p.C * 1.2, S, wt, p.C])
    lo = SU(lo, circle(296, 70, p.ball * 0.82), p.k)
    f = U(st, up, lo)
    return bracket(p, f, foot(p, sl - 50, sr + 30))


@reg(0x1E9E)
def g_Germandbls(p):
    S = p.SC
    sl, sr = 96, 96 + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.cap - 170)
    wt = p.penU.width(0)
    up = stroke([(c, p.cap - 180, 90), (290, p.cap + p.o - wt / 2, 0), (500, p.cap - 40, -20),
                 (330, 410, -128)], p.penU, widths=[S, wt, p.HC * 1.3, p.HC * 1.3])
    lo = stroke([(322, 404, -20), (500 - S * 0.5, 210, -90), (330, -p.o + wt / 2, 180), (250, 40, 150)],
                p.penU, widths=[p.C * 1.2, S, wt, p.C])
    f = U(st, up, lo)
    return bracket(p, f, foot(p, sl - 50, sr + 30))


@reg(0x0126)
def g_Hbar(p):
    return U(F('H', p), rect(40, 520, 560, 520 + p.Hb))


@reg(0x0127)
def g_hbar(p):
    # Ease the upright h ascender flag while retaining the stronger right projection.
    dx = 20 if not p.italic else 0
    return U(F('h', p), rect(40 + dx, p.asc - 160, 330 + dx, p.asc - 160 + p.Hb))


@reg(0x0132)
def g_IJ(p):
    i = squeeze(F('I', p), 0.5, 40, 0, 12)
    j = squeeze(F('J', p), 0.52, 290, 0, 12)
    if p.bold and p.italic:
        # Open only the lower I-foot/J-ball contact in Mono Bold Italic; retain
        # the upper cap-serif relationship and fixed cell width.
        j = X.shift_lower(j, 24, 240)
    return U(i, j)


def ij_anchor_field(cp, p):
    """Unadjusted IJ shape used to keep the established mark anchors stable."""
    if cp == 0x0132:
        return U(squeeze(F('I', p), 0.5, 40, 0, 12),
                 squeeze(F('J', p), 0.52, 290, 0, 12))
    return U(squeeze(F('i', p), 0.54, 30, 0, 12),
             squeeze(F('j', p), 0.56, 270, 0, 12))


@reg(0x0133)
def g_ij(p):
    i = squeeze(F('i', p), 0.54, 30, 0, 12)
    j = squeeze(F('j', p), 0.56, 270, 0, 12)
    return U(i, j)


@reg(0x0138)
def g_kgreenlandic(p):
    S = p.S
    sl, sr = 96, 96 + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 50)
    arm = diag(sr - 20, 120, 452, p.xh, p.HC * 1.08, ylo=100, yhi=p.xh)
    arm = I(arm, keep_right(sr - 30))
    # Open the Bold fork and keep its descending leg from flaring into the lower foot.
    leg_start = 318 if p.bold else 300
    leg_width = S * (0.90 if p.bold else 0.95)
    foot_right = 548 if p.bold else 556
    leg = diag(leg_start, 260, 494, 0, leg_width, ylo=0, yhi=280)
    leg = I(leg, keep_right(sr))
    f = U(st, arm, leg)
    f = bracket(p, f, foot(p, 362, 556, y=p.xh, top=True), k=p.k * 0.6)
    return bracket(p, f, foot(p, sl - 50, sr + 50), foot(p, 400, foot_right))


@reg(0x013F)
def g_Ldot(p):
    return U(F('L', p), circle(420, 360, p.dot))


@reg(0x0140)
def g_ldot(p):
    return U(shift(F('l', p), -40, 0), circle(470, 360, p.dot))


@reg(0x0141)
def g_Lslash(p):
    # Keep the lower-left slash end subordinate to the footing while it still
    # projects beyond the serif; lighten the thick Bold crossing at the stem.
    x0 = 72 if p.bold else 40
    w = p.Hb * (0.96 if p.bold else 1.05)
    return U(F('L', p), line(x0, 260, 330, 460, w))


@reg(0x0142)
def g_lslash(p):
    l = F('l', p)
    w = p.Hb * (0.96 if p.bold and p.italic else 1.05)
    return U(l, line(150, 300, 440, 480, w))


@reg(0x0149)
def g_napostrophe(p):
    n = squeeze(F('n', p), 0.8, 130, 0, 6)
    ap = scale(field(0x2019, p), 0.9, 300, 600, 70, 640)
    if p.bold and not p.prop:
        ap = X.shift(ap, dx=-30)
    return U(n, ap)


@reg(0x014A)
def g_Eng(p):
    S = p.SC
    th = p.HC * 1.2
    l0, l1 = 92, 92 + S * 0.96
    r1 = 508
    r0 = r1 - S
    arch = n_arch(p, l0, l1, r0, r1, xh=p.cap, spring=230, shoulder=250, pen=p.penU)
    st = rect(r0, 20, r1, p.cap - 240)
    c = (r0 + r1) / 2
    wb = p.penU.width(0) + 4
    lower_open = (40 if p.bold else 0) + (20 if p.italic else 0)
    hook = hook_with_ball(p, [(c, 30, -90), (c - 120 + lower_open, p.desc + 80, 180), (230 + lower_open, p.desc + 150, 130)],
                          [S, wb, p.C], pen=p.penU, drop=-0.1, dx=14)
    f = U(rect(l0, 0, l1, p.cap), arch, st, hook)
    return bracket(p, f, foot(p, l0 - 46, l1 + 46), foot(p, l0 - 46, l1 + 10, y=p.cap, top=True))


@reg(0x014B)
def g_eng(p):
    S = p.S
    sl, sr = 98, 98 + S
    rr = 502
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    right = rect(rl, -40, rr, p.xh - 210)
    arch = n_arch(p, sl, sr, rl, rr)
    c = (rl + rr) / 2
    wb = p.pen.width(0) + 4
    lower_open = 28 if p.bold else 0
    hook = hook_with_ball(p, [(c, -30, -90), (c - 130 + lower_open, p.desc + wb / 2 - p.o + 6, 180), (260 + lower_open, p.desc + 80, 125)],
                          [S, wb, p.C], drop=-0.2, dx=16)
    f = U(left, arch, right, hook)
    return bracket(p, f, foot(p, sl - 50, sr + 46))


@reg(0x017F)
def g_longs(p):
    S = p.S
    sl = 206
    sr = sl + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.asc - 160)
    wt = p.pen.width(0) + 4
    hook = hook_with_ball(p, [(c, p.asc - 170, 90), (c + 140, p.asc + p.o - wt / 2, 0), (492, p.asc - 70, -62)],
                          [S, wt, p.C], drop=0.3, dx=-14)
    return bracket(p, U(st, hook), foot(p, 104, 430))


@reg(0x0166)
def g_Tbar(p):
    return U(F('T', p), rect(170, 330, 430, 330 + p.Hb))


@reg(0x0167)
def g_tbar(p):
    # Drop the short lower bar slightly in Bold to keep a clear white channel below the crossbar.
    y = 280 if p.bold else 300
    return U(F('t', p), rect(120, y, 380, y + p.Hb))


@reg(0x0192)
def g_florin(p):
    S = p.S
    c = 300
    wt = p.pen.width(0) + 4
    up = stroke([(c, 300, 90), (c + 110, p.asc + p.o - wt / 2, 0), (476, p.asc - 70, -62)], p.pen,
                widths=[S, wt, p.C])
    up = SU(up, circle(476 - 14, p.asc - 70 - p.ball * 0.3, p.ball), p.k * 0.9)
    lower_bend = wt * (0.90 if p.bold else 1.0)
    lo = stroke([(c, 310, -90), (c - 110, p.desc + wt / 2, 180), (124, p.desc + 70, 118)], p.pen,
                widths=[S, lower_bend, p.C])
    lo = SU(lo, circle(124 + 14, p.desc + 70 + p.ball * 0.3, p.ball), p.k * 0.9)
    return U(up, lo, rect(130, p.xh - p.Hb, 470, p.xh))


@reg(0x018F)
def g_Schwa(p):
    # Ease the heavy crossbar locally to open the enclosed lower counter after rotation.
    e = G.g_e(p, bar_weight_factor=0.88) if p.bold else F('e', p)
    e = resample(e, 1.12, 1.35, 300, 0, 300, 0)
    return rot180(e, p.cap / 2)


@reg(0x0259)
def g_schwa(p):
    return rot180(F('e', p), p.xh / 2)


@reg(0x01B7)
def g_Ezh(p):
    S = p.SC
    top = rect(110, p.cap - p.Hb, 480, p.cap)
    dg = diag(480, p.cap - p.Hb, 250, 420, p.S * 0.9, ylo=410, yhi=p.cap - p.Hb / 2)
    wt = p.penU.width(0)
    lo = stroke([(250, 420, -10), (500 - S * 0.5, 210, -90), (290, -p.o + wt / 2, 180), (96, 130, 112)],
                p.penU, widths=[p.S * 0.9, S, wt, p.C])
    lo = SU(lo, circle(120, 150, p.ball), p.k)
    return U(top, dg, lo, beak(p, 110, p.cap, 140, 'down', 'left'))


@reg(0x0292)
def g_ezh(p):
    S = p.S
    top = rect(116, p.xh - p.Hb, 476, p.xh)
    dg = diag(470, p.xh - p.Hb, 250, 270, p.S * 0.9, ylo=262, yhi=p.xh - p.Hb / 2)
    wt = p.pen.width(0)
    lo = stroke([(250, 276, -10), (496 - S * 0.5, 40, -90), (290, p.desc + wt / 2, 180), (100, p.desc + 110, 112)],
                p.pen, widths=[p.S * 0.9, S, wt, p.C])
    lo = SU(lo, circle(122, p.desc + 130, p.ball), p.k * 1.20)
    return U(top, dg, lo, beak(p, 116, p.xh, 120, 'down', 'left'))


@reg(0x01A0)
def g_Ohorn(p):
    # Bring the horn root into the proportional O shoulder; Mono uses its existing union.
    ov = {'horn_inset': 66} if p.prop else None
    return X.compose(ord('O'), [0x031B], p, ov)


# ------------------------------------------------------------------ IPA (subset)
reg(0x0250)(lambda p: rot180(F('a', p), p.xh / 2))           # turned a
@reg(0x0254)                                                   # open o
def g_open_o(p):
    # Ease the heavy upper-arm turn locally, preserving the lower cut and the mirrored c form.
    f = c_stroke(p, 318, p.xh + p.o, -p.o, 96, 470, 496, S=p.S * p.rnd,
                 ball_scale=0.90 if p.bold else 1.0,
                 top_turn_factor=0.90 if p.bold else 1.0)
    return mirror_x(f)
@reg(0x0258)                                                   # reversed e
def g_reversed_e(p):
    return mirror_x(F('e', p))
@reg(0x025F)                                                  # dotless j with stroke
def g_dotlessjstroke(p):
    if p.italic:
        # After rotation, the italic f's lower ball becomes the conspicuous top of the j.
        f = X.ITALIC[ord('f')](p, bottom_ball_factor=0.82)
    else:
        f = F('f', p)
    return rot180(f, p.xh / 2)
@reg(0x0265)                                                       # turned h
def g_turned_h(p):
    if not p.bold:
        return rot180(F('h', p), p.xh / 2)
    if p.italic:
        h = X.ITALIC[ord('h')](p, shoulder_factor=0.90)
    else:
        h = G.g_h(p, shoulder_factor=0.90)
    return rot180(h, p.xh / 2)
@reg(0x026F)
def g_mturned(p):
    # Ease the two counters in the heaviest fixed-pitch italic without changing ordinary m.
    if p.bold and p.italic and not p.prop:
        import xitalic
        base = xitalic.i_m(p, channel_factor=0.88)
    else:
        base = F('m', p)
    return rot180(base, p.xh / 2)
reg(0x0279)(lambda p: rot180(F('r', p), p.xh / 2))           # turned r
@reg(0x028C)  # turned v
def g_turned_v(p):
    flat = 34 if p.bold else 24
    left_width = p.S * (0.92 if p.bold else 0.97)
    right_width = p.HC * 1.08 * (0.88 if p.bold and p.italic else 1.0)
    f, left, right = G.vee(p, p.xh, -10, 92, 508, 300,
                           left_width, right_width, flat)
    f = I(bracket(p, f, foot(p, 92 - 48, 92 + left.wh + 38, y=p.xh, top=True),
                  foot(p, 508 - right.wh - 38, 508 + 48, y=p.xh, top=True), k=p.k * 0.7),
          keep_below(p.xh))
    return rot180(f, p.xh / 2)
@reg(0x028D)  # turned w
def g_turned_w(p):
    if p.bold and p.italic and not p.prop:
        f = G.g_w(p, inner_factor=0.88)
    else:
        f = F('w', p)
    return rot180(f, p.xh / 2)
@reg(0x028E)  # turned y
def g_turned_y(p):
    if p.bold:
        f = G.g_y(p, inner_arm_factor=0.88)
    else:
        f = F('y', p)
    return rot180(f, p.xh / 2)
@reg(0x0281)  # inverted small capital R
def g_inverted_smallcap_R(p):
    if p.bold and not p.italic and not p.prop:
        factor = (p.xh + 8) / p.cap
        f = scale(F('R', p), factor, 300, 0, 300, 0,
                  embolden=(p.S - factor * p.SC) * 0.0)
    else:
        f = smallcap(F('R', p), p)
    return mirror_y(f, p.xh / 2)
for _cp, _ch in ((0x028F, 'Y'), (0x0280, 'R'),
                 (0x1D0D, 'M'), (0x1D1C, 'U')):
    reg(_cp)((lambda ch: (lambda p: smallcap(F(ch, p), p)))(_ch))


@reg(0x0299)
def g_smallcap_B(p):
    # Open both internal bowl counters in this small-cap only; keep capital B
    # and its dependent forms on the shared default construction.
    factor = 0.72 if p.bold else 0.84
    return smallcap(G.g_B(p, counter_factor=factor), p)


@reg(0x1D00)
def g_smallcap_A(p):
    if not p.bold:
        return smallcap(F('A', p), p)
    factor = (p.xh + 8) / p.cap
    # Recover the tiny triangular counter and the separation above the right foot.
    return scale(F('A', p), factor, 300, 0, 300, 0,
                 embolden=(p.S - factor * p.SC) * 0.30)


@reg(0x1D07)
def g_smallcap_E(p):
    if not p.bold:
        return smallcap(F('E', p), p)
    factor = (p.xh + 8) / p.cap
    # The stock cap-sized beak crowds both small-cap apertures after bolding.
    # Shorten only the internal middle wedge; preserve the outside bar and stem.
    return scale(G.e_like(p, mid_tip=24), factor, 300, 0, 300, 0,
                 embolden=(p.S - factor * p.SC) / 2)


@reg(0x1D0B)
def g_smallcap_K(p):
    if not p.bold:
        return smallcap(F('K', p), p)
    factor = (p.xh + 8) / p.cap
    # Reduce the lower diagonal locally to keep its foot junction and stem-side
    # aperture from becoming one heavy wedge at small-cap size.
    return scale(G.g_K(p, smallcap_leg_factor=0.78), factor, 300, 0, 300, 0,
                 embolden=(p.S - factor * p.SC) / 2)


@reg(0x1D1B)
def g_smallcap_T(p):
    if not p.bold:
        return smallcap(F('T', p), p)
    factor = (p.xh + 8) / p.cap
    # Reduce the stem-to-foot bracket so the small-cap baseline does not form a pad.
    return scale(G.g_T(p, smallcap_foot_bracket=0.40), factor, 300, 0, 300, 0,
                 embolden=(p.S - factor * p.SC) / 2)


@reg(0x0274)
def g_smallcap_N(p):
    if not p.bold:
        return smallcap(F('N', p), p)
    # Preserve the small-cap N stems while easing the dense diagonal junction in Bold.
    factor = (p.xh + 8) / p.cap
    return scale(F('N', p), factor, 300, 0, 300, 0,
                 embolden=(p.S - factor * p.SC) * 0.44)


@reg(0x026A)
def g_smallcap_I(p):
    if p.prop:
        return smallcap(F('I', p), p)
    S = p.SC
    sl = 300 - S / 2
    stem = rect(sl, 0, sl + S, p.cap)
    top = rect(sl - 150, p.cap - p.T, sl + S + 150, p.cap)
    bottom = rect(sl - 150, 0, sl + S + 150, p.T)
    f = U(stem, top, bottom)
    factor = (p.xh + 8) / p.cap
    return scale(f, factor, 300, 0, 300, 0, embolden=(p.S - factor * S) / 2)


@reg(0x0262)
def g_smallcap_G(p):
    # Raise only the Bold small-cap G spur to open its inner corner above the lower round.
    if not p.bold:
        return smallcap(F('G', p), p)
    f = G.g_G(p, spur_y=320 if p.bold else 300)
    dx = int(G.SHIFT[p.bold].get('G', 0))
    if dx:
        f = np.roll(f, int(round(dx / E.STEP)), axis=1)
    return smallcap(f, p)


@reg(0x029C)
def g_smallcap_H(p):
    f = smallcap(F('H', p), p)
    return I(f, keep_above(0), keep_below(p.xh))


@reg(0x029F)
def g_smallcap_L(p):
    return I(smallcap(F('L', p), p), keep_above(0))


@reg(0x0251)
def g_alphalatin(p, corner_close=None, foot_left_shift=0):
    S = p.S
    rr = 504
    rl = rr - S
    st = rect(rl, 0, rr, p.xh + 4)
    bw = mirror_x(G.bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh,
                               corner_close=(0.34 if p.bold else 0.24)
                               if corner_close is None else corner_close))
    f = U(st, bw)
    return shift(bracket(p, f, foot(p, rl - 4 + foot_left_shift, rr + 52)), -10, 0)


reg(0x0252)(lambda p: rot180(field(0x0251, p), p.xh / 2))


@reg(0x0261)
def g_scriptg(p, bowl_corner_close=0.24, lower_hook_factor=1.0):
    S = p.S
    rr = 500
    rl = rr - S
    st = rect(rl, -40, rr, p.xh + 4)
    bw = mirror_x(G.bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh,
                                corner_close=bowl_corner_close))
    c = (rl + rr) / 2
    wb = p.pen.width(0) + 4
    hook = hook_with_ball(p, [(c, -30, -90), (c - 150, p.desc + wb / 2 - p.o + 6, 180), (130, p.desc + 84, 125)],
                          [S, wb * lower_hook_factor, p.C * lower_hook_factor],
                          R=p.ball * (0.92 if lower_hook_factor < 1.0 else 1.0),
                          drop=-0.2, dx=16)
    return shift(U(st, bw, hook), -10, 0)


@reg(0x0268)
def g_ibar(p):
    if p.bold and p.italic:
        # Open the returning i hook in Bold Italic without changing the crossbar.
        import xitalic
        stem = xitalic._i_stem(p, False, exit_waist_factor=0.9)
    else:
        stem = field(0x0131, p)
    if p.bold:
        bar = rect(150, 220, 460, 220 + p.Hb * 0.84)
    else:
        bar = rect(150, 250, 460, 250 + p.Hb)
    return U(stem, bar)


@reg(0x0289)
def g_ubar(p):
    thickness = p.Hb * (0.86 if p.bold else 1.0)
    return U(F('u', p), rect(40, 250, 560, 250 + thickness))


@reg(0x0275)
def g_obar(p):
    if p.bold and p.italic:
        # Keep the full crossing weight but ease the bar ends where Bold Italic pinches the upper counter.
        y, half = 260, p.C * 0.52 * 0.88
        bar = rect(110, y - half, 490, y + half)
    else:
        bar = rect(110, 260 - p.C * 0.52, 490, 260 + p.C * 0.52)
    return U(F('o', p), bar)


@reg(0x026B)
def g_lmidtilde(p):
    t = X.m_tilde(p)
    return U(F('l', p), shift(t, -6, 330))


@reg(0x0283)
def g_esh(p):
    # Esh shares the integral's sweep but needs smaller terminals in Bold so
    # its narrow spine can turn into both curls without dark terminal masses.
    import xmath
    return xmath._integral(p, terminal_scale=0.86 if p.bold else 1.0)


@reg(0x0294)
def g_glottal(p):
    q = F('?', p)
    q = I(q, keep_above(200))
    return U(q, rect(300 - p.S * 0.45, 0, 300 + p.S * 0.45, 260))


reg(0x0295)(lambda p: mirror_x(field(0x0294, p)))


@reg(0x02C8)
def g_vertline_mod(p):
    return rect(300 - p.OP * 0.38, p.xh + 60, 300 + p.OP * 0.38, p.cap + 40)


@reg(0x02CC)
def g_lowvertline(p):
    return rect(300 - p.OP * 0.38, -200, 300 + p.OP * 0.38, -20)


@reg(0x02D0)
def g_triangcolon(p):
    t = p.dot * 1.35 * (0.90 if p.bold else 1.0)
    a = poly([(300 - t * 0.8, p.xh), (300 + t * 0.8, p.xh), (300, p.xh - t * 1.3)])
    b = poly([(300 - t * 0.8, 0), (300 + t * 0.8, 0), (300, t * 1.3)])
    return U(a, b)


@reg(0x02D1)
def g_halftriangcolon(p):
    t = p.dot * 1.35
    return poly([(300 - t * 0.8, p.xh), (300 + t * 0.8, p.xh), (300, p.xh - t * 1.3)])


@reg(0x02BC)
def g_apostrophemod(p):
    return field(0x2019, p)


@reg(0x02BB)
def g_turnedcomma(p):
    # Keep the modifier's rising tail, but soften the ball-to-tail throat in Bold.
    # This mirrors quote-left geometry without changing U+2018 or paired quotes.
    shoulder = 0.18 if p.bold else 0.1
    c = scale(G.g_comma(p, shoulder=shoulder), 0.92, 300, 0, 300, 0)
    c = rot180(c, 0)
    b = bbox(c)
    return shift(c, 0, p.cap + 30 - b[3])


@reg(0x02B9)
def g_primemod(p):
    return field(0x2032, p)


@reg(0x02BA)
def g_dblprimemod(p):
    return field(0x2033, p)


@reg(0x02B0)
def g_sup_h(p):
    # A slightly lighter arch endpoint preserves the right branch inside the
    # scaled Bold superscript, where the ordinary h counter otherwise pinches.
    h = G.g_h(p, end_weight_factor=0.92) if p.bold else F('h', p)
    return sup(h, p)


for _cp, _ch in ((0x02E3, 'x'), (0x207F, 'n'), (0x1D43, 'a'),
                 (0x1D58, 'u')):
    if _cp == 0x1D43:
        continue
    reg(_cp)((lambda ch: (lambda p: sup(F(ch, p), p)))(_ch))


@reg(0x1D43)
def g_sup_a(p):
    # Ease only the Bold superscript bowl so its inner turn remains open at text size.
    return sup(F('a', p), p, embolden_factor=0.025 if p.bold else 0.075)


@reg(0x1D49)
def g_sup_e(p):
    # Enlarge the Bold e eye before raising it so it survives the superscript scale.
    base = G.g_e(p, upper_eye_open=48) if p.bold else F('e', p)
    return sup(base, p)


@reg(0x1D52)
def g_sup_o(p):
    # Ease the Bold source ring locally before raising it to keep a clear counter.
    base = G.g_o(p, counter_factor=1.14) if p.bold else F('o', p)
    return sup(base, p)


@reg(0x1D57)
def g_sup_t(p):
    # Lighten the Bold superscript return to keep the lower hook open.
    base = G.g_t(p, return_factor=0.72) if p.bold else F('t', p)
    return sup(base, p)


@reg(0x1D5B)
def g_sup_v(p):
    # Widen only the heavy italic superscript v's upper aperture; keep its point fixed.
    base = G.g_v(p, sup_opening=24) if p.bold and p.italic else F('v', p)
    return sup(base, p)


@reg(0x02E1)
def g_sup_l(p):
    if p.bold and p.italic and not p.prop:
        return sup(G.g_l(p, turn_factor=0.90), p)
    return sup(F('l', p), p)


@reg(0x02E2)
def g_sup_s(p):
    if p.bold:
        return sup(G.g_s(p, lower_turn_factor=0.85), p)
    return sup(F('s', p), p)


@reg(0x02B8)
def g_sup_y(p):
    if p.bold:
        base = G.g_y(p, terminal_turn_factor=0.90)
    else:
        base = F('y', p)
    return sup(base, p)


@reg(0x02B7)
def g_sup_w(p):
    if p.bold and p.italic and not p.prop:
        base = G.g_w(p, inner_factor=0.88)
    else:
        base = F('w', p)
    return sup(base, p)


@reg(0x02B2)
def g_sup_j(p):
    if not (p.bold and p.italic):
        return sup(F('j', p), p)
    factor = 0.88
    if p.prop:
        import xprop
        base = xprop._j(p, dot=True, hook_factor=factor)
    else:
        base = G.g_j(p, hook_factor=factor)
    return sup(base, p)
for _cp, _ch in ((0x2090, 'a'), (0x2091, 'e'), (0x2092, 'o'), (0x2093, 'x'), (0x2095, 'h'),
                 (0x2096, 'k'), (0x2097, 'l'), (0x2098, 'm'), (0x2099, 'n'), (0x209A, 'p'),
                 (0x209B, 's'), (0x209C, 't'),
                 (0x1D64, 'u')):
    reg(_cp)((lambda ch: (lambda p: inf(F(ch, p), p)))(_ch))


@reg(0x1D63)
def g_sub_r(p):
    if not p.bold:
        return inf(F('r', p), p)
    if p.italic:
        import xitalic
        base = xitalic.i_r(p, return_factor=0.85)
    elif p.prop:
        import xprop
        base = xprop.p_r(p, return_factor=0.85)
    else:
        base = G.g_r(p, return_factor=0.85)
    return inf(base, p)


@reg(0x1D65)
def g_sub_v(p):
    # Ease the Bold lower-v arms so the inside angle stays open above the point.
    base = G.g_v(p, weight_factor=0.92) if p.bold else F('v', p)
    return inf(base, p)


@reg(0x1D62)
def g_sub_i(p):
    if p.italic:
        import xitalic
        stem = xitalic._i_stem(p, True, exit_waist_factor=0.9)
    else:
        stem = F('i', p)
    return inf(stem, p)


@reg(0x2071)
def g_sup_i(p):
    if p.bold and p.italic:
        import xitalic
        stem = xitalic._i_stem(p, True, exit_waist_factor=0.9)
    else:
        stem = F('i', p)
    return sup(stem, p)


@reg(0x2C7C)
def g_sub_j(p):
    if p.prop:
        import xprop
        stem = xprop._j(p, True, subscript=True)
    else:
        stem = F('j', p)
    return inf(stem, p)


reg(0x02E0)(lambda p: sup(field(0x0263, p), p))
reg(0x02E4)(lambda p: sup(field(0x0295, p), p))

# superscript / subscript figures and signs
_SUPS = {0x2070: '0', 0x00B9: '1', 0x00B2: '2', 0x00B3: '3', 0x2074: '4', 0x2075: '5', 0x2076: '6',
         0x2077: '7', 0x2078: '8', 0x2079: '9', 0x207A: '+', 0x207B: 0x2212, 0x207C: '=', 0x207D: '(',
         0x207E: ')'}
for _cp, _ch in _SUPS.items():
    def _mk(ch, cp):
        def fn(p):
            src = field(ch, p) if isinstance(ch, int) else F(ch, p)
            if cp == 0x2070 and p.bold:
                # Open the superscript-zero interiors without changing ordinary zero in either family.
                if p.prop:
                    import xprop
                    src = xprop.p_zero(p, counter_factor=1.08)
                else:
                    src = G.g_0(p, slash_factor=0.82)
            if cp == 0x207A and p.bold:
                # Ease the superscript plus's central square without shortening its four projections.
                w = p.OP
                src = U(rect(90, p.ma - w / 2, 510, p.ma + w / 2),
                        rect(300 - w * 0.42, p.ma - 210, 300 + w * 0.42, p.ma + 210))
            if ch in ('(', ')'):
                return sup(src, p, base_y=318 + 0.6 * 200, s=0.6)
            if ch in ('+', '=', 0x2212):
                return sup(shift(src, 0, -p.ma + 350), p)
            return sup(src, p)
        return fn
    reg(_cp)(_mk(_ch, _cp))
    _sub = 0x2080 + (int(_ch) if isinstance(_ch, str) and _ch.isdigit() else
                     {'+': 10, 0x2212: 11, '=': 12, '(': 13, ')': 14}[_ch])

    def _mki(ch):
        def fn(p):
            src = field(ch, p) if isinstance(ch, int) else F(ch, p)
            if ch in ('(', ')'):
                return inf(src, p, base_y=-150 + 0.6 * 200)
            if ch in ('+', '=', 0x2212):
                return inf(shift(src, 0, -p.ma + 350), p)
            return inf(src, p)
        return fn
    reg(_sub)(_mki(_ch))


@reg(0x2081)
def g_sub_one(p):
    # Reduce the upright/foot union only for Bold subscript 1; preserve its flag and foot length.
    if p.bold:
        return inf(G.g_1(p, foot_join=10), p)
    return inf(F('1', p), p)


@reg(0x2080)
def g_sub_zero(p):
    # Open only the Bold subscript-zero interiors while preserving its lowered placement.
    if p.bold:
        if p.prop:
            import xprop
            src = xprop.p_zero(p, counter_factor=1.08)
        else:
            src = G.g_0(p, slash_factor=0.82)
    else:
        src = F('0', p)
    return inf(src, p)



@reg(0x208A)
def g_sub_plus(p):
    # Extend the lower projection so it survives the reduced Bold subscript scale.
    if p.bold:
        w = p.OP
        src = U(rect(90, p.ma - w / 2, 510, p.ma + w / 2),
                rect(300 - w / 2, p.ma - 270, 300 + w / 2, p.ma + 210))
    else:
        src = F('+', p)
    return inf(src, p)


@reg(0x2082)
def g_sub_two(p):
    # Tighten the Bold foot/stroke blend at the lowered scale to remove the swollen left join.
    src = G.g_2(p, foot_join=10) if p.bold else F('2', p)
    return inf(src, p)


@reg(0x2083)
def g_sub_three(p):
    # Relieve the entering edge at the Bold upper-bowl waist; leave the lower bowl untouched.
    src = G.g_3(p, upper_waist_factor=0.8) if p.bold else F('3', p)
    return inf(src, p)


@reg(0x2084)
def g_sub_four(p):
    # The Bold Italic lowered 4 pinches at its small counter; ease only the
    # extra reduction weight while keeping the full-size diagonal and serif.
    src = F('4', p)
    if p.bold and p.italic and not p.prop:
        return scale(src, 0.6, 300, 0, 300, -150, embolden=small_bold(p, 0.045))
    return inf(src, p)


@reg(0x2085)
def g_sub_five(p):
    # Round only the Bold shoulder where the lower bowl meets the upright.
    if p.bold:
        src = G.g_5(p, shoulder_join=p.k * 0.8)
        return inf(src, p)
    return inf(F('5', p), p)


@reg(0x2086)
def g_sub_six(p):
    if p.bold and p.italic:
        return inf(G.g_6(p, counter_shift=(-16, 8)), p)
    return inf(F('6', p), p)


@reg(0x2092)
def g_sub_o(p):
    # Open only the Bold subscript-o counter; retain the common outer contour and placement.
    if p.bold:
        return inf(G.g_o(p, counter_factor=1.08), p)
    return inf(F('o', p), p)


@reg(0x2088)
def g_sub_eight(p):
    # Increase only the vertical counter clearance in lowered Bold eights; preserve outer shape and placement.
    if p.bold:
        return inf(G.g_8(p, counter_clearance=10), p)
    return inf(F('8', p), p)


@reg(0x2091)
def g_sub_e(p):
    # Open only the upper counter of Bold Italic subscript e; keep the lower terminal shape fixed.
    if p.bold and p.italic:
        return inf(G.g_e(p, upper_eye_open=32), p)
    return inf(F('e', p), p)


@reg(0x2093)
def g_sub_x(p):
    if p.bold and p.italic:
        import xitalic
        return inf(xitalic.i_x(p, crossing_factor=0.92), p)
    return inf(F('x', p), p)


@reg(0x2095)
def g_sub_h(p):
    if p.bold:
        return inf(G.g_h(p, end_weight_factor=0.9), p)
    return inf(F('h', p), p)


@reg(0x2096)
def g_sub_k(p):
    if p.bold and p.italic:
        import xitalic
        return inf(xitalic.i_k(p, bend_factor=0.8), p)
    return inf(F('k', p), p)


@reg(0x2097)
def g_sub_l(p):
    if p.bold and p.italic:
        if p.prop:
            import xprop
            return inf(xprop.pi_l(p, turn_factor=0.9), p)
        return inf(G.g_l(p, turn_factor=0.9), p)
    return inf(F('l', p), p)


@reg(0x2098)
def g_sub_m(p):
    if p.bold and p.italic:
        if p.prop:
            import xprop
            src = xprop.pi_m(p, tail_rise=(112, 32))
        else:
            import xitalic
            src = xitalic.i_m(p, channel_factor=0.9)
        return inf(src, p)
    return inf(F('m', p), p)


@reg(0x2099)
def g_sub_n(p):
    if p.bold and p.italic:
        import xitalic
        return inf(xitalic.i_n(p, shoulder_factor=0.9, exit_waist_factor=0.9), p)
    if p.bold:
        return inf(G.g_n(p, shoulder_factor=0.9), p)
    return inf(F('n', p), p)


@reg(0x209A)
def g_sub_p(p):
    # Open the Bold Italic subscript p's inner lower bowl corner without changing
    # full-size p or the regular, bold, and italic subscript forms.
    if p.bold and p.italic:
        import xitalic
        src = xitalic.i_p(p, corner_close=0.36)
    else:
        src = F('p', p)
    return inf(src, p)


@reg(0x209B)
def g_sub_s(p):
    # Lighten only the lower return bend of Bold subscript s; preserve the flat cut.
    if p.bold and not p.italic:
        return inf(G.g_s(p, lower_turn_factor=0.9), p)
    return inf(F('s', p), p)


@reg(0x209C)
def g_sub_t(p):
    # Open only the Bold lower return bend, keeping the crossbar projection fixed.
    if p.bold and not p.italic:
        return inf(G.g_t(p, return_factor=0.8), p)
    return inf(F('t', p), p)


def _frac(num, den, p, cp):
    if xfigures.active(p):
        # The drawn Bold figures: a little smaller and moderately emboldened, so the counters of
        # 6, 8 and 9 stay open; both numbers sit far enough in that neither family has to compress them.
        a = scale(F(num, p) if isinstance(num, str) else num, 0.40, 300, 0, 139, 330, embolden=7)
        b = scale(F(den, p), 0.40, 300, 0, 460, -10, embolden=7)
        return U(a, b, diag(160, -40, 480, p.cap + 40, p.HC * 0.65))   # midway between the two numbers
    # Set back only the numerator contour that crowds the rising slash. This keeps the
    # numeral intact and leaves unrelated fractions on their established alignment.
    nudge = 50 if p.bold and num == '1' else 0
    if cp in (0x2154, 0x2156):                 # ⅔ and ⅖: the 2 foot touches the slash
        nudge = 36
    elif cp == 0x2158:                         # ⅘: the 4 bar reaches the slash
        nudge = 36
    elif cp == 0x00BE and p.bold and not p.prop:  # ¾: heavy Mono 3 bowl touches
        nudge = 36
    elif cp in (0x2157, 0x215C) and p.bold and not p.prop and p.italic:
        nudge = 36                              # ⅗ / ⅜: Mono Bold Italic 3 bowl touches
    a = scale(F(num, p) if isinstance(num, str) else num, 0.42, 300, 0,
              120 - nudge, 330, embolden=p.SC * 0.07)
    b = scale(F(den, p), 0.42, 300, 0, 480, -10, embolden=p.SC * 0.07)
    sl = diag(140, -40, 460, p.cap + 40, p.HC * 0.65)
    return U(a, b, sl)


for _cp, (_n, _d) in {0x00BC: ('1', '4'), 0x00BD: ('1', '2'), 0x00BE: ('3', '4'), 0x2153: ('1', '3'),
                      0x2154: ('2', '3'), 0x2155: ('1', '5'), 0x2156: ('2', '5'), 0x2157: ('3', '5'),
                      0x2158: ('4', '5'), 0x2159: ('1', '6'), 0x215A: ('5', '6'), 0x215B: ('1', '8'),
                      0x215C: ('3', '8'), 0x215D: ('5', '8'), 0x215E: ('7', '8'), 0x2150: ('1', '7'),
                      0x2151: ('1', '9'), 0x2189: ('0', '3')}.items():
    reg(_cp)(lambda p, n=_n, d=_d, cp=_cp: _frac(n, d, p, cp))


@reg(0x028A)
def g_upsilonlatin(p):
    S = p.S
    nodes = [(70, p.xh, -20), (150, p.xh - 70, -80), (116 + S / 2, 230, -90), (300, -p.o + p.C / 2 + 4, 0),
             (484 - S / 2, 230, 90), (450, p.xh - 70, 100), (530, p.xh, 20)]
    left_lower = S * (0.90 if p.bold else 1.0)
    return I(stroke(nodes, p.pen, widths=[p.C, S * 0.8, left_lower, None, S, S * 0.8, p.C]),
             keep_below(p.xh + 6))


@reg(0x027E)
def g_rfishhook(p):
    S = p.S
    sl = 196
    sr = sl + S
    st = rect(sl, 0, sr, p.xh - 140)
    wt = (p.pen.width(0) + 4) * (0.90 if p.bold else 1.0)
    nodes = [((sl + sr) / 2, p.xh - 150, 90), (340, p.xh + p.o - wt / 2, 0), (468, p.xh - 70, -60)]
    arm = hook_with_ball(p, nodes, [S, wt, p.C], drop=0.3, dx=-14)
    return bracket(p, U(st, arm), foot(p, 130, 420))

