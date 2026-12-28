"""Drawing kit for the redesigned companions: glyphs are authored as cubic Bezier outlines.

A contour is a list: a start point followed by segments; (x, y) is a line, (x1, y1, x2, y2, x, y) a
cubic. A Shape collects contours with boolean union / difference (Skia path ops), is sheared for the
italics, gets on-curve points at every horizontal and vertical extreme, and is converted once to
TrueType quadratics. Nothing is traced from a raster.
"""
import math
import os
import sys

try:
    import pathops  # noqa: E402     (skia-pathops, see requirements.txt)
except ImportError:                   # fall back to the copy in a Font Bakery environment, if there is one
    sys.path.append(os.path.expanduser('~/fontbakery-venv/Lib/site-packages'))
    import pathops  # noqa: E402
from fontTools.pens.cu2quPen import Cu2QuPen  # noqa: E402
from fontTools.pens.recordingPen import RecordingPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from tidy import tidy  # noqa: E402

TAN = math.tan(math.radians(10))
SHEAR_Y = 260          # shear pivot: the middle of the x-height
K = 0.5523             # circle


class P:
    """Weight and proportion parameters of one face. style: R, B, I, BI."""

    def __init__(self, style='R', mono=False):
        self.style = style
        self.mono = mono
        self.bold = style in ('B', 'BI')
        self.italic = style in ('I', 'BI')
        self.hx = 1.0                         # horizontal weight and serif factors (condensed Mono letters)
        self.rx = 1.0
        self.ext = 0.0                        # extra reach of hooks and arms (Mono f j r J)
        self.bsx = 1.0                        # ball width before a Mono condensing, so it ends up round
        self.cm = None                        # counter of the m, when the cell decides it

        def v(r, b, i, bi):
            return {'R': r, 'B': b, 'I': i, 'BI': bi}[style]
        self.v = v
        self.S = v(88, 142, 86, 140)          # lowercase stem
        self.SC = v(94, 152, 92, 146)         # capital stem
        self.O = v(94, 148, 94, 142)          # thick of lowercase rounds
        self.OC = v(100, 158, 100, 152)       # thick of capital rounds
        self.tt = v(56, 64, 50, 60)           # thin of rounds (top)
        self.tb = v(55, 62, 50, 58)           # thin of rounds (bottom)
        self.A = v(61, 70, 54, 66)            # thin of arches and bowl joins
        self.Hb = v(62, 72, 54, 68)           # bars
        self.HC = v(54, 62, 48, 58)           # hairline diagonals
        self.T = v(44, 56, 44, 56)            # serif thickness
        self.k = v(20, 28, 20, 26)            # serif bracket
        self.ball = v(51, 70, 48, 66)         # ball terminal radius
        # lowercase widths
        self.cn = v(228, 178, 208, 164)       # n counter
        self.co = v(238, 204, 230, 187)       # o counter
        self.reach = v(49, 44, 46, 42)        # lowercase foot serif beyond the stem
        self.fr = v(54, 52, 48, 48)           # head flag: reach left of the stem
        self.fth = v(40, 56, 44, 56)          # head flag: tip height
        # sidebearings from the stem edge / the round extreme
        self.sb_st = v(80, 72, 76, 71)
        self.sb_rd = v(44, 34, 48, 40)


# ------------------------------------------------------------------ contour helpers
def poly(*pts):
    return [tuple(pts[0])] + [tuple(p) for p in pts[1:]]


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def oval(l, b, r, t, tx=None, bx=None, ly=None, ry=None, k=0.57, ky=None):
    """Closed round with its four extrema placed freely."""
    tx = (l + r) / 2 if tx is None else tx
    bx = (l + r) / 2 if bx is None else bx
    ly = (b + t) / 2 if ly is None else ly
    ry = (b + t) / 2 if ry is None else ry
    ky = k if ky is None else ky
    return [(tx, t),
            (tx + (r - tx) * k, t, r, ry + (t - ry) * ky, r, ry),
            (r, ry - (ry - b) * ky, bx + (r - bx) * k, b, bx, b),
            (bx - (bx - l) * k, b, l, ly - (ly - b) * ky, l, ly),
            (l, ly + (t - ly) * ky, tx - (tx - l) * k, t, tx, t)]


def ball(cx, cy, r):
    return oval(cx - r, cy - r, cx + r, cy + r, k=K)


def drop(bx, by, r, start, quarters, end=None, sx=1.0):
    """Ball terminal as part of the stroke's own contour: circular arcs from the angle `start`
    (degrees), `quarters` quarter turns (negative = clockwise); returns cubic segments."""
    out = []
    a = math.radians(start)
    step = math.pi / 2 if quarters > 0 else -math.pi / 2
    n = abs(quarters)
    whole = int(n)
    parts = [step] * whole + ([step * (n - whole)] if n - whole > 1e-6 else [])
    for d in parts:
        h = 4 / 3 * math.tan(d / 4)
        b = a + d
        p0 = (math.cos(a), math.sin(a))
        p1 = (math.cos(b), math.sin(b))
        rx = r * sx
        out.append((bx + rx * (p0[0] - h * p0[1]), by + r * (p0[1] + h * p0[0]),
                    bx + rx * (p1[0] + h * p1[1]), by + r * (p1[1] - h * p1[0]),
                    bx + rx * p1[0], by + r * p1[1]))
        a = b
    return out


def on(bx, by, r, deg, sx=1.0):
    return (bx + r * sx * math.cos(math.radians(deg)), by + r * math.sin(math.radians(deg)))


def meet(p0, d0, p3, d1, q=.6):
    """One cubic from p0, leaving along d0, to p3, arriving along d1, with both handles on the way to
    the crossing of the two tangents: a single clean arc, no S-bend and no crossed handles."""
    det = d0[0] * d1[1] - d0[1] * d1[0]
    t = ((p3[0] - p0[0]) * d1[1] - (p3[1] - p0[1]) * d1[0]) / det
    cx, cy = p0[0] + t * d0[0], p0[1] + t * d0[1]
    u = (p3[0] - cx) * d1[0] + (p3[1] - cy) * d1[1]
    assert t > 0 and u > 0, ('tangents do not cross ahead', p0, d0, p3, d1)
    return (p0[0] + (cx - p0[0]) * q, p0[1] + (cy - p0[1]) * q,
            p3[0] + (cx - p3[0]) * q, p3[1] + (cy - p3[1]) * q, p3[0], p3[1])


def tf(c, fx, fy):
    """Map every point of a contour."""
    out = [(fx(*c[0]), fy(*c[0]))]
    for s in c[1:]:
        out.append(tuple(v for i in range(0, len(s), 2) for v in (fx(s[i], s[i + 1]), fy(s[i], s[i + 1]))))
    return out


def move(c, dx, dy=0):
    return tf(c, lambda x, y: x + dx, lambda x, y: y + dy)


def flipx(c, axis):
    return tf(c, lambda x, y: 2 * axis - x, lambda x, y: y)


def flipy(c, axis):
    return tf(c, lambda x, y: x, lambda x, y: 2 * axis - y)


def turn(c, cx, cy):
    return tf(c, lambda x, y: 2 * cx - x, lambda x, y: 2 * cy - y)


def _path(c):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(c[0])
    last = c[0]
    for s in c[1:]:
        if len(s) == 2:
            if abs(s[0] - last[0]) + abs(s[1] - last[1]) > 0.01:
                pen.lineTo(s)
            last = s
        else:
            pen.curveTo((s[0], s[1]), (s[2], s[3]), (s[4], s[5]))
            last = (s[4], s[5])
    pen.closePath()
    p.simplify(clockwise=True)
    return p


class Shape:
    def __init__(self, *contours):
        self.p = pathops.Path()
        for c in contours:
            self.add(c)

    def _op(self, other, kind):
        self.p = pathops.op(self.p, other, kind, clockwise=True)
        return self

    def add(self, *contours):
        for c in contours:
            self._op(c.p if isinstance(c, Shape) else _path(c), pathops.PathOp.UNION)
        return self

    def cut(self, *contours):
        for c in contours:
            self._op(c.p if isinstance(c, Shape) else _path(c), pathops.PathOp.DIFFERENCE)
        return self

    def keep(self, c):
        return self._op(c.p if isinstance(c, Shape) else _path(c), pathops.PathOp.INTERSECTION)

    def mapped(self, fx, fy):
        """A copy with every point mapped; the contours keep their winding, so counters stay open."""
        path = pathops.Path()
        pen = path.getPen()
        for c in self.contours():
            c = tf(c, fx, fy)
            pen.moveTo(c[0])
            for s in c[1:]:
                if len(s) == 2:
                    pen.lineTo(s)
                else:
                    pen.curveTo((s[0], s[1]), (s[2], s[3]), (s[4], s[5]))
            pen.closePath()
        path.simplify(clockwise=True)
        out = Shape()
        out.p = path
        return out

    def contours(self):
        rec = RecordingPen()
        self.p.draw(rec)
        out, cur = [], None
        for op, args in rec.value:
            if op == 'moveTo':
                cur = [tuple(args[0])]
            elif op == 'lineTo':
                cur.append(tuple(args[0]))
            elif op == 'curveTo':
                cur.append((*args[0], *args[1], *args[2]))
            elif op == 'qCurveTo':
                pts = list(args)
                if pts[-1] is None:                       # a contour without a point on the curve: start halfway
                    pts[-1] = ((pts[-2][0] + pts[0][0]) / 2, (pts[-2][1] + pts[0][1]) / 2)
                    cur = [pts[-1]]
                p0 = cur[-1][-2:]
                for i in range(len(pts) - 1):
                    q = pts[i]
                    p1 = pts[i + 1] if i == len(pts) - 2 else ((q[0] + pts[i + 1][0]) / 2,
                                                              (q[1] + pts[i + 1][1]) / 2)
                    cur.append((p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]),
                                p1[0] + 2 / 3 * (q[0] - p1[0]), p1[1] + 2 / 3 * (q[1] - p1[1]), p1[0], p1[1]))
                    p0 = p1
            elif op in ('closePath', 'endPath'):
                out.append(cur)
        return out


# ------------------------------------------------------------------ finishing
def _split(p0, s, t):
    p1, p2, p3 = (s[0], s[1]), (s[2], s[3]), (s[4], s[5])

    def lerp(a, b):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    a, b, c = lerp(p0, p1), lerp(p1, p2), lerp(p2, p3)
    d, e = lerp(a, b), lerp(b, c)
    f = lerp(d, e)
    return (*a, *d, *f), (*e, *c, *p3)


def _extrema(p0, s):
    """Parameters of interior x and y extremes of a cubic, away from its ends."""
    ts = []
    for i in (0, 1):
        v0, v1, v2, v3 = p0[i], s[i], s[2 + i], s[4 + i]
        a = -v0 + 3 * v1 - 3 * v2 + v3
        b = 2 * (v0 - 2 * v1 + v2)
        c = v1 - v0
        if abs(a) < 1e-9:
            r = [-c / b] if abs(b) > 1e-9 else []
        else:
            disc = b * b - 4 * a * c
            r = [] if disc < 0 else [(-b + sg * math.sqrt(disc)) / (2 * a) for sg in (1, -1)]
        for t in r:
            if 0.02 < t < 0.98:
                u = 1 - t
                pt = [u ** 3 * p0[j] + 3 * u * u * t * s[j] + 3 * u * t * t * s[2 + j] + t ** 3 * s[4 + j]
                      for j in (0, 1)]
                ends = (p0[i], s[4 + i])
                # only a real overshoot beyond both ends needs a point
                if pt[i] > max(ends) + 1.2 or pt[i] < min(ends) - 1.2:
                    ts.append(t)
    return sorted(ts)


def add_extrema(c):
    out = [c[0]]
    p0 = c[0]
    for s in c[1:]:
        if len(s) == 2:
            out.append(s)
            p0 = s
            continue
        ts = _extrema(p0, s)
        done = 0.0
        q0, rest = p0, s
        for t in ts:
            tt = (t - done) / (1 - done)
            first, rest = _split(q0, rest, tt)
            out.append(first)
            q0 = first[4:6]
            done = t
        out.append(rest)
        p0 = s[4:6]
    return out


def shear(c, dx=0.0):
    return tf(c, lambda x, y: x + (y - SHEAR_Y) * TAN + dx, lambda x, y: y)


def smooth_joins(c, limit=15.5):
    """A join is either smooth or a clear corner: breaks under `limit` degrees are made tangent."""
    segs, p0 = [], tuple(c[0])
    for s in c[1:]:
        if len(s) == 2 and math.dist(p0, s) < .3:
            continue
        segs.append([p0, list(s)])
        p0 = tuple(s[-2:])
    if math.dist(p0, c[0]) > .3:
        segs.append([p0, list(c[0])])
    n = len(segs)
    for i in range(n):
        a, b = segs[i][1], segs[(i + 1) % n][1]
        if len(a) == 2 and len(b) == 2:
            continue
        j = tuple(a[-2:])
        ia = 2 if len(a) == 6 else None                  # the handle that arrives at the join
        ib = 0 if len(b) == 6 else None                  # the handle that leaves it
        ha = (a[ia], a[ia + 1]) if ia is not None else segs[i][0]
        hb = (b[ib], b[ib + 1]) if ib is not None else tuple(b[-2:])
        u, w = (j[0] - ha[0], j[1] - ha[1]), (hb[0] - j[0], hb[1] - j[1])
        lu, lw = math.hypot(*u), math.hypot(*w)
        if lu < .8 or lw < .8:
            continue
        ang = math.degrees(math.atan2(u[0] * w[1] - u[1] * w[0], u[0] * w[0] + u[1] * w[1]))
        if not .4 < abs(ang) < limit:
            continue
        if ia is None:                                   # a straight edge keeps its direction
            d = (u[0] / lu, u[1] / lu)
        elif ib is None:
            d = (w[0] / lw, w[1] / lw)
        else:
            d = (u[0] / lu + w[0] / lw, u[1] / lu + w[1] / lw)
            m = math.hypot(*d)
            d = (d[0] / m, d[1] / m)
        if ia is not None:
            a[ia], a[ia + 1] = j[0] - d[0] * lu, j[1] - d[1] * lu
        if ib is not None:
            b[ib], b[ib + 1] = j[0] + d[0] * lw, j[1] + d[1] * lw
    return [segs[0][0]] + [tuple(s) for _, s in segs]


def finish(p, shape, dx=0.0):
    """Final cubic contours of a glyph drawn upright: sheared for italic, shifted by the sidebearing."""
    cs = shape.contours()
    if p.italic:
        cs = [shear(c, dx) for c in cs]
    else:
        cs = [move(c, dx) for c in cs]
    return [add_extrema(smooth_joins(c)) for c in cs]


def ttglyph(contours):
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, max_err=0.45, reverse_direction=False)
    for c in contours:
        q.moveTo((c[0][0], c[0][1]))
        n = len(c)
        for i, s in enumerate(c[1:], 1):
            if len(s) == 2:
                if i == n - 1 and abs(s[0] - c[0][0]) + abs(s[1] - c[0][1]) < 0.6:
                    continue
                q.lineTo(s)
            else:
                q.curveTo((s[0], s[1]), (s[2], s[3]), (s[4], s[5]))
        q.closePath()
    g = pen.glyph()
    g.coordinates.toInt()
    return tidy(g)


# ------------------------------------------------------------------ shared parts
# The capital serif of the hand-drawn Regulars (handuc.py, owner 2026-12-15: "curved under the slabs"): no flat; one
# curve leaves the stem upright DROP above the tip and arrives level at a tip TIPH thick (the lowercase flag's curve),
# its handles 20 and 33 units for a 54-unit reach, scaled with the reach; past REACH the tip runs on level.
REACH = 59


def serif_tip(T):
    """(tip thickness, drop) of the curved serif for a slab thickness T (Regular 44: 40, 45)."""
    return T - 4, 45 + (T - 44) * .5


def curved_foot(p, x0, x1, rl, rr, y=0, T=None):
    rl, rr = rl * p.rx, rr * p.rx
    T = p.T if T is None else T
    th, drop = serif_tip(T)
    top = y + th + drop + 6
    c = [(x0 - rl, y), (x1 + rr, y)]
    if rr:
        e = min(rr, REACH)
        f = e / 54
        c += [(x1 + rr, y + th)] + ([(x1 + e, y + th)] if rr > e + .5 else [])
        c += [(x1 + 33 * f, y + th, x1, y + th + drop - 20 * f, x1, y + th + drop)]
    c += [(x1, top), (x0, top)]
    if rl:
        e = min(rl, REACH)
        f = e / 54
        c += [(x0, y + th + drop), (x0, y + th + drop - 20 * f, x0 - 33 * f, y + th, x0 - e, y + th)]
        c += [(x0 - rl, y + th)] if rl > e + .5 else []
    return c


def foot(p, x0, x1, rl, rr, y=0, T=None, k=None, curve=False):
    """Bottom serif under a stem x0..x1 with reaches rl / rr (0 = flush side), bracketed. curve: the capitals' curved
    serif (curved_foot)."""
    if curve:
        return curved_foot(p, x0, x1, rl, rr, y, T)
    rl, rr = rl * p.rx, rr * p.rx
    T = p.T if T is None else T
    k = p.k if k is None else k
    top = y + T + k + 6
    c = [(x0 - rl, y), (x1 + rr, y)]
    if rr:
        c += [(x1 + rr, y + T), (x1 + k, y + T), (x1 + k * .42, y + T, x1, y + T + k * .42, x1, y + T + k)]
    c += [(x1, top), (x0, top)]
    if rl:
        c += [(x0, y + T + k), (x0, y + T + k * .42, x0 - k * .42, y + T, x0 - k, y + T), (x0 - rl, y + T)]
    return c


def cap_serif(p, x0, x1, rl, rr, y=700, T=None, k=None, curve=False):
    """Top serif above a stem (the mirror of foot)."""
    return flipy(foot(p, x0, x1, rl, rr, 0, T, k, curve), y / 2)


def flag(p, x0, x1, top, reach=None, th=None, rise=None):
    """Lowercase head serif: a wedge to the left with a straight sloped top and a soft bracket."""
    reach = p.fr if reach is None else reach
    th = p.fth if th is None else th
    rise = p.v(42, 38, 40, 36) if rise is None else rise
    yt = top - rise
    yb = yt - th
    d = p.v(50, 52, 46, 50)
    return [(x0 - reach, yt), (x1, top), (x1, yb - d - 12), (x0, yb - d - 12), (x0, yb - d),
            (x0, yb - d * .28, x0 - reach * .42, yb - 3, x0 - reach, yb)]


def arch(p, x0, x1, x2, top=532, thin=None, ys=None, yi=None, apex=.43, drop=232, base=200):
    """Shoulder of n h m (and, turned, the bowl of u): springs from the stem ending at x0, comes down
    into the stem x1..x2."""
    if thin is None and p.style == 'BI':       # join "B" (owner, 2026-12-24): at 66 the arch left the stem as a needle
        thin = 110
        yi = (p.v(372, 362, 288, 292) if yi is None else yi) - 40
    thin = p.A if thin is None else thin
    ys = p.v(463, 458, 392, 392) if ys is None else ys
    yi = p.v(372, 362, 288, 292) if yi is None else yi
    W = x2 - x0
    tx = x0 + apex * W
    xi = x0 + (apex + .15) * (x1 - x0)
    return [(x0 - 6, ys - 14),
            (x0 + .09 * W, ys + 40, x0 + .24 * W, top, tx, top),
            (tx + .63 * (x2 - tx), top, x2, top - 100, x2, top - drop),
            (x2, base), (x1, base), (x1, top - drop + 22),
            (x1, top - thin - 52, xi + .72 * (x1 - xi), top - thin, xi, top - thin),
            (xi - .40 * (xi - x0), top - thin, x0 + .24 * (xi - x0), yi + .55 * (top - thin - yi), x0, yi),
            (x0 - 6, yi - 6)]


def spring_from(first, second, dx):
    """Start the second shoulder of m inside the first one, so the two meet in one clean crotch
    (the first shoulder's leg is already curving away where a shoulder normally leaves a stem)."""
    p0, p1, p2, p3 = first[1][4:6], first[2][0:2], first[2][2:4], first[2][4:6]

    def at(t, i):
        u = 1 - t
        return u * u * u * p0[i] + 3 * u * u * t * p1[i] + 3 * u * t * t * p2[i] + t * t * t * p3[i]

    def solve(i, value):
        """Parameter where coordinate i of the falling shoulder (x rises, y falls) reaches value."""
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if (at(mid, i) < value) == (i == 0) else (lo, mid)
        return lo

    x = p3[0] - dx
    out = [(x, min(at(solve(0, x), 1) - 9, second[0][1]))] + list(second[1:])
    c = out[-2]                                   # the counter leaves the leg on its real edge
    edge = at(solve(1, c[5]), 0) if c[5] > p3[1] else p3[0]
    if p3[0] - edge > 1.5:                        # else the leg is still straight there
        out[-2] = (c[0], c[1], c[2], c[3], edge, c[5])
    return out


def bowl(p, sr, right, top=532, bottom=-12, thick=None, ys=None, yi=None, ye=None, yo=None):
    """(outer, inner) of a bowl springing from the right edge sr of a stem."""
    thick = p.O if thick is None else thick
    W = right - sr
    ir = right - thick
    t, b = top - p.A, bottom + p.A
    H = (top - bottom) / 544
    ys = bottom + 480 * H if ys is None else ys        # upper spring, outer
    yi = bottom + 384 * H if yi is None else yi        # upper join, inner
    yo = bottom + 38 * H if yo is None else yo         # lower spring, outer
    ye = bottom + 98 * H if ye is None else ye         # lower join, inner
    my = bottom + 280 * H
    outer = [(sr - 8, ys - 14),
             (sr + .13 * W, top - 22, sr + .29 * W, top, sr + .48 * W, top),
             (sr + .79 * W, top, right, top - 108 * H, right, my),
             (right, bottom + 122 * H, sr + .77 * W, bottom, sr + .42 * W, bottom),
             (sr + .24 * W, bottom, sr + .09 * W, bottom + 14, sr - 8, yo)]
    IW = ir - sr
    inner = [(sr, yi),
             (sr + .20 * IW, yi + .58 * (t - yi), sr + .36 * IW, t, sr + .56 * IW, t),
             (sr + .86 * IW, t, ir, my + .60 * (t - my), ir, my - 4),
             (ir, my - .64 * (my - b), sr + .84 * IW, b, sr + .55 * IW, b),
             (sr + .35 * IW, b, sr + .17 * IW, b + .40 * (ye - b), sr, ye)]
    return outer, inner


def ln(p0, p1):
    """x of the straight edge p0-p1 as a function of y."""
    return lambda y: p0[0] + (p1[0] - p0[0]) * (y - p0[1]) / (p1[1] - p0[1])


EDROP, ETURN = 78, 24          # the acute side of a slanted stroke's serif (handuc._dturn)


def curved_dserif(xl, xr, rl, rr, y=0, up=True, T=44):
    """The capitals' curved serif on a slanted stroke (handuc._dcurve, _dturn): where the edge leans away from the
    tip, one curve along the edge into the level tip; where it leans over the tip, the curve turns upright first
    (an extreme of its own) and then out to the tip. A reach of 0 leaves that side flush."""
    s = 1 if up else -1
    th, drop = serif_tip(T)
    ty = y + s * th
    ed = EDROP + (th - 40) * .5

    def side(edge, d, reach):
        """Path from the join on the edge out to the tip (list of points / cubics), and the join."""
        lean = (edge(ty + s * 50) - edge(ty)) * d       # > 0: the edge runs under the tip (acute)
        if lean <= 2:
            e = min(reach, REACH)
            f = e / 54
            jy = y + s * (th + drop)
            j = (edge(jy), jy)
            ex = edge(ty)
            out = [(edge(jy - s * 20 * f), jy - s * 20 * f, ex + d * 33 * f, ty, ex + d * e, ty)]
            if reach > e + .5:
                out += [(ex + d * reach, ty)]
            return j, out
        jy, ey = ty + s * ed, ty + s * ETURN
        j = (edge(jy), jy)
        ex = j[0] + .5 * (edge(ey) - j[0])
        tip = (ex + d * reach, ty)
        h = .45 * (ey - jy)
        return j, [(edge(jy + h), jy + h, ex, ey - h, ex, ey),
                   (ex, ey - s * .55 * abs(ty - ey), tip[0] - d * .55 * abs(tip[0] - ex), ty, tip[0], ty)]

    def reverse(j, out):
        pts = [j] + [q[-2:] for q in out]
        res = []
        for i in range(len(out) - 1, -1, -1):
            q = out[i]
            res.append((q[2], q[3], q[0], q[1], *pts[i]) if len(q) == 6 else pts[i])
        return res

    yin = y + s * (th + max(drop, ed) + 10)
    if rr:
        jr, outr = side(xr, 1, rr)
        endr = outr[-1][-2]
    else:
        jr, outr, endr = None, None, xr(y)
    if rl:
        jl, outl = side(xl, -1, rl)
        endl = outl[-1][-2]
    else:
        jl, outl, endl = None, None, xl(y)
    c = [(endl, y), (endr, y)]
    if rr:
        c += [(endr, ty)] + reverse(jr, outr)     # up to the tip, then back along the curve to the join
    c += [(xr(yin), yin), (xl(yin), yin)]
    if rl:
        c += [jl] + outl
    return c


def dserif(xl, xr, rl, rr, y=0, up=True, T=44, k=14, curve=False):
    if curve:
        return curved_dserif(xl, xr, rl, rr, y, up, T)
    return _dserif(xl, xr, rl, rr, y, up, T, k)


def _dserif(xl, xr, rl, rr, y=0, up=True, T=44, k=14):
    """Serif closing a diagonal stroke. xl, xr give the stroke's two edges at any height, y is the
    face of the serif, up=True for a foot. The brackets run tangentially into the slanted edges, so
    no ledge can form between serif and stroke. A reach of 0 leaves that side flush."""
    s = 1 if up else -1
    yt, yk = y + s * T, y + s * (T + k)
    q = .62

    def bracket(a, ctrl, b):
        return (a[0] + (ctrl[0] - a[0]) * q, a[1] + (ctrl[1] - a[1]) * q,
                b[0] + (ctrl[0] - b[0]) * q, b[1] + (ctrl[1] - b[1]) * q, b[0], b[1])
    # reach is counted from whichever of face and serif top the edge leans out furthest at, so the
    # side where the stroke leans over its serif keeps a whole serif and bracket
    endr = max(xr(y), xr(yt) - 4) + rr if rr else xr(y)
    endl = min(xl(y), xl(yt) + 4) - rl if rl else xl(y)
    c = [(endl, y), (endr, y)]
    if rr:
        lean = xr(yk) > xr(yt)
        kk = k * .5 if lean else k
        a = (min(xr(yt) + kk, endr - 2), yt)
        yy = y + s * (T + kk)
        c += [(endr, yt), a, bracket(a, (xr(yt), yt), (xr(yy), yy)), (xr(yk), yk)]
    else:
        c += [(xr(yk), yk)]
    c += [(xr(yk + 2 * s) - .8, yk + 2 * s), (xl(yk + 2 * s) + .8, yk + 2 * s)]
    if rl:
        lean = xl(yk) < xl(yt)
        kk = k * .5 if lean else k
        b = (max(xl(yt) - kk, endl + 2), yt)
        yy = y + s * (T + kk)
        c += [(xl(yk), yk), (xl(yy), yy), bracket((xl(yy), yy), (xl(yt), yt), b), (endl, yt)]
    else:
        c += [(xl(yk), yk)]
    return c
