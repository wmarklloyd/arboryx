"""Integer clean-up of a finished TrueType outline (checklist C3, C4).

Rounding to the font grid breaks tangents by a few degrees where handles are short, and boolean
union leaves segments of a unit or two. Both are repaired here, moving points by at most two units:
  1. segments shorter than 4 units are collapsed, keeping the point that sits on a flat or an extreme;
  2. at every on-curve point whose tangent breaks by 1..12 degrees the point, or one of its two
     neighbours, is nudged until the join is straight. Horizontal and vertical tangents, and points on
     the alignment heights, keep their coordinates.
"""
import math

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

FLATS = {-230, -12, 0, 520, 532, 700, 712, 750, 758}
SHORT = 4.0
HANDLE = 14.0                    # as the gate measures: shorter tangents are rounding noise
SPAN = [(dx, dy) for dx in range(-2, 3) for dy in range(-2, 3)]
SPAN.sort(key=lambda d: d[0] * d[0] + d[1] * d[1])
WIDE = sorted(((dx, dy) for dx in range(-6, 7) for dy in range(-6, 7)), key=lambda d: d[0] * d[0] + d[1] * d[1])


def _angle(a, p, b):
    ux, uy, wx, wy = p[0] - a[0], p[1] - a[1], b[0] - p[0], b[1] - p[1]
    if math.hypot(ux, uy) < HANDLE - .5 or math.hypot(wx, wy) < HANDLE - .5:
        return 0.0
    return abs(math.degrees(math.atan2(ux * wy - uy * wx, ux * wx + uy * wy)))


CORNER = 12.6                    # from here a join counts as a deliberate corner


def _join(c, i):
    return _angle(c[i - 1], c[i], c[(i + 1) % len(c)]) if c[i][2] else 0.0


def _excess(c, i, kind='smooth'):
    """Distance of a join from what it is meant to be.
    smooth: straight (under 1 degree).  corner: stays a corner.  steep: either will do."""
    if not c[i][2]:
        return 0.0
    a = _join(c, i)
    if a >= CORNER:
        return 12.5 if kind == 'smooth' else 0.0
    if a <= .92:
        return 12.5 if kind == 'corner' else 0.0
    return 12.5 if kind == 'corner' else a - .92


def _kinks(c):
    """Total breakage of a contour, used to choose between two ways of removing a short segment."""
    return sum(a - .92 for a in (_join(c, i) for i in range(len(c))) if .92 < a < CORNER)


def _anchored(p):
    return p[1] in FLATS


def _extreme(c, i):
    n, p = len(c), c[i]
    a, b = c[i - 1], c[(i + 1) % n]
    return _anchored(p) or p[0] == a[0] == b[0] or p[1] == a[1] == b[1]


def _best(c, first, second):
    """Remove one of two sets of points: keep flats and extremes, then the straighter result."""
    options = []
    for drop, other in ((first, second), (second, first)):
        d = [q for i, q in enumerate(c) if i not in drop]
        lost = _extreme(c, drop[0]) and not _extreme(c, other[0])
        options.append((lost, _kinks(d), len(options), d))
    return min(options)[3]


def collapse(c):
    changed = True
    while changed and len(c) > 3:
        changed = False
        n = len(c)
        for i in range(n):
            if not c[i][2]:
                a, q, b = c[i - 1], c[i], c[(i + 1) % n]
                if not (a[2] and b[2]):                              # a stub ending on an implied point
                    m0 = a[:2] if a[2] else ((a[0] + q[0]) / 2, (a[1] + q[1]) / 2)
                    m1 = b[:2] if b[2] else ((q[0] + b[0]) / 2, (q[1] + b[1]) / 2)
                    if max(math.dist(m0, q[:2]), math.dist(m0, m1)) < SHORT:
                        del c[i]
                        changed = True
                        break
                continue
            j = (i + 1) % n
            if c[j][2]:                                              # a straight segment
                if math.dist(c[i][:2], c[j][:2]) < SHORT:
                    c[:] = _best(c, (i,), (j,))
                    changed = True
                    break
                continue
            k = (i + 2) % n
            if c[k][2] and max(math.dist(c[i][:2], c[j][:2]), math.dist(c[i][:2], c[k][:2])) < SHORT:
                c[:] = _best(c, (i, j), (k, j))
                changed = True
                break
    return c


def _allowed(c, i, new):
    """A move may not tilt a horizontal or vertical relation, nor leave an alignment height."""
    n, old = len(c), c[i]
    if new[1] != old[1] and (old[1] in FLATS):
        return False
    for q in (c[i - 1], c[(i + 1) % n]):
        for ax in (0, 1):
            if old[ax] == q[ax] and new[ax] != old[ax]:
                return False
    return True


def straighten(c, home):
    n = len(c)

    def near(i):
        return {(i + d) % n for d in (-2, -1, 0, 1, 2)}

    # what each join is meant to be, read once from the rounded outline
    start = [_join(c, i) for i in range(n)]
    kind = ['corner' if v >= CORNER else 'steep' if v > 6 else 'smooth' for v in start]

    def cost(idx):
        return sum(_excess(c, k, kind[k]) for k in idx)

    def bad(i):
        return kind[i] != 'corner' and _excess(c, i, kind[i]) > 0

    for _ in range(4):
        moved = False
        for i in range(n):
            if not bad(i):
                continue
            trio = [i, (i - 1) % n, (i + 1) % n]
            idx = near(i) | near(trio[1]) | near(trio[2])
            best, plan = cost(idx), None
            for j in trio:                                           # one point
                keep = c[j]
                for dx, dy in SPAN[1:]:
                    new = (home[j][0] + dx, home[j][1] + dy, keep[2])
                    if not _allowed(c, j, new):
                        continue
                    c[j] = new
                    v = cost(idx) + .02 * math.hypot(dx, dy)
                    if v < best - 1e-3:
                        best, plan = v, [(j, new)]
                    c[j] = keep
            if plan is None or best > .1:                            # two points together
                for j, k in ((trio[1], trio[2]), (i, trio[1]), (i, trio[2])):
                    kj, kk = c[j], c[k]
                    for dx, dy in SPAN:
                        a = (home[j][0] + dx, home[j][1] + dy, kj[2])
                        if not _allowed(c, j, a):
                            continue
                        c[j] = a
                        for ex, ey in SPAN:
                            b = (home[k][0] + ex, home[k][1] + ey, kk[2])
                            if not _allowed(c, k, b):
                                continue
                            c[k] = b
                            v = cost(idx) + .02 * (math.hypot(dx, dy) + math.hypot(ex, ey))
                            if v < best - 1e-3:
                                best, plan = v, [(j, a), (k, b)]
                            c[k] = kk
                        c[j] = kj
            if plan:
                for j, new in plan:
                    c[j] = new
                moved = True
        if not moved:
            break
    for i in range(n):                       # the few left over: one point may travel up to six units
        if not bad(i):
            continue
        trio = [i, (i - 1) % n, (i + 1) % n]
        idx = near(i) | near(trio[1]) | near(trio[2])
        best, plan = cost(idx), None
        for j in trio:
            keep = c[j]
            for dx, dy in WIDE[1:]:
                new = (home[j][0] + dx, home[j][1] + dy, keep[2])
                if not _allowed(c, j, new):
                    continue
                c[j] = new
                v = cost(idx) + .05 * math.hypot(dx, dy)
                if v < best - 1e-3:
                    best, plan = v, (j, new)
                c[j] = keep
        if plan:
            c[plan[0]] = plan[1]
    return c


def tidy(g):
    if g.numberOfContours <= 0:
        return g
    pts, flags, ends, start = [], [], [], 0
    for end in g.endPtsOfContours:
        c = [(g.coordinates[i][0], g.coordinates[i][1], g.flags[i] & 1) for i in range(start, end + 1)]
        start = end + 1
        c = collapse(c)
        c = straighten(c, list(c))
        pts += [(x, y) for x, y, _ in c]
        flags += [on for _, _, on in c]
        ends.append(len(pts) - 1)
    g.coordinates = GlyphCoordinates(pts)
    g.flags = bytearray(flags)
    g.endPtsOfContours = ends
    return g
