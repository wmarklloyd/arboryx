"""Outline check after the Google Fonts outline guide (googlefonts.github.io/gf-guide/outlines.html) plus
the usual production rules.

    python check_outline.py [--list] [--chars XYZ] [--zones 0,520,700] FONT...

Prints, per font, the share of glyphs free of hard faults, warnings and points per glyph. Distance
thresholds are written for 1000 units per em and scaled to the font's UPM. Flat-edge zones come from the
font's own x-height, cap height and the extremes of its b d p q (override with --zones). Exit status is 1
if any checked glyph has a hard fault, so it can gate a build."""
import math, os, sys
from collections import Counter
from fontTools.ttLib import TTFont

def zones_of(f):
    """Heights flat edges should sit on: baseline, x-height, cap height, ascender and descender tops."""
    z = {0}
    os2 = f['OS/2']
    for attr in ('sxHeight', 'sCapHeight'):
        if getattr(os2, attr, 0):
            z.add(getattr(os2, attr))
    cm, glyf = f.getBestCmap(), f['glyf']
    for ch, attr in (('b', 'yMax'), ('d', 'yMax'), ('p', 'yMin'), ('q', 'yMin')):
        if ord(ch) in cm and hasattr(glyf[cm[ord(ch)]], attr):
            z.add(getattr(glyf[cm[ord(ch)]], attr))
    return tuple(sorted(z))


def segs(pts):
    n = len(pts); P = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        P.append(a)
        if not a[2] and not b[2]:
            P.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2))
    k = next((i for i, p in enumerate(P) if p[2]), 0)
    P = P[k:] + P[:k]
    out, i, m = [], 0, len(P)
    while i < m:
        a, b = P[i], P[(i + 1) % m]
        if b[2]:
            out.append((a[:2], None, b[:2])); i += 1
        else:
            out.append((a[:2], b[:2], P[(i + 2) % m][:2])); i += 2
    return out


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def inside(p, poly):
    c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def polyline(S):
    out = []
    for a, q, b in S:
        if q is None:
            out.append(a)
        else:
            out += [tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * b[k] for k in (0, 1)) for t in (0, .2, .4, .6, .8)]
    return out


def crossings(polys):
    E = []
    for c, P in enumerate(polys):
        n = len(P)
        E += [(P[i], P[(i + 1) % n], c, i, n) for i in range(n) if P[i] != P[(i + 1) % n]]
    E.sort(key=lambda e: min(e[0][0], e[1][0]))
    found = 0
    for k, (a, b, c, i, n) in enumerate(E):
        hi = max(a[0], b[0])
        for d, e, c2, j, _ in E[k + 1:]:
            if min(d[0], e[0]) > hi:
                break
            if c == c2 and (abs(i - j) <= 2 or abs(i - j) >= n - 2):
                continue
            o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            if o(a, b, d) * o(a, b, e) < -1e-6 and o(d, e, a) * o(d, e, b) < -1e-6:
                found += 1
    return found


def check(cons, upm=1000, zones=(0,)):
    k_ = upm / 1000.0                 # thresholds below are written for 1000 UPM
    bad = Counter()
    polys = []
    for c in cons:
        if len(c) < 3:
            bad['open or stray contour'] += 1
            continue
        n = len(c)
        for i in range(n):
            a, b = c[i], c[(i + 1) % n]
            if a[:2] == b[:2]:
                bad['doubled point'] += 1
        S = segs(c)
        polys.append(polyline(S))
        for a, q, b in S:
            L = math.dist(a, b)
            if L < 1.9 * k_:
                bad['tiny segment'] += 1
            elif L < 3 * k_:
                bad['short segment'] += 1     # warning: professional fonts use a few (serif bracket ends)
            if q:
                if L > 10 * k_ and abs((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / L <= 1.2 * k_:
                    bad['almost-straight curve'] += 1
                for k in (0, 1):
                    den = a[k] - 2 * q[k] + b[k]
                    if den:
                        t = (a[k] - q[k]) / den
                        if 0 < t < 1:
                            v = (1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * b[k]
                            if v > max(a[k], b[k]) + k_ or v < min(a[k], b[k]) - k_:
                                bad['no point at an extreme'] += 1
                for p in (a, b):
                    dx, dy = abs(q[0] - p[0]), abs(q[1] - p[1])
                    if (0 < dx <= 2 * k_ and dy > 12 * k_) or (0 < dy <= 2 * k_ and dx > 12 * k_):
                        bad['handle almost level/upright'] += 1
            else:
                dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
                if (0 < dx <= 3 * k_ and dy > 15 * k_) or (0 < dy <= 3 * k_ and dx > 15 * k_):
                    bad['line almost level/upright'] += 1
                if zones and dy == 0 and dx > 15 * k_:
                    z = min(zones, key=lambda z: abs(z - a[1]))
                    if 0 < abs(z - a[1]) <= 6 * k_:
                        bad['flat edge misses its height'] += 1
        for s, t in zip(S, S[1:] + S[:1]):
            u = s[1] if s[1] and s[1] != s[2] else s[0]
            v = t[1] if t[1] and t[1] != t[0] else t[2]
            a1 = math.atan2(s[2][1] - u[1], s[2][0] - u[0]); a2 = math.atan2(v[1] - t[0][1], v[0] - t[0][0])
            d = abs((math.degrees(a2 - a1) + 180) % 360 - 180)
            if s[1] is None and t[1] is None and d < 1:
                bad['two lines in one direction'] += 1
            elif d > 165 and min(math.dist(s[0], s[2]), math.dist(t[0], t[2])) < 30 * k_:
                bad['spike'] += 1             # doubles back over a short way; a long sharp crotch (M, W) is fine
            elif max(3.0, math.degrees(math.atan2(1.2 * k_, max(1e-9, min(math.dist(u, s[2]), math.dist(t[0], v)))))) < d < 11:
                bad['broken smooth join'] += 1
    for i, P in enumerate(polys):
        depth = sum(inside(P[0], Q) for j, Q in enumerate(polys) if j != i)
        if len(P) > 2 and (area(P) < 0) != (depth % 2 == 0):
            bad['contour direction'] += 1
    x = crossings(polys)
    if x:
        bad['outline crosses itself'] += x
    return bad


def read(f, name):
    g = f['glyf'][name]
    co, ends, fl = g.getCoordinates(f['glyf'])
    out, s = [], 0
    for e in ends:
        out.append([(co[i][0], co[i][1], fl[i] & 1) for i in range(s, e + 1)]); s = e + 1
    return out


def run(path, chars=None, zones=None):
    f = TTFont(path)
    cm = f.getBestCmap()
    if chars:
        missing = [c for c in chars if ord(c) not in cm]
        if missing:
            print(f'  not in {os.path.basename(path)}: {"".join(missing)}', file=sys.stderr)
        names = [cm[ord(c)] for c in chars if ord(c) in cm]
    else:
        names = f.getGlyphOrder()
    names = [n for n in names if not f['glyf'][n].isComposite() and f['glyf'][n].numberOfContours > 0]
    upm, z = f['head'].unitsPerEm, zones or zones_of(f)
    return {n: check(read(f, n), upm, z) for n in names}


HARD = ('open or stray contour', 'doubled point', 'tiny segment', 'two lines in one direction', 'no point at an extreme',
        'contour direction', 'outline crosses itself', 'spike')     # the rest are warnings: published fonts carry some too


if __name__ == '__main__':
    args = sys.argv[1:]
    listing = '--list' in args
    args = [a for a in args if a != '--list']
    chars = zones = None
    if '--chars' in args:
        i = args.index('--chars'); chars = args[i + 1]; del args[i:i + 2]
    if '--zones' in args:
        i = args.index('--zones'); zones = tuple(int(v) for v in args[i + 1].split(',')); del args[i:i + 2]
    failed = False
    print(f'{"font":32}{"glyphs":>7}{"free of hard faults":>21}{"warnings per glyph":>20}{"points per glyph":>18}')
    for p in args:
        f = TTFont(p)
        R = run(p, chars, zones)
        cm = f.getBestCmap()
        names = list(R)
        ok = sum(not any(k in HARD for k in b) for b in R.values())
        failed = failed or ok < len(R)
        warn = sum(v for b in R.values() for k, v in b.items() if k not in HARD)
        pts = sum(len(f['glyf'][n].getCoordinates(f['glyf'])[0]) for n in names)
        print(f'{os.path.basename(p):32}{len(R):7}{100 * ok / len(R):20.0f}%{warn / len(R):20.1f}{pts / len(R):18.0f}')
        if listing:
            for n, b in R.items():
                if b:
                    print('    ', n, dict(b))
    sys.exit(1 if failed else 0)
