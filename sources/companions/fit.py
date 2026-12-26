"""Redraw outlines with few, well-placed points without changing their shape.

Each contour is sampled, split at its corners, long straight edges become single lines, and the curves between
get on-curve points at their x/y extremes and as few quadratics as stay within TOL units. A contour is replaced
only if no part of it moves more than MAX_DEV (3) units, it gains no hard fault and it is cleaner or has fewer
points; otherwise it keeps its old outline. Box drawing, blocks and the pinned figures are not touched.

    python fit.py IN.ttf OUT.ttf        (try it on a font; the build calls fit_font on its drafts)
"""
import math
import hashlib
import multiprocessing
import os
import pickle
import sys
from array import array

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

import check_outline as chk

MAX_DEV = 3.0          # units per 1000: the most any part of an outline may move
STEP = 1.5             # sampling distance
CORNER = 34.0          # degrees of turn over +-CORNER_D units that make a corner
CORNER_D = 5.0


def unit(v):
    n = math.hypot(v[0], v[1])
    return v / n if n > 1e-9 else np.array((1.0, 0.0))


def angle(u, v):
    return abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])))


def segments(c):
    """TrueType contour [(x, y, on)] -> [(p0, control or None, p1)]."""
    pts = [(np.array(p[:2], float), bool(p[2])) for p in c]
    full = []
    for i, (p, on) in enumerate(pts):
        q, qon = pts[i - 1]
        if not on and not qon:
            full.append(((p + q) / 2, True))
        full.append((p, on))
    k = next(i for i, (_, on) in enumerate(full) if on)
    full = full[k:] + full[:k + 1]
    out, i = [], 0
    while i < len(full) - 1:
        if full[i + 1][1]:
            out.append((full[i][0], None, full[i + 1][0]))
            i += 1
        else:
            out.append((full[i][0], full[i + 1][0], full[i + 2][0]))
            i += 2
    return out


def quad(p0, c, p1, n):
    t = np.linspace(0, 1, n + 1)[:, None]
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * c + t * t * p1


def polyline(segs, step=STEP):
    """Closed sample of the segments, the last point not repeating the first."""
    out = []
    for p0, c, p1 in segs:
        length = np.linalg.norm(p1 - p0) if c is None else np.linalg.norm(c - p0) + np.linalg.norm(p1 - c)
        n = max(1, int(math.ceil(length / step)))
        s = p0 + (p1 - p0) * np.linspace(0, 1, n + 1)[:, None] if c is None else quad(p0, c, p1, n)
        out.append(s[:-1])
    return np.concatenate(out)


def seg_dist(P, A, B):
    """Distance of each point of P to the nearest of the segments A[i]-B[i]."""
    d = B - A
    L = np.maximum((d * d).sum(1), 1e-12)
    best = np.empty(len(P))
    for s in range(0, len(P), 400):
        w = P[s:s + 400, None, :] - A[None]
        t = np.clip((w * d[None]).sum(2) / L, 0, 1)
        best[s:s + 400] = np.sqrt(((w - t[..., None] * d[None]) ** 2).sum(2).min(1))
    return best


def deviation(a, b):
    """Symmetric Hausdorff distance of two closed polylines."""
    return max(seg_dist(a, b, np.roll(b, -1, 0)).max(), seg_dist(b, a, np.roll(a, -1, 0)).max())


def chord_dev(Q):
    return float(seg_dist(Q, Q[:1], Q[-1:]).max())


def corners(P):
    """Indices of P where the outline turns sharply."""
    n = len(P)
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)
    total = seg.sum()
    s = np.concatenate(([0], np.cumsum(seg)))[:n]
    ss = np.concatenate((s - total, s, s + total))
    PP = np.concatenate((P, P, P))

    def at(x):
        return np.stack((np.interp(x, ss, PP[:, 0]), np.interp(x, ss, PP[:, 1])), 1)

    a, b = P - at(s - CORNER_D), at(s + CORNER_D) - P
    turn = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
    found = []
    for i in np.argsort(-turn):
        if turn[i] < CORNER:
            break
        if all(min(abs(s[i] - s[j]), total - abs(s[i] - s[j])) > CORNER_D for j in found):
            found.append(int(i))
    return sorted(found)


def line_runs(Q, tol, least):
    """Non-overlapping straight stretches (i, j) of an open polyline, at least `least` units long."""
    n = len(Q)
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))))

    def straight(i, j):
        if chord_dev(Q[i:j + 1]) > tol:
            return False
        k = max(2, (j - i) // 4)
        d = Q[j] - Q[i]
        return angle(Q[i + k] - Q[i], d) < 2.2 and angle(Q[j] - Q[j - k], d) < 2.2

    runs, cand = [], []
    i = 0
    while i < n - 1:
        j = int(np.searchsorted(s, s[i] + least))
        if j >= n:
            break
        if straight(i, j):
            lo, hi = j, n - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if straight(i, mid):
                    lo = mid
                else:
                    hi = mid - 1
            cand.append((i, lo))
        i += 3
    for i, j in sorted(cand, key=lambda r: s[r[0]] - s[r[1]]):
        for a, b in runs:                       # trim against the longer runs already taken
            if i < b and j > a:
                if i >= a and j <= b:
                    i = j
                    break
                if i < a:
                    j = min(j, a)
                else:
                    i = max(i, b)
        if s[j] - s[i] >= least * 0.8:
            runs.append((i, j))
    return sorted(runs)


def end_tangent(Q):
    """Direction of travel at Q[0]."""
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))))
    k = int(np.clip(np.searchsorted(s, min(5.0, s[-1] / 3)), 1, len(Q) - 1))
    k2 = int(min(2 * k, len(Q) - 1))
    d1 = unit(Q[k] - Q[0])
    return unit(2 * d1 - unit(Q[k2] - Q[0]))


def fit_curve(Q, t0, t1, tol, out, depth=0):
    """Append (control or None, end) pieces that follow Q from Q[0] to Q[-1]."""
    p0, p1 = Q[0], Q[-1]
    s = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))))
    if len(Q) < 4 or s[-1] < 5 or chord_dev(Q) <= min(tol, 0.8):
        out.append((None, p1))
        return
    # an on-curve point at each extreme
    best = None
    for ax in (0, 1):
        for sign in (1, -1):
            v = sign * Q[:, ax]
            top = v.max()
            over = top - max(v[0], v[-1])
            if over > 0.7 and (best is None or over > best[0]):
                m = np.flatnonzero(v > top - 0.35)
                best = (over, int(m[len(m) // 2]), ax)
    if best and 0 < best[1] < len(Q) - 1 and depth < 24:
        _, m, ax = best
        t = np.zeros(2)
        other = 1 - ax
        a, b = Q[max(m - 4, 0)], Q[min(m + 4, len(Q) - 1)]
        t[other] = 1.0 if b[other] >= a[other] else -1.0
        fit_curve(Q[:m + 1], t0, t, tol, out, depth + 1)
        fit_curve(Q[m:], t, t1, tol, out, depth + 1)
        return
    split = None
    cross = t0[0] * t1[1] - t0[1] * t1[0]
    if abs(cross) > 0.03:
        d = p1 - p0
        a = (d[0] * t1[1] - d[1] * t1[0]) / cross
        b = (t0[0] * d[1] - t0[1] * d[0]) / cross
        if a > 0.5 and b > 0.5:
            c = p0 + t0 * a
            curve = quad(p0, c, p1, max(8, int(s[-1] / STEP)))
            err = seg_dist(Q, curve[:-1], curve[1:])
            if err.max() <= tol and seg_dist(curve, Q[:-1], Q[1:]).max() <= tol * 1.3:
                out.append((c, p1))
                return
            split = int(err.argmax())
    if depth >= 24:
        out.append((None, p1))
        return
    lo, hi = np.searchsorted(s, s[-1] * 0.3), np.searchsorted(s, s[-1] * 0.7)
    m = int(np.clip(split if split is not None else len(Q) // 2, max(lo, 1), min(hi, len(Q) - 2)))
    t = unit(Q[min(m + 3, len(Q) - 1)] - Q[max(m - 3, 0)])
    fit_curve(Q[:m + 1], t0, t, tol, out, depth + 1)
    fit_curve(Q[m:], t, t1, tol, out, depth + 1)


def outline(pts):
    return polyline(segments(pts))


def reduce_points(pts, P, tol):
    """Remove every smooth on-curve point whose two neighbouring pieces can be one line or one curve."""
    def nearest(q):
        return int(((P - q) ** 2).sum(1).argmin())

    changed = True
    while changed:
        changed = False
        n = len(pts)
        if n < 6:
            break
        ons = [i for i in range(n) if pts[i][2]]
        for k, i in enumerate(ons):
            a, b = ons[k - 1], ons[(k + 1) % len(ons)]
            if a == i or b == i or a == b:
                continue
            left = [pts[(a + m) % n] for m in range((i - a) % n + 1)]
            right = [pts[(i + m) % n] for m in range((b - i) % n + 1)]
            if len(left) > 3 or len(right) > 3:
                continue
            p, q, mid = np.array(left[0][:2], float), np.array(right[-1][:2], float), np.array(pts[i][:2], float)
            before = np.array(left[-2][:2], float)
            after = np.array(right[1][:2], float)
            t_in, t_out = unit(mid - before), unit(after - mid)
            if angle(t_in, t_out) > 9:          # a corner stays
                continue
            if any((mid[ax] - p[ax]) * (q[ax] - mid[ax]) < -0.5 for ax in (0, 1)):   # an extreme stays
                continue
            ia, ib = nearest(p), nearest(q)
            Q = P[np.arange(ia, ib + 1 if ib > ia else ib + len(P) + 1) % len(P)]
            if len(Q) < 3:
                continue
            new = None
            if chord_dev(Q) <= min(tol, 0.9):
                new = []
            else:
                t0 = unit(np.array(left[1][:2], float) - p)
                t1 = unit(q - np.array(right[-2][:2], float))
                cross = t0[0] * t1[1] - t0[1] * t1[0]
                if abs(cross) > 0.03:
                    d = q - p
                    u = (d[0] * t1[1] - d[1] * t1[0]) / cross
                    v = (t0[0] * d[1] - t0[1] * d[0]) / cross
                    if u > 0.5 and v > 0.5:
                        c = np.round(p + t0 * u)
                        curve = quad(p, c, q, max(8, len(Q)))
                        if seg_dist(Q, curve[:-1], curve[1:]).max() <= tol and seg_dist(curve, Q[:-1], Q[1:]).max() <= tol * 1.3:
                            new = [(int(c[0]), int(c[1]), False)]
            if new is None:
                continue
            rolled = pts[a:] + pts[:a]
            size = (b - a) % n
            pts = [rolled[0]] + new + rolled[size:]
            changed = True
            break
    return pts


def meet(p, d, q, e):
    cross = d[0] * e[1] - d[1] * e[0]
    if abs(cross) < 0.05:
        return None
    w = q - p
    return p + d * ((w[0] * e[1] - w[1] * e[0]) / cross)


def fit_contour(c, tol, least):
    """[(x, y, on)] -> redrawn [(x, y, on)], or None."""
    segs = segments(c)
    P = polyline(segs)
    if len(P) < 8:
        return None
    cs = corners(P)
    if len(cs) < 2:                              # a smooth ring: break it at its left and right extremes
        cs = sorted(set(cs + [int(P[:, 0].argmin()), int(P[:, 0].argmax())]))
    n = len(P)
    P = P.copy()
    sections = []                                # (indices of a corner-to-corner stretch)
    for k, i in enumerate(cs):
        j = cs[(k + 1) % len(cs)]
        sections.append(np.arange(i, j + 1 if j > i else j + n + 1) % n)
    runs = []
    for idx in sections:
        Q = P[idx]
        if len(Q) > 2 and chord_dev(Q) <= 1.0:
            runs.append([(0, len(Q) - 1)])
        else:
            runs.append(line_runs(Q, 0.7, least))
    # sharpen: a corner between two straight edges is where those edges meet
    for k, i in enumerate(cs):
        a, b = sections[k - 1], sections[k]
        if runs[k - 1] and runs[k] and runs[k - 1][-1][1] == len(a) - 1 and runs[k][0][0] == 0:
            u, v = runs[k - 1][-1], runs[k][0]
            p, q = P[a[u[0]]], P[b[v[1]]]
            x = meet(p, unit(P[a[u[1] - min(2, u[1] - u[0] - 1) if u[1] - u[0] > 2 else u[1]]] - p), q,
                     unit(q - P[b[min(v[0] + 2, v[1] - 1) if v[1] - v[0] > 2 else v[0]]]))
            if x is not None and np.linalg.norm(x - P[i]) <= MAX_DEV:
                P[i] = x
    # level and upright edges
    for idx, rr in zip(sections, runs):
        for a, b in rr:
            p, q = P[idx[a]].copy(), P[idx[b]].copy()
            for ax in (0, 1):
                if abs(p[ax] - q[ax]) <= 1.2 and abs(p[1 - ax] - q[1 - ax]) > 15:
                    v = float(np.round(np.median(P[idx[a:b + 1], ax])))
                    P[idx[a], ax] = v
                    P[idx[b], ax] = v
    out = []                                     # (control or None, end, is_corner_end)
    for idx, rr in zip(sections, runs):
        Q = P[idx]
        marks = []
        pos = 0
        for a, b in rr:
            if a > pos:
                marks.append((pos, a, False))
            marks.append((a, b, True))
            pos = b
        if pos < len(Q) - 1:
            marks.append((pos, len(Q) - 1, False))
        for m, (a, b, is_line) in enumerate(marks):
            if is_line:
                out.append((None, Q[b]))
                continue
            sub = Q[a:b + 1]
            t0 = unit(Q[a] - Q[marks[m - 1][0]]) if m and marks[m - 1][2] else end_tangent(sub)
            if m + 1 < len(marks) and marks[m + 1][2]:
                t1 = unit(Q[marks[m + 1][1]] - Q[b])
            else:
                t1 = -end_tangent(sub[::-1])
            fit_curve(sub, t0, t1, tol, out)
    # assemble and round
    pts = []
    for ctrl, end in out:
        if ctrl is not None:
            pts.append((int(round(ctrl[0])), int(round(ctrl[1])), False))
        pts.append((int(round(end[0])), int(round(end[1])), True))
    return tidy(reduce_points(tidy(pts), P, tol))


def tidy(pts):
    """Drop doubled points, tiny lines, controls that sit on their ends and points in the middle of a line."""
    changed = True
    while changed and len(pts) > 3:
        changed = False
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            if not b[2]:
                if b[:2] == a[:2] or b[:2] == c[:2]:
                    del pts[i]
                    changed = True
                    break
                continue
            if a[2] and math.dist(a[:2], b[:2]) < 3.2:
                del pts[i]
                changed = True
                break
            if a[2] and c[2]:
                u = np.subtract(b[:2], a[:2])
                v = np.subtract(c[:2], b[:2])
                d = np.subtract(c[:2], a[:2])
                L = math.hypot(*d)
                if L and abs(d[0] * u[1] - d[1] * u[0]) / L <= 0.6 and np.dot(u, v) > 0:
                    del pts[i]
                    changed = True
                    break
    return pts


def hard(cons):
    return sum(v for k, v in chk.check(cons).items() if k in chk.HARD)


def own_faults(c):
    """Hard faults of one contour by itself (a counter alone always reads as running the wrong way)."""
    return sum(v for k, v in chk.check([c]).items() if k in chk.HARD and k != 'contour direction')


def touch_up(c):
    """The same curves with a point put at each x or y extreme that lacks one, and spare points removed."""
    out = []
    for p0, ctrl, p1 in segments(c):
        cuts = []
        if ctrl is not None:
            for ax in (0, 1):
                den = p0[ax] - 2 * ctrl[ax] + p1[ax]
                if abs(den) > 1e-9:
                    t = (p0[ax] - ctrl[ax]) / den
                    top = (1 - t) ** 2 * p0[ax] + 2 * t * (1 - t) * ctrl[ax] + t * t * p1[ax]
                    if .02 < t < .98 and abs(top - (p1[ax] if t > .5 else p0[ax])) > .7:
                        cuts.append(t)
        start, done = p0, 0.0
        for t in sorted(cuts):
            u = (t - done) / (1 - done)
            a, b = start + (ctrl - start) * u, ctrl + (p1 - ctrl) * u
            mid = a + (b - a) * u
            out.append((a, mid))
            start, ctrl, done = mid, b, t
        out.append((ctrl, p1))
    pts = []
    for ctrl, end in out:
        if ctrl is not None:
            pts.append((int(round(ctrl[0])), int(round(ctrl[1])), False))
        pts.append((int(round(end[0])), int(round(end[1])), True))
    return tidy(pts)


def shape_of(c):
    """A contour wherever it stands: its points from the first one."""
    x0, y0 = c[0][0], c[0][1]
    return tuple((x - x0, y - y0, on) for x, y, on in c)


def best_contour(c, drawn=False):
    """The redrawn contour, or the old one where no redraw is good enough.
    drawn: a curve of the hand-drawn letters (Bold, Italic, Bold Italic). A clean one stays as drawn, a faulty one
    first gets the smallest repair; refitting it turns its curves into flats and corners."""
    if len(c) < 5:
        return c, 0.0
    old = polyline(segments(c))
    if drawn:
        if not own_faults(c):
            return c, 0.0
        light = touch_up(c)
        if len(light) >= 3 and not own_faults(light):
            dev = deviation(old, polyline(segments(light)))
            if dev <= MAX_DEV:
                return light, dev
    before = hard([c])
    best = None
    for tol, least in ((1.3, 55), (0.9, 70), (0.6, 90), (1.3, 30)):
        new = fit_contour(c, tol, least)
        if not new or len(new) < 3:
            continue
        dev = deviation(old, polyline(segments(new)))
        if dev > MAX_DEV:
            continue
        after = hard([new])
        if after > before or not (after < before or len(new) <= 0.92 * len(c)):
            continue
        key = (after, len(new))
        if best is None or key < best[0]:
            best = (key, new, dev)
        if after == 0:
            break
    return (best[1], best[2]) if best else (c, 0.0)


def skipped(font, keep_names=()):
    """Glyphs that are never redrawn: box drawing and blocks (they must tile) and the pinned figures."""
    cmap = font.getBestCmap()
    out = {n for cp, n in cmap.items() if 0x2500 <= cp <= 0x259F}
    for cp in (0x37, 0x39, 0x36, 0x2077, 0x2087, 0x2150, 0x215E, 0x2076, 0x2079, 0x2086, 0x2089, 0x2151, 0x2159, 0x215A):
        if cp in cmap:
            out.add(cmap[cp])
    return out | set(keep_names)


def read(glyph):
    cons, s = [], 0
    for e in glyph.endPtsOfContours:
        cons.append([(int(glyph.coordinates[i][0]), int(glyph.coordinates[i][1]), bool(glyph.flags[i] & 1))
                     for i in range(s, e + 1)])
        s = e + 1
    return cons


def _overlapping(g, glyf):
    """True when the glyph's contours overlap or cross themselves."""
    import pathops
    p = pathops.Path()
    g.draw(p.getPen(), glyf)
    q = pathops.simplify(p)
    return abs(abs(q.area) - abs(p.area)) > .5 or len(list(q.contours)) != len(list(p.contours))


def _remade(font):
    """Glyph names of the letters kin.py makes again from the redrawn ones."""
    import kin
    cmap = font.getBestCmap()
    return {cmap[ord(c)] for c in kin.SPEC if ord(c) in cmap}


def _hard(cons, font):
    """Hard faults of contours [(x, y, on)] by the outline check (check_outline.py)."""
    import check_outline
    zones = font.__dict__.setdefault('_zones', check_outline.zones_of(font))
    bad = check_outline.check([[(x, y, int(on)) for x, y, on in c] for c in cons], font['head'].unitsPerEm, zones)
    return sum(v for k, v in bad.items() if k in check_outline.HARD)


def _remembered(label):
    """(file, {(contour, drawn): result}) from earlier builds, when ARBORYX_FIT_CACHE names a folder: a contour always gives the
    same result, so only new ones are worked out. The file belongs to this version of fit.py and check_outline.py."""
    folder = os.environ.get('ARBORYX_FIT_CACHE')
    if not folder:
        return None, {}
    here = os.path.dirname(os.path.abspath(__file__))
    code = b''.join(open(os.path.join(here, f), 'rb').read() for f in ('fit.py', 'check_outline.py'))
    os.makedirs(folder, exist_ok=True)
    store = os.path.join(folder, f'{os.path.basename(label)}-{hashlib.sha256(code).hexdigest()[:12]}.pkl')
    if not os.path.exists(store):
        return store, {}
    with open(store, 'rb') as f:
        return store, pickle.load(f)


def fit_font(font, label='', keep=(), drawn=()):
    """Redraw the simple glyphs of an open, unhinted TTFont in place. Returns {name: largest move}.
    drawn: names of the hand-drawn glyphs; their curves, wherever they recur (accented letters), are kept."""
    glyf, hmtx = font['glyf'], font['hmtx']
    skip = skipped(font, keep)
    strict = _remade(font)
    moved, todo = {}, {}
    for name in font.getGlyphOrder():
        g = glyf[name]
        if name not in skip and not g.isComposite() and g.numberOfContours > 0:
            todo[name] = read(g)
    keys = sorted({tuple(c) for cons in todo.values() for c in cons})   # many contours recur
    mine = {shape_of(c) for name in drawn for c in todo.get(name, ())}
    asked = [(k, shape_of(k) in mine) for k in keys]
    store, known = _remembered(label)
    new = [a for a in asked if a not in known]
    if new:
        with multiprocessing.Pool(int(os.environ.get('ARBORYX_FIT_WORKERS') or min(os.cpu_count() or 4, 14))) as pool:   # fewer when memory is short
            known.update(zip(new, pool.starmap(best_contour, [(list(k), d) for k, d in new], chunksize=6)))
        if store:
            with open(store, 'wb') as f:
                pickle.dump(known, f)
    cache = {k: known[k, d] for k, d in asked}
    for name, cons in todo.items():
        g = glyf[name]
        new, worst, changed = [], 0.0, False
        for c in cons:
            key = tuple(c)
            nc, dev = cache[key]
            changed |= list(nc) != c
            worst = max(worst, dev)
            new.append(nc)
        if not changed:
            continue
        if name in strict:                         # a remade letter: lines that bend by a unit or two made one
            import kin
            new = [[(x, y, bool(f)) for (x, y), f in kin._clamped(kin._straightened([((x, y), int(on)) for x, y, on in c]))]
                   for c in new]
        flat = [p for c in new for p in c]
        old_state = (g.coordinates, g.flags, g.endPtsOfContours)
        clean_before = not _overlapping(g, glyf)
        g.coordinates = GlyphCoordinates([(x, y) for x, y, _ in flat])
        g.flags = array('B', [1 if on else 0 for _, _, on in flat])
        ends, total = [], 0
        for c in new:
            total += len(c)
            ends.append(total - 1)
        g.endPtsOfContours = ends
        if clean_before and _overlapping(g, glyf):   # the moved points made the outline cross itself: keep the old one
            g.coordinates, g.flags, g.endPtsOfContours = old_state
            continue
        if name in strict and _hard(new, font) > _hard(cons, font):   # a remade letter (kin.py): no new hard fault
            g.coordinates, g.flags, g.endPtsOfContours = old_state
            continue
        gap = hmtx[name][1] - g.xMin               # a few base glyphs place the outline by a different lsb
        g.program = ttProgram.Program()
        g.program.fromBytecode(b'')
        g.recalcBounds(glyf)
        hmtx[name] = (hmtx[name][0], g.xMin + gap)
        moved[name] = worst
    print(f'fit {label}: {len(moved)} glyphs redrawn, largest move {max(moved.values(), default=0):.2f}', flush=True)
    return moved


def redraw(font, label, keep=(), drawn=()):
    """fit_font, then flatten any hump the moved points made. Returns the names of the changed glyphs.
    keep: glyphs drawn by hand with clean points already (handlc.py), left exactly as drawn."""
    import humps
    import repair
    moved = fit_font(font, label, keep, drawn)
    stepped = repair.clean_font(font, set(skipped(font, keep)), label)    # steps and combs at the joins of parts
    humps.flatten(font, list(moved) + stepped)
    return list(dict.fromkeys(list(moved) + stepped))


if __name__ == '__main__':
    f = TTFont(sys.argv[1])
    fit_font(f, sys.argv[1])
    f.save(sys.argv[2])
