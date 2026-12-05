"""Ampersand and J, drawn as authored cubics for every face, Regulars included (pilot of 2026-12-05).

Ampersand: two strokes on a figure-eight skeleton, each continuous through the crossings.
  A  the heavy stroke: out of the top of the upper loop, down its left side and straight on as the
     diagonal to a serifed foot.
  B  the light stroke: from the same top, down the right side of the loop, across A at the waist,
     swelling into the lower bowl, round the bottom and up across A again into a serifed arm.
J: one contour from the stem through the hook into the ball; the serif is the only added piece.
"""
import math

from kit import P, Shape, cap_serif, drop, dserif, ln, meet, on

SLOPE = .66                       # the heavy diagonal: units of x per unit of y
DA = (.551, -.835)                # its direction, downward
DW = (-.777, -.629)               # the light stroke through the waist, downward
DR = (.75, .66)                   # the light stroke rising out of the bowl


def ampersand(p):
    hx = p.hx
    hd = p.v(112, 164, 108, 156) * hx             # heavy diagonal, measured level
    ll = p.v(80, 116, 76, 110) * hx               # upper loop, left side
    lr = p.v(52, 70, 48, 66) * hx                 # upper loop, right side
    top = p.v(48, 62, 45, 58)
    bl = p.v(94, 144, 90, 136) * hx               # lower bowl, left side
    bb = p.v(60, 74, 55, 70)                      # lower bowl, bottom
    w = p.v(48, 62, 44, 58) * (1 + hx) / 2        # light stroke at the waist
    arm = p.v(54, 74, 50, 70) * hx
    x0 = p.v(30, 18, 30, 20)                      # left of the lower bowl
    xl1 = p.v(108, 94, 108, 96)                   # upper loop, outer left and right
    xr1 = p.v(398, 416, 398, 414)
    ar = p.v(528, 550, 528, 548)                  # right edge of the arm
    xi = p.v(240, 254, 240, 252)                  # lowest point of the lower counter
    if p.mono and p.bold:                         # the cell: a little relief keeps both counters open
        hd, ll, bl, w = hd * .92, ll * .90, bl * .92, w * .94
    foot0 = 430 - .6 * (hd - 112)
    H = 712
    tx = (xl1 + xr1) / 2                          # top of the upper loop, outside and inside
    ti = (xl1 + ll + xr1 - lr) / 2 + 3

    def xl(y):
        return foot0 - SLOPE * y

    def xr(y):
        return xl(y) + hd

    a = [(tx + 1, H),
         (tx - .57 * (tx - xl1), H, xl1, 570 + .57 * 142, xl1, 570),
         meet((xl1, 570), (0, -1), (xl(372), 372), DA),
         (xl(2), 2), (xr(2), 2), (xr(400), 400),
         meet((xr(400), 400), (-DA[0], -DA[1]), (xl1 + ll, 598), (0, 1)),
         (xl1 + ll, 598 + .57 * (H - top - 598), ti - .57 * (ti - xl1 - ll), H - top, ti + 1, H - top)]

    m2 = (xr(432), 432)                           # both crotches fall on the straight of the diagonal
    m1 = (m2[0] + w * .629 + DW[0] * 12, m2[1] - w * .777 + DW[1] * 12)    # the waist turns inside A
    yb = -12 + bb
    r4 = (410, 76)                                # under the rising stroke
    r4i = (r4[0] - .66 * arm, r4[1] + .75 * arm)  # over it
    xi = min(xi, r4i[0] - (r4i[1] - yb) * DR[0] / DR[1] - 56)     # a round floor, never a point
    xb = xi - 12
    ix = x0 + bl
    xo = xr1 - lr
    yr = 576                                      # right extreme of the upper loop
    yq = p.v(164, 180, 164, 180)                  # left extreme of the lower counter
    yv = 420 - p.T - p.k - 10                     # the arm is upright below its serif's bracket
    b = [(tx, H),
         (tx + .57 * (xr1 - tx), H, xr1, yr + .57 * (H - yr), xr1, yr),
         (xr1, yr - 66, m1[0] - DW[0] * .46 * (xr1 - m1[0]), m1[1] - DW[1] * .46 * (xr1 - m1[0]), *m1),
         meet(m1, DW, (ix, yq), (0, -1), q=.66),
         (ix, yq - .56 * (yq - yb), xi - .56 * (xi - ix), yb, xi, yb),
         meet((xi, yb), (1, 0), r4i, DR),
         meet(r4i, DR, (ar - arm, yv), (.1, 1), q=.62),
         (ar - arm, 402), (ar, 402), (ar, yv),
         meet((ar, yv), (-.1, -1), r4, (-DR[0], -DR[1]), q=.62),
         meet(r4, (-DR[0], -DR[1]), (xb, -12), (-1, 0)),
         (xb - .57 * (xb - x0), -12, x0, -12 + .43 * 170, x0, 158),
         (x0, 158 + .49 * (m2[0] - x0), m2[0] + DW[0] * .47 * (m2[0] - x0), m2[1] + DW[1] * .47 * (m2[0] - x0), *m2),
         (m2[0] - DW[0] * .5 * (xo - m2[0]), m2[1] - DW[1] * .5 * (xo - m2[0]), xo, yr - 52, xo, yr),
         (xo, yr + .57 * (H - top - yr), ti + .57 * (xo - ti), H - top, ti, H - top)]

    s = Shape(a)
    s.add(b)
    frr = p.v(48, 44, 48, 44) * p.rx
    s.add(dserif(ln((foot0, 0), (xl(400), 400)), ln((foot0 + hd, 0), (xr(400), 400)), 0, frr, y=0, up=True,
                 T=p.T, k=14))
    s.add(cap_serif(p, ar - arm, ar, 52, p.v(56, 50, 56, 50), y=420, T=p.T, k=p.k))
    right = max(ar + p.v(56, 50, 56, 50) * p.rx, foot0 + hd + frr)
    s = s.mapped(lambda x, y: x - x0, lambda x, y: y)
    return s, p.v(30, 25, 28, 22), right - x0, p.v(8, 7, 10, 7)


def jay(p, S, tl, tr, bx, k=None, T=None, xo=None, xi=None, start=220):
    """The J with its stem on x = 0..S and the ball centred at x = bx. Returns the shape."""
    r = p.v(52, 66, 49, 62)
    sx = p.bsx
    by = -12 + p.v(119, 140, 114, 132)
    tb = p.v(58, 70, 54, 66)                      # bottom of the hook
    if xo is None:
        xo = bx + p.v(112, 130, 108, 124) + p.ext * .35    # lowest point, outer edge
    # lowest point of the counter: about midway between ball and stem (the cell face reaches further)
    inner = bx + p.v(112, 128, 110, 122) + p.ext * .35 if p.mono else bx * .48
    xi = inner if xi is None else xi
    ys = p.v(204, 222, 204, 218)                  # where the stem begins to turn
    yi = -12 + tb
    end = -36
    p0 = on(bx, by, r, start, sx)
    pe = on(bx, by, r, end, sx)
    xi = max(xi, pe[0] + 44)                      # a condensed hook keeps a floor, never a notch
    span = xi - pe[0]                             # floor of the hook, from the ball to its lowest point
    c = [(0, 698), (S, 698), (S, ys),
         (S, ys * .36, xo + (S - xo) * .56, -12, xo, -12),
         meet((xo, -12), (-1, 0), p0, (math.sin(math.radians(start)) * sx, -math.cos(math.radians(start))), q=.62),
         *drop(bx, by, r, start, -(start - end) / 90, sx=sx),
         (pe[0] + .78 * .36 * span, pe[1] - .62 * .36 * span, xi - .46 * span, yi, xi, yi),
         (xi - .57 * xi, yi, 0, yi + .43 * (ys - yi), 0, ys)]
    s = Shape(c)
    s.add(cap_serif(p, 0, S, tl, tr, T=p.T if T is None else T, k=p.k if k is None else k))
    return s


def narrow_jay(p, S, tl, tr, reach):
    """A J made narrow for a shared cell (IJ): the ball's outer edge `reach` left of the stem. Its own
    drawing, so that nothing is squeezed: the ball stays round and the hook keeps a round floor."""
    q = P(p.style)
    q.bsx = .9
    rx = q.v(52, 66, 49, 62) * q.bsx
    bx = rx - reach
    xi = (bx + .81 * rx) * .47
    return jay(q, S, tl, tr, bx, xo=xi - 4, xi=xi, start=196)     # a round U under the ball


def narrow_ij(p):
    """The IJ of the 573 cell: both letters narrow, stems about three quarters of the capital stem."""
    S = p.v(72, 110, 70, 106)
    r = p.v(62, 44, 60, 42)                       # serif reach of the I
    tl, tr = p.v(74, 46, 72, 44), p.v(34, 28, 34, 28)
    reach = p.v(178, 186, 176, 184)
    T, k = p.v(44, 56, 44, 56), p.v(20, 26, 20, 24)
    x0 = r
    s = Shape([(x0, 2), (x0 + S, 2), (x0 + S, 698), (x0, 698)])
    s.add(cap_serif(p, x0, x0 + S, r / p.rx, r / p.rx, T=T, k=k))
    s.add(dserif(lambda y: x0, lambda y: x0 + S, r, r, y=0, up=True, T=T, k=k))
    jx = x0 + S + r + p.v(22, 18, 22, 18) + reach       # left side of the J stem
    s.add(narrow_jay(p, S, tl, tr, reach).mapped(lambda x, y: x + jx, lambda x, y: y))
    return s, p.v(20, 16, 20, 16), jx + S, tr + p.v(20, 16, 20, 16)
