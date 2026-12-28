"""Letters and symbols that are not base + mark: Æ æ Ø ø Œ œ Þ þ ß ð Đ đ Ħ ħ Ł ł Ŋ ŋ ..., currency,
section and paragraph marks, copyright signs, superior figures, fractions and the f-ligatures."""
import copy
import math

from amp import narrow_ij
from kit import (K, P, Shape, bowl, drop, flag, foot, ln, meet, move, on, oval, poly, rect, tf, turn)
import lc as L
import uc as U
from lc import LC, ascender, feet, head, italic_baseline_foot
from num import NUM
from punct import tab
from uc import UC, C, beak_down, beak_up, mid_spur, stem

LATIN = {}
LIGATURES = {}


def glyph(*chars):
    def deco(fn):
        for ch in chars:
            LATIN[ch] = (lambda c: lambda p: fn(p, c))(ch)
        return fn
    return deco


def get(p, ch):
    """(a private copy of the shape, lsb, ref, rsb) of a drawn glyph."""
    table = LC if ch in LC else UC if ch in UC else NUM
    s, lsb, ref, rsb = table[ch](p)
    return Shape(s), lsb, ref, rsb


def scaled(shape, kx, ky, dx=0.0, dy=0.0):
    return shape.mapped(lambda x, y: x * kx + dx, lambda x, y: y * ky + dy)


def heavier(p, k):
    """Face parameters with every stroke weight multiplied by k, for glyphs that will be scaled down."""
    q = P(p.style, p.mono)
    for a in ('S', 'SC', 'O', 'OC', 'Hb', 'HC', 'T'):
        setattr(q, a, getattr(p, a) * k)
    base = p.v
    q.v = base
    return q


def slant(x0, y0, x1, y1, t):
    """A bar from (x0, y0) to (x1, y1), t thick measured vertically."""
    return poly((x0, y0), (x1, y1), (x1, y1 + t), (x0, y0 + t))


# ------------------------------------------------------------------ slashed and barred letters
@glyph('Ø', 'ø')
def oslash(p, ch):
    s, lsb, w, rsb = get(p, 'O' if ch == 'Ø' else 'o')
    top = 700 if ch == 'Ø' else 520
    h = p.v(50, 76, 46, 72) * (1 if ch == 'Ø' else .94)
    s.add(poly((w * .08, -42), (w * .08 + h, -42), (w * .92, top + 42), (w * .92 - h, top + 42)))
    return s, lsb, w, rsb


@glyph('Đ', 'Ð')
def Dbar(p, ch):
    s, lsb, w, rsb = get(p, 'D')
    th = p.v(60, 70, 54, 66)
    S = p.SC
    s.add(rect(-p.v(66, 56, 62, 54), 350 - th / 2, S + p.v(124, 110, 118, 104), 350 + th / 2))
    return s, lsb - 8, w, rsb


def _flat_head(p, s, x0):
    """A bar crosses just under the ascender's head serif: give that serif a flat underside, so no
    sliver of its bracket is left between the two. Returns the height of the bar's top."""
    under = 758 - p.v(42, 40, 40, 38) - (p.fth + 2)
    s.cut(rect(x0 - 300, under - 90, x0, under))
    return under - 26


@glyph('đ')
def dbar(p, ch):
    s, lsb, ref, rsb = get(p, 'd')
    th = p.v(52, 62, 48, 58)
    top = _flat_head(p, s, ref - p.S)
    s.add(rect(ref - p.S - p.v(110, 96, 104, 92), top - th, ref + p.v(56, 48, 54, 46), top))
    return s, lsb, ref, max(rsb, p.v(60, 52, 56, 50))


@glyph('Ħ')
def Hbar(p, ch):
    s, lsb, ref, rsb = get(p, 'H')
    th = p.v(50, 60, 46, 56)
    s.add(rect(-p.v(66, 54, 62, 52), 520, ref + p.v(66, 54, 62, 52), 520 + th))
    return s, lsb, ref, rsb


@glyph('ħ')
def hbar(p, ch):
    s, lsb, ref, rsb = get(p, 'h')
    th = p.v(52, 62, 48, 58)
    top = _flat_head(p, s, 0)
    s.add(rect(-p.v(60, 52, 56, 50), top - th, p.S + p.v(116, 98, 108, 94), top))
    return s, lsb, ref, rsb


@glyph('Ł')
def Lslash(p, ch):
    s, lsb, ref, rsb = get(p, 'L')
    S = p.SC
    s.add(slant(-p.v(62, 52, 58, 50), 250, S + p.v(130, 112, 122, 106), 390, p.v(62, 76, 58, 72)))
    return s, lsb, ref, rsb


@glyph('ł')
def lslash(p, ch):
    s, lsb, ref, rsb = get(p, 'l')
    S = p.S
    s.add(slant(-p.v(74, 60, 70, 58), 270, S + p.v(74, 60, 70, 58), 424, p.v(56, 70, 52, 66)))
    return s, lsb, ref, rsb


@glyph('Ŧ', 'ŧ')
def Tbar(p, ch):
    s, lsb, ref, rsb = get(p, ch == 'Ŧ' and 'T' or 't')
    if ch == 'Ŧ':
        W = p.v(530, 566, 508, 544)
        th = p.v(56, 66, 52, 62)
        s.add(rect(W / 2 - p.v(150, 160, 144, 154), 310, W / 2 + p.v(150, 160, 144, 154), 310 + th))
    else:
        th = p.v(50, 60, 46, 56)
        s.add(rect(-p.v(66, 52, 62, 50), 244, p.S + p.v(110, 96, 102, 90), 244 + th))
    return s, lsb, ref, rsb


@glyph('ĸ')
def kra(p, ch):
    S = p.S
    full, lsb, ref, rsb = get(p, 'k')
    full.cut(rect(-300, 440, S + 4, 900))
    full.add(rect(0, 0, S, 440), head(p, 0))
    return full, lsb, ref, rsb


# ------------------------------------------------------------------ joined letters
@glyph('æ')
def ae(p, ch):
    S = p.S
    if p.italic:
        a, lsb, ref, rsb = L.a_italic(p)
        a.cut(rect(ref - 2, -40, ref + 200, 600))
        x = ref - S
    else:
        full, lsb, w, rsb = get(p, 'a')
        full.cut(rect(w - p.v(2, 2, 2, 2), -40, w + 200, 140))
        a, x = full, w - S
    e, _, ew, ers = get(p, 'e')
    O = p.O - p.v(2, 6, 4, 6)
    k = (ew + (S - O)) / ew
    s = Shape(a)
    s.add(scaled(e, k * .98, 1, x + (S - O) * .0))
    s.cut(scaled(_eye(p, ew), k * .98, 1, x))
    return s, lsb, x + ew * k * .98, ers


def _eye(p, w):
    return Shape(L.e_eye(p, w))


@glyph('œ')
def oe(p, ch):
    o, lsb, ow, _ = get(p, 'o')
    e, _, ew, ers = get(p, 'e')
    O = p.O - p.v(2, 6, 4, 6)
    x = ow - O - p.v(2, 4, 2, 4)
    o.cut(rect(x + O * .9, -40, ow + 100, 600))
    s = Shape(o)
    s.add(scaled(e, 1, 1, x))
    s.cut(scaled(_eye(p, ew), 1, 1, x))
    return s, lsb, x + ew, ers


@glyph('Æ')
def AE(p, ch):
    c = C(p)
    S, th = c.S, c.th
    x = p.v(288, 308, 276, 296)                      # left edge of the upright
    top, mid, bot = x + S + p.v(244, 238, 234, 228), x + S + p.v(164, 158, 158, 152), x + S + p.v(268, 266, 256, 254)
    hr = c.hr
    leg = poly((0, 0), (hr, 0), (x + hr * .8, 700 - th + 1), (x - hr * .2, 700 - th + 1))
    s = Shape(rect(x, 0, x + S, 700), leg, rect(x - p.v(70, 82, 68, 80), 700 - th, top - 20, 700),
              beak_down(c, top, 700 - th, 700 - p.v(158, 172, 154, 166)))
    s.add(rect(x + S - 2, 372 - th / 2, mid, 372 + th / 2),
          mid_spur(mid, 372, th, 38))
    s.add(rect(x + S - 2, 0, bot - 20, th + 6), beak_up(c, bot, th + 6, p.v(174, 188, 170, 182)))
    xl = lambda y: x * y / 700
    s.add(rect(xl(200) + hr * .6, 200, x + 2, 200 + th - 4))
    U._end(p, c, s, ln((0, 0), (x - hr * .2, 700 - th + 1)), ln((hr, 0), (x + hr * .8, 700 - th + 1)),
           30, 32, top=False)
    s.add(foot(p, x, x + S, 44, 0, T=c.T, k=c.k, curve=True))
    return s, p.v(24, 20, 8, 8), bot, p.v(48, 38, 44, 36)


@glyph('Œ')
def OE(p, ch):
    c = C(p)
    S, th = c.S, c.th
    w = p.v(606, 640, 586, 620)
    x = w * .50                                       # left edge of the upright
    # the half bowl runs level into the two bars: no overshoot step on top, no ledge inside
    if p.mono:                                        # the cell squeezes: widen the bowl, shorten the arms
        x += 44
    t = x - 6                                         # where the bowl turns into the flat
    outer = [(x + 8, 0), (x + 8, 700), (t, 700),
             (t * .43, 700, 0, 556, 0, 358),
             (0, 156, t * .43, 0, t, 0)]
    O, it, xi = c.O, 700 - th, x - 30
    inner = [(x + 4, th), (x + 4, it), (xi, it),
             (xi - (xi - O) * .60, it, O, 350 + (it - 350) * .62, O, 350),
             (O, 350 - (350 - th) * .62, xi - (xi - O) * .60, th, xi, th)]
    s = Shape(outer)
    s.cut(inner)
    s.add(rect(x, 0, x + S * .92, 700))
    cut = 50 if p.mono else 0
    top, mid, bot = (x + S - cut + p.v(246, 238, 236, 230), x + S - cut + p.v(164, 156, 158, 150),
                     x + S - cut + p.v(268, 264, 256, 252))
    s.add(rect(x, it, top - 20, 700), beak_down(c, top, it, 700 - p.v(158, 172, 154, 166)))
    s.add(rect(x + 4, 372 - th / 2, mid, 372 + th / 2),
          mid_spur(mid, 372, th, 38))
    s.add(rect(x, 0, bot - 20, th), beak_up(c, bot, th, p.v(174, 188, 170, 182)))
    return s, c.sbr, bot, p.v(48, 38, 44, 36)


@glyph('Þ')
def Thorn(p, ch):
    c = C(p)
    S = c.S
    right = S + p.v(386, 388, 372, 374)
    outer, inner = U._lobe(c, S, right, p.v(150, 140, 150, 140), p.v(556, 566, 556, 566), c.O - 6,
                           c.th - 4, c.th - 4, a=S + 146)
    s = stem(p, c, Shape(), 0)
    s.add(outer)
    s.cut(inner)
    return s, c.sb, right, p.v(40, 32, 38, 30)


@glyph('þ')
def thorn(p, ch):
    S = p.S
    (outer, inner), right = L._bowl_b(p)
    s = Shape(rect(0, -230, S, 690), head(p, 0, 758), outer)
    s.cut(inner)
    s.add(foot(p, 0, S, p.reach - 4, p.reach + 2, y=-230))
    return s, p.sb_st, right, p.sb_rd


@glyph('ß')
def germandbls(p, ch):
    S = p.S
    O = p.v(86, 126, 84, 122)
    t = p.v(54, 62, 50, 58)
    right = S + p.v(362, 372, 350, 360)
    ur = right - p.v(46, 34, 44, 32)                 # upper bowl stops short of the lower one
    uo = p.v(80, 110, 78, 106)
    x1 = S + p.v(40, 26, 38, 24)                     # where the waist starts
    body = [(0, 0), (0, 540),
            (0, 680, S * .5 + 60, 762, (ur + S) / 2 - 6, 762),
            (ur - 60, 762, ur, 700, ur, 604),
            (ur, 520, ur - 96, 492, ur - 96, 436),
            (ur - 96, 376, right, 362, right, 208),
            (right, 76, right - 90, -12, S + 150, -12),
            (S + 100, -12, S + 62, -2, S + 42, 14),
            (S + 70, 68),
            (S + 90, 52, S + 112, t - 12, S + 136, t - 12),
            (right - O - 40, t - 12, right - O, 96, right - O, 206),
            (right - O, 330, ur - 96 - O * .7, 338, ur - 96 - O * .7, 436),
            (ur - 96 - O * .7, 506, ur - uo, 524, ur - uo, 604),
            (ur - uo, 668, (ur + S) / 2 + 34, 762 - t, (ur + S) / 2 - 8, 762 - t),
            (S + 24, 762 - t, S, 640, S, 530),
            (S, 0)]
    s = Shape(body)
    feet(p, s, 0, rl=p.reach, rr=0)                  # the lower terminal stands clear of the foot
    return s, p.sb_st, right, p.v(36, 28, 34, 26)


@glyph('ẞ')
def Germandbls(p, ch):
    c = C(p)
    S = c.S
    right = S + p.v(406, 420, 392, 406)
    t = c.th - 6
    xc = S + 50 + (right - 146 - S) * (300 - t) / 230 * .92      # where the inner diagonal meets the top bar
    body = [(0, 0), (0, 500),
            (0, 622, 80 + S * .5, 704, S + 160, 704),
            (right - 6, 704),
            (right - 6, 646),
            (S + 140, 410),
            (right - 80, 420, right, 350, right, 212),
            (right, 76, right - 100, -12, S + 150, -12),
            (S + 110, -12, S + 70, -4, S + 44, 8),
            (S + 66, 72),
            (S + 90, 60, S + 116, t - 12, S + 142, t - 12),
            (right - c.O - 30, t - 12, right - c.O + 8, 96, right - c.O + 8, 206),
            (right - c.O + 8, 310, right - 190, 352, S + 60, 340),
            (S + 50, 400),
            (xc, 704 - t),
            (S + 150, 704 - t),
            (S + 50, 704 - t, S, 592, S, 490),
            (S, 0)]
    s = Shape(body)
    s.add(foot(p, 0, S, c.r, 0, T=c.T, k=c.k, curve=True))
    return s, c.sb, right, p.v(38, 30, 36, 28)


@glyph('ð')
def eth(p, ch):
    w = p.v(442, 476, 428, 462)
    O = p.O - p.v(2, 4, 2, 4)
    t = p.v(54, 62, 50, 58)
    outer = [(w, 252),
             (w, 90, w * .76, -12, w * .50, -12),
             (w * .22, -12, 0, 90, 0, 232),
             (0, 376, w * .22, 478, w * .47, 478),
             (w * .60, 478, w * .72, 450, w - O + 6, 404),
             (w - O - 20, 560, w * .50, 660, w * .20, 706),
             (w * .25, 762),
             (w * .72, 708, w, 520, w, 252)]
    s = Shape(outer)
    s.cut(oval(O, -12 + p.tb, w - O, 478 - p.tt, tx=w * .485, bx=w * .50, ly=222, ry=222, k=.59, ky=.6))
    s.add(slant(w * .24, 590, w * .76, 724 - t * .4, t))
    return s, p.sb_rd, w, p.sb_rd


@glyph('ŋ')
def eng(p, ch):
    S, br = p.S, p.ball
    x2 = 2 * S + p.cn
    s = Shape(rect(0, 0, S, 440), head(p, 0))
    s.add(L.arch(p, S, S + p.cn, x2, base=0, apex=p.v(.43, .43, .50, .50), drop=p.v(232, 230, 256, 250)))
    feet(p, s, 0)
    j, _, _, _ = get(p, 'ȷ')
    j.cut(rect(-600, 300, 900, 900))
    j.cut(rect(-600, 20, -2, 900))
    s.add(scaled(j, 1, 1, S + p.cn))
    s.add(rect(S + p.cn, -10, x2, 40))
    return s, p.sb_st, x2, p.sb_st - 4


@glyph('Ŋ')
def Eng(p, ch):
    c = C(p)
    t = p.v(72, 86, 68, 82)
    W = p.v(578, 626, 560, 606)
    d = p.v(118, 182, 114, 174)
    br, sx = p.ball, p.bsx
    rx = br * sx
    s = Shape(rect(0, 2, t, 700), rect(W - t, -10, W, 700))
    s.add(poly((0, 700), (d, 700), (W, 30), (W, -10), (W - t - 6, -10), (t - 8, 700 - (d - t) * .9)))
    from kit import cap_serif
    s.add(cap_serif(p, 0, t, 52, 0, T=c.T, k=c.k, curve=True), cap_serif(p, W - t, W, 52, 52, T=c.T, k=c.k, curve=True),
          foot(p, 0, t, 52, 52, T=c.T, k=c.k, curve=True))
    bx, by = W - t - p.v(112, 104, 108, 102), -196 + br
    cr = on(bx, by, br, -20, sx)
    hook = [(W, 20), (W, -40), (W, -130, W - t - 4, -196, bx + rx * .9, -196),
            (bx + rx * .6, -196, bx + rx * .3, by - br, bx, by - br),
            *drop(bx, by, br, 270, -3.0 - 20 / 90, sx=sx),
            meet(cr, (.8 * sx, .6), (W - t, -40), (0, 1)),
            (W - t, 20)]
    s.add(hook)
    return s, p.v(66, 60, 62, 56), W, p.v(64, 60, 56, 52)


@glyph('Ƭ')
def T_hook(p, ch):
    """T whose left arm turns down into a ball: level top, no step where the ball joins."""
    c = C(p)
    S = c.S
    W = U.t_width(p) + p.v(30, 30, 28, 28)
    th, right = U.t_head(p, c, W)
    x0 = (W - S) / 2 + 12
    br, sx = p.ball * .92, p.bsx
    rx = br * sx
    bx, by = rx, 700 - th - br * .72
    turn_to = math.degrees(math.asin(.72))                # where the ball reaches the underside of the bar
    s = Shape(rect(x0, 2, x0 + S, 699), rect(x0, 700 - th, W - 26, 700))
    s.add(U.t_foot(p, c, x0), right)
    s.add([(x0 + 4, 700), (bx + rx * 1.7, 700),
           (bx - rx * .1, 700, bx - rx, by + br * 1.05, bx - rx, by),
           *drop(bx, by, br, 180, (180 + turn_to) / 90, sx=sx),
           (x0 + 4, 700 - th)])
    return s, p.v(26, 22, 26, 22), W, p.v(14, 14, 10, 10)


@glyph('Ʈ')
def T_retroflex(p, ch):
    """T whose stem runs below the baseline and turns right into a ball, as one continuous stroke."""
    c = C(p)
    S = c.S
    W = U.t_width(p)
    th, right = U.t_head(p, c, W)
    x0 = (W - S) / 2
    br, sx = p.ball, p.bsx
    rx = br * sx
    bx, by = -p.v(120, 116, 116, 112) - rx * .1 - (sx - 1) * br, -236 + br      # Mono keeps the opening
    cr = on(bx, by, br, -20, sx)
    hook = [(0, 699), (S, 699), (S, -40),                 # drawn turning left, then mirrored
            (S, -150, S * .40, -236, bx + rx * .9, -236),
            (bx + rx * .6, -236, bx + rx * .3, by - br, bx, by - br),
            *drop(bx, by, br, 270, -3.0 - 20 / 90, sx=sx),
            meet(cr, (.8 * sx, .6), (0, -40), (0, 1))]
    s = Shape(rect(26, 700 - th, W - 26, 700))
    s.add(right, tf(right, lambda x, y: W - x, lambda x, y: y))
    s.add(tf(hook, lambda x, y: x0 + S - x, lambda x, y: y))
    return s, p.v(14, 14, 18, 16), W, p.v(14, 14, 10, 10)


@glyph('ſ')
def longs(p, ch):
    s, lsb, ref, rsb = get(p, 'f')
    S = p.S
    s.cut(rect(S, 300, S + 200, 540))
    return s, lsb, ref - 20, rsb - 30


@glyph('ĳ', 'Ĳ')
def ij(p, ch):
    if ch == 'Ĳ' and p.mono:
        import handkit
        return handkit.narrow_IJ(p)
    a, b = ('i', 'j') if ch == 'ĳ' else ('I', 'J')
    s1, l1, r1, rs1 = get(p, a)
    s2, l2, r2, rs2 = get(p, b)
    if ch == 'ĳ' and p.mono and p.italic:      # two letters in one cell: the narrower i
        s1 = Shape(LC['i'](p, wide=False)[0])
    x = r1 + rs1 + l2 - p.v(26, 20, 26, 20)
    if ch == 'Ĳ':
        x = s1.p.bounds[2] + p.v(46, 38, 42, 36) - s2.p.bounds[0]
    if ch == 'ĳ' and p.mono and p.italic:      # the i's exit stroke stays clear of the j's stem (2026-12-17: they
        import pathops                         # met in the cell and the pair read as a y with a diaeresis)
        band = lambda sh: pathops.op(sh.p, Shape([(-999, 0), (999, 0), (999, 360), (-999, 360)]).p,
                                     pathops.PathOp.INTERSECTION).bounds
        x = max(x, band(s1)[2] + .45 * p.S - band(s2)[0])
    s1.add(scaled(s2, 1, 1, x))
    return s1, l1, x + r2, rs2


# ------------------------------------------------------------------ f ligatures
def _fbar(p, x0, x1):
    th = p.v(64, 72, 56, 68)
    return rect(x0, 520 - th, x1, 520)


def _f_foot(p, s, x0):
    """The foot or the italic descender of an f standing at x0."""
    f, _, _, _ = get(p, 'f')
    f.cut(rect(-600, 200, 900, 900))
    s.add(scaled(f, 1, 1, x0))


def _f_plain(p, hr, x0=0, ball=True, into=None):
    """The head of an f at x0: with its ball, ending blunt, or running into an ascender at `into`."""
    S, br = p.S, p.ball
    if ball:
        bx, by = x0 + hr - br, p.v(668, 674, 668, 674)
        cr = on(bx, by, br, 160)
        if p.style != 'R' and not p.mono:            # the agreed f's hook, one arch into the ball (bi_set._f, bi_soft.f)
            return [(x0, 480), (x0, 556), (x0, 690, x0 + hr * .21, 762, x0 + hr * .60, 762),
                    (x0 + hr * .80, 762, x0 + hr, 742, x0 + hr, by), *drop(bx, by, br, 0, -2.0 - 20 / 90),
                    meet(cr, (-1, .28), (x0 + S, 570), (0, -1)), (x0 + S, 480)]
        return [(x0, 480), (x0, 556), (x0, 690, x0 + hr * .22, 762, x0 + hr * .575, 762),
                (x0 + hr * .83, 762, bx + br, by + br * 1.25, bx + br, by),
                *drop(bx, by, br, 0, -2.0 - 20 / 90),
                meet(cr, (-1, .28), (x0 + S, 570), (0, -1)), (x0 + S, 480)]
    t = p.v(56, 66, 52, 62)
    end = into if into is not None else x0 + hr
    xm = max(x0 + hr * .55, x0 + S + (end - x0 - S) * .48)     # top of the inside: right of the stem
    ey = 716 if into is None else 722                          # running in: meet the l's top corner
    return [(x0, 480), (x0, 556), (x0, 690, x0 + hr * .22, 762, x0 + hr * .58, 762),
            (x0 + hr * .80, 762, end - 30, 744, end, ey),
            (end, 664),
            (end - 24, 682, xm + (end - xm) * .45, 762 - t, xm, 762 - t),
            (xm - (xm - x0 - S) * .62, 762 - t, x0 + S, 650, x0 + S, 570), (x0 + S, 480)]


def ligature(p, kind):
    """f_f, f_i, f_l, f_f_i, f_f_l."""
    S = p.S
    _, lsb, fref, frsb = get(p, 'f')
    left = p.v(92, 66, 84, 64)
    step = S + p.v(188, 164, 178, 158)               # from one stem of the ligature to the next
    s = Shape()
    parts = kind.split('_')
    n = len(parts)
    x = 0
    for k, ch in enumerate(parts):
        nxt = parts[k + 1] if k + 1 < n else None
        if ch == 'f':
            if nxt == 'f':
                s.add(rect(x, 0, x + S, 560), _f_plain(p, S + p.v(150, 128, 142, 122), x, ball=False))
            elif nxt == 'l':
                s.add(rect(x, 0, x + S, 560), _f_plain(p, step, x, ball=False, into=x + step + 1))
            elif nxt == 'i':
                s.add(rect(x, 0, x + S, 560),
                      _f_plain(p, step + S / 2 + p.ball + p.v(6, 4, 6, 4), x, ball=True))
            else:
                s.add(rect(x, 0, x + S, 560), _f_plain(p, p.v(281, 340, 276, 328), x))
            _f_foot(p, s, x)
        elif ch == 'i':
            s.add(rect(x, 0, x + S, 520))
            if p.italic and not p.mono:
                s.add(italic_baseline_foot(p, x))
            else:
                feet(p, s, x, rl=p.reach - 8, rr=p.reach - 3)
            if p.italic:
                s.add(rect(x, 0, x + S, 520))
            ref = x + S
        else:
            s.add(rect(x, 0, x + S, 704), poly((x, 722), (x + S, 758), (x + S, 700), (x, 700)))
            if p.italic and not p.mono:
                s.add(italic_baseline_foot(p, x))
            else:
                feet(p, s, x, rl=p.reach - 8, rr=p.reach - 3)
            ref = x + S
        if nxt:
            x += step
    if parts[-1] == 'f':
        ref, rsb = x + S + p.v(106, 96, 98, 90), p.v(49, 36, 44, 36)
        s.add(_fbar(p, -left, x + S + p.v(106, 96, 98, 90)))
    else:
        rsb = p.sb_st - 4
        last_f = x - step
        s.add(_fbar(p, -left, (x + 2) if parts[-1] == 'i' else last_f + S + p.v(106, 96, 98, 90)))
    return s, lsb, ref, rsb


for _k in ('f_f', 'f_i', 'f_l', 'f_f_i', 'f_f_l'):
    LIGATURES[_k] = (lambda k: lambda p: ligature(p, k))(_k)


@glyph('ﬀ', 'ﬁ', 'ﬂ', 'ﬃ', 'ﬄ')
def compat(p, ch):
    return ligature(p, {'ﬀ': 'f_f', 'ﬁ': 'f_i', 'ﬂ': 'f_l', 'ﬃ': 'f_f_i', 'ﬄ': 'f_f_l'}[ch])


# ------------------------------------------------------------------ currency
@glyph('€')
def euro(p, ch):
    s, _, w, _ = get(p, 'C')
    t = p.v(50, 62, 46, 60)
    k = .90
    s = scaled(s, k, 1, 46)
    s.add(poly((0, 398), (356, 398), (340, 398 + t), (22, 398 + t)),
          poly((0, 258), (332, 258), (316, 258 + t), (22, 258 + t)))
    return tab(s, (w * k + 46) / 2)


@glyph('¢')
def cent(p, ch):
    s, _, w, _ = get(p, 'c')
    b = p.v(52, 72, 50, 70)
    cx = w * .55
    s.add(rect(cx - b / 2, 496, cx + b / 2, 628), rect(cx - b / 2, -112, cx + b / 2, 22))
    return tab(s, w / 2)


@glyph('¥')
def yen(p, ch):
    s, _, w, _ = get(p, 'Y')
    k = .92
    s = scaled(s, k, 1)
    W = w * k
    t = p.v(48, 60, 44, 58)
    s.add(rect(W / 2 - 158, 262, W / 2 + 158, 262 + t), rect(W / 2 - 158, 144, W / 2 + 158, 144 + t))
    return tab(s, W / 2)


@glyph('£')
def sterling(p, ch):
    S = p.v(90, 134, 88, 128)
    th = p.v(60, 82, 56, 78)
    top = p.v(52, 64, 48, 60)
    br = p.ball * .86
    x0 = 70
    ball_ = (x0 + S + 232 - br, 586, br)
    body = [(x0 + S + 232, 586),
            *drop(*ball_, 0, -2.0 - 20 / 90),
            meet(on(*ball_, 160), (-1, .30), (x0 + S + 6, 508), (-.12, -1), q=.6),
            (x0 + S - 4, 440, x0 + S + 14, 392, x0 + S + 14, 300),
            (x0 + S + 14, 200, x0 + S - 14, 124, x0 + S - 76, th),
            (x0 + 262, th), (x0 + 316, th, x0 + 340, 100, x0 + 356, 168),
            (x0 + 386, 168), (x0 + 372, 0), (0, 0), (0, th - 14),
            (44, th + 12, x0, 160, x0, 280),
            (x0, 376, x0 - 12, 440, x0 - 12, 520),
            (x0 - 12, 650, x0 + 80, 712, x0 + S + 106, 712),
            (x0 + S + 184, 712, x0 + S + 232, 668, x0 + S + 232, 586)]
    s = Shape(body)
    s.add(rect(10, 324, x0 + S + 176, 324 + top))
    return tab(s, 205)


# ------------------------------------------------------------------ text symbols
@glyph('§')
def section(p, ch):
    w = p.v(306, 350, 298, 340)
    O = p.v(78, 112, 74, 108)
    t = p.v(48, 60, 44, 56)
    r = p.ball * .80
    bx, by = w - 8 - r, 616
    top = [(w * .58, 428),
           (w * .26, 462, 6, 470, 6, 560),
           (6, 658, w * .24, 724, w * .52, 724),
           (w * .80, 724, w - 8, 678, w - 8, by),
           *drop(bx, by, r, 0, -2.0 - 20 / 90),
           meet(on(bx, by, r, 160), (-.72, .69), (w * .48, 724 - t), (-1, 0)),
           (w * .34, 724 - t, O + 8, 636, O + 8, 576),
           (O + 8, 520, w * .50, 490, w * .79, 444)]
    ring = oval(0, 194, w, 466, k=.58)             # the two spines close the middle
    hole = [(O, 378),
            (O + 4, 422, w * .34, 426, w * .52, 404),
            (w * .72, 382, w - O, 354, w - O, 282),
            (w - O - 4, 238, w * .66, 234, w * .48, 256),
            (w * .28, 278, O, 306, O, 378)]
    s = Shape(ring, top, turn(top, w / 2, 330))
    s.cut(hole)
    return s, 52, w, 52


@glyph('¶')
def pilcrow(p, ch):
    t = p.v(50, 70, 46, 66)
    w = p.v(372, 398, 362, 388)
    bowl_ = [(232, 700), (96, 700, 0, 622, 0, 502), (0, 382, 96, 304, 232, 304)]
    s = Shape(bowl_ + [(w - t * 2 - 52, 304), (w - t * 2 - 52, 700)])
    s.add(rect(w - 2 * t - 56, -200, w - t - 56, 700), rect(w - t, -200, w, 700), rect(200, 700 - 40, w, 700))
    return s, 40, w, 52


def _ring_mark(p, letter):
    t = p.v(38, 50, 36, 48)
    s = Shape(oval(0, 30, 536, 634, k=K))
    s.cut(oval(t, 30 + t, 536 - t, 634 - t, k=K))
    g, _, w, _ = get(heavier(p, 1.45), letter)
    k = .50
    # centred on its ink, then moved left by part of its width where the letter is open on the right (the C's open
    # side made it look pushed right: owner, 2026-12-16)
    g = g if isinstance(g, Shape) else Shape(g)
    x0, _, x1, _ = g.p.bounds
    optical = {'C': .075, 'R': .02}.get(letter, 0) * (x1 - x0) * k
    s.add(scaled(g, k, k, 268 - (x0 + x1) * k / 2 - optical, 332 - 350 * k))
    return s, 30, 536, 30


@glyph('©')
def copyright_(p, ch):
    return _ring_mark(p, 'C')


@glyph('®')
def registered(p, ch):
    return _ring_mark(p, 'R')


@glyph('™')
def trademark(p, ch):
    q = heavier(p, 1.45)
    k = .46
    t, _, tw, _ = get(q, 'T')
    m, _, mw, _ = get(q, 'M')
    s = scaled(t, k, k, 0, 440)
    s.add(scaled(m, k, k, tw * k + 44, 440))
    return s, 14, tw * k + 44 + mw * k, 30


@glyph('†', '‡')
def dagger(p, ch):
    w = p.v(100, 140, 96, 134)
    n = w * .50
    t = p.v(56, 80, 52, 76)
    reach = p.v(196, 206, 190, 200)
    cx = reach

    def cross(y):
        return poly((cx - reach, y + t * .72), (cx, y + t / 2 - 4), (cx + reach, y + t * .72),
                    (cx + reach, y - t * .72), (cx, y - t / 2 + 4), (cx - reach, y - t * .72))
    stem_ = [(cx, 712), (cx + w * .4, 712, cx + w / 2, 692, cx + w / 2 - 4, 666),
             (cx + n / 2, 250), (cx + n * .18, -210), (cx - n * .18, -210), (cx - n / 2, 250),
             (cx - w / 2 + 4, 666), (cx - w / 2, 692, cx - w * .4, 712, cx, 712)]
    if ch == '‡':
        stem_ = [(cx, 712), (cx + w * .4, 712, cx + w / 2, 692, cx + w / 2 - 4, 666),
                 (cx + n / 2, 250), (cx + w / 2 - 4, -164),
                 (cx + w / 2, -190, cx + w * .4, -210, cx, -210),
                 (cx - w * .4, -210, cx - w / 2, -190, cx - w / 2 + 4, -164), (cx - n / 2, 250),
                 (cx - w / 2 + 4, 666), (cx - w / 2, 692, cx - w * .4, 712, cx, 712)]
    s = Shape(stem_, cross(470))
    if ch == '‡':
        s.add(cross(32))
    return s, 12, 2 * reach, 12


@glyph('µ', 'μ')
def micro(p, ch):
    s, lsb, ref, rsb = get(p, 'u')
    s.add(rect(0, -230, p.S, 300))
    return s, lsb, ref, rsb


@glyph('ª', 'º')
def ordinal(p, ch):
    q = heavier(p, 1.32)
    s, _, w, _ = get(q, 'a' if ch == 'ª' else 'o')
    k = .60
    return scaled(s, k, k, 0, 394), 30, w * k, 30


# ------------------------------------------------------------------ superiors and fractions
def _small(p, ch, y, k=.60):
    s, _, _, _ = get(p, ch)
    s.cut(rect(-900, -900, -899, -899))
    return scaled(s, k, k, 280 - 300 * k, y)


for _ch, _d in zip('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789'):
    LATIN[_ch] = (lambda d: lambda p: (_small(p, d, 326), 0, 560, 0))(_d)
for _ch, _d in zip('₀₁₂₃₄₅₆₇₈₉', '0123456789'):
    LATIN[_ch] = (lambda d: lambda p: (_small(p, d, -150), 0, 560, 0))(_d)


def _slash(p, x0):
    h = p.v(46, 62, 44, 60)
    return poly((x0, -14), (x0 + h, -14), (x0 + 300 + h, 714), (x0 + 300, 714))


@glyph('⁄')
def fraction(p, ch):
    return Shape(_slash(p, 0)), 28, 362, 28


@glyph('½', '¼', '¾', '⅓', '⅔', '⅛', '⅕', '⅖', '⅗', '⅘', '⅜', '⅝', '↉')
def vulgar(p, ch):
    num, den = {'½': ('1', '2'), '¼': ('1', '4'), '¾': ('3', '4'), '⅓': ('1', '3'), '⅔': ('2', '3'),
                '⅛': ('1', '8'), '⅕': ('1', '5'), '⅖': ('2', '5'), '⅗': ('3', '5'), '⅘': ('4', '5'),
                '⅜': ('3', '8'), '⅝': ('5', '8'), '↉': ('0', '3')}[ch]      # the last seven since 2026-12-27
    k = .56
    s = Shape(_slash(p, 150))
    s.add(scaled(get(p, num)[0], k, k, -300 * k + 134, 700 - 700 * k + 8))
    s.add(scaled(get(p, den)[0], k, k, -300 * k + 480, 0))
    return s, 24, 614, 24
