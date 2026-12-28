"""Symbols and small capitals whose outlines carried notches, hairs or slits (owner, 2026-12-26): star, double-struck H, angle
brackets, arrows, peso, three fractions, the Mono's accented upsilons, the Mono Bolds' small-capital eta. `apply` runs after
fit.py; `clean` drops stray points from outlines drawn that late. Contours are lists of (x, y, on)."""
import copy
import math

import numpy as np

import check_outline as chk
import kin
import kit
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

# ---------------------------------------------------------------- outline helpers
def contours(font, name):
    g = font['glyf'][name]
    if g.isComposite() or not g.numberOfContours:
        return []
    c, ends, flags = g.getCoordinates(font['glyf'])
    out, s = [], 0
    for e in ends:
        out.append([(c[i][0], c[i][1], flags[i] & 1) for i in range(s, e + 1)])
        s = e + 1
    return out


def put(font, name, conts):
    old = font['glyf'][name]
    overlap = old.flags[0] & 0x40
    g = Glyph()
    pts = [p for c in conts for p in c]
    g.numberOfContours = len(conts)
    g.coordinates = GlyphCoordinates([(int(round(x)), int(round(y))) for x, y, _ in pts])
    g.flags = bytearray(1 if on else 0 for _, _, on in pts)
    g.flags[0] |= overlap
    g.endPtsOfContours, n = [], -1
    for c in conts:
        n += len(c)
        g.endPtsOfContours.append(n)
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    font['glyf'][name] = g
    g.recalcBounds(font['glyf'])
    font['hmtx'][name] = (font['hmtx'][name][0], g.xMin)


def area(c):
    return sum(c[i][0] * c[(i + 1) % len(c)][1] - c[(i + 1) % len(c)][0] * c[i][1] for i in range(len(c))) / 2


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def meet(a, b, c, d):
    """Intersection of lines ab and cd, or None when they are nearly parallel."""
    ux, uy, vx, vy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
    den = ux * vy - uy * vx
    if abs(den) < 0.2 * math.hypot(ux, uy) * math.hypot(vx, vy):
        return None
    t = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / den
    return (a[0] + t * ux, a[1] + t * uy)


def flatten(c):
    e, n = [], len(c)
    for i in range(n):
        p, q = c[i], c[(i + 1) % n]
        e.append(p)
        if not p[2] and not q[2]:
            e.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 1))
    s = next(i for i, p in enumerate(e) if p[2])
    e = e[s:] + e[:s]
    e.append(e[0])
    out, i = [e[0][:2]], 1
    while i < len(e):
        if e[i][2]:
            out.append(e[i][:2])
            i += 1
        else:
            a, b, d = out[-1], e[i], e[i + 1]
            for k in range(1, 9):
                u = k / 8
                out.append(((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * b[0] + u * u * d[0],
                            (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * b[1] + u * u * d[1]))
            i += 2
    return out


def gaps(polys, y):
    """White intervals that have ink on both sides, on the row y."""
    xs = []
    for p in polys:
        for i in range(len(p)):
            (x0, y0), (x1, y1) = p[i], p[(i + 1) % len(p)]
            if (y0 > y) != (y1 > y):
                xs.append((x0 + (y - y0) * (x1 - x0) / (y1 - y0), 1 if y1 > y0 else -1))
    xs.sort()
    w, out, last = 0, [], None
    for x, d in xs:
        if w == 0 and last is not None:
            out.append((last, x))
        w += d
        if w == 0:
            last = x
    return out


def runs(c, inside):
    """Maximal cyclic runs of indices for which inside(point) is true."""
    n = len(c)
    flag = [inside(p) for p in c]
    if all(flag) or not any(flag):
        return []
    start = flag.index(False)
    out, cur = [], []
    for k in range(1, n + 1):
        i = (start + k) % n
        if flag[i]:
            cur.append(i)
        elif cur:
            out.append(cur)
            cur = []
    return out


def cyc(c, i, j):
    """Points i..j inclusive, going forward."""
    n = len(c)
    return [c[(i + k) % n] for k in range((j - i) % n + 1)]


# ---------------------------------------------------------------- 1. white star
def star(name, conts, face):
    hit = False
    out = []
    for c in conts:
        if area(c) > 0:                                   # the counter: a hairline stands on its floor
            n = len(c)
            for i in range(n):
                q = [c[(i + k) % n] for k in range(4)]
                if (abs(q[1][0] - q[0][0]) <= 1 and q[1][1] - q[0][1] > 50 and 0 < q[2][0] - q[1][0] < 10
                        and abs(q[3][0] - q[2][0]) <= 1 and q[2][1] - q[3][1] > 50):
                    tip = ((q[0][0] + q[3][0]) / 2, q[0][1] + 1, 1)
                    c = [tip] + [c[(i + 4 + k) % n] for k in range(n - 4)]
                    hit = True
                    break
        out.append(c)
    return out if hit else None


# ---------------------------------------------------------------- 2. double-struck H, Mono Italic
def dblH(name, conts, face):
    if face != 'ArboryxMono-Italic':
        return None
    outer = [c for c in conts if area(c) < 0]
    assert len(outer) == 1 and len(conts) == 3
    slope, half = 0.1443, 15                               # the slope of the stems; 30 wide as in Mono Regular
    holes = []
    for x350 in (150.7, 423.0):                            # middle of each stem at y = 350
        xa, xb = x350 + (80 - 350) * slope, x350 + (620 - 350) * slope
        holes.append([(xa - half, 80, 1), (xa + half, 80, 1), (xb + half, 620, 1), (xb - half, 620, 1)])
    return outer + holes


# ---------------------------------------------------------------- 3. angle brackets
def bracket(name, conts, face):
    if face.endswith('Regular') or len(conts) != 1:
        return None
    sign = 1 if name in ('angleleft', 'uni3008', 'uni2329', 'uni27E8') else -1
    c = [(sign * x, y, on) for x, y, on in conts[0]]       # work on a left-pointing shape
    xmin = min(p[0] for p in c)
    n = len(c)
    ends = []                                              # (index of near end, index of far end)
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]
        if a[2] and b[2] and dist(a, b) > 150:
            near, far = (i, (i + 1) % n) if a[0] < b[0] else ((i + 1) % n, i)
            if c[near][0] < xmin + 30:
                ends.append((near, far))
    if len(ends) != 2:
        return None
    lo, hi = sorted(ends, key=lambda e: c[e[0]][1])
    # the nose is the shorter way between the two near ends
    fwd = (hi[0] - lo[0]) % n
    i, j = (lo[0], hi[0]) if fwd <= n / 2 else (hi[0], lo[0])
    if (j - i) % n < 3:
        return None
    P = meet(c[lo[0]], c[lo[1]], c[hi[0]], c[hi[1]])
    ka = (c[lo[1]][0] - P[0]) / abs(c[lo[1]][1] - P[1])
    kb = (c[hi[1]][0] - P[0]) / abs(c[hi[1]][1] - P[1])
    t = max(0.0, (xmin - P[0]) / (ka * kb / (ka + kb)))
    a = (P[0] + ka * t, P[1] - t, 1)                        # on the lower edge
    b = (P[0] + kb * t, P[1] + t, 1)                        # on the upper edge
    if t < 6:
        nose = [(P[0], P[1], 1)]
    else:                                                  # one round nose, split at its extreme
        u = ka / (ka + kb)
        l1 = (a[0] + (P[0] - a[0]) * u, a[1] + (P[1] - a[1]) * u, 0)
        r1 = (P[0] + (b[0] - P[0]) * u, P[1] + (b[1] - P[1]) * u, 0)
        m = (l1[0] + (r1[0] - l1[0]) * u, l1[1] + (r1[1] - l1[1]) * u, 1)
        nose = [a, l1, m, r1, b]
    if i != lo[0]:
        nose = nose[::-1]
    new = nose + cyc(c, (j + 1) % n, (i - 1) % n)
    return [[(sign * x, y, on) for x, y, on in new]]


# ---------------------------------------------------------------- 4. arrows: steps where head meets shaft
MAJOR, CAP, SIDE, PATH, REACH = 35, 82, 95, 48, 32


def segments(c):
    """[(p0, control or None, p1)] with the implied on-curve points made explicit."""
    e, n = [], len(c)
    for i in range(n):
        p, q = c[i], c[(i + 1) % n]
        e.append(p)
        if not p[2] and not q[2]:
            e.append(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 1))
    s = next(i for i, p in enumerate(e) if p[2])
    e = e[s:] + e[:s]
    out, i, m = [], 0, len(e)
    while i < m:
        a, b = e[i], e[(i + 1) % m]
        if b[2]:
            out.append((a[:2], None, b[:2]))
            i += 1
        else:
            p0, ctl, p1 = a[:2], b[:2], e[(i + 2) % m][:2]
            L = dist(p0, p1)
            if L and abs((p1[0] - p0[0]) * (ctl[1] - p0[1]) - (p1[1] - p0[1]) * (ctl[0] - p0[0])) / L <= 1.8:
                ctl = None                               # as good as straight
            out.append((p0, ctl, p1))
            i += 2
    return out


def major(s):
    return s[1] is None and dist(s[0], s[2]) >= MAJOR


def vec(s):
    L = dist(s[0], s[2])
    return ((s[2][0] - s[0][0]) / L, (s[2][1] - s[0][1]) / L)


def square(s, t):
    """Two segments that meet end to end at about a right angle: s is the cut end of a stroke with side t."""
    u, v = vec(s), vec(t)
    return dist(s[0], s[2]) <= CAP and dist(t[0], t[2]) >= SIDE and abs(u[0] * v[0] + u[1] * v[1]) < 0.2


def turn(s, t):
    u, v = vec(s), vec(t)
    return u[0] * v[1] - u[1] * v[0]


def beyond(segs, i, step):
    """The next real edge after segment i, over at most a small flat on the corner."""
    n, skipped = len(segs), 0.0
    for k in range(1, 4):
        s = segs[(i + k * step) % n]
        if s[1] is None and dist(s[0], s[2]) >= 30:
            return s
        skipped += dist(s[0], s[2])
        if skipped > 32:
            break
    return None


def unstep(c):
    """Where an arrow's head meets its shaft, replace the little step by a plain corner.

    A and B are the two long straight edges either side of the step.  When one of them is the cut end of a
    stroke, its corner C is kept and the stroke's side is run on from C, square to the cut, to the other
    edge; otherwise the two long edges simply run on until they meet."""
    segs = segments(c)
    done = 0
    for _ in range(20):
        n = len(segs)
        found = []
        for i in range(n):
            if not major(segs[i]):
                continue
            k, length = 1, 0.0
            while k < n and not major(segs[(i + k) % n]):
                s = segs[(i + k) % n]
                length += dist(s[0], s[2])
                k += 1
            if k == 1 or k >= n or length > PATH + 14:
                continue
            A, B = segs[i], segs[(i + k) % n]
            u, v = vec(A), vec(B)
            if u[0] * v[1] - u[1] * v[0] <= 0.2:           # reentrant corners only: rounded tips stay
                continue
            before, after = beyond(segs, i, -1), beyond(segs, (i + k) % n, 1)
            # the stroke's side meets the cut at a convex corner
            acap = before is not None and turn(before, A) < 0 and square(A, before)
            bcap = after is not None and turn(B, after) < 0 and square(B, after)
            if length > PATH and acap == bcap:            # a longer step only beside the cut end of a stroke
                continue
            C = None
            if acap and not bcap:
                C = A[2]
                X = meet(C, (C[0] - u[1], C[1] + u[0]), B[0], B[2])
            elif bcap and not acap:
                C = B[0]
                X = meet(C, (C[0] - v[1], C[1] + v[0]), A[0], A[2])
            else:
                X = meet(A[0], A[2], B[0], B[2])
            if X is None:
                continue
            X = (round(X[0]), round(X[1]))
            ref = C if C else X
            pts = [A[2], B[0]] + [segs[(i + d) % n][2] for d in range(1, k)]
            if max(dist(p, ref) for p in pts) > (REACH if C else 50) or (C and dist(C, X) > PATH):
                continue
            if C is None or dist(C, X) < 3:
                mid, a_end, b_start = [], X, X
            elif acap and not bcap:
                mid, a_end, b_start = [(C, None, X)], C, X
            else:
                mid, a_end, b_start = [(X, None, C)], X, C
            new = [(A[0], None, a_end)] + mid + [(b_start, None, B[2])]
            old = [segs[(i + d) % n] for d in range(k + 1)]
            same = len(new) == len(old) and all(
                (p[1] is None) == (q[1] is None) and dist(p[0], q[0]) < 2 and dist(p[2], q[2]) < 2
                for p, q in zip(new, old))
            if not same:                                   # a corner already made is not made again
                found.append((length, i, k, new))
        if not found:
            break
        _, i, k, new = min(found, key=lambda f: f[0])
        segs = segs[i:] + segs[:i]
        segs = new + segs[k + 1:]
        done += 1
    if not done:
        return None, 0
    out = []
    for p0, ctl, _ in segs:
        out.append((p0[0], p0[1], 1))
        if ctl:
            out.append((ctl[0], ctl[1], 0))
    # drop points that lie on the straight line between their neighbours
    changed = True
    while changed:
        changed = False
        for i in range(len(out)):
            a, p, b = out[i - 1], out[i], out[(i + 1) % len(out)]
            if a[2] and p[2] and b[2]:
                L = dist(a, b)
                if not L or (abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / L < 0.8
                             and (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1]) >= 0):
                    del out[i]
                    changed = True
                    break
    return out, done


def arrow(name, conts, face):
    out, hit = [], False
    for c in conts:
        new, k = unstep(c)
        out.append(new if k else c)
        hit = hit or bool(k)
    return out if hit else None


# ---------------------------------------------------------------- 5. fraction numerators, Bold Italic
def T(*p):
    return [(x, y, on) for x, y, on in p]


HOLE3 = {
    'ArboryxMono-BoldItalic': T((143, 585, 1), (134, 585, 0), (134, 573, 1), (135, 548, 0), (127, 530, 1),
                                (126, 524, 0), (132, 525, 1), (144, 529, 1), (147, 537, 1), (154, 576, 1),
                                (155, 585, 0)),
    'Arboryx-BoldItalic': T((131, 587, 1), (117, 587, 0), (116, 572, 1), (116, 547, 0), (102, 527, 1),
                            (99, 520, 0), (107, 521, 1), (134, 529, 1), (138, 537, 1), (144, 576, 1),
                            (145, 587, 0)),
}
# the 2: the points between these two on-curve points are replaced by a clean aperture
APERTURE2 = {
    'ArboryxMono-BoldItalic': ((138, 502), (90, 521), T((147, 558, 0), (148, 572, 1), (149, 586, 0),
                               (140, 586, 1), (130, 586, 0), (130, 574, 1), (133, 521, 0))),
    'Arboryx-BoldItalic': ((99, 505), (42, 521), T((108, 560, 0), (110, 572, 1), (112, 586, 0),
                           (101, 586, 1), (90, 586, 0), (90, 574, 1), (93, 521, 0))),
}


def fraction(name, conts, face):
    if face not in HOLE3:
        return None
    if name == 'uni2156':
        a, b, fill = APERTURE2[face]
        for k, c in enumerate(conts):
            xy = [p[:2] for p in c]
            if a in xy and b in xy:
                i, j = xy.index(a), xy.index(b)
                new = list(conts)
                new[k] = [c[i]] + fill + cyc(c, j, (i - 1) % len(c))
                return new
        return None
    hole = [k for k, c in enumerate(conts) if area(c) > 0 and min(p[1] for p in c) > 500]
    if len(hole) != 1:
        return None
    new = list(conts)
    new[hole[0]] = HOLE3[face]
    return new


# ---------------------------------------------------------------- 6. Upsilon: speck under the crotch (Mono)
def upsilon(name, conts, face):
    if not face.startswith('ArboryxMono'):
        return None
    keep = [c for c in conts if abs(area(c)) >= 100]
    hit = len(keep) != len(conts)
    k = max(range(len(keep)), key=lambda i: abs(area(keep[i])))
    c = keep[k]
    poly = [flatten(c)]
    # walk down the white between the two arms to its floor
    y, prev = 500.3, None
    g = [x for x in gaps(poly, y) if x[1] - x[0] > 6]
    if g:
        prev = max(g, key=lambda x: x[1] - x[0])
        while y > 200:
            nxt = [x for x in gaps(poly, y - 1) if x[0] < prev[1] + 3 and x[1] > prev[0] - 3]
            if not nxt:
                break
            prev, y = nxt[0], y - 1
        xc, yb = (prev[0] + prev[1]) / 2, y
        rr = runs(c, lambda p: abs(p[0] - xc) <= 14 and yb - 6 <= p[1] <= yb + 34)
        if len(rr) == 1:
            run = rr[0]
            n = len(c)
            i, j = run[0], run[-1]
            while not c[(i - 1) % n][2]:
                i = (i - 1) % n
            while not c[(j + 1) % n][2]:
                j = (j + 1) % n

            def arm(start, step):
                a = c[start]
                m = start
                for _ in range(n):
                    m = (m + step) % n
                    if c[m][2] and dist(a, c[m]) >= 40:
                        return c[m], a
            l1, l2 = arm(run[0], -1), arm(run[-1], 1)
            X = meet(l1[0], l1[1], l2[0], l2[1])
            if X and yb - 4 <= X[1] <= yb + 45:
                rest = cyc(c, (j + 1) % n, (i - 1) % n)
                keep[k] = [(round(X[0]), round(X[1]), 1)] + rest
                hit = True
    return keep if hit else None


# ---------------------------------------------------------------- 7. small-capital eta: slit between serifs
def smooth(c, where, tol=2.2):
    """Drop on-curve joints that lie (all but) on the straight line between their on-curve neighbours."""
    c = list(c)
    changed = True
    while changed:
        changed = False
        for i in range(len(c)):
            a, p, b = c[i - 1], c[i], c[(i + 1) % len(c)]
            if where(p) and a[2] and p[2] and b[2] and dist(a, b) > 0:
                off = abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / dist(a, b)
                turned = abs(math.degrees(math.atan2(b[1] - p[1], b[0] - p[0]) - math.atan2(p[1] - a[1], p[0] - a[0])))
                if (turned < 1.2 or turned > 358.8) or (off < tol and dist(a, p) < 30 and
                                                        (p[0] - a[0]) * (b[0] - p[0]) + (p[1] - a[1]) * (b[1] - p[1]) >= 0):
                    del c[i]
                    changed = True
                    break
    return c


# ---------------------------------------------------------------- 8. peso: slit between head serif and top bar
def peso(name, conts, face):
    if not face.endswith(('Bold', 'BoldItalic')):
        return None
    k = max(range(len(conts)), key=lambda i: abs(area(conts[i])))
    c = conts[k]
    xmin = min(p[0] for p in c)
    rr = [r for r in runs(c, lambda p: p[0] < xmin + 180 and 638 <= p[1] <= 648) if len(r) > 3]
    if len(rr) != 1:
        return None
    r = rr[0]
    n = len(c)
    first, last = c[r[0]], c[r[-1]]                 # first: end of the bar top; last: foot of the serif
    before, after = c[(r[0] - 1) % n], c[(r[-1] + 1) % n]
    rest = cyc(c, (r[-1] + 1) % n, (r[0] - 1) % n)
    if last[0] - first[0] < 8:                      # bar and serif share one left edge: one line
        if abs(first[0] - before[0]) <= 1:          # upright: bring the serif top onto the bar's edge
            rest[0] = (before[0], after[1], after[2])
        new = rest
    else:                                           # serif set in from the bar: a plain corner
        new = [first, (last[0], first[1], 1)] + rest
    out = list(conts)
    out[k] = new
    return out


# ---------------------------------------------------------------- driver
ARROWS = (list(range(0x2190, 0x219A)) + [0x21A6, 0x21A9, 0x21AA, 0x21B5, 0x21C4, 0x21C6] +
          list(range(0x21D0, 0x21D6)) + list(range(0x27F5, 0x27FD)))


def targets(font, face):
    cmap = font.getBestCmap()
    order = font.getGlyphOrder()
    T = [(cmap.get(0x2606), star), (cmap.get(0x210D), dblH), (cmap.get(0x20B1), peso)]
    T += [(cmap.get(u), bracket) for u in (0x2329, 0x232A, 0x3008, 0x3009, 0x27E8, 0x27E9)]
    T += [(cmap.get(u), arrow) for u in ARROWS]
    T += [(n, fraction) for n in ('uni2156', 'uni2157', 'threeeighths')]
    T += [(cmap.get(u), upsilon) for u in (0x38E, 0x1F59, 0x1F5B, 0x1F5D, 0x1F5F, 0x1FEA, 0x1FEB)]
    return [(n, f) for n, f in T if n and n in order]


def _repairs(font, face):
    changed, seen = [], set()
    for name, fix in targets(font, face):
        if name in seen:
            continue
        seen.add(name)
        conts = contours(font, name)
        if not conts:
            continue
        new = fix(name, conts, face)
        if new is not None:
            put(font, name, new)
            changed.append(name)
    return changed


ETA='eta etatonos uni1F20 uni1F21 uni1F22 uni1F23 uni1F24 uni1F25 uni1F26 uni1F27 uni1F74 uni1F75 uni1F90 uni1F91 uni1F92 uni1F93 uni1F94 uni1F95 uni1F96 uni1F97 uni1FC3 uni1FC2 uni1FC4 uni1FC6 uni1FC7'.split()
def _etaruns(font,name):
    p=kin.pathops.Path(); font.getGlyphSet()[name].draw(p.getPen(glyphSet=font.getGlyphSet())); return p,kin.Runs(p)
def _eta_and_angles(font,face):
    gl=font['glyf']; cm=font.getBestCmap(); out=[]
    it='Italic' in face; bold='Bold' in face; mono='Mono' in face
    if it:                                                   # the right bracket had been slanted twice
        for u,src in ((0x27E8,0x2329),(0x27E9,0x232A)):
            a,b=cm[u],cm[src]
            if a!=b: gl[a]=copy.deepcopy(gl[b]); font['hmtx'][a]=font['hmtx'][b]; out.append(a)
    if mono and bold:                                        # eta: at least 44 units between the serifs
        lean=kit.TAN if it else 0.0
        for n in ETA:
            n+='.sc'
            if n not in gl.keys(): continue
            p,r=_etaruns(font,n); lo,hi=r(120),r(440)
            if len(lo)<2: continue
            a,b=lo[-2][1],lo[-1][0]; c,d=hi[-2][1],hi[-1][0]; k=((c+d)-(a+b))/2/320; mid=lambda y:(a+b)/2+(y-120)*k
            row=r(545); gap=row[-1][0]-row[-2][1] if len(row)>1 else 0
            if gap>=40: continue
            h=min(22,.36*(b-a))
            for y0,y1 in ((0,64),(496,575)):
                q=kin.pathops.Path(); e=q.getPen(); e.moveTo((mid(y0)-h,y0)); e.lineTo((mid(y0)+h,y0)); e.lineTo((mid(y1)+h,y1)); e.lineTo((mid(y1)-h,y1)); e.closePath(); p=kin._op(p,q,'DIFFERENCE')
            g=kin._glyph(p,False); g.recalcBounds(gl); gl[n]=g; font['hmtx'][n]=(font['hmtx'][n][0],g.xMin); out.append(n)
    return out


def _poly(c): return np.array(chk.polyline(chk.segs(c)))
def _dense(P,k=8): Q=np.vstack([P,P[:1]]); return np.vstack([Q[i]+(Q[i+1]-Q[i])*t for i in range(len(P)) for t in [np.linspace(0,1,k,endpoint=False)[:,None]]])
def _far(c,d):
    A,B=_poly(c),_poly(d); f=lambda A,B:max(np.min(np.hypot(*(_dense(B)-a).T)) for a in A); return max(f(A,B),f(B,A))
def _split(c):
    """a point at the extreme of every curve that has none, whatever its size"""
    out=[];n=len(c)
    for i,(x,y,o) in enumerate(c):
        if o: out.append((x,y,o)); continue
        p,q=c[i-1],c[(i+1)%n]; p=p if p[2] else ((p[0]+x)/2,(p[1]+y)/2); q=q if q[2] else ((q[0]+x)/2,(q[1]+y)/2); t=None
        for k in (0,1):
            a,b,d=p[k],(x,y)[k],q[k]; den=a-2*b+d
            if den and .03<(a-b)/den<.97 and (b-a)*(d-b)<0: t=(a-b)/den
        if t is None: out.append((x,y,o)); continue
        l=lambda u,v:(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t); m=(x,y); a,b=l(p,m),l(m,q); e=l(a,b)
        r=lambda z,o:(round(z[0]),round(z[1]),o)
        out+=[r(a,False),r(e,True),r(b,False)]
    return out
def _build(cts,gl):
    g=Glyph(); P,Fl,E=[],bytearray(),[]
    for c in cts: P+=[q[:2] for q in c]; Fl+=bytes(int(q[2]) for q in c); E.append(len(P)-1)
    g.numberOfContours=len(E); g.coordinates,g.flags,g.endPtsOfContours=GlyphCoordinates(P),Fl,E; g.program=ttProgram.Program(); g.program.fromBytecode(b''); g.recalcBounds(gl); return g


def clean(font, names):
    """Repairs of repair.py, then every point whose loss removes a hard fault and moves the outline less than 1.5 units."""
    import fit
    import repair
    gl = font['glyf']
    for n in names:
        if gl[n].numberOfContours <= 0:
            continue
        for _ in range(3):
            g = repair.clean_glyph(gl[n], gl)[0] or repair.polish_glyph(gl[n], gl)
            if g is None:
                break
            gl[n] = g
        C = [[(int(x), int(y), bool(o)) for (x, y), o in zip(p, f)] for p, f in repair._contours(gl[n], gl)]
        if fit.hard(C):
            for i, c0 in enumerate(list(C)):
                c, best = c0, fit.hard([c0])
                if best:
                    d = _split(c)
                    if fit.hard([d]) < best and _far(c0, d) < 1.5:
                        c, best = d, fit.hard([d])
                going = True
                while best and going:
                    going = False
                    for cut in [k for j in range(len(c)) for k in ((j,), (j, (j + 1) % len(c)))]:
                        d = [q for k, q in enumerate(c) if k not in cut]
                        if len(d) > 3 and fit.hard([d]) < best and _far(c0, d) < 1.5:
                            c, best, going = d, fit.hard([d]), True
                            break
                C[i] = c
            gl[n] = _build(C, gl)
        gl[n].recalcBounds(gl)
        font['hmtx'][n] = (font['hmtx'][n][0], gl[n].xMin)


def apply(font, face):
    import hooks
    import signs                                         # numero, end-of-proof square, trademark (2026-12-27)
    names = list(dict.fromkeys(signs.redraw(font, 'Mono' in face, face.split('-')[1]) + hooks.late(font, face) + _repairs(font, face) + _eta_and_angles(font, face)))
    clean(font, names)
    import twins
    return list(dict.fromkeys(names + twins.again(font)))       # the Greek capitals exactly as the Latin ones
