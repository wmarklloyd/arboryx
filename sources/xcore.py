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
        # Proportional bold core-letter study: widen the upright construction
        # before composition, so accents and anchors follow the new outline.
        # Keep this restricted to the six letters shown in the approved proof.
        if p.prop and p.bold and cp in (ord('H'), ord('O'), ord('n'), ord('o'), ord('m'), ord('w')):
            import xprop
            stem = p.SC if chr(cp).isupper() else p.S
            _cache[key] = xprop.widen(_cache[key], 1.08, p, stem=stem)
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
        g = np.roll(g, int(round(dx / E.STEP)), axis=1)
    if dy:
        g = np.roll(g, int(round(dy / E.STEP)), axis=0)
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


def shift_lower(f, amount, split_y, lower_y=-150):
    """Shift only the lower return rightward, with a smooth taper to the untouched upper stem."""
    y = E.YY
    t = np.clip((split_y - y) / (split_y - lower_y), 0.0, 1.0)
    t = t * t * (3.0 - 2.0 * t)
    dx = amount * t
    ci = (E.XX - dx - E.X0) / E.STEP
    ri = (y - E.Y0) / E.STEP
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
    """A descender under the mark (á»µ): the mark goes beside the descender, to its right, at the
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


def m_acute(p, case=False, bold_top_factor=1.0, terminal_factor=1.0, start_factor=1.0):
    h = 112 if case else 150
    dx = 110 if case else 92
    w1 = p.OP * (1.28 if not p.bold else 1.16 * bold_top_factor) * terminal_factor
    a = math.atan2(h, dx)
    # tapered wedge, top end cut square to the stroke
    f = _wedge_stroke(p, 300 - dx / 2, 0, 300 + dx / 2 + 30 * math.cos(a), h + 30 * math.sin(a),
                      p.HC * 0.7 * start_factor, w1)
    return I(f, keep_above(0), keep_below(h))


def m_grave(p, case=False, tip_factor=1.0, start_factor=1.0):
    return mirror_x(m_acute(p, case, terminal_factor=tip_factor, start_factor=start_factor))


def m_grave_mark(p, case=False):
    # Taper the default Bold Italic combining grave's lower terminal, preserving its upper cut.
    return m_grave(p, case, start_factor=0.50 if p.bold and p.italic else 1.0)


def m_acute_mark(p, case=False):
    # Fair the Bold acute's lower-left cut into its narrower tip.
    return m_acute(p, case, start_factor=0.40 if p.bold else 1.0)


def m_circumflex_mark(p, case=False):
    # Open the default Bold circumflex notch and lighten the light Italic right leg.
    if p.bold:
        return m_circumflex(p, case, weight_factor=0.90)
    if p.italic:
        return m_circumflex(p, case, right_factor=0.90)
    return m_circumflex(p, case)


def m_circumflex(p, case=False, right_factor=1.0, weight_factor=1.0, height=None, span_factor=1.0,
                left_factor=1.0):
    h = (108 if case else 150) if height is None else height
    hw = (118 if case else 104) * span_factor
    w = p.OP * (0.9 if not p.bold else 0.75) * weight_factor
    a = line(300 - hw, 0, 300, h, w * 0.78 * left_factor)
    b = line(300, h, 300 + hw, 0, w * right_factor)
    f = I(U(a, b), keep_above(0), keep_below(h + 2))
    return f


def m_caron(p, case=False, height_factor=1.0, weight_factor=1.0, right_factor=1.0, span_factor=1.0):
    h = (108 if case else 150) * height_factor
    return mirror_y(m_circumflex(p, case, height=h, weight_factor=weight_factor,
                                 right_factor=right_factor, span_factor=span_factor), h / 2)


def m_tilde(p, case=False, below=False, weight_factor=1.0, first_crest_drop=None):
    w = p.OP * (0.82 if not p.bold else (0.68 if below else 0.72)) * weight_factor
    h = ((70 if case else 88) if p.bold else (62 if case else 80))
    hw = 128 if case else 118
    spread = (0.52 if below else 0.48) if p.bold else 0.45
    if first_crest_drop is None:
        first_crest_drop = 20 if below and p.bold else 0
    nodes = [(300 - hw, 10 + w / 2, 62),
             (300 - hw * spread, h + w * 0.3 - first_crest_drop, 0),
             (300 + hw * spread, 0 + w * 0.2, 0), (300 + hw, h - 10 + w / 2, 62)]
    return stroke(nodes, Pen(w * 1.15, w * 0.7, angle=0), widths=[w * 0.75, None, None, w * 0.75])


def m_macron(p, case=False):
    hw = 128 if case else 118
    # Accent bar should balance cap serifs; Bold was too heavy at 0.74 of OP.
    weight = 0.56 if p.bold else 0.74
    return rect(300 - hw, 0, 300 + hw, p.OP * weight)


def m_overline(p, case=False):
    # Extend over adjacent glyph advances; tight proportional letters can meet.
    hw = 220 if not case else 230
    return rect(300 - hw, 0, 300 + hw, p.OP * 0.74)


def m_breve(p, case=False, center_factor=None, right_tip_factor=1.0):
    hw = 120 if case else 108
    h = 92 if case else 120
    w = p.OP * 0.85
    center_y = w / 2 if center_factor is None else w * center_factor
    nodes = [(300 - hw, h, -90), (300, center_y, 0), (300 + hw, h, 90)]
    middle = w * (0.58 if p.bold else 0.7)
    return stroke(nodes, Pen(w * 1.2, w * 0.62, angle=0),
                  widths=[w * 0.6, middle, w * 0.6 * right_tip_factor])


def m_invbreve(p, case=False, center_factor=None):
    hw = 120 if case else 108
    h = 92 if case else 120
    # Open the Bold inverted arch; retain the same end width and cut as breve.
    if center_factor is None:
        center_factor = 0.70 if p.bold else None
    return mirror_y(m_breve(p, case, center_factor=center_factor), h / 2 - 2)


def m_dot(p, case=False, size_factor=1.0):
    r = p.dot * (0.88 if case else 0.95) * size_factor
    return circle(300, r, r)


def m_dieresis(p, case=False, dot_width=1.0, size_factor=1.0):
    r = p.dot * (0.82 if case else 0.88) * size_factor
    if p.bold:
        r *= 0.88
    d = 100 if case else 96
    left = resample(circle(300 - d, r, r), dot_width, 1, 300 - d, 0, 300 - d, 0)
    right = resample(circle(300 + d, r, r), dot_width, 1, 300 + d, 0, 300 + d, 0)
    return U(left, right)


def m_ring(p, case=False):
    rx = 66 if case else 70
    ry = 56 if case else 70
    # Limit the wall to the small ring's radius so its counter survives in bold.
    t = min(p.OP * 0.7, ry * 0.46)
    return D(ellipse(300, ry, rx, ry), ellipse(300, ry, rx - t * 1.05, ry - t * 0.85))


def m_dblacute(p, case=False, extra_spread=0, left_terminal_factor=1.0, right_terminal_factor=1.0):
    bold = p.bold
    spread = 24 if bold else 0
    top_factor = 0.90 if bold else 1.0
    start_factor = 0.90 if bold else 1.0
    left = m_acute(p, case, bold_top_factor=top_factor, terminal_factor=left_terminal_factor, start_factor=start_factor)
    right = m_acute(p, case, bold_top_factor=top_factor, terminal_factor=right_terminal_factor, start_factor=start_factor)
    if bold:
        left_dx, right_dx = -68 - spread - extra_spread, 68 + spread + extra_spread
    else:
        left = scale(left, 0.86, 300, 0, 300, 0)
        right = scale(right, 0.86, 300, 0, 300, 0)
        left_dx, right_dx = -62, 70
    a = shift(left, left_dx, 0)
    b = shift(right, right_dx, 0)
    return U(a, b)


def m_dblgrave(p, case=False, extra_spread=0, left_tip_factor=1.0, right_tip_factor=1.0):
    # The grave mirror swaps the acute pair, so the grave pair's left low tip comes from right.
    return mirror_x(m_dblacute(p, case, extra_spread=extra_spread,
                               left_terminal_factor=right_tip_factor,
                               right_terminal_factor=left_tip_factor))


def m_hook(p, case=False, inner_turn_factor=1.0, lower_cut_factor=1.0):
    w = p.OP * 0.85
    s = 0.8 if case else 1.0
    nodes = [(250, 128 * s, 70), (318, 160 * s, -10), (348, 106 * s, -100), (296, 50 * s, -120),
             (290, 4, -90)]
    inner_turn = (0.84 if p.bold else 1.05) * inner_turn_factor
    return stroke(nodes, Pen(w * 1.15, w * 0.6, angle=0),
                  widths=[w * 0.6, None, w * inner_turn, None, w * 0.8 * lower_cut_factor])


def m_commaabove(p, case=False, shoulder=None):
    """Turned comma above (Latvian g)."""
    c = G.g_comma(p, shoulder=(0.18 if p.bold else 0.1) if shoulder is None else shoulder)
    c = rot180(c, 0)               # flip comma upside-down around baseline
    b = bbox(c)
    return shift(c, 0, -b[1] + 0)


def m_comma_below(p, case=False, shoulder=None, tail_factor=1.0):
    c = G.g_comma(p, shoulder=0.1 if shoulder is None else shoulder, tail_factor=tail_factor)
    b = bbox(c)
    c = scale(c, 0.86, 300, b[3], 300, 0)
    return shift(c, 0, -26)


def m_dotbelow(p, case=False, size_factor=1.0):
    r = p.dot * 0.95 * size_factor
    return circle(300, -r - 4, r)


def m_dieresisbelow(p, case=False):
    r = p.dot * 0.85
    if p.bold:
        r *= 0.86
    return U(circle(204, -r - 4, r), circle(396, -r - 4, r))


def m_ringbelow(p, case=False):
    return shift(m_ring(p, case), 0, -150)


def m_macronbelow(p, case=False):
    return rect(182, -p.OP * 0.74 - 30, 418, -30)


def m_lowlinebelow(p, case=False):
    weight = 0.56 if p.bold else 0.74
    return rect(20, -p.OP * weight - 30, 580, -30)


def m_circumflexbelow(p, case=False):
    if p.bold:
        # Keep the Bold peak at its existing height while extending the legs
        # and lightening them so the inner notch stays open below a base.
        return shift(m_circumflex(p, True, weight_factor=0.88, height=120), 0, -152)
    return shift(m_circumflex(p, True), 0, -140)


def m_brevebelow(p, case=False):
    # Deepen the Bold cup without moving its tips toward the host.
    return shift(m_breve(p, True, center_factor=0.30 if p.bold else None), 0, -126)


def m_tildebelow(p, case=False):
    return shift(m_tilde(p, True, below=True), 0, -112)


def m_cedilla(p, case=False):
    w = p.OP * 0.9
    nodes = [(300, 24, -90), (300, -62, -45), (350, -112, -90),
             (296, -176, 180), (212, -168, 164)]
    return stroke(nodes, Pen(w * 1.1, w * 0.5, angle=0),
                  widths=[w * 0.72, w * 0.65, w, w * 0.65, w * 0.5])


def m_ogonek(p, case=False, root_factor=1.1, inner_turn_factor=1.0):
    w = p.OP * 0.95
    nodes = [(300, 20, -100), (236, -112, -90), (300, -200, -10), (360, -184, 30)]
    inner_width = None if inner_turn_factor == 1.0 else w * inner_turn_factor
    return stroke(nodes, Pen(w * 1.25, w * 0.55, angle=0),
                  widths=[w * root_factor, None, inner_width, w * 0.5])


def m_horn(p, case=False, root_factor=None):
    w = p.OP * 0.9
    nodes = [(270, 0, 30), (330, 70, 70), (334, 148, 96)]
    root = (1.0 if p.bold else 1.2) if root_factor is None else root_factor
    f = stroke(nodes, Pen(w * 1.2, w * 0.7, angle=0), widths=[w * root, w, w * 0.9])
    return SU(f, circle(330, 148, w * 0.62), 8)


def m_caronalt(p, case=False, round_factor=0.55):
    """Apostrophe-style caron for d, l, t, L."""
    w = p.OP
    f = poly([(300 - w * 0.5, 160), (300 + w * 0.55, 160), (300 + w * 0.05, 0), (300 - w * 0.32, 0)])
    return SU(f, circle(300 + 0.02 * w, 160 - w * 0.45, w * round_factor), 8)


def m_vline(p, case=False):
    f = rect(300 - p.OP * 0.36, 0, 300 + p.OP * 0.36, 130)
    # Reduce italic slant so the short vertical stroke does not read as an acute.
    return shear(f, -p.tan * 0.5, 65) if p.italic else f


def m_vlinebelow(p, case=False):
    return rect(300 - p.OP * 0.36, -150, 300 + p.OP * 0.36, -20)


def m_bridgebelow(p, case=False):
    w = p.OP * 0.75
    bar_w = p.OP * 0.65 if p.bold else w
    leg_w = p.OP * 0.68 if p.bold else w
    return U(rect(210, -110, 390, -110 + bar_w), rect(210, -110, 210 + leg_w, -20), rect(390 - leg_w, -110, 390, -20))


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
    0x0300: ('gravecomb', 'top', m_grave_mark),
    0x0301: ('acutecomb', 'top', m_acute_mark),
    0x0302: ('uni0302', 'top', m_circumflex_mark),
    0x0303: ('tildecomb', 'top', m_tilde),
    0x0304: ('uni0304', 'top', m_macron),
    0x0305: ('uni0305', 'top', m_overline),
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
    0x0312: ('uni0312', 'top', m_commaabove),     # turned comma above (Latvian g); U+0313 is the Greek smooth breathing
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
    0x0332: ('uni0332', 'bottom', m_lowlinebelow),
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
ASC_LETTERS = set('bdfhklt') | {'ÃŸ', 'Ã¾', 'Ã°', 'Å‚', 'Ä‘', 'Ä§'}


KIND_OVERRIDE = {}   # cp -> 'uc' / 'lc' / 'asc' for letters newer than Python's Unicode data


def base_kind(ch):
    if ord(ch) in KIND_OVERRIDE:
        return KIND_OVERRIDE[ord(ch)]
    if ch.isupper() or ch in 'Ã†Ã˜ÃÃžÆÅŠ' or (unicodedata.category(ch) == 'Lu'):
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
    if p.bold and bch == 'j' and mark_cps == [0x0302]:
        # Open the Bold j-circumflex lower curl while preserving the flag and accent.
        f = G.g_dotlessj(p, hook_factor=0.90)
    elif p.bold and bch == 'j' and mark_cps == [0x030C]:
        # Open only the Bold j-caron lower curl, preserving plain j and other marks.
        f = G.g_dotlessj(p, hook_factor=0.90)
    elif p.bold and p.italic and base_cp == ord('p') and mark_cps == [0x0307]:
        # Open only the Bold Italic p-dot counter; leave the flag, stem, and dot anchor fixed.
        import xitalic
        f = xitalic.i_p(p, corner_close=0.00)
    elif (p.bold and base_cp == ord('R') and mark_cps in ([0x0301], [0x0307])
          and overrides.get('clip_cap')):
        # Flatten the cap line only in precomposed Bold R accents; xcompose preserves the original anchor.
        if mark_cps == [0x0301] and overrides.get('lower_join_factor'):
            f = G.g_R(p, lower_join_factor=overrides['lower_join_factor'])
        else:
            f = field(base_cp, p)
        f = I(f, keep_below(p.cap))
    elif p.bold and p.italic and bch == 'i' and mark_cps == [0x030C]:
        # Ease only the Bold Italic i-caron foot, leaving dotless i and other marks unchanged.
        f = G.g_dotlessi(p, foot_factor=0.90)
    elif p.bold and base_cp == ord('a') and mark_cps == [0x0307]:
        # Open the Bold lowercase-a bowl before changing the established dot setting.
        f = G.g_a(p, bowl_factor=0.90)
    elif p.bold and base_cp == ord('S') and mark_cps == [0x0307]:
        # Ease the Bold S lower turn while preserving its dot anchor and upper lobe.
        f = G.g_S(p, lower_turn_factor=0.92)
        if p.prop:
            import xprop
            f = xprop.widen(f, xprop.CAP_WIDTH['S'], p)
    elif p.bold and base_cp == ord('T') and mark_cps == [0x0331]:
        # Reduce the uneven pad beneath T only in the below-macron composition.
        if p.prop:
            import xprop
            f = xprop.p_T(p, bottom_foot_bracket_factor=0.70)
        else:
            f = G.g_T(p, bottom_foot_bracket_factor=0.70)
    elif p.bold and base_cp == 0x03B1 and mark_cps == [0x0301]:
        # Ease the lower join on alpha with tonos without changing plain alpha or its other marks.
        f = UNI[base_cp](p, lower_join_factor=0.86, bold_counter_open=False)
    elif p.bold and base_cp == ord('y') and mark_cps == [0x0307]:
        # Relieve the Bold y tail near its ball while keeping the dot clear above the fork.
        f = G.g_y(p, terminal_turn_factor=0.90)
    elif p.bold and base_cp == ord('y') and mark_cps == [0x0304]:
        # Open the lower terminal turn only in Bold y-macron; ordinary y keeps its ball join.
        f = G.g_y(p, terminal_turn_factor=0.90)
    elif p.bold and base_cp == ord('y') and mark_cps == [0x0300]:
        # Open the Bold y-grave lower return without changing plain y or other accents.
        f = G.g_y(p, terminal_turn_factor=0.90)
    elif p.bold and base_cp == ord('y') and mark_cps == [0x0309]:
        # Open the Bold y-hook lower return while keeping the descender ball connected.
        f = G.g_y(p, terminal_turn_factor=0.90)
    elif (p.bold and not p.italic and not p.prop and base_cp == ord('O')
            and mark_cps == [0x030F]):
        # Ease the pinched side counter only on Mono Bold O with double grave.
        f = G.g_O(p, counter_factor=1.08)
    elif (p.bold and p.italic and not p.prop and base_cp == ord('W')
            and mark_cps == [0x0301]):
        # Open only the Mono Bold Italic W's inner channels beneath the acute.
        f = G.g_W(p, inner_factor=0.90, inner_left_factor=0.90)
    elif (p.bold and p.italic and base_cp == ord('w')
            and mark_cps == [0x0307]):
        # Open both Bold Italic w valleys beneath the centered dot.
        f = G.g_w(p, inner_factor=0.90)
    elif (p.bold and p.italic and base_cp == ord('w')
            and mark_cps == [0x0323]):
        # Retain the wider Bold Italic w valleys beneath its centered lower dot.
        f = G.g_w(p, inner_factor=0.90)
    elif p.bold and base_cp == ord('e') and mark_cps == [0x0309]:
        # Open the Bold e-hook eye independently while preserving the lower bowl.
        f = G.g_e(p, upper_eye_open=44 if p.italic else 36)
    elif p.italic and base_cp == ord('U') and mark_cps == [0x0300]:
        # Flatten the high spot at the italic U-grave's right cap-serif join only.
        f = G.g_U(p, right_k_factor=0.75)
    else:
        f = field(base_cp, p)
    kind = overrides.get('kind', base_kind(bch))
    case = kind in ('uc', 'asc')
    A = anchors(f, kind, p)
    if p.bold and base_cp == ord('n'):
        # Preserve the established mark anchors while lightening the shoulder.
        if p.italic:
            import xitalic
            baseline = xitalic.i_n(p, top_weight_factor=1.0)
        else:
            baseline = G.g_n(p, top_weight_factor=1.0)
            baseline = shift(baseline, G.SHIFT[p.bold].get('n', 0), 0)
        A = anchors(baseline, kind, p)
    if base_cp in STEM_TOP:
        A['top'] = (STEM_TOP[base_cp], A['top'][1])
    if 'top' in overrides:
        A['top'] = overrides['top']
    if 'bottom' in overrides:
        A['bottom'] = overrides['bottom']
    out = f
    tx, ty = A['top']
    top_gap = TOP_GAP_UC if case else TOP_GAP_LC
    if (kind == 'uc' and len(top_marks) > 1 and base_cp in (ord('A'), ord('I'), ord('O'), ord('U'))
            and not (base_cp == ord('O') and 0x0303 in top_marks)):
        top_gap += 10
    if not p.bold and base_cp == ord('U') and top_marks in ([0x0308, 0x0301], [0x0308, 0x0300]):
        top_gap += 20
    regular_o_dot_macron = not p.bold and not p.italic and base_cp == ord('O') and top_marks == [0x0307, 0x0304]
    if regular_o_dot_macron:
        top_gap += 40
    italic_o_dot_macron = p.italic and not p.bold and base_cp == ord('O') and top_marks == [0x0307, 0x0304]
    compact_u_dia_caron = not p.bold and base_cp == ord('U') and top_marks == [0x0308, 0x030C]
    if compact_u_dia_caron:
        top_gap += 45
    compact_i_dia_acute = not p.bold and base_cp == ord('I') and top_marks == [0x0308, 0x0301]
    if compact_i_dia_acute:
        top_gap += 50
    greek_iota_dia_acute = base_cp == 0x03B9 and top_marks == [0x0308, 0x0301]
    compact_o_dot_macron = p.bold and base_cp == ord('O') and top_marks == [0x0307, 0x0304]
    compact_lower_o_dot_macron = p.bold and base_cp == ord('o') and top_marks == [0x0307, 0x0304]
    if base_cp == ord('A') and top_marks == [0x030A, 0x0301]:
        top_gap += 15
    compact_u_tilde_acute = base_cp == ord('U') and top_marks == [0x0303, 0x0301]
    if compact_u_tilde_acute:
        top_gap += 10
    y = ty + top_gap
    if p.bold and not p.prop and base_cp == ord('W') and mark_cps == [0x0300]:
        # Keep the Mono Bold W grave's low tip clear of the narrow center peak.
        y += 20
    if p.bold and p.italic and base_cp == ord('w') and mark_cps == [0x0300]:
        # Protect the low grave tip above the heavy center of Bold Italic w.
        y += 20
    if p.bold and base_cp == ord('E') and top_marks == [0x0301]:
        # Give the acute's lower tip more air above the raised cap edge in Bold.
        y += 20
    if p.bold and base_cp == ord('f') and top_marks == [0x0307]:
        # Keep the Bold f dot distinct from the high hook terminal.
        y += 20
    if p.bold and base_cp == 0x03C5 and top_marks == [0x0301]:
        y += 12
    prev = None
    for m in mark_cps:
        att = MARKS[m][1]
        mf = mark_field(m, p, case)
        if p.bold and base_cp == ord('A') and mark_cps == [0x0311] and m == 0x0311:
            # Deepen the Bold A inverted-breve arch and lift it to retain the apex gap.
            mf = m_invbreve(p, case, center_factor=0.82)
            y += 18
        if p.bold and base_cp == ord('a') and mark_cps == [0x0311] and m == 0x0311:
            # Restore the Bold lowercase-a inverted-breve inner curve above the crown.
            mf = m_invbreve(p, case, center_factor=0.82)
            y += 18
        if p.bold and base_cp == ord('E') and mark_cps == [0x0311] and m == 0x0311:
            # Deepen the Bold E inverted-breve bowl while keeping its endpoints clear of the cap.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0311] and m == 0x0311:
            # Restore the downward opening of the Bold e inverted breve without raising its endpoints.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('I') and mark_cps == [0x0311] and m == 0x0311:
            # Raise the crown of the Bold I inverted breve while preserving its end clearance.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('O') and mark_cps == [0x0311] and m == 0x0311:
            # Restore concavity to the Bold O inverted breve while keeping it centered.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('U') and mark_cps == [0x0311] and m == 0x0311:
            # Deepen the Bold U inverted cup without shifting it toward the higher italic serif.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('u') and mark_cps == [0x0311] and m == 0x0311:
            # Open the Bold lowercase-u inverted breve while keeping both endpoints fixed over the flags.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == ord('R') and mark_cps == [0x0311] and m == 0x0311:
            # Open the Bold R inverted breve and lift it above the raised bowl join.
            mf = m_invbreve(p, case, center_factor=0.82)
            y += 12
        if p.bold and base_cp == ord('o') and mark_cps == [0x0311] and m == 0x0311:
            # Preserve a visible inner recess in the Bold lowercase-o inverted breve.
            mf = m_invbreve(p, case, center_factor=0.82)
        if p.bold and base_cp == 0x0131 and mark_cps == [0x0311] and m == 0x0311:
            # Open the Bold dotless-i inverted breve without thickening the flag hook below.
            mf = m_invbreve(p, case, center_factor=0.82)
        if (p.bold and p.italic and not p.prop and base_cp == ord('A')
                and mark_cps == [0x030F] and m == 0x030F):
            # Separate the two heavy graves above the narrow apex of Mono Bold Italic A.
            mf = m_dblgrave(p, case, extra_spread=20)
        if (p.bold and p.italic and not p.prop and base_cp == ord('E')
                and mark_cps == [0x030F] and m == 0x030F):
            # Open the double-grave channel above E while keeping both strokes clear of its crown.
            mf = m_dblgrave(p, case, extra_spread=20)
        if (p.bold and p.italic and not p.prop and base_cp == ord('I')
                and mark_cps == [0x030F] and m == 0x030F):
            # Separate the heavy double-grave strokes while retaining their center over Mono I.
            mf = m_dblgrave(p, case, extra_spread=20)
        if (p.bold and p.italic and not p.prop and base_cp == ord('U')
                and mark_cps == [0x030F] and m == 0x030F):
            # Open the Mono Bold Italic U grave channel symmetrically between its shoulder peaks.
            mf = m_dblgrave(p, case, extra_spread=20)
        if p.italic and base_cp == 0x0131 and mark_cps == [0x030F] and m == 0x030F:
            # Sharpen the left grave's low cut above italic i while retaining its flag clearance.
            mf = m_dblgrave(p, case, left_tip_factor=0.65)
        if p.italic and base_cp == ord('o') and mark_cps == [0x030F] and m == 0x030F:
            # Lighten both low ends where the italic grave pair approaches the round shoulder.
            mf = m_dblgrave(p, case, left_tip_factor=0.90, right_tip_factor=0.90)
        if p.bold and base_cp == ord('r') and mark_cps == [0x030F] and m == 0x030F:
            # Taper both Bold grave tips above r while keeping the channel between the wedges open.
            mf = m_dblgrave(p, case, left_tip_factor=0.86, right_tip_factor=0.86)
        if p.italic and base_cp == ord('u') and m == 0x0300:
            # Ease the grave's heavy low tip over italic u without changing other grave fits.
            mf = m_grave(p, case, tip_factor=0.88)
        if p.bold and p.italic and base_cp == ord('y') and mark_cps == [0x0300] and m == 0x0300:
            # Taper the Bold Italic y-grave's low terminal while retaining its centered placement.
            mf = m_grave(p, case, tip_factor=0.88)
        if p.bold and base_cp == ord('a') and mark_cps == [0x0300]:
            # Taper the Bold lowercase-a grave's low terminal without changing its gap or position.
            mf = m_grave(p, case, tip_factor=0.88)
        if p.bold and p.italic and base_cp == ord('a') and mark_cps == [0x0301]:
            # Slim the Bold Italic lowercase-a acute's lower terminal without shifting the mark.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('w') and mark_cps == [0x0301]:
            # Taper the Bold lowercase-w acute's low cut while preserving its position.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('a') and mark_cps == [0x0302]:
            # Open the Bold lowercase-a circumflex notch while centering it over the bowl.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0302]:
            # Deepen the Bold lowercase-e circumflex notch while retaining its bowl clearance.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('Y') and mark_cps == [0x0309]:
            # Open the Bold capital-Y hook's inner turn while keeping the mark centered over the fork.
            mf = m_hook(p, case, inner_turn_factor=0.86)
        if p.bold and base_cp == ord('y') and mark_cps == [0x0309]:
            # Ease the Bold lowercase-y hook inner turn above the heavy descender.
            mf = m_hook(p, case, inner_turn_factor=0.86)
        if p.bold and base_cp == ord('A') and mark_cps == [0x0309]:
            # Smooth the Bold A-hook throat ledge without lowering its cut toward the apex.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if p.bold and base_cp == ord('E') and mark_cps == [0x0309]:
            # Remove the Bold E-hook inner ledge while retaining its hooked silhouette.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0309]:
            # Relieve the Bold e-hook inside turn separately from the eye opening.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if p.bold and base_cp == ord('O') and mark_cps == [0x0309]:
            # Ease the Bold capital O-hook throat while preserving its placement over the round.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if p.bold and base_cp == ord('o') and mark_cps == [0x0309]:
            # Ease the Bold lowercase o-hook throat while preserving its alignment over the oval.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if m == 0x0309 and 'hook_inner_turn_factor' in overrides:
            mf = m_hook(p, case, inner_turn_factor=overrides['hook_inner_turn_factor'])
        if m == 0x0309 and 'hook_lower_cut_factor' in overrides:
            mf = m_hook(p, case, lower_cut_factor=overrides['hook_lower_cut_factor'])
        if p.bold and base_cp == ord('a') and mark_cps == [0x0309]:
            # Open the Bold a-hook inner bend and keep it distinct from a dot-like underside.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('a')
                and mark_cps == [0x0302, 0x0301] and m == 0x0301):
            # Taper the Mono Bold Italic a-circumflex acute tip clear of the roof.
            mf = m_acute(p, case, start_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('e')
                and mark_cps == [0x0302, 0x0301] and m == 0x0301):
            # Slim the Mono Bold Italic e-circumflex acute lower tip beside the roof.
            mf = m_acute(p, case, start_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('O')
                and mark_cps == [0x0302, 0x0301] and m == 0x0301):
            # Taper the Mono Bold Italic O-circumflex acute lower tip beside the roof.
            mf = m_acute(p, case, start_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('o')
                and mark_cps == [0x0302, 0x0301] and m == 0x0301):
            # Taper the Mono Bold Italic o-circumflex acute tip beside the roof.
            mf = m_acute(p, case, start_factor=0.90)
        if (p.bold and base_cp == ord('O')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Refine the Bold O-circumflex grave lower cut while retaining roof clearance.
            mf = m_grave(p, case, tip_factor=0.90)
        if (p.bold and base_cp == ord('o')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Ease the Bold o-circumflex grave tip while retaining clearance from its roof.
            mf = m_grave(p, case, tip_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('o')
                and mark_cps == [0x0302, 0x0309] and m == 0x0309):
            # Relieve the Mono Bold Italic o-hook inner ledge without widening the roof.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('E')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Taper the Mono Bold Italic E-grave low tip clear of the roof edge.
            mf = m_grave(p, case, start_factor=0.90)
        if (p.bold and base_cp in (ord('S'), ord('s'))
                and mark_cps == [0x0301, 0x0307] and m == 0x0301):
            # Open the acute-to-dot interval in Bold S/s without moving either mark.
            mf = m_acute(p, case, terminal_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('a')
                and mark_cps == [0x0302, 0x0300] and m == 0x0302):
            # Refine the Bold Italic a-circumflex left cut facing the heavy grave tip.
            mf = m_circumflex(p, case, left_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('a')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Taper the Bold Italic grave's facing lower cut while preserving the roof gap.
            mf = m_grave(p, case, start_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('e')
                and mark_cps == [0x0302, 0x0300] and m == 0x0302):
            # Ease the Bold Italic e-circumflex left cut facing the grave.
            mf = m_circumflex(p, case, left_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('e')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Taper the Bold Italic e-grave lower cut while preserving the roof gap.
            mf = m_grave(p, case, start_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('A')
                and mark_cps == [0x0302, 0x0309] and m == 0x0309):
            # Slim the Mono Bold Italic capital hook's lower cut beside the roof.
            mf = m_hook(p, case, lower_cut_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('E')
                and mark_cps == [0x0302, 0x0309] and m == 0x0309):
            # Open the Mono Bold Italic E-hook lower end without shifting the roof.
            mf = m_hook(p, case, lower_cut_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('e')
                and mark_cps == [0x0302, 0x0309] and m == 0x0309):
            # Ease the Bold Italic lowercase E-hook inner turn beside the roof.
            mf = m_hook(p, case, inner_turn_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('a')
                and mark_cps == [0x0302, 0x0309] and m == 0x0302):
            # Ease the Mono Bold Italic lowercase circumflex leg facing the hook.
            mf = m_circumflex(p, case, right_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('a')
                and mark_cps == [0x0302, 0x0309] and m == 0x0309):
            # Slim the hook lower cut without pulling it away from the circumflex group.
            mf = m_hook(p, case, lower_cut_factor=0.90)
        if (p.bold and base_cp == ord('A')
                and mark_cps == [0x0306, 0x0309] and m == 0x0309):
            # Open the Bold capital hook's lower turn above the shallow breve cup.
            mf = m_hook(p, case, lower_cut_factor=0.90)
        if (p.bold and p.italic and base_cp == ord('a')
                and mark_cps == [0x0306, 0x0309] and m == 0x0309):
            # Refine the Bold Italic lowercase hook's inner turn above the deeper cup.
            mf = m_hook(p, case, lower_cut_factor=0.90)
        if (p.bold and not p.italic and not p.prop and base_cp == ord('A')
                and mark_cps == [0x0302, 0x0300] and m == 0x0300):
            # Taper the Mono Bold grave's narrow end clear of the left roof slope.
            mf = m_grave(p, case, start_factor=0.90)
        if (p.bold and p.italic and not p.prop and base_cp == ord('a')
                and mark_cps == [0x0306, 0x0301] and m == 0x0301):
            # Taper the Mono Bold Italic acute lower tip clear of the breve's right edge.
            mf = m_acute(p, case, start_factor=0.90)
        if (p.italic and base_cp == ord('a')
                and mark_cps == [0x0306, 0x0300] and m == 0x0300):
            # Taper the italic grave's lower cut beside the breve turn, keeping its upper cut flat.
            mf = m_grave(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0300]:
            # Ease the Bold lowercase-e grave low tip while preserving its placement over the opened eye.
            mf = m_grave(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0301]:
            # Taper the Bold lowercase-e acute's low end without shifting the mark.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('o') and mark_cps == [0x0300]:
            # Refine the Bold lowercase-o grave's blunt tip without shifting its optical center.
            mf = m_grave(p, case, tip_factor=0.88)
        if (p.bold and base_cp == ord('o') and mark_cps == [0x0304, 0x0300]
                and m == 0x0300):
            # Taper the Bold grave over macron while preserving the tilted-o crown clearance.
            mf = m_grave(p, case, start_factor=0.90)
        if (p.bold and base_cp == ord('o') and mark_cps == [0x0304, 0x0301]
                and m == 0x0301):
            # Open the Bold acute tip above the bar without changing its rise or the o crown.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('o') and mark_cps == [0x0302]:
            # Open the Bold lowercase-o circumflex notch without changing its bowl clearance.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('u') and m == 0x0301:
            # Taper the bold acute's lower point between u's flags, keeping its Regular form intact.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('r') and mark_cps == [0x0301]:
            # Thin the Bold r acute's lower point without shifting it toward the terminal ball.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('O') and mark_cps == [0x0301]:
            # Sharpen the Bold capital-O acute's lower point without moving its placement.
            mf = m_acute(p, case, start_factor=0.84)
        if p.bold and p.italic and base_cp == 0x00D8 and mark_cps == [0x0301]:
            # Keep the Bold Italic slashed-O acute clear of the upper slash wedge.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == 0x00F8 and mark_cps == [0x0301]:
            # Lighten the Bold slashed-o acute where it crowds the upper slash wedge.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('C') and mark_cps == [0x0301]:
            # Slim the Bold C acute's lower tip while preserving the rise over its curved crown.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('G') and mark_cps == [0x0301]:
            # Taper the Bold G acute's lower end while preserving the opening above the cap spur.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('N') and mark_cps == [0x0300]:
            # Sharpen the Bold N grave's low tip while retaining its centered placement above the cap.
            mf = m_grave(p, case, start_factor=0.90)
        if p.bold and p.italic and base_cp == ord('g') and mark_cps == [0x0301]:
            # Narrow the Bold Italic g acute's low tip beside the flag without shifting the mark.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and p.italic and base_cp == ord('n') and mark_cps == [0x0300]:
            # Taper the Bold Italic n grave low tip clear of its flag without moving the mark.
            mf = m_grave(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('c') and mark_cps == [0x0301]:
            # Match the Bold c acute's lower point to the narrow italic terminal.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('E') and mark_cps == [0x0304, 0x0300] and m == 0x0300:
            # Taper the low grave end without moving it toward the macron.
            mf = m_grave(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0304, 0x0300] and m == 0x0300:
            # Taper the lowercase grave end clear of the macron and narrow eye.
            mf = m_grave(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0304, 0x0301] and m == 0x0301:
            # Slim the lower acute wedge above the narrow eye without moving the mark.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('C') and mark_cps == [0x0307]:
            # Lighten the Bold C dot without moving its center over the open bowl.
            mf = m_dot(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('b') and mark_cps == [0x0307]:
            # Reduce the Bold b dot head while preserving its gap above the pointed flag.
            mf = m_dot(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('Z') and mark_cps == [0x0307]:
            # Match the Bold Z dot's optical weight to capital C dot, keeping its height fixed.
            mf = m_dot(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('h') and mark_cps == [0x0307]:
            # Reduce the Bold h dot beside the short flag without shifting its anchor.
            mf = m_dot(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('Z') and mark_cps == [0x030C]:
            # Open the Bold Z caron notch without tilting it off the cap bar.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('A') and mark_cps == [0x030C]:
            # Deepen the Bold A caron notch while keeping the accent centered over the apex.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('a') and mark_cps == [0x030C]:
            # Slim the Bold lowercase-a caron's heavy lower point above the bowl.
            mf = m_caron(p, case, weight_factor=0.90)
        if p.bold and base_cp == ord('z') and mark_cps == [0x030C]:
            # Slim the Bold lower-z caron legs while keeping the V tips visible.
            mf = m_caron(p, case, weight_factor=0.90)
        if p.bold and base_cp == ord('z') and mark_cps == [0x0301]:
            # Sharpen the Bold z acute's lower tip without moving its established placement.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('z') and mark_cps == [0x0307]:
            # Match the Bold lowercase z dot's weight to c dot without reducing beak clearance.
            mf = m_dot(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('C') and mark_cps == [0x030C]:
            # Lengthen the Bold C caron's inner V while keeping its tips and attachment fixed.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('E') and mark_cps == [0x030C]:
            # Open the Bold capital-E caron's inner angle while preserving its centering.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('G') and mark_cps == [0x030C]:
            # Widen the Bold G caron V while keeping its point height and placement fixed.
            mf = m_caron(p, case, span_factor=1.10)
        if p.bold and base_cp == ord('H') and mark_cps == [0x030C]:
            # Deepen the Bold H caron while retaining white above both cap serifs.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('g') and mark_cps == [0x030C]:
            # Deepen the Bold g caron notch while keeping its point and visual alignment fixed.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('e') and mark_cps == [0x030C]:
            # Deepen the Bold lowercase-e caron point so it stays distinct over the eye.
            mf = m_caron(p, case, height_factor=1.14)
        if p.bold and base_cp == 0x0292 and mark_cps == [0x030C]:
            # Open the Bold lowercase-ezh caron V while keeping its attachment to the base fixed.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('N') and mark_cps == [0x030C]:
            # Deepen the N caron V while keeping the accent centered over the open span.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('n') and mark_cps == [0x030C]:
            # Slim the n caron point to retain white over the high shoulder.
            mf = m_caron(p, case, weight_factor=0.90)
        if p.bold and p.italic and base_cp == ord('k') and mark_cps == [0x030C]:
            # Slim the Bold Italic k caron point above the inclined flag.
            mf = m_caron(p, case, weight_factor=0.90)
        if p.bold and base_cp == ord('R') and mark_cps == [0x030C]:
            # Deepen the Bold capital-R caron notch while preserving its crown gap.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('r') and mark_cps == [0x030C]:
            # Deepen the Bold lowercase-r caron notch without shifting it toward the ball.
            mf = m_caron(p, case, height_factor=1.14)
        if p.bold and base_cp == ord('S') and mark_cps == [0x0301]:
            # Taper the blunt lower cut of the Bold capital-S acute while keeping its rise.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('s') and mark_cps == [0x0301]:
            # Slim the lower end of the Bold s acute before it sits over the round crown.
            mf = m_acute(p, case, start_factor=0.84)
        if p.bold and base_cp == ord('S') and mark_cps == [0x0302]:
            # Open the Bold capital-S circumflex notch while retaining its sharp outer ridge.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('s') and mark_cps == [0x0302]:
            # Open the Bold lowercase-s circumflex notch without crowding its crown.
            mf = m_circumflex(p, case, weight_factor=0.86)
            if p.italic:
                # Slim the right leg in Bold Italic where the narrow notch is most visible.
                mf = m_circumflex(p, case, weight_factor=0.86, right_factor=0.90)
        if p.bold and base_cp == ord('S') and mark_cps == [0x030C]:
            # Deepen the Bold S caron notch while keeping the accent optically centered.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('s') and mark_cps == [0x030C]:
            # Deepen the Bold s caron point while preserving its crown clearance.
            mf = m_caron(p, case, height_factor=1.14)
        if p.bold and base_cp == ord('S') and mark_cps == [0x030C, 0x0307] and m == 0x030C:
            # Retain the deeper Bold S caron notch in its stacked-dot form.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('s') and mark_cps == [0x030C, 0x0307] and m == 0x030C:
            # Deepen the Bold s caron point beneath the stacked dot.
            mf = m_caron(p, case, height_factor=1.14)
        if p.bold and base_cp == ord('T') and mark_cps == [0x030C]:
            # Deepen the Bold T caron notch while keeping both ends above the top bar.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('W') and mark_cps == [0x0302]:
            # Lighten the Bold W roof so its central peak remains visible beneath it.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('w') and mark_cps == [0x0302]:
            # Open the Bold lowercase-w circumflex underside above the narrow middle valley.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('Z') and mark_cps == [0x0302]:
            # Deepen the Bold Z circumflex notch while preserving its cap-bar and diagonal gaps.
            mf = m_circumflex(p, case, height=120)
        if p.bold and base_cp == ord('z') and mark_cps == [0x0302]:
            # Give the Bold z circumflex a deeper point without widening the narrow roof.
            mf = m_circumflex(p, case, height=168)
            if p.italic:
                # Slim the right roof leg where Bold Italic thickens above the valley.
                mf = m_circumflex(p, case, weight_factor=0.86, right_factor=0.90)
        if p.bold and base_cp == ord('y') and mark_cps == [0x0302]:
            # Deepen the Bold y circumflex notch without lowering its shoulders over the fork.
            mf = m_circumflex(p, case, height=165)
        if p.bold and base_cp == ord('U') and mark_cps == [0x0301]:
            # Taper the Bold capital-U acute's lower end without shifting it between the serifs.
            mf = m_acute(p, case, start_factor=0.88)
        if (p.bold and base_cp == ord('U') and mark_cps == [0x0303, 0x0301]
                and m == 0x0301):
            # Taper only the low end of the stacked Bold U acute above the wave.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('L') and mark_cps == [0x0301]:
            # Taper the Bold L acute's lower tip while keeping its upright alignment fixed.
            mf = m_acute(p, case, start_factor=0.88)
        if p.bold and base_cp == ord('N') and mark_cps == [0x0301]:
            # Taper the Bold N acute's lower end without shifting its diagonal center.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('N') and mark_cps == [0x0326]:
            # Reduce the Bold N comma's visual mass beside its broad lower serif.
            mf = scale(mf, 0.93, 300, 0, 300, 0)
        if p.bold and base_cp == ord('s') and mark_cps == [0x0326]:
            # Taper only the Bold s-comma tail while keeping its ball and optical position.
            mf = m_comma_below(p, case, tail_factor=0.92)
        if p.bold and p.italic and base_cp == ord('n') and mark_cps == [0x0301]:
            # Sharpen the Bold Italic n acute's lower cut while retaining flag clearance.
            mf = m_acute(p, case, start_factor=0.90)
        if p.bold and base_cp == ord('u') and m == 0x0302:
            # Refine u's heavy bold circumflex right leg without lowering its roof.
            mf = m_circumflex(p, case, right_factor=0.90)
        if p.bold and base_cp == ord('E') and mark_cps == [0x0302]:
            # Open the Bold E-circumflex notch while keeping both roof legs centered.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0302, 0x0303]:
            # Lighten the wave facing the lowercase roof without lowering its ridge.
            if m == 0x0303:
                mf = m_tilde(p, case, weight_factor=0.90)
        if p.bold and base_cp == ord('I') and mark_cps == [0x0302]:
            # Ease the Bold capital-I circumflex's inner notch without narrowing its roof.
            mf = m_circumflex(p, case, right_factor=0.88)
        if p.bold and base_cp == ord('U') and mark_cps == [0x0302]:
            # Balance the Bold capital-U circumflex legs while keeping its roof centered.
            mf = m_circumflex(p, case, right_factor=0.88)
        if p.bold and base_cp == ord('H') and mark_cps == [0x0302]:
            # Open the Bold H circumflex notch while keeping the roof over both stems.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('h') and mark_cps == [0x0302]:
            # Slim the Bold h circumflex right leg without crowding its italic flag clearance.
            mf = m_circumflex(p, case, right_factor=0.90)
        if p.bold and p.italic and base_cp == ord('h') and mark_cps == [0x030C]:
            # Slim the Bold Italic h caron lower right point beside the rising flag edge.
            mf = m_caron(p, case, right_factor=0.90)
        if p.bold and base_cp == ord('J') and mark_cps == [0x0302]:
            # Open the Bold J circumflex notch while preserving hook-terminal clearance.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('O') and mark_cps == [0x0302]:
            # Open the Bold capital-O circumflex notch while retaining bowl clearance.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp == ord('O') and mark_cps == [0x030C]:
            # Deepen the Bold O caron V without lowering its point toward the crown.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == ord('o') and mark_cps == [0x030C]:
            # Deepen the Bold o caron V while keeping its inner tip fixed above the bowl.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp == 0x0237 and mark_cps == [0x030C]:
            # Deepen the Bold j-caron notch without moving the dotless-j base.
            mf = m_caron(p, case, height_factor=1.10)
        if p.prop and base_cp == ord('I') and mark_cps == [0x030C]:
            # Keep the proportional I caron within its serif width and centered over the stem.
            mf = scale(mf, 0.90, 300, 0, 300, 0)
        if p.bold and base_cp in (ord('i'), 0x0131) and mark_cps == [0x030C]:
            # Lighten the Bold i caron so its inner notch survives without raising it over the flag.
            mf = m_caron(p, case, weight_factor=0.90)
        if p.bold and base_cp in (ord('U'), ord('u')) and mark_cps == [0x030C]:
            # Open the Bold U/u caron notch while retaining its center and point height.
            mf = m_caron(p, case, height_factor=1.10)
        if p.bold and base_cp in (ord('G'), ord('g')) and mark_cps == [0x0302]:
            # Open the Bold G/g circumflex roof notch without shifting its placement.
            mf = m_circumflex(p, case, weight_factor=0.86)
        if p.bold and base_cp in (ord('U'), ord('u')) and m == 0x0306:
            # Give capital U a deeper arc and lowercase u a shallower floor in Bold.
            mf = m_breve(p, case, center_factor=0.35 if case else 0.62)
        if p.bold and base_cp == ord('A') and mark_cps == [0x0306]:
            # Give the cap A breve a visible bowl over its level apex.
            mf = m_breve(p, case, center_factor=0.60)
        if (p.bold and base_cp == ord('A')
                and mark_cps == [0x0323, 0x0306] and m == 0x0306):
            # Deepen the Bold A-breve floor over dot-below without changing its endpoints.
            mf = m_breve(p, case, center_factor=0.45)
        if (p.bold and not p.italic and base_cp == ord('A')
                and mark_cps == [0x0306, 0x0301] and m == 0x0306):
            # Refine the cap breve's right rim below the acute without widening the stack.
            mf = m_breve(p, case, center_factor=0.60, right_tip_factor=0.90)
        if p.bold and base_cp == ord('a') and mark_cps == [0x0306]:
            # Round the Bold lowercase-a breve's short inner flat without moving its endpoints.
            mf = m_breve(p, case, center_factor=0.60)
        if p.bold and base_cp == ord('E') and mark_cps == [0x0306]:
            # Deepen the Bold capital-E breve cup without lowering its endpoints.
            mf = m_breve(p, case, center_factor=0.42)
        if p.bold and base_cp == ord('I') and mark_cps == [0x0306]:
            # Raise the Bold capital-I breve crown while keeping it centered over the narrow stem.
            mf = m_breve(p, case, center_factor=0.60)
        if p.bold and base_cp == 0x0131 and mark_cps == [0x0306]:
            # Deepen the Bold i breve arch while keeping its ends balanced over the flag.
            mf = m_breve(p, case, center_factor=0.62)
        if p.bold and base_cp == ord('e') and mark_cps == [0x0306]:
            # Round the Bold lowercase-e breve floor while keeping its ends and placement.
            mf = m_breve(p, case, center_factor=0.46)
        if p.bold and base_cp == ord('G') and mark_cps == [0x0326]:
            # Taper G-comma-below's ball-to-tail transition without moving its head.
            mf = m_comma_below(p, case, shoulder=0.05)
        if p.bold and base_cp == ord('K') and mark_cps == [0x0326]:
            # Slim the Bold K-comma's wedge junction while keeping it clear of both feet.
            mf = m_comma_below(p, case, shoulder=0.05)
        if p.bold and base_cp == ord('K') and mark_cps == [0x0323]:
            # Leave a clean white interval around the Bold K dot and diagonal foot wedge.
            mf = m_dotbelow(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('k') and mark_cps == [0x0323]:
            # Keep the Bold k dot clear of the lower hook without moving it toward the flag.
            mf = m_dotbelow(p, case, size_factor=0.90)
        if p.bold and base_cp == ord('g') and mark_cps == [0x0312]:
            # Slim the turned g comma's upper transition while preserving its ear clearance.
            mf = m_commaabove(p, case, shoulder=0.12)
        if p.bold and base_cp == ord('G') and mark_cps == [0x0306]:
            # Curve the Bold capital-G breve floor without moving it toward the crown.
            mf = m_breve(p, case, center_factor=0.42)
        if p.bold and base_cp == ord('g') and mark_cps == [0x0306]:
            # Deepen the Bold lowercase-g breve turn while keeping the ear clear.
            mf = m_breve(p, case, center_factor=0.46)
        if p.bold and base_cp == ord('O') and mark_cps == [0x0306]:
            # Restore a continuous cup inside the Bold capital-O breve.
            mf = m_breve(p, case, center_factor=0.42)
        if p.bold and base_cp == ord('o') and mark_cps == [0x0306]:
            # Ease the Bold lowercase-o breve floor above the narrow counter.
            mf = m_breve(p, case, center_factor=0.46)
        if (m == 0x0308 and p.bold and base_cp == 0x03B9 and top_marks == [0x0308]):
            mf = m_dieresis(p, case, 0.9)
        if (m == 0x0308 and p.bold and base_cp == 0x03C5 and top_marks == [0x0308]):
            mf = m_dieresis(p, case, 0.9)
        if (m == 0x0307 and p.bold and p.italic and base_cp == ord('a')
                and top_marks == [0x0307, 0x0304]):
            # Lighten only the lower dot in Bold Italic a-dot-macron; retain the tier spacing.
            mf = m_dot(p, case, size_factor=0.88)
        if m == 0x0308 and p.bold and base_cp == ord('E') and mark_cps == [0x0308]:
            # Match the Bold capital diaeresis dots more closely to E's stroke color.
            mf = m_dieresis(p, case, size_factor=0.84)
        if m == 0x0308 and p.bold and base_cp == ord('H') and mark_cps == [0x0308]:
            # Open the Bold H diaeresis pair while keeping both dots centered over the uprights.
            mf = m_dieresis(p, case, size_factor=0.90)
        if m == 0x0308 and p.bold and base_cp == ord('h') and mark_cps == [0x0308]:
            # Keep the Bold h diaeresis pair centered over the ascender, clear of the shoulder.
            mf = m_dieresis(p, case, size_factor=0.90)
        if (p.bold and base_cp == 0x0131 and prev == 0x0308 and m == 0x0301):
            # Lighten the acute tier in bold i-diaeresis stacks without thinning the dots.
            mf = m_acute(p, case, bold_top_factor=0.86)
        if p.prop and base_cp == 0x0131 and m == 0x0302:
            # Keep the circumflex proportionate to narrow i without changing its height.
            mf = resample(mf, 0.9, 1.0, 300, 0, 300, 0)
        if att == 'top':
            if m == 0x0303 and 'tilde_span_factor' in overrides:
                # Narrow a composite-local tilde symmetrically while preserving its full rise.
                mf = scale(mf, overrides['tilde_span_factor'], 1.0, 300, 0, 300, 0)
            if compact_u_tilde_acute and m == 0x0303:
                mf = resample(mf, 1.0, 0.82, 300, 0, 300, 0)
            if compact_o_dot_macron and m == 0x0307:
                mf = scale(mf, 0.6, 300, 0, 300, 0)
            if compact_lower_o_dot_macron and m == 0x0307:
                # Keep the Bold dot visibly lighter than the lowercase eye.
                mf = scale(mf, 0.82, 300, 0, 300, 0)
            if compact_o_dot_macron and m == 0x0304:
                # Thin only the lower edge of the Bold macron so the centered dot has more air.
                top = bbox(mf)[3]
                mf = resample(mf, 1.0, 0.75, 300, top, 300, top)
            if regular_o_dot_macron and m == 0x0307:
                mf = scale(mf, 0.75, 300, 0, 300, 0)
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
                    if (base_cp == ord('A') and mark_cps == [0x0302, 0x0301]
                            and p.italic and not p.prop):
                        # Give the Mono Italic acute more room beside the circumflex roof.
                        dx += 24 if p.bold else 12
                    if (base_cp == ord('E') and mark_cps == [0x0302, 0x0301]
                            and p.italic and not p.prop):
                        # Open the acute-to-roof interval in both Mono Italic E forms.
                        dx += 24 if p.bold else 12
                    if (p.bold and p.italic and not p.prop and base_cp == ord('A')
                            and mark_cps == [0x0302, 0x0309]):
                        # Fit the Mono Bold Italic hook farther right so the roof reads separately.
                        dx += 24
                else:
                    dx = tx - hw - mb[2]
                ybase = y - ph - STACK_GAP * (0.8 if case else 1.0) + ph * 0.42
                if base_cp == ord('A') and mark_cps == [0x0302, 0x0303] and m == 0x0303:
                    # Lift the A tilde tier to restore a separate circumflex ridge.
                    ybase += 24 if p.bold else 16
                dx = min(max(dx, 8 - mb[0]), 592 - mb[2])
                out = U(out, shift(ms, dx, ybase))
                prev = m
                continue
            if prev is not None and kind == 'uc':
                # compact second-level marks on capitals so stacks stay inside the line
                mf = scale(mf, 0.7 if (compact_u_dia_caron or compact_i_dia_acute) else 0.8,
                           300, 0, 300, 0)
                y -= STACK_GAP * 0.45
                if (p.bold and base_cp == ord('A')
                        and mark_cps == [0x0306, 0x0303] and m == 0x0303):
                    # Lift the Bold A tilde above the breve cup without changing the cup tips.
                    y += 24
                if base_cp == ord('A') and mark_cps == [0x0302, 0x0303] and m == 0x0303:
                    # Lift the A tilde tier to restore a separate circumflex ridge.
                    y += 24 if p.bold else 16
                if base_cp == ord('E') and mark_cps == [0x0302, 0x0303] and m == 0x0303:
                    # Lift the E tilde tier clear of the circumflex peak.
                    y += 24 if p.bold else 16
                if compact_o_dot_macron:
                    y += 52
                if regular_o_dot_macron:
                    y += 55
                if italic_o_dot_macron:
                    # Give the dot and macron a full optical interval in light italics.
                    y += 55
            if (p.bold and base_cp in (ord('S'), ord('s'))
                    and mark_cps == [0x030C, 0x0307] and m == 0x0307):
                # Slim the Bold stacked-carons' upper dot so it clears the V channel.
                mf = scale(mf, 0.90, 300, 0, 300, 0)
            mb = bbox(mf)
            dxm = tx - 300
            if p.bold and base_cp == ord('r') and mark_cps == [0x0307] and m == 0x0307:
                # Keep the r dot centered on its shoulder while opening the gap to the terminal ball.
                dxm -= 24
            if base_cp == 0x017F and mark_cps == [0x0307] and m == 0x0307:
                # Center the dot over the ascender rather than the hooked crown and terminal ball.
                dxm -= 90
            if base_cp == ord('E') and mark_cps == [0x0300]:
                # Center the grave over E's full upper arm rather than the stem alone.
                dxm += 24
            if base_cp == ord('O') and m == 0x0300:
                dxm += overrides.get('grave_dx', 0)
            if base_cp == ord('k') and mark_cps == [0x0301]:
                # Center the acute over k's upper branch rather than its ascender flag.
                dxm += 24
            if p.bold and base_cp == ord('h') and mark_cps == [0x0308]:
                dxm -= 32
            if p.prop and base_cp == ord('I') and mark_cps == [0x0300]:
                # Keep the grave's low tip over the narrow proportional capital I.
                dxm -= 24
            if p.italic and base_cp in (ord('i'), 0x0131) and m == 0x0300:
                # Keep the italic grave's low tip clear of the i flag.
                dxm -= 24
            if p.italic and base_cp == ord('u') and mark_cps == [0x0304] and m == 0x0304:
                # Keep the italic macron's sheared right end clear of u's inclined flag.
                dxm -= 12
            if p.bold and p.italic and base_cp == 0x0131 and m == 0x0301:
                # Open the Bold Italic acute's low-end clearance to the raised i flag.
                dxm -= 24
            if p.bold and base_cp == ord('a') and mark_cps == [0x0302] and m == 0x0302:
                # Center the Bold lowercase-a circumflex over the bowl, clear of the terminal.
                dxm -= 24
            if p.italic and base_cp == ord('a') and mark_cps == [0x030C]:
                # Move the italic lowercase-a caron off the right shoulder while retaining the gap.
                dxm -= 18
            if p.italic and base_cp == ord('a') and mark_cps == [0x030F]:
                # Keep the right grave above a's flag while preserving the two accent channels.
                dxm -= 24
            if p.italic and base_cp == ord('a') and mark_cps == [0x0311]:
                # Keep the inverted breve clear of the italic lowercase-a right edge.
                dxm -= 18
            if greek_iota_dia_acute and prev == 0x0308 and m == 0x0301:
                y += 25
            if m == 0x0303 and 0x031B in mark_cps:
                dxm -= 30
            if mb is not None:
                dxm = min(max(dxm, 12 - mb[0]), 588 - mb[2])
            out = U(out, shift(mf, dxm, y))
            mh = (mb[3] - mb[1]) if mb else 0
            y += mh + STACK_GAP * (0.8 if case else 1.0)
            prev = m
        elif att == 'bottom':
            bx, by = A['bottom']
            if base_cp == ord('E') and mark_cps == [0x0323] and m == 0x0323:
                # Center E's dot below the lower arm rather than the upright stem.
                bx += 40
            if (p.italic and not p.bold and not p.prop and base_cp == ord('W')
                    and mark_cps == [0x0323] and m == 0x0323):
                # Preserve W's center while shrinking the Mono Italic lower dot clear of both legs.
                mf = m_dotbelow(p, case, size_factor=0.90)
            if p.italic and not p.prop and base_cp == ord('y') and mark_cps == [0x0323] and m == 0x0323:
                # Move the Mono italic y dot clear of the descending diagonal.
                bx += 24
            extra_gap = int(overrides.get('bottom_gap', 0))
            if base_cp == ord('e') and mark_cps == [0x0323] and m == 0x0323:
                # Separate the lower dot from the lowercase-e bowl without changing its width.
                extra_gap = max(extra_gap, 20)
            if (not p.bold and base_cp == ord('E')
                    and mark_cps == [0x0323] and m == 0x0323):
                # Open the light E-foot interval above its lower dot.
                extra_gap = max(extra_gap, 20)
            if p.bold and not p.italic and base_cp == ord('a') and mark_cps == [0x0323]:
                # Give the upright Bold a-dot-below a fuller bowl-to-dot channel.
                extra_gap = max(extra_gap, 20)
            if (p.bold and not p.italic and base_cp == ord('a')
                    and mark_cps == [0x0323, 0x0302] and m == 0x0323):
                # Open the upright Bold circumflex-a bowl above its lower dot.
                extra_gap = max(extra_gap, 20)
            if (p.bold and base_cp == ord('a')
                    and mark_cps == [0x0323, 0x0306] and m == 0x0323):
                # Move the Bold breve-a dot below the upright foot while preserving the cup.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('n') and m == 0x0326:
                # Lower the Bold n comma to keep it distinct from the two feet.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('r') and m == 0x0326:
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('t') and m == 0x0326:
                # Keep the Bold t comma clear of the bend and heavy terminal ball.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('i') and m == 0x0330:
                # Keep the below wave clear of the compact i foot and its italic hook.
                extra_gap = max(extra_gap, 24)
            if p.bold and base_cp == ord('b') and mark_cps == [0x0323] and m == 0x0323:
                # Open the Bold b dot below its bowl and clear the low serif tail.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('D') and mark_cps == [0x0323] and m == 0x0323:
                # Preserve a clear gap between the Bold D foot and its lower dot.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('D') and mark_cps == [0x032D] and m == 0x032D:
                # Keep the Bold D bottom line clear above the below-circumflex peak.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('H') and mark_cps == [0x032E] and m == 0x032E:
                # Keep the Bold H below-breve tips clear of the baseline serifs.
                extra_gap = max(extra_gap, 8)
            if p.bold and base_cp == ord('E') and mark_cps == [0x032D] and m == 0x032D:
                # Open the Bold E baseline above its below-circumflex peak.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp in (ord('T'), ord('t')) and mark_cps == [0x032D] and m == 0x032D:
                # Separate the Bold T/t below-circumflex roof from the lower contour.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp in (ord('U'), ord('u')) and mark_cps == [0x0330] and m == 0x0330:
                # Keep the Bold U/u below-tilde wave distinct from the bowl.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('d') and mark_cps == [0x032D] and m == 0x032D:
                # Keep the Bold d circumflex below clear of the lower bowl and italic hook.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('d') and mark_cps == [0x0331] and m == 0x0331:
                # Keep the Bold d bar clear beneath the bowl and italic return.
                extra_gap = max(extra_gap, 20)
            if (p.bold and not p.prop and base_cp == ord('l')
                    and mark_cps == [0x0331] and m == 0x0331):
                # Separate the Bold Mono l bar from the hooked ending.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('t') and mark_cps == [0x0331] and m == 0x0331:
                # Keep the Bold t bar clear beneath the returning heel.
                extra_gap = max(extra_gap, 20)
            if (p.bold and not p.prop and base_cp == ord('l')
                    and mark_cps == [0x0323, 0x0304] and m == 0x0323):
                # Open the Bold Mono l dot below without moving its macron.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('E') and mark_cps == [0x0330] and m == 0x0330:
                # Separate the Bold E tilde crest from the flat bottom serif.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('d') and mark_cps == [0x0323] and m == 0x0323:
                # Separate the Bold d dot from the low, nearly flat bowl.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('m') and mark_cps == [0x0323] and m == 0x0323:
                # Open the Bold m dot gap without changing its center under the arches.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('z') and mark_cps == [0x0331] and m == 0x0331:
                # Protect the Bold z underline from its heavy lower beaked arm.
                extra_gap = max(extra_gap, 20)
            if p.bold and p.italic and base_cp == ord('b') and mark_cps == [0x0331] and m == 0x0331:
                # Keep the Bold Italic b line clear of the heavy lower bowl.
                extra_gap = max(extra_gap, 20)
            if base_cp == ord('U') and 0x031B in mark_cps and m == 0x0323:
                # Increase the lower-dot gap below U-horn without shifting its center.
                extra_gap = max(extra_gap, 20)
            if base_cp == ord('Y') and mark_cps == [0x0323] and m == 0x0323:
                # Keep the Y dot distinct from the flat foot without changing its centering.
                extra_gap = max(extra_gap, 20)
            if base_cp in (ord('S'), ord('s')) and mark_cps == [0x0323] and m == 0x0323:
                # Separate the S/s dot from the low overshoot and heavy lower turn.
                extra_gap = max(extra_gap, 20)
            if (p.bold and base_cp in (ord('S'), ord('s'))
                    and mark_cps == [0x0323, 0x0307] and m == 0x0323):
                # Balance the lower dot gap in Bold stacked S/s forms.
                extra_gap = max(extra_gap, 20)
            if base_cp in (ord('T'), ord('t')) and mark_cps == [0x0323] and m == 0x0323:
                # Clear the T/t dot from the cap foot and curved lowercase heel.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp in (ord('V'), ord('v')) and mark_cps == [0x0323] and m == 0x0323:
                # Open the Bold V/v point-to-dot gap without shifting the dot off axis.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('U') and mark_cps == [0x0324] and m == 0x0324:
                # Keep the Bold U diaeresis-below dots clear of its rounded floor.
                extra_gap = max(extra_gap, 20)
            if (p.bold and p.italic and base_cp == ord('u')
                    and mark_cps == [0x0324] and m == 0x0324):
                # Open the Bold Italic u left-dot gap without shifting the pair sideways.
                extra_gap = max(extra_gap, 20)
            if p.italic and base_cp == ord('n') and mark_cps == [0x0323] and m == 0x0323:
                # Clear the italic n dot from the compact returning exit.
                extra_gap = max(extra_gap, 20)
            if p.bold and base_cp == ord('u') and 0x031B in mark_cps and m == 0x0323:
                # Balance the dot gap under Bold u-horn against its italic hook.
                extra_gap = max(extra_gap, 20)
            if extra_gap:
                # Make room for the lower placement within the font's descent.
                top = bbox(mf)[3]
                if p.bold and base_cp == ord('r') and m == 0x0326:
                    mf = resample(mf, 1.0, 0.85, 300, top, 300, top)
            out = U(out, shift(mf, bx - 300, by - BOTTOM_GAP + 30 - extra_gap))
        elif att == 'cedilla':
            bx, by = overrides.get('cedilla', A['bottom'])
            out = U(out, shift(mf, bx - 300, by))
        elif att == 'ogonek':
            ox, oy = overrides.get('ogonek', A['ogonek'])
            if (p.bold and base_cp == ord('o') and m == 0x0328
                    and mark_cps in ([0x0328], [0x0328, 0x0304])):
                # Carry the heavy lowercase-o ogonek root into the oval and ease its entry.
                ox -= 14
                mf = m_ogonek(p, root_factor=0.92)
            if (p.prop and not p.bold and base_cp == ord('O') and m == 0x0328
                    and mark_cps in ([0x0328], [0x0328, 0x0304])):
                # Bring the light proportional O-ogonek root into the oval on both stacked forms.
                oy += 30
            out = U(out, shift(mf, ox - 300, oy))
        elif att == 'horn':
            hx, hy = A['horn']
            if m == 0x031B and 'horn_root_factor' in overrides:
                mf = m_horn(p, case, root_factor=overrides['horn_root_factor'])
            inset = overrides.get('horn_inset', 90 if p.prop and base_cp == ord('O') else 30)
            out = SU(out, shift(mf, hx - 300 - inset, hy - 40 - (20 if kind == 'uc' else 0)), 8)
    return out








