"""Sidebearings of the redrawn letters, taken from the rhythm of the live Regular.

Per letter and side the Regular has a value: sidebearing from the outermost ink of the zone (x-height
or cap height) plus the mean depth of the white that opens into the letter, limited to DEPTH. Its
difference from n (lowercase) or H (capitals) is the optical correction the Regular uses there. The
new faces keep their own n and H spacing and apply the Regular's corrections to their own outlines,
measured upright (the italic shear keeps every horizontal distance, so italics are spaced the same
way). The result is blended with the hand-set value and never moves more than LIMIT from it.
"""
import os
import sys

import numpy as np
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
from paths import BASE  # noqa: E402
from xkern import _edges  # noqa: E402

ROW = 10
ZONE = {False: (0, 520, 78), True: (0, 700, 105)}      # capital?: bottom, top, depth
BLEND = .65
LIMIT = 28
SKIP = set('ªºĳĲﬀﬁﬂﬃﬄ')
ITALIC_AS = {'a': ('d', 'd')}       # forms the Regular does not have: whose sides they resemble
SIDES_AS = {'Ə': ('O', 'O')}        # redrawn wider than the base letter (2026-12-17): spaced as the O
SYMMETRIC = set('AHIMOTUVWXYovwx')
OPEN = set('ATVWXY')                # capitals whose zone extreme is a single point: may sit at 0
POINTED = {'A': (-4, -4), 'X': (-2, -2), 'J': (-10, 14), 'v': (6, 6), 'w': (6, 6), 'x': (4, 6), 'y': (6, 6),
           'Æ': (-4, 14)}           # least (left, right) sidebearing
# Proportional Italic only: (left, right) changes towards equal white in running text. The Regular's
# corrections leave the italic rounds, diagonals and the right of f a little open.
ITALIC_TRIM = {'a': (-2, 0), 'c': (-2, -4), 'd': (-2, 0), 'e': (-4, -2), 'f': (-2, -10), 'g': (0, -4),
               'h': (-2, -2), 'j': (-6, 0), 'k': (0, -4), 'o': (-6, 0), 's': (-4, -2), 't': (-4, -2),
               'u': (-2, 0), 'v': (-4, -4), 'w': (-4, -4), 'x': (-4, -2), 'y': (-6, -2), 'z': (-2, 0)}
# The right sidebearing of the proportional r is set outright: the white under its arm made the
# measured value too small, and the arm ran into the next letter.
R_RIGHT = {'B': 37, 'I': 32, 'BI': 35}


def shape_edges(shape):
    segs = []
    for c in shape.contours():
        pts = [tuple(c[0])]
        p0 = c[0]
        for s in c[1:]:
            if len(s) == 2:
                pts.append(s)
            else:
                for t in np.linspace(1 / 16, 1, 16):
                    u = 1 - t
                    pts.append(tuple(u ** 3 * p0[j] + 3 * u * u * t * s[j] + 3 * u * t * t * s[2 + j]
                                     + t ** 3 * s[4 + j] for j in (0, 1)))
            p0 = s[-2:]
        pts.append(pts[0])
        a = np.array(pts, float)
        segs.append(np.hstack([a[:-1], a[1:]]))
    return np.vstack(segs)


def measure(edges, capital):
    """(leftmost ink, rightmost ink, left depth, right depth) inside the zone."""
    y0, y1, depth = ZONE[capital]
    ax, ay, bx, by = edges.T
    lo, hi = [], []
    for y in np.arange(y0, y1, ROW) + ROW / 2 + .13:
        m = ((ay <= y) & (y < by)) | ((by <= y) & (y < ay))
        if m.any():
            xs = ax[m] + (y - ay[m]) * (bx[m] - ax[m]) / (by[m] - ay[m])
            lo.append(xs.min())
            hi.append(xs.max())
        else:
            lo.append(np.nan)
            hi.append(np.nan)
    lo, hi = np.array(lo), np.array(hi)
    zl, zr = np.nanmin(lo), np.nanmax(hi)
    dl = np.where(np.isfinite(lo), np.minimum(lo - zl, depth), depth).mean()
    dr = np.where(np.isfinite(hi), np.minimum(zr - hi, depth), depth).mean()
    return zl, zr, dl, dr


class Regular:
    def __init__(self, path=None):
        f = TTFont(path or os.path.join(BASE, 'Arboryx-Regular.ttf'))
        self.glyf, self.hmtx, self.cmap = f['glyf'], f['hmtx'], f.getBestCmap()
        self.cache = {}

    def sides(self, ch):
        """(left value, right value) of a letter in the Regular."""
        if ch not in self.cache:
            name = self.cmap[ord(ch)]
            zl, zr, dl, dr = measure(_edges(self.glyf[name], self.glyf), ch.isupper())
            self.cache[ch] = (zl + dl, self.hmtx[name][0] - zr + dr)
        return self.cache[ch]


def spaced(drawn, regular=None, report=None, extra=None):
    """A copy of the glyph registry whose letters carry the new sidebearings.
    extra: name -> (drawing, character, left model, right model) for letters the Regular does not
    have (the Cyrillic): a side with a Latin model takes that letter's correction, a side without one
    stays as drawn."""
    reg = regular or Regular()
    anchors = {}
    out = dict(drawn)

    def hand(p, ch, released=False):
        fn = drawn[ch]
        if released:                    # the letters spaced against n stay where they are when n is redrawn (bi_set.py)
            fn = getattr(fn, 'old', fn)
        shape, lsb, ref, rsb = fn(p)
        zl, zr, dl, dr = measure(shape_edges(shape), ch.isupper())
        return shape, lsb, ref, rsb, zl, zr, dl, dr, lsb + zl, ref + rsb - zr

    def fn_for(ch):
        def fn(p):
            shape, lsb, ref, rsb, zl, zr, dl, dr, hl, hr = hand(p, ch)
            model = 'H' if ch.isupper() else 'n'
            key = (p.style, p.mono, model)
            if key not in anchors:
                h = hand(p, model, released=True)
                anchors[key] = (h[8] + h[6], h[9] + h[7])
            tl, tr = anchors[key]
            ml, mr = ITALIC_AS.get(ch, (ch, ch)) if p.italic else (ch, ch)
            ml, mr = SIDES_AS.get(ch, (ml, mr))
            base = reg.sides(model)
            auto_l = tl + (reg.sides(ml)[0] - base[0]) - dl
            auto_r = tr + (reg.sides(mr)[1] - base[1]) - dr
            nl = hl + float(np.clip(BLEND * (auto_l - hl), -LIMIT, LIMIT))
            nr = hr + float(np.clip(BLEND * (auto_r - hr), -LIMIT, LIMIT))
            if ch in SYMMETRIC:
                d = ((nl - hl) + (nr - hr)) / 2
                nl, nr = hl + d, hr + d
            # a serif or terminal never touches the sidebearing line unless it was drawn there
            if ch.isupper() and ch not in OPEN:
                nl, nr = max(nl, min(hl, 14)), max(nr, min(hr, 14))
            else:
                # diagonals and hooks keep their serif tips off the neighbour's; pairs kern them in
                least = POINTED.get(ch)
                nl, nr = max(nl, min(hl, 0), least[0] if least else nl), max(nr, min(hr, 0), least[1] if least else nr)
            if p.style == 'I' and not p.mono:
                dl_, dr_ = ITALIC_TRIM.get(ch, (0, 0))
                nl, nr = nl + dl_, nr + dr_
            if report is not None:
                report[(p.style, ch)] = (round(hl), round(nl), round(hr), round(nr))
            if ch == 'r' and not p.mono and p.style in R_RIGHT:
                return shape, nl - zl, ref, R_RIGHT[p.style]
            return shape, nl - zl, ref, zr + nr - ref
        return fn

    def fn_modelled(draw, ch, models):
        def fn(p):
            shape, lsb, ref, rsb = draw(p)
            zl, zr, dl, dr = measure(shape_edges(shape), ch.isupper())
            ink = [lsb + zl, ref + rsb - zr]
            model = 'H' if ch.isupper() else 'n'
            base = reg.sides(model)
            if p.style == 'R':               # the Regular's own n and H, and its full correction
                target, blend = base, 1.0
            else:
                key = (p.style, p.mono, model)
                if key not in anchors:
                    h = hand(p, model, released=True)
                    anchors[key] = (h[8] + h[6], h[9] + h[7])
                target, blend = anchors[key], BLEND
            new = list(ink)
            for side, other in enumerate(models):
                if other is None:
                    continue
                auto = target[side] + (reg.sides(other)[side] - base[side]) - (dl, dr)[side]
                new[side] = ink[side] + float(np.clip(blend * (auto - ink[side]), -LIMIT, LIMIT))
                floor = min(ink[side], 14 if ch.isupper() else 0)
                new[side] = max(new[side], floor)
                if p.style == 'I' and not p.mono:
                    new[side] += ITALIC_TRIM.get(other, (0, 0))[side]
            return shape, new[0] - zl, ref, zr + new[1] - ref
        return fn

    for ch in drawn:
        if len(ch) == 1 and ch.isalpha() and ch not in SKIP and ord(ch) in reg.cmap:
            out[ch] = fn_for(ch)
    for name, (draw, ch, left, right) in (extra or {}).items():
        out[name] = fn_modelled(draw, ch, (left, right))
    return out
