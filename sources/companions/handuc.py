"""The capitals of the Regulars, drawn by hand on one serif: the approved R's and N's (handr.py, handn.py).

The standard, measured on the R and the N (owner-approved 2026-12-13/14):
- stem 94 (prop: 117-211 for a left stem), cap height 700, baseline 0;
- serif slab 44 high (656-700 at the top, 0-44 at the foot), reaching EXT 59 past the stem: a flat of 37 and a
  bracket of radius 22 (handles 12 from the flat, 10 from the corner, exactly as the R's);
- a plain corner where a stem meets an arm or a bar on the inside.
Arm ends (E F L T Z) take a vertical beak whose inner side is one curve from the arm, level where it leaves it and
nearly upright where it reaches the point: the construction the owner asked for on the lowercase z (2026-12-15).
The middle bar of E and F ends in a small symmetric spur built the same way.

Mono: the same construction placed in the 573 cell; I and T keep their long Mono feet (as the Mono i and l).
Each letter is one closed contour, clockwise (y up), as the lowercase in handlc.py.
"""
import handr
import penkit

CAP = 700
SLAB = 44                      # serif height
BR = 22                        # bracket radius
EXT = 59                       # serif reach past the stem (flat 37 + bracket 22)
ARM = 64                       # top arms and middle bars
FOOT_ARM = 70                  # the bottom arm of E and L, a little heavier
S = 94                         # capital stem


# Serif parts, each continuing a clockwise outline. a: a stem's left edge, b: its right edge, e: reach.
# The serif's inner side is the lowercase flag's curve (serif.flag, owner 2026-12-15: "curved under the slabs"): one
# curve from the stem, leaving it upright DROP below the tip and arriving level at a tip TIPH thick, with no flat. A long Mono foot
# keeps the curve over the first REACH units and runs on at the tip's thickness.
TIPH = 40                      # thickness of the serif at its tip
DROP = 45                      # how far below (above, at the foot) the tip the curve leaves the stem
REACH = EXT                    # the curve's run


def _curve(x, y, d, v, reach=REACH):
    """The serif's inner curve at a stem edge x: (join on the stem, control 1, control 2, tip). d = -1 for a serif
    reaching left, +1 right; y its outer line (CAP or 0); v = -1 at the top, +1 at the foot. The lowercase flag's
    curve (serif.flag), scaled to the serif's reach."""
    f = reach / 54
    tip = (x + d * reach, y + v * TIPH)
    join = (x, y + v * (TIPH + DROP))
    return join, (x, join[1] - v * 20 * f), (x + d * 33 * f, tip[1]), tip


def tl(a, e=EXT):              # going up the left edge to the cap line
    join, c1, c2, tip = _curve(a, CAP, -1, -1, min(e, REACH))
    return [('L', join), ('C', c1, c2, tip)] + ([('L', (a - e, tip[1]))] if e > REACH else []) + [('L', (a - e, CAP))]


def tr(b, e=EXT):              # along the cap line, then down the right edge
    join, c1, c2, tip = _curve(b, CAP, 1, -1, min(e, REACH))
    return [('L', (b + e, CAP)), ('L', (b + e, tip[1]))] + ([('L', tip)] if e > REACH else []) + [('C', c2, c1, join)]


def br(b, e=EXT):              # down the right edge to the baseline
    join, c1, c2, tip = _curve(b, 0, 1, 1, min(e, REACH))
    return [('L', join), ('C', c1, c2, tip)] + ([('L', (b + e, tip[1]))] if e > REACH else []) + [('L', (b + e, 0))]


def bl(a, e=EXT):              # along the baseline, then up the left edge
    join, c1, c2, tip = _curve(a, 0, -1, 1, min(e, REACH))
    return [('L', (a - e, 0)), ('L', (a - e, tip[1]))] + ([('L', tip)] if e > REACH else []) + [('C', c2, c1, join)]


def beak(arm, point):
    """The curve from a point on an arm's edge (arm) to the beak's point on the outer vertical (point): level where it
    leaves the arm, nearly upright at the point (the z's beak, scaled)."""
    (xa, ya), (xp, yp) = arm, point
    return ('C', (xa + 0.45 * (xp - xa), ya), (xp - 0.11 * (xp - xa), yp - 0.42 * (yp - ya)), (xp, yp))


def beak_back(point, arm):
    """The same curve run from the point back to the arm."""
    (xp, yp), (xa, ya) = point, arm
    return ('C', (xp - 0.11 * (xp - xa), yp - 0.42 * (yp - ya)), (xa + 0.45 * (xp - xa), ya), (xa, ya))


def spur(x, lo, hi, s=30, w=34):
    """The end of a middle bar (lo-hi) at x, coming along its top edge: up to a point s above, down the vertical to s
    below, back along the bottom edge."""
    up = ('C', (x - 0.5 * w, hi), (x - 0.2 * w, hi + 0.45 * s), (x, hi + s))       # arrives about 25 degrees off upright,
    down = ('C', (x - 0.2 * w, lo - 0.45 * s), (x - 0.5 * w, lo), (x - w, lo))     # so the tips are points, not spikes
    return [('L', (x - w, hi)), up, ('L', (x, lo - s)), down]


def _H(a1=117, a2=579, bar=(348, 412), e=EXT):
    b1, b2 = a1 + S, a2 + S
    return ([('M', (a1 - e, CAP))] + tr(b1, e) + [('L', (b1, bar[1])), ('L', (a2, bar[1]))] + tl(a2, e)
            + tr(b2, e) + br(b2, e) + bl(a2, e) + [('L', (a2, bar[0])), ('L', (b1, bar[0]))] + br(b1, e)
            + bl(a1, e) + tl(a1, e)[:-1])


def _I(a=117, e=EXT):
    b = a + S
    return [('M', (a - e, CAP))] + tr(b, e) + br(b, e) + bl(a, e) + tl(a, e)[:-1]


def _L(a=117, et=(EXT, EXT), eb=EXT, x=573, p=190):
    b = a + S
    return ([('M', (a - et[0], CAP))] + tr(b, et[1]) + [('L', (b, FOOT_ARM)), ('L', (x - 62, FOOT_ARM)),
             beak((x - 62, FOOT_ARM), (x, p)), ('L', (x, 0))] + bl(a, eb) + tl(a, et[0])[:-1])


def _E(a=117, e=EXT, top=556, tp=544, mid=459, bar=(340, 404), bot=579, bp=176, run=62):
    b = a + S
    return ([('M', (a - e, CAP)), ('L', (top, CAP)), ('L', (top, tp)), beak_back((top, tp), (top - run, CAP - ARM)),
             ('L', (b, CAP - ARM)), ('L', (b, bar[1]))] + spur(mid, *bar)
            + [('L', (b, bar[0])), ('L', (b, FOOT_ARM)), ('L', (bot - run, FOOT_ARM)),
               beak((bot - run, FOOT_ARM), (bot, bp)), ('L', (bot, 0))] + bl(a, e) + tl(a, e)[:-1])


def _F(a=117, e=EXT, ef=(EXT, EXT), top=571, tp=541, mid=486, bar=(330, 394), run=62):
    b = a + S
    return ([('M', (a - e, CAP)), ('L', (top, CAP)), ('L', (top, tp)), beak_back((top, tp), (top - run, CAP - ARM)),
             ('L', (b, CAP - ARM)), ('L', (b, bar[1]))] + spur(mid, *bar)
            + [('L', (b, bar[0]))] + br(b, ef[1]) + bl(a, ef[0]) + tl(a, e)[:-1])


def _T(a=234, l=16, r=546, p=540, e=EXT, run=62):
    """run: how far along the arm the beak's curve starts (the Mono T's shorter arms need a longer run, or the beak
    is a straight spike: owner, 2026-12-15)."""
    b = a + S
    return ([('M', (l, CAP)), ('L', (r, CAP)), ('L', (r, p)), beak_back((r, p), (r - run, CAP - ARM)),
             ('L', (b, CAP - ARM))] + br(b, e) + bl(a, e)
            + [('L', (a, CAP - ARM)), ('L', (l + run, CAP - ARM)), beak((l + run, CAP - ARM), (l, p))])


def _N(a1=117, w=64, a2=540, top=233, join=201, foot=548, cross=586, e=EXT):
    """Thin uprights, the weight in the diagonal. The diagonal runs into the bottom of the right stem and ends in a
    narrow point 10 below the baseline, with no serif there (owner, 2026-12-15: the old foot, the diagonal landing
    left of the stem with the stem's serif beyond it, looked goofy). The Mono N had this form already."""
    b1, b2 = a1 + w, a2 + w
    return ([('M', (a1 - e, CAP)), ('L', (top, CAP)), ('L', (a2, join))] + tl(a2, e) + tr(b2, e)
            + [('L', (b2, -10)), ('L', (foot, -10)), ('L', (b1, cross))] + br(b1, e) + bl(a1, e) + tl(a1, e)[:-1])


def _split_tail(p0, p1, p2, p3, t):
    """The part of a cubic after t, as (start, c1, c2, end)."""
    lerp = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    a, b, c = lerp(p0, p1), lerp(p1, p2), lerp(p2, p3)
    d, e = lerp(a, b), lerp(b, c)
    return lerp(d, e), e, c, p3


def _into_serif(a2, e, point, slope):
    """A diagonal edge (through point, run slope per unit rise) running up into the head serif on the left of a stem
    whose left edge is a2: where it meets the serif's curve, and the rest of that curve out to its tip."""
    join, c1, c2, tip = _curve(a2, CAP, -1, -1, min(e, REACH))
    bez = lambda t: tuple((1 - t) ** 3 * join[k] + 3 * (1 - t) ** 2 * t * c1[k] + 3 * (1 - t) * t * t * c2[k]
                          + t ** 3 * tip[k] for k in (0, 1))
    side = lambda t: bez(t)[0] - (point[0] + slope * (bez(t)[1] - point[1]))
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if side(mid) > 0 else (lo, mid)
    return _split_tail(join, c1, c2, tip, lo)


XH = 520                       # the x-height: the middle strokes of M and W meet on it (owner, 2026-12-15)


class _Edge:
    """A straight edge x(y) = x0 + s * (CAP - y): s is the run per unit of fall."""
    def __init__(self, x0, s):
        self.x0, self.s = x0, s

    def __call__(self, y):
        return self.x0 + self.s * (CAP - y)

    def shift(self, dx):
        return _Edge(self.x0 + dx, self.s)

    @staticmethod
    def through(p, q):
        s = (q[0] - p[0]) / (p[1] - q[1])
        return _Edge(p[0] - s * (CAP - p[1]), s)


def _meet(a, b):
    d = (b.x0 - a.x0) / (a.s - b.s)
    return a.x0 + a.s * d, CAP - d


def _gap(a, b, w):
    """The height where b(y) - a(y) = w: where two converging edges are w apart."""
    return CAP - (w - (b.x0 - a.x0)) / (b.s - a.s)


def _stroke(c0, c1, perp):
    """A stroke of even perpendicular weight on the centre line c0-c1: its left and right edges."""
    mid = _Edge.through(c0, c1)
    h = perp * (1 + mid.s * mid.s) ** 0.5
    return mid.shift(-h / 2), mid.shift(h / 2)


def _r(p):
    return round(p[0]), round(p[1])


def _dcurve(edge, d, v, reach):
    """The capital serif's curve (_curve) on a slanted edge: it leaves the edge DROP below the tip, along the edge,
    and arrives level at the tip. Returns join, c1, c2, tip."""
    f = reach / 54
    jy = CAP - TIPH - DROP if v < 0 else TIPH + DROP
    ty = CAP - TIPH if v < 0 else TIPH
    ey = edge(ty)
    return (_r((edge(jy), jy)), _r((edge(jy - v * 20 * f), jy - v * 20 * f)), _r((ey + d * 33 * f, ty)),
            _r((ey + d * reach, ty)))


DIN, HIN = DROP, 24


def _dcurve_in(edge, d, reach, v=-1):
    """A serif's curve on the side a slanted stroke leans away from, built as the approved lowercase w's: the
    curve leaves the edge upright (a slight corner at the join, the edge's own slant) and arrives level at the tip.
    v = -1 a head serif, +1 a foot. Returns path ops from the tip back to the edge (tip first)."""
    jy = CAP - TIPH - DIN if v < 0 else TIPH + DIN
    ty = CAP - TIPH if v < 0 else TIPH
    j = edge(jy)
    tip = (edge(ty) + d * reach, ty)
    return [('L', _r(tip)), ('C', _r((tip[0] - d * 0.5 * abs(tip[0] - j), ty)), _r((edge(jy - v * HIN), jy - v * HIN)), _r((j, jy)))]


def _up(ops):
    """Inner-serif ops (tip first, back to the edge) run the other way: from the edge out to the tip."""
    pts = [op[-1] for op in ops]
    out = [('L', pts[-1])]
    for k in range(len(ops) - 1, 0, -1):
        out.append(('C', ops[k][2], ops[k][1], pts[k - 1]))
    return out


EDROP, ETURN = 78, 24          # steep strokes: where the inner curve leaves the edge, and how far from the tip line it turns upright


def _dturn(edge, d, reach, v=-1):
    """The inner serif curve on a stroke that leans away from the tip (V X Y): along the edge from a join EDROP
    from the tip line, turning upright at a point ETURN from it (the curve's extreme, a point of its own), then on
    to the tip, where it arrives level. Same return as _dcurve_in: tip first, back to the edge."""
    ty = CAP - TIPH if v < 0 else TIPH
    jy, ey = ty + v * EDROP, ty + v * ETURN
    j = (edge(jy), jy)
    ex = j[0] + 0.5 * (edge(ey) - j[0])
    tip = (ex + d * reach, ty)                 # reach from the curve's extreme: on a steep stroke the edge's own line
                                               # at the tip height lies under the stroke
    h = 0.45 * (ey - jy)
    c1, c2 = (edge(jy + h), jy + h), (ex, ey - h)
    c3, c4 = (ex, ey - v * 0.55 * abs(ty - ey)), (tip[0] - d * 0.55 * abs(tip[0] - ex), ty)
    return [('L', _r(tip)), ('C', _r(c4), _r(c3), _r((ex, ey))), ('C', _r(c2), _r(c1), _r(j))]


def _out(edge, d, v, reach):
    """The outer serif of a slanted stroke as path ops. Head (v -1, d -1 left / +1 right) or foot (v +1)."""
    j, c1, c2, tip = _dcurve(edge, d, v, reach)
    y = CAP if v < 0 else 0
    if (d < 0) == (v < 0):                     # left head, right foot: run along the edge into the curve
        return [('L', j), ('C', c1, c2, tip), ('L', (tip[0], y))]
    return [('L', (tip[0], y)), ('L', tip), ('C', c2, c1, j)]


BAR = 380                      # the middle of the H's crossbar (348 to 412)
MIRROR = CAP - XH              # 180: the W's meeting height turned over (owner, 2026-12-15: the M's centre mirrors the W)


def _M(a1=109, w1=64, a2=682, w2=94, top=72, over=31, mx=442, heavy=91, thin=60, flat=20, et=EXT, ef=EXT, er=EXT,
       my=MIRROR, report=False):
    """Thin left stem, a heavy diagonal (stem weight) from a flat-topped apex, a hairline diagonal up to a full-weight
    right stem; serifs only on the outside. The centre lines of the two diagonals meet at (mx, my): my = 180, 520 below the cap,
    the W's centre turned over (its middle strokes meet 520 above the baseline). Chosen by the owner 2026-12-15 over a
    meeting on the H's crossbar (BAR); the vertex is cut by a short flat, as the W's apex. top: where the heavy diagonal's outer edge
    meets the cap line, right of the left stem; over: where the thin one's meets it, left of the right stem."""
    b1, b2 = a1 + w1, a2 + w2
    xt, xo = b1 + top, a2 - over
    ch, ct = xt, xo
    for _ in range(30):                                   # centre lines at the cap, given the outer edges there
        hl, hr = _stroke((ch, CAP), (mx, my), heavy)
        tl_, tr_ = _stroke((ct, CAP), (mx, my), thin)
        ch += xt - hr.x0
        ct += xo - tl_.x0
    yv = _gap(hl, tr_, flat)                               # the vertex flat, where the outer edges are flat apart
    cx, cy = _meet(hr, tl_)                                # the crotch between the diagonals
    yl = _meet(hl, _Edge(b1, 0))[1]                        # left crotch
    yr = _meet(tr_, _Edge(a2, 0))[1]                       # right crotch
    if report:
        print('M crotches', round(yl), round(yr), 'inner', round(cx), round(cy), 'vertex', round(hl(yv)), round(tr_(yv)),
              round(yv), 'slopes', round(hr.s, 3), round(tl_.s, 3))
    return ([('M', (a1 - et, CAP)), ('L', (round(xt), CAP)), ('L', _r((cx, cy))), ('L', (round(xo), CAP))]
            + tr(b2, er) + br(b2, ef) + bl(a2, ef)
            + [('L', (a2, round(yr))), ('L', _r((tr_(yv), yv))), ('L', _r((hl(yv), yv))), ('L', (b1, round(yl)))]
            + br(b1, ef) + bl(a1, ef) + tl(a1, et)[:-1])


def _W(b1=(244, 267), b2=(663, 686), s1=0.275, s4=0.277, h1=92, h4=66, mx=465, heavy=90, thin=58, flat=20,
       eo=EXT, ei=36, report=False):
    """Four strokes, heavy, thin, heavy, thin, the outer two as the released W (same slopes, weights and vertex
    flats b1, b2 at -12); the centre lines of the middle two meet on the x-height at mx (owner, 2026-12-15), the
    apex cut by a short flat. The outer strokes carry the capital serif, curved onto the slanted edge: eo outside,
    ei inside."""
    one_l = _Edge(b1[0] - s1 * (CAP + 12), s1)             # stroke 1, left edge, through (b1[0], -12)
    one_r = one_l.shift(h1)
    four_r = _Edge(b2[1] + s4 * (CAP + 12), -s4)
    four_l = four_r.shift(-h4)
    xc2 = b1[1]                                            # stroke 2's right edge leaves the vertex flat
    for _ in range(30):
        two_l, two_r = _stroke((xc2, -12), (mx, XH), thin)
        xc2 += b1[1] - two_r(-12)
    two_l, two_r = _stroke((xc2, -12), (mx, XH), thin)
    xc3 = b2[0]
    for _ in range(30):
        three_l, three_r = _stroke((mx, XH), (xc3, -12), heavy)
        xc3 += b2[0] - three_l(-12)
    three_l, three_r = _stroke((mx, XH), (xc3, -12), heavy)
    # apex: the outer edges (2 left, 3 right) close upwards; cut where they are flat apart
    ya = CAP - (flat - (three_r.x0 - two_l.x0)) / (three_r.s - two_l.s)
    v1, v2, v3 = _meet(one_r, two_l), _meet(two_r, three_l), _meet(three_r, four_l)
    if report:
        print('W apex', round(two_l(ya)), round(three_r(ya)), round(ya), 'crotches', _r(v1), _r(v2), _r(v3),
              'slopes', round(two_l.s, 3), round(three_l.s, 3))
    lo, ro = _dcurve(one_l, -1, -1, eo), _dcurve(four_r, 1, -1, eo)
    li = _dcurve_in(one_r, 1, ei)                          # tip, turn, edge: the path runs down this edge
    ri = _dcurve_in(four_l, -1, ei)                        # reversed: the path runs up this edge
    ri_up = _up(ri)
    return ([('M', (lo[3][0], CAP)), ('L', (li[0][1][0], CAP))] + li
            + [('L', _r(v1)), ('L', _r((two_l(ya), ya))), ('L', _r((three_r(ya), ya))), ('L', _r(v3))]
            + ri_up
            + [('L', (ri[0][1][0], CAP)), ('L', (ro[3][0], CAP)), ('L', ro[3]), ('C', ro[2], ro[1], ro[0]),
               ('L', (b2[1], -12)), ('L', (b2[0], -12)), ('L', _r(v2)), ('L', (b1[1], -12)), ('L', (b1[0], -12)),
               ('L', lo[0]), ('C', lo[1], lo[2], lo[3])])


def _V(flat=(330, 348), s1=0.395, s4=0.395, h1=98, h4=66, eo=EXT, ei=28, report=False):
    """The V: a heavy stroke and a thin one, as the W's outer two (its construction, slopes and weights near the
    release's), meeting in a short flat 12 below the baseline; the capital serif curved onto both edges at each top."""
    one_l = _Edge(flat[0] - s1 * (CAP + 12), s1)
    one_r = one_l.shift(h1)
    four_r = _Edge(flat[1] + s4 * (CAP + 12), -s4)
    four_l = four_r.shift(-h4)
    v = _meet(one_r, four_l)
    if report:
        print('V crotch', _r(v))
    li, ri = _dturn(one_r, 1, ei), _dturn(four_l, -1, ei)
    lo = _dcurve(one_l, -1, -1, eo)
    return ([('M', (lo[3][0], CAP)), ('L', (li[0][1][0], CAP))] + li + [('L', _r(v))] + _up(ri)
            + [('L', (ri[0][1][0], CAP))] + _out(four_r, 1, -1, eo)
            + [('L', (flat[1], -12)), ('L', (flat[0], -12))] + _out(one_l, -1, -1, eo)[:-1])


def _Y(a=278, ys=330, sl=0.646, hl=102, sr=0.62, hr=70, eo=EXT, ei=28, ef=EXT, report=False):
    """The Y: a heavy arm and a thin one running into the top of the stem (their outer edges reach the stem's edges
    at ys), the capital serif curved onto both edges of each arm and on both sides of the foot."""
    b = a + S
    ll = _Edge(a - sl * (CAP - ys), sl)
    lr = ll.shift(hl)
    rr = _Edge(b + sr * (CAP - ys), -sr)
    rl = rr.shift(-hr)
    v = _meet(lr, rl)
    if report:
        print('Y crotch', _r(v), 'arm tops', round(ll(CAP)), round(rr(CAP)))
    li, ri = _dturn(lr, 1, ei), _dturn(rl, -1, ei)
    lo = _dcurve(ll, -1, -1, eo)
    return ([('M', (lo[3][0], CAP)), ('L', (li[0][1][0], CAP))] + li + [('L', _r(v))] + _up(ri)
            + [('L', (ri[0][1][0], CAP))] + _out(rr, 1, -1, eo)
            + [('L', (b, ys))] + br(b, ef) + bl(a, ef) + [('L', (a, ys))] + _out(ll, -1, -1, eo)[:-1])


def _X(c=(322, 360), sh=0.65, hh=103, st=-0.65, ht=68, eo=EXT, ei=28, report=False):
    """The X: a heavy stroke from top left to bottom right crossing a thin one at c; four sharp crotches; at each
    end the capital serif curved onto the outer edge (eo) and the inner one (ei)."""
    hm = _Edge(c[0] - sh * (CAP - c[1]), sh)
    tm = _Edge(c[0] - st * (CAP - c[1]), st)
    hl, hr = hm.shift(-hh / 2), hm.shift(hh / 2)
    tl_, tr_ = tm.shift(-ht / 2), tm.shift(ht / 2)
    top, right, bot, left = _meet(hr, tl_), _meet(tr_, hr), _meet(hl, tr_), _meet(tl_, hl)
    if report:
        print('X crotches top', _r(top), 'right', _r(right), 'bottom', _r(bot), 'left', _r(left))
    a, b = _dturn(hr, 1, ei), _dturn(tl_, -1, ei)
    fa, fb = _dturn(hl, -1, ei, 1), _dturn(tr_, 1, ei, 1)
    lo = _dcurve(hl, -1, -1, eo)
    return ([('M', (lo[3][0], CAP)), ('L', (a[0][1][0], CAP))] + a + [('L', _r(top))] + _up(b)
            + [('L', (b[0][1][0], CAP))] + _out(tr_, 1, -1, eo) + [('L', _r(right))] + _out(hr, 1, 1, eo)
            + [('L', (fa[0][1][0], 0))] + fa + [('L', _r(bot))] + _up(fb) + [('L', (fb[0][1][0], 0))]
            + _out(tl_, -1, 1, eo) + [('L', _r(left))] + _out(hl, -1, -1, eo)[:-1])


def _K(a=117, e=EXT, arm=((242, 347), -0.857, 77), leg=((625, 40), 0.624, 103), eo=EXT, ei=28, lo=EXT, li=28,
       report=False):
    """The K: a stem with the capital serif on both sides, a thin arm from the stem (an acute crotch) up to the top
    right, a heavy leg leaving the arm's underside down to the foot. arm = (point on its upper-left edge, its run per
    unit of fall, its horizontal width); leg = (point on its right edge, slope, width)."""
    b = a + S
    (p, sa, wa), (q, sl, wl) = arm, leg
    al = _Edge(p[0] - sa * (CAP - p[1]), sa)
    ar = al.shift(wa)
    lr = _Edge(q[0] - sl * (CAP - q[1]), sl)
    ll = lr.shift(-wl)
    stem_r = _Edge(b, 0)
    top_crotch, low = _meet(al, stem_r), _meet(ar, stem_r)
    R, L = _meet(lr, ar), _meet(ll, ar)
    if report:
        print('K crotch', _r(top_crotch), 'arm root', _r(low), 'leg joins', _r(R), _r(L))
    ai = _dturn(al, -1, ei)
    fi = _dturn(ll, -1, li, 1)
    return ([('M', (a - e, CAP))] + tr(b, e) + [('L', _r(top_crotch))] + _up(ai) + [('L', (ai[0][1][0], CAP))]
            + _out(ar, 1, -1, eo) + [('L', _r(R))] + _out(lr, 1, 1, lo) + [('L', (fi[0][1][0], 0))] + fi
            + [('L', _r(L)), ('L', _r(low))] + br(b, e) + bl(a, e) + tl(a, e)[:-1])


def _P(a=117, e=EXT, ef=EXT, flat=372, right=601, bot=292, iflat=372, iright=503, thin=(54, 58), r=14):
    """The P: the D's construction on a bowl closing at bot; the capital serif at the top left and on both sides of
    the foot."""
    b = a + S
    it, ib = CAP - thin[0], bot + thin[1]
    cy, icy = (CAP + bot) / 2, (it + ib) / 2
    k = 0.45 * r
    outer = ([('M', (a - e, CAP)), ('L', (flat, CAP)),
              ('C', (flat + 0.55 * (right - flat), CAP), (right, cy + 0.6 * (CAP - cy)), (right, cy)),
              ('C', (right, cy - 0.6 * (cy - bot)), (flat + 0.55 * (right - flat), bot), (flat, bot)),
              ('L', (b, bot))] + br(b, ef) + bl(a, ef) + tl(a, e)[:-1])
    inner = [('M', (b, it - r)), ('L', (b, ib + r)), ('C', (b, ib + k), (b + k, ib), (b + r, ib)), ('L', (iflat, ib)),
             ('C', (iflat + 0.57 * (iright - iflat), ib), (iright, icy - 0.57 * (icy - ib)), (iright, icy)),
             ('C', (iright, icy + 0.57 * (it - icy)), (iflat + 0.57 * (iright - iflat), it), (iflat, it)),
             ('L', (b + r, it)), ('C', (b + k, it), (b, it - k), (b, it - r))]
    return [outer, inner]


def _Z(l=55, lt=62, rt=507, r=521, yd=596, yb=104, w=109, p=544, bp=176, run=62):
    """The Z, built as the approved lowercase z: a top bar ending in a beak at the top left (lt, down to p), cut
    vertically at the right (rt) where the diagonal's right edge leaves it at yd; the diagonal (horizontal width w)
    down to the bottom bar, cut vertically at the left (l, up to yb), with a beak at the bottom right (r, up to bp)."""
    k = (rt - w - l) / (yd - yb)                       # the diagonal's run per unit of rise
    xd = rt - k * (yd - FOOT_ARM)                      # its right edge on the bottom bar
    xu = l + k * (CAP - ARM - yb)                      # its left edge under the top bar
    return [('M', (lt, CAP)), ('L', (rt, CAP)), ('L', (rt, yd)), ('L', _r((xd, FOOT_ARM))), ('L', (r - run, FOOT_ARM)),
            beak((r - run, FOOT_ARM), (r, bp)), ('L', (r, 0)), ('L', (l, 0)), ('L', (l, yb)), ('L', _r((xu, CAP - ARM))),
            ('L', (lt + run, CAP - ARM)), beak((lt + run, CAP - ARM), (lt, p))]


def _J(a=235, el=84, er=59, ys=200, bot=150, ball=(31, 107), r=52, floor=(140, 46), yi=200,
       ho=(0.6, 0.62), hb=(0.45, 0.55), hn=(0.5, 0.6), hf=(0.45, 0.62)):
    """The J (owner, 2026-12-15: "You never really finished the capital J"): the I's curved serif at the top, reaching
    further left (el) than right (er); stem, hook and ball one contour as before (amp.jay): the outer edge turns from
    the stem (ys) to the hook's lowest point (bot), sweeps up round the ball (centre, radius r) and the ball's inner
    side runs down into the counter's floor, which rises back into the stem at yi. Every join is tangent."""
    b = a + S
    cx, cy = ball
    fx, fy = floor
    return ([('M', (a - el, CAP))] + tr(b, er)
            + [('L', (b, ys)),
               ('C', (b, ys - ho[0] * (ys + OV)), (bot + ho[1] * (b - bot), -OV), (bot, -OV)),
               ('C', (bot - hb[0] * (bot - cx + r), -OV), (cx - r, cy - hb[1] * (cy + OV)), (cx - r, cy)),
               ('C', (cx - r, cy + 0.552 * r), (cx - 0.552 * r, cy + r), (cx, cy + r)),
               ('C', (cx + 0.552 * r, cy + r), (cx + r, cy + 0.552 * r), (cx + r, cy)),
               ('C', (cx + r, cy - hn[0] * (cy - fy)), (fx - hn[1] * (fx - cx - r), fy), (fx, fy)),
               ('C', (fx + hf[0] * (a - fx), fy), (a, yi - hf[1] * (yi - fy)), (a, yi))]
            + tl(a, el)[:-1])


def _S_beak(left=43, top=268, notch=(425, 669), beak=(458, 474, 570), i_top=(270, 650), i_left=(131, 530),
       spine=((131, 400), (494, 345)), right=(494, 180), bot=266, notch2=(92, 34), beak2=(56, 40, 130),
       i_bot=(262, 51), i_right=(400, 182), spine2=((400, 330), (43, 360)), tipw=30, k=(0.4, 0.3), k2=(0.3, 0.3),
       lift=(680, 20), hh=(0.28, 0.55, 0.13, 0.35), hh2=(0.27, 0.55, 0.14, 0.39)):
    """The S: the C's beak at the top right (beak = x of its top corner, its outer face, its tip's height), and the
    same beak turned over at the bottom left (beak2), as the classic S (Georgia, Noto Serif) has, both shorter (126)
    and lighter than the C's (owner, 2026-12-15: "a little too prominent", then "more subtle", joined "more
    smoothly"): 110 deep, 30 at the tip, and the arc runs into each beak through a shallow round hollow (notch, a
    level low point) instead of a V, each beak 20 inside the cap line or baseline so the arm turns in toward
    the centre as it ends ("a little more curve"); handles set for even curvature, with no jumps where the
    pieces meet ("make them as elegant as possible"); the spine one
    curve on each side, from the upper counter's left extreme to the lower bowl's right one."""
    bl_, bo, by = beak
    bl2, bo2, by2 = beak2
    ix = 0.55 * (i_top[0] - i_left[0])
    return [('M', (left, 520)),
            ('C', (left, 626), (top - 0.55 * (top - left), CAP + OV), (top, CAP + OV)),
            ('C', (top + 0.45 * (notch[0] - top), CAP + OV), (notch[0] - hh[0] * (notch[0] - top), notch[1]), notch),
            ('C', (notch[0] + hh[1] * (bl_ - notch[0]), notch[1]), (bl_ - hh[2] * (bl_ - notch[0]), lift[0] - hh[3] * (lift[0] - notch[1])), (bl_, lift[0])),
            ('L', (bo, lift[0])), ('L', (bo, by)), ('L', (bo - tipw, by)),
            ('C', (bo - tipw, by + k[0] * (i_top[1] - by)), (i_top[0] + k[1] * (bo - tipw - i_top[0]), i_top[1]), i_top),
            ('C', (i_top[0] - ix, i_top[1]), (i_left[0], i_left[1] + 0.55 * (i_top[1] - i_left[1])), i_left),
            ('C', spine[0], spine[1], right),
            ('C', (right[0], right[1] - 0.55 * (right[1] + OV)), (bot + 0.55 * (right[0] - bot), -OV), (bot, -OV)),
            ('C', (bot - 0.45 * (bot - notch2[0]), -OV), (notch2[0] + hh2[0] * (bot - notch2[0]), notch2[1]), notch2),
            ('C', (notch2[0] - hh2[1] * (notch2[0] - bl2), notch2[1]), (bl2 + hh2[2] * (notch2[0] - bl2), lift[1] + hh2[3] * (notch2[1] - lift[1])), (bl2, lift[1])),
            ('L', (bo2, lift[1])), ('L', (bo2, by2)), ('L', (bo2 + tipw, by2)),
            ('C', (bo2 + tipw, by2 - k2[0] * (by2 - i_bot[1])), (i_bot[0] - k2[1] * (i_bot[0] - bo2 - tipw), i_bot[1]), i_bot),
            ('C', (i_bot[0] + 0.55 * (i_right[0] - i_bot[0]), i_bot[1]), (i_right[0], i_right[1] - 0.55 * (i_right[1] - i_bot[1])), i_right),
            ('C', spine2[0], spine2[1], (left, 520))]


def _S(left=43, top=268, corner=(478, 648), face_bot=540, tipw=48, i_top=(270, 650), i_left=(131, 530),
       spine=((131, 400), (494, 345)), right=(494, 180), bot=266, corner2=(38, 48), face_top2=160,
       i_bot=(262, 51), i_right=(400, 182), spine2=((400, 330), (43, 360)), k=(0.3, 0.5), k2=(0.3, 0.5),
       arc=(0.5, 0.16), arc2=(0.5, 0.16), roll=0.62, roll2=0.62):
    """The S (2026-12-17, approved by the owner, after Cambria's S: build/s-2026-12-17/): each arm stays full weight to
    its end and stops in a vertical cut, the outer arc bending down into the corner, the cut's inner edge leaving its
    foot on a slant and turning into the counter. Top right: corner (x of the outer face, its top), the face down to
    face_bot, tipw wide at its foot; bottom left the same turned over (corner2, face_top2). The spine and the bowls
    are those of the earlier drawing (_S_beak, the C's beak with a hollow before it, 2026-12-15).
    The outer arc rolls over into the cut (owner's choice C, 2026-12-17, build/s-roll-2026-12-17/): the corner 28 units
    below the first drawing's 676 (above its 20 at the bottom), the arc's last control arc[1] of its width back from the
    corner and `roll` of the corner's depth above it, so the arc meets the cut at about 50 degrees, not 12."""
    cx, cy = corner
    cx2, cy2 = corner2
    return [('M', (left, 520)),
            ('C', (left, 626), (top - 0.55 * (top - left), CAP + OV), (top, CAP + OV)),
            ('C', (top + arc[0] * (cx - top), CAP + OV), (cx - arc[1] * (cx - top), cy + roll * (CAP + OV - cy)), (cx, cy)),
            ('L', (cx, face_bot)), ('L', (cx - tipw, face_bot)),
            ('C', (cx - tipw, face_bot + k[0] * (i_top[1] - face_bot)), (i_top[0] + k[1] * (cx - tipw - i_top[0]), i_top[1]), i_top),
            ('C', (i_top[0] - 0.55 * (i_top[0] - i_left[0]), i_top[1]), (i_left[0], i_left[1] + 0.55 * (i_top[1] - i_left[1])), i_left),
            ('C', spine[0], spine[1], right),
            ('C', (right[0], right[1] - 0.55 * (right[1] + OV)), (bot + 0.55 * (right[0] - bot), -OV), (bot, -OV)),
            ('C', (bot - arc2[0] * (bot - cx2), -OV), (cx2 + arc2[1] * (bot - cx2), cy2 - roll2 * (cy2 + OV)), (cx2, cy2)),
            ('L', (cx2, face_top2)), ('L', (cx2 + tipw, face_top2)),
            ('C', (cx2 + tipw, face_top2 - k2[0] * (face_top2 - i_bot[1])), (i_bot[0] - k2[1] * (i_bot[0] - cx2 - tipw), i_bot[1]), i_bot),
            ('C', (i_bot[0] + 0.55 * (i_right[0] - i_bot[0]), i_bot[1]), (i_right[0], i_right[1] - 0.55 * (i_right[1] - i_bot[1])), i_right),
            ('C', spine2[0], spine2[1], (left, 520))]


OV = 12                        # overshoot of the round capitals: -12 to 712


def _seg_pt(seg, t):
    p0, c1, c2, p3 = seg
    u = 1 - t
    return tuple(u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p3[k] for k in (0, 1))


def _seg_split(seg, t):
    p0, c1, c2, p3 = seg
    lerp = lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    a, b, c = lerp(p0, c1), lerp(c1, c2), lerp(c2, p3)
    d, e = lerp(a, b), lerp(b, c)
    m = lerp(d, e)
    return (p0, a, d, m), (m, e, c, p3)


def _at_x(seg, x):
    """The parameter where a segment that runs monotonically in x reaches x."""
    lo, hi = 0.0, 1.0
    up = seg[3][0] > seg[0][0]
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (_seg_pt(seg, mid)[0] < x) == up else (lo, mid)
    return lo


def _quarters(l, r, b, t, k):
    """The four quarters of an oval, clockwise from the top: top-right, right-bottom, bottom-left, left-top."""
    cx, cy = (l + r) / 2, (b + t) / 2
    hx, hy = (r - l) / 2 * k, (t - b) / 2 * k
    return [((cx, t), (cx + hx, t), (r, cy + hy), (r, cy)), ((r, cy), (r, cy - hy), (cx + hx, b), (cx, b)),
            ((cx, b), (cx - hx, b), (l, cy - hy), (l, cy)), ((l, cy), (l, cy + hy), (cx - hx, t), (cx, t))]


def _ops(segs):
    return [('M', _r(segs[0][0]))] + [('C', _r(c1), _r(c2), _r(p)) for _, c1, c2, p in segs]


def _rev(segs):
    return [(p, c2, c1, p0) for p0, c1, c2, p in reversed(segs)]


def _O(outer=(43, 649), inner=(145, 547), k=0.57, ki=0.56, ib=44):
    """The O: two ovals, points only at the extremes. Sides 102 (the round weight), top and bottom 56 (the thin).
    ib: the counter's bottom (and CAP - ib its top); other weights pass their own (handkit.py)."""
    return [_ops(_quarters(outer[0], outer[1], -OV, CAP + OV, k)),
            _ops(_rev(_quarters(inner[0], inner[1], ib, CAP - ib, ki)))]


def _Q(outer=(43, 649), inner=(145, 547), up=(406, (440, -50), (560, -108), (657, -128)),
       lo=((645, -170), (560, -158), (360, -95), 298), k=0.57, ki=0.56, ib=44):
    """The O's bowl with a tail: the tail leaves the bowl's underside between lo[3] and up[0] (either side of the
    bottom), sweeps down to the right and ends in a slanted cut (up[3] to lo[0])."""
    q = _quarters(outer[0], outer[1], -OV, CAP + OV, k)
    a = _seg_split(q[1], _at_x(q[1], up[0]))[0]
    z = _seg_split(q[2], _at_x(q[2], lo[3]))[1]
    tail = [(a[3], up[1], up[2], up[3])]
    outer_ops = _ops([q[0], a]) + [('C', _r(up[1]), _r(up[2]), _r(up[3])), ('L', _r(lo[0])),
                                    ('C', _r(lo[1]), _r(lo[2]), _r(z[0]))] + _ops([z, q[3]])[1:]
    return [outer_ops, _ops(_rev(_quarters(inner[0], inner[1], ib, CAP - ib, ki)))]


def _top(o_left, top_x, notch, beak, i_top, i_left, tipw=TIPH, k=(0.58, 0.5)):
    """The upper half shared by C and G, from the outer left extreme (o_left, 348) up over the top to the notch,
    the beak (beak = (x of its top-left corner, x of its outer face, y of its tip)): up to the cap line, down the
    outer face, the tip, then its underside: one curve leaving the tip upright, as the capital serif's curve does,
    that is also the counter's arc up to its top (i_top); then down to the counter's left extreme (i_left, 350)."""
    bl_, bo, by = beak
    hx = 0.58 * (top_x - o_left)
    ix = 0.55 * (i_top[0] - i_left)
    return [('C', (o_left, 560), (top_x - hx, CAP + OV), (top_x, CAP + OV)),
            ('C', (top_x + 0.45 * (notch[0] - top_x), CAP + OV), (notch[0] - 44, min(notch[1] + 50, CAP + 4)), notch),
            ('L', (bl_, CAP)), ('L', (bo, CAP)), ('L', (bo, by)), ('L', (bo - tipw, by)),
            ('C', (bo - tipw, by + k[0] * (i_top[1] - by)), (i_top[0] + k[1] * (bo - tipw - i_top[0]), i_top[1]), i_top),
            ('C', (i_top[0] - ix, i_top[1]), (i_left, 520), (i_left, 350))]


def _flip(ops, start):
    """The path ops (from start) mirrored top to bottom about half the cap height and run backwards: returns the
    ops that go from the mirrored end back to the mirrored start."""
    m = lambda p: (p[0], CAP - p[1])
    pts, prev = [], start
    for op in ops:
        pts.append((op, prev))
        prev = op[-1]
    out = []
    for op, before in reversed(pts):
        if op[0] == 'C':
            out.append(('C', m(op[2]), m(op[1]), m(before)))
        else:
            out.append(('L', m(before)))
    return out


TIP_ROUND = 0.36         # the corners of the C's lower end, rounded over this share of the end's width


def _split(p0, p1, p2, p3, t):
    """The cubic cut at t: its two halves."""
    mix = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    a, b, c = mix(p0, p1), mix(p1, p2), mix(p2, p3)
    d, e = mix(a, b), mix(b, c)
    m = mix(d, e)
    return (p0, a, d, m), (m, e, c, p3)


def _tail(bot, ibot, ib, end, w):
    """The C's lower right (owner, 2026-12-27: near the top curve, not curving up at the end, the tip rounded): one
    steady arc, a parabola, from the lowest point (bot, -OV) to its low end; the stroke thins to w there. Returns
    (start point, the outer edge run back to the lowest point, the inner edge from (ibot, ib) and round the tip)."""
    d, h = end[0] - bot, end[1] + OV
    n = (d * d + 4 * h * h) ** 0.5
    ux, uy = d / n, 2 * h / n                             # the direction of the stroke at its end
    ei = (end[0] - w * uy, end[1] + w * ux)
    outer = ((bot, -OV), (bot + d / 3, -OV), (bot + 2 * d / 3, -OV + h / 3), end)
    xc = ei[0] - (ei[1] - ib) * ux / uy                   # where the inner edge's two end directions meet
    inner = ((ibot, ib), (ibot + 0.667 * (xc - ibot), ib), (ei[0] + 0.667 * (xc - ei[0]), ei[1] + 0.667 * (ib - ei[1])), ei)
    r = TIP_ROUND * w

    def shorten(c):
        lo, hi = 0.5, 1.0
        for _ in range(40):
            t = (lo + hi) / 2
            q = _split(*c, t)[0][3]
            lo, hi = (t, hi) if ((q[0] - c[3][0]) ** 2 + (q[1] - c[3][1]) ** 2) ** 0.5 > r else (lo, t)
        return _split(*c, lo)[0]
    outer, inner = shorten(outer), shorten(inner)

    def corner(p, c, q):
        """From p round the corner c to q: exactly one TrueType curve."""
        return [('C', (p[0] + 2 / 3 * (c[0] - p[0]), p[1] + 2 / 3 * (c[1] - p[1])),
                 (q[0] + 2 / 3 * (c[0] - q[0]), q[1] + 2 / 3 * (c[1] - q[1])), q)]
    cut = lambda f, g: (f[0] + r * (g[0] - f[0]) / w, f[1] + r * (g[1] - f[1]) / w)
    round_tip = corner(inner[3], ei, cut(ei, end)) + ([('L', cut(end, ei))] if r < 0.49 * w else []) + corner(cut(end, ei), end, outer[3])
    return outer[3], [('C', outer[2], outer[1], outer[0])], [('C',) + tuple(inner[1:])] + round_tip


def _C(o_left=44, bot=358, top_x=355, notch=(548, 672), beak=(578, 594, 570), i_top=(364, 655), i_left=142,
       ibot=366, end=(606, 74), endw=43, tipw=34, k=(0.6, 0.5), ib=44):
    """The C: the upper terminal a vertical beak whose underside is the capital serif's curve; the lower one clean:
    one steady arc from the lowest point to a low end with a rounded tip (_tail)."""
    start, back, on = _tail(bot, ibot, ib, end, endw)
    return ([('M', start)] + back
            + [('C', (bot - 0.6 * (bot - o_left), -OV), (o_left, 140), (o_left, 348))]
            + _top(o_left, top_x, notch, beak, i_top, i_left, tipw, k)
            + [('C', (i_left, 170), (ibot - 0.57 * (ibot - i_left), ib), (ibot, ib))] + on)


def _G(o_left=42, bot=358, top_x=349, notch=(522, 668), beak=(548, 564, 570), i_top=(358, 655), i_left=144,
       ibot=340, stem=(475, 568), bar=(300, 101, 70), crotch=100, tipw=34, k=(0.6, 0.35), ib=50):
    """The G: the C's upper half (the same beak), the bowl round to the jaw; the jaw's stem (stem) is capped at
    bar[0] by a slab reaching bar[1] left and bar[2] right, with the capital serif's curve under both sides. The
    counter runs round its bottom and up into the stem in one curve, meeting it at crotch (owner, 2026-12-15: the
    release's flat run along the counter's bottom was wrong). Its beak is the S's, shorter and lighter than the C's
    (owner, 2026-12-15)."""
    a, b = stem
    dy = bar[0] - CAP
    lift = lambda ops: [(op,) + tuple((x, y + dy) for x, y in pts) for op, *pts in ops]
    return ([('M', (o_left, 348))]
            + _top(o_left, top_x, notch, beak, i_top, i_left, tipw, k)
            + [('C', (i_left, 170), (ibot - 0.6 * (ibot - i_left), ib), (ibot, ib)),
               ('C', (ibot + 0.5 * (a - ibot), ib), (a - 0.2 * (a - ibot), ib + 14), (a, crotch))]   # round into the stem
            + lift(tl(a, bar[1]) + tr(b, bar[2]))
            + [('L', (b, 40)), ('C', (b - 20, 8), (bot + 0.45 * (b - bot), -OV), (bot, -OV)),
               ('C', (bot - 0.6 * (bot - o_left), -OV), (o_left, 140), (o_left, 348))])


def _Schwa(o_left=44, right=619, w=98, wl=102, bar=(322, 379), bot=358, ibot=366, end=(596, 74), endw=43,
           k=0.57, ki=0.56, ib=44):
    """Ə: the turned e at capital height. Its upper half is the C's lower half turned over (the clean cut, as the e's
    terminal is the c's), its lower half a closed bowl of the O's curve, the bar across the middle at the O's thin
    weight (a bar inside a closed bowl, as Θ e). The outer left edge rises to the bar's top and turns into it, the
    e's corner turned over."""
    X = o_left + right                                    # the C turned about the middle of the letter's width
    rot = lambda p: (X - p[0], CAP - p[1])
    turn = lambda ops: [(op,) + tuple(rot(p) for p in pts) for op, *pts in ops]
    start, back, on = _tail(bot, ibot, ib, end, endw)
    cx = (o_left + right) / 2
    i_r = right - w                                       # the right side's inner edge (the C's i_left turned)
    il = o_left + wl
    icx = (il + i_r) / 2
    b0, b1 = bar
    outer = ([('M', rot(start))] + turn(back) + [
             ('C', rot((bot - 0.6 * (bot - o_left), -OV)), rot((o_left, 140)), (right, 350)),
             ('C', (right, 350 - k * (350 + OV)), (cx + k * (right - cx), -OV), (cx, -OV)),
             ('C', (cx - k * (cx - o_left), -OV), (o_left, b1 - k * (b1 + OV)), (o_left, b1)),
             ('L', (i_r, b1)),
             ('C', (i_r, b1 + 0.55 * (CAP - ib - b1)), rot((ibot - 0.57 * (ibot - (o_left + w)), ib)), rot((ibot, ib)))] + turn(on))
    inner = [('M', (il, b0)),
             ('C', (il, b0 - ki * (b0 - ib)), (icx - ki * (icx - il), ib), (icx, ib)),
             ('C', (icx + ki * (i_r - icx), ib), (i_r, b0 - ki * (b0 - ib)), (i_r, b0)),
             ('L', (il, b0))]
    return [[(op[0],) + tuple(_r(p) for p in op[1:]) for op in outer],
            [(op[0],) + tuple(_r(p) for p in op[1:]) for op in inner]]


def _D(a=117, w=94, e=EXT, flat=360, right=650, iflat=360, iright=554, thin=(53, 54), r=14):
    """The D: a stem with the capital serif on its outer side, the top and bottom hairlines running flat to flat
    (the counter's to iflat), the bowl round to its right extreme; the counter's corners at the stem lightly rounded."""
    b = a + w
    it, ib = CAP - thin[0], thin[1]
    cy, icy = CAP / 2, (it + ib) / 2
    k = 0.45 * r
    outer = ([('M', (a - e, CAP)), ('L', (flat, CAP)),
              ('C', (flat + 0.55 * (right - flat), CAP), (right, cy + 0.6 * cy), (right, cy)),
              ('C', (right, cy - 0.6 * cy), (flat + 0.55 * (right - flat), 0), (flat, 0))]
             + bl(a, e) + tl(a, e)[:-1])
    inner = [('M', (b, it - r)), ('L', (b, ib + r)), ('C', (b, ib + k), (b + k, ib), (b + r, ib)), ('L', (iflat, ib)),
             ('C', (iflat + 0.57 * (iright - iflat), ib), (iright, icy - 0.57 * (icy - ib)), (iright, icy)),
             ('C', (iright, icy + 0.57 * (it - icy)), (iflat + 0.57 * (iright - iflat), it), (iflat, it)),
             ('L', (b + r, it)), ('C', (b + k, it), (b, it - k), (b, it - r))]
    return [outer, inner]


def _counter(b, ib, it, iflat, iright, r=14):
    """A bowl's counter against a stem whose right edge is b (counter-clockwise), the D's: flat top and bottom from
    the stem to iflat, round to its right extreme iright, the corners at the stem lightly rounded."""
    icy, k = (it + ib) / 2, 0.45 * r
    return [('M', (b, it - r)), ('L', (b, ib + r)), ('C', (b, ib + k), (b + k, ib), (b + r, ib)), ('L', (iflat, ib)),
            ('C', (iflat + 0.57 * (iright - iflat), ib), (iright, icy - 0.57 * (icy - ib)), (iright, icy)),
            ('C', (iright, icy + 0.57 * (it - icy)), (iflat + 0.57 * (iright - iflat), it), (iflat, it)),
            ('L', (b + r, it)), ('C', (b + k, it), (b, it - k), (b, it - r))]


def _B(a=117, e=EXT, top=353, up=(555, 521), waist=(484, 378), lo=(592, 202), bot=365,
       upper=(403, 638, 342, 465), lower=(66, 341, 353, 496)):
    """The B: the stem with the capital serif on its outer side (the D's), two bowls meeting the stem in flat
    hairlines and each other at a waist; counters as the D's."""
    b = a + S
    return [[('M', (a - e, CAP)), ('L', (top, CAP)),
             ('C', (top + 0.55 * (up[0] - top), CAP), (up[0], up[1] + 0.55 * (CAP - up[1])), up),
             ('C', (up[0], up[1] - 0.5 * (up[1] - waist[1])), (waist[0] + 0.5 * (up[0] - waist[0]), waist[1]), waist),
             ('C', (waist[0] + 0.6 * (lo[0] - waist[0]), waist[1]), (lo[0], lo[1] + 0.55 * (waist[1] - lo[1])), lo),
             ('C', (lo[0], lo[1] - 0.55 * lo[1]), (bot + 0.55 * (lo[0] - bot), 0), (bot, 0))] + bl(a, e) + tl(a, e)[:-1],
            _counter(b, *upper), _counter(b, *lower)]


def _U(a1=101, w1=94, a2=584, w2=65, e=EXT, inner=((231, 50, 380), 232), outer=(221, 376, 225)):
    """The U: a stem and a thin stem, each with the capital serif on both sides at the top, the bowl joining them.
    inner = ((where it leaves the left stem, its bottom, its bottom's x), where it reaches the right stem);
    outer = (where it leaves the right stem, its bottom's x, where it reaches the left stem)."""
    b1, b2 = a1 + w1, a2 + w2
    (l1, ib, ix), r1 = inner
    r2, ox, l2 = outer
    return ([('M', (a1 - e, CAP))] + tr(b1, e)
            + [('L', (b1, l1)), ('C', (b1, l1 - 0.55 * (l1 - ib)), (ix - 0.5 * (ix - b1), ib), (ix, ib)),
               ('C', (ix + 0.5 * (a2 - ix), ib), (a2, r1 - 0.55 * (r1 - ib)), (a2, r1))]
            + tl(a2, e) + tr(b2, e)
            + [('L', (b2, r2)), ('C', (b2, r2 - 0.6 * (r2 + OV)), (ox + 0.55 * (b2 - ox), -OV), (ox, -OV)),
               ('C', (ox - 0.55 * (ox - a1), -OV), (a1, l2 - 0.6 * (l2 + OV)), (a1, l2))]
            + tl(a1, e)[:-1])


DRAWN = {'J': _J(), 'B': _B(), 'D': _D(), 'U': _U(), 'C': _C(), 'G': _G(), 'O': _O(), 'K': _K(), 'P': _P(), 'S': _S(), 'Z': _Z(), 'V': _V(), 'X': _X(), 'Y': _Y(), 'Q': _Q(), 'W': _W(), 'M': _M(), 'N': _N(), 'H': _H(), 'I': _I(), 'L': _L(), 'E': _E(), 'F': _F(), 'T': _T(), 'Ə': _Schwa()}
DRAWN_MONO = {'J': _J(353, 170, 63, 200, 263, (100, 107), 52, (245, 46), 200),
              'B': _B(98, 49, 308, (477, 521), (418, 378), (508, 202), 318, (403, 638, 298, 388), (66, 341, 321, 414)),
              'D': _D(82, 94, 46, 292, 527, 285, 431),
              'U': _U(69, 93, 434, 73, 46, ((223, 51, 290), 227), (218, 287, 222)),
              'C': _C(53, 319, 316, (474, 664), (504, 518, 570), (323, 655), 149, 325, (528, 74), 41, 34, (0.3, 0.5)),
              'G': _G(50, 300, 307, (446, 668), (476, 490, 570), (307, 655), 151, 300, (397, 491), (300, 80, 56), 100, 34, (0.45, 0.35)),
              'O': _O((48, 525), (149, 424)),
              'K': _K(74, 49, ((178, 352), -0.705, 80), ((500, 40), 0.515, 101), 43, 24, 43, 24),
              'P': _P(92, 46, 46, 335, 529, 292, 335, 432),
              'S': _S(72, 280, (474, 648), 540, 48, (281, 650), (160, 530), ((160, 400), (487, 345)), (487, 180), 278,
                       (66, 48), 160, (278, 51), (393, 182), ((393, 330), (72, 360))),
              'Z': _Z(79, 87, 487, 499, 597, 105, 105, 560, 140, 96),
              'V': _V((276, 298), 0.297, 0.297, 98, 70, 48, 24),
              'X': _X((284, 358), 0.53, 100, -0.527, 72, 43, 24),
              'Y': _Y(244, 330, 0.536, 98, 0.50, 70, 40, 24, 100),
              'Q': _Q((48, 525), (149, 424), (332, (360, -45), (450, -110), (531, -128)), ((521, -170), (460, -158), (300, -92), 247)),
              'W': _W((170, 199), (373, 403), 0.174, 0.174, 82, 66, 287, 84, 54, 16, 36, 30),
              'M': _M(63, 64, 417, 94, 68, 36, 287, 88, 57, 16, 44, 40, 42),
              'N': _N(79, 70, 425, 138, 193, 439, 502, 50), 'H': _H(74, 405, e=49), 'I': _I(240, e=151), 'L': _L(107, (58, 58), 58, 529, 200),
              'E': _E(97, 50, 499, 560, 402, (340, 404), 519, 140, 96),
              'F': _F(101, 50, (54, 54), 523, 560, 436, (330, 394), 96),
              'T': _T(240, 57, 517, 560, 103, 96),
              'Ə': _Schwa(53, 520, 96, 100, (322, 379), 319, 325, (520, 74), 41)}


APPROVED = 'BCDEFGHIJKLMNOPQSTUVWXYZƏ'    # approved by the owner (2026-12-15; Ə 2026-12-17); only these go into a build (regular.py)
DRAFT = ''                               # drawings awaiting the owner's approval: in scratch builds only


def glyph(ch, mono=False):
    """A drawn capital as a TrueType glyph (Mono: its own placement where it has one)."""
    c = (DRAWN_MONO if mono else DRAWN)[ch]
    return penkit.glyph(c if isinstance(c[0], list) else [c])


def redraw(font, mono, assemble, letters=None):
    """Replace each drawn capital (and every glyph carrying its outline). Returns (names, advances, centre shifts)."""
    names, advances, centre = [], {}, {}
    for ch in (letters or APPROVED + DRAFT):
        more, widths, shifts = handr.replace_letter(font, ch, glyph(ch, mono), mono, assemble)
        if ch in SIDES_AS and not mono:
            widths, shifts = _sides_as(font, ch, SIDES_AS[ch], widths, shifts)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
    return names, advances, centre


SIDES_AS = {'Ə': 'O'}    # spaced against the O (the base Ə, whose spacing replace_letter keeps, was a narrower drawing)


def _sides_as(font, ch, model, widths, shifts):
    """Space the proportional letter ch against model (already placed) as the companion faces space it (space.py,
    space.SIDES_AS): the model's sidebearings, moved space.BLEND of the way to where the optical measure that
    letters._placement uses would put ch. rhythm.apply then moves it with the model (rhythm.FOLLOW)."""
    import letters
    import space
    cmap, glyf, hmtx = font.getBestCmap(), font['glyf'], font['hmtx']
    name, ref = cmap[ord(ch)], cmap[ord(model)]
    g, o = glyf[name], glyf[ref]
    g.recalcBounds(glyf)
    zl, zr, dl, dr = letters._measure(o, glyf, True)
    nl, nr, ndl, ndr = letters._measure(g, glyf, True)
    dxo = zl + dl - (nl + ndl)                              # where letters._placement would move ch
    width_opt = hmtx[ref][0] - zr + dr + nr + dxo - ndr
    opt_l, opt_r = g.xMin + dxo, width_opt - (g.xMax + dxo)
    lo, ro = o.xMin, hmtx[ref][0] - o.xMax
    left = int(round(lo + space.BLEND * (opt_l - lo)))
    right = int(round(ro + space.BLEND * (opt_r - ro)))
    dx = left - g.xMin
    g.coordinates.translate((dx, 0))
    g.recalcBounds(glyf)
    width = g.xMax + right
    hmtx[name] = (width, g.xMin)
    return {**widths, name: width}, {**shifts, name: shifts.get(name, 0) + dx}
