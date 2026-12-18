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


# --- every glyph of a finished face (2026-12-17) -------------------------------------------------------------------
# The 2026-12-11 pass above covered only the Regulars' traced glyphs the owner reviewed. Built glyphs made from parts
# in every face (polytonic Greek from its letters and marks, small capitals offset from the capitals, ꟈ ₦ ₱ № …) have
# the same steps, and the Mono Bold small capitals M and N carried a comb: dozens of 1-unit zigzags where the outline
# offset met the acute crotch. clean_font closes both in every simple glyph that has one.

COMB_SHORT, COMB_RUN = 7.0, 4
HAIR_ROOT, HAIR_OFF = 20.0, 4.0     # a hair is short, and the outline comes back to within HAIR_OFF of it
HAIRS = []                          # (x, y) of each hair cut, for the proofs
AREA_ALL = 600.0       # the hook joins of Ƈ Ɠ Ɖ Ↄ ∂ Ɑ … are 8-10 unit steps: closing one moves more than AREA (all looked at,
#                        build/steps-2026-12-17/l12.png); only those twelve glyphs differ from AREA


def _decomb(nodes, pieces):
    """A comb: COMB_RUN or more consecutive short lines whose turns alternate. Its inner nodes go; one line is left."""
    n = len(nodes)
    if n < COMB_RUN + 3:
        return nodes, pieces, 0
    line = [pieces[k] is None and math.dist(nodes[k][:2], nodes[(k + 1) % n][:2]) < COMB_SHORT for k in range(n)]
    turn = [_turn(nodes, pieces, k)[0] for k in range(n)]
    drop = set()
    k = 0
    while k < n:
        j = k
        while j < n and line[j] and (j == k or turn[j] * turn[j - 1] < 0):
            j += 1
        if j - k >= COMB_RUN:                    # lines k .. j-1: nodes k+1 .. j-1 are inside the comb
            drop.update(range(k + 1, j))
            k = j
        else:
            k += 1
    if not drop:
        return nodes, pieces, 0
    keep = [k for k in range(n) if k not in drop]
    return [nodes[k] for k in keep], [pieces[k] for k in keep], len(drop)


def _q(p0, c, p1, t):
    return tuple((1 - t) ** 2 * p0[i] + 2 * t * (1 - t) * c[i] + t * t * p1[i] for i in (0, 1))


def _back_over(B, c, E, A, u):
    """Parameter where the piece B -(c)- E passes back over A along u (dot(P - A, u) = 0), or None."""
    f = lambda t: ((_q(B, c, E, t) if c is not None else (B[0] + (E[0] - B[0]) * t, B[1] + (E[1] - B[1]) * t))[0] - A[0]) * u[0] + \
        ((_q(B, c, E, t) if c is not None else (B[0] + (E[0] - B[0]) * t, B[1] + (E[1] - B[1]) * t))[1] - A[1]) * u[1]
    if f(0) <= 0 or f(1) > 0:
        return None
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return hi


def _despur(nodes, pieces):
    """Hairs (2026-12-17): where two parts with a shared edge were joined, the outline can run out along a line and
    come straight back (the feet of Ⅱ Ѫ ѫ, the bracket of a squeezed serif, the flag of ⅑ ⅙ ⅚ ⅞). The hair is cut
    where the outline passes back over its root; a piece shorter than 2 units is dropped. -> nodes, pieces, cut."""
    nodes, pieces = [list(q) for q in nodes], list(pieces)
    cut = 0
    for _ in range(64):
        n = len(nodes)
        if n < 4:
            break
        hit = None
        for k in range(n):
            j = (k + 1) % n
            if math.dist(nodes[k][:2], nodes[j][:2]) < 2.0 and (pieces[k] is None or
                                                               math.dist(nodes[k][:2], pieces[k]) < 2.5):
                hit = ('short', k, j)
                break
            B = nodes[k][:2]
            A = pieces[k - 1] if pieces[k - 1] is not None else nodes[k - 1][:2]
            C = pieces[k] if pieces[k] is not None else nodes[j][:2]
            u, v = (B[0] - A[0], B[1] - A[1]), (C[0] - B[0], C[1] - B[1])
            lu, lv = math.hypot(*u), math.hypot(*v)
            if lu and lv and (u[0] * v[0] + u[1] * v[1]) / (lu * lv) < -.996:
                hit = ('hair', k, j)
                break
            if pieces[k - 1] is None and pieces[k] is None and lu and lv and min(lu, lv) <= 8 and \
                    (u[0] * v[0] + u[1] * v[1]) / (lu * lv) < -.966:     # a short line back at 165° or more
                hit = ('hair', k, j)
                break
        if hit is None:
            break
        kind, k, j = hit
        if kind == 'short':                          # node k takes the piece after the short one
            HAIRS.append(tuple(nodes[j][:2]))
            pieces[k] = pieces[j]
            del nodes[j], pieces[j]
            cut += 1
            continue
        B = nodes[k][:2]
        if pieces[k - 1] is None and pieces[k] is None:          # two lines head-on: the tip goes
            if min(math.dist(nodes[k - 1][:2], B), math.dist(B, nodes[j][:2])) > HAIR_ROOT:
                break
            HAIRS.append(tuple(B))
            del nodes[k], pieces[k]
            cut += 1
            continue
        if pieces[k - 1] is None:                    # line A -> B, then the curve comes back over A
            A = nodes[k - 1][:2]
            un = ((B[0] - A[0]) / math.dist(A, B), (B[1] - A[1]) / math.dist(A, B))
            c, E = pieces[k], nodes[j][:2]
            t = _back_over(B, c, E, A, un)
            if t is None or math.dist(A, B) > HAIR_ROOT:
                break
            P = _q(B, c, E, t)
            if abs((P[0] - A[0]) * un[1] - (P[1] - A[1]) * un[0]) > HAIR_OFF:
                break
            HAIRS.append(tuple(B))
            nodes[k] = [P[0], P[1], True]
            pieces[k] = (c[0] + (E[0] - c[0]) * t, c[1] + (E[1] - c[1]) * t)
        elif pieces[k] is None:                      # the curve comes in, the line B -> D goes back over it
            D, c, Ap = nodes[j][:2], pieces[k - 1], nodes[k - 1][:2]
            un = ((B[0] - D[0]) / math.dist(B, D), (B[1] - D[1]) / math.dist(B, D))
            t = _back_over(B, c, Ap, D, un)
            if t is None or math.dist(B, D) > HAIR_ROOT:
                break
            P = _q(B, c, Ap, t)
            if abs((P[0] - D[0]) * un[1] - (P[1] - D[1]) * un[0]) > HAIR_OFF:
                break
            HAIRS.append(tuple(B))
            nodes[k] = [P[0], P[1], True]
            pieces[k - 1] = (c[0] + (Ap[0] - c[0]) * t, c[1] + (Ap[1] - c[1]) * t)
        else:
            break                                    # two curves meeting head-on: a pointed terminal, left as drawn
        cut += 1
    return nodes, pieces, cut


def _split_extremes(nodes, pieces):
    """Each quadratic piece that runs past its ends in x or y is split at that extreme (exact: same curve), so a
    merged corner never leaves a curve's extreme without a point."""
    out_n, out_p = [], []
    n = len(nodes)
    for k in range(n):
        out_n.append(nodes[k])
        c = pieces[k]
        if c is None:
            out_p.append(None)
            continue
        p0, p1 = nodes[k][:2], nodes[(k + 1) % n][:2]
        ts = []
        for a in (0, 1):
            den = p0[a] - 2 * c[a] + p1[a]
            if abs(den) > 1e-9:
                t = (p0[a] - c[a]) / den
                v = (1 - t) ** 2 * p0[a] + 2 * t * (1 - t) * c[a] + t * t * p1[a]
                if .03 < t < .97 and (v - max(p0[a], p1[a]) > .5 or min(p0[a], p1[a]) - v > .5):
                    ts.append(t)
        if not ts:
            out_p.append(c)
            continue
        t = min(ts, key=lambda t: abs(t - .5))      # one split per piece is enough for a quadratic in practice
        q = tuple((1 - t) ** 2 * p0[a] + 2 * t * (1 - t) * c[a] + t * t * p1[a] for a in (0, 1))
        c1 = tuple(p0[a] + (c[a] - p0[a]) * t for a in (0, 1))
        c2 = tuple(c[a] + (p1[a] - c[a]) * t for a in (0, 1))
        out_p.append(c1)
        out_n.append([q[0], q[1], True])
        out_p.append(c2)
    return out_n, out_p


def flagged(glyph, glyf):
    for pts, fl in _contours(glyph, glyf):
        if not any(fl):
            continue
        nodes, pieces = _nodes(pts, fl)
        if steps(nodes, pieces) or _decomb(nodes, pieces)[2] or _despur([list(q) for q in nodes], list(pieces))[2] \
                or len(nodes) < 3 or abs(_area(_serialise(nodes, pieces))) < 8:
            return True
    return False


def _crossing(glyph, glyf):
    import check_outline as chk
    c, ends, fl = glyph.getCoordinates(glyf)
    cons, s = [], 0
    for e in ends:
        cons.append([(c[i][0], c[i][1], fl[i] & 1) for i in range(s, e + 1)])
        s = e + 1
    return chk.check(cons).get('outline crosses itself', 0)


def unite(glyph, glyf):
    """An outline that crosses itself (a mark laid over a serif, three I's whose serifs overlap) made one by a union;
    None when the union fails or leaves a crossing. pathops writes PostScript direction (outer contours
    counter-clockwise): the result is reversed to TrueType's, then tidied (doubled points, slivers, tiny pieces)."""
    import pathops
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    path = pathops.Path()
    glyph.draw(pathops.PathPen(path), glyf)
    try:
        path.simplify(fix_winding=True, keep_starting_points=True)
    except pathops.PathOpsError:
        return None
    pen = TTGlyphPen(None)
    path.draw(ReverseContourPen(pen))
    g = pen.glyph()
    g.recalcBounds(glyf)
    if _crossing(g, glyf):
        return None
    tidied = polish_glyph(g, glyf, limit=5.0, need_better=False)
    return tidied if tidied is not None else g


# ---------------------------------------------------------------- last polish: tiny pieces, spikes, extremes
def _tidy_soft(pts):
    """Drop doubled points, lines shorter than 1.9 units, controls on their ends and points in the middle of a line."""
    changed = True
    while changed and len(pts) > 3:
        changed = False
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            if not b[2]:
                if b[:2] == a[:2] or b[:2] == c[:2]:
                    del pts[i]; changed = True; break
                continue
            if a[2] and math.dist(a[:2], b[:2]) < 1.9:
                del pts[i]; changed = True; break
            if a[2] and c[2]:
                d = (c[0] - a[0], c[1] - a[1]); L = math.hypot(*d)
                u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1])
                if L and abs(d[0] * u[1] - d[1] * u[0]) / L <= 0.6 and u[0] * v[0] + u[1] * v[1] > 0:
                    del pts[i]; changed = True; break
    return pts


def _drop_tiny(c):
    """A curve between two nodes less than 4.5 apart becomes a line; a piece shorter than 1.9 loses its end node."""
    changed = True
    while changed and len(c) > 4:
        changed = False
        ons = [i for i, p in enumerate(c) if p[2]]
        for k, i in enumerate(ons):
            j = ons[(k + 1) % len(ons)]
            if math.dist(c[i][:2], c[j][:2]) < 4.5 and (j - i) % len(c) > 1:
                ctrl = {(i + m) % len(c) for m in range(1, (j - i) % len(c))}
                c = [p for n, p in enumerate(c) if n not in ctrl]
                changed = True
                break
            if math.dist(c[i][:2], c[j][:2]) < 1.9:
                gone = {(i + m) % len(c) for m in range(1, (j - i) % len(c))} | {j}
                c = [p for n, p in enumerate(c) if n not in gone]
                changed = True
                break
    return c


def _drop_spikes(c):
    """A node where the outline turns back by more than 165 degrees over a short way (a hair) is dropped."""
    import check_outline as chk
    for _ in range(4):
        hit = None
        S = chk.segs(c)
        for s, t in zip(S, S[1:] + S[:1]):
            u = s[1] if s[1] and s[1] != s[2] else s[0]
            v = t[1] if t[1] and t[1] != t[0] else t[2]
            a1 = math.atan2(s[2][1] - u[1], s[2][0] - u[0])
            a2 = math.atan2(v[1] - t[0][1], v[0] - t[0][0])
            d = abs((math.degrees(a2 - a1) + 180) % 360 - 180)
            if d > 165 and min(math.dist(s[0], s[2]), math.dist(t[0], t[2])) < 30:
                hit = s[2]
                break
        if hit is None:
            return c
        k = next((i for i, p in enumerate(c) if p[2] and tuple(p[:2]) == tuple(hit)), None)
        if k is None:
            return c
        c = c[:k] + c[k + 1:]
    return c


def _point_extremes(c):
    """A quadratic piece with an interior extreme more than a unit past its ends is split there (implied ends made
    explicit)."""
    for _ in range(8):
        n, done = len(c), False
        for i in range(n):
            q = c[i]
            if q[2]:
                continue
            p0, p1 = c[i - 1], c[(i + 1) % n]
            a = p0[:2] if p0[2] else ((p0[0] + q[0]) / 2, (p0[1] + q[1]) / 2)
            b = p1[:2] if p1[2] else ((p1[0] + q[0]) / 2, (p1[1] + q[1]) / 2)
            for k in (0, 1):
                den = a[k] - 2 * q[k] + b[k]
                if not den:
                    continue
                t = (a[k] - q[k]) / den
                if not 0.05 < t < 0.95:
                    continue
                v = (1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * b[k]
                if not (v > max(a[k], b[k]) + 1 or v < min(a[k], b[k]) - 1):
                    continue
                lerp = lambda u, w: (u[0] + (w[0] - u[0]) * t, u[1] + (w[1] - u[1]) * t)
                q1, q2 = lerp(a, q), lerp(q[:2], b)
                m = lerp(q1, q2)
                R = lambda z, on: (int(round(z[0])), int(round(z[1])), on)
                rep = ([] if p0[2] else [R(a, True)]) + [R(q1, False), R(m, True), R(q2, False)] + \
                      ([] if p1[2] else [R(b, True)])
                c = c[:i] + rep + c[i + 1:]
                done = True
                break
            if done:
                break
        if not done:
            return c
    return c


POLISH = ('doubled point', 'tiny segment', 'two lines in one direction', 'spike', 'no point at an extreme',
          'open or stray contour')


def polish_glyph(glyph, glyf, limit=5.0, need_better=True):
    """The last polish of an outline: tiny pieces, doubled points, hairs (spikes), slivers with no area and curves with
    no point at an extreme. No point moves; points are dropped or a curve is split exactly. Returns the new glyph,
    or None when nothing changed, the outline would move by more than limit units, or the hard faults would not
    go down (need_better) or would go up."""
    import numpy as np
    import fit
    import check_outline as chk
    old = [[(int(x), int(y), bool(on)) for (x, y), on in zip(pts, fl)] for pts, fl in _contours(glyph, glyf)]
    if need_better and not any(chk.check(old).get(k) for k in POLISH):
        return None
    new = []
    for c in old:
        c2 = _point_extremes(_tidy_soft(_drop_spikes(_drop_tiny(_tidy_soft(list(c))))))
        if len(c2) < 3 or abs(_area(c2)) < 20:      # a sliver left by a union
            continue
        new.append(c2)
    if new == old or not new:
        return None
    before, after = fit.hard(old), fit.hard(new)
    if after > before or (need_better and after == before):
        return None
    A = np.vstack([chk.polyline(chk.segs(c)) for c in old])
    B = np.vstack([chk.polyline(chk.segs(c)) for c in new])
    if max(np.min(np.hypot(*(B - a).T)) for a in A) > limit:
        return None
    g = Glyph()
    pts, flags, ends = [], bytearray(), []
    for c in new:
        pts += [(x, y) for x, y, _ in c]
        flags += bytes(int(on) for _, _, on in c)
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.numberOfContours = len(ends)
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(glyf)
    return g


def clean_glyph(glyph, glyf):
    """(new glyph or None, steps closed, comb nodes dropped)."""
    contours, done, combed = [], 0, 0
    for pts, fl in _contours(glyph, glyf):
        if not any(fl):
            contours.append([(x, y, f) for (x, y), f in zip(pts, fl)])
            continue
        nodes, pieces = _nodes(pts, fl)
        nodes, pieces, c = _decomb(nodes, pieces)
        nodes, pieces, h = _despur(nodes, pieces)
        combed += c + h
        before = _area(_serialise(nodes, pieces))
        for _ in range(8):
            found = steps(nodes, pieces)
            for k1, k2 in found:
                res = _repair_one(nodes, pieces, k1, k2)
                if res is None or abs(_area(_serialise(res[0], res[1])) - before) > AREA_ALL:
                    continue
                nodes, pieces = res[0], res[1]
                done += 1
                break
            else:
                break
        if done or combed:
            nodes, pieces = _split_extremes(nodes, pieces)
        if len(nodes) < 3 or abs(_area(_serialise(nodes, pieces))) < 8:   # a sliver with no area left by a union
            combed += 1
            continue
        contours.append(_serialise(nodes, pieces))
    if not (done or combed):
        return None, 0, 0
    import fit                                   # rounding to whole units can leave a tiny line or two lines in one
    contours = [fit.tidy([(int(round(x)), int(round(y)), bool(on)) for x, y, on in c]) for c in contours]
    contours = [_point_extremes(_tidy_soft(_drop_tiny(c))) for c in contours]     # what rounding left
    old = [[(int(x), int(y), bool(on)) for (x, y), on in zip(pts, fl)] for pts, fl in _contours(glyph, glyf)]
    if fit.hard(contours) > fit.hard(old):       # direction: the repair must add no hard fault
        return None, 0, 0
    g = Glyph()
    pts, flags, ends = [], bytearray(), []
    for c in contours:
        pts += [(x, y) for x, y, _ in c]
        flags += bytes(int(on) for _, _, on in c)
        ends.append(len(pts) - 1)
    g.numberOfContours = len(ends)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(glyf)
    return g, done, combed


def clean_font(font, skip=(), label=''):
    """Steps and combs closed in every simple glyph not in skip; a glyph whose outline would cross itself keeps its
    old one. Returns the names changed. hmtx keeps each glyph's gap between lsb and xMin."""
    import fit
    glyf, hmtx = font['glyf'], font['hmtx']
    changed, closed, combed = [], 0, 0
    united = polished = 0
    for name in font.getGlyphOrder():
        g = glyf[name]
        if name in skip or g.isComposite() or g.numberOfContours <= 0:
            continue
        if _crossing(g, glyf):
            u = unite(g, glyf)
            if u is not None:
                gap = hmtx[name][1] - g.xMin
                glyf[name] = g = u
                hmtx[name] = (hmtx[name][0], u.xMin + gap)
                changed.append(name)
                united += 1
        if not flagged(g, glyf):
            new, d, c = None, 0, 0
        else:
            new, d, c = clean_glyph(g, glyf)
        last = polish_glyph(new if new is not None else g, glyf)
        if last is not None:
            new, polished = last, polished + 1
        if new is not None and flagged(new, glyf):   # a step the first pass or the polish uncovered
            again, d2, c2 = clean_glyph(new, glyf)
            if again is not None:
                new, d, c = again, d + d2, c + c2
        if new is None:
            continue
        if not fit._overlapping(g, glyf) and fit._overlapping(new, glyf):
            continue
        gap = hmtx[name][1] - g.xMin
        glyf[name] = new
        hmtx[name] = (hmtx[name][0], new.xMin + gap)
        changed.append(name)
        closed += d
        combed += c
    changed = list(dict.fromkeys(changed))
    print(f'steps {label}: {len(changed)} glyphs, {closed} steps closed, {combed} comb and hair points dropped, '
          f'{united} crossing outlines united, {polished} polished', flush=True)
    return changed
