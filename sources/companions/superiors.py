"""The superior and inferior letters (ʰ ʲ ʷ … ₐ ₑ ₓ …) and the ordinals of the Regulars, drawn on the constructions of the
full-size letters (lc.py) at one small-letter weight, the superior o's, and reduced; they replace the base fonts' traced
ones (2026-12-19, owner: e "use c", "Fix the superscript a first", then all the others). They stand on the line of the base
font's ᵒ and ₒ. The epsilon, gamma and glottal stops have no drawing in lc.py; theirs are here."""
import math

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

import kit
import lc
from kit import Shape, drop, flipx, meet, on

SCALE = .625                                            # x-height and overshoots 544 -> 340
FULL = {'R': ('R', 'B'), 'B': ('R', 'B'), 'I': ('I', 'BI'), 'BI': ('I', 'BI')}
WEIGHT = {'R': .30, 'B': .56, 'I': .33, 'BI': .56}      # between the light and the bold face of the same slope
THIN = {'R': 78, 'B': 86, 'I': 74, 'BI': 84}            # thin strokes, before the reduction


def params(style, mono, t=None):
    """Parameters of the small letters: every measure of the full-size letters between light and bold, the thin strokes
    and serifs heavier, because they are drawn to be reduced."""
    t = WEIGHT[style] if t is None else t
    light, bold = (kit.P(s, mono) for s in FULL[style])
    i = 2 if light.italic else 0

    def v(*x):
        a, b = x[i], x[i + 1]
        return b if a is None else a + (b - a) * t
    p = kit.P(style, mono)
    for k, a in vars(light).items():
        if isinstance(a, float) or isinstance(a, int) and not isinstance(a, bool):
            setattr(p, k, a + (getattr(bold, k) - a) * t)
    p.v = v
    pick = dict(zip(('R', 'B', 'I', 'BI'), range(4)))[style]
    q = lambda *x: x[pick]
    p.S, p.ball = q(104, 118, 104, 118), q(58, 68, 56, 66)
    p.A = p.tt = p.tb = THIN[style]
    p.O, p.co, p.cn = q(114, 124, 116, 126), q(202, 177, 190, 172), q(208, 190, 200, 180)
    p.T, p.k, p.fth, p.reach = q(66, 76, 66, 76), 20, q(58, 68, 60, 68), q(48, 44, 46, 42)
    p.hw = q(118, 132, 114, 128), q(78, 88, 76, 86)     # heavy and light diagonals, measured level
    p.bar = THIN[style] - 4
    p.low = q(16, 24, 14, 22)                           # the c's ball lower, clear of the heavier top
    p.hook = 34                                         # the y's ball further out, so that its hook stays open
    p.sb_rd = q(37, 30, 42, 34)
    return p


# ------------------------------------------------------------------ the a and the e
def _a(p):
    q = lambda r, b: b if p.bold else r
    if p.italic:
        p.O, p.co = q(112, 122), q(186, 176)
        return lc.a_italic(p)
    w = q(380, 378)
    return (lc.a_upright(p, w, q(106, 116), q(78, 84), q(400, 396), q(322, 326), q(66, 72), q(50, 40)),
            q(36, 28), w, p.sb_st)


def _e(p):
    w = {'R': 423, 'B': 420, 'I': 406, 'BI': 403}[p.style]
    o, t, y0 = p.O, p.tt, 256
    s = Shape(lc.e_outer(w, o, t - 12, y0, 80, (t * .72, 80 + t * .74), 100))
    s.cut(lc.eye(w, o, 532 - t, y0 + t - 2, 4))
    return s, p.sb_rd, w, p.sb_rd - 8


# ------------------------------------------------------------------ letters without a drawing in lc.py
def _open_o(p):
    """ɔ: the c turned over, as kin.py makes the full-size one."""
    s, l, w, r = lc.c(p)
    return Shape(*(flipx(c, w / 2) for c in s.contours())), r, w, l


def _epsilon(p):
    """ɛ: the c's ball above, the e's tail below, a level arm between two bowls, the upper one smaller."""
    w = p.v(384, 396, 372, 384)
    lo, up = p.O - 2, p.O - 10                           # the bowls' heavy sides
    br, t = p.ball * .86, p.tt
    x1 = w * .045                                       # the upper bowl's left side
    it, ib = 532 - t, t - 12
    bx, by = w - br - 12, it - br * .574 - 5
    cr = on(bx, by, br, 145)
    ya, yb = 278 + t * .47, 278 - t * .47               # the arm, clear of the ball
    xa = w * .68
    c = [(bx + br, by),
         *drop(bx, by, br, 0, -215 / 90),
         meet(cr, (-.75, .66), (w * .545, it), (-1, 0)),
         (w * .40, it, x1 + up, 456, x1 + up, 396),
         (x1 + up, 346, w * .46, ya, w * .60, ya),
         (xa, ya), (xa, yb), (w * .60, yb),
         (w * .42, yb, lo, 210, lo, 148),
         (lo, 92, w * .40, ib, w * .555, ib),
         (w * .68, ib, w - 96, ib + 22, w - t * .72, 80 + t * .74),
         (w, 80),
         (w * .895, 28, w * .75, -12, w * .54, -12),
         (w * .22, -12, 0, 42, 0, 140),
         (0, 208, w * .10, 260, w * .25, 284),
         (w * .12, 306, x1, 346, x1, 398),
         (x1, 478, w * .24, 532, w * .535, 532),
         (w * .755, 532, bx + br, by + br * 1.35, bx + br, by)]
    return Shape(c), p.sb_rd, w, p.sb_rd - 10


def _gamma(p):
    """ɣ: a heavy and a light stroke that cross and close in a loop below the line."""
    W = p.v(452, 470, 440, 456)
    hl, hr = p.hw
    cx, yx = W * .50, 64                                # where the two strokes cross
    sl, sr = (cx - hl / 2) / (520 - yx), (W - hr / 2 - cx) / (520 - yx)
    ll, lr = lambda y: cx - hl / 2 + sl * (yx - y), lambda y: cx + hl / 2 + sl * (yx - y)
    rl, rr = lambda y: cx - hr / 2 - sr * (yx - y), lambda y: cx + hr / 2 - sr * (yx - y)

    def cross(f, g):
        a, b = f(0) - g(0), f(100) - g(100)
        y = -a * 100 / (b - a)
        return f(y), y
    top, right, left = cross(lr, rl), cross(lr, rr), cross(ll, rl)
    bot, th = -250, p.tt * .86
    xr, xl, ym = cx + hl * .5 + 44, cx - hl * .5 - 40, -138
    s = Shape([(0, 520), (hl, 520), top, (W - hr, 520), (W, 520), right,
               (right[0] + sl * 70, right[1] - 70, xr, ym + 74, xr, ym),
               (xr, ym - 66, cx + 52, bot, cx, bot),
               (cx - 52, bot, xl, ym - 66, xl, ym),
               (xl, ym + 74, left[0] - sr * 70, left[1] - 70, *left)])
    ti, tl = p.S * .72, p.tt * .86
    a, b = xl + tl, xr - ti
    m = (a + b) / 2 - 4
    s.cut([(m, -40), (m + 10, -72, b, ym + 44, b, ym - 2),
           (b, ym - 34, m + 24, bot + th, m + 2, bot + th),
           (m - 22, bot + th, a, ym - 34, a, ym - 2),
           (a, ym + 44, m - 10, -72, m, -40)])
    return s, p.v(16, 10, 16, 10), W, p.v(14, 8, 8, 4)


def _glottal(p):
    """ʔ: the question mark's hook (punct.question) on a stem that stands on the line."""
    w = p.v(362, 372, 350, 360)
    br, th, sw = p.ball, p.O, p.S
    mx = w * .50
    it = 712 - p.tt
    b = br + 4, 550, br
    c = [(4, 550), (4, 646, w * .22, 712, w * .52, 712),
         (w * .82, 712, w, 634, w, 536),
         (w, 462, w * .90, 420, w * .78, 384),
         (w * .68, 354, mx + sw / 2, 330, mx + sw / 2, 284),
         (mx + sw / 2, 0), (mx - sw / 2, 0), (mx - sw / 2, 290),
         (mx - sw / 2, 366, w - th, 430, w - th, 534),
         (w - th, 604, w * .69, it, w * .54, it),
         meet((w * .54, it), (-1, 0), on(*b, 50), (-.72, -.69)),
         *drop(*b, 50, -230 / 90)]
    return Shape(c), 28, w, 26


def _reversed_glottal(p):
    s, l, w, r = _glottal(p)
    return Shape(*(flipx(c, w / 2) for c in s.contours())), r, w, l


OWN = {'a': _a, 'e': _e, 'ɔ': _open_o, 'ɛ': _epsilon, 'ɣ': _gamma, 'ʔ': _glottal, 'ʕ': _reversed_glottal}
HEAVIER = {'s': {'R': .5, 'B': .68, 'I': .5, 'BI': .68}, 'i': {'R': .6, 'B': .7, 'I': .6, 'BI': .7}}
HEAVIER['j'] = HEAVIER['ɨ'] = HEAVIER['i']
HEAVIER['t'] = {'R': .6, 'B': .8, 'I': .6, 'BI': .8}
SUPERIOR = {'ᵒ': 'o', 'ʰ': 'h', 'ʲ': 'j', 'ʷ': 'w', 'ʸ': 'y', 'ˀ': 'ʔ', 'ˁ': 'ʕ', 'ˠ': 'ɣ', 'ˡ': 'l', 'ˢ': 's', 'ˣ': 'x', 'ˤ': 'ʕ',
            'ᵃ': 'a', 'ᵉ': 'e', 'ᵋ': 'ɛ', 'ᵓ': 'ɔ', 'ᵗ': 't', 'ᵘ': 'u', 'ᵛ': 'v', 'ᶤ': 'ɨ', 'ᶶ': 'ʉ', 'ⁱ': 'i', 'ⁿ': 'n'}
INFERIOR = {'ₒ': 'o', 'ᵢ': 'i', 'ᵣ': 'r', 'ᵤ': 'u', 'ᵥ': 'v', 'ⱼ': 'j', 'ₐ': 'a', 'ₑ': 'e', 'ₓ': 'x', 'ₕ': 'h', 'ₖ': 'k', 'ₗ': 'l',
            'ₘ': 'm', 'ₙ': 'n', 'ₚ': 'p', 'ₛ': 's', 'ₜ': 't'}
TABULAR = 560                                           # ⁱ ⁿ and the U+209x letters advance with the figures


def drawn(style, letter, mono=False):
    """(shape, left sidebearing, reference width, right sidebearing), upright, before the reduction."""
    p = params(style, mono, HEAVIER.get(letter, {}).get(style))
    fn = OWN.get(letter) or lc.LC[letter]
    return getattr(fn, 'old', fn)(p)                    # never the Bold Italic set (bi_set.py), drawn for the full size


def _line(font, o):
    g = font['glyf'][font.getBestCmap()[ord(o)]]
    g.recalcBounds(font['glyf'])
    return g.yMin + 12 * SCALE                          # the small o's baseline


def _tidy(points, flags):
    """Remove what rounding leaves at the small size: a curve handle poking a unit or two past its ends (a curve with no
    point at its extreme), and a point in the middle of a straight line."""
    pts, flags = [(round(x), round(y)) for x, y in points], list(flags)
    n = len(pts)
    for i in range(n):
        if not flags[i] & 1 and flags[i - 1] & 1 and flags[(i + 1) % n] & 1:
            q, a, b = list(pts[i]), pts[i - 1], pts[(i + 1) % n]
            for k in (0, 1):
                lo, hi = sorted((a[k], b[k]))
                if lo - 6 <= q[k] < lo or hi < q[k] <= hi + 6:
                    q[k] = lo if q[k] < lo else hi
            pts[i] = tuple(q)
    i = 0
    while i < len(pts) and len(pts) > 3:
        j = (i + 1) % len(pts)
        a, b, c = pts[i - 1], pts[i], pts[j]
        if flags[i - 1] & flags[i] & flags[j] & 1:
            turn = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
            if b == c or abs((math.degrees(turn) + 180) % 360 - 180) < 1.5:
                del pts[i], flags[i]
                continue
        i += 1
    return pts, flags


def _put(font, name, shape, k, up, dx, pivot, slant, adv):
    cs = [kit.tf(c, lambda x, y: x * k + dx + (y * k + up - pivot) * slant, lambda x, y: y * k + up) for c in shape.contours()]
    g = kit.ttglyph([kit.add_extrema(kit.smooth_joins(c)) for c in cs])
    g.coordinates.toInt()
    points, flags, ends, start = [], bytearray(), [], 0
    for end in g.endPtsOfContours:
        p, fl = _tidy([g.coordinates[i] for i in range(start, end + 1)], [v & 1 for v in g.flags[start:end + 1]])
        points += p
        flags += bytes(fl)
        ends.append(len(points) - 1)
        start = end + 1
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(points), flags, ends
    g.recalcBounds(font['glyf'])
    old = font['glyf'][name]
    old.recalcBounds(font['glyf'])
    font['glyf'][name] = g
    font['hmtx'][name] = (adv, g.xMin)
    return (g.xMin + g.xMax - old.xMin - old.xMax) / 2


def apply(font, style, mono):
    """Draw every one of them the font has. Returns (names, advances, centre shifts)."""
    cmap, slant = font.getBestCmap(), kit.TAN if 'I' in style else 0
    names, advances, centre = [], {}, {}
    for table, o in ((SUPERIOR, 'ᵒ'), (INFERIOR, 'ₒ')):
        up = _line(font, o)
        for ch, letter in table.items():
            name = cmap.get(ord(ch))
            if name is None:
                continue
            s, l, ref, r = drawn(style, letter, mono)
            x0, _, x1, _ = s.p.bounds
            adv, pivot = font['hmtx'][name][0], kit.SHEAR_Y
            middle = -(x0 + x1) * SCALE / 2
            if mono:                                    # each letter in the middle of its cell, at its own height
                dx, pivot = adv / 2 + middle, up + 260 * SCALE
            elif ord(ch) >= 0x2070 and ch != 'ⱼ':
                adv = max(TABULAR, round((x1 - x0) * SCALE + 56))
                dx = adv / 2 + middle
            else:
                dx, adv = l * SCALE, round((l + ref + r) * SCALE)
            centre[name] = _put(font, name, s, SCALE, up, dx, pivot, slant, adv)
            names.append(name)
            advances[name] = adv
    if style == 'R':                                    # the ordinals of the Regulars (no bar, as the other faces)
        for ch, letter in (('ª', 'a'), ('º', 'o')):
            name = cmap[ord(ch)]
            s, l, ref, r = drawn(style, letter, mono)
            k = .60                                     # size and height as latin.ordinal gives the other faces
            x0, _, x1, _ = s.p.bounds
            adv = font['hmtx'][name][0]
            width = (x1 - x0) * k
            if not mono:
                adv = round(width + 52)
            centre[name] = _put(font, name, s, k, 394, (adv - width) / 2 - x0 * k, 0, 0, adv)
            names.append(name)
            advances[name] = adv
    return names, advances, centre
