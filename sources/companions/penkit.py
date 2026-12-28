"""Shared helpers for the hand-drawn letters: turn a list of M/L/C operations into a TrueType glyph.

Every cubic is cut where its tangent is level or upright, so each extreme is an on-curve point (TrueType
practice, and a hard fault in check_outline.py otherwise); then Cu2QuPen makes quadratics within 1 unit.
"""
import math

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def split(p0, c1, c2, p3):
    """[(c1, c2, p3), ...]: the cubic cut at every interior point where its tangent is level or upright."""
    ts = []
    for k in (0, 1):
        a = -p0[k] + 3 * c1[k] - 3 * c2[k] + p3[k]
        b = 2 * (p0[k] - 2 * c1[k] + c2[k])
        c = c1[k] - p0[k]
        if abs(a) < 1e-9:
            roots = [-c / b] if abs(b) > 1e-9 else []
        else:
            d = b * b - 4 * a * c
            roots = [] if d < 0 else [(-b + s * math.sqrt(d)) / (2 * a) for s in (1, -1)]
        ts += [t for t in roots if 0.03 < t < 0.97]
    if not ts:
        return [(c1, c2, p3)]
    t = min(ts)
    lerp = lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    a, b, c = lerp(p0, c1), lerp(c1, c2), lerp(c2, p3)
    d, e = lerp(a, b), lerp(b, c)
    m = lerp(d, e)
    return [(a, d, m)] + split(m, e, c, p3)


def glyph(contours):
    """contours: lists of ('M', p), ('L', p), ('C', c1, c2, p). Returns a quadratic TTGlyph."""
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, max_err=1.0, reverse_direction=False)
    for c in contours:
        cur = tuple(round(v) for v in c[0][1])             # the start rounded as the ends are, or the start is stored twice
        q.moveTo(cur)
        for op, *p in c[1:]:
            if op == 'L':
                q.lineTo(p[0])
            else:
                for c1, c2, p3 in split(cur, *p):
                    q.curveTo(*(tuple(round(v) for v in pt) for pt in (c1, c2, p3)))
            cur = p[-1]
        q.closePath()
    return pen.glyph()
