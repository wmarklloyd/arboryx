"""The raised and lowered figures and the fractions, one set for all eight faces (2026-12-27).

The Regulars had two weights side by side (⅞: a light 7 over a heavy 8, both ⁵ and ⁶), and in the other faces the
figures of a fraction ran into its slash and closed up at small sizes. Here every small figure is the settled light
figure (num.LIGHT; the 7 is the pinned one, sevens.json) with its outline moved outwards, so that thin strokes survive the
reduction, and each figure of a fraction stands a set distance from the slash. apply(font, style, mono) -> names changed."""
import json
import math

import kit
import nines
import num
import sevens
from kit import Shape, poly

GROW = {'R': 12, 'B': 20, 'I': 11, 'BI': 19}          # units added on every side before the reduction
RAISED, LOWERED = '⁰¹²³⁴⁵⁶⁷⁸⁹', '₀₁₂₃₄₅₆₇₈₉'
FRACTIONS = {'½': '12', '¼': '14', '¾': '34', '⅓': '13', '⅔': '23', '⅕': '15', '⅖': '25', '⅗': '35', '⅘': '45', '⅙': '16',
             '⅚': '56', '⅐': '17', '⅛': '18', '⅜': '38', '⅝': '58', '⅞': '78', '⅑': '19', '↉': '03'}
K, K_FRACTION, K_MONO = .60, .50, .46                               # their height against the full figure's
ADVANCE = {'R': 680, 'B': 700, 'I': 664, 'BI': 684}    # of the fractions, proportional


def _seven():
    e = json.load(open(sevens.DATA, encoding='utf-8'))['Arboryx-Regular'][str(0x37)]
    pts, fl = e['points'], e['flags']
    k = next(i for i in range(len(pts)) if fl[i] & 1)
    pts, fl = pts[k:] + pts[:k], fl[k:] + fl[:k]
    out, off, last = [tuple(pts[0])], [], tuple(pts[0])

    def curve(q, b):
        nonlocal last
        out.append((last[0] + (q[0] - last[0]) * 2 / 3, last[1] + (q[1] - last[1]) * 2 / 3,
                    b[0] + (q[0] - b[0]) * 2 / 3, b[1] + (q[1] - b[1]) * 2 / 3, *b))
        last = tuple(b)
    for q, f in list(zip(pts[1:], fl[1:])) + [(pts[0], 1)]:
        if not f & 1:
            if off:
                curve(off[0], ((off[0][0] + q[0]) / 2, (off[0][1] + q[1]) / 2))
            off = [q]
        elif off:
            curve(off[0], q)
            off = []
        else:
            last = tuple(q)
            out.append(last)
    d = 300 - (min(x for x, _ in e['points']) + max(x for x, _ in e['points'])) / 2
    return [[tuple(v + (d if i % 2 == 0 else 0) for i, v in enumerate(s)) for s in out]]


def grown(contour, r):
    """The contour with every point moved r along its normals (outwards for r > 0): the same points, corners kept."""
    segs, p = [], contour[0]
    for s in contour[1:]:
        q = s[-2:]
        if math.dist(p, q) > .01:
            segs.append([p, s[:2], s[2:4], q] if len(s) == 6 else [p, None, None, q])
        p = q
    if math.dist(p, contour[0]) > .01:
        segs.append([p, None, None, contour[0]])
    area = 0
    for a, c1, c2, b in segs:
        chain = [a, c1, c2, b] if c1 else [a, b]
        area += sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(chain, chain[1:]))
    side = r if area > 0 else -r                       # the outside is on the right of a counter-clockwise contour

    def unit(u, v):
        n = math.dist(u, v)
        return ((v[0] - u[0]) / n, (v[1] - u[1]) / n)

    def tangents(s):
        a, c1, c2, b = s
        if not c1:
            return unit(a, b), unit(a, b)
        near = lambda u, *rest: next(v for v in rest if math.dist(u, v) > .01)
        return unit(a, near(a, c1, c2, b)), unit(near(b, c2, c1, a), b)
    T = [tangents(s) for s in segs]
    nodes = []
    for i, s in enumerate(segs):                       # the node at the start of segment i
        t0, t1 = T[i - 1][1], T[i][0]
        n0, n1 = (t0[1], -t0[0]), (t1[1], -t1[0])
        dot = n0[0] * n1[0] + n0[1] * n1[1]
        m = side / max(1 + dot, .35)
        nodes.append((s[0][0] + (n0[0] + n1[0]) * m, s[0][1] + (n0[1] + n1[1]) * m))
    out = [nodes[0]]
    for i, (a, c1, c2, b) in enumerate(segs):
        a2, b2 = nodes[i], nodes[(i + 1) % len(segs)]
        if c1:
            fx = (b2[0] - a2[0]) / (b[0] - a[0]) if abs(b[0] - a[0]) > 8 else math.dist(a2, b2) / math.dist(a, b)
            fy = (b2[1] - a2[1]) / (b[1] - a[1]) if abs(b[1] - a[1]) > 8 else math.dist(a2, b2) / math.dist(a, b)
            fx, fy = (min(max(f, .3), 2.5) for f in (fx, fy))
            f1 = f2 = math.sqrt(fx * fy)
            if abs(c1[1] - a[1]) < .01 * abs(c1[0] - a[0]):
                f1 = fx
            elif abs(c1[0] - a[0]) < .01 * abs(c1[1] - a[1]):
                f1 = fy
            if abs(c2[1] - b[1]) < .01 * abs(c2[0] - b[0]):
                f2 = fx
            elif abs(c2[0] - b[0]) < .01 * abs(c2[1] - b[1]):
                f2 = fy
            out.append((a2[0] + (c1[0] - a[0]) * f1, a2[1] + (c1[1] - a[1]) * f1,
                        b2[0] + (c2[0] - b[0]) * f2, b2[1] + (c2[1] - b[1]) * f2, *b2))
        else:
            out.append(b2)
    return out


def figure(p, d, k, slash=False):
    """The small figure d, k of the full height, on the baseline, centred on x = 0, upright."""
    r = GROW[p.style]
    outer, *counters = _seven() if d == '7' else num.LIGHT[d]
    s = Shape(grown(outer, r))
    inner = [grown(c, -r) for c in counters]
    for c in inner:
        s.cut(c)
    if slash:                                          # the Mono's zero
        bar, a = Shape(), math.radians(62)
        h, l = p.v(27, 32, 25, 30), 420
        dx, dy, nx, ny = math.cos(a) * l, math.sin(a) * l, -math.sin(a) * h, math.cos(a) * h
        bar.add(poly((300 - dx + nx, 350 - dy + ny), (300 + dx + nx, 350 + dy + ny), (300 + dx - nx, 350 + dy - ny), (300 - dx - nx, 350 - dy - ny)))
        bar.keep(grown(outer, r * .2))
        s.add(bar)
    f = k * 724 / (724 + 2 * r)
    return s.mapped(lambda x, y: (x - 300) * f, lambda x, y: (y + r) * f)


def _edges(s):
    """Row -> (left, right) ink of a shape, every 5 units."""
    from redrawn import runs
    b = s.p.bounds
    out = {}
    y = math.ceil(b[1] / 5) * 5
    while y < b[3]:
        got = runs(s, y)
        if got:
            out[y] = got[0][0], got[-1][1]
        y += 5
    return out


def fraction(p, pair):
    k = K_MONO if p.mono else K_FRACTION
    w, run = p.v(42, 54, 40, 52), 290
    gap = p.v(42, 36, 42, 36) if p.mono else p.v(48, 42, 48, 42)
    left = lambda y: (y + 14) / 728 * run - (run + w) / 2      # the slash's left edge; centred on x = 0
    n, d = figure(p, pair[0], k), figure(p, pair[1], k)
    up = 712 - n.p.bounds[3]
    n = n.mapped(lambda x, y: x, lambda x, y: y + up)
    reach = min(left(y + o) - e[1] for y, e in _edges(n).items() for o in (-10, 0, 10)) - gap - (20 if pair[0] == '7' else 0)      # the 7 runs along the slash
    n = n.mapped(lambda x, y: x + reach, lambda x, y: y)
    away = max(left(y + o) + w - e[0] for y, e in _edges(d).items() for o in (-10, 0, 10)) + gap
    d = d.mapped(lambda x, y: x + away, lambda x, y: y)
    s = Shape(poly((left(-14), -14), (left(-14) + w, -14), (left(714) + w, 714), (left(714), 714)))
    s.add(n, d)
    return n, d, s


def apply(font, style, mono):
    import redrawn
    p = kit.P(redrawn.CODE[style], mono=mono)
    cmap, names = font.getBestCmap(), []
    for table, up in ((RAISED, 326), (LOWERED, -150)):
        for d, ch in enumerate(table):
            if ord(ch) not in cmap:
                continue
            adv = font['hmtx'][cmap[ord(ch)]][0]
            s = figure(p, str(d), K, slash=mono and d == 0)
            names.append(redrawn._write(font, ch, p, s.mapped(lambda x, y: x + adv / 2, lambda x, y: y + up - 7)))
    for ch, pair in FRACTIONS.items():
        if ord(ch) not in cmap:
            continue
        n, d, s = fraction(p, pair)
        adv = 573 if mono else ADVANCE[p.style]
        lean = kit.TAN if p.italic else 0
        a, b = n.p.bounds, d.p.bounds
        mid = (min(a[0] + (a[1] - 260) * lean, -166 - 274 * lean) + max(b[2] + (b[3] - 260) * lean, 166 + 454 * lean)) / 2
        names.append(redrawn._write(font, ch, p, s.mapped(lambda x, y: x + adv / 2 - mid, lambda x, y: y), adv))
    return names
