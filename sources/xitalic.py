"""Italic and Bold Italic (v1.4).

How the italics are made
------------------------
* Every glyph is *designed upright*: the cursive lowercase below are upright drawings, and every
  other glyph is the roman drawing. Accents, bars, hooks and derived letters are composed upright
  from those, exactly as in the romans, so a derived letter (đ ħ ɓ ɗ ƙ ǟ ...) is always built on the
  cursive base, not on a slanted roman.
* `final()` then slants the finished glyph by `p.slant` degrees (a shear: horizontal stroke
  weights are kept exactly) about a line chosen per glyph -- the middle of the x-height for
  lowercase, of the cap height for capitals and figures, of the glyph itself for symbols -- so the
  body stays centred in the cell.
* The slanted glyph is then re-centred: it is moved so that its depth-limited side-area balance
  (center.py) equals the roman glyph's, so the italic keeps the roman's optical placement,
  including the deliberate exceptions (r not pushed right, operators geometric, ...). Accented
  letters take their base letter's shift, so ä sits exactly where a does.
* Glyphs that must tile or align with upright text stay upright: box drawing, blocks, geometric
  shapes, arrows, technical symbols.
* GPOS: anchors are measured on the upright glyph and carried through the same shear and shift;
  every mark is slanted about its own attachment height. A typed e + combining acute therefore
  lands where the precomposed é does.

Cursive lowercase
-----------------
Redrawn: a (single-storey) b d f (descending) g (single-storey) h i ı k m n p q r u.
Entry strokes are the roman head serifs (the family's signature wedge); baseline serifs become
exit strokes on a d h i k m n u, and disappear on p q r and the left stems of h m n. Stems sit on
the roman positions, a few units in where an exit stroke needs room in the 600 cell, so the letters
derived from them in xlatin / xextra / xafrican keep working. c e o s t v w x y z j l keep their
roman drawings: they are already cursive in structure, and their slanted forms are the italic.
"""
import math
import unicodedata as ud

import numpy as np
from scipy.ndimage import gaussian_filter  # noqa: F401  (kept for experiments with mass centring)

import engine as E
import glyphs as G
import xcore as X
from xcore import field, shear, shift, mirror_x, bbox
from engine import rect, circle, line, U, I, D, SU, stroke, Pen, keep_above, keep_below, keep_left, keep_right
from glyphs import foot, bracket, stem_with_flag, bowl_right, n_arch, hook_with_ball, diag, halfplane

UPRIGHT = [(0x2190, 0x2200), (0x2300, 0x2400), (0x2500, 0x2600), (0x27F0, 0x2800), (0x2900, 0x2980)]


def ital(*chars):
    def deco(fn):
        for c in chars:
            X.ITALIC[ord(c) if isinstance(c, str) else c] = fn
        return fn
    return deco


# ------------------------------------------------------------------ cursive vocabulary
EXIT_TOP = 70        # height of the level cut that ends every exit stroke


close_slivers = G.close_slivers       # shared with the romans (glyphs.py)


def exit_start(p, S, pen=None):
    """Height at which a stem of width S starts turning into its exit stroke."""
    pen = p.pen if pen is None else pen
    return max(160, pen.width(0) + 2 + S * 0.55 * 1.3 + 30)


def exit_tail(p, sl, sr, y_from=160, reach=118, pen=None, inner=0.55, waist=1.0, rise=None):
    """Exit stroke: the stem turns into a short rising flick to the right at the baseline."""
    pen = p.pen if pen is None else pen
    c = (sl + sr) / 2
    wt = (pen.width(0) + 2) * waist
    # The inside of the turn is a real round counter, its radius tied to the stem width (about
    # half a stem, as in good book italics): too small a radius closes the crotch into a slit.
    S = sr - sl
    rin = S * inner
    xb = sr + rin                                   # lowest point of the turn
    y_from = max(y_from, exit_start(p, S, pen))     # where the stem starts to turn
    # a level cut makes a clean terminal (a cap square to the rising stroke reads as a notch); it sits
    # clear above the inside of the turn, whose height grows with the stroke (Bold)
    top = max(EXIT_TOP, wt + 26)
    # heavier strokes rise more gently into the terminal (a steep rise kinks the outer contour)
    rise_dx, rise_a = rise or ((84, 40) if p.bold else (64, 52))
    nodes = [(c, y_from, -90), (xb, -p.o + wt / 2, 0), (xb + rise_dx, top + 22, rise_a)]
    f = stroke(nodes, pen, widths=[sr - sl, wt, p.C])
    return G.close_ink(I(f, U(keep_below(top), keep_left(xb))), max(4, int(S * 0.15)))


def i_exit_tail(p, sl, sr, waist_factor=1.0, inner_factor=1.0):
    """The i's Bold italic exit: a more open inner turn and a softer rising terminal."""
    return exit_tail(p, sl, sr, reach=124,
                     inner=(0.61 * inner_factor) if p.bold else 0.55,
                     waist=(0.92 if p.bold else 1.0) * waist_factor,
                     rise=(84, 36) if p.bold else None)


def _left_bowl(p, rl, rr, xl=90):
    """Bowl attached to the left of a right-hand stem (a d g q), reaching x = xl."""
    return mirror_x(bowl_right(p, 600 - rr, 600 - rl, 600 - xl, 0, p.xh))


# ------------------------------------------------------------------ letters
@ital('n')
def i_n(p, shoulder_factor=1.0, exit_waist_factor=1.0, top_weight_factor=None):
    if top_weight_factor is None:
        top_weight_factor = 0.85 if p.bold else 1.0
    S = p.S
    sl, sr = 104, 104 + S
    rr = 472
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    arch = n_arch(p, sl, sr, rl, rr, shoulder=220 * shoulder_factor, top_weight_factor=top_weight_factor)
    right = rect(rl, exit_start(p, S) - 2, rr, p.xh - 210)
    return U(left, arch, right, exit_tail(p, rl, rr, waist=exit_waist_factor))


@ital(0x014B)
def i_eng(p):
    """ŋ on the italic n: no foot on the left stem, the right stem drops into the descender hook."""
    S = p.S
    sl, sr = 104, 104 + S
    rr = 472
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    arch = n_arch(p, sl, sr, rl, rr)
    right = rect(rl, -40, rr, p.xh - 210)
    c = (rl + rr) / 2
    wb = p.pen.width(0) + 4
    lower_open = 28 if p.bold else 0
    hook = hook_with_ball(p, [(c, -30, -90), (c - 130 + lower_open, p.desc + wb / 2 - p.o + 6, 180), (c - (168 if p.bold else 196) + lower_open, p.desc + 80, 125)],
                          [S, wb, p.C], drop=-0.2, dx=16)
    return U(left, arch, right, hook)


@ital('h')
def i_h(p, shoulder_factor=1.0):
    S = p.S
    sl, sr = 104, 104 + S
    rr = 472
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.asc, 54)
    arch = n_arch(p, sl, sr, rl, rr, shoulder=(238 if p.bold else 220) * shoulder_factor, tens=1.12)
    right = rect(rl, exit_start(p, S) - 2, rr, p.xh - 210)
    tail = exit_tail(p, rl, rr, y_from=exit_start(p, S) + 12)
    return U(left, arch, right, tail)


@ital('m')
def i_m(p, channel_factor=1.0):
    S = p.S * (0.73 if p.bold else 0.83) * channel_factor
    sl, sr = 58, 58 + S
    rr = 492
    rl = rr - S
    mc = (sr + rl) / 2 - 4
    ml, mr = mc - S / 2, mc + S / 2
    pen = Pen(S, p.C * 0.86, angle=10, power=1.5)
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 32)
    kw = dict(spring=150, shoulder=172, tens=1.16, spring_dir=70, pen=pen, wjoin=p.C * 0.55)
    a1 = n_arch(p, sl, sr, ml, mr, top_x=(sl + mr) / 2 + 14, **kw)
    a2 = n_arch(p, ml, mr, rl, rr, top_x=(ml + rr) / 2 + 14, **kw)
    mid = rect(ml, 0, mr, p.xh - 165)
    right = rect(rl, exit_start(p, S, pen) - 2, rr, p.xh - 165)
    tail = exit_tail(p, rl, rr, reach=100, pen=pen)
    return U(left, a1, a2, mid, right, tail)


@ital('u')
def i_u(p, bowl_end_factor=0.62):
    S = p.S
    sl, sr = 100, 100 + S
    rr = 472
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 226, p.xh + 4, 54)
    right = stem_with_flag(p, rl, rr, exit_start(p, S) - 2, p.xh + 4, 54)
    tail = exit_tail(p, rl, rr, inner=0.63, waist=0.92, rise=(84, 36)) if p.bold else exit_tail(p, rl, rr)
    return U(left, right, G.u_bowl(p, sl, sr, rl, rr,
                                   end_factor=bowl_end_factor), tail)


def _i_stem(p, dot, exit_waist_factor=1.0, exit_inner_factor=1.0):
    S = p.S
    sl = 300 - S / 2 - 18
    sr = sl + S
    st = stem_with_flag(p, sl, sr, exit_start(p, S) - 2, p.xh + 4, 104, rise=6, drop=30)
    f = U(st, i_exit_tail(p, sl, sr, exit_waist_factor,
                          inner_factor=exit_inner_factor))
    if dot:
        f = U(f, circle((sl + sr) / 2 - 6, p.xh + 172, p.dot))
    return f


ital('i')(lambda p: _i_stem(p, True))
ital(0x0131)(lambda p: _i_stem(
    p, False, exit_waist_factor=0.88 if p.bold else 1.0,
    exit_inner_factor=1.08 if p.bold else 1.0))


@ital('a')
def i_a(p, circled_terminal_shorten=0, exit_waist_factor=1.0, exit_inner_factor=1.0):
    S = p.S
    rr = 474
    rl = rr - S
    stem = rect(rl, exit_start(p, S) - 2, rr, p.xh + 4)
    bowl = _left_bowl(p, rl, rr, 92)
    rise = None
    if circled_terminal_shorten:
        default_dx, default_angle = (84, 40) if p.bold else (64, 52)
        rise = (default_dx - circled_terminal_shorten, default_angle)
    return U(stem, bowl, exit_tail(p, rl, rr, inner=0.55 * exit_inner_factor,
                                   waist=exit_waist_factor, rise=rise))


@ital('d')
def i_d(p):
    S = p.S
    rr = 474
    rl = rr - S
    stem = stem_with_flag(p, rl, rr, exit_start(p, S) - 2, p.asc, 54)
    bowl = _left_bowl(p, rl, rr, 92)
    return U(stem, bowl, exit_tail(p, rl, rr))


@ital(0x0256)
def i_dtail(p):
    """ɖ: the cursive d's stem runs straight down (no exit stroke) into the retroflex tail. The roman
    recipe cuts away the foot first, which on the footless italic would eat the bowl."""
    from xafrican import tail_right
    S = p.S
    rr = 474 - 36
    rl = rr - S
    f = U(stem_with_flag(p, rl, rr, 40, p.asc, 54), shift(_left_bowl(p, rl + 36, rr + 36, 92), -36, 0))
    return tail_right(p, f, rl, rr, dr=46, dend=110, cut=-60)


@ital('q')
def i_q(p):
    S = p.S
    rr = 498
    rl = rr - S
    st = I(rect(rl, p.desc, rr, p.xh + 6), halfplane(rr + 30, p.xh - 30, rl - 10, p.xh + 10))
    f = U(st, _left_bowl(p, rl, rr, 96))
    return bracket(p, f, foot(p, rl - 64, rr + 52, y=p.desc))


@ital('b')
def i_b(p, corner_close=0.24):
    S = p.S
    sl, sr = 100, 100 + S
    xr = 512
    st = stem_with_flag(p, sl, sr, 0, p.asc, 48)
    # below the middle of the bowl the stem follows the bowl's outer curve: the cursive b turns
    # round into its bowl instead of standing on the roman spur
    outer = G.ellipse((sl + xr) / 2, p.xh / 2, (xr - sl) / 2, p.xh / 2 + p.o, 2.15)
    st = I(st, U(keep_above(p.xh / 2), outer))
    return U(st, bowl_right(p, sl, sr, xr, 0, p.xh, corner_close=corner_close))


@ital('p')
def i_p(p, corner_close=0.24):
    S = p.S
    sl, sr = 100, 100 + S
    st = stem_with_flag(p, sl, sr, p.desc, p.xh + 4, 48)
    f = U(st, bowl_right(p, sl, sr, 512, 0, p.xh, corner_close=corner_close))
    return bracket(p, f, foot(p, sl - 52, sr + 64, y=p.desc))


@ital('r')
def i_r(p, return_factor=1.0):
    """The roman r's arch-derived arm (glyphs.r_arm) on a footless stem."""
    S = p.S
    sl = 196                                         # same stem position as the roman r
    sr = sl + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 58)
    return U(st, G.r_arm(p, sl, sr, return_factor=return_factor))


@ital('x')
def i_x(p, crossing_factor=1.0):
    """Italic x in the vocabulary of the italic v w y: flat tops with the roman head serifs, the thick
    diagonal leaving with an exit flick at the bottom right, the thin diagonal cut plain at its foot.
    (A curled entry reads as a Greek chi.)"""
    S = p.S * 0.96
    wt = p.pen.width(0) + 2
    if p.bold:
        # Ease the Bold Italic curl's upper bend and reduce the heavy local turn.
        curl_tangent = 8
        curl_widths = [S, S, wt * 0.94, p.C * 0.94]
    else:
        curl_tangent = 0
        curl_widths = [S, S, wt, p.C]
    thick = stroke([(150, p.xh + 40, -62), (380, 96, -62), (452, -p.o + wt / 2, curl_tangent), (522, 92, 56)],
                   p.pen, widths=curl_widths)
    thick = close_slivers(I(thick, keep_below(p.xh), U(keep_below(EXIT_TOP + 8), keep_left(452))))
    if crossing_factor < 0.999:
        # A short waist in this diagonal reduces only the script-x crossing.
        w = p.HC * 1.1
        y0, y1 = p.xh * (143 / 376), p.xh * (211 / 376)
        thin = stroke([(112, 0, 0), (255, y0, 0), (288, (y0 + y1) / 2, 0),
                       (323, y1, 0), (488, p.xh, 0)],
                      p.pen, widths=[w, w, w * crossing_factor, w, w])
    else:
        thin = line(112, 0, 488, p.xh, p.HC * 1.1)
    thin = I(thin, keep_above(0), keep_below(p.xh))
    f = U(thick, thin)
    return bracket(p, f, foot(p, 70, 236, y=p.xh, top=True), foot(p, 404, 540, y=p.xh, top=True),
                   k=p.k * 0.6)


@ital('k')
def i_k(p, bend_factor=1.0):
    S = p.S
    sl, sr = 96, 96 + S
    st = stem_with_flag(p, sl, sr, 0, p.asc, 50)
    arm = diag(sr - 20, 150, 452, p.xh, p.HC * 1.08, ylo=120, yhi=p.xh)
    arm = I(arm, keep_right(sr - 30))
    arm = bracket(p, arm, foot(p, 362, 540, y=p.xh, top=True), k=p.k * 0.6)
    lx, ly = (318, 300) if p.bold else (300, 330)
    w = S * (0.88 if p.bold else 0.95)
    wt = p.pen.width(0) + 2
    # one stroke: the leg leaves the arm junction as a diagonal and bends gradually into the exit,
    # so the turn is spread over the whole leg and never folds
    ang = math.degrees(math.atan2(-ly, 452 - lx))
    # same rule as exit_tail: the inside of the turn gets a radius of about half a stem
    w2 = w * (0.8 if p.bold else 0.94) * bend_factor
    x2, y2 = (404, 200) if p.bold else (420, 160)
    xb = x2 + w2 / 2 + S * (0.42 if p.bold else 0.5)
    nodes = [(lx, ly + 20, ang), (x2, y2, -68), (xb, -p.o + wt / 2, 0), (xb + 64, 92, 54)]
    widths = [w, w2, wt * 1.05, p.C * 0.95]
    leg = close_slivers(I(stroke(nodes, p.pen, widths=widths), U(keep_below(EXIT_TOP), keep_left(nodes[2][0]))))
    ax0, ay0, ax1, ay1 = sr - 20, 150, 452, p.xh
    al = math.hypot(ax1 - ax0, ay1 - ay0)
    nx, ny = -(ay1 - ay0) / al, (ax1 - ax0) / al
    off = p.HC * 1.08 / 2
    under_arm = halfplane(ax1 + nx * off, ay1 + ny * off, ax0 + nx * off, ay0 + ny * off)
    leg = I(leg, keep_right(sr + (14 if p.bold else 0)), under_arm)
    return U(st, arm, leg)


@ital('f')
def i_f(p, bottom_ball_factor=1.0):
    S = p.S
    c = 292
    sl, sr = c - S / 2, c + S / 2
    wt = p.pen.width(0) + 4
    # Give repeated italic f's more room in the fixed mono cell while keeping
    # the proportional companion's established cursive construction.
    reach = 192 if p.prop else 172
    bar_left = 150 if p.prop else 138
    bar_right = 156 if p.prop else 144
    st = rect(sl, 0, sr, p.asc - 160)
    top = hook_with_ball(p, [(c, p.asc - 170, 90), (c + 116, p.asc + p.o - wt / 2, 0), (c + reach, p.asc - 72, -62)],
                         [S, wt, p.C], drop=0.3, dx=-14)
    bot = hook_with_ball(p, [(c, 10, -90), (c - 116, p.desc + wt / 2 - p.o, 180), (c - reach, p.desc + 72, 118)],
                         [S, wt, p.C], R=p.ball * (0.90 if p.bold else 1.0) * bottom_ball_factor,
                         drop=-0.3, dx=14)
    bar = rect(c - bar_left, p.xh - p.Hb, c + bar_right, p.xh)
    return U(SU(U(st, top, bot), bar, 8))


ital('g')(lambda p: field(0x0261, p))                 # single-storey g


# ------------------------------------------------------------------ slant and placement
def is_upright(cp):
    # Owner-approved upright O/o family: these glyphs keep a vertical bowl in
    # Italic and Bold Italic; do not apply the global italic shear. Precomposed
    # accents inherit the base decision through Unicode canonical decomposition.
    # The OE/oe ligatures are not in this group: they slant with their E/e half
    # (owner decision 2026-12-04, as in the released italics).
    o_family = {0x0051, 0x0071,       # Q, q: O/o bowl plus tail
                0x00D8, 0x00F8,       # O/o with stroke
                0x039F, 0x03BF}        # Greek Omicron controls
    if cp in o_family:
        return True
    d = ud.normalize('NFD', chr(cp))
    if d and d[0] in ('O', 'o'):
        return True
    return any(a <= cp < b for a, b in UPRIGHT)


def _base_cp(cp):
    d = ud.normalize('NFD', chr(cp))
    return ord(d[0]) if len(d) > 1 else cp


def kind(cp):
    """'uc' (capitals, figures), 'lc' (other letters) or 'sym'."""
    ch = chr(cp)
    cat = ud.category(ch)
    if cp in X.KIND_OVERRIDE:
        return 'lc' if X.KIND_OVERRIDE[cp] in ('lc', 'asc') else 'uc'
    if cat in ('Lu', 'Lt') or cat == 'Nd':
        return 'uc'
    if cat.startswith('L'):
        return 'lc'
    return 'sym'


def slant_line(cp, p, f=None):
    k = kind(cp)
    if k == 'uc':
        return p.cap / 2
    if k == 'lc':
        return p.xh / 2
    b = bbox(f) if f is not None else None
    return (b[1] + b[3]) / 2 if b else p.xh / 2


def _zone_weights(k, p, ys):
    w = np.zeros_like(ys, dtype=float)
    if k == 'lc':
        w[(ys >= 0) & (ys <= p.xh)] = 1.0
        w[(ys > p.xh) & (ys <= p.asc)] = 0.5
        w[(ys < 0) & (ys >= p.desc)] = 0.5
    elif k == 'uc':
        w[(ys >= 0) & (ys <= p.cap)] = 1.0
        w[(ys < 0) & (ys >= p.desc)] = 0.3
    else:
        w[(ys >= p.desc) & (ys <= p.asc + 60)] = 1.0
    return w


def balance(f, k, p, D=100):
    """Depth-limited side-area balance (center.py): the shift that would balance the white on
    the two sides of the glyph in its cell."""
    ink = f < 0
    cols = np.where(ink.any(0))[0]
    if len(cols) == 0:
        return 0.0
    xs = E.X0 + np.arange(f.shape[1]) * E.STEP
    ys = E.Y0 + np.arange(f.shape[0]) * E.STEP
    wz = _zone_weights(k, p, ys)
    rows = np.where(ink.any(1) & (wz > 0))[0]
    if len(rows) == 0:
        return 0.0
    xmin, xmax = xs[cols[0]], xs[cols[-1]]
    first = ink[rows].argmax(1)
    last = ink.shape[1] - 1 - ink[rows][:, ::-1].argmax(1)
    xl, xr = xs[first], xs[last]
    w = wz[rows]
    L = (w * np.minimum(xl, xmin + D)).sum()
    R = (w * np.minimum(600 - xr, (600 - xmax) + D)).sum()
    return (R - L) / (2 * w.sum())


_roman_p = {}
_dx_cache = {}
MAX_DX = 40


def roman_params(p):
    if p.bold not in _roman_p:
        _roman_p[p.bold] = G.P(p.bold)
    return _roman_p[p.bold]


def italic_dx(cp, p, f_slanted=None):
    """Horizontal shift that gives the slanted glyph the roman glyph's optical placement.
    Accented letters inherit their base letter's shift."""
    import xcompose as C
    key = (cp, p.bold)
    if key in _dx_cache:
        return _dx_cache[key]
    k = kind(cp)
    base = _base_cp(cp)
    if k == 'sym' or is_upright(cp):
        dx = 0.0
    elif base != cp and C.supported(base):
        dx = italic_dx(base, p)
    else:
        if f_slanted is None:
            up = C.get(cp, p)
            f_slanted = shear(up, p.tan, slant_line(cp, p, up))
        a_i = balance(f_slanted, k, p)
        a_r = balance(C.get(cp, roman_params(p)), k, p)
        dx = float(np.clip(a_i - a_r, -MAX_DX, MAX_DX))
    _dx_cache[key] = dx
    return dx


def final(cp, p, up=None):
    """(slanted field, slant line, dx) for code point cp; `up` is its upright field if known."""
    import xcompose as C
    up = C.get(cp, p) if up is None else up
    if not p.italic or is_upright(cp):
        return up, 0.0, 0.0
    y0 = slant_line(cp, p, up)
    sl = shear(up, p.tan, y0)
    dx = italic_dx(cp, p, sl)
    return (shift(sl, dx, 0) if dx else sl), y0, dx


def anchor_xy(x, y, p, y0, dx):
    """Carry an upright anchor through the glyph's slant and shift."""
    return x + (y - y0) * p.tan + dx, y
