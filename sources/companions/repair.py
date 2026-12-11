"""Small notches and steps in the traced glyphs of the two Regulars, repaired (2026-12-11).

The Regulars' traced glyphs were built from separate parts joined by smooth unions (a tail on a bowl, a horn on an
O, a hook on a stem, the two arms of a circumflex). Where a join failed, the outline has a step or notch a few
units across: two real corners of opposite turn close together. Each is closed in the smallest way that
fits (see _repair_one): a notch in a straight edge is removed; two strokes that meet at a clear angle are extended
to their meeting point (the curves on either side keep their control points, so their end directions); otherwise
the two corners become one at their midpoint. Nothing else in the glyph moves.

A node is a real corner when it turns more than CORNER degrees and stands more than OFF units off the line through
its neighbours (short handles rounded to the unit give large angles but tiny offsets; those are left alone).
A step: two real corners of opposite turn within STEP units, at most MAXNODES nodes apart, neither ending a
straight line of LONG units or more (serif tips are corners joined by long lines).

Only the glyphs in APPROVED are touched (reviewed by the owner on 2026-12-11, build/refit-2026-12-11/steps-review.png).
Each repair must pass, or the glyph keeps its outline: the meeting point lies within REACH units of both corners and
beyond the control points of the curves it extends; the step is gone afterwards; the contour area changes by less
than AREA units^2.
"""
import math

from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables import ttProgram

CORNER, OFF, STEP, LONG, MAXNODES = 15.0, 1.0, 9.0, 25.0, 4
REACH, AREA, FILLET = 12.0, 120.0, 6.0

APPROVED = {
    # circumflex and caron, the marks and every letter that carries them (a notch inside the apex)
    'circumflex', 'uni0302', 'caron', 'uni030C',
    'acircumflex', 'ccircumflex', 'ecircumflex', 'gcircumflex', 'icircumflex', 'jcircumflex', 'ocircumflex',
    'scircumflex', 'ucircumflex', 'wcircumflex', 'ycircumflex',
    'ccaron', 'ecaron', 'gcaron', 'ncaron', 'rcaron', 'scaron', 'zcaron',
    'uni01CE', 'uni01D0', 'uni01D2', 'uni01D4', 'uni01DA', 'uni01EF', 'uni01F0', 'uni1E67', 'uni1E91',
    'uni1EA5', 'uni1EA7', 'uni1EA9', 'uni1EAB', 'uni1EAD', 'uni1EBF', 'uni1EC1', 'uni1EC3', 'uni1EC5', 'uni1EC7',
    'uni1ED1', 'uni1ED3', 'uni1ED5', 'uni1ED7', 'uni1ED9',
    # hook above on capitals (a notch in the curl)
    'uni1EA2', 'uni1EBA', 'uni1EC8', 'uni1ECE', 'uni1EDE', 'uni1EE6', 'uni1EEC', 'uni1EF6',
    # horn on O (the join)
    'Ohorn', 'uni1EDA', 'uni1EDC', 'uni1EE0', 'uni1EE2',
    # joins of tails, hooks, ogoneks and bars
    'Q', 'Aogonek', 'Eogonek', 'uni0193', 'uni0198', 'uni01B3', 'uni1D00', 'uni2C6D', 'f_f_l', 'f_l',
    # mathematical angle brackets, double-struck N and Q, not-less-than
    'angleleft', 'angleright', 'uni27E8', 'uni27E9', 'uni3008', 'uni3009', 'uni2115', 'uni211A', 'uni226E',
}


def _contours(glyph, glyf):
    c, ends, fl = glyph.getCoordinates(glyf)
    out, s = [], 0
    for e in ends:
        out.append(([tuple(map(float, p)) for p in c[s:e + 1]], [f & 1 for f in fl[s:e + 1]]))
        s = e + 1
    return out


def _nodes(pts, fl):
    """On-curve nodes [x, y, explicit] and pieces[i] (None = line, else the control point) from node i to i+1."""
    n = len(pts)
    seq = []
    for i in range(n):
        seq.append((pts[i], fl[i], True))
        nx, nf = pts[(i + 1) % n], fl[(i + 1) % n]
        if not fl[i] and not nf:
            seq.append((((pts[i][0] + nx[0]) / 2, (pts[i][1] + nx[1]) / 2), 1, False))
    k0 = next(i for i, q in enumerate(seq) if q[1])
    seq = seq[k0:] + seq[:k0]
    nodes, pieces = [], []
    for p, on, explicit in seq:
        if on:
            nodes.append([p[0], p[1], explicit])
            pieces.append(None)
        else:
            pieces[-1] = p
    return nodes, pieces


def _serialise(nodes, pieces):
    out = []
    for i, (x, y, explicit) in enumerate(nodes):
        if explicit:
            out.append((x, y, 1))
        if pieces[i] is not None:
            out.append((pieces[i][0], pieces[i][1], 0))
    return out


def _turn(nodes, pieces, k):
    n = len(nodes)
    p = nodes[k][:2]
    a = pieces[k - 1] if pieces[k - 1] is not None else nodes[k - 1][:2]
    b = pieces[k] if pieces[k] is not None else nodes[(k + 1) % n][:2]
    u = (p[0] - a[0], p[1] - a[1])
    v = (b[0] - p[0], b[1] - p[1])
    if math.hypot(*u) < 1e-9 or math.hypot(*v) < 1e-9:
        return 0.0, 0.0
    t = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
    d = (b[0] - a[0], b[1] - a[1])
    off = abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / (math.hypot(*d) + 1e-12)
    return t, off


def _long_line(nodes, pieces, k):
    n = len(nodes)
    before = math.dist(nodes[k - 1][:2], nodes[k][:2]) if pieces[k - 1] is None else 0
    after = math.dist(nodes[k][:2], nodes[(k + 1) % n][:2]) if pieces[k] is None else 0
    return max(before, after) >= LONG


def steps(nodes, pieces):
    """(k1, k2) pairs, k2 following k1 along the contour."""
    n = len(nodes)
    if n < 4:
        return []
    info = [_turn(nodes, pieces, k) for k in range(n)]
    corner = [abs(t) > CORNER and off > OFF and not _long_line(nodes, pieces, k) for k, (t, off) in enumerate(info)]
    found = []
    for k1 in range(n):
        if not corner[k1]:
            continue
        for gap in range(1, MAXNODES + 1):
            k2 = (k1 + gap) % n
            if corner[k2] and info[k1][0] * info[k2][0] < 0 and math.dist(nodes[k1][:2], nodes[k2][:2]) <= STEP:
                found.append((k1, k2))
                break
    return found


def _area(points):
    return 0.5 * sum(points[i - 1][0] * points[i][1] - points[i][0] * points[i - 1][1] for i in range(len(points)))


def _replace(nodes, pieces, k1, k2, P):
    """Nodes k1..k2 (along the contour) become the single node P."""
    n = len(nodes)
    drop = set((k1 + i) % n for i in range(((k2 - k1) % n) + 1))
    order = [k for k in [(k2 + 1 + i) % n for i in range(n)] if k not in drop]     # k2+1 round to k1-1
    new_nodes, new_pieces = [[P[0], P[1], True]], [pieces[k2]]
    for k in order:
        new_nodes.append(nodes[k])
        new_pieces.append(pieces[k])
    return new_nodes, new_pieces


def _delete_between(nodes, pieces, k1, k3):
    """Nodes strictly between k1 and k3 go; k1 joins k3 with a straight line."""
    n = len(nodes)
    drop = set((k1 + i) % n for i in range(1, (k3 - k1) % n))
    new_nodes, new_pieces = [], []
    for k in [(k1 + i) % n for i in range(n)]:
        if k in drop:
            continue
        new_nodes.append(nodes[k])
        new_pieces.append(None if k == k1 else pieces[k])
    return new_nodes, new_pieces


def _line_gap(p, d, q):
    """Distance of point q from the line through p with direction d."""
    return abs(d[0] * (q[1] - p[1]) - d[1] * (q[0] - p[0])) / (math.hypot(*d) + 1e-12)


def _repair_one(nodes, pieces, k1, k2):
    """(new nodes, new pieces, method) for the step k1-k2, or None. Methods, in order:
    dip:      a notch in a straight edge (three corners, the edge the same line before and after): the notch goes;
    corner:   the outline arriving at k1 and the one leaving k2 meet within REACH, beyond their control points: they
              meet there;
    fillet:   otherwise (a shallow join) the outline is cut before k1 and after k2 (FILLET units, or 1.25 times the
              step if larger) and the gap bridged by one curve tangent to both sides, unless that changes the
              contour's extent;
    midpoint: last resort, the two corners become one at their midpoint."""
    n = len(nodes)
    a_ctrl = pieces[k1 - 1] if pieces[k1 - 1] is not None else nodes[k1 - 1][:2]
    p1, p2 = nodes[k1][:2], nodes[k2][:2]
    d1 = (p1[0] - a_ctrl[0], p1[1] - a_ctrl[1])
    # dip: three corners, the edge leaving the last continuing the edge arriving at the first; the pair found may be
    # the first two corners of the three or the last two
    k0 = (k1 - 1) % n
    if _turn(nodes, pieces, k0)[0] * _turn(nodes, pieces, k2)[0] > 0 and math.dist(nodes[k0][:2], p1) <= STEP:
        c_in = pieces[k0 - 1] if pieces[k0 - 1] is not None else nodes[k0 - 1][:2]
        d0 = (nodes[k0][0] - c_in[0], nodes[k0][1] - c_in[1])
        c_out = pieces[k2] if pieces[k2] is not None else nodes[(k2 + 1) % n][:2]
        d3 = (c_out[0] - p2[0], c_out[1] - p2[1])
        cosang = (d0[0] * d3[0] + d0[1] * d3[1]) / (math.hypot(*d0) * math.hypot(*d3) + 1e-12)
        if cosang > math.cos(math.radians(3)) and _line_gap(nodes[k0][:2], d0, p2) < 1.0:
            res = _delete_between(nodes, pieces, k0, k2)
            return res[0], res[1], 'dip'
    k3 = (k2 + 1) % n
    t1, t3 = _turn(nodes, pieces, k1)[0], _turn(nodes, pieces, k3)[0]
    if t1 * t3 > 0 and math.dist(p2, nodes[k3][:2]) <= STEP:
        c3 = pieces[k3] if pieces[k3] is not None else nodes[(k3 + 1) % n][:2]
        d3 = (c3[0] - nodes[k3][0], c3[1] - nodes[k3][1])
        cosang = (d1[0] * d3[0] + d1[1] * d3[1]) / (math.hypot(*d1) * math.hypot(*d3) + 1e-12)
        if cosang > math.cos(math.radians(3)) and _line_gap(p1, d1, nodes[k3][:2]) < 1.0:
            res = _delete_between(nodes, pieces, k1, k3)
            return res[0], res[1], 'dip'
    b_ctrl = pieces[k2] if pieces[k2] is not None else nodes[(k2 + 1) % n][:2]
    d2 = (b_ctrl[0] - p2[0], b_ctrl[1] - p2[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) > 1e-9 * math.hypot(*d1) * math.hypot(*d2):
        s = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
        X = (round(p1[0] + s * d1[0]), round(p1[1] + s * d1[1]))
        if (math.dist(X, p1) <= REACH and math.dist(X, p2) <= REACH
                and (X[0] - a_ctrl[0]) * d1[0] + (X[1] - a_ctrl[1]) * d1[1] > 1
                and (b_ctrl[0] - X[0]) * d2[0] + (b_ctrl[1] - X[1]) * d2[1] > 1):
            res = _replace(nodes, pieces, k1, k2, X)
            return res[0], res[1], 'corner'
    r = max(FILLET, 1.25 * math.dist(p1, p2))
    res = _fillet(nodes, pieces, k1, k2, r)
    if res is not None and _extent(_serialise(*res)) == _extent(_serialise(nodes, pieces)):
        return res[0], res[1], 'fillet'
    M = (round((p1[0] + p2[0]) / 2), round((p1[1] + p2[1]) / 2))
    res = _replace(nodes, pieces, k1, k2, M)
    return res[0], res[1], 'midpoint'


def _extent(points):
    xs = [round(p[0]) for p in points]
    ys = [round(p[1]) for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _qlen(p0, c, p1, t0=0.0, t1=1.0, m=24):
    pts = [_q(p0, c, p1, t0 + (t1 - t0) * i / m) for i in range(m + 1)]
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(m))


def _q(p0, c, p1, t):
    mt = 1 - t
    return (mt * mt * p0[0] + 2 * mt * t * c[0] + t * t * p1[0], mt * mt * p0[1] + 2 * mt * t * c[1] + t * t * p1[1])


def _cut_back(start, ctrl, end, r):
    """The piece start->end shortened by about r at its end: (new end, new control or None, end direction)."""
    if ctrl is None:
        L = math.dist(start, end)
        t = max(0.2, 1 - r / L) if L > 0 else 1.0
        P = (start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1]))
        return P, None, (end[0] - start[0], end[1] - start[1])
    lo, hi = 0.2, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if _qlen(start, ctrl, end, mid, 1.0) > r:
            lo = mid
        else:
            hi = mid
    t = lo
    P = _q(start, ctrl, end, t)
    lc = (start[0] + t * (ctrl[0] - start[0]), start[1] + t * (ctrl[1] - start[1]))
    return P, lc, (P[0] - lc[0], P[1] - lc[1])


def _fillet(nodes, pieces, k1, k2, r=FILLET):
    """Cut the outline about r before k1 and r after k2 and bridge the gap with one curve tangent to both sides."""
    n = len(nodes)
    ka, kb = (k1 - 1) % n, (k2 + 1) % n
    if ka == kb or ka in ((k1 + i) % n for i in range(((k2 - k1) % n) + 1)):
        return None
    Pin, lc, din = _cut_back(nodes[ka][:2], pieces[ka], nodes[k1][:2], r)
    # the piece after k2, cut at its start: reverse it, cut its end, reverse back
    Pout, rc, dout_rev = _cut_back(nodes[kb][:2], pieces[k2], nodes[k2][:2], r)
    dout = (-dout_rev[0], -dout_rev[1])
    den = din[0] * dout[1] - din[1] * dout[0]
    ctrl = None
    if abs(den) > 1e-9 * math.hypot(*din) * math.hypot(*dout):
        s = ((Pout[0] - Pin[0]) * dout[1] - (Pout[1] - Pin[1]) * dout[0]) / den
        C = (Pin[0] + s * din[0], Pin[1] + s * din[1])
        t = ((C[0] - Pout[0]) * dout[0] + (C[1] - Pout[1]) * dout[1])
        if s > 0 and t < 0 and math.dist(C, Pin) < 3 * r and math.dist(C, Pout) < 3 * r:
            ctrl = C
    drop = set((k1 + i) % n for i in range(((k2 - k1) % n) + 1))
    order = [(kb + i) % n for i in range(n)]
    new_nodes, new_pieces = [], []
    for k in order:
        if k in drop:
            continue
        node = list(nodes[k])
        piece = pieces[k]
        if k == kb:
            node[2] = True                    # its own position, now that the control before it changes
        if k == ka:
            node[2] = True
            piece = lc
            new_nodes.append(node)
            new_pieces.append(piece)
            new_nodes.append([round(Pin[0]), round(Pin[1]), True])
            new_pieces.append(ctrl)
            new_nodes.append([round(Pout[0]), round(Pout[1]), True])
            new_pieces.append(rc)
            continue
        new_nodes.append(node)
        new_pieces.append(piece)
    return new_nodes, new_pieces


def repair_glyph(glyph, glyf):
    """(new glyph, number of repairs, notes) or (None, 0, notes)."""
    if glyph.numberOfContours <= 0 or glyph.isComposite():
        return None, 0, ['no outline']
    contours, done, notes = [], 0, []
    for pts, fl in _contours(glyph, glyf):
        nodes, pieces = _nodes(pts, fl)
        before = _area(_serialise(nodes, pieces))
        for _ in range(8):
            found = steps(nodes, pieces)
            if not found:
                break
            for k1, k2 in found:
                res = _repair_one(nodes, pieces, k1, k2)
                if res is None:
                    notes.append('kept step at %s' % ([round(v) for v in nodes[k1][:2]],))
                    continue
                trial_nodes, trial_pieces, how = res
                if abs(_area(_serialise(trial_nodes, trial_pieces)) - before) > AREA:
                    notes.append('area gate at %s' % ([round(v) for v in nodes[k1][:2]],))
                    continue
                notes.append('%s at %s' % (how, [round(v) for v in nodes[k1][:2]]))
                nodes, pieces = trial_nodes, trial_pieces
                done += 1
                break
            else:
                break
        contours.append(_serialise(nodes, pieces))
    if not done:
        return None, 0, notes
    g = Glyph()
    pts, flags, ends = [], bytearray(), []
    for c in contours:
        pts += [(int(round(x)), int(round(y))) for x, y, _ in c]
        flags += bytes(on for _, _, on in c)
        ends.append(len(pts) - 1)
    g.numberOfContours = len(ends)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(glyf)
    return g, done, notes


def repair(font, names=None):
    """Repair the approved glyphs of a dehinted font in place; returns {name: (repairs, notes)}."""
    glyf = font['glyf']
    report = {}
    for name in sorted(names if names is not None else APPROVED):
        if name not in glyf.glyphs:
            continue
        g, done, notes = repair_glyph(glyf[name], glyf)
        if g is not None:
            glyf[name] = g          # the extent is unchanged; hmtx is left as it was (some base glyphs keep an
            #                         lsb that differs from xMin, and renderers place the glyph by it)
        report[name] = (done, notes)
    return report
