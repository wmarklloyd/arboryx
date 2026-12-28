"""White between a letter and its marks (2026-12-27).

The iota subscript, the dots and lines below and a few accents stood 1 to 11 units from their letter or from each other, which
closes up in print and on screen. `apply` runs after the fitting step in every face, small capitals included, and moves the
mark, as drawn, until there is white: UNDER units below a letter, ABOVE units over it. `check` is the release check.
A mark that has grown together with its letter cannot be moved here: scgen.py lowers those before the outline grows."""
import unicodedata as ud

import numpy as np
from scipy.spatial import cKDTree
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

UNDER, ABOVE = 16, 10
LEAST = 9.5                      # the release check
CEILING, FLOOR = 1018, -338      # inside usWinAscent and usWinDescent


def _curve(points):
    """Points two units apart or closer along a TrueType contour [((x, y), on)]."""
    q = []
    for i, (a, on) in enumerate(points):
        b, on2 = points[(i + 1) % len(points)]
        q.append((a, on))
        if not on and not on2:
            q.append((((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 1))
    j = next(i for i, (_, on) in enumerate(q) if on)
    q = q[j:] + q[:j] + [q[j]]
    out, i = [], 0
    while i < len(q) - 1:
        a = np.array(q[i][0], float)
        if q[i + 1][1]:
            b = np.array(q[i + 1][0], float)
            t = np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 2) + 1))[:, None]
            out.append(a + (b - a) * t)
            i += 1
        else:
            c, b = np.array(q[i + 1][0], float), np.array(q[i + 2][0], float)
            t = np.linspace(0, 1, 60)[:, None]
            out.append((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b)
            i += 2
    return np.vstack(out)


def _parts(glyph, glyf):
    """[(indexes of the points, outline)] of the separate parts, each with its counters, the letter (the largest) first."""
    pts, ends, flags = glyph.getCoordinates(glyf)
    start, cs = 0, []
    for e in ends:
        idx = list(range(start, e + 1))
        start = e + 1
        line = _curve([(tuple(pts[i]), flags[i] & 1) for i in idx])
        cs.append([idx, line, (*line.min(0), *line.max(0))])

    def inside(a, b):
        return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]
    outer = [c for c in cs if not any(o is not c and inside(c[2], o[2]) for o in cs)]
    for c in cs:
        if not any(c is o for o in outer):
            next(o for o in outer if inside(c[2], o[2]))[0].extend(c[0])
    outer.sort(key=lambda c: -(c[2][2] - c[2][0]) * (c[2][3] - c[2][1]))
    return [(c[0], c[1]) for c in outer]


def _near(a, b, limit=np.inf):
    """Least distance between two outlines; any number above `limit` when their boxes are further apart than that."""
    apart = np.maximum(0, np.maximum(a.min(0) - b.max(0), b.min(0) - a.max(0)))
    if np.hypot(*apart) > limit:
        return np.hypot(*apart)
    return cKDTree(b).query(a)[0].min()


def marked(font):
    """Names of the letters with marks and of their small capitals."""
    names = {}
    for cp, name in font.getBestCmap().items():
        if len(ud.normalize('NFD', chr(cp))) > 1:
            names.setdefault(name, cp)
            names.setdefault(name + '.sc', cp)
    return [n for n in names if n in font['glyf'].glyphs and font['glyf'][n].numberOfContours > 1]


def _tight(parts):
    """[(gap, i, j, below)] of the pairs of parts that are too close, i the one to move."""
    out = []
    for i in range(1, len(parts)):
        for j in range(i):
            a, b = parts[i][1], parts[j][1]
            below = a[:, 1].max() < 60 and a[:, 1].mean() < b[:, 1].mean()
            d = _near(a, b, UNDER)
            if d < (UNDER if below else ABOVE) - .5:
                out.append((d, i, j, below))
    return out


def apply(font):
    """Move the marks that stand too close; returns the names of the changed glyphs."""
    glyf, changed = font['glyf'], []
    for name in marked(font):
        g = glyf[name]
        parts = [[idx, line.copy(), [0, 0]] for idx, line in _parts(g, glyf)]
        for _ in range(60):
            tight = _tight(parts)
            if not tight:
                break
            _, i, j, below = min(tight)
            a, b = parts[i][1], parts[j][1]
            over = min(a[:, 1].max(), b[:, 1].max()) - max(a[:, 1].min(), b[:, 1].min())
            if below:
                step = (0, -1)
            elif over > .5 * min(np.ptp(a[:, 1]), np.ptp(b[:, 1])):              # beside it: sideways
                step = (1 if a[:, 0].mean() > b[:, 0].mean() else -1, 0)
            else:
                if a[:, 1].mean() < b[:, 1].mean():
                    i = j
                step = (0, 1)
                if parts[i][1][:, 1].max() + 1 > CEILING:                       # no room above: the mark under it comes down
                    i = next((k for k in range(1, len(parts)) if k != i and parts[k][1][:, 1].min() > 400), i)
                    step = (0, -1)
            if below and parts[i][1][:, 1].min() - 1 < FLOOR:
                break
            parts[i][1] += step
            parts[i][2] = [parts[i][2][0] + step[0], parts[i][2][1] + step[1]]
        if not any(dx or dy for _, _, (dx, dy) in parts):
            continue
        pts = [tuple(p) for p in g.coordinates]
        for idx, _, (dx, dy) in parts:
            for k in idx:
                pts[k] = (pts[k][0] + dx, pts[k][1] + dy)
        g.coordinates = GlyphCoordinates(pts)
        g.recalcBounds(glyf)
        font['hmtx'][name] = (font['hmtx'][name][0], g.xMin)
        changed.append(name)
    return changed


def check(font):
    """Release check: letters whose marks stand closer than LEAST, or whose iota subscript has run into the letter."""
    glyf, cmap, out = font['glyf'], font.getBestCmap(), []
    iota = {n for cp, n in cmap.items() if '\u0345' in ud.normalize('NFD', chr(cp))}
    for name in marked(font):
        parts = _parts(glyf[name], glyf)
        near = min((_near(parts[i][1], parts[j][1], LEAST) for i in range(1, len(parts)) for j in range(i)), default=99)
        if near < LEAST:
            out.append(f'{name}: {near:.0f} units between two parts')
        if name.removesuffix('.sc') in iota and not any(line[:, 1].max() < 60 for _, line in parts):
            out.append(f'{name}: the iota subscript touches the letter')
    return out
