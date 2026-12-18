"""The hand-drawn capitals of the Regulars (handuc.py) at the weight of any face (2026-12-16, owner: "make those the
newer serif standard for all of them").

Each letter calls the same construction as the Regular (handuc._M, _N, _W, _K ...) with the Regular's own parameters,
its widths scaled by the kit's width ratio for the face (the same ratio the released Bold, Italic and Bold Italic use)
and its stroke weights replaced by the face's (uc.C: stems, thick and thin diagonals, serif reach and thickness).
At Regular weight (p = 'R') the result is the hand drawing itself, moved so that the left stem's edge is at x = 0, as
every kit capital. The Italic capitals are these drawings sheared by kit.finish; the Mono ones go through mono.Mono.
"""
import contextlib

import handuc as H
import kit
from kit import Shape


def contour(ops, dx=0.0):
    """handuc path ops -> a kit contour (start point, 2-tuples, 6-tuples), moved by dx."""
    out = []
    for op, *pts in ops:
        q = [(x + dx, y) for x, y in pts]
        if op in 'ML':
            out.append(q[0])
        else:
            out.append((*q[0], *q[1], *q[2]))
    if len(out[-1]) == 2 and out[-1] == out[0]:
        out.pop()
    return out


@contextlib.contextmanager
def weight(p, c):
    """handuc's module measures set to the face's: capital stem, serif tip and drop, serif reach, arms."""
    keep = {k: getattr(H, k) for k in ('S', 'TIPH', 'DROP', 'REACH', 'ARM', 'FOOT_ARM', 'EDROP', 'ETURN')}
    H.TIPH, H.DROP = kit.serif_tip(c.T)
    H.S = c.S
    H.REACH = reach(c)
    H.ARM, H.FOOT_ARM = c.th, c.th + 6
    # the inner serif turn of V X Y K (_dturn) grows with the stem: at a fixed size the heavier stroke folds it
    # into a curl (Bold draft 1, 2026-12-16)
    g = min(1.0, 94 / c.S) ** .5
    H.EDROP, H.ETURN = 78 * g, 24 * g
    try:
        yield
    finally:
        for k, v in keep.items():
            setattr(H, k, v)


def reach(c, e=H.EXT):
    """A serif reach of the Regular (EXT 59) at the face's reach (uc.C.r, 58 in the Regular)."""
    return e * c.r / 58


def _N(p):
    from uc import C
    c = C(p)
    a1, w, a2, top, join, foot, cross = 117, 64, 540, 233, 201, 548, 586
    s = (top - a2) / (700 - join)
    d_r = a2 + s * (-10 - join) - foot                    # horizontal weight of the diagonal
    t = p.v(72, 86, 68, 82) * p.hx
    d = (p.v(118, 182, 114, 174) if p.mono else p.v(118, 192, 126, 186)) * p.hx
    k = p.v(1, 626 / 578, 560 / 578, 606 / 578)
    w2 = w * t / 72
    b2 = a1 + (a2 + w - a1) * k
    a2n = b2 - w2
    b1 = a1 + w2
    dn = d_r * d / 118
    topn = a1 + (top - a1) * d / 118
    footn = a2n + (foot - a2)
    sl = (topn - (footn + dn)) / 710
    joinn = -10 + (a2n - footn - dn) / sl
    crossn = -10 + (b1 - footn) / sl
    with weight(p, c):
        ops = H._N(a1, w2, a2n, topn, joinn, footn, crossn, reach(c))
    return Shape(contour(ops, -a1)), p.v(66, 60, 62, 56), b2 - a1, p.v(64, 60, 56, 52)


def _M(p):
    from uc import C
    c = C(p)
    if p.mono:          # its own narrow drawing, as the Regular's (DRAWN_MONO), at the face's weights
        a1, w1, a2, w2, top, over, mx, heavy, thin, flat, et, ef, er = 63, 64, 417, 94, 68, 36, 287, 88, 57, 16, 44, 40, 42
        tl, tr, dt, th_, fl = (p.v(56, 82, 54, 78) / 56, p.v(70, 106, 68, 102) / 70, p.v(96, 140, 92, 134) / 96,
                               p.v(48, 62, 46, 60) / 48, p.v(22, 34, 22, 32) / 22)
        k = p.v(438, 446, 430, 436) / 438
    else:
        a1, w1, a2, w2, top, over, mx, heavy, thin, flat, et, ef, er = 109, 64, 682, 94, 72, 31, 442, 91, 60, 20, 59, 59, 59
        tl, tr, dt, th_, fl = (p.v(72, 82, 68, 78) / 72, p.v(88, 142, 86, 138) / 88, p.v(106, 166, 99, 159) / 106,
                               p.v(80, 94, 76, 90) / 80, p.v(24, 44, 22, 42) / 24)
        k = p.v(668, 760, 648, 738) / 668
    x = lambda v: a1 + (v - a1) * k
    w1n, w2n = w1 * tl, w2 * tr
    b2 = x(a2 + w2)
    with weight(p, c):
        ops = H._M(a1, w1n, b2 - w2n, w2n, top * k, over * k, x(mx), heavy * dt, thin * th_, flat * fl,
                   reach(c, et), reach(c, ef), reach(c, er))
    return Shape(contour(ops, -a1)), p.v(70, 60, 64, 56), b2 - a1, p.v(62, 58, 56, 52)


def _W(p):
    from uc import C
    c = C(p)
    b1, b2, s1, s4, h1, h4, mx, heavy, thin, flat, ei = (244, 267), (663, 686), .275, .277, 92, 66, 465, 90, 58, 20, 36
    k = p.v(982, 1084, 950, 1050) / 982
    hl = (c.hl - p.v(4, 14, 4, 14)) / (106 - 4)
    hr = (c.hr - p.v(2, 8, 2, 8)) / (64 - 2)
    fl = p.v(32, 52, 30, 50) / 32
    x0 = b1[0] - s1 * 712                                   # the outer edge of the first stroke at the cap line
    x = lambda v: x0 + (v - x0) * k
    f1 = (b1[1] - b1[0]) * fl
    f2 = (b2[1] - b2[0]) * fl
    c1, c2 = (x(b1[0]) + x(b1[1])) / 2, (x(b2[0]) + x(b2[1])) / 2
    nb1, nb2 = (c1 - f1 / 2, c1 + f1 / 2), (c2 - f2 / 2, c2 + f2 / 2)
    with weight(p, c):
        ops = H._W(nb1, nb2, s1 * k, s4 * k, h1 * hl, h4 * hr, x(mx), heavy * hl, thin * hr, flat * fl,
                   reach(c), reach(c, ei))
    right = nb2[1] + s4 * k * 712
    return Shape(contour(ops, -x0)), p.v(32, 32, 40, 36), right - x0, p.v(32, 32, 12, 12)


def _K(p):
    from uc import C
    c = C(p)
    a, (pa, sa, wa), (pl, sl, wl), ei, li = 117, ((242, 347), -0.857, 77), ((625, 40), 0.624, 103), 28, 28
    k = p.v(614, 690, 592, 664) / 614
    b0 = a + 94
    b = a + c.S
    x = lambda v: b + (v - b0) * k
    wan = wa * (c.hr + p.v(8, 18, 10, 18)) / 72
    wln = wl * c.hl / 106
    with weight(p, c):
        ops = H._K(a, reach(c), ((x(pa[0]), pa[1]), sa * k, wan), ((x(pl[0]), pl[1]), sl * k, wln),
                   reach(c), reach(c, ei), reach(c), reach(c, li))
    right = x(pl[0]) + sl * k * pl[1]
    return Shape(contour(ops, -a)), p.v(104, 88, 98, 86), right - a, p.v(16, 12, 8, 6)


def _ratio(p, r, b, i, bi):
    return p.v(r, b, i, bi) / r


def _shape(contours, dx):
    """Outer contour(s) filled, counters cut (handuc lists the outer first)."""
    if isinstance(contours[0][0], str):
        contours = [contours]
    s = Shape(contour(contours[0], dx))
    for c in contours[1:]:
        s.cut(contour(c, dx))
    return s


def _H(p):
    from uc import C
    c = C(p)
    a1 = 117
    k = _ratio(p, 558, 648, 540, 624)
    b2 = a1 + (579 + 94 - a1) * k
    th = c.th
    with weight(p, c):
        ops = H._H(a1, b2 - c.S, (380 - th / 2, 380 + th / 2), reach(c))
    return _shape(ops, -a1), c.sb, b2 - a1, c.sb


def _I(p):
    from uc import C
    c = C(p)
    with weight(p, c):
        ops = H._I(117, reach(c))
    return _shape(ops, -117), c.sb, c.S, c.sb


def _L(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 470, 518, 452, 496)
    with weight(p, c):
        ops = H._L(117, (reach(c), reach(c)), reach(c), 117 + 456 * k, 190 * _ratio(p, 190, 206, 184, 200))
    return _shape(ops, -117), c.sb, 456 * k, p.v(30, 24, 28, 22)


def _E(p):
    from uc import C
    c = C(p)
    a = 117
    kt, km, kb = _ratio(p, 438, 488, 422, 468), _ratio(p, 344, 392, 332, 378), _ratio(p, 460, 514, 442, 492)
    dt, db = _ratio(p, 158, 172, 154, 166), _ratio(p, 174, 188, 170, 182)
    th = c.th
    with weight(p, c):
        ops = H._E(a, reach(c), a + 439 * kt, 700 - 156 * dt, a + 342 * km, (372 - th / 2, 372 + th / 2), a + 462 * kb,
                   176 * db)
    return _shape(ops, -a), c.sb, 462 * kb, p.v(48, 38, 44, 36)


def _F(p):
    from uc import C
    c = C(p)
    a = 117
    kt, km = _ratio(p, 438, 486, 422, 466), _ratio(p, 356, 404, 342, 390)
    dt = _ratio(p, 158, 172, 154, 166)
    th = c.th
    with weight(p, c):
        ops = H._F(a, reach(c), (reach(c), reach(c)), a + 454 * kt, 700 - 159 * dt, a + 369 * km,
                   (362 - th / 2, 362 + th / 2))
    return _shape(ops, -a), c.sb, 454 * kt, p.v(30, 22, 24, 18)


def _T(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 530, 566, 508, 544)
    cx = 281
    l, r = cx - (cx - 16) * k, cx + (546 - cx) * k
    with weight(p, c):
        ops = H._T(cx - c.S / 2, l, r, 700 - 160 * _ratio(p, 160, 168, 154, 162), reach(c))
    dx = 26 - l
    return _shape(ops, dx), p.v(14, 14, 18, 16), r + dx + 26, p.v(14, 14, 10, 10)


def _Z(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 466, 520, 450, 502)
    x = lambda v: 55 + (v - 55) * k
    with weight(p, c):
        ops = H._Z(55, x(62), x(507), x(521), 596, 104, 109 * _ratio(p, 124, 172, 102, 164) * p.hx, 544, 176)
    return _shape(ops, -55), p.v(48, 40, 38, 32), x(521) - 55, p.v(46, 38, 30, 26)


def _O(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 606, 640, 586, 620)
    w = 606 * k
    o = 102 * c.O / 100
    ib = -12 + 56 * c.tt / 57
    with weight(p, c):
        ops = H._O((43, 43 + w), (43 + o, 43 + w - o), ib=ib)
    return _shape(ops, -43), c.sbr, w, c.sbr


def _Q(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 606, 640, 586, 620)
    x = lambda v: 43 + (v - 43) * k
    w = 606 * k
    o = 102 * c.O / 100
    ib = -12 + 56 * c.tt / 57
    xs = lambda pt: (x(pt[0]), pt[1])
    up = (x(406), xs((440, -50)), xs((560, -108)), xs((657, -128)))
    lo = (xs((645, -170)), xs((560, -158)), xs((360, -95)), x(298))
    with weight(p, c):
        ops = H._Q((43, 43 + w), (43 + o, 43 + w - o), up, lo, ib=ib)
    return _shape(ops, -43), c.sbr, w, p.v(56, 46, 40, 34)


def _C(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 556, 590, 538, 572)
    o, x0 = 98 * c.O / 100, 44
    x = lambda v: x0 + (v - x0) * k
    t = c.tt / 57
    tip = 34 * _ratio(p, 50, 66, 46, 62)
    eo, ei = (x(606), 158), (x(606) - (606 - 568) * t, 158 + 20 * t)
    with weight(p, c):
        ops = H._C(x0, x(358), x(355), (x(548), 672), (x(578), x(594), 570), (x(364), 712 - 57 * t), x0 + o,
                   x(366), eo, ei, tip, ib=-12 + 56 * t)
    return _shape(ops, -x0), c.sbr, x(606) - x0, p.v(26, 20, 18, 16)


def _Schwa(p):
    """Ə (2026-12-17): handuc._Schwa at the face's weights; its width follows the O's, its turned terminal the C's."""
    from uc import C
    c = C(p)
    ko, kc = _ratio(p, 606, 640, 586, 620), _ratio(p, 556, 590, 538, 572)
    x0 = 44
    x = lambda v: x0 + (v - x0) * kc
    t = c.tt / 57
    bt = 57 * t
    eo, ei = (x(606), 158), (x(606) - (606 - 568) * t, 158 + 20 * t)
    with weight(p, c):
        ops = H._Schwa(x0, x0 + 575 * ko, 98 * c.O / 100, 102 * c.O / 100, (350.5 - bt / 2, 350.5 + bt / 2),
                       x(358), x(366), eo, ei, ib=-12 + 56 * t)
    return _shape(ops, -x0), c.sbr, 575 * ko, c.sbr


def _G(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 588, 628, 570, 608)
    o, x0 = 102 * c.O / 100, 42
    x = lambda v: x0 + (v - x0) * k
    t = c.tt / 57
    tip = 34 * _ratio(p, 52, 68, 48, 64)
    b = x(568)
    with weight(p, c):
        ops = H._G(x0, x(358), x(349), (x(522), 668), (x(548), x(564), 570), (x(358), 712 - 57 * t), x0 + o,
                   x(340), (b - c.S, b), (300, reach(c, 101), reach(c, 70)), 100, tip, ib=-12 + 62 * t)
    return _shape(ops, -x0), c.sbr, b - x0, p.v(26, 20, 16, 14)


def _S(p):
    k = _ratio(p, 458, 494, 442, 478)
    X = lambda v: 43 + (v - 43) * k
    gl = 88 * (p.v(86, 126, 84, 122) * p.hx / 86) - 88          # the left (upper) stroke's extra weight
    gr = 94 * (p.v(94, 136, 90, 130) * p.hx / 94) - 94          # the right (lower) one's
    from uc import C
    t = C(p).tt / 57
    tw = 48 * _ratio(p, 48, 58, 44, 54)                          # the vertical cuts (2026-12-17), as heavy as the face
    dy = (gl + gr) / 2                                           # the spine thickened as much as the bowls
    ops = H._S(left=43, top=X(268), corner=(X(478), 676), face_bot=540, tipw=tw, i_top=(X(270), 712 - 62 * t),
               i_left=(X(131) + gl, 530), spine=((X(131) + gl, 400 + dy), (X(494), 345 + dy)), right=(X(494), 180),
               bot=X(266), corner2=(X(38), 20), face_top2=160, i_bot=(X(262), -12 + 63 * t),
               i_right=(X(400) - gr, 182), spine2=((X(400) - gr, 330 - dy), (43, 360 - dy)))
    return _shape(ops, -40 * k + 40 - 3), p.v(46, 38, 40, 34), X(494) - 40, p.v(46, 38, 36, 30)


def _U(p):
    from uc import C
    c = C(p)
    a1 = 101
    k = _ratio(p, 586, 638, 564, 612)
    x = lambda v: a1 + (v - a1) * k
    w2 = 65 * p.v(72, 92, 68, 88) * p.hx / 72
    b2 = x(649)
    t = c.tt / 57
    with weight(p, c):
        ops = H._U(a1, c.S, b2 - w2, w2, reach(c), ((231, -12 + 62 * t, x(380)), 232), (221, x(376), 225))
    return _shape(ops, -a1), p.v(66, 56, 62, 54), b2 - a1, p.v(58, 50, 52, 46)


def _D(p):
    from uc import C
    c = C(p)
    a = 117
    k = _ratio(p, 530, 540, 514, 524)
    right = a + 533 * k
    o = 96 * c.O / 100
    t = c.th / 64
    x = lambda v: a + (v - a) * k
    with weight(p, c):
        ops = H._D(a, c.S, reach(c), x(360), right, x(360), right - o, (53 * t, 54 * t))
    return _shape(ops, -a), c.sb, right - a, c.sbr


def _P(p):
    from uc import C
    c = C(p)
    a = 117
    k = _ratio(p, 484, 542, 468, 522)
    right = a + 484 * k
    o = 98 * (c.O - 6) / 94
    t = c.th / 64
    bot = 292 - (318 - p.v(318, 306, 318, 306))
    x = lambda v: a + (v - a) * k
    with weight(p, c):
        ops = H._P(a, reach(c), reach(c), x(372), right, bot, x(372), right - o, (54 * t, 58 * t))
    return _shape(ops, -a), c.sb, right - a, p.v(40, 30, 38, 30)


def _R(p):
    """The R of the weights (2026-12-16, owner: "redraw the R in Bold, Italic and Bold Italic"): the approved Regular R
    (handr.py) as a construction. Its bowl, the leg leaving the bowl's foot as a straight thick diagonal (the face's
    diagonal weight, c.hl), and the leg's foot: a flat slab with one bracket on the outside and a plain corner inside.
    The stem's serifs are the capitals' curved ones (tl, br, bl), as on P and B of the same face. Widths follow the
    released R of each face (bowl and foot ratios), weights the face's (stem, thin, round, diagonal, serif)."""
    from uc import C
    c = C(p)
    a, S = 117, c.S
    b = a + S
    kb = p.v(373, 380, 360, 366) / 373                  # bowl right of the stem: the released R's widths
    kf = (S + p.v(502, 508, 484, 490)) / 596           # foot
    xb = lambda v: b + (v - 211) * kb
    e = reach(c)
    er = e / EXT_R
    t = c.th / 64
    ybo = p.v(330, 320, 330, 320)                       # the bowl's outer bottom, where the leg leaves it
    cy = ybo + .486 * (700 - ybo)
    R = xb(585)
    flat = xb(340)
    o = 97 * (c.O - 6) / 94
    FR = a + 546 * kf                                    # the leg's foot, right end
    f = 1.0
    if p.mono:          # as the approved Mono R (handr._mono): stem and serifs in place, the rest narrowed to the cell;
        right = a - e + p.v(493, 518, 490, 514)          # bowl and leg drawn heavier first, so they keep their weight
        f = (right - b) / (FR - b)
        o, hl = o * f ** -.8, c.hl * f ** -.6
    else:
        hl = c.hl
    it, ib = 700 - 54 * t, ybo + 58 * t
    iR = R - o
    ift, ifb = xb(316), xb(320)
    slab = kit.serif_tip(c.T)[0] * 44 / 40
    xr_s = FR - 45 * er                                  # leg's right edge at the slab
    xl_t = xb(309)                                       # leg's left edge at the bowl
    xl_s = xr_s - hl                                     # hl: horizontal width of the leg at the foot
    # the bowl must turn down into the leg: where a heavy leg would leave the bowl's lower curve almost upright (Mono Bold),
    # the leg starts further left, under the counter
    xl_t = min(xl_t, R - .28 * (R - b) - hl * 115 / 106)
    xr_t = xl_t + hl * 115 / 106
    edge_r = lambda y: xr_s + (xr_t - xr_s) * (y - slab) / (ybo - slab)
    J = (edge_r(ybo + 2), ybo + 2)
    bs = (edge_r(slab + 25), slab + 25)                  # the bracket leaves the leg
    d = ((xr_t - xr_s), (ybo - slab))
    n = (d[0] ** 2 + d[1] ** 2) ** .5
    d = (d[0] / n, d[1] / n)
    be = (xr_s + 30 * er, slab)
    with weight(p, c):
        outer = ([('M', (a - e, 700)), ('L', (flat, 700)),
                  ('C', (flat + .612 * (R - flat), 700), (R, cy + .589 * (700 - cy)), (R, cy)),
                  ('C', (R, cy - .517 * (cy - J[1])), (J[0] + .611 * (R - J[0]), J[1] + .146 * (cy - J[1])), J),
                  ('L', bs), ('C', (bs[0] - d[0] * 15, bs[1] - d[1] * 15), (be[0] - 18 * er, slab), be),
                  ('L', (FR, slab)), ('L', (FR, 0)), ('L', (xl_s - 46 * er, 0)), ('L', (xl_s - 46 * er, slab)),
                  ('L', (xl_s, slab)), ('L', (xl_t, ybo)), ('L', (b, ybo))]
                 + H.br(b, e) + H.bl(a, e) + H.tl(a, e)[:-1])
        inner = [('M', (b, it)), ('L', (b, ib)), ('L', (ifb, ib)),
                 ('C', (ifb + .625 * (iR - ifb), ib), (iR, cy - .64 * (cy - ib)), (iR, cy)),
                 ('C', (iR, cy + .588 * (it - cy)), (ift + .634 * (iR - ift), it), (ift, it))]
    if f != 1.0:
        nx = lambda x: x if x <= b else b + (x - b) * f
        outer, inner = [[(op, *[(nx(x), y) for x, y in pts]) for op, *pts in c] for c in (outer, inner)]
        FR = nx(FR)
    return _shape([outer, inner], -a), c.sb, FR - a, p.v(18, 12, 16, 10)


EXT_R = 59.5                    # the Regular's serif reach (reach(c) at Regular weight)


def _B(p):
    from uc import C
    c = C(p)
    a = 117
    ku, kl = _ratio(p, 438, 502, 424, 484), _ratio(p, 475, 538, 460, 520)
    xu, xl = (lambda v: a + (v - a) * ku), (lambda v: a + (v - a) * kl)
    ou, ol = 90 * (c.O - 10) / 90, 96 * (c.O - 4) / 96
    f = (c.th - p.v(2, 6, 2, 6)) / 62
    up, lo = xu(555), xl(592)
    with weight(p, c):
        ops = H._B(a, reach(c), xu(353), (up, 521), (xl(484), 378), (lo, 202), xl(365),
                   (372 + 31 * f, 700 - 62 * f, xu(342), up - ou), (66 * f, 372 - 31 * f, xl(353), lo - ol))
    return _shape(ops, -a), c.sb, lo - a, p.v(48, 36, 44, 34)


def _V(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 612, 650, 592, 628)
    fl = _ratio(p, 40, 70, 38, 66)
    x0 = 330 - .395 * 712
    x = lambda v: x0 + (v - x0) * k
    m, f = x(339), 18 * fl
    with weight(p, c):
        ops = H._V((m - f / 2, m + f / 2), .395 * k, .395 * k, 98 * c.hl / 106, 66 * c.hr / 64, reach(c), reach(c, 28))
    right = m + f / 2 + .395 * k * 712
    return _shape(ops, -x0), p.v(34, 34, 38, 36), right - x0, p.v(34, 34, 12, 14)


def _X(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 576, 624, 558, 606)
    with weight(p, c):
        ops = H._X((322 * k, 360), .65 * k, 103 * c.hl / 106, -.65 * k, 68 * c.hr / 64, reach(c), reach(c, 28))
    x0 = 322 * k - .65 * k * 340 - 103 * c.hl / 106 / 2
    right = 322 * k + .65 * k * 360 + 103 * c.hl / 106 / 2
    return _shape(ops, -x0), p.v(34, 30, 26, 24), right - x0, p.v(32, 28, 20, 18)


def _Y(p):
    from uc import C
    c = C(p)
    k = _ratio(p, 570, 622, 552, 602)
    cx = 325 * k
    a = cx - c.S / 2
    with weight(p, c):
        ops = H._Y(a, 330, .646 * k, 102 * c.hl / 106, .62 * k, 70 * c.hr / 64, reach(c), reach(c, 28), reach(c))
    x0 = a - .646 * k * 370
    right = a + c.S + .62 * k * 370
    return _shape(ops, -x0), p.v(30, 26, 40, 36), right - x0, p.v(30, 26, 8, 8)


def _J(p):
    from uc import C
    c = C(p)
    if p.mono:
        a, el, er, ys, bot, ball, r, floor, yi = 353, 170, 63, 200, 263, (100, 107), 52, (245, 46), 200
    else:
        a, el, er, ys, bot, ball, r, floor, yi = 235, 84, 59, 200, 150, (31, 107), 52, (140, 46), 200
    rr = r * p.ball / 51
    t = c.tt / 57
    with weight(p, c):
        ops = H._J(a, reach(c, el), reach(c, er), ys, bot, ball, rr, (floor[0], -12 + 58 * t), yi)
    return _shape(ops, -a), a - (ball[0] - rr) + 8, c.S, p.v(94, 80, 88, 76)


def narrow_IJ(p, side=22):
    """The IJ of the 573 cell (2026-12-17, the open item "IJ's narrow J"): the hand I and J both narrow. The I with
    a lighter stem and shorter serifs; the J with the same stem, the hand J's curved top serif reaching left, and its
    ball and hook (handuc._J) brought in to the room left between the I's foot serif and the J's stem. Returns the
    shape in the cell's coordinates, with the ink from `side` to 573 - `side`."""
    from uc import C
    c = C(p)
    S = c.S * p.v(.80, .74, .80, .74)
    e = reach(c) * p.v(.75, .66, .75, .66)
    r = 52 * p.ball / 51 * .86
    gap = p.v(24, 20, 24, 20)
    ai = side + e                                         # the I's stem
    cx = ai + S + e + gap + r                             # the ball clears the I's foot serif
    a = 573 - side - e - S                                # the J's stem, its right serif at the cell's side
    span = a - cx
    t = c.tt / 57
    with weight(p, c):
        H.S, H.REACH = S, min(H.REACH, e)
        i = H._I(ai, e)
        j = H._J(a, 2.1 * e, e, 200, a - .46 * span, (cx, 107), r, (a - .55 * span, -12 + 58 * t), 200)
    s = _shape(i, 0)
    s.add(_shape(j, 0))
    return s, side, a + S, side + e


def _Gamma(p):
    """Γ: the F's stem, serifs and top arm with its beak, no middle bar."""
    from uc import C
    c = C(p)
    a = 117
    kt = _ratio(p, 438, 486, 422, 466)
    top, tp = a + 454 * kt, 700 - 159 * _ratio(p, 158, 172, 154, 166)
    with weight(p, c):
        e, b = reach(c), a + H.S
        ops = ([('M', (a - e, H.CAP)), ('L', (top, H.CAP)), ('L', (top, tp)),
                H.beak_back((top, tp), (top - 62, H.CAP - H.ARM)), ('L', (b, H.CAP - H.ARM))]
               + H.br(b, e) + H.bl(a, e) + H.tl(a, e)[:-1])
    return _shape(ops, -a), c.sb, 454 * kt, p.v(30, 22, 24, 18)


def _Pi(p):
    """Π: the H's stems and serifs joined by a top bar (the arm's weight); serifs outside only at the top."""
    from uc import C
    c = C(p)
    a1 = 117
    k = _ratio(p, 558, 648, 540, 624)
    b2 = a1 + (579 + 94 - a1) * k
    with weight(p, c):
        e = reach(c)
        a2, b1 = b2 - H.S, a1 + H.S
        ops = ([('M', (a1 - e, H.CAP))] + H.tr(b2, e) + H.br(b2, e) + H.bl(a2, e)
               + [('L', (a2, H.CAP - H.ARM)), ('L', (b1, H.CAP - H.ARM))] + H.br(b1, e) + H.bl(a1, e) + H.tl(a1, e)[:-1])
    return _shape(ops, -a1), c.sb, b2 - a1, c.sb


def _Theta(p):
    """Θ: the O with a bar of the arm's weight across the middle of its counter, clear of the sides."""
    from uc import C
    c = C(p)
    s, lsb, w, rsb = _O(p)
    o = 102 * c.O / 100
    gap = p.v(52, 46, 50, 44)
    s.add(kit.rect(o + gap, 350 - c.th / 2, w - o - gap, 350 + c.th / 2))
    return s, lsb, w, rsb


def _Xi(p):
    """Ξ: the T's top bar with a beak at each end, the same turned over at the foot, and a shorter middle bar
    ending in the E's spurs."""
    from uc import C
    c = C(p)
    k = _ratio(p, 466, 520, 450, 502)
    l, r = 40, 40 + 498 * k
    with weight(p, c):
        arm, run, pt = H.ARM, 62, 700 - 150 * _ratio(p, 160, 168, 154, 162)
        top = [('M', (l, H.CAP)), ('L', (r, H.CAP)), ('L', (r, pt)), H.beak_back((r, pt), (r - run, H.CAP - arm)),
               ('L', (l + run, H.CAP - arm)), H.beak((l + run, H.CAP - arm), (l, pt))]
        cx, lo, hi = (l + r) / 2, 350 - arm / 2, 350 + arm / 2
        half = [('M', (cx, lo)), ('L', (cx, hi))] + H.spur(r - 58 * k, lo, hi) + [('L', (cx, lo))]
    flip = lambda ops: [(op, *[(x, H.CAP - y) for x, y in pts]) for op, *pts in ops]
    mirror = lambda ops: [(op, *[(2 * cx - x, y) for x, y in pts]) for op, *pts in ops]
    s = Shape(contour(top, -l), contour(flip(top), -l), contour(half, -l), contour(mirror(half), -l))
    return s, p.v(40, 34, 36, 30), r - l, p.v(40, 34, 36, 30)


def _Lambda(p):
    """Λ: the V turned over (apex on top, curved serifs at the feet; light left, heavy right as the A)."""
    s, lsb, w, rsb = _V(p)
    return s.mapped(lambda x, y: w - x, lambda x, y: H.CAP - y), rsb, w, lsb


def _Delta(p):
    """Δ: the Λ's strokes closed by a base bar of the arm's weight; no serifs."""
    from uc import C
    c = C(p)
    k = _ratio(p, 612, 650, 592, 628)
    f = 18 * _ratio(p, 40, 70, 38, 66)
    sl = .395 * k
    w = f + 2 * sl * 712
    hl, hr = 98 * c.hl / 106, 66 * c.hr / 64
    m, top = w / 2, 712
    L = lambda y: m - f / 2 - sl * (top - y)
    R = lambda y: m + f / 2 + sl * (top - y)
    base = c.th + 4
    # inner edges: the light stroke on the left, the heavy one on the right
    Li = lambda y: L(y) + hr
    Ri = lambda y: R(y) - hl
    lo, hi = base, top
    for _ in range(60):
        mid = (lo + hi) / 2
        if Li(mid) < Ri(mid): lo = mid
        else: hi = mid
    s = Shape([(L(top), top), (R(top), top), (R(0), 0), (L(0), 0)])
    s.cut([(Li(lo), lo), (Ri(base), base), (Li(base), base)])
    return s, p.v(30, 26, 28, 24), w, p.v(30, 26, 28, 24)


def _Sigma(p):
    """Σ: the Ξ's top bar with its beak (square at the left, where the diagonal joins), the same turned over at the
    foot; a heavy diagonal from the top left to a point right of the middle, a light one back to the foot."""
    from uc import C
    c = C(p)
    k = _ratio(p, 466, 520, 450, 502)
    l, r = 40, 40 + 500 * k
    hl, hr = 98 * c.hl / 106, 66 * c.hr / 64
    with weight(p, c):
        arm, run, pt = H.ARM, 62, 700 - 150 * _ratio(p, 160, 168, 154, 162)
        top = [('M', (l, H.CAP)), ('L', (r, H.CAP)), ('L', (r, pt)), H.beak_back((r, pt), (r - run, H.CAP - arm)),
               ('L', (l, H.CAP - arm))]
    px, py = l + .60 * (r - l), 350
    ul = lambda y: l + (px - hl - l) * (H.CAP - y) / (H.CAP - py)      # heavy stroke, left edge
    ll = lambda y: l + (px - hr - l) * y / py                          # light stroke, left edge
    lo, hi = 0, py
    for _ in range(60):
        mid = (lo + hi) / 2
        if ul(mid) > ll(mid): lo = mid
        else: hi = mid
    body = [(l, H.CAP), (l + hl, H.CAP), (px, py), (l + hr, 0), (l, 0), (ll(lo), lo)]
    bar = Shape(contour(top, -l))
    s = Shape(contour(top, -l), [(x - l, y) for x, y in body])
    s.add(*bar.mapped(lambda x, y: x, lambda x, y: H.CAP - y).contours())
    return s, p.v(36, 30, 32, 28), r - l, p.v(40, 34, 36, 30)


def _Omega(p):
    """Ω: the O raised and opened at the foot; its ends run down into short legs on feet of the arm's weight."""
    from uc import C
    c = C(p)
    s, lsb, w, rsb = _O(p)
    b = 150
    sy = (712 - b) / 724
    s = s.mapped(lambda x, y: x, lambda x, y: 712 - (712 - y) * sy)
    cx, g = w / 2, .15 * w
    s.cut(kit.rect(cx - g, -20, cx + g, 340))
    leg = 66 * c.hr / 64 + 10
    fa = c.th
    t = 56 * c.tt / 57
    for d in (-1, 1):
        x0 = cx + d * g
        x1 = x0 + d * leg
        s.add(kit.rect(min(x0, x1), fa - 2, max(x0, x1), b + t + 20))
        out = x1 + d * .16 * w
        s.add(kit.rect(min(out, x0), 0, max(out, x0), fa))
    s.keep(kit.rect(-200, -1, w + 200, 760))
    return s, lsb, w, rsb


def _Psi(p):
    """Ψ: the I's stem and serifs through a cup made from the U (its stems and serifs kept, the bowl raised)."""
    from uc import C
    c = C(p)
    a1 = 101
    # wider than the U, so the stem's head serif stays clear of the arms' inner serifs (the weight's stem grows)
    k = _ratio(p, 586, 638, 564, 612) * 1.10 + (c.S - 94) * 1.9 / 586
    x = lambda v: a1 + (v - a1) * k
    w2 = 65 * p.v(72, 92, 68, 88) * p.hx / 72
    w1 = w2 + (c.S - 94) * .4 + 8
    b2 = x(649)
    t = c.tt / 57
    with weight(p, c):
        ops = H._U(a1, w1, b2 - w2, w2, reach(c), ((231, -12 + 62 * t, x(380)), 232), (221, x(376), 225))
    cup = _shape(ops, -a1)
    lift, keep_y = 236, 520
    fy = lambda x, y: y if y >= keep_y else keep_y - (keep_y - y) * (keep_y - lift) / (keep_y + 12)
    cup = cup.mapped(lambda x, y: x, fy)
    W = b2 - a1
    with weight(p, c):
        stem = _shape(H._I(117, reach(c)), -117)
    sx = (w1 + W - w2 - c.S) / 2     # centred between the arms (the left arm is the heavier), so the counters match
    stem = stem.mapped(lambda x, y: x + sx, lambda x, y: y)
    if p.mono:                       # condensed into the cell: the head serif would run into the arms' serifs
        stem.keep(kit.rect(-200, -50, W + 200, 560))
        stem.add(kit.rect(sx, 540, sx + c.S, 700))
    cup.add(*stem.contours())
    return cup, p.v(46, 38, 42, 36), W, p.v(46, 38, 42, 36)


def _barred(p, fn, y, over):
    """A capital crossed by a bar of the arm's weight at height y, reaching `over` past its ink on each side."""
    from uc import C
    c = C(p)
    s, lsb, w, rsb = fn(p)
    x0, _, x1, _ = s.p.bounds
    s.add(kit.rect(x0 - over, y - c.th / 2, x1 + over, y + c.th / 2))
    return s.mapped(lambda x, yy: x + over, lambda x, yy: yy), lsb, w + 2 * over, rsb


def _Ibar(p):
    """Ɨ: the I crossed at the H's bar height, the bar as long as the serifs."""
    return _barred(p, _I, 350, 6)


def _Ubar(p):
    """Ʉ: the U crossed below the middle, past both stems."""
    return _barred(p, _U, 300, 34)


CAPS = {'Ɨ': _Ibar, 'Ʉ': _Ubar, 'Λ': _Lambda, 'Δ': _Delta, 'Σ': _Sigma, 'Ω': _Omega, 'Ψ': _Psi, 'Γ': _Gamma, 'Π': _Pi, 'Θ': _Theta, 'Ξ': _Xi, 'M': _M, 'N': _N, 'W': _W, 'K': _K, 'H': _H, 'I': _I, 'L': _L, 'E': _E, 'F': _F, 'T': _T, 'Z': _Z,
        'O': _O, 'Q': _Q, 'C': _C, 'G': _G, 'S': _S, 'U': _U, 'D': _D, 'P': _P, 'R': _R, 'B': _B, 'V': _V, 'X': _X,
        'Y': _Y, 'J': _J, 'Ə': _Schwa}


def install(uc_table):
    """Wrap each drawing in uc's signature (glyph functions take p and return shape, lsb, ref, rsb)."""
    uc_table.update(CAPS)
