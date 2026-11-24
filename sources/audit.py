"""Audit the ASCII designs against the masters' optical rules (docs/masters-review.md).

    python audit.py r|b|i|bi [section ...]      sections: colour waist overshoot counters stress

colour     ink per letter (lowercase in the x-height band and in total) relative to n
waist      height of the middle bar / waist / crossing as a fraction of cap height
overshoot  top and bottom extremes of rounds against x-height, cap height and baseline
counters   white run at mid x-height between the stems/bowls (n h m u, o b d p q)
stress     angle of the thinnest and thickest point of round letters (rays from the counter centre)
"""
import sys, math
import numpy as np
import engine as E, glyphs as G
import xcore as X
for _m in ('xlatin', 'xgreek', 'xmath', 'xbox', 'xextra', 'xafrican', 'xitalic'):
    __import__(_m)
import xcompose

YS = E.YY[:, 0]
XS = E.XX[0]


def fld(ch, p):
    return xcompose.get(ord(ch), p) if p.italic else G.draw(ch, p)


def row(f, y):
    return f[int(np.argmin(abs(YS - y)))] < 0


def col(f, x):
    return f[:, int(np.argmin(abs(XS - x)))] < 0


def runs(mask, coords):
    out, i, n = [], 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            out.append((float(coords[i]), float(coords[j - 1])))
            i = j
        else:
            i += 1
    return out


def ink_band(f, y0, y1):
    m = (YS >= y0) & (YS <= y1)
    return float((f[m] < 0).sum())


def colour(p):
    ref = fld('n', p)
    rb, rt = ink_band(ref, 0, p.xh), float((ref < 0).sum())
    print(f"colour (n = 100): x-height band / whole glyph")
    out = []
    for ch in 'abcdefghijklmnopqrstuvwxyz':
        f = fld(ch, p)
        out.append((ch, 100 * ink_band(f, 0, p.xh) / rb, 100 * float((f < 0).sum()) / rt))
    for ch, b, t in sorted(out, key=lambda r: r[1]):
        flag = '  <-- light' if b < 82 else ('  <-- dark' if b > 118 else '')
        print(f"  {ch}  {b:6.1f}  {t:6.1f}{flag}")


def centre_x(f):
    cols = np.where((f < 0).any(0))[0]
    return float((XS[cols[0]] + XS[cols[-1]]) / 2)


def waist(p):
    print("waist / bar heights as fraction of cap height (geometric middle = 0.500)")
    for ch in 'BEFHPRSX38KAG56925':
        f = fld(ch, p)
        cx = centre_x(f)
        if ch in 'HA':
            # bar between the stems: the run at the centre column, not the apex/feet
            rs = [r for r in runs(col(f, cx), YS) if 0.15 * p.cap < (r[0] + r[1]) / 2 < 0.85 * p.cap]
        elif ch == 'K':
            # junction: where the arm and leg meet the stem (lowest white gap right of the stem)
            rs = []
            for y in np.arange(0.2 * p.cap, 0.8 * p.cap, 2):
                r = runs(row(f, y), XS)
                if len(r) == 1:
                    rs.append((y, y))
            rs = [(min(a for a, _ in rs), max(a for a, _ in rs))] if rs else []
        elif ch == 'X':
            rs = []
            for y in np.arange(0.2 * p.cap, 0.8 * p.cap, 2):
                if len(runs(row(f, y), XS)) == 1:
                    rs.append((y, y))
            rs = [(min(a for a, _ in rs), max(a for a, _ in rs))] if rs else []
        else:
            rs = [r for r in runs(col(f, cx), YS) if 0.2 * p.cap < (r[0] + r[1]) / 2 < 0.8 * p.cap]
        txt = ' '.join(f"{(a + b) / 2 / p.cap:.3f}(w{b - a + 1:.0f})" for a, b in rs)
        print(f"  {ch}  {txt}")


def overshoot(p):
    print("overshoot: top above line / bottom below baseline")
    for chs, line in (('ocesadgq', p.xh), ('OCGQSUJ', p.cap), ('0365989', p.cap)):
        for ch in chs:
            f = fld(ch, p)
            ys = YS[(f < 0).any(1)]
            # top of the body (ignore ascenders/accents: only where ink is within 60 of the line)
            top = ys[ys <= line + 60].max() - line
            bot = -ys[ys >= -60].min()
            print(f"  {ch}  top {top:+5.1f}  bottom {bot:+5.1f}")


def counters(p):
    y = p.xh * 0.5
    print(f"counters: white runs between ink at y = {y:.0f}")
    for ch in 'nhmuobdpqaegHNUO':
        f = fld(ch, p)
        yy = p.cap * 0.5 if ch.isupper() else y
        r = runs(row(f, yy), XS)
        gaps = [b2[0] - a1[1] - 1 for a1, b2 in zip(r, r[1:])]
        print(f"  {ch}  ink {[(int(a), int(b - a + 1)) for a, b in r]}  white {[int(g) for g in gaps]}")


def stress(p):
    print("stress: angle (deg, 0 = right, ccw) of thinnest and thickest stroke along rays")
    for ch in 'oOceCGQ06bdpq':
        f = fld(ch, p)
        ink = f < 0
        # counter centre: centroid of the white enclosed region nearest the glyph centre
        from scipy.ndimage import label
        lab, n = label(~ink)
        bg = lab[0, 0]
        best = None
        for k in range(1, n + 1):
            if k == bg:
                continue
            yy, xx = np.nonzero(lab == k)
            if len(yy) < 500:
                continue
            if best is None or len(yy) > best[0]:
                best = (len(yy), XS[xx].mean(), YS[yy].mean())
        if best is None:
            # open letters (c e G): centre of the bounding box of the x-height/cap band
            rows = np.where(ink.any(1))[0]
            cols = np.where(ink.any(0))[0]
            cx, cy = (XS[cols[0]] + XS[cols[-1]]) / 2, (YS[rows[0]] + YS[rows[-1]]) / 2
        else:
            _, cx, cy = best
        th = []
        for a in range(0, 360, 3):
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            inside, t0, t1 = False, None, None
            for r in range(5, 420):
                x, y = cx + dx * r, cy + dy * r
                i, j = int(round(y - E.Y0)), int(round(x - E.X0))
                if not (0 <= i < ink.shape[0] and 0 <= j < ink.shape[1]):
                    break
                if ink[i, j] and not inside:
                    inside, t0 = True, r
                elif inside and not ink[i, j]:
                    t1 = r
                    break
            if t0 is not None and t1 is not None:
                th.append((a, t1 - t0))
        if not th:
            continue
        # thickest on the left and right halves, thinnest on top and bottom halves
        def pick(lo, hi, fn):
            c = [t for t in th if lo <= t[0] < hi]
            return fn(c, key=lambda t: t[1]) if c else (None, None)
        tt = pick(30, 150, min); tb = pick(210, 330, min)
        kl = pick(120, 240, max); kr = [t for t in th if t[0] >= 300 or t[0] < 60]
        kr = max(kr, key=lambda t: t[1]) if kr else (None, None)
        print(f"  {ch}  thin top {tt[0]}°/{tt[1]}  thin bottom {tb[0]}°/{tb[1]}  "
              f"thick left {kl[0]}°/{kl[1]}  thick right {kr[0]}°/{kr[1]}")


if __name__ == '__main__':
    st = sys.argv[1] if len(sys.argv) > 1 else 'r'
    p = G.P('b' in st, 'i' in st)
    secs = sys.argv[2:] or ['colour', 'waist', 'overshoot', 'counters', 'stress']
    for s in secs:
        globals()[s](p)
        print()
