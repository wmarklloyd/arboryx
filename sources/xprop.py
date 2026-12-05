"""Jaspera — the proportional companion to Jaspera Mono (v2.0).

Same letterforms, same weights, same marks and composition machinery; what changes is everything
the mono design did to fill a fixed 600-unit cell:

* Narrow lowercase (i ı j ȷ l r f t) lose the long cell-filling serifs and the l its tail: they get
  natural head serifs and short centred feet. The italic l keeps a tail, as a short cursive exit.
* Wide lowercase (m w) are drawn at full stroke weight and natural width (mono thins and squeezes
  them).
* Capitals are widened to text proportions with `widen`: a horizontal stretch followed by a
  horizontal erosion that returns every vertical stem to its exact weight, so the drawings stay the
  mono drawings (serifs, joins, contrast) and only the proportions change. M and W are drawn wide
  with full-weight strokes; I and J get short natural serifs.
* Compressed composites become natural: æ œ Æ Œ ĳ Ĳ, Greek capitals with tonos, Ⅱ Ⅲ ‼, and
  % @ & ‰ ™ № ℃ ℉ are widened.
* Spacing is computed (`spacing`), not inherited from the cell: per-side sidebearings by
  depth-limited white area (the HT Letterspacer principle, the same metric center.py uses),
  calibrated on n for lowercase and H for capitals. Accented letters take their base letter's
  spacing, so ä sits exactly like a.
* Kept on the mono cell (tabular): figures, operators, currency, super/subscripts, fractions,
  arrows, box drawing, blocks, shapes — columns of numbers and diagrams still line up.

Glyph drawings are registered in X.PROP (roman) and X.PROP_ITALIC (italic); xcore.field looks
them up before the mono and italic registries when p.prop is set.
"""
import math
import unicodedata as ud

import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d

import engine as E
import glyphs as G
import xfigures
import xcore as X
from xcore import field, shift, mirror_x, resample, scale, bbox
from engine import rect, circle, ellipse, U, I, D, SU, stroke, Pen, keep_above, keep_below, keep_left, keep_right
from glyphs import (foot, bracket, stem_with_flag, n_arch, hook_with_ball, ustem, userifs, beak, diag,
                    HS, ring, dbowl)

F = lambda ch, p: field(ord(ch), p)


def prop(*chars):
    def deco(fn):
        for c in chars:
            X.PROP[ord(c) if isinstance(c, str) else c] = fn
        return fn
    return deco


def prop_italic(*chars):
    def deco(fn):
        for c in chars:
            X.PROP_ITALIC[ord(c) if isinstance(c, str) else c] = fn
        return fn
    return deco


def mono(cp, p):
    """The mono drawing of cp for these parameters (same weight / italic), ignoring PROP overrides."""
    return field(cp, mono_params(p))


_mono_p = {}


def mono_params(p):
    key = (p.bold, p.italic)
    if key not in _mono_p:
        _mono_p[key] = G.P(p.bold, p.italic)
    return _mono_p[key]


# ------------------------------------------------------------------ widening
def widen(f, k, p, stem=None):
    """Stretch horizontally by k about x = 300, then erode horizontally by (k-1)*stem/2 per side so
    vertical stems return to their weight. Horizontal strokes and heights are untouched."""
    if k == 1:
        return f
    stem = p.SC if stem is None else stem
    g = resample(f, k, 1.0, 300, 0, 300, 0)
    e = (k - 1) * stem / 2
    if e >= 0.5:
        g = maximum_filter1d(g, size=int(round(2 * e / E.STEP)) + 1, axis=1)
    return g


# Text proportions for the capitals (mono drawing widths × k). Chosen against the classic
# transitional proportions (round and wide letters O Q C G D H N U wide; E F L P S narrow).
CAP_WIDTH = dict(A=1.25, B=1.17, C=1.23, D=1.25, E=1.12, F=1.10, G=1.25, H=1.36, K=1.21, L=1.10,
                 N=1.32, O=1.34, P=1.14, Q=1.34, R=1.19, S=1.11, T=1.19, U=1.32, V=1.25, X=1.23,
                 Y=1.21, Z=1.14)
GREEK_CAP_WIDTH = {0x0393: 1.02, 0x0394: 1.16, 0x0398: 1.24, 0x039B: 1.16, 0x039E: 1.08, 0x03A0: 1.22,
                   0x03A3: 1.06, 0x03A6: 1.2, 0x03A8: 1.2, 0x03A9: 1.2}
SYMBOL_WIDTH = {ord('@'): 1.2, ord('&'): 1.14, 0x2122: 1.28, 0x2116: 1.26,
                0x2103: 1.2, 0x2109: 1.2}

for _ch, _k in CAP_WIDTH.items():
    prop(_ch)((lambda ch, k: (lambda p: widen(mono(ord(ch), p), k, p)))(_ch, _k))
for _cp, _k in list(GREEK_CAP_WIDTH.items()) + list(SYMBOL_WIDTH.items()):
    prop(_cp)((lambda cp, k: (lambda p: widen(mono(cp, p), k, p)))(_cp, _k))


@prop('T')
def p_T(p, bottom_foot_bracket_factor=1.0):
    """Text T with substantial downturned terminals and gently bracketed joins."""
    if p.bold:
        # drawn at its text width directly: widen() would pare the terminals' flat ends
        half = 230 * 1.128                          # the released Bold T bar is 519 units
        return G.bold_T(p, 300 - half, 300 + half, tip=54, root=146, depth=150, sag=62, foot_ext=80,
                        k=p.k * bottom_foot_bracket_factor)
    sl = 300 - p.SC / 2
    y = p.cap
    terminal_width = 48 if p.bold else 38
    terminal_depth = 145 if p.bold else 150
    bar = rect(70, y - p.Hb, 530, y)
    left = rect(70, y - terminal_depth, 70 + terminal_width, y)
    right = rect(530 - terminal_width, y - terminal_depth, 530, y)
    top = I(SU(SU(bar, left, 20), right, 20), keep_below(y))
    stem = rect(sl, 0, sl + p.SC, y)
    # A shorter, tapered foot balances the cap bar without a heavy slab at
    # the baseline; its bracket joins the stem smoothly in both weights.
    f = G.tapered_foot(p, U(stem, top), sl - 70, sl + p.SC + 70, sl, sl + p.SC)
    return widen(f, CAP_WIDTH['T'], p)


@prop('%')
def p_percent(p):
    return widen(mono(ord('%'), p), 1.22, p, stem=p.SC * 0.44)


@prop(0x2030)
def p_perthousand(p):
    # The small loops lose their walls if widened at the capital stem weight.
    return widen(mono(0x2030, p), 1.3, p, stem=p.OP * 0.5)


# ------------------------------------------------------------------ narrow lowercase
def _flagged_stem(p, c, top, L=62):
    S = p.S
    return stem_with_flag(p, c - S / 2, c + S / 2, 0, top, L, rise=6, drop=30)


@prop('i')
def p_i(p):
    return U(p_dotlessi(p), circle(294, p.xh + 172, p.dot))


@prop(0x0131)
def p_dotlessi(p):
    return _serifed_stem(p, p.xh + 4)


@prop('l')
def p_l(p):
    """Proportional l: the classic serifed l (the mono tail exists to fill the cell)."""
    return _serifed_stem(p, p.asc)


def _serifed_stem(p, top):
    sl, sr = 300 - p.S / 2, 300 + p.S / 2
    return G.tapered_foot(p, _flagged_stem(p, 300, top), sl - 46, sr + 46, sl, sr)


def _j(p, dot=True, subscript=False, hook_factor=1.0):
    S = p.S
    c = 330
    sl, sr = c - S / 2, c + S / 2
    st = stem_with_flag(p, sl, sr, -60, p.xh + 4, 62, rise=6, drop=30)
    wb = p.pen.width(0) + 4
    nodes = [(c, -50, -90), (c - 104, p.desc + wb / 2 - p.o + 6, 180), (c - 178, p.desc + 80, 125)]
    ball_factor = 0.84 if p.bold and subscript else (0.90 if p.bold else 1.0)
    f = U(st, G.hook_with_ball(p, nodes, [S, wb * hook_factor, p.C * hook_factor],
                              R=p.ball * ball_factor * hook_factor,
                              drop=-0.2, dx=16))
    dot_y = p.xh + (188 if p.bold and subscript else 172)
    return U(f, circle(c - 6, dot_y, p.dot)) if dot else f


prop('j')(lambda p: _j(p, True))
prop(0x0237)(lambda p: _j(p, False))


@prop('r')
def p_r(p, return_factor=1.0):
    S = p.S
    sl = 196
    sr = sl + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 58)
    f = U(st, G.r_arm(p, sl, sr, return_factor=return_factor))
    return I(bracket(p, f, foot(p, sl - 50, sr + 62)), keep_above(0))


@prop('f')
def p_f(p):
    S = p.S
    c = 250
    sl, sr = c - S / 2, c + S / 2
    st = rect(sl, 0, sr, p.asc - 160)
    wt = p.pen.width(0) + 4
    nodes = [(c, p.asc - 170, 90), (c + 118, p.asc + p.o - wt / 2, 0), (c + 206, p.asc - 72, -62)]
    hook = hook_with_ball(p, nodes, [S, wt, p.C])
    bar = rect(c - 136, p.xh - p.Hb, c + 150, p.xh)
    return I(bracket(p, SU(U(st, hook), bar, 8), foot(p, sl - 52, sr + 66)), keep_above(0))


@prop('t')
def p_t(p):
    S = p.S
    sl = 196
    sr = sl + S
    c = (sl + sr) / 2
    top = p.xh + 128
    st = I(rect(sl, 220, sr, top), G.halfplane(sr + 4, top, sl - 4, top - 40))
    bar = SU(rect(sl - 90, p.xh - p.Hb, sr + 124, p.xh), st, 8)
    tail = stroke([(c, 230, -90), (c + 118, p.C / 2 - p.o + 4, 0), (c + 196, 76, 54)], p.pen,
                  widths=[S, p.C * 0.9 if p.bold else None, p.C * (0.95 if p.bold else 1.1)])
    return U(bar, tail)


# ------------------------------------------------------------------ wide lowercase
@prop('m')
def p_m(p, counter_width=228):
    """Full-weight m with the n's counters (mono thins the stems to 0.83 and squeezes the arches)."""
    S = p.S
    cw = counter_width                              # the n's counter
    sl = 40
    sr = sl + S
    ml, mr = sr + cw, sr + cw + S
    rl, rr = mr + cw, mr + cw + S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    a1 = n_arch(p, sl, sr, ml, mr)
    a2 = n_arch(p, ml, mr, rl, rr)
    f = U(left, a1, a2, rect(ml, 0, mr, p.xh - 210), rect(rl, 0, rr, p.xh - 210))
    return I(bracket(p, f, foot(p, sl - 50, sr + 46), foot(p, ml - 46, mr + 46),
                     foot(p, rl - 46, rr + 50)), keep_above(0))


@prop_italic('m')
def pi_m(p, tail_rise=None, counter_width=228):
    import xitalic as XI
    S = p.S
    cw = counter_width
    # The bold terminal extends past the old grid edge when drawn at x=40.
    # Draw the whole letter farther left; proportional spacing positions it afterward.
    sl = -140 if p.bold else 40
    sr = sl + S
    ml, mr = sr + cw, sr + cw + S
    rl, rr = mr + cw, mr + cw + S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    f = U(left, n_arch(p, sl, sr, ml, mr), n_arch(p, ml, mr, rl, rr), rect(ml, 0, mr, p.xh - 210),
          rect(rl, XI.exit_start(p, S) - 2, rr, p.xh - 210),
          XI.exit_tail(p, rl, rr, rise=tail_rise))
    return f


def _w(p, top, xl, xr, v1, v2, xa, mid, S, th, serif_k=0.6, H=None):
    bot = -12 if top > p.xh + 50 else -10
    fl, fa = (32, 24) if p.bold else (24, 18)
    d1 = HS.by_left((xl, top), (v1 - fl / 2, bot), S)
    d2 = HS.by_lr((xa - fa / 2, mid), (v1 + fl / 2, bot), th)
    d3 = HS.by_lr((v2 - fl / 2, bot), (xa + fa / 2, mid), S)
    d4 = HS.by_right((xr, top), (v2 + fl / 2, bot), th)
    f = U(I(d1.field(), d2.left_of_right_edge(), keep_below(top)),
          I(d2.field(), d1.right_of_left_edge(), d3.left_of_right_edge(), keep_below(mid)),
          I(d3.field(), d2.right_of_left_edge(), d4.left_of_right_edge(), keep_below(mid)),
          I(d4.field(), d3.right_of_left_edge(), keep_below(top)))
    f = I(f, keep_above(bot))
    return bracket(p, f, foot(p, xl - 40, xl + d1.wh + 30, y=top, top=True),
                   foot(p, xr - d4.wh - 30, xr + 40, y=top, top=True), k=p.k * serif_k)


@prop('w')
def p_w(p):
    """Full-weight w at natural width (mono: 0.8 stems, crowded)."""
    return _w(p, p.xh, -10, 650, 168, 472, 320, p.xh - 30, p.S * 0.97, p.HC * 1.08)


@prop('W')
def p_W(p):
    return _w(p, p.cap, -110, 750, 104, 536, 320, p.cap - 20, p.SC * 0.98, p.HC * 1.12)


@prop('M')
def p_M(p):
    """The mono M (thin left stem, heavy diagonal to a sharp vertex, hairline to a heavy right stem)
    at text width."""
    b = p.bold
    l0 = -40 if b else -34
    l1 = l0 + p.HC * 1.22
    r1 = 640 if b else 634
    r0 = r1 - p.SC * 0.92
    bot, xv = -12, 300
    flat = 32 if b else 24
    d1 = HS.by_left((l0, p.cap), (xv - flat / 2, bot), p.SC * 0.9)
    d2 = HS.by_lr((r0, p.cap), (xv + flat / 2, bot), p.HC * 1.1)
    dd = U(I(d1.field(), d2.left_of_right_edge(), keep_right(l0)),
           I(d2.field(), d1.right_of_left_edge(), keep_left(r1)))
    dd = I(dd, keep_above(bot), keep_below(p.cap))
    f = U(rect(l0, 0, l1, p.cap), rect(r0, 0, r1, p.cap), dd)
    return bracket(p, f, foot(p, l0 - 46, l0 + 24, y=p.cap, top=True),
                   foot(p, r0 - 34, r1 + 44, y=p.cap, top=True),
                   foot(p, l0 - 42, l1 + 40), foot(p, r0 - 38, r1 + 44), k=p.k * 0.75)


@prop('I')
def p_I(p):
    S = p.SC
    sl = 300 - S / 2
    f = bracket(p, ustem(p, sl, sl + S), *userifs(p, sl, sl + S, left=58, right=58))
    return I(f, keep_above(0), keep_below(p.cap))


@prop('J')
def p_J(p):
    S = p.SC
    sl = 300
    sr = sl + S
    c = (sl + sr) / 2
    st = rect(sl, 200, sr, p.cap)
    wb = p.penU.width(0) + 4
    nodes = [(c, 210, -90), (c - 140, -p.o + wb / 2, 180), (c - 236, 120, 120)]
    hook = hook_with_ball(p, nodes, [S, wb, p.C], pen=p.penU,
                          R=p.ball * (0.88 if p.bold else 0.95))
    return bracket(p, U(st, hook), foot(p, sl - 84, sr + 60, y=p.cap, top=True))


# ------------------------------------------------------------------ italic narrow letters
@prop_italic('i')
def pi_i(p):
    import xitalic as XI
    S = p.S
    sl = 300 - S / 2
    sr = sl + S
    st = stem_with_flag(p, sl, sr, XI.exit_start(p, S) - 2, p.xh + 4, 62, rise=6, drop=30)
    return U(st, XI.i_exit_tail(p, sl, sr), circle(300 - 6, p.xh + 172, p.dot))


@prop_italic(0x0131)
def pi_dotlessi(p):
    import xitalic as XI
    S = p.S
    sl = 300 - S / 2
    sr = sl + S
    st = stem_with_flag(p, sl, sr, XI.exit_start(p, S) - 2, p.xh + 4, 62, rise=6, drop=30)
    return U(st, XI.i_exit_tail(p, sl, sr))


@prop_italic('l')
def pi_l(p, turn_factor=1.0):
    """Italic l: a tall stem leaving with the italic exit stroke."""
    import xitalic as XI
    S = p.S
    sl = 300 - S / 2
    sr = sl + S
    st = stem_with_flag(p, sl, sr, XI.exit_start(p, S) - 2, p.asc, 62, rise=6, drop=30)
    return U(st, XI.exit_tail(p, sl, sr, waist=turn_factor))


# ------------------------------------------------------------------ ligature letters at natural width
@prop(0x00E6)
def p_ae(p):
    a = F('a', p)
    al, ar = a_stem(a)
    a = D(a, rect(ar - 4, -60, 900, p.T + p.k * 2))            # the a's foot gives way to the e's bowl
    e = shift(F('e', p), ar - 108, 0)
    e = I(e, keep_right(al + 10))
    return U(a, e)


def a_stem(a):
    """x-extent of the a's stem at mid x-height."""
    from xextra import runs
    return runs(a, 200)[-1]


@prop(0x0153)
def p_oe(p):
    o = F('o', p)
    b = bbox(o)
    e = shift(F('e', p), b[2] - b[0] - p.S * p.rnd + 2, 0)
    return U(o, I(e, keep_right(b[2] - p.S * p.rnd)))


@prop(0x00C6)
def p_AE(p):
    S = p.SC
    xs = 330
    st = rect(xs, 0, xs + S, p.cap)
    dg = diag(-30, 0, xs + 34, p.cap, p.HC * 1.2, ylo=0, yhi=p.cap)
    dg = I(dg, keep_left(xs + S))
    cb = rect(56, 230, xs + 4, 230 + p.Hb)
    top = rect(150, p.cap - p.Hb, 700, p.cap)
    mid = rect(xs, 340, 652, 340 + p.Hb)
    bot = rect(xs, 0, 722, p.Hb + 6)
    f = U(st, dg, cb, top, mid, bot, beak(p, 700, p.cap, 160, 'down', 'right'),
          beak(p, 722, 0, 180, 'up', 'right'),
          G.poly([(652, 340 - 50), (652, 340 + p.Hb + 50), (626, 340 + p.Hb), (626, 340)]))
    return bracket(p, f, foot(p, -76, 54), foot(p, xs - 44, xs + S + 6, y=0), k=p.k * 0.7)


@prop(0x0152)
def p_OE(p):
    S = p.SC
    xs = 424 if p.bold else 404
    o = G.oe_bowl(p, 20, xs, S, S * p.rnd)
    st = rect(xs, 0, xs + S, p.cap)
    top = rect(xs, p.cap - p.Hb, 800, p.cap)
    bot = rect(xs, 0, 812, p.Hb + 6)
    mid = rect(xs, 340, 742, 340 + p.Hb)
    return U(o, st, top, bot, mid, beak(p, 800, p.cap, 160, 'down', 'right'),
             beak(p, 812, 0, 180, 'up', 'right'),
             G.poly([(742, 340 - 50), (742, 340 + p.Hb + 50), (716, 340 + p.Hb), (716, 340)]))


@prop(0x0133)
def p_ij(p):
    i, j = F('i', p), F('j', p)
    if p.bold and p.italic:
        # Separate the italic i hook from the j stem locally at the baseline.
        j = X.shift_lower(j, 24, 200)
    return U(i, shift(j, 250, 0))


@prop(0x0132)
def p_IJ(p):
    i, j = F('I', p), F('J', p)
    if p.bold or p.italic:
        # Open the lower cap contact without moving the proportional pair's top spacing.
        j = X.shift_lower(j, 24, 240)
    return U(i, shift(j, 300, 0))


def ij_anchor_field(cp, p):
    """Unadjusted proportional IJ shape used to preserve current mark anchors."""
    if cp == 0x0132:
        return U(F('I', p), shift(F('J', p), 300, 0))
    return U(F('i', p), shift(F('j', p), 250, 0))
def _prop_roman2(p):
    left = shift(F('I', p), -110, 0)
    right = shift(F('I', p), 110, 0)
    pair = U(left, right)
    if p.bold:
        lb, rb = bbox(left), bbox(right)
        center = (lb[2] + rb[0]) / 2
        slit = U(
            E.I(E.rect(center - 18, 0, center + 18, 120),
                E.keep_above(0), E.keep_below(120)),
            E.I(E.rect(center - 18, p.cap - 120, center + 18, p.cap + 20),
                E.keep_above(p.cap - 120), E.keep_below(p.cap + 20)),
        )
        pair = E.D(pair, slit)
    return pair


prop(0x2161)(_prop_roman2)                                                                  # Ⅱ
def _prop_roman3(p):
    parts = (shift(F('I', p), -220, 0), F('I', p), shift(F('I', p), 220, 0))
    triple = U(*parts)
    if p.bold:
        centers = []
        for left_part, right_part in zip(parts, parts[1:]):
            centers.append((bbox(left_part)[2] + bbox(right_part)[0]) / 2)
        cuts = []
        for center in centers:
            cuts.append(U(
                E.I(E.rect(center - 18, 0, center + 18, 120),
                    E.keep_above(0), E.keep_below(120)),
                E.I(E.rect(center - 18, p.cap - 120, center + 18, p.cap + 20),
                    E.keep_above(p.cap - 120), E.keep_below(p.cap + 20)),
            ))
        triple = E.D(triple, E.U(*cuts))
    return triple


prop(0x2162)(_prop_roman3)                                                                  # Ⅲ
prop(0x203C)(lambda p: U(shift(F('!', p), -(112 if p.bold else 100), 0),
                         shift(F('!', p), 112 if p.bold else 100, 0)))                       # ‼


def _tonos_cap(cp, base, accent_dx=0, accent_dy=0):
    def fn(p):
        f = field(base, p)
        g = shift(f, 140, 0)
        acc = X.mark_field(0x0301, p, True)
        b = bbox(g)
        return U(g, shift(acc, b[0] - 90 - 300 + accent_dx, p.cap - 20 + accent_dy))
    prop(cp)(fn)


_tonos_cap(0x0386, 0x0391, -30)
_tonos_cap(0x0388, 0x0395, -50)
_tonos_cap(0x0389, 0x0397, -50)
_tonos_cap(0x038A, 0x0399, accent_dy=50)
_tonos_cap(0x038E, 0x03A5, -50)
for _cp, _b in ((0x038C, 0x039F), (0x038F, 0x03A9)):
    _tonos_cap(_cp, _b)


@prop('0')
def p_zero(p, counter_factor=1.0):
    """Text zero: the plain oval. The slashed zero is a code device; it stays available as the
    alternate zero.slash (OpenType 'zero')."""
    if xfigures.active(p):
        return xfigures.field(xfigures.zero(counter_factor))
    S = p.SC * (0.94 if p.bold else 1.0)
    rx, ry, cy = 210, p.cap / 2 + p.o, p.cap / 2
    outer = ellipse(300, cy, rx, ry, 2.1)
    inner_n = 2.0 if p.italic else 2.1
    side_thickness = S * (0.92 if p.bold else 1.0)
    if counter_factor == 1.0:
        inner_rx, inner_ry = rx - side_thickness, ry - (p.C + 4)
    else:
        inner_rx = rx - side_thickness / counter_factor
        inner_ry = ry - (p.C + 4) / counter_factor
    inner = ellipse(300, cy, inner_rx, inner_ry, inner_n, 0)
    return D(outer, inner)


# ------------------------------------------------------------------ f-ligatures
# Unencoded glyphs, built from the spaced letters (so they set exactly like the letters they replace)
# and substituted by 'liga'. fi: the f's ball takes the place of the i's dot; fl: the f's hook arches
# over into the l's stem; ff: one continuous crossbar.
LIGATURES = {'f_i': 'fi', 'f_l': 'fl', 'f_f': 'ff', 'f_f_i': 'ffi', 'f_f_l': 'ffl'}
LIG_ORIGIN = 280            # ligatures are drawn this far left and traced shifted back


def _stem_at(f, y):
    from xextra import runs
    return runs(f, y)


def _join_bars(p, g, x0, x1):
    """Crossbar at x-height from x0 to x1 (joins the bars of neighbouring f's)."""
    return U(g, rect(x0, p.xh - p.Hb, x1, p.xh))


def ligature(name, p):
    """(upright field in the frame of the first letter's cell after spacing, advance)."""
    letters = LIGATURES[name]
    fs = []
    x = -LIG_ORIGIN                                         # drawn left of the usual cell: room on the grid
    roman = not p.italic
    for ch in letters:
        cp = 0x0131 if (ch == 'i' and roman) else ord(ch)    # roman: the f's ball replaces the i's dot
        dx, adv = spacing(cp, p)
        # Ligature-only optical correction: Bold Italic descender balls read heavy in the compact
        # multi-letter forms. Keep standalone f and its other dependents unchanged.
        f = (X.ITALIC[ord('f')](p, bottom_ball_factor=0.82)
             if ch == 'f' and p.prop and p.bold and p.italic else field(cp, p))
        fs.append(shift(f, x + dx, 0))
        x += adv
    extra = []
    for k in range(len(letters) - 1):
        a, b = letters[k], letters[k + 1]
        if a == 'f' and b == 'f':                            # one continuous crossbar
            b1, b2 = bbox(_bar_band(fs[k], p)), bbox(_bar_band(fs[k + 1], p))
            extra.append(rect(b1[2] - 20, p.xh - p.Hb, b2[0] + 20, p.xh))
        if a == 'f' and b == 'i' and roman:
            # the f's terminal reaches out over the dotless i and stands in for its dot
            fc, ic = _stem_center(fs[k], p), _stem_center_low(fs[k + 1], p)
            S = p.S
            cut = p.asc - 200
            fs[k] = I(fs[k], U(keep_below(cut), keep_left(fc + S / 2 + 1)))
            wt = p.pen.width(0) + 4
            nodes = [(fc, cut - 20, 90), (fc + (ic - fc) * 0.52, p.asc + p.o - wt / 2, 0),
                     (ic + 16, p.asc - (48 if p.bold else 62), -52)]
            extra.append(hook_with_ball(p, nodes, [S, wt, p.C]))
        if a == 'f' and b == 'l' and roman:
            # the f's hook carries on over the top and down into the l's stem: cut the f's hook
            # (everything above `cut` right of its stem) and the l's head, draw the arch
            fc, lc = _stem_center(fs[k], p), _stem_center(fs[k + 1], p)
            S = p.S
            cut = p.asc - 200
            fs[k] = I(fs[k], U(keep_below(cut), keep_left(fc + S / 2 + 1)))
            fs[k + 1] = I(fs[k + 1], keep_below(cut + 10))
            wt = p.pen.width(0) + 4
            top = fc + (lc - fc) * 0.42
            extra.append(stroke([(fc, cut - 20, 90), (top, p.asc + p.o - wt / 2, 0), (lc, cut - 20, -90)],
                                p.pen, widths=[S, wt, S]))
    return U(*fs, *extra), x + LIG_ORIGIN


def _bar_band(f, p):
    return I(f, keep_above(p.xh - p.Hb - 2), keep_below(p.xh + 2))


def _stem_center_low(f, p):
    r = _stem_at(f, p.xh / 2)
    a, b = max(r, key=lambda q: q[1] - q[0])
    return (a + b) / 2


def _stem_center(f, p):
    r = _stem_at(f, p.asc - 230)
    a, b = r[0] if len(r) == 1 else max(r, key=lambda q: q[1] - q[0])
    return (a + b) / 2


@prop(0x2012, 0x2013)
def p_endash(p):
    w = p.OP * 0.9
    return rect(40, p.ma - 10 - w / 2, 540, p.ma - 10 + w / 2)            # half an em


@prop(0x2014, 0x2015)
def p_emdash(p):
    w = p.OP * 0.9
    return rect(-180, p.ma - 10 - w / 2, 780, p.ma - 10 + w / 2)          # a full em


@prop(0x2026)
def p_ellipsis(p):
    r = p.dot * (0.74 if p.bold and p.italic else 0.82)
    return U(circle(60, r - 2, r), circle(300, r - 2, r), circle(540, r - 2, r))


# ------------------------------------------------------------------ spacing
# Tabular glyphs. Figures, operators, currency, scripts and fractions share TAB_ADV (columns of
# numbers align; narrower than the mono cell so figures sit in text without gaps); box drawing,
# blocks, shapes and arrows keep the 600 cell they are drawn to tile.
TABULAR_RANGES = [(0x30, 0x3A), (0x2070, 0x20A0), (0x20A0, 0x20C0), (0x2150, 0x2190), (0x2200, 0x2300)]
CELL_RANGES = [(0x2190, 0x2200), (0x2300, 0x2400), (0x2500, 0x2800), (0x27C0, 0x2800), (0x2900, 0x2980)]
TABULAR = set(map(ord, '+<=>±×÷¬$¢£¥¤')) | {0x00B2, 0x00B3, 0x00B9, 0x00BC, 0x00BD, 0x00BE, 0x2012, 0x2212}
TAB_ADV = 560
FIXED_ADV = 600

# reference sidebearings, measured from the outermost ink (serif tips), per weight
REF = {False: dict(lc=34, uc=48), True: dict(lc=30, uc=44)}
DEPTH = dict(lc=78, uc=105, sym=78)

# per-glyph corrections to the computed sidebearings (left, right), units; positive = looser
ADJUST = {
    'f': (0, -36), 'r': (0, -24), 't': (0, -10), 'j': (-28, 0), 'y': (-6, -6), 'v': (-6, -6), 'w': (-6, -6),
    'T': (-10, -10), 'V': (-10, -10), 'W': (-10, -10), 'Y': (-10, -10), 'A': (-10, -10), 'L': (0, -20),
    'P': (0, -12), 'F': (0, -16), 'J': (-24, 0),
    '.': (6, 6), ',': (6, 6), ':': (6, 6), ';': (6, 6), '-': (6, 6),
    '–': (-14, -14), '—': (-20, -20),
}

# Preserve the reviewed advance and left sidebearing for the target-local mu
# bowl change in proportional Bold. Its optical side-area estimate shifts by
# one unit on each side; the intended edit is contour weight, not spacing.
STYLE_ADJUST = {
    (0x03BC, True, False): (-1, -1),
    (0x00B5, True, False): (-1, -1),
}


def is_tabular(cp):
    # Unicode letter-number forms include the Roman numeral symbols. They are
    # word-like letterforms in proportional text, not column figures: keeping
    # their wide M/m-derived outlines in TAB_ADV=560 creates massive ink overlap.
    # Fractions and superscript/subscript numeric symbols remain tabular.
    if ud.category(chr(cp)) == 'Nl':
        return False
    return cp in TABULAR or any(a <= cp < b for a, b in TABULAR_RANGES)


def is_cell(cp):
    return any(a <= cp < b for a, b in CELL_RANGES)


def kind(cp):
    ch = chr(cp)
    cat = ud.category(ch)
    if cp in X.KIND_OVERRIDE:
        return 'lc' if X.KIND_OVERRIDE[cp] in ('lc', 'asc') else 'uc'
    if cat in ('Lu', 'Lt'):
        return 'uc'
    if cat.startswith('L'):
        return 'lc'
    return 'sym'


def _profiles(f, k, p, step=4):
    ink = f < 0
    cols = np.where(ink.any(0))[0]
    if len(cols) == 0:
        return None
    xs = E.X0 + np.arange(f.shape[1]) * E.STEP
    ys = E.Y0 + np.arange(f.shape[0]) * E.STEP
    xmin, xmax = xs[cols[0]], xs[cols[-1]]
    if k == 'lc':
        y0, y1 = 0, p.xh
    elif k == 'uc':
        y0, y1 = 0, p.cap
    else:
        rows = np.where(ink.any(1))[0]
        y0, y1 = ys[rows[0]], ys[rows[-1]]
    r0, r1 = int((y0 - E.Y0) / E.STEP), int((y1 - E.Y0) / E.STEP)
    sub = ink[r0:r1 + 1:max(1, round(step / E.STEP))]
    has = sub.any(1)
    first = np.where(has, sub.argmax(1), 0)
    last = np.where(has, sub.shape[1] - 1 - sub[:, ::-1].argmax(1), 0)
    return xmin, xmax, has, xs[first], xs[last]


def sidebearings(f, k, p, cp=None):
    """(lsb, rsb) from outermost ink, by depth-limited white area per side."""
    pr = _profiles(f, k, p)
    if pr is None:
        return None
    xmin, xmax, has, xl, xr = pr
    Dp = DEPTH[k]
    dl = np.where(has, np.minimum(xl - xmin, Dp), Dp).mean()
    dr = np.where(has, np.minimum(xmax - xr, Dp), Dp).mean()
    target = _target(k, p)
    lsb, rsb = target - dl, target - dr
    if cp is not None and chr(cp) in ADJUST:
        a, b = ADJUST[chr(cp)]
        lsb, rsb = lsb + a, rsb + b
    if cp is not None:
        a, b = STYLE_ADJUST.get((cp, p.bold, p.italic), (0, 0))
        lsb, rsb = lsb + a, rsb + b
    return lsb, rsb


_targets = {}


def _target(k, p):
    """Target (sidebearing + mean depth) per side, calibrated so that n (lowercase and symbols) and
    H (capitals) get the reference sidebearings."""
    key = (k, p.bold, p.italic)
    if key not in _targets:
        kk = 'uc' if k == 'uc' else 'lc'
        ref = 'H' if kk == 'uc' else 'n'
        f = field(ord(ref), p)
        xmin, xmax, has, xl, xr = _profiles(f, kk, p)
        Dp = DEPTH[kk]
        dl = np.where(has, np.minimum(xl - xmin, Dp), Dp).mean()
        _targets[key] = REF[p.bold][kk] + dl
    return _targets[key]


def _base(cp):
    import xcompose as C
    if cp in C.SPECIAL:
        return C.SPECIAL[cp]['parts'][0]
    d = ud.normalize('NFD', chr(cp))
    if len(d) > 1 and C.supported(ord(d[0])):
        return ord(d[0])
    return cp


_sp_cache = {}


def spacing(cp, p, f=None):
    """(dx, advance): shift that puts the glyph's ink at its left sidebearing, and its advance.
    Accented letters take their base letter's values; tabular glyphs keep the mono cell."""
    import xcompose as C
    key = (cp, p.bold, p.italic)
    if key in _sp_cache:
        return _sp_cache[key]
    if cp in (0x27F5, 0x27F6, 0x27F7, 0x27F8, 0x27F9, 0x27FA, 0x27FC):
        res = (100.0, 800)
    elif is_cell(cp):
        res = (0.0, FIXED_ADV)
    elif is_tabular(cp):
        res = (float(TAB_ADV / 2 - 300), TAB_ADV)              # centred in the tabular width
    else:
        base = _base(cp)
        if base != cp:
            res = spacing(base, p)
        else:
            f = C.get(cp, p) if f is None else f
            # Roman numeral symbols are built from letterforms and shear in the
            # italic faces. Measure their bearings after that shear; sizing the
            # advance from the upright field lets the top lean collide with the
            # next numeral even though the glyph has a natural text advance.
            if ud.category(chr(cp)) == 'Nl' and p.italic:
                import xitalic as XI
                y0 = XI.slant_line(cp, p, f)
                f = X.shear(f, p.tan, y0)
            b = bbox(f)
            if b is None:
                res = (0.0, FIXED_ADV)
            else:
                sb = sidebearings(f, kind(cp), p, cp)
                lsb, rsb = sb
                dx = lsb - b[0]
                adv = lsb + (b[2] - b[0]) + rsb
                # These compact modifier letters keep their established cell fit
                # when a local Bold contour is narrowed for clearance.
                if cp == 0x0061 and p.bold and p.italic:
                    # Preserve direct-a advance; accents use the unchanged base field and spacing.
                    base_field = C.get(cp, p)
                    base_lsb, base_rsb = sidebearings(base_field, kind(cp), p, cp)
                    base_box = bbox(base_field)
                    adv = base_lsb + (base_box[2] - base_box[0]) + base_rsb
                elif cp == 0x0059:
                    # Preserve the accepted Y-family spacing after fork adjustments.
                    adv = {(False, False): 551, (True, False): 555,
                           (False, True): 551, (True, True): 557}[(p.bold, p.italic)]
                elif cp == 0x03A5:
                    # Preserve reviewed Upsilon-family spacing after the shared Y fork change.
                    adv = {(False, False): 571, (True, False): 575,
                           (False, True): 571, (True, True): 577}[(p.bold, p.italic)]
                elif cp in (0x01B3, 0x028F, 0x03A0):
                    # Preserve accepted fits after shared Y-fork and Pi corrections.
                    widths = {0x01B3: (611, 625, 613, 627),
                              0x028F: (458, 477, 465, 488),
                              0x03A0: (716, 698, 715, 697)}
                    adv = widths[cp][int(p.bold) + 2 * int(p.italic)]
                elif cp in (0x02B2, 0x029D, 0x02B0, 0x0249):
                    # Preserve reviewed modifier and stroked-j widths after outline changes.
                    widths = {0x02B2: (225, 233, 235, 242),
                              0x029D: (309, 338, 316, 349),
                              0x02B0: (361, 348, 384, 401),
                              0x0249: (335, 360, 344, 372)}
                    adv = widths[cp][int(p.bold) + 2 * int(p.italic)]
                elif cp == 0x00F0 and p.bold and p.italic:
                    # Preserve the accepted eth fit after the Bold Italic outline revision.
                    adv = 509
                elif cp == 0x01AD and p.bold:
                    # Preserve the reviewed hooked-t advance after its contour changes.
                    adv = 452 if p.italic else 440
                elif cp == 0x03B7 and p.bold and p.italic:
                    # The reviewed eta shoulder shortens the right bound by 2 units.
                    # Retain its established Bold Italic advance and sidebearing.
                    adv = 541
                elif cp == 0x03C6 and p.bold and p.italic:
                    # Preserve the reviewed phi advance/sidebearing after the local tip opening.
                    # This is the upright sidebearing; the italic shear yields final LSB 35.
                    desired_lsb = 44
                    dx += desired_lsb - lsb
                    lsb = desired_lsb
                    adv = 498
                elif cp == 0x018E:
                    # Leveling the reversed-E stem pads is internal to the glyph; preserve its
                    # established proportional width in every style.
                    adv = 572 if p.bold else 586
                elif cp == 0xA789 and p.bold and p.italic:
                    adv = 213
                elif cp == 0x2C7C:
                    # Preserve the reviewed subscript-j cell fit after the local Bold hook change.
                    adv = {(False, False): 193, (True, False): 199,
                           (False, True): 202, (True, True): 209}[(p.bold, p.italic)]
                elif cp == 0xA78C and p.bold:
                    adv = 122 if p.italic else 113
                elif cp == 0x2C63 and p.bold:
                    adv = 592
                elif cp == 0x2C6F and p.bold:
                    desired_lsb = 69 if p.italic else 8
                    dx += desired_lsb - lsb
                    lsb = desired_lsb
                    adv = 643 if p.italic else 640
                elif cp == 0xA7B5 and p.bold and p.italic:
                    adv = 500
                elif cp == 0xA7C7 and p.bold:
                    adv = 655
                elif cp == 0xA7B2 and p.bold:
                    desired_lsb = -92 if p.italic else -6
                    dx += desired_lsb - lsb
                    lsb = desired_lsb
                    adv = 369 if p.italic else 367
                elif cp == 0xA7CB and p.bold:
                    desired_lsb = 63 if p.italic else 5
                    dx += desired_lsb - lsb
                    lsb = desired_lsb
                    adv = 552 if p.italic else 550
                elif cp == 0x0132 and p.bold and p.italic:
                    # The lower-J relief is internal to the pair; keep its reviewed advance.
                    adv = 712
                elif cp == 0x0132 and p.bold:
                    adv = 705
                elif cp == 0x0132 and p.italic:
                    adv = 650
                elif cp == 0x0133 and p.bold and p.italic:
                    adv = 575
                res = (float(round(dx)), int(round(max(adv, 80))))
    _sp_cache[key] = res
    return res


def final(cp, p, up=None):
    """Proportional counterpart of xitalic.final: (field, slant line, dx, advance). The glyph is
    positioned by its sidebearings, then slanted (italics) about its slant line."""
    import xcompose as C
    import xitalic as XI
    up = C.get(cp, p) if up is None else up
    dx, adv = spacing(cp, p, up)
    g = up
    y0 = 0.0
    if p.italic and not XI.is_upright(cp):
        y0 = XI.slant_line(cp, p, up)
        g = X.shear(g, p.tan, y0)                # a shear does not depend on x: shifting after is the same
    if cp in (0x20A6, 0x20A9, 0x20AC):
        # These tabular currency signs contain a capital letter. Fit their cell
        # drawings after italic shear so the lean cannot collide with the next
        # 560-unit column. Restore lost stem weight as xnarrow does for Mono.
        b = bbox(g)
        if b is not None:
            # The subsequent erosion restores stem weight and slightly expands
            # the ink; start narrower so the final sidebearings remain open.
            max_ink = TAB_ADV - 80
            width = b[2] - b[0]
            if width > max_ink:
                a = max_ink / width
                dc = (b[0] + b[2]) / 2
                g = resample(g, a, 1.0, dc, 0, dc, 0)
                stem = p.SC
                e = int(round((1 - a) * stem / 2))
                if e >= 1:
                    g = minimum_filter1d(g, size=2 * int(round(e / E.STEP)) + 1, axis=1)
            b = bbox(g)
            dx = TAB_ADV / 2 - (b[0] + b[2]) / 2
        return g, y0, float(dx), TAB_ADV
    if cp in ({0x00BC, 0x00BD, 0x00BE, 0x2189} | set(range(0x2150, 0x2160))):
        # Fractions are tabular in this family. Some constructed numerator /
        # denominator combinations exceed their cell in heavier styles. Keep
        # already-fitting designs untouched; fit only true cell overflow, then
        # restore the lost horizontal stroke weight as in the currency fit.
        b = bbox(g)
        if b is not None:
            placed_left, placed_right = b[0] + dx, b[2] + dx
            if placed_left < 0 or placed_right > TAB_ADV:
                max_ink = TAB_ADV - 60
                width = b[2] - b[0]
                if width > max_ink:
                    a = max_ink / width
                    dc = (b[0] + b[2]) / 2
                    g = resample(g, a, 1.0, dc, 0, dc, 0)
                    e = int(round((1 - a) * p.SC / 2))
                    if e >= E.STEP:
                        g = minimum_filter1d(g, size=2 * int(round(e / E.STEP)) + 1, axis=1)
                b = bbox(g)
                dx = TAB_ADV / 2 - (b[0] + b[2]) / 2
        return g, y0, float(dx), TAB_ADV
    if cp == 0x2C6F and p.bold and p.italic:
        # Preserve the original italic sidebearing after the turned A's local apex spread and shear.
        b = bbox(g)
        if b is not None:
            dx += 69 - (b[0] + dx)
    # the offset dx is applied to the traced outline (buildx), not to the field: shifting a wide glyph
    # on the grid could wrap it round the grid's edge
    return g, y0, dx, adv
