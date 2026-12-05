"""Typographic punctuation, currency, letterlike symbols, mathematical operators, arrows."""
import math
import numpy as np

import glyphs as G
import xcore as X
from xcore import reg, field, shift, mirror_x, mirror_y, rot180, scale, resample, bbox, shear
from xlatin import squeeze, sup, inf, smallcap
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, Pen, stroke, empty,
                    keep_right, keep_left, keep_above, keep_below)
from glyphs import (foot, bracket, ring, dbowl, diag, dgw, c_stroke, hook_with_ball, beak, period_dot, HS)

F = lambda ch, p: field(ord(ch), p)


def W(p):
    return p.OP


# ------------------------------------------------------------------ dashes, quotes, punctuation
@reg(0x2010, 0x2011)
def g_hyphen2(p):
    return F('-', p)


@reg(0x2012, 0x2013)
def g_endash(p):
    w = p.OP * 0.9
    return rect(70, p.ma - 10 - w / 2, 530, p.ma - 10 + w / 2)


@reg(0x2014, 0x2015)
def g_emdash(p):
    w = p.OP * 0.9
    return rect(-2, p.ma - 10 - w / 2, 602, p.ma - 10 + w / 2)


@reg(0x2016)
def g_dblverticalbar(p):
    return double_vertical_bar(p)


def double_vertical_bar(p):
    # Open the unusually tight Bold Italic channel while keeping both rules paired.
    w = p.OP * (0.90 if p.bold and p.italic else 1.0)
    return U(rect(220 - w / 2, p.desc, 220 + w / 2, p.asc + 40), rect(380 - w / 2, p.desc, 380 + w / 2, p.asc + 40))


@reg(0x203E)
def g_overline(p):
    return rect(30, p.asc + 60, 570, p.asc + 60 + p.OP * 0.9)


def _comma_shape(p, s=0.92):
    c = G.g_comma(p)
    b = bbox(c)
    return scale(c, s, 300, 0, 300, 0)


def _quote_right(p, x=300):
    c = _comma_shape(p)
    b = bbox(c)
    return shift(c, x - 300, p.cap + 30 - b[3])


def _quote_left(p, x=300):
    c = rot180(_comma_shape(p), 0)
    b = bbox(c)
    return shift(c, x - 300, p.cap + 30 - b[3])


@reg(0x2019)
def g_quoteright(p):
    return _quote_right(p)


@reg(0x2018)
def g_quoteleft(p):
    return _quote_left(p)


@reg(0x201A)
def g_quotesinglbase(p):
    return _comma_shape(p)


@reg(0x201B)
def g_quotereversed(p):
    return mirror_x(_quote_right(p))


@reg(0x201D)
def g_quotedblright(p, spread=0):
    if p.bold and p.italic:
        spread = p.OP * 0.12
    return U(_quote_right(p, 200 - spread), _quote_right(p, 400 + spread))


@reg(0x201C)
def g_quotedblleft(p):
    spread = p.OP * 0.12 if p.bold else 0
    return U(_quote_left(p, 200 - spread), _quote_left(p, 400 + spread))


@reg(0x201E)
def g_quotedblbase(p):
    c = _comma_shape(p)
    spread = p.OP * 0.12 if p.bold else 0
    return U(shift(c, -100 - spread, 0), shift(c, 100 + spread, 0))


@reg(0x201F)
def g_quotedblreversed(p):
    spread = p.OP * 0.12 if p.bold else 0
    return mirror_x(U(_quote_right(p, 200 - spread), _quote_right(p, 400 + spread)))


@reg(0x2020)
def g_dagger(p):
    S = p.S * 0.8
    st = stroke([(300, p.cap + 10, -90), (300, p.desc + 20, -90)], Pen(S, S), widths=[S * 1.1, S * 0.45])
    center = p.Hb * (0.72 if p.bold else 0.9)
    bar = stroke([(100, 470, 0), (300, 470, 0), (500, 470, 0)], Pen(S, S), widths=[p.Hb * 1.4, center, p.Hb * 1.4])
    return U(st, bar)


@reg(0x2021)
def g_daggerdbl(p):
    S = p.S * 0.8
    st = stroke([(300, p.cap + 10, -90), (300, 280, -90), (300, p.desc + 20, -90)], Pen(S, S),
                widths=[S, S * 0.5, S])
    center = p.Hb * (0.72 if p.bold else 0.9)
    b1 = stroke([(100, 490, 0), (300, 490, 0), (500, 490, 0)], Pen(S, S), widths=[p.Hb * 1.3, center, p.Hb * 1.3])
    b2 = shift(b1, 0, -420)
    return U(st, b1, b2)


@reg(0x2022)
def g_bullet(p):
    return circle(300, p.ma + 20, 92 if not p.bold else 104)


@reg(0x2023)
def g_trianglebullet(p):
    return poly([(210, p.ma + 120), (210, p.ma - 80), (400, p.ma + 20)])


@reg(0x2043)
def g_hyphenbullet(p):
    return rect(190, p.ma - 30, 410, p.ma + 50)


@reg(0x2026)
def g_ellipsis(p):
    r = p.dot * (0.70 if p.bold and p.italic else 0.78)
    return U(circle(110, r - 2, r), circle(300, r - 2, r), circle(490, r - 2, r))


@reg(0x2030)
def g_perthousand(p):
    w = p.OP * 0.8
    # The two lower bowls sit to the right of the slash. Their walls need
    # small-figure weights to leave a usable counter in the mono cell.
    side, cross = (39, 36) if p.bold else (32, 30)
    a = ring(150, 560, 92, 126, side + 7, cross + 5, rot=0)
    b = ring(305, 140, 66, 120, side, cross, rot=0)
    c = ring(465, 140, 66, 120, side, cross, rot=0)
    d = diag(80, -10, 450, p.cap + 10, w * 0.7)
    return U(a, b, c, d)


def _prime(p, x):
    return poly([(x - 18, p.cap + 40), (x + 62, p.cap + 40), (x - 10, p.xh + 60), (x - 46, p.xh + 60)])


@reg(0x2032)
def g_prime(p):
    return _prime(p, 290)


@reg(0x2033)
def g_dblprime(p):
    return U(_prime(p, 200), _prime(p, 380))


@reg(0x2034)
def g_tripleprime(p):
    return U(_prime(p, 130), _prime(p, 290), _prime(p, 450))


@reg(0x2035)
def g_revprime(p):
    shape = mirror_x(_prime(p, 310))
    return shear(shape, -p.tan * 0.35, 65) if p.italic else shape


@reg(0x203C)
def g_dblexclam(p):
    e = F('!', p)
    # Give the two stalks a little more room in the heavy double mark while
    # keeping each dot aligned with its own stalk.
    dx = 112 if p.bold else 100
    return U(shift(squeeze(e, 0.8, 0, 0, 0), 120 - 300 + 0, 0), shift(e, 0, 0)) if False else \
        U(shift(e, -dx, 0), shift(e, dx, 0))


@reg(0x2044)
def g_fractionslash(p):
    return diag(120, -30, 480, p.cap + 30, p.HC * 1.2)


@reg(0x2047)
def g_dblquestion(p):
    q = scale(F('?', p), 0.7, 300, 0, 300, 0, embolden=4)
    q = X.resample(q, 0.8, 1.0, 300, 0, 300, 0)
    return U(shift(q, -140, 0), shift(q, 140, 0))


@reg(0x2052)
def g_commercialminus(p):
    # Move only the lower dot away from the slash in Bold Italic; keep its
    # baseline clearance and the slash's exposed terminal intact.
    lower_dot_x = 452 if p.bold and p.italic else 430
    return U(F('/', p), circle(170, 520, p.dot * 0.8),
             circle(lower_dot_x, 90, p.dot * 0.8))


@reg(0x204E)
def g_lowasterisk(p):
    return shift(F('*', p), 0, -560)


@reg(0x2116)
def g_numero(p):
    # A slightly lighter N and superior ring keep their edges apart in the tight Bold Mono cell.
    n = squeeze(F('N', p), 0.62, 30, 0, 4 if p.bold else 30)
    o = sup(F('o', p), p, base_y=300, s=0.5, cx=480,
            embolden_factor=0.025 if p.bold else 0.075)
    underline_y = 205 if p.bold else 230
    return U(n, o, rect(400, underline_y, 560, underline_y + p.Hb * 0.9))


@reg(0x2122)
def g_trademark(p):
    from xlatin import small_bold
    t = scale(F('T', p), 0.46, 300, 0, 160, 440, embolden=small_bold(p, 0.06))
    m = squeeze(scale(F('M', p), 0.46, 300, 0, 300, 440,
                      embolden=small_bold(p, 0.06) * (0.2 if p.bold else 1)), 0.8, 300, 0, 0)
    b = bbox(m)
    m = shift(m, 300 - b[0], 0)
    return U(t, m)


@reg(0x2103)
def g_degreecelsius(p):
    d = scale(field(0x00B0, p), 0.8, 300, 580, 120, 600)
    c = squeeze(F('C', p), 0.72, 200, 0, 10)
    return U(d, c)


@reg(0x2109)
def g_degreefahrenheit(p):
    d = scale(field(0x00B0, p), 0.8, 300, 580, 88, 600)
    f = squeeze(F('F', p), 0.72, 210, 0, 10)
    return U(d, f)


# ------------------------------------------------------------------ currency
@reg(0x20AC)
def g_euro(p):
    if p.prop:
        # Euro is a tabular currency sign. The proportional C overshoots its
        # fixed cell when the bars are added; start from the cell C instead.
        import xprop
        c = xprop.mono(ord('C'), p)
    else:
        c = shift(F('C', p), 34, 0)
    bar = min(p.Hb, 40 if p.bold else 72)
    upper, lower = (430, 230) if p.bold else (400, 270)
    return U(c, rect(40, upper, 400, upper + bar), rect(40, lower, 380, lower + bar))


@reg(0x20B9)
def g_rupee(p):
    S = p.SC
    top = rect(100, p.cap - p.Hb, 500, p.cap)
    gap = max(60, p.Hb * 0.8)                       # the two bars stay clearly apart in Bold
    mid = rect(100, p.cap - 2 * p.Hb - gap, 500, p.cap - p.Hb - gap)
    bowl = stroke([(150, p.cap - p.Hb / 2, 0), (300, p.cap - p.Hb / 2, 0), (410, 560, -90), (300, 400, 180),
                   (150, 400, 180)], p.penU, widths=[p.Hb, p.Hb, S * (0.8 if p.bold else 0.95), p.C, p.C])
    leg = diag(190, 400, 450, 0, S * 0.95, ylo=0, yhi=410)
    return U(top, mid, I(bowl, keep_below(p.cap)), leg)


@reg(0x20BD)
def g_ruble(p):
    P_ = F('P', p)
    bar_y = 140 if p.bold else 170
    return U(P_, rect(40, bar_y, 360, bar_y + p.Hb))


@reg(0x20A9)
def g_won(p):
    # Currency signs stay tabular in the proportional family. Use the cell-fit
    # W construction here instead of the 8%-wider text W, which cannot fit the
    # fixed 560-unit currency advance.
    if p.prop:
        import xprop
        w = xprop.mono(ord('W'), p)
    else:
        w = F('W', p)
    bar = min(p.Hb, 40 if p.bold else 72)
    upper, lower = (460, 240) if p.bold else (400, 270)
    return U(w, rect(20, upper, 580, upper + bar), rect(20, lower, 580, lower + bar))


@reg(0x20A6)
def g_naira(p):
    # Naira remains tabular in proportional text; use the cell-width N rather
    # than the wider proportional capital form.
    if p.prop:
        import xprop
        n = xprop.mono(ord('N'), p)
    else:
        n = F('N', p)
    bar = min(p.Hb, 40 if p.bold else 72)
    upper, lower = (460, 240) if p.bold else (400, 270)
    return U(n, rect(30, upper, 570, upper + bar), rect(30, lower, 570, lower + bar))


@reg(0x20B1)
def g_peso(p):
    P_ = F('P', p)
    bar = min(p.Hb, 40 if p.bold else 72)
    upper, lower = (600, 400) if p.bold else (560, 450)
    return U(P_, rect(30, upper, 560, upper + bar), rect(30, lower, 560, lower + bar))


@reg(0x20BF)
def g_bitcoin(p):
    b = F('B', p)
    w = p.OP * (0.58 if p.bold else 0.7)
    ticks = U(rect(200, p.cap - 10, 200 + w, p.cap + 90), rect(330, p.cap - 10, 330 + w, p.cap + 90),
              rect(200, -90, 200 + w, 10), rect(330, -90, 330 + w, 10))
    return U(b, ticks)


@reg(0x20AB)
def g_dong(p):
    d = scale(field(0x0111, p), 0.92 if p.bold else 0.86, 300, 0, 300, 120, embolden=6)
    return U(d, rect(130, -40, 500, -40 + p.Hb))


@reg(0x20BA)
def g_lira(p):
    S = p.SC
    st = rect(180, 0, 180 + S, p.cap)
    rule = p.Hb * (0.85 if p.bold else 1.0)
    b1 = line(60, 300, 420, 470, rule)
    b2 = line(60, 170, 420, 340, rule)
    curve = stroke([(180 + S / 2, 20, 0), (380, 40, 20), (500, 300, 80)], p.penU, widths=[p.Hb + 10, p.C * 1.2, S * 0.8])
    return U(st, I(U(b1, b2), keep_left(440)), curve, rect(180, 0, 300, p.Hb + 6))


@reg(0x20B4)
def g_hryvnia(p):
    s = F('S', p)
    bar = min(p.Hb, 40 if p.bold else 72)
    upper, lower = (450, 230) if p.bold else (420, 280)
    return U(s, rect(80, upper, 520, upper + bar), rect(80, lower, 520, lower + bar))


@reg(0x20B8)
def g_tenge(p):
    stem = rect(300 - p.SC / 2, 0, 300 + p.SC / 2, p.cap - 140)
    t = bracket(p, stem, foot(p, 300 - p.SC / 2 - 90, 300 + p.SC / 2 + 90))
    bar = min(p.Hb, 40 if p.bold else 72)
    gap = 200 if p.bold else 140
    return U(t, rect(70, p.cap - bar, 530, p.cap),
             rect(70, p.cap - gap - bar, 530, p.cap - gap))


@reg(0x20AA)
def g_sheqel(p):
    S = p.S * 0.85
    # Pare the two facing hook terminals in Bold so they do not crowd the
    # central counter; preserve the full-width terminals in the lighter styles.
    end = S * (0.84 if p.bold else 1.0)
    a = stroke([(130, 0, 90), (130, 500, 90), (300, 640, 0), (420, 500, -90), (420, 180, -90)], Pen(S, p.C),
               widths=[S, S, p.C, S, end])
    b = stroke([(470, p.cap - 60, -90), (470, 140, -90), (300, 0, 180), (180, 140, 90), (180, 460, 90)], Pen(S, p.C),
               widths=[S, S, p.C, S, end])
    return U(I(a, keep_above(0)), I(b, keep_below(p.cap)))


# ------------------------------------------------------------------ letterlike
# Double-struck capitals: the main stroke carries a white inline about a third of its width, with
# equal walls either side (a channel narrower than ~0.3 of the stroke fills in at text sizes; the
# walls must stay at least as heavy as the hairlines). Every inline is measured from the drawn
# stroke, so it follows the weight.
INLINE = 0.32


def _inline_ratio(p):
    # Bold double-struck channels need extra width to survive the filled side walls.
    return 0.37 if p.bold else INLINE


def _inline(f, slots):
    for s in slots:
        f = D(f, s)
    return f


def _run_at(f, y, which=0):
    """(x0, x1) of the `which`-th ink run on row y (0 = leftmost, -1 = rightmost)."""
    import engine as E
    r = int(round((y - E.Y0) / E.STEP))
    row = f[r] < 0
    xs = E.XX[0]
    runs, i, n = [], 0, len(row)
    while i < n:
        if row[i]:
            j = i
            while j < n and row[j]:
                j += 1
            runs.append((float(xs[i]), float(xs[j - 1]) + E.STEP))
            i = j
        else:
            i += 1
    return runs[which]


def _stem_slot(f, p, which, y0=None, y1=None):
    """Vertical inline in the stem that is the `which`-th ink run at mid cap height."""
    a, b = _run_at(f, p.cap * 0.3, which)          # below any crossbar
    w = (b - a) * _inline_ratio(p)
    c = (a + b) / 2
    y0 = p.T + 36 if y0 is None else y0
    y1 = p.cap - p.T - 36 if y1 is None else y1
    return rect(c - w / 2, y0, c + w / 2, y1)


def _bowl_slot(f, p, cx, cy, ry_out):
    """Inline in the left side of a round capital (C, Q), following its outer curve."""
    a, b = _run_at(f, cy, 0)
    w = (b - a) * _inline_ratio(p)
    m = (b - a - w) / 2                       # wall width
    rx = cx - a
    return I(D(ellipse(cx, cy, rx - m, ry_out - m), ellipse(cx, cy, rx - m - w, ry_out - m - w)),
             keep_left(cx - 50), keep_above(160), keep_below(p.cap - 160))


@reg(0x2102)
def g_doubleC(p):
    f = G.GLYPHS['C'](p)
    return shift(_inline(f, [_bowl_slot(f, p, 320, p.cap / 2, p.cap / 2 + p.o)]), 9, 0)


@reg(0x210D)
def g_doubleH(p):
    f = G.GLYPHS['H'](p)
    return _inline(f, [_stem_slot(f, p, 0), _stem_slot(f, p, -1)])


@reg(0x2115)
def g_doubleN(p):
    f = G.GLYPHS['N'](p)
    # the diagonal: measure its horizontal run at mid height (the stems are the outer runs)
    rs = [_run_at(f, p.cap * 0.5, k) for k in range(3)]
    a, b = rs[1]
    w = (b - a) * _inline_ratio(p)
    l0, r1 = 92, 508
    th = p.HC * 1.2
    sl = diag(l0 + 10, p.cap, r1 - 10, 0, w * 0.75, ylo=p.T + 40, yhi=p.cap - p.T - 40)
    sl = I(sl, keep_right(l0 + th + 18), keep_left(r1 - th - 18))
    return _inline(f, [sl])


@reg(0x2119)
def g_doubleP(p):
    f = G.GLYPHS['P'](p)
    return shift(_inline(f, [_stem_slot(f, p, 0)]), 11, 0)


@reg(0x211A)
def g_doubleQ(p):
    f = G.GLYPHS['Q'](p)
    return _inline(f, [_bowl_slot(f, p, 300, p.cap / 2, p.cap / 2 + p.o)])


@reg(0x211D)
def g_doubleR(p):
    f = G.GLYPHS['R'](p)
    return shift(_inline(f, [_stem_slot(f, p, 0)]), 8, 0)


@reg(0x2124)
def g_doubleZ(p):
    f = G.GLYPHS['Z'](p)
    a, b = _run_at(f, p.cap * 0.5, 0)
    w = (b - a) * _inline_ratio(p)
    sl = diag(492, p.cap - p.Hb / 2, 100, p.Hb / 2, w * 0.8, ylo=p.Hb + 40, yhi=p.cap - p.Hb - 40)
    return _inline(f, [sl])


@reg(0x2113)
def g_scriptl(p):
    S = p.S * 0.9
    nodes = [(150, 110, 40), (300, 360, 70), (400, 620, 80), (380, p.asc - 20, 120), (310, p.asc - 30, 230),
             (270, 500, -80), (280, 120, -80), (340, 0, -10), (470, 60, 40)]
    return stroke(nodes, Pen(S, p.C, angle=10, power=1.5),
                  widths=[p.C, None, S * 0.8, p.C, None, S * (0.78 if p.bold else 1), S, p.C, p.C])


@reg(0x210F)
def g_hbar_planck(p):
    h = F('h', p)
    if not p.bold:
        bar = line(30, 560, 330, 660, p.Hb)
    else:
        # Ease the crossing through h's tall stem while retaining full-width tips.
        angle = math.degrees(math.atan2(100, 300))
        crossing = min(0.84, max(0.72, (68 + p.S) / 300))
        positions = (0, crossing - 0.11, crossing - 0.055,
                     crossing, crossing + 0.055, crossing + 0.11, 1)
        widths = (p.Hb, p.Hb, p.Hb * 0.92, p.Hb * 0.84,
                  p.Hb * 0.92, p.Hb, p.Hb)
        nodes = [(30 + 300 * t, 560 + 100 * t, angle) for t in positions]
        bar = stroke(nodes, Pen(p.Hb, p.Hb), widths=widths)
    return U(h, bar)


@reg(0x2135)
def g_aleph(p):
    """Aleph: a thick diagonal from a serifed top left to a footed bottom right; a short upper-right
    arm rising from the diagonal to a small hook; a lower-left leg dropping from it to a foot. The
    arms stop well short of the diagonal's corners (reaching them turns the sign into an X)."""
    S = p.S
    H = p.cap
    d = diag(150, H - 30, 470, 0, dgw(150, H, 470, 0, S * 1.05), ylo=0, yhi=H - 30)
    # the arms leave the diagonal at different heights -- the right arm low, the left leg high --
    # which gives the sign its twist; meeting at one point makes an X
    root_width = p.HC * (0.95 if p.bold else 1.2)
    arm = stroke([(352, 250, 62), (420, 470, 80), (432, H - 52, 94)], Pen(S * 0.8, p.C),
                 widths=[root_width, S * 0.62, S * 0.6])
    arm = U(arm, hook_with_ball(p, [(432, H - 60, 90), (462, H - 8, 20), (520, H - 30, -40)],
                                [S * (0.44 if p.bold else 0.56), p.C, p.C], R=p.ball * 0.6))
    leg = stroke([(258, 446, -120), (196, 260, -100), (186, 40, -90)], Pen(S * 0.8, p.C),
                 widths=[root_width, S * 0.62, S * 0.6])
    leg = U(leg, rect(186 - S * 0.3, 0, 186 + S * 0.3, 60))
    f = U(d, arm, leg)
    # the diagonal's top ends like the font's other diagonals (x v w): flat, with a head serif
    return bracket(p, f, foot(p, 110, 262), foot(p, 396, 548), foot(p, 92, 248, y=H - 30, top=True),
                   k=p.k * 0.7)


@reg(0x2118)
def g_weierstrass(p):
    """The Weierstrass p: a script p. A stem that starts with a thin entry, runs down and curls to
    the left into a ball terminal; the bowl is the one pen stroke of b d p q (`bowl_right`), springing
    from the stem as a hairline and returning to it, drawn taller than a p's (it is a calligraphic
    letter: its bowl reaches into the ascender zone)."""
    S = p.S
    wt = p.pen.width(0) + 4
    top = p.xh + 90                                  # the entry stands above the x-height
    sx = 236                                         # centre line of the stem
    nodes = [(sx + 26, top, -104), (sx, 380, -90), (sx, 20, -90), (sx - 50, p.desc + wt / 2 - p.o + 2, 190),
             (sx - 132, p.desc + 46, 120)]
    sw = S * (0.84 if p.bold else 1.0)               # the lighter stem opens the loop at its entry
    stem = hook_with_ball(p, nodes, [p.C * 0.7, sw, sw, wt * 0.9, p.C],
                          R=p.ball * (0.88 if p.bold else 0.95))
    bowl = G.bowl_right(p, sx - sw / 2, sx + sw / 2, 506, 170, p.xh + 10)
    return U(stem, bowl)


# Roman numerals (single letters)
for _cp, _ch in ((0x2160, 'I'), (0x2164, 'V'), (0x2169, 'X'), (0x216C, 'L'), (0x216D, 'C'), (0x216E, 'D'),
                 (0x216F, 'M'), (0x2170, 'i'), (0x2174, 'v'), (0x2179, 'x'), (0x217C, 'l'), (0x217D, 'c'),
                 (0x217E, 'd'), (0x217F, 'm')):
    reg(_cp)((lambda ch: (lambda p: F(ch, p)))(_ch))


@reg(0x2161)
def g_roman2(p):
    i = squeeze(F('I', p), 0.6, 30, 0, 10)
    pair = U(i, shift(i, 300, 0))
    if p.bold:
        left = bbox(i)
        right = bbox(shift(i, 300, 0))
        center = (left[2] + right[0]) / 2
        half = 60 if p.italic else 18
        slit = U(
            I(rect(center - half, 0, center + half, 120),
              keep_above(0), keep_below(120)),
            I(rect(center - half, p.cap - 120, center + half, p.cap + 20),
              keep_above(p.cap - 120), keep_below(p.cap + 20)),
        )
        pair = D(pair, slit)
    return pair


@reg(0x2162)
def g_roman3(p):
    i = squeeze(F('I', p), 0.42, 10, 0, 12)
    parts = (i, shift(i, 195, 0), shift(i, 390, 0))
    triple = U(*parts)
    if p.bold:
        centers = []
        for left_part, right_part in zip(parts, parts[1:]):
            centers.append((bbox(left_part)[2] + bbox(right_part)[0]) / 2)
        half = 60 if p.italic else 18
        cuts = []
        for center in centers:
            cuts.append(U(
                I(rect(center - half, 0, center + half, 120),
                  keep_above(0), keep_below(120)),
                I(rect(center - half, p.cap - 120, center + half, p.cap + 20),
                  keep_above(p.cap - 120), keep_below(p.cap + 20)),
            ))
        triple = D(triple, U(*cuts))
    return triple


# ------------------------------------------------------------------ mathematics
def op_bar(p, x0, x1, y):
    w = p.OP
    return rect(x0, y - w / 2, x1, y + w / 2)


@reg(0x2212)
def g_minus(p):
    return op_bar(p, 90, 510, p.ma)


@reg(0x2215)
def g_divslash(p):
    return F('/', p)


@reg(0x2216)
def g_setminus(p):
    return diag(140, p.ma + 260, 460, p.ma - 260, p.OP * 1.0)


@reg(0x2217)
def g_asteriskop(p):
    a = scale(F('*', p), 0.8, 300, p.cap - 170, 300, p.ma, embolden=4)
    return a


@reg(0x2218)
def g_ringop(p):
    w = p.OP * (0.85 * 0.65 if p.bold else 0.85)
    return ring(300, p.ma, 100, 100, w, w, n=2, rot=0)

@reg(0x221A)
def g_radical(p):
    top_y = p.asc + 40
    cap = p.HC * 1.1
    down_width = p.S * 0.85
    up_width = p.HC * 0.9
    hook = I(line(70, 300, 145, 340, p.HC * 1.3), keep_below(340))
    down = poly([(120, 340), (120 + down_width, 340), (260, -20), (220, -20)])
    up = poly([(220, -20), (220 + up_width, -20),
               (500 + up_width, top_y - cap), (500, top_y)])
    return U(hook, down, up, rect(500, top_y - cap, 604, top_y))


@reg(0x221B)
def g_cuberoot(p):
    r = field(0x221A, p)
    n = scale(F('3', p), 0.36, 300, 0, 130, 420, embolden=6)
    return U(r, n)


@reg(0x221C)
def g_fourthroot(p):
    r = field(0x221A, p)
    n = scale(F('4', p), 0.36, 300, 0, 130, 420, embolden=6)
    return U(r, n)


@reg(0x221E)
def g_infinity(p):
    """Two large open loops crossing at the centre, with contrast: thick on the outer sides, thin
    where they cross, so the sign is light enough to sit among the operators."""
    w = p.OP * 0.86
    a = ring(176, p.ma, 150, 120, w * 0.98, w * 0.56, rot=-18)
    b = ring(424, p.ma, 150, 120, w * 0.98, w * 0.56, rot=18)
    return U(a, b)


@reg(0x221D)
def g_proportional(p):
    w = p.OP * 0.9
    a = ring(210, p.ma, 130, 110, w * 0.9, w * 0.65, rot=-20)
    arc = stroke([(520, p.ma + 110, 200), (320, p.ma, -70), (520, p.ma - 110, -20)], Pen(w * 1.2, w * 0.75),
                 widths=[w * 0.7, None, w * 0.7])
    return U(a, arc)


@reg(0x2202)
def g_partial(p):
    S = p.S
    o = ring(270, 220, 190, 220 + p.o, S * p.rnd, p.C, rot=8)
    wt = p.pen.width(0)
    hook_factor = 0.88 if p.bold else 1.0
    arm = stroke([(460 - S / 2 + 4, 230, 90), (440, 520, 100), (300, p.cap + p.o - wt / 2, 180), (160, 610, 236)],
                 p.pen, widths=[S * hook_factor, S * 0.95 * hook_factor, wt, p.C])
    arm = SU(arm, circle(176, 600, p.ball), p.k)
    return U(o, arm)


@reg(0x2207)
def g_nabla(p):
    return rot180(field(0x0394, p), p.cap / 2)


@reg(0x2200)
def g_forall(p):
    w = p.HC * 1.3
    l = diag(70, p.cap, 300, -10, p.SC * 0.92, ylo=-10, yhi=p.cap)
    r = diag(300, -10, 530, p.cap, w, ylo=-10, yhi=p.cap)
    bar_y = 360 if p.bold else 400
    return U(l, r, rect(150, bar_y, 450, bar_y + p.Hb))


@reg(0x2203)
def g_exists(p):
    w = p.SC
    st = rect(500 - w, 0, 500, p.cap)
    top = rect(100, p.cap - p.Hb, 500, p.cap)
    bottom = rect(100, 0, 500, p.Hb + 6)
    center = 340 + p.Hb / 2
    half = p.Hb * (0.44 if p.bold and p.italic else 0.5)
    middle = rect(140, center - half, 500, center + half)
    if p.bold and p.italic:
        middle = SU(st, middle, p.SC * 0.06)
    return U(st, top, middle, bottom)

@reg(0x2204)
def g_notexists(p):
    slash_w = p.HC * (0.88 if p.bold and p.italic else 1.1)
    return U(field(0x2203, p), diag(110, -60, 490, p.cap + 60, slash_w))


@reg(0x2205)
def g_emptyset(p):
    w = p.OP
    r = ring(300, p.cap / 2 - 10, 200, 200, w * 0.9, w * 0.8, n=2, rot=0)
    return U(r, diag(130, 20, 470, p.cap - 40, w * 0.75))


def _elem(p, scale_=1.0):
    w = p.OP
    h = 220 * scale_
    nodes = [(500, p.ma + h, 180), (110 + w * 0.6, p.ma, -90), (500, p.ma - h, 0)]
    arc = stroke(nodes, Pen(w * 1.25, w * 0.8, angle=0), widths=[w * 0.85, w * 1.25, w * 0.85])
    bar_w = w * (0.82 if p.bold else 0.9)
    return U(arc, rect(130, p.ma - bar_w / 2, 470, p.ma + bar_w / 2))

@reg(0x2208)
def g_element(p):
    return _elem(p)


@reg(0x220A)
def g_smallelement(p):
    return scale(_elem(p), 0.72, 300, p.ma, 300, p.ma, embolden=6)


@reg(0x2209)
def g_notelement(p):
    return U(_elem(p), diag(150, p.ma - 330, 450, p.ma + 330, p.HC * 1.2))


@reg(0x220B)
def g_contains(p):
    return mirror_x(_elem(p))


@reg(0x220C)
def g_notcontains(p):
    return U(mirror_x(_elem(p)), diag(150, p.ma - 330, 450, p.ma + 330, p.HC * 1.2))


@reg(0x220E)
def g_qed(p):
    return rect(150, 0, 450, 360)


def _nary_frame(p):
    return p.desc + 40, p.asc + 40


@reg(0x220F)
def g_product(p):
    lo, hi = _nary_frame(p)
    S = p.SC
    inner_extension = 24 if p.bold and not p.prop and not p.italic else 40
    f = U(rect(110, lo, 110 + S, hi), rect(490 - S, lo, 490, hi), rect(110, hi - p.Hb - 6, 490, hi))
    return bracket(p, f, foot(p, 60, 110 + S + inner_extension, y=lo), foot(p, 490 - S - inner_extension, 540, y=lo),
                   foot(p, 60, 540, y=hi, top=True))


@reg(0x2210)
def g_coproduct(p):
    lo, hi = _nary_frame(p)
    return rot180(field(0x220F, p), (lo + hi) / 2)


@reg(0x2211)
def g_summation(p):
    lo, hi = _nary_frame(p)
    mid = (lo + hi) / 2
    top = rect(80, hi - p.Hb - 4, 500, hi)
    bot = rect(70, lo, 520, lo + p.Hb + 8)
    d1 = diag(96, hi - 10, 340, mid, p.SC * 0.95, ylo=mid - 10, yhi=hi - 10)
    d2 = diag(340, mid, 92, lo + p.Hb, p.HC * 1.3, ylo=lo + p.Hb / 2, yhi=mid + 10)
    join = p.SC * 0.18
    upper = SU(top, d1, join)
    center = SU(d1, d2, join)
    lower = SU(bot, d2, join)
    f = U(upper, center, lower, beak(p, 500, hi, 180, 'down', 'right'), beak(p, 520, lo, 190, 'up', 'right'))
    return I(f, keep_right(60))

@reg(0x2223)
def g_divides(p):
    w = p.OP
    return rect(300 - w / 2, p.ma - 300, 300 + w / 2, p.ma + 300)


@reg(0x2224)
def g_notdivides(p):
    slash = p.HC * (0.85 if p.bold else 1.2)
    return U(field(0x2223, p), line(180, p.ma - 110, 420, p.ma + 110, slash))


@reg(0x2225)
def g_parallel(p):
    w = p.OP
    spread = w * (0.10 if p.bold else 0.0)
    return U(rect(220 - spread - w / 2, p.ma - 300, 220 - spread + w / 2, p.ma + 300),
             rect(380 + spread - w / 2, p.ma - 300, 380 + spread + w / 2, p.ma + 300))


@reg(0x2226)
def g_notparallel(p):
    slash = p.HC * (0.85 if p.bold else 1.2)
    return U(field(0x2225, p), line(120, p.ma - 130, 480, p.ma + 130, slash))


def _wedge(p, up=True):
    w = p.OP * (0.90 if p.bold else 1.0)
    a = line(100, p.ma - 230, 300, p.ma + 240, w)
    b = line(300, p.ma + 240, 500, p.ma - 230, w)
    f = I(U(a, b), keep_below(p.ma + 240), keep_above(p.ma - 230))
    return f if up else mirror_y(f, p.ma)


@reg(0x2227)
def g_logicaland(p):
    return _wedge(p)


@reg(0x2228)
def g_logicalor(p):
    return _wedge(p, False)


def _cap(p, h=230, hw=190, w=None, shoulder_width=None, apex_width_scale=1.0):
    w = p.OP if w is None else w
    shoulder_y = h * (0.30 if p.bold else 0.2)
    shoulder_width = (1.10 if p.bold else 1.25) if shoulder_width is None else shoulder_width
    nodes = [(300 - hw, p.ma - h, 90), (300 - hw, p.ma + shoulder_y, 90), (300, p.ma + h, 0),
             (300 + hw, p.ma + shoulder_y, -90), (300 + hw, p.ma - h, -90)]
    return stroke(nodes, Pen(w * 1.25, w * 0.85, angle=0),
                  widths=[w * 1.2, w * shoulder_width, w * 0.9 * apex_width_scale,
                          w * shoulder_width, w * 1.2])


@reg(0x2229)
def g_intersection(p):
    return _cap(p)


@reg(0x222A)
def g_union(p):
    return mirror_y(_cap(p), p.ma)


@reg(0x22C2)
def g_naryintersection(p):
    lo, hi = _nary_frame(p)
    shoulder = 1.00 if p.bold else None
    f = _cap(p, h=(hi - lo) / 2 - 10, hw=210, w=p.S * 0.9,
             shoulder_width=shoulder)
    return shift(f, 0, (lo + hi) / 2 - p.ma)


@reg(0x22C3)
def g_naryunion(p):
    lo, hi = _nary_frame(p)
    if p.bold and p.italic:
        f = _cap(p, h=(hi - lo) / 2 - 10, hw=210, w=p.S * 0.9,
                 shoulder_width=1.10, apex_width_scale=0.82)
    else:
        f = field(0x22C2, p)
    return mirror_y(f, (lo + hi) / 2)


@reg(0x22C0)
def g_naryand(p):
    lo, hi = _nary_frame(p)
    w = p.S * 0.9
    a = line(90, lo, 300, hi, w)
    right_width = p.HC * 1.3
    b = (line(300, hi, 510, lo, right_width * 0.80, right_width)
         if p.bold and p.italic else line(300, hi, 510, lo, right_width))
    return I(U(a, b), keep_below(hi), keep_above(lo))


@reg(0x22C1)
def g_naryor(p):
    lo, hi = _nary_frame(p)
    if p.bold:
        vertex = lo + 22
        left_width, right_width = p.HC * 1.3, p.S * 0.9
        left = line(90, hi, 300, vertex, left_width * 0.88, left_width)
        right = line(300, vertex, 510, hi, right_width, right_width * 0.88)
        return I(U(left, right), keep_below(hi), keep_above(lo))
    return mirror_y(field(0x22C0, p), (lo + hi) / 2)


def _integral(p, x=300, sx=1.0, weight=1.0, terminal_scale=1.0):
    S = p.S * 0.92 * (0.55 + 0.45 * sx) * weight
    thin = p.C * weight
    lo, hi = p.desc - 20, p.asc + 60
    nodes = [(x + 150 * sx, hi - 70, 90), (x + 90 * sx, hi, 180), (x + 30 * sx, hi - 110, -98),
             (x - 30 * sx, lo + 110, -98), (x - 90 * sx, lo, 180), (x - 150 * sx, lo + 70, 90)]
    pen = Pen(S, thin, angle=0, power=1.5)
    f = stroke(nodes, pen, widths=[thin, thin * 1.1, S, S, thin * 1.1, thin])
    R = p.ball * (0.75 if p.bold else 0.85) * (0.45 + 0.55 * sx) * weight * terminal_scale
    f = SU(f, circle(x + 150 * sx - R * 0.3, hi - 70 - R * 0.2, R), 10)
    f = SU(f, circle(x - 150 * sx + R * 0.3, lo + 70 + R * 0.2, R), 10)
    return f


@reg(0x222B)
def g_integral(p):
    return _integral(p)


@reg(0x222C)
def g_dblintegral(p):
    return U(_integral(p, 180, 0.55, 0.85), _integral(p, 420, 0.55, 0.85))


@reg(0x222D)
def g_tripleintegral(p):
    return U(_integral(p, 115, 0.22, 0.65), _integral(p, 300, 0.22, 0.65),
             _integral(p, 485, 0.22, 0.65))


@reg(0x222E)
def g_contourintegral(p):
    w = p.OP * 0.55
    return U(_integral(p, weight=0.8), ring(300, p.ma + 40, 155, 125, w, w * 0.8, n=2, rot=0))


def _dots3(p, pts, r=None):
    r = p.dot * 0.85 if r is None else r
    return U(*[circle(x, y, r) for x, y in pts])


@reg(0x2234)
def g_therefore(p):
    pts = [(300, p.ma + 170), (150, p.ma - 140), (450, p.ma - 140)]
    if p.bold and p.italic:
        r = p.dot * 0.85
        return U(*[ellipse(x, y, r * 0.78, r) for x, y in pts])
    return _dots3(p, pts)


@reg(0x2235)
def g_because(p):
    return _dots3(p, [(300, p.ma - 170), (150, p.ma + 140), (450, p.ma + 140)])


@reg(0x2236)
def g_ratio(p):
    return _dots3(p, [(300, p.ma + 150), (300, p.ma - 150)])


@reg(0x2237)
def g_proportion(p):
    pts = [(170, p.ma + 150), (170, p.ma - 150), (430, p.ma + 150), (430, p.ma - 150)]
    if p.bold and p.italic:
        r = p.dot * 0.85
        return U(*[ellipse(x, y, r * 0.78, r) for x, y in pts])
    return _dots3(p, pts)


def _tilde(p, y, hw=210, h=60):
    w = p.OP * 0.95
    nodes = [(300 - hw, y - h * 0.6, 60), (300 - hw * 0.45, y + h, 0), (300 + hw * 0.45, y - h, 0),
             (300 + hw, y + h * 0.6, 60)]
    mid = w * 0.82 if p.bold else None
    return stroke(nodes, Pen(w * 1.1, w * 0.85, angle=0), widths=[w * 0.9, mid, mid, w * 0.9])


@reg(0x223C)
def g_similar(p):
    return _tilde(p, p.ma)


@reg(0x223D)
def g_reversedtilde(p):
    return mirror_x(_tilde(p, p.ma))


@reg(0x2243)
def g_asymptequal(p):
    return U(_tilde(p, p.ma + 90), op_bar(p, 90, 510, p.ma - 110))


@reg(0x2245)
def g_congruent(p):
    return U(_tilde(p, p.ma + (160 if p.bold else 150)),
             op_bar(p, 90, 510, p.ma - 10), op_bar(p, 90, 510, p.ma - 170))


@reg(0x2248)
def g_approxequal(p):
    return U(_tilde(p, p.ma + 85), _tilde(p, p.ma - 85))


def _slash_through(p, f, h=300):
    return U(f, diag(170, p.ma - h, 430, p.ma + h, p.HC * 1.2))


def _slash_through_waist(p, f, h=300, middle=0.78):
    """Keep long exposed ends while opening the center crossings in heavy negated forms."""
    if not p.bold:
        return _slash_through(p, f, h)
    w = p.HC * 1.2
    angle = math.degrees(math.atan2(800, 800 * 260 / 600))
    nodes = [(300 - 260 * 400 / 600, p.ma - 400, angle),
             (300 - 260 * 100 / 600, p.ma - 100, angle),
             (300 + 260 * 100 / 600, p.ma + 100, angle),
             (300 + 260 * 400 / 600, p.ma + 400, angle)]
    slash = stroke(nodes, Pen(w, w, angle=angle), widths=[w, w * middle, w * middle, w])
    slash = I(slash, keep_above(p.ma - h), keep_below(p.ma + h))
    return U(f, slash)


def _slash_through_lower_waist(p, f, h=300, lower=0.72):
    """Lighten a negation stroke at the lower-rule crossing without shortening its ends."""
    if not p.bold:
        return _slash_through(p, f, h)
    w = p.HC * 1.2
    angle = math.degrees(math.atan2(800, 800 * 260 / 600))
    nodes = [(300 - 260 * 400 / 600, p.ma - 400, angle),
             (300 - 260 * 250 / 600, p.ma - 250, angle),
             (300 - 260 * 100 / 600, p.ma - 100, angle),
             (300 + 260 * 100 / 600, p.ma + 100, angle),
             (300 + 260 * 400 / 600, p.ma + 400, angle)]
    slash = stroke(nodes, Pen(w, w, angle=angle), widths=[w, w * lower, w * lower, w, w])
    slash = I(slash, keep_above(p.ma - h), keep_below(p.ma + h))
    return U(f, slash)


def _subset_neq_slash(p):
    if not p.bold:
        return line(250, p.ma - 290, 350, p.ma - 110, p.HC * 1.1)
    w = p.HC * 1.1
    angle = math.degrees(math.atan2(180, 100))
    slash = stroke([(250, p.ma - 310, angle), (300, p.ma - 200, angle),
                    (350, p.ma - 110, angle)], Pen(w, w, angle=angle),
                   widths=[w, w * 0.72, w])
    return slash


@reg(0x2249)
def g_notapprox(p):
    return _slash_through(p, field(0x2248, p))


@reg(0x2244)
def g_notasympt(p):
    return _slash_through_waist(p, field(0x2243, p), middle=0.72)


@reg(0x2247)
def g_notcongruent(p):
    return _slash_through(p, field(0x2245, p))


@reg(0x2241)
def g_notsimilar(p):
    return _slash_through_waist(p, field(0x223C, p), 220, middle=0.72)


@reg(0x2250)
def g_dotequal(p):
    return U(F('=', p), circle(300, p.ma + 230, p.dot * 0.8))


@reg(0x2254)
def g_colonequal(p):
    eq = squeeze(F('=', p), 0.72, 200, 0, 0)
    r = p.dot * 0.8
    rx = r * (0.82 if p.bold else 1.0)
    return U(eq, ellipse(110, p.ma + 76, rx, r), ellipse(110, p.ma - 76, rx, r))


@reg(0x225C)
def g_deltaequal(p):
    t = scale(field(0x0394, p), 0.3, 300, 0, 300, p.ma + 150, embolden=6)
    return U(F('=', p), t)


@reg(0x2260)
def g_notequal(p):
    slash_w = p.HC * (1.0 if p.bold else 1.2)
    return U(F('=', p), diag(170, p.ma - 250, 430, p.ma + 250, slash_w))

@reg(0x2261)
def g_equivalence(p):
    return U(op_bar(p, 90, 510, p.ma + 140), op_bar(p, 90, 510, p.ma), op_bar(p, 90, 510, p.ma - 140))


@reg(0x2262)
def g_notequiv(p):
    eq = field(0x2261, p)
    if not p.bold:
        return _slash_through(p, eq)
    h = 300
    w = p.HC * 1.2
    angle = math.degrees(math.atan2(800, 800 * 260 / 600))
    nodes = [(300 - 260 * 400 / 600, p.ma - 400, angle),
             (300 - 260 * 100 / 600, p.ma - 100, angle),
             (300 + 260 * 100 / 600, p.ma + 100, angle),
             (300 + 260 * 400 / 600, p.ma + 400, angle)]
    slash = stroke(nodes, Pen(w, w, angle=angle), widths=[w, w * 0.78, w * 0.78, w])
    slash = I(slash, keep_above(p.ma - h), keep_below(p.ma + h))
    return U(eq, slash)


def _less(p, y, h=170, x0=120, x1=486):
    w = p.OP * 0.95
    a = line(x1, y + h, x0, y, w)
    b = line(x0, y, x1, y - h, w)
    tip = circle(x0 + w * 0.1, y, w * 0.5)
    return U(I(U(a, b), keep_left(x1 + 14)), I(tip, keep_right(x0 - 10)))


@reg(0x2264)
def g_lessequal(p):
    return U(_less(p, p.ma + 90, 170), op_bar(p, 120, 486, p.ma - 200))


@reg(0x2265)
def g_greaterequal(p):
    return mirror_x(field(0x2264, p))


@reg(0x2266)
def g_lessoverequal(p):
    return U(_less(p, p.ma + 150, 130), op_bar(p, 120, 486, p.ma - 120), op_bar(p, 120, 486, p.ma - 250))


@reg(0x2267)
def g_greateroverequal(p):
    return mirror_x(field(0x2266, p))


@reg(0x226A)
def g_muchless(p):
    spread = 10 if p.bold else 0
    return U(_less(p, p.ma, 170, 60 - spread, 255 - spread),
             _less(p, p.ma, 170, 345 + spread, 540 + spread))


@reg(0x226B)
def g_muchgreater(p):
    return mirror_x(field(0x226A, p))


@reg(0x226E)
def g_notless(p):
    # Keep the slash away from the angle's point so the enclosed triangle
    # remains visible after the underlying angle is drawn with a true miter.
    x0, x1 = (340, 500) if p.bold else (270, 530)
    return U(F('<', p), diag(x0, p.ma - 300, x1, p.ma + 300, p.HC * 0.7))


@reg(0x226F)
def g_notgreater(p):
    x0, x1 = (100, 260) if p.bold else (70, 330)
    return U(F('>', p), diag(x0, p.ma - 300, x1, p.ma + 300, p.HC * 0.7))


@reg(0x2270)
def g_notlessequal(p):
    return _slash_through(p, field(0x2264, p))


@reg(0x2271)
def g_notgreaterequal(p):
    return _slash_through(p, field(0x2265, p))


@reg(0x227A)
def g_precedes(p):
    """Each arm is one arc: steep at its outer end, horizontal where the two meet at the point."""
    w = p.OP * 0.9
    meeting = w * (0.64 if p.bold else 0.82)
    a = stroke([(492, p.ma + 228, 238), (110, p.ma + w * 0.18, 180)], Pen(w * 1.1, w * 0.85),
               widths=[w * 0.92, meeting])
    b = mirror_y(a, p.ma)
    return U(a, b)


@reg(0x227B)
def g_succeeds(p):
    return mirror_x(field(0x227A, p))


_SUBSET_BOLD_CENTER = 1.15


def _subset(p, y=None, h=200):
    y = p.ma if y is None else y
    w = p.OP
    center = w * (_SUBSET_BOLD_CENTER if p.bold else 1.25)
    nodes = [(500, y + h, 180), (300, y + h, 180), (110 + w * 0.6, y, -90), (300, y - h, 0), (500, y - h, 0)]
    return stroke(nodes, Pen(center, w * 0.85, angle=0), widths=[w * 0.85, w * 0.85, center, w * 0.85, w * 0.85])


@reg(0x2282)
def g_subset(p):
    return _subset(p)


@reg(0x2283)
def g_superset(p):
    return mirror_x(_subset(p))


@reg(0x2284)
def g_notsubset(p):
    return _slash_through_waist(p, _subset(p))


@reg(0x2285)
def g_notsuperset(p):
    return _slash_through_waist(p, mirror_x(_subset(p)))


@reg(0x2286)
def g_subseteq(p):
    return U(_subset(p, p.ma + 100, 170), op_bar(p, 110, 500, p.ma - 200))


@reg(0x2287)
def g_superseteq(p):
    return mirror_x(field(0x2286, p))


@reg(0x2288)
def g_notsubseteq(p):
    return _slash_through_lower_waist(p, field(0x2286, p))


@reg(0x2289)
def g_notsuperseteq(p):
    slash = diag(125, p.ma - 300, 385, p.ma + 300, p.HC * 0.8)
    return U(field(0x2287, p), slash)


@reg(0x228A)
def g_subsetneq(p):
    return U(_subset(p, p.ma + 100, 170), op_bar(p, 110, 500, p.ma - 200), _subset_neq_slash(p))


@reg(0x228B)
def g_supersetneq(p):
    return mirror_x(field(0x228A, p))


def _sqcap(p):
    w = p.OP
    left, right = 110 + w * 1.1, 490 - w * 1.1
    floor = p.ma + 220 - w
    legs = U(rect(110, p.ma - 220, left, p.ma + 220), rect(right, p.ma - 220, 490, p.ma + 220))
    bar = rect(110, floor, 490, p.ma + 220)
    if not p.bold:
        return U(legs, bar)
    r = p.k * 0.9
    base = U(legs, bar)
    corners = U(rect(left - 2 * r, floor - 2 * r, left + 2 * r, floor + 2 * r),
                rect(right - 2 * r, floor - 2 * r, right + 2 * r, floor + 2 * r))
    eased = I(SU(legs, bar, r), corners)
    return U(D(base, corners), eased)


@reg(0x2293)
def g_sqcap(p):
    return _sqcap(p)


@reg(0x2294)
def g_sqcup(p):
    return mirror_y(_sqcap(p), p.ma)


def _circled(p, inner):
    w = p.OP * 0.9
    r = ring(300, p.ma, 236, 236, w * 1.1, w, n=2, rot=0)
    return U(r, inner)


def _circled_diagonal(p, start, end, widths):
    x0, y0 = start
    x1, y1 = end
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    w = p.OP * 0.9
    side_a, side_b = [], []
    for i, factor in enumerate(widths):
        t = i / (len(widths) - 1)
        x, y = x0 + dx * t, y0 + dy * t
        offset = w * factor / 2
        side_a.append((x + nx * offset, y + ny * offset))
        side_b.append((x - nx * offset, y - ny * offset))
    return poly(side_a + side_b[::-1])


@reg(0x2295)
def g_oplus(p):
    w = p.OP * (0.80 if p.bold else 0.9)
    inner = U(rect(70, p.ma - w / 2, 530, p.ma + w / 2),
              rect(300 - w / 2, p.ma - 230, 300 + w / 2, p.ma + 230))
    return _circled(p, inner)


@reg(0x2296)
def g_ominus(p):
    w = p.OP * (0.82 if p.bold else 0.9)
    return _circled(p, rect(70, p.ma - w / 2, 530, p.ma + w / 2))


@reg(0x2297)
def g_otimes(p):
    w = p.OP * (0.80 if p.bold else 0.9)
    d = 168
    return _circled(p, U(line(300 - d, p.ma - d, 300 + d, p.ma + d, w), line(300 - d, p.ma + d, 300 + d, p.ma - d, w)))


@reg(0x2298)
def g_oslash_op(p):
    w = p.OP * 0.9
    d = 168
    if p.bold:
        inner = _circled_diagonal(p, (300 - d, p.ma - d), (300 + d, p.ma + d),
                                  [0.78, 1.0, 0.78])
        return _circled(p, inner)
    return _circled(p, line(300 - d, p.ma - d, 300 + d, p.ma + d, w))


@reg(0x2299)
def g_odot(p):
    dot_scale = 0.84 if p.bold else 0.9
    return _circled(p, circle(300, p.ma, p.dot * dot_scale))


@reg(0x229B)
def g_ostar(p):
    return _circled(p, scale(F('*', p), 0.48, 300, p.cap - 170, 300, p.ma, embolden=2))


def _tack_stem(p, x0, y0, x1, y1, join_y, width, narrow=0.07):
    depth = width * narrow / 2
    reach = width * 0.68
    stem = rect(x0, y0, x1, y1)
    cuts = [ellipse(x, y, depth, reach)
            for x in (x0, x1)
            for y in (join_y - width / 2, join_y + width / 2)]
    return D(stem, *cuts)


def _tack_bar(p, x0, x1, y, width, trim_join=False):
    top, bottom = y + width / 2, y - width / 2
    if not trim_join:
        return rect(x0, bottom, x1, top)
    trim, reach = width * 0.10, width * 1.6
    return poly([(x0, top), (x1, top), (x1, bottom),
                 (x0 + reach, bottom), (x0 + reach * 0.55, bottom + trim),
                 (x0, bottom + trim)])


def _force_stem(x0, y0, x1, y1, join_y, width, facing):
    """Ease one inside edge of a force-symbol upright beside its narrow slit."""
    inset = width * 0.10
    inner, outer = width * 0.42, width * 1.10
    if facing == 'right':
        lower = poly([(x0, y0), (x1, y0), (x1, join_y - outer),
                      (x1 - inset, join_y - inner), (x0, join_y - inner)])
        upper = poly([(x0, join_y + inner), (x1 - inset, join_y + inner),
                      (x1, join_y + outer), (x1, y1), (x0, y1)])
    else:
        lower = poly([(x0, y0), (x1, y0), (x1, join_y - inner),
                      (x0 + inset, join_y - inner), (x0, join_y - outer)])
        upper = poly([(x0 + inset, join_y + inner), (x1, join_y + inner),
                      (x1, y1), (x0, y1), (x0, join_y + outer)])
    return U(lower, upper)


def _tack(p, kind, codepoint=None):
    w = p.OP
    h = 230
    if kind == 'up':
        stem = (_tack_stem(p, 300 - w / 2, p.ma - h, 300 + w / 2,
                           p.ma + h, p.ma - h + w / 2, w)
                if codepoint == 0x22A5 and p.bold
                else rect(300 - w / 2, p.ma - h, 300 + w / 2, p.ma + h))
        foot = rect(100, p.ma - h, 500, p.ma - h + w)
        return U(stem, foot)
    if kind == 'down':
        stem = (_tack_stem(p, 300 - w / 2, p.ma - h, 300 + w / 2,
                           p.ma + h, p.ma + h - w / 2, w)
                if codepoint == 0x22A4 and p.bold
                else rect(300 - w / 2, p.ma - h, 300 + w / 2, p.ma + h))
        cap = rect(100, p.ma + h - w, 500, p.ma + h)
        return U(stem, cap)
    if kind == 'right':
        x0, x1 = 110, 110 + w
        stem = (_tack_stem(p, x0, p.ma - h, x1, p.ma + h, p.ma, w)
                if codepoint == 0x22A2 and p.bold else rect(x0, p.ma - h, x1, p.ma + h))
        return U(stem, rect(110, p.ma - w / 2, 500, p.ma + w / 2))
    x0, x1 = 110, 110 + w
    stem = rect(x0, p.ma - h, x1, p.ma + h)
    bar = (_tack_bar(p, 110, 500, p.ma, w, trim_join=True)
           if codepoint == 0x22A3 and p.bold and p.italic
           else rect(110, p.ma - w / 2, 500, p.ma + w / 2))
    return mirror_x(U(stem, bar))


reg(0x22A2)(lambda p: _tack(p, 'right', 0x22A2))
reg(0x22A3)(lambda p: _tack(p, 'left', 0x22A3))
reg(0x22A4)(lambda p: _tack(p, 'down', 0x22A4))
reg(0x22A5)(lambda p: _tack(p, 'up', 0x22A5))
reg(0x27C2)(lambda p: _tack(p, 'up'))


@reg(0x22A8)
def g_models(p):
    w = p.OP
    h = 230
    upper = (_tack_bar(p, 110, 500, p.ma + 76, w, trim_join=True)
             if p.bold else op_bar(p, 110, 500, p.ma + 76))
    return U(rect(110, p.ma - h, 110 + w, p.ma + h), upper,
             op_bar(p, 110, 500, p.ma - 76))


@reg(0x22A9)
def g_forces(p):
    w = p.OP
    h = 230
    left = rect(90, p.ma - h, 90 + w, p.ma + h)
    right = rect(220, p.ma - h, 220 + w, p.ma + h)
    if p.bold:
        left = _force_stem(90, p.ma - h, 90 + w, p.ma + h, p.ma, w, 'right')
        right = _force_stem(220, p.ma - h, 220 + w, p.ma + h, p.ma, w, 'left')
    return U(left, right,
             rect(90, p.ma - w / 2, 510, p.ma + w / 2))


@reg(0x22C4)
def g_diamondop(p):
    w = p.OP * 0.9
    d = 150
    pts = [(300, p.ma + d), (300 + d, p.ma), (300, p.ma - d), (300 - d, p.ma)]
    inset = w * (1.15 if p.bold else 1.4)
    return D(poly(pts), poly([(300, p.ma + d - inset), (300 + d - inset, p.ma), (300, p.ma - d + inset),
                              (300 - d + inset, p.ma)]))


@reg(0x22C6)
def g_starop(p):
    return _star(300, p.ma, 170, 70, lower_inner_scale=0.92 if p.bold else 1.0)


def _star(cx, cy, R, r, n=5, lower_inner_scale=1.0):
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        rr = R if i % 2 == 0 else r
        if i % 2 and math.sin(a) < 0:
            rr *= lower_inner_scale
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    f = empty()
    for i in range(n):
        f = U(f, poly([(cx, cy), pts[2 * i - 1], pts[2 * i], pts[(2 * i + 1) % (2 * n)]]))
    return f


@reg(0x2605)
def g_blackstar(p):
    return _star(300, p.ma + 60, 290, 115)


@reg(0x2606)
def g_whitestar(p):
    # Keep more of the five-point counter in heavy styles; the regular outline
    # retains its established inset.
    w = min(p.OP * 0.8, 50 if p.bold else 60)
    return D(_star(300, p.ma + 60, 290, 115), _star(300, p.ma + 60 - 4, 290 - w * 2.2, 115 - w * 0.9))


@reg(0x22EE)
def g_vellipsis(p):
    r = p.dot * (0.72 if p.bold else 0.85)
    return _dots3(p, [(300, p.ma + 220), (300, p.ma), (300, p.ma - 220)], r)


@reg(0x22EF)
def g_midlineellipsis(p):
    r = p.dot * (0.72 if p.bold and p.italic else 0.85)
    return _dots3(p, [(110, p.ma), (300, p.ma), (490, p.ma)], r)


@reg(0x22F0)
def g_upellipsis(p):
    r = p.dot * (0.72 if p.bold else 0.85)
    return _dots3(p, [(120, p.ma - 200), (300, p.ma), (480, p.ma + 200)], r)


@reg(0x22F1)
def g_downellipsis(p):
    x0, x2 = (90, 510) if p.italic else (120, 480)
    return _dots3(p, [(x0, p.ma + 200), (300, p.ma), (x2, p.ma - 200)])


@reg(0x2220)
def g_angle(p):
    w = p.OP
    return U(rect(90, 0, 510, w), I(line(90 + w / 2, w / 2, 470, 520, w), keep_above(0)))


@reg(0x2221)
def g_measuredangle(p):
    w = p.OP * 0.8
    # the arc between the two arms (the half-plane keeps the side inside the angle)
    arc_y = 50 if p.bold else 0
    arc = I(ring(90, arc_y, 280, 280, w, w, n=2, rot=0), keep_above(0), keep_right(200), halfplane(470, 520, 90, 0))
    return U(field(0x2220, p), arc)


@reg(0x2300)
def g_diameter(p):
    w = p.OP
    r = ring(300, p.ma, 170, 170, w * 0.75, w * 0.75, n=2, rot=0)
    return U(r, diag(120, p.ma - 240, 480, p.ma + 240, w * 0.7))


# brackets
def _ceilfloor(p, top=True, left=True, bold_foot_factor=1.0):
    x0 = 214
    S = p.S * 0.96
    lo, hi = p.desc + 30, p.asc + 40
    f = rect(x0, lo, x0 + S, hi)
    foot_thickness = (p.Hb + 4) * (bold_foot_factor if p.bold else 1.0)
    f = U(f, rect(x0, hi - p.Hb - 4, 452, hi) if top else rect(x0, lo, 452, lo + foot_thickness))
    return f if left else mirror_x(f)


reg(0x2308)(lambda p: _ceilfloor(p, True, True))
reg(0x2309)(lambda p: _ceilfloor(p, True, False))
reg(0x230A)(lambda p: _ceilfloor(p, False, True, bold_foot_factor=0.90))
reg(0x230B)(lambda p: _ceilfloor(p, False, False))


def g_langle(p, bold_vertex_factor=1.0, balance_italic=False):
    w = p.OP * 0.95
    lo, hi = p.desc + 30, p.asc + 40
    mid = (lo + hi) / 2
    upper_x = lower_x = 420
    if balance_italic and p.italic:
        correction = p.tan * (hi - mid)
        upper_x -= correction
        lower_x += correction
    a = line(upper_x, hi, 190, mid, w)
    b = line(190, mid, lower_x, lo, w)
    vertex_r = w * 0.5 * (bold_vertex_factor if p.bold else 1.0)
    return I(U(a, b, circle(190 + w * 0.05, mid, vertex_r)), keep_below(hi), keep_above(lo))


@reg(0x27E8)
def g_langle_sign(p):
    return g_langle(p, bold_vertex_factor=0.88, balance_italic=True)


@reg(0x27E9)
def g_rangle_sign(p):
    return mirror_x(g_langle(p, bold_vertex_factor=0.88, balance_italic=True))


@reg(0x3008)
def g_langle_cjk(p):
    return g_langle(p, bold_vertex_factor=0.88)


@reg(0x3009)
def g_rangle_cjk(p):
    return mirror_x(g_langle(p, bold_vertex_factor=0.88))


@reg(0x2329)
def g_langle_optical(p):
    return g_langle(p, bold_vertex_factor=0.88)


@reg(0x232A)
def g_rangle_optical(p):
    return mirror_x(g_langle(p, bold_vertex_factor=0.88))


@reg(0x27E6)
def g_lwhitebracket(p):
    lo, hi = p.desc + 30, p.asc + 40
    # The paired verticals need a real white slit in heavy styles at text sizes.
    width = min(p.S * 0.72, 58 if p.bold else 85)
    return U(rect(190, lo, 190 + width, hi),
             rect(325, lo, 325 + width, hi),
             rect(190, hi - p.Hb - 4, 452, hi),
             rect(190, lo, 452, lo + p.Hb + 4))


@reg(0x27E7)
def g_rwhitebracket(p):
    return mirror_x(g_lwhitebracket(p))


@reg(0x2016)
def g_norm(p):
    return double_vertical_bar(p)


# ------------------------------------------------------------------ arrows
def arrow(p, x0, y0, x1, y1, head=True, tail=False, w=None, barb=150, spread=38):
    w = p.OP * 0.9 if w is None else w
    head_width = w * (0.72 if p.bold else 1.0)
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s0 = w * 0.4 if tail else 0
    shaft = line(x0 + ux * s0, y0 + uy * s0, x1 - ux * w * 0.4, y1 - uy * w * 0.4, w)
    f = shaft
    for (tx, ty, sx) in ([(x1, y1, 1)] if head else []) + ([(x0, y0, -1)] if tail else []):
        for sgn in (1, -1):
            a = math.atan2(-sx * uy, -sx * ux) + sgn * math.radians(spread)
            bx, by = tx + barb * math.cos(a), ty + barb * math.sin(a)
            f = U(f, line(tx, ty, bx, by, head_width))
        f = U(f, circle(tx, ty, head_width * 0.5))
    return f


def _clipbox(f, p):
    return I(f, keep_right(30), keep_left(570))


reg(0x2190)(lambda p: arrow(p, 540, p.ma, 64, p.ma))
reg(0x2192)(lambda p: arrow(p, 60, p.ma, 536, p.ma))
reg(0x2191)(lambda p: arrow(p, 300, p.desc + 60, 300, p.asc + 20))
reg(0x2193)(lambda p: arrow(p, 300, p.asc + 20, 300, p.desc + 60))
reg(0x2194)(lambda p: arrow(p, 64, p.ma, 536, p.ma, tail=True))
reg(0x2195)(lambda p: arrow(p, 300, p.desc + 60, 300, p.asc + 20, tail=True))
reg(0x2196)(lambda p: arrow(p, 500, p.ma - 230, 100, p.ma + 330))
reg(0x2197)(lambda p: arrow(p, 100, p.ma - 230, 500, p.ma + 330))
reg(0x2198)(lambda p: arrow(p, 100, p.ma + 330, 500, p.ma - 230))
reg(0x2199)(lambda p: arrow(p, 500, p.ma + 330, 100, p.ma - 230))
def _long_arrow_ends(p):
    return (-30, 630) if p.prop else (20, 580)


@reg(0x27F5)
def g_longleftarrow(p):
    left, right = _long_arrow_ends(p)
    return arrow(p, right, p.ma, left, p.ma)


@reg(0x27F6)
def g_longrightarrow(p):
    left, right = _long_arrow_ends(p)
    return arrow(p, left, p.ma, right, p.ma)


@reg(0x27F7)
def g_longbotharrow(p):
    left, right = _long_arrow_ends(p)
    return arrow(p, left, p.ma, right, p.ma, tail=True)


@reg(0x21A6)
def g_mapsto(p):
    w = p.OP * 0.9
    return U(arrow(p, 80, p.ma, 536, p.ma), rect(64, p.ma - 150, 64 + w, p.ma + 150))


@reg(0x27FC)
def g_longmapsto(p):
    left, right = _long_arrow_ends(p)
    w = p.OP * 0.9
    return U(arrow(p, left + w * 0.5, p.ma, right, p.ma),
             rect(left, p.ma - 150, left + w, p.ma + 150))


@reg(0x21B5)
def g_carriagereturn(p):
    w = p.OP * 0.9
    up = rect(500 - w, p.ma - w / 2, 500, p.asc - 60)
    return U(up, arrow(p, 500 - w / 2, p.ma, 70, p.ma))


def dbl_arrow(p, x0, y0, x1, y1, tail=False):
    w = p.OP * 0.8
    g = 105
    head_width = w * (0.8 if p.bold else 1.0)
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    inset = 120
    sx0 = x0 + (ux * inset if tail else 0)
    sy0 = y0 + (uy * inset if tail else 0)
    f = U(line(sx0 + nx * g, sy0 + ny * g, x1 - ux * inset + nx * g, y1 - uy * inset + ny * g, w),
          line(sx0 - nx * g, sy0 - ny * g, x1 - ux * inset - nx * g, y1 - uy * inset - ny * g, w))
    for (tx, ty, s) in [(x1, y1, -1)] + ([(x0, y0, 1)] if tail else []):
        for sgn in (1, -1):
            a = math.atan2(uy * s, ux * s) + sgn * math.radians(48)
            f = U(f, line(tx, ty, tx + 220 * math.cos(a), ty + 220 * math.sin(a), head_width))
        f = U(f, circle(tx, ty, head_width * 0.5))
    return f


reg(0x21D0)(lambda p: dbl_arrow(p, 540, p.ma, 64, p.ma))
reg(0x21D2)(lambda p: dbl_arrow(p, 60, p.ma, 536, p.ma))
reg(0x21D4)(lambda p: dbl_arrow(p, 64, p.ma, 536, p.ma, tail=True))
reg(0x21D1)(lambda p: dbl_arrow(p, 300, p.desc + 60, 300, p.asc + 20))
reg(0x21D3)(lambda p: dbl_arrow(p, 300, p.asc + 20, 300, p.desc + 60))
reg(0x21D5)(lambda p: dbl_arrow(p, 300, p.desc + 60, 300, p.asc + 20, tail=True))
@reg(0x27F8)
def g_longdblleftarrow(p):
    left, right = _long_arrow_ends(p)
    return dbl_arrow(p, right, p.ma, left, p.ma)


@reg(0x27F9)
def g_longdblrightarrow(p):
    left, right = _long_arrow_ends(p)
    return dbl_arrow(p, left, p.ma, right, p.ma)


@reg(0x27FA)
def g_longdblbotharrow(p):
    left, right = _long_arrow_ends(p)
    return dbl_arrow(p, left, p.ma, right, p.ma, tail=True)


@reg(0x21C4)
def g_rightleftarrows(p):
    return U(shift(arrow(p, 60, p.ma, 536, p.ma, barb=120), 0, 110), shift(arrow(p, 540, p.ma, 64, p.ma, barb=120), 0, -110))


@reg(0x21C6)
def g_leftrightarrows(p):
    return U(shift(arrow(p, 540, p.ma, 64, p.ma, barb=120), 0, 110), shift(arrow(p, 60, p.ma, 536, p.ma, barb=120), 0, -110))


@reg(0x21A9)
def g_hookleft(p):
    w = p.OP * 0.9
    hook = stroke([(240, p.ma, 0), (440, p.ma, 0), (520, p.ma + 100, 90), (440, p.ma + 200, 180), (400, p.ma + 200, 180)],
                  Pen(w, w), widths=[w] * 5)
    return U(arrow(p, 260, p.ma, 64, p.ma), hook)


@reg(0x21AA)
def g_hookright(p):
    return mirror_x(g_hookleft(p))
