"""Humps on flat edges: found, flattened, and checked (2026-12-11).

The two Regulars were traced from distance fields in which every serif is joined to its stem by a smooth union
(glyphs.bracket -> engine.SU). Where the serif's outer face and the stem's end lie on the same line (the cap height,
the baseline, the x-height), the smooth union also adds material on that face, about a quarter of the bracket
radius (22 / 4 = 5.5 units in the Regular): the flat top of B, K, L, M, N, R, U ... rises into a low hump over the
stem, and the feet sag below the baseline. engine.SU now leaves such faces flat (see glyphs.bracket), but the
pinned base Regulars still carry the humps, so this module flattens them, and `check` finds any that come back.

A hump: along one contour, a stretch of outline that leaves a flat edge and comes back to the same level, bulging
outward (into the white) by HUMP_MIN..HUMP_MAX units (measured on the curve, not its control points) over at most SPAN units, with straight, level outline
(fitted slope at most FLAT) of at least FLANK units on both sides at that level (within LEVEL_TOL), and shaped as a plateau: it reaches 0.7 of its height
within SHOULDER units (or SHOULDER_FRAC of its span) of both ends. Domes (the round top of an apostrophe, the
overshoot of a bowl) climb gradually and are left alone. Outward is read from the contour direction (TrueType fills
to the right of travel: an edge travelled towards +x has ink below it). The flattened hump has every point of the
stretch, and of SHOULDER_PAD units of flank on each side, that lies beyond the level moved onto it, vertically
only; nothing else moves.
"""
import math
import sys

from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables import ttProgram

HUMP_MIN, HUMP_MAX, SPAN, FLANK, LEVEL_TOL, FLAT = 2.5, 9.0, 360.0, 8.0, 1.5, 0.1
SHOULDER, SHOULDER_FRAC, SHOULDER_PAD = 24.0, 0.22, 12.0


def _contours(glyph, glyf):
    c, ends, fl = glyph.getCoordinates(glyf)
    out, s = [], 0
    for e in ends:
        out.append([[float(x), float(y), fl[i] & 1] for i, (x, y) in enumerate(c[s:e + 1], s)])
        s = e + 1
    return out


def _samples(pts, m=8):
    """The contour as a closed polyline: [(x, y, first, last)], first..last the raw point indices (cyclic) of the
    piece the sample lies on."""
    n = len(pts)
    if not any(p[2] for p in pts):
        return []
    s0 = next(k for k in range(n) if pts[k][2])
    out = []
    start, start_idx, ctrl, ctrl_idx = pts[s0][:2], s0, None, None
    for step in range(1, n + 1):
        k = (s0 + step) % n
        p = pts[k]
        if p[2]:
            if ctrl is None:
                out += [(start[0] + (p[0] - start[0]) * t / m, start[1] + (p[1] - start[1]) * t / m, start_idx, k)
                        for t in range(1, m + 1)]
            else:
                out += [(*_qpt(start, ctrl, p[:2], t / m), start_idx, k) for t in range(1, m + 1)]
            start, start_idx, ctrl = p[:2], k, None
        else:
            if ctrl is not None:
                mid = ((ctrl[0] + p[0]) / 2, (ctrl[1] + p[1]) / 2)
                out += [(*_qpt(start, ctrl, mid, t / m), start_idx, k) for t in range(1, m + 1)]
                start, start_idx = mid, ctrl_idx
            ctrl, ctrl_idx = p[:2], k
    return out


def _qpt(a, c, b, t):
    u = 1 - t
    return (u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1])


def _level_runs(S):
    """Stretches of the polyline that run level: [(first, last, Y, sense, flat)] over sample indices (cyclic), each
    at least FLANK units long, travelling one way in x; flat when its fitted slope is at most FLAT."""
    n = len(S)
    runs, k = [], 0
    # start somewhere that is not inside a run, so that no run wraps unseen
    while k < n:
        Y = round(S[k][1])
        sense, e = 0, k
        while e + 1 < k + n:
            q, r = S[e % n], S[(e + 1) % n]
            if abs(r[1] - Y) > LEVEL_TOL:
                break
            dx = r[0] - q[0]
            if abs(dx) > 0.01:
                sd = 1 if dx > 0 else -1
                if sense and sd != sense:
                    break
                sense = sense or sd
            e += 1
        if sense and runs and runs[-1][1] + 1 >= k - 1 and runs[-1][3] == sense and abs(runs[-1][2] - Y) <= 1:
            k = runs.pop()[0]                           # continues the previous run at the same level: one run
        if sense and abs(S[e % n][0] - S[k][0]) >= FLANK:
            seg = [S[t % n] for t in range(k, e + 1)]
            ys = sorted(p[1] for p in seg)
            mx = sum(p[0] for p in seg) / len(seg)
            my = sum(p[1] for p in seg) / len(seg)
            sxx = sum((p[0] - mx) ** 2 for p in seg)
            slope = sum((p[0] - mx) * (p[1] - my) for p in seg) / sxx if sxx else 0.0
            runs.append((k, e, round(ys[len(ys) // 2]), sense, abs(slope) <= FLAT))
            k = e + 1
        else:
            k += 1
    return runs


def humps(pts):
    """[(first, last, Y, height, span, x0, x1, outward)] for each hump in one contour: raw points first..last
    (cyclic) hold it, between x0 and x1; outward is +1 (hump above Y) or -1."""
    S = _samples(pts)
    n = len(S)
    if n < 4:
        return []
    # begin the walk at the steepest step, which no level run can contain
    s0 = max(range(n), key=lambda t: abs(S[(t + 1) % n][1] - S[t][1]) - abs(S[(t + 1) % n][0] - S[t][0]))
    S = S[s0 + 1:] + S[:s0 + 1]
    runs = _level_runs(S)
    found = []
    pairs = []
    for t, r1 in enumerate(runs):                      # r1 and the next run back at its level (runs on the hump between)
        for r2 in runs[t + 1:t + 12]:
            if r2[3] != r1[3]:
                break
            if abs(r2[2] - r1[2]) <= 1:
                pairs.append((r1, r2))
                break
    for r1, r2 in pairs:
        if not (r1[4] and r2[4]):                      # flanks must be straight and level, not the sides of a crown
            continue
        a, b = r1[1], r2[0]
        if b < a:
            b += n
        if b - a < 2:
            continue
        sense = r1[3]
        out_dir = 1 if sense > 0 else -1                # +x travel: ink below, outward is +y
        Y = round((r1[2] + r2[2]) / 2)
        gap = [S[t % n] for t in range(a, b + 1)]
        x0, x1 = gap[0][0], gap[-1][0]
        span = abs(x1 - x0)
        if span < 8 or span > SPAN:
            continue
        if any((gap[t + 1][0] - gap[t][0]) * sense < -0.5 for t in range(len(gap) - 1)):
            continue
        offs = [(p[1] - Y) * out_dir for p in gap]
        h = max(offs)
        if min(offs) < -LEVEL_TOL or h < HUMP_MIN or h > HUMP_MAX:
            continue
        # a plateau, not a dome: the outline reaches 0.7 of the height close to both ends
        high = [t for t, o in enumerate(offs) if o >= 0.7 * h]
        rise, fall = abs(gap[high[0]][0] - x0), abs(x1 - gap[high[-1]][0])
        if max(rise, fall) > max(SHOULDER, SHOULDER_FRAC * span):
            continue
        found.append((gap[0][2], gap[-1][3], Y, h, span, min(x0, x1), max(x0, x1), out_dir))
    return found


def flatten_glyph(glyph, glyf):
    """(new glyph, humps flattened as [(Y, height, span)]) or (None, [])."""
    if glyph.numberOfContours <= 0 or glyph.isComposite():
        return None, []
    contours = _contours(glyph, glyf)
    done = []
    for pts in contours:
        n = len(pts)
        for first, last, Y, h, span, x0, x1, side in humps(pts):
            # the shoulders reach a little into the flanks (within LEVEL_TOL of the line): flatten those too
            lo, hi = x0 - SHOULDER_PAD, x1 + SHOULDER_PAD
            while (last - first) % n < n - 1 and lo <= pts[(first - 1) % n][0] <= hi \
                    and abs(pts[(first - 1) % n][1] - Y) <= HUMP_MAX:
                first = (first - 1) % n
            while (last - first) % n < n - 1 and lo <= pts[(last + 1) % n][0] <= hi \
                    and abs(pts[(last + 1) % n][1] - Y) <= HUMP_MAX:
                last = (last + 1) % n
            for k in range(0, (last - first) % n + 1):
                p = pts[(first + k) % n]
                if lo <= p[0] <= hi and (p[1] - Y) * side > 0:
                    p[1] = float(Y)
            done.append((Y, round(h, 1), round(span)))
    if not done:
        return None, []
    g = Glyph()
    coords, flags, ends = [], bytearray(), []
    for pts in contours:
        coords += [(int(round(x)), int(round(y))) for x, y, _ in pts]
        flags += bytes(on for _, _, on in pts)
        ends.append(len(coords) - 1)
    g.numberOfContours = len(ends)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(coords), flags, ends
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(glyf)
    return g, done


def flatten(font, names=None):
    """Flatten the humps of every glyph (or of `names`) in place. hmtx keeps the advance and lsb (only y moves).
    Returns {name: [(Y, height, span)]}."""
    glyf = font['glyf']
    report = {}
    for name in (names if names is not None else font.getGlyphOrder()):
        if name not in glyf.glyphs:
            continue
        g, done = flatten_glyph(glyf[name], glyf)
        if g is not None:
            glyf[name] = g
            report[name] = done
    return report


def check(font):
    """{name: [(Y, height, span)]} for every glyph that still has a hump."""
    glyf = font['glyf']
    out = {}
    for name in font.getGlyphOrder():
        g = glyf[name]
        if g.numberOfContours <= 0 or g.isComposite():
            continue
        hs = [(h[2], round(h[3], 1), round(h[4])) for pts in _contours(g, glyf) for h in humps(pts)]
        if hs:
            out[name] = hs
    return out


if __name__ == '__main__':
    from fontTools.ttLib import TTFont
    bad = 0
    for path in sys.argv[1:]:
        res = check(TTFont(path))
        bad += len(res)
        print(f'{path}: {len(res)} glyphs with humps on flat edges' + (': ' + ' '.join(sorted(res)[:60]) if res else ''))
    sys.exit(1 if bad else 0)
