"""Kerning for Arboryx (proportional), computed from the outlines.

For every pair of kerning classes (a base letter or punctuation mark plus its accented forms), the
horizontal gap between the right edge of the left glyph and the left edge of the right glyph is
measured row by row (each row widened vertically by V units, so a stroke that comes close just
above or below still counts). The pair's optical gap is the mean of those gaps, capped at DMAX.
Its target is the mean of the two glyphs' own self-pair gaps (n|n, o|o, H|H ... are right by
construction of the spacing). The kern moves the pair a share K of the way to that target, never
closer than a minimum clearance, and is kept only if it is at least MIN_KERN units.

Output is class-based feaLib code for the 'kern' feature.
"""
import re
import unicodedata as ud

import numpy as np

ROW = 10                       # row spacing, units
Y_LO, Y_HI = -300, 1000
V = 50                         # vertical neighbourhood
DMAX = 320
K = 0.80                       # share of the difference to the target that is kerned (v2.400)
MIN_KERN = 12
MAX_NEG, MAX_POS = -150, 50

PUNCT = '.,:;!?\'"‘’“”‚„()[]{}-–—/«»‹›*&'
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'


def _edges(glyph, glyf):
    """Flattened outline edges (x0, y0, x1, y1) of a TrueType glyph."""
    coords, ends, flags = glyph.getCoordinates(glyf)
    segs = []
    start = 0
    for end in ends:
        pts = [(coords[i][0], coords[i][1], flags[i] & 1) for i in range(start, end + 1)]
        start = end + 1
        n = len(pts)
        if n < 2:
            continue
        # expand implied on-curve points, then flatten quadratic segments
        seq = []
        for i in range(n):
            x, y, on = pts[i]
            nx, ny, non = pts[(i + 1) % n]
            seq.append((x, y, on))
            if not on and not non:
                seq.append(((x + nx) / 2, (y + ny) / 2, 1))
        k0 = next(i for i, q in enumerate(seq) if q[2])
        seq = seq[k0:] + seq[:k0] + [seq[k0]]
        poly = [seq[0][:2]]
        i = 1
        while i < len(seq):
            x, y, on = seq[i]
            if on:
                poly.append((x, y))
                i += 1
            else:
                x0, y0 = poly[-1]
                x2, y2 = seq[i + 1][:2]
                for t in np.linspace(0.125, 1, 8):
                    a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
                    poly.append((a * x0 + b * x + c * x2, a * y0 + b * y + c * y2))
                i += 2
        poly = np.array(poly, float)
        segs.append(np.hstack([poly[:-1], poly[1:]]))
    return np.vstack(segs) if segs else np.zeros((0, 4))


def profile(glyph, glyf):
    """(xmin per row, xmax per row) over rows Y_LO..Y_HI; NaN where the row has no ink."""
    ys = np.arange(Y_LO, Y_HI, ROW) + ROW / 2
    e = _edges(glyph, glyf)
    lo = np.full(len(ys), np.nan)
    hi = np.full(len(ys), np.nan)
    if len(e) == 0:
        return lo, hi
    x0, y0, x1, y1 = e.T
    for i, y in enumerate(ys):
        m = ((y0 <= y) & (y < y1)) | ((y1 <= y) & (y < y0))
        if m.any():
            xs = x0[m] + (y - y0[m]) * (x1[m] - x0[m]) / (y1[m] - y0[m])
            lo[i], hi[i] = xs.min(), xs.max()
    return lo, hi


def _vmin(g):
    """Per-row minimum over the vertical neighbourhood (NaN-aware)."""
    r = int(V // ROW)
    out = np.full_like(g, np.nan)
    for i in range(len(g)):
        w = g[max(0, i - r):i + r + 1]
        if np.isfinite(w).any():
            out[i] = np.nanmin(w)
    return out


def gap_stats(L, R):
    """(optical gap, minimum raw gap) of the pair L|R, each given as (adv, lo, hi)."""
    advL, loL, hiL = L
    advR, loR, hiR = R
    g = (advL - hiL) + loR
    if not np.isfinite(g).any():
        return None
    gv = _vmin(g)
    m = np.isfinite(gv)
    opt = np.minimum(gv[m], DMAX).mean()
    return opt, np.nanmin(g)


def _cls(name):
    return re.sub(r'[^A-Za-z0-9_]', '_', name)


def kern_feature(font, glyph_of, metrics, p):
    import xprop
    glyf = font['glyf']
    cmap = {cp: n for cp, n in glyph_of.items()}
    keys = [ord(c) for c in LETTERS + PUNCT if ord(c) in cmap]
    # classes: each kerned glyph plus every glyph whose base it is
    members = {k: [cmap[k]] for k in keys}
    for cp, name in cmap.items():
        if cp in members:
            continue
        b = xprop._base(cp)
        if b in members and b != cp and ud.category(chr(cp)).startswith('L'):
            members[b].append(name)
    prof = {}
    for k in keys:
        name = cmap[k]
        lo, hi = profile(glyf[name], glyf)
        prof[k] = (metrics[name][0], lo, hi)
    selfgap = {}
    for k in keys:
        st = gap_stats(prof[k], prof[k])
        selfgap[k] = st[0] if st else None
    for ch, aim in getattr(p, 'aim', {}).items():       # a letter's pair target set by the caller
        selfgap[ord(ch)] = aim
    clear = p.S * 0.30
    pairs = []
    for a in keys:
        for b in keys:
            st = gap_stats(prof[a], prof[b])
            if st is None or selfgap[a] is None or selfgap[b] is None:
                continue
            opt, mn = st
            target = (selfgap[a] + selfgap[b]) / 2
            kern = K * (target - opt)
            kern = max(kern, clear - mn)                 # never closer than the clearance
            kern = int(round(min(max(kern, MAX_NEG), MAX_POS) / 2) * 2)
            if abs(kern) >= MIN_KERN:
                pairs.append((a, b, kern))
    lines = []
    for k in keys:
        lines.append(f"@kL_{_cls(cmap[k])} = [{' '.join(members[k])}];")
        lines.append(f"@kR_{_cls(cmap[k])} = [{' '.join(members[k])}];")
    lines.append("feature kern {")
    lines.append("  lookupflag IgnoreMarks;")
    for a, b, v in pairs:
        lines.append(f"  pos @kL_{_cls(cmap[a])} @kR_{_cls(cmap[b])} {v};")
    lines.append("} kern;")
    print(f"  kerning: {len(pairs)} class pairs")
    return "\n".join(lines)
