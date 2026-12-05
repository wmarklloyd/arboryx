"""Upright Bold lining figures, drawn as outlines.

One standard for the set: flat edges on 0 and 700, rounds overshooting by 12; upright strokes about
136-142 units, thins of curves about 66, flat bars 92-96; one ball terminal shared by 2, 3, 5 and 6/9;
ink widths between 380 (1) and 480 (4) so that columns look even in a tabular setting.
Coordinates are in the drawing cell centred on x = 300. Each figure is a list of contours (the first is
the outer one, the rest are counters); a contour is a start point followed by segments: (x, y) is a
line, (x1, y1, x2, y2, x, y) a cubic curve.

Used by the upright Bold faces of both families (active()). The figure glyphs themselves are converted
straight to TrueType quadratics (ttglyph); superscripts, subscripts, fractions and roots are derived
from the same outlines through their distance field (field).
"""
import math

import numpy as np
from scipy.spatial import cKDTree

import engine as E

FIG = {}


def active(p):
    return p.bold and not p.italic

FIG['0'] = [
    [(300, 712),
     (434, 712, 530, 566, 530, 350), (530, 134, 434, -12, 300, -12),
     (166, -12, 70, 134, 70, 350), (70, 566, 166, 712, 300, 712)],
    [(300, 648),
     (358, 648, 390, 548, 390, 350), (390, 152, 358, 52, 300, 52),
     (242, 52, 210, 152, 210, 350), (210, 548, 242, 648, 300, 648)],
]

FIG['1'] = [
    [(398, 708),
     (398, 102), (398, 68, 416, 52, 456, 52), (500, 52), (500, 0), (152, 0), (152, 52), (204, 52),
     (244, 52, 262, 68, 262, 102), (262, 556),
     (226, 541, 184, 526, 136, 512), (118, 551),
     (194, 590, 270, 648, 318, 708)],
]

FIG['2'] = [
    [(90, 581),
     (119, 664, 200, 712, 300, 712), (428, 712, 510, 630, 510, 514),
     (510, 408, 452, 332, 352, 238), (308, 196, 268, 148, 238, 96),
     (418, 96), (450, 96, 470, 112, 482, 166), (508, 166), (498, 0), (88, 0), (88, 34),
     (158, 112, 216, 184, 272, 260), (336, 346, 372, 418, 372, 508),
     (372, 594, 340, 648, 280, 648), (244, 648, 214, 636, 197, 614),
     (213, 600, 220, 582, 220, 558), (220, 520, 191, 492, 153, 492),
     (115, 492, 86, 520, 86, 556), (86, 565, 87, 573, 90, 581)],
]

FIG['3'] = [
    [(95, 587),
     (125, 664, 202, 712, 300, 712), (416, 712, 492, 648, 492, 550),
     (492, 470, 446, 414, 372, 390), (462, 372, 516, 300, 516, 200),
     (516, 76, 424, -12, 290, -12), (186, -12, 118, 40, 88, 118),
     (84, 127, 83, 136, 83, 146), (83, 182, 112, 210, 150, 210),
     (188, 210, 217, 182, 217, 144), (217, 124, 209, 108, 195, 96),
     (215, 68, 248, 54, 288, 54), (342, 54, 376, 106, 376, 202),
     (376, 298, 336, 354, 266, 354), (212, 354), (212, 416), (258, 416),
     (322, 416, 356, 460, 356, 536), (356, 606, 328, 650, 280, 650),
     (245, 650, 216, 638, 200, 617), (216, 603, 223, 585, 223, 561),
     (223, 523, 194, 495, 156, 495), (118, 495, 89, 523, 89, 559),
     (89, 569, 91, 578, 95, 587)],
]

FIG['4'] = [
    [(348, 700),
     (468, 700), (468, 280), (542, 280), (542, 188), (468, 188), (468, 94),
     (468, 66, 486, 52, 518, 52), (532, 52), (532, 0), (268, 0), (268, 52), (282, 52),
     (314, 52, 332, 66, 332, 94), (332, 188), (60, 188), (60, 244)],
    [(332, 536), (170, 280), (332, 280)],
]

FIG['5'] = [
    [(138, 700),
     (480, 700), (466, 602), (214, 602), (205, 434),
     (234, 448, 268, 455, 306, 455), (430, 455, 514, 361, 514, 232),
     (514, 90, 420, -12, 290, -12), (186, -12, 118, 40, 88, 118),
     (84, 127, 83, 136, 83, 146), (83, 182, 112, 210, 150, 210),
     (188, 210, 217, 182, 217, 144), (217, 124, 209, 108, 195, 96),
     (215, 68, 248, 54, 288, 54), (340, 54, 374, 112, 374, 222),
     (374, 328, 336, 391, 268, 391), (218, 391, 170, 376, 135, 351),
     (118, 360)],
]

FIG['6'] = [
    [(312, 712),
     (396, 712, 463, 672, 494, 612), (499, 603, 502, 590, 502, 578),
     (502, 542, 473, 514, 435, 514), (397, 514, 368, 542, 368, 580),
     (368, 601, 377, 618, 393, 630), (374, 645, 350, 652, 322, 652),
     (254, 652, 214, 566, 210, 416),
     (240, 439, 276, 450, 318, 450), (436, 450, 524, 356, 524, 222),
     (524, 86, 430, -12, 300, -12), (154, -12, 72, 126, 72, 322),
     (72, 556, 170, 712, 312, 712)],
    [(298, 390),
     (352, 390, 386, 326, 386, 222), (386, 112, 352, 52, 298, 52),
     (244, 52, 212, 112, 212, 224), (212, 312, 244, 390, 298, 390)],
]


def _turn(contours, cx=298, cy=350):
    out = []
    for c in contours:
        n = [(2 * cx - c[0][0], 2 * cy - c[0][1])]
        for s in c[1:]:
            n.append(tuple(2 * (cx if k % 2 == 0 else cy) - v for k, v in enumerate(s)))
        out.append(n)
    return out


FIG['9'] = _turn(FIG['6'], cx=300)

FIG['7'] = [
    [(92, 700),
     (516, 700),
     (448, 478, 336, 246, 328, 0), (188, 0),
     (192, 232, 266, 432, 394, 604),
     (192, 604), (148, 604, 122, 578, 110, 520), (92, 520)],
]

FIG['8'] = [
    [(300, 712),
     (410, 712, 486, 648, 486, 550), (486, 476, 448, 426, 382, 394),
     (466, 358, 518, 290, 518, 198), (518, 76, 428, -12, 300, -12),
     (172, -12, 82, 76, 82, 198), (82, 290, 134, 358, 218, 394),
     (152, 426, 114, 476, 114, 550), (114, 648, 190, 712, 300, 712)],
    [(300, 650),
     (344, 650, 370, 608, 370, 540), (370, 470, 344, 426, 300, 426),
     (256, 426, 232, 470, 232, 540), (232, 608, 256, 650, 300, 650)],
    [(300, 354),
     (350, 354, 380, 294, 380, 204), (380, 112, 350, 52, 300, 52),
     (250, 52, 220, 112, 220, 204), (220, 294, 250, 354, 300, 354)],
]


# ------------------------------------------------------------------ slashed zero (Arboryx Mono)
def _split(p0, c, t):
    """The first t of the cubic p0, c = (x1, y1, x2, y2, x3, y3), and the rest."""
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    p1, p2, p3 = c[0:2], c[2:4], c[4:6]
    a, b, d = mix(p0, p1), mix(p1, p2), mix(p2, p3)
    e, f = mix(a, b), mix(b, d)
    g = mix(e, f)
    return (a + e + g), g, (f + d + tuple(p3))


def _keep(contour, side):
    """The part of a closed cubic contour where side(point) >= 0 (one crossing in, one out)."""
    segs, p = [], contour[0]
    for s in contour[1:]:
        todo, start = [tuple(s)], p
        for k in range(1, 201):                       # split each cubic where it crosses the line
            t = k / 200
            (x0, y0), (x1, y1, x2, y2, x3, y3) = start, todo[-1]
            n = 400
            prev = side(start)
            for i in range(1, n + 1):
                u = i / n
                v = 1 - u
                q = (v ** 3 * x0 + 3 * v * v * u * x1 + 3 * v * u * u * x2 + u ** 3 * x3,
                     v ** 3 * y0 + 3 * v * v * u * y1 + 3 * v * u * u * y2 + u ** 3 * y3)
                now = side(q)
                if (now >= 0) != (prev >= 0):
                    lo, hi = (i - 1) / n, u
                    for _ in range(40):
                        m = (lo + hi) / 2
                        if (side(_split(start, todo[-1], m)[1]) >= 0) == (prev >= 0):
                            lo = m
                        else:
                            hi = m
                    a, g, b = _split(start, todo[-1], lo)
                    segs.append((start, a, side(_split(start, a, 0.5)[1]) >= 0))
                    start, todo = g, [b]
                    break
                prev = now
            else:
                break
        segs.append((start, todo[-1], side(_split(start, todo[-1], 0.5)[1]) >= 0))
        p = tuple(s[4:6])
    kept = [s[2] for s in segs]
    first = next(i for i in range(len(segs)) if kept[i] and not kept[i - 1])
    out = [segs[first][0]]
    i = first
    while kept[i % len(segs)]:
        out.append(tuple(segs[i % len(segs)][1]))
        i += 1
    return out                                        # closing the contour draws the edge along the slash


def slashed_zero(width=62.0, angle=62.0):
    outer, counter = FIG['0']
    a = math.radians(angle)
    nx, ny = -math.sin(a), math.cos(a)                # normal to the slash, towards upper left
    dist = lambda q: (q[0] - 300) * nx + (q[1] - 350) * ny
    upper = _keep(counter, lambda q: dist(q) - width / 2)
    lower = _keep(counter, lambda q: -dist(q) - width / 2)
    return [outer, upper, lower]


# ------------------------------------------------------------------ conversion
def flatten(contour, n=40):
    pts = [contour[0]]
    for s in contour[1:]:
        if len(s) == 2:
            pts.append(s)
        else:
            (x0, y0), (x1, y1, x2, y2, x3, y3) = pts[-1], s
            for i in range(1, n + 1):
                t = i / n
                u = 1 - t
                pts.append((u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3,
                            u ** 3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * y3))
    return pts


def _area(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


def ttglyph(contours, dx=0.0, err=0.6):
    """The contours as a TrueType glyph (quadratic): outer contours clockwise, counters the other way."""
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, err, reverse_direction=False)
    for k, c in enumerate(contours):
        outer = k == 0
        flat = flatten(c)
        want_ccw = not outer
        rec = RecordingPen()
        rec.moveTo((c[0][0] + dx, c[0][1]))
        at = c[0]
        for s in c[1:]:
            if all(abs(s[k] - at[k % 2]) < 1.0 for k in range(len(s))):
                continue                              # a sliver left over from splitting at the slash
            at = s[-2:]
            if len(s) == 2:
                rec.lineTo((s[0] + dx, s[1]))
            else:
                rec.curveTo((s[0] + dx, s[1]), (s[2] + dx, s[3]), (s[4] + dx, s[5]))
        rec.closePath()
        target = q if (_area(flat) > 0) == want_ccw else ReverseContourPen(q)
        rec.replay(target)
    return pen.glyph()


# ------------------------------------------------------------------ variants and fields
def zero(counter_factor=1.0):
    """The plain zero; counter_factor > 1 opens the counter (superscript and subscript zero)."""
    outer, counter = FIG['0']
    if counter_factor == 1.0:
        return [outer, counter]
    rx, ry, side, flat = 90.0, 298.0, 140.0, 64.0           # counter half sizes and wall thicknesses
    sx = (rx + side * (1 - 1 / counter_factor)) / rx
    sy = (ry + flat * (1 - 1 / counter_factor)) / ry
    grow = lambda s: tuple(300 + (v - 300) * sx if k % 2 == 0 else 350 + (v - 350) * sy
                           for k, v in enumerate(s))
    return [outer, [grow(s) for s in counter]]


_fields = {}


def field(contours, margin=100):
    """Signed distance field (negative = ink) of the outlines on the engine grid."""
    key = repr(contours)
    if key not in _fields:
        polys = [np.array(flatten(c, 100), float) for c in contours]
        pts, edges = [], []
        for q in polys:
            nxt = np.roll(q, -1, axis=0)
            for a, b in zip(q, nxt):
                n = max(1, int(math.ceil(math.hypot(*(b - a)) / 0.25)))
                pts.append(a + (b - a) * (np.arange(n) / n)[:, None])
                edges.append((a[0], a[1], b[0], b[1]))
        pts = np.concatenate(pts)
        x0, y0, x1, y1 = np.array(edges).T
        lo, hi = pts.min(0) - margin, pts.max(0) + margin
        cols = np.where((E.xs >= lo[0]) & (E.xs <= hi[0]))[0]
        rows = np.where((E.ys >= lo[1]) & (E.ys <= hi[1]))[0]
        gx, gy = E.XX[np.ix_(rows, cols)], E.YY[np.ix_(rows, cols)]
        d = cKDTree(pts).query(np.column_stack([gx.ravel(), gy.ravel()]))[0].reshape(gx.shape)
        for i, r in enumerate(rows):                         # even-odd: counters are outside
            y = float(E.ys[r]) + 1e-4
            cross = (y0 <= y) != (y1 <= y)
            at = np.sort(x0[cross] + (y - y0[cross]) / (y1[cross] - y0[cross]) * (x1[cross] - x0[cross]))
            d[i] = np.where(np.searchsorted(at, E.xs[cols]) % 2 == 1, -d[i], d[i])
        f = E.empty()
        f[np.ix_(rows, cols)] = d
        _fields[key] = f
    return _fields[key].copy()


def glyph(ch, p, dx, slashed=None):
    """The TrueType glyph of figure ch placed at dx; the zero is slashed in the monospace (and in the
    proportional alternate zero.slash)."""
    if ch == '0' and (slashed or (slashed is None and not p.prop)):
        return ttglyph(slashed_zero(), dx)
    return ttglyph(FIG[ch], dx)
