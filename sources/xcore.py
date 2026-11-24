"""Extended character set infrastructure: registry, field transforms, diacritic marks,
anchor computation and composition of precomposed letters."""
import math
import unicodedata
import numpy as np
from scipy.ndimage import map_coordinates

import engine as E
import glyphs as G
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, Pen, stroke, empty,
                    keep_right, keep_left, keep_above, keep_below)

# ------------------------------------------------------------------ registry
# cp -> builder(p) returning a field. Zero-width marks are registered separately in ZERO.
UNI = {}
ZERO = {}          # cp -> builder for combining marks (advance 0, drawn over previous cell)
EXTRA = {}         # glyph name -> builder for unencoded glyphs (sups/subs variants etc.)
ITALIC = {}        # cp -> builder of the upright cursive design used in the italics (xitalic.py)
PROP = {}          # cp -> builder for the proportional family (xprop.py)
PROP_ITALIC = {}   # cp -> builder for the proportional italics (xprop.py)
_cache = {}


def reg(*cps):
    def deco(fn):
        for cp in cps:
            UNI[cp] = fn
        return fn
    return deco


def field(cp, p):
    """Cached field for a codepoint (or glyph name for EXTRA)."""
    key = (cp, p.bold, p.italic, p.prop)
    if key not in _cache:
        if p.prop and p.italic and cp in PROP_ITALIC:
            _cache[key] = PROP_ITALIC[cp](p)
        elif p.italic and cp in ITALIC:
            _cache[key] = ITALIC[cp](p)
        elif p.prop and cp in PROP:
            _cache[key] = PROP[cp](p)
        elif cp in UNI:
            _cache[key] = UNI[cp](p)
        elif cp in EXTRA:
            _cache[key] = EXTRA[cp](p)
        else:
            raise KeyError(cp)
    return _cache[key]


def clear_cache():
    _cache.clear()


# ASCII from glyphs.py
for _c in G.ORDER:
    UNI[ord(_c)] = (lambda ch: (lambda p: G.draw(ch, p)))(_c)
UNI[0x00A0] = UNI[0x20]
UNI[0x0131] = lambda p: G.g_dotlessi(p)
UNI[0x0237] = lambda p: G.g_dotlessj(p)


# ------------------------------------------------------------------ transforms
NY, NX = E.SHAPE


def shift(f, dx=0, dy=0):
    g = f
    if dx:
        g = np.roll(g, int(round(dx)), axis=1)
    if dy:
        g = np.roll(g, int(round(dy)), axis=0)
    return g


def mirror_x(f):
    """Mirror about x = 300."""
    return f[:, ::-1].copy()


def mirror_y(f, cy):
    """Mirror about y = cy."""
    return shift(f[::-1, :].copy(), 0, 2 * cy - (E.Y0 + E.Y1))


def rot180(f, cy):
    """Rotate 180 degrees about (300, cy)."""
    return shift(f[::-1, ::-1].copy(), 0, 2 * cy - (E.Y0 + E.Y1))


def resample(f, sx, sy, cx, cy, tx, ty, embolden=0.0):
    """New field g(X, Y) = f(cx + (X - tx)/sx, cy + (Y - ty)/sy) * min(sx, sy) - embolden.
    Maps the point (cx, cy) of f to (tx, ty)."""
    X = E.XX
    Y = E.YY
    sxp = cx + (X - tx) / sx
    syp = cy + (Y - ty) / sy
    ci = (sxp - E.X0) / E.STEP
    ri = (syp - E.Y0) / E.STEP
    g = map_coordinates(f, [ri, ci], order=1, mode='constant', cval=float(E.BIG))
    return (g * min(sx, sy) - embolden).astype(np.float32)


def scale(f, s, cx, cy, tx, ty, embolden=0.0):
    return resample(f, s, s, cx, cy, tx, ty, embolden)


def shear(f, t, y0, dx=0.0):
    """Slant: the point (x, y) moves to (x + (y - y0) * t + dx, y). Each grid row is shifted by
    its own fractional amount (linear interpolation along x), so stroke thicknesses measured
    horizontally are kept exactly."""
    if not t and not dx:
        return f
    X = E.XX
    Y = E.YY
    ci = (X - (Y - y0) * t - dx - E.X0) / E.STEP
    ri = (Y - E.Y0) / E.STEP
    return map_coordinates(f, [ri, ci], order=1, mode='constant', cval=float(E.BIG)).astype(np.float32)


def bbox(f):
    ink = f < 0
    cols = np.where(ink.any(0))[0]
    rows = np.where(ink.any(1))[0]
    if len(cols) == 0:
        return None
    return (E.X0 + cols[0] * E.STEP, E.Y0 + rows[0] * E.STEP,
            E.X0 + cols[-1] * E.STEP, E.Y0 + rows[-1] * E.STEP)


def fit_width(f, x0, x1, keep=None):
    """Horizontally compress a field so its ink spans x0..x1 (keeps heights)."""
    b = bbox(f)
    if b is None:
        return f
    sx = (x1 - x0) / (b[2] - b[0])
    return resample(f, sx, 1.0, b[0], 0, x0, 0)


# ------------------------------------------------------------------ anchors
def zone_center(f, y0, y1):
    ink = f < 0
    r0 = int((y0 - E.Y0) / E.STEP)
    r1 = int((y1 - E.Y0) / E.STEP)
    sub = ink[max(0, r0):r1]
    cols = np.where(sub.any(0))[0]
    if len(cols) == 0:
        return 300.0, None
    xs = E.X0 + np.arange(NX) * E.STEP
    mid = (xs[cols[0]] + xs[cols[-1]]) / 2
    w = sub.sum(0)
    cen = (w * xs).sum() / w.sum()
    rows = np.where(sub.any(1))[0]
    ytop = E.Y0 + (max(0, r0) + rows[-1]) * E.STEP
    return 0.5 * mid + 0.5 * cen, (xs[cols[0]], xs[cols[-1]], ytop)


def anchors(f, kind, p):
    """kind: 'lc' (x-height letter), 'asc' (ascender letter), 'uc' (capital)."""
    b = bbox(f)
    top_ref = {'lc': p.xh, 'uc': p.cap, 'asc': b[3] if b else p.asc}[kind]
    ztop = top_ref - (180 if kind != 'lc' else 170)
    tx, info = zone_center(f, ztop, top_ref + 30)
    ytop = max(top_ref, info[2] if info else top_ref)
    bx, binfo = zone_center(f, -20, 110)
    oright = binfo[1] if binfo else 480
    hx = info[1] if info else 480
    return dict(top=(tx, ytop), bottom=_bottom_xy(f, bx, 70 if not p.bold else 96), ogonek=(oright - 34, 0), horn=(hx, top_ref))


def _bottom_xy(f, bx, off=70):
    """A descender under the mark (ỵ): the mark goes beside the descender, to its right, at the
    baseline (as Vietnamese type does), instead of on top of the tail."""
    xs = E.XX[0]
    ys = E.YY[:, 0]
    cols = (xs >= bx - 70) & (xs <= bx + 70)
    rows = (ys >= -130) & (ys <= -30)               # the height of a below-mark
    seg = (f[rows][:, cols] < 0).any(0)
    if seg.any():
        right = float(xs[cols][np.where(seg)[0][-1]])
        return (right + off, 0)
    return (bx, _bottom_y(f, bx))


def _bottom_y(f, bx, half=70):
    """Where a below-mark hangs: the baseline, or lower by the overshoot when a round stroke dips
    below the baseline under the mark (l's tail, o, u): the gap to the ink then stays the same.
    A descender under the mark (y, p) leaves the baseline as it is."""
    xs = E.XX[0]
    ys = E.YY[:, 0]
    cols = (xs >= bx - half) & (xs <= bx + half)
    ink = f[:, cols] < 0
    if (ink & (ys < -30)[:, None]).any():
        return 0
    rows = np.where(ink.any(1) & (ys <= 20))[0]
    return int(min(0, round(float(ys[rows].min())))) if len(rows) else 0


# ------------------------------------------------------------------ marks
# All mark fields are drawn centred on x = 300. Top marks sit on y = 0 (their bottom),
# bottom marks hang from y = 0 (their top). `case` marks are flatter, for capitals.
def _wedge_stroke(p, x0, y0, x1, y1, w0, w1):
    return stroke([(x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0))),
                   (x1, y1, math.degrees(math.atan2(y1 - y0, x1 - x0)))],
                  Pen(w1, w0), widths=[w0, w1])


def m_acute(p, case=False):
    h = 112 if case else 150
    dx = 110 if case else 92
    w1 = p.OP * (1.28 if not p.bold else 1.16)
    a = math.atan2(h, dx)
    # tapered wedge, top end cut square to the stroke
    f = _wedge_stroke(p, 300 - dx / 2, 0, 300 + dx / 2 + 30 * math.cos(a), h + 30 * math.sin(a),
                      p.HC * 0.7, w1)
    return I(f, keep_above(0), keep_below(h))


def m_grave(p, case=False):
    return mirror_x(m_acute(p, case))


def m_circumflex(p, case=False):
    h = 108 if case else 150
    hw = 118 if case else 104
    w = p.OP * (0.9 if not p.bold else 0.82)
    a = line(300 - hw, 0, 300, h, w * 0.78)
    b = line(300, h, 300 + hw, 0, w)
    f = I(U(a, b), keep_above(0), keep_below(h + 2))
    return f


def m_caron(p, case=False):
    h = 108 if case else 150
    return mirror_y(m_circumflex(p, case), h / 2)


def m_tilde(p, case=False):
    w = p.OP * (0.82 if not p.bold else 0.76)
    h = 62 if case else 80
    hw = 128 if case else 118
    nodes = [(300 - hw, 10 + w / 2, 62), (300 - hw * 0.45, h + w * 0.3, 0),
             (300 + hw * 0.45, 0 + w * 0.2, 0), (300 + hw, h - 10 + w / 2, 62)]
    return stroke(nodes, Pen(w * 1.15, w * 0.7, angle=0), widths=[w * 0.75, None, None, w * 0.75])


def m_macron(p, case=False):
    hw = 128 if case else 118
    # accent weight (the strokes of acute, dieresis, caron are OP-based), not the capitals' bar weight
    return rect(300 - hw, 0, 300 + hw, p.OP * 0.74)


def m_breve(p, case=False):
    hw = 120 if case else 108
    h = 92 if case else 120
    w = p.OP * 0.85
    nodes = [(300 - hw, h, -90), (300, w / 2, 0), (300 + hw, h, 90)]
    return stroke(nodes, Pen(w * 1.2, w * 0.62, angle=0), widths=[w * 0.6, w * 0.7, w * 0.6])


def m_invbreve(p, case=False):
    hw = 120 if case else 108
    h = 92 if case else 120
    return mirror_y(m_breve(p, case), h / 2 - 2)


def m_dot(p, case=False):
    r = p.dot * (0.88 if case else 0.95)
    return circle(300, r, r)


def m_dieresis(p, case=False):
    r = p.dot * (0.82 if case else 0.88)
    d = 100 if case else 96
    return U(circle(300 - d, r, r), circle(300 + d, r, r))


def m_ring(p, case=False):
    rx = 66 if case else 70
    ry = 56 if case else 70
    t = p.OP * 0.7
    return D(ellipse(300, ry, rx, ry), ellipse(300, ry, rx - t * 1.05, ry - t * 0.85))


def m_dblacute(p, case=False):
    a = shift(scale(m_acute(p, case), 0.86, 300, 0, 300, 0), -62, 0)
    b = shift(scale(m_acute(p, case), 0.86, 300, 0, 300, 0), 70, 0)
    return U(a, b)


def m_dblgrave(p, case=False):
    return mirror_x(m_dblacute(p, case))


def m_hook(p, case=False):
    w = p.OP * 0.85
    s = 0.8 if case else 1.0
    nodes = [(250, 128 * s, 70), (318, 160 * s, -10), (348, 106 * s, -100), (296, 50 * s, -120),
             (290, 4, -90)]
    return stroke(nodes, Pen(w * 1.15, w * 0.6, angle=0), widths=[w * 0.6, None, w * 1.05, None, w * 0.8])


def m_commaabove(p, case=False):
    """Turned comma above (Latvian g)."""
    c = G.g_comma(p)
    c = rot180(c, 0)               # flip comma upside-down around baseline
    b = bbox(c)
    return shift(c, 0, -b[1] + 0)


def m_comma_below(p, case=False):
    c = G.g_comma(p)
    b = bbox(c)
    c = scale(c, 0.86, 300, b[3], 300, 0)
    return shift(c, 0, -26)


def m_dotbelow(p, case=False):
    r = p.dot * 0.95
    return circle(300, -r - 4, r)


def m_dieresisbelow(p, case=False):
    r = p.dot * 0.85
    return U(circle(204, -r - 4, r), circle(396, -r - 4, r))


def m_ringbelow(p, case=False):
    return shift(m_ring(p, case), 0, -150)


def m_macronbelow(p, case=False):
    return rect(182, -p.OP * 0.74 - 30, 418, -30)


def m_circumflexbelow(p, case=False):
    return shift(m_circumflex(p, True), 0, -140)


def m_brevebelow(p, case=False):
    return shift(m_breve(p, True), 0, -126)


def m_tildebelow(p, case=False):
    return shift(m_tilde(p, True), 0, -112)


def m_cedilla(p, case=False):
    w = p.OP * 0.9
    neck = rect(300 - w * 0.36, -70, 300 + w * 0.36, 24)
    nodes = [(300, -62, 0), (352, -112, -90), (296, -176, 186), (212, -168, 164)]
    tail = stroke(nodes, Pen(w * 1.25, w * 0.5, angle=0), widths=[w * 0.6, w * 1.2, None, w * 0.5])
    return SU(neck, tail, 8)


def m_ogonek(p, case=False):
    w = p.OP * 0.95
    nodes = [(300, 20, -100), (236, -112, -90), (300, -200, -10), (360, -184, 30)]
    return stroke(nodes, Pen(w * 1.25, w * 0.55, angle=0), widths=[w * 1.1, None, None, w * 0.5])


def m_horn(p, case=False):
    w = p.OP * 0.9
    nodes = [(270, 0, 30), (330, 70, 70), (334, 148, 96)]
    f = stroke(nodes, Pen(w * 1.2, w * 0.7, angle=0), widths=[w * 1.2, w, w * 0.9])
    return SU(f, circle(330, 148, w * 0.62), 8)


def m_caronalt(p, case=False):
    """Apostrophe-style caron for d, l, t, L."""
    w = p.OP
    f = poly([(300 - w * 0.5, 160), (300 + w * 0.55, 160), (300 + w * 0.05, 0), (300 - w * 0.32, 0)])
    return SU(f, circle(300 + 0.02 * w, 160 - w * 0.45, w * 0.55), 8)


def m_vline(p, case=False):
    return rect(300 - p.OP * 0.36, 0, 300 + p.OP * 0.36, 130)


def m_vlinebelow(p, case=False):
    return rect(300 - p.OP * 0.36, -150, 300 + p.OP * 0.36, -20)


def m_bridgebelow(p, case=False):
    w = p.OP * 0.75
    return U(rect(210, -110, 390, -110 + w), rect(210, -110, 210 + w, -20), rect(390 - w, -110, 390, -20))


def m_invbrevebelow(p, case=False):
    return shift(m_invbreve(p, True), 0, -126)


def m_plusbelow(p, case=False):
    w = p.OP * 0.75
    return U(rect(220, -100 - w / 2, 380, -100 + w / 2), rect(300 - w / 2, -180, 300 + w / 2, -20))


def m_minusbelow(p, case=False):
    w = p.OP * 0.75
    return rect(210, -80 - w / 2, 390, -80 + w / 2)


def m_uptackbelow(p, case=False):
    w = p.OP * 0.75
    return U(rect(220, -170, 380, -170 + w), rect(300 - w / 2, -170, 300 + w / 2, -20))


def m_downtackbelow(p, case=False):
    w = p.OP * 0.75
    return U(rect(220, -20 - w, 380, -20), rect(300 - w / 2, -170, 300 + w / 2, -20))


def m_stroke_short(p, case=False):
    return rect(300 - 90, -p.Hb / 2, 300 + 90, p.Hb / 2)


# name, combining cp, attachment, function
MARKS = {
    0x0300: ('gravecomb', 'top', m_grave),
    0x0301: ('acutecomb', 'top', m_acute),
    0x0302: ('uni0302', 'top', m_circumflex),
    0x0303: ('tildecomb', 'top', m_tilde),
    0x0304: ('uni0304', 'top', m_macron),
    0x0305: ('uni0305', 'top', m_macron),
    0x0306: ('uni0306', 'top', m_breve),
    0x0307: ('uni0307', 'top', m_dot),
    0x0308: ('uni0308', 'top', m_dieresis),
    0x0309: ('hookabovecomb', 'top', m_hook),
    0x030A: ('uni030A', 'top', m_ring),
    0x030B: ('uni030B', 'top', m_dblacute),
    0x030C: ('uni030C', 'top', m_caron),
    0x030D: ('uni030D', 'top', m_vline),
    0x030F: ('uni030F', 'top', m_dblgrave),
    0x0311: ('uni0311', 'top', m_invbreve),
    0x0313: ('uni0313', 'top', m_commaabove),
    0x031B: ('uni031B', 'horn', m_horn),
    0x0323: ('dotbelowcomb', 'bottom', m_dotbelow),
    0x0324: ('uni0324', 'bottom', m_dieresisbelow),
    0x0325: ('uni0325', 'bottom', m_ringbelow),
    0x0326: ('uni0326', 'bottom', m_comma_below),
    0x0327: ('uni0327', 'cedilla', m_cedilla),
    0x0328: ('uni0328', 'ogonek', m_ogonek),
    0x032D: ('uni032D', 'bottom', m_circumflexbelow),
    0x032E: ('uni032E', 'bottom', m_brevebelow),
    0x0330: ('uni0330', 'bottom', m_tildebelow),
    0x0331: ('uni0331', 'bottom', m_macronbelow),
    0x0332: ('uni0332', 'bottom', m_macronbelow),
    0x0329: ('uni0329', 'bottom', m_vlinebelow),
    0x032A: ('uni032A', 'bottom', m_bridgebelow),
    0x032F: ('uni032F', 'bottom', m_invbrevebelow),
    0x031F: ('uni031F', 'bottom', m_plusbelow),
    0x0320: ('uni0320', 'bottom', m_minusbelow),
    0x031D: ('uni031D', 'bottom', m_uptackbelow),
    0x031E: ('uni031E', 'bottom', m_downtackbelow),
}

TOP_GAP_LC = 62
TOP_GAP_UC = 58
STACK_GAP = 36
BOTTOM_GAP = 36


def mark_field(cp, p, case=False):
    key = ('mark', cp, case, p.bold, p.italic, p.prop)
    if key not in _cache:
        _cache[key] = MARKS[cp][2](p, case)
    return _cache[key]


def mark_height(cp, p, case):
    b = bbox(mark_field(cp, p, case))
    return b[3] - b[1] if b else 0


# ------------------------------------------------------------------ composition
ASC_LETTERS = set('bdfhklt') | {'ß', 'þ', 'ð', 'ł', 'đ', 'ħ'}


KIND_OVERRIDE = {}   # cp -> 'uc' / 'lc' / 'asc' for letters newer than Python's Unicode data


def base_kind(ch):
    if ord(ch) in KIND_OVERRIDE:
        return KIND_OVERRIDE[ord(ch)]
    if ch.isupper() or ch in 'ÆØÐÞƏŊ' or (unicodedata.category(ch) == 'Lu'):
        return 'uc'
    if ch in ASC_LETTERS:
        return 'asc'
    return 'lc'


STEM_TOP = {0x0131: 306, 0x0237: 344}

VIET_SIDE = {0x0301: +1, 0x0309: +1, 0x0300: -1}


def compose(base_cp, mark_cps, p, overrides=None):
    """Union of a base field and positioned mark fields."""
    overrides = overrides or {}
    bch = chr(base_cp)
    top_marks = [m for m in mark_cps if MARKS[m][1] == 'top']
    # dotless forms under top marks
    if top_marks and bch == 'i':
        base_cp = 0x0131
    if top_marks and bch == 'j':
        base_cp = 0x0237
    f = field(base_cp, p)
    kind = overrides.get('kind', base_kind(bch))
    case = kind in ('uc', 'asc')
    A = anchors(f, kind, p)
    if base_cp in STEM_TOP:
        A['top'] = (STEM_TOP[base_cp], A['top'][1])
    if 'top' in overrides:
        A['top'] = overrides['top']
    if 'bottom' in overrides:
        A['bottom'] = overrides['bottom']
    out = f
    tx, ty = A['top']
    y = ty + (TOP_GAP_UC if case else TOP_GAP_LC)
    prev = None
    for m in mark_cps:
        att = MARKS[m][1]
        mf = mark_field(m, p, case)
        if att == 'top':
            if prev == 0x0302 and m in VIET_SIDE:
                # Vietnamese: tone mark beside the circumflex
                side = VIET_SIDE[m]
                ph = mark_height(prev, p, case)
                ms = scale(mf, 0.78, 300, 0, 300, 0)
                mb = bbox(ms)
                hw = (118 if case else 104) + 26
                # place the tone mark just outside the circumflex arm on that side
                if side > 0:
                    dx = tx + hw - mb[0]
                else:
                    dx = tx - hw - mb[2]
                ybase = y - ph - STACK_GAP * (0.8 if case else 1.0) + ph * 0.42
                dx = min(max(dx, 8 - mb[0]), 592 - mb[2])
                out = U(out, shift(ms, dx, ybase))
                prev = m
                continue
            if prev is not None and kind == 'uc':
                # compact second-level marks on capitals so stacks stay inside the line
                mf = scale(mf, 0.8, 300, 0, 300, 0)
                y -= STACK_GAP * 0.45
            mb = bbox(mf)
            dxm = tx - 300
            if mb is not None:
                dxm = min(max(dxm, 12 - mb[0]), 588 - mb[2])
            out = U(out, shift(mf, dxm, y))
            mh = (mb[3] - mb[1]) if mb else 0
            y += mh + STACK_GAP * (0.8 if case else 1.0)
            prev = m
        elif att == 'bottom':
            bx, by = A['bottom']
            out = U(out, shift(mf, bx - 300, by - BOTTOM_GAP + 30))
        elif att == 'cedilla':
            bx, by = overrides.get('cedilla', A['bottom'])
            out = U(out, shift(mf, bx - 300, by))
        elif att == 'ogonek':
            ox, oy = overrides.get('ogonek', A['ogonek'])
            out = U(out, shift(mf, ox - 300, oy))
        elif att == 'horn':
            hx, hy = A['horn']
            out = SU(out, shift(mf, hx - 300 - 30, hy - 40 - (20 if kind == 'uc' else 0)), 8)
    return out
