"""Capitals, drawn upright with the left stem edge (or round extreme) at x = 0."""
from amp import jay
from kit import (tf, K, Shape, ball, cap_serif, drop, dserif, foot, ln, meet, move, on, oval, poly, rect, turn)

UC = {}
H = 700


def glyph(ch):
    def deco(fn):
        UC[ch] = fn
        return fn
    return deco


class C:
    """Capital measures of a face."""

    def __init__(self, p):
        self.S = p.SC
        self.T = p.v(44, 56, 44, 56)
        self.k = p.v(20, 28, 20, 26)
        self.r = p.v(58, 50, 54, 48)          # serif reach
        self.th = p.v(64, 76, 56, 70)         # arm / bar thickness
        self.hl = p.v(106, 166, 102, 158)     # horizontal width of a thick diagonal
        self.hr = p.v(64, 84, 64, 82)         # of a thin diagonal
        self.thin = p.v(72, 92, 68, 88)       # thin verticals (N M U)
        self.hl, self.hr, self.thin = self.hl * p.hx, self.hr * p.hx, self.thin * p.hx
        self.r *= p.rx
        self.O = p.OC
        self.tt = p.v(57, 66, 50, 62)         # thin of capital rounds
        self.sb = p.v(104, 88, 98, 86)         # sidebearing from a stem edge
        self.sbr = p.v(56, 44, 56, 46)        # from a round
        self.sbd = p.v(14, 10, 14, 10)        # from a diagonal


def stem(p, c, s, x0, w=None, top=True, bot=True, tl=None, tr=None, bl=None, br=None):
    """Capital stem with bracketed serifs; reaches default to the face's serif reach, 0 = flush."""
    w = c.S if w is None else w
    s.add(rect(x0, 2, x0 + w, 698))
    r = c.r
    if top:
        s.add(cap_serif(p, x0, x0 + w, r if tl is None else tl, r if tr is None else tr, T=c.T, k=c.k, curve=True))
    if bot:
        s.add(foot(p, x0, x0 + w, r if bl is None else bl, r if br is None else br, T=c.T, k=c.k, curve=True))
    return s


def _beak(e, y0, y_arm, d, tip, base):
    """Beak serif at the right end of an arm: an upright outer face from the baseline of the arm (y0)
    to the tip at y = d, a level tip of width `tip`, and a hollow bracket that starts steeply there and
    runs tangentially into the arm face y_arm."""
    h = y_arm - d
    return [(e - tip - base, y0), (e, y0), (e, d), (e - tip, d),
            (e - tip - base * .10, d + h * .54, e - tip - base * .48, y_arm, e - tip - base, y_arm)]


def beak_down(c, e, y_arm, drop_=None, tip=None, base=None):
    """Hanging serif at the right end of a top arm whose underside is y_arm."""
    tip = c.th * .54 if tip is None else tip
    base = c.th * .62 + 12 if base is None else base
    d = y_arm - 98 if drop_ is None else drop_
    return _beak(e, 700, y_arm, d, tip, base)


def beak_up(c, e, y_arm, rise=None, tip=None, base=None):
    tip = c.th * .54 if tip is None else tip
    base = c.th * .62 + 14 if base is None else base
    d = y_arm + 106 if rise is None else rise
    return _beak(e, 0, y_arm, d, tip, base)


def mid_spur(mid, my, th, rise):
    """The upright spur at the end of a middle arm, joined to the arm by the same hollow bracket as the beaks."""
    a, b = my - th / 2, my + th / 2
    return [(mid - 32, b), (mid - 14, b, mid, b + rise * .34, mid, b + rise), (mid + 20, b + rise),
            (mid + 20, a - rise), (mid, a - rise), (mid, a - rise * .34, mid - 14, a, mid - 32, a)]


def tbar(x0, x1, y0, y1):
    return rect(x0, y0, x1, y1)


@glyph('H')
def H_(p):
    c = C(p)
    S = c.S
    cc = p.v(370, 344, 356, 332)
    x1 = S + cc
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 6)
    stem(p, c, s, x1, tl=c.r - 6, bl=c.r - 6)
    s.add(rect(S - 2, 346 - (c.th - 64) / 2, x1 + 2, 412 + (c.th - 64) / 2))
    return s, c.sb, x1 + S, c.sb


@glyph('I')
def I_(p):
    c = C(p)
    s = stem(p, c, Shape(), 0)
    return s, c.sb, c.S, c.sb


@glyph('E')
def E_(p):
    c = C(p)
    S, th = c.S, c.th
    top, mid, bot = S + p.v(344, 336, 330, 322), S + p.v(250, 240, 240, 232), S + p.v(366, 362, 350, 346)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=0)
    s.add(rect(S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, 700 - p.v(158, 172, 154, 166)))
    my = 372
    s.add(rect(S - 2, my - th / 2, mid, my + th / 2),
          mid_spur(mid, my, th, 38))
    bth = th + 6
    s.add(rect(S - 2, 0, bot - 20, bth), beak_up(c, bot, bth, p.v(174, 188, 170, 182)))
    return s, c.sb, bot, p.v(48, 38, 44, 36)


@glyph('F')
def F_(p):
    c = C(p)
    S, th = c.S, c.th
    top, mid = S + p.v(344, 334, 330, 320), S + p.v(262, 252, 250, 244)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=c.r + 6)
    s.add(rect(S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, 700 - p.v(158, 172, 154, 166)))
    my = 344
    s.add(rect(S - 2, my - th / 2, mid, my + th / 2),
          mid_spur(mid, my, th, 40))
    return s, c.sb, top, p.v(30, 22, 24, 18)


@glyph('L')
def L_(p):
    c = C(p)
    S = c.S
    bot = S + p.v(376, 366, 360, 350)
    s = Shape()
    stem(p, c, s, 0, bot=True, br=0)
    bth = c.th + 6
    s.add(rect(S - 2, 0, bot - 20, bth), beak_up(c, bot, bth, p.v(190, 206, 184, 200)))
    return s, c.sb, bot, p.v(30, 24, 28, 22)


def t_width(p):
    return p.v(530, 566, 508, 544)


def t_head(p, c, W):
    """(bar thickness, right beak) of the T and the letters built on it."""
    th = c.th + p.v(2, 4, 2, 4)
    # beaks as sturdy as the approved released Bold T: a broad level tip and a curved bracket
    return th, _beak(W, 700, 700 - th, 700 - p.v(160, 168, 154, 162), p.v(34, 50, 30, 46), p.v(60, 68, 56, 64))


def t_foot(p, c, x0):
    return foot(p, x0, x0 + c.S, p.v(70, 58, 66, 56), p.v(70, 58, 66, 56), T=c.T, k=c.k, curve=True)


@glyph('T')
def T_(p):
    c = C(p)
    S = c.S
    W = t_width(p)
    th, right = t_head(p, c, W)
    x0 = (W - S) / 2
    s = Shape(rect(x0, 2, x0 + S, 699))
    s.add(t_foot(p, c, x0))
    s.add(rect(26, 700 - th, W - 26, 700))
    s.add(right, tf(right, lambda x, y: W - x, lambda x, y: y))
    return s, p.v(14, 14, 18, 16), W, p.v(14, 14, 10, 10)


def _lobe(c, x0, right, yb, yt, thick, tb_, tt_, a=None, ym=None):
    """(outer, inner) of a capital bowl springing from x0."""
    ym = (yb + yt) / 2 if ym is None else ym
    a = x0 + (right - x0) * .34 if a is None else a
    w = right - a
    outer = [(x0 - 4, yt), (a, yt),
             (a + w * .62, yt, right, ym + (yt - ym) * .58, right, ym),
             (right, ym - (ym - yb) * .58, a + w * .62, yb, a, yb),
             (x0 - 4, yb)]
    ir = right - thick
    ia = a - thick * .12
    iw = ir - ia
    it, ib = yt - tt_, yb + tb_
    inner = [(x0, it), (ia, it),
             (ia + iw * .66, it, ir, ym + (it - ym) * .60, ir, ym),
             (ir, ym - (ym - ib) * .60, ia + iw * .66, ib, ia, ib),
             (x0, ib)]
    return outer, inner


@glyph('D')
def D_(p):
    c = C(p)
    S = c.S
    right = S + p.v(436, 446, 420, 430)
    outer, inner = _lobe(c, S, right, 0, 700, c.O, c.th - 2, c.th - 4, a=S + 130)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=0)
    s.add(outer)
    s.cut(inner)
    return s, c.sb, right, c.sbr


@glyph('P')
def P_(p):
    c = C(p)
    S = c.S
    right = S + p.v(390, 390, 376, 376)
    outer, inner = _lobe(c, S, right, p.v(318, 306, 318, 306), 700, c.O - 6, c.th - 4, c.th - 4, a=S + 148)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=c.r + 4)
    s.add(outer)
    s.cut(inner)
    return s, c.sb, right, p.v(40, 30, 38, 30)


@glyph('R')
def R_(p):
    c = C(p)
    S = c.S
    right = S + p.v(373, 380, 360, 366)
    yb = p.v(326, 316, 326, 316)
    outer, inner = _lobe(c, S, right, yb, 700, c.O - 6, c.th - 8, c.th - 6, a=S + 140)
    foot_r = S + p.v(502, 508, 484, 490)
    hl = c.hl + p.v(4, 4, 4, 4)
    top_l = S + p.v(92, 52, 90, 50)
    leg = poly((top_l, yb + 6), (top_l + hl * 1.0, yb + 26), (foot_r - 8, 0), (foot_r - 8 - hl, 0))
    s = Shape()
    stem(p, c, s, 0, tr=0)
    s.add(outer)
    s.cut(inner)
    s.add(leg)
    _end(p, c, s, ln((top_l, yb + 6), (foot_r - 8 - hl, 0)), ln((top_l + hl, yb + 26), (foot_r - 8, 0)), 22, 24, top=False)
    return s, c.sb, foot_r, p.v(18, 12, 16, 10)


@glyph('B')
def B_(p):
    c = C(p)
    S = c.S
    ur = S + p.v(344, 350, 332, 338)
    lr = S + p.v(381, 386, 368, 374)
    waist = 372
    th = c.th - p.v(2, 6, 2, 6)
    o1, i1 = _lobe(c, S, ur, waist - th / 2, 700, c.O - p.v(10, 10, 10, 10), th, th, a=S + 142)
    o2, i2 = _lobe(c, S, lr, 0, waist + th / 2, c.O - p.v(4, 4, 4, 4), th + 4, th, a=S + 154)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=0)
    s.add(o1, o2)
    s.cut(i1, i2)
    return s, c.sb, lr, p.v(48, 36, 44, 34)


def _O(p, c, w):
    O = c.O
    outer = oval(0, -12, w, 712, tx=w * .505, bx=w * .505, ly=358, ry=342, k=.575)
    inner = oval(O, -12 + c.tt, w - O, 712 - c.tt, tx=w * .492, bx=w * .508, ly=350, ry=350, k=.585, ky=.615)
    return outer, inner


@glyph('O')
def O_(p):
    c = C(p)
    w = p.v(606, 640, 586, 620)
    outer, inner = _O(p, c, w)
    s = Shape(outer)
    s.cut(inner)
    return s, c.sbr, w, c.sbr


@glyph('Q')
def Q_(p):
    c = C(p)
    w = p.v(606, 640, 586, 620)
    outer, inner = _O(p, c, w)
    tail = [(w * .45, 26),
            (w * .58, 14, w * .65, -26, w * .75, -62),
            (w * .84, -96, w * .92, -116, w + 10, -128),
            (w - 2, -170),
            (w * .83, -164, w * .66, -134, w * .55, -86),
            (w * .50, -58, w * .45, -26, w * .39, 16)]
    if p.bold:
        tail = [(w * .45, 40),
                (w * .60, 26, w * .67, -18, w * .77, -50),
                (w * .85, -76, w * .93, -90, w + 16, -96),
                (w + 6, -168),
                (w * .81, -172, w * .62, -146, w * .52, -92),
                (w * .47, -62, w * .43, -24, w * .37, 20)]
    s = Shape(outer)
    s.cut(inner)
    s.add(tail)
    return s, c.sbr, w, p.v(56, 46, 40, 34)


def _arc_C(p, c, w, term_top, term_bot):
    """The open round of C and G."""
    O = c.O - 2
    it, ib = 712 - c.tt, -12 + c.tt
    bw = p.v(50, 66, 46, 62)                 # beak width
    return [(w - 6, term_top),
            (w - 6 - bw, term_top),
            (w - 10 - bw, it - 92, w * .76, it, w * .575, it),
            (w * .36, it, O, 540, O, 350),
            (O, 164, w * .36, ib, w * .575, ib),
            (w * .72, ib, w * .84, ib + 30, w * .93, term_bot + 44),
            (w, term_bot),
            (w * .89, 14, w * .74, -12, w * .565, -12),
            (w * .23, -12, 0, 140, 0, 348),
            (0, 560, w * .23, 712, w * .56, 712),
            (w * .74, 712, w * .85, 676, w * .90, 640),
            (w - 22, 700),
            (w - 6, 700)]


@glyph('C')
def C_(p):
    c = C(p)
    w = p.v(556, 590, 538, 572)
    s = Shape(_arc_C(p, c, w, p.v(500, 482, 500, 482), p.v(104, 116, 102, 114)))
    return s, c.sbr, w, p.v(26, 20, 18, 16)


@glyph('G')
def G_(p):
    c = C(p)
    w = p.v(588, 628, 570, 608)
    O = c.O - 2
    it, ib = 712 - c.tt, -12 + c.tt
    bw = p.v(52, 68, 48, 64)
    sx1 = w - p.v(70, 36, 68, 36)            # right edge of the spur stem
    sx0 = sx1 - c.S
    top = p.v(300, 306, 300, 306)
    body = [(w - 40, p.v(508, 492, 508, 492)),
            (w - 40 - bw, p.v(508, 492, 508, 492)),
            (w - 46 - bw, it - 90, w * .75, it, w * .565, it),
            (w * .36, it, O, 536, O, 348),
            (O, 162, w * .36, ib, w * .57, ib),
            (w * .66, ib, sx0 - 26, ib + 4, sx0, ib + 22),
            (sx0, top - 20), (sx1, top - 20),
            (sx1, 30),
            (w * .80, 2, w * .69, -12, w * .555, -12),
            (w * .23, -12, 0, 140, 0, 348),
            (0, 560, w * .23, 712, w * .56, 712),
            (w * .72, 712, w * .82, 678, w * .87, 644),
            (w - 56, 700),
            (w - 40, 700)]
    s = Shape(body)
    s.add(rect(sx0 - 70, top - c.th + p.v(18, 24, 18, 24), w, top))
    return s, c.sbr, w, p.v(26, 20, 16, 14)


@glyph('S')
def S_(p):
    c = C(p)
    W = p.v(458, 494, 442, 478)
    a = p.v(86, 126, 84, 122) * p.hx
    b = p.v(94, 136, 90, 130) * p.hx
    it, ib = 712 - c.tt - 2, -12 + c.tt + 2
    bw = p.v(48, 58, 44, 54)
    sp1 = p.v(418, 436, 416, 434)
    sp2 = p.v(318, 298, 320, 300)
    body = [(W - 8, 492),
            (W - 8 - bw, 492),
            (W - 14 - bw, 592, W * .70, it, W * .50, it),
            (W * .34, it, a + 4, 602, a + 4, 536),
            (a + 4, 478, W * .32, sp1 + 24, W * .52, sp1),
            (W * .78, sp1 - 40, W, 336, W, 190),
            (W, 66, W * .77, -12, W * .50, -12),
            (W * .34, -12, W * .22, 14, W * .16, 40),
            (22, 0), (4, 0),
            (4, 214),
            (4 + bw, 214),
            (10 + bw, 108, W * .30, ib, W * .49, ib),
            (W * .67, ib, W - b, 104, W - b, 184),
            (W - b, 252, W * .64, sp2 - 34, W * .45, sp2),
            (W * .19, sp2 + 50, 8, 398, 8, 520),
            (8, 636, W * .24, 712, W * .50, 712),
            (W * .67, 712, W * .78, 686, W * .84, 662),
            (W - 24, 700), (W - 8, 700)]
    return Shape(body), p.v(46, 38, 40, 34), W, p.v(46, 38, 36, 30)


@glyph('U')
def U_(p):
    c = C(p)
    S, t = c.S, c.thin
    W = S + t + p.v(420, 394, 404, 378)
    s = Shape()
    s.add(cap_serif(p, 0, S, c.r - 6, c.r - 10, T=c.T, k=c.k, curve=True))
    s.add(cap_serif(p, W - t, W, c.r - 12, c.r - 10, T=c.T, k=c.k, curve=True))
    body = [(0, 698), (S, 698), (S, 244),
            (S, 128, S + (W - t - S) * .22, -12 + c.th, S + (W - t - S) * .58, -12 + c.th),
            (W - t - 62, -12 + c.th, W - t, 128, W - t, 270),
            (W - t, 698), (W, 698), (W, 266),
            (W, 84, W * .76, -12, W * .50, -12),
            (W * .20, -12, 0, 76, 0, 256)]
    s.add(body)
    return s, p.v(66, 56, 62, 54), W, p.v(58, 50, 52, 46)


# ---------------------------------------------------------------- diagonals
def _vee(W, hl, hr, flat, mx=None, bot=-12):
    mx = W * .52 if mx is None else mx
    u = (W - hr - hl) / (W - flat)
    cy = 700 - u * (700 - bot)
    cx = hl + (mx - flat / 2) * u
    return poly((0, 700), (hl, 700), (cx, cy), (W - hr, 700), (W, 700), (mx + flat / 2, bot), (mx - flat / 2, bot))


def _end(p, c, s, xl, xr, left, right, top=True, curve=True):
    """Serif on a diagonal end, at the cap height or the baseline: the capitals' curved serif (kit.curved_dserif)."""
    left, right = left * p.rx, right * p.rx
    s.add(dserif(xl, xr, left, right, y=700 if top else 0, up=not top, T=c.T, k=p.v(16, 22, 15, 20), curve=curve))


def _arms(W, hl, hr, flat, mx=None, bot=-12):
    """The four edges of a _vee: outer and inner of the left arm, inner and outer of the right."""
    mx = W * .52 if mx is None else mx
    ol = ln((0, 700), (mx - flat / 2, bot))
    orr = ln((W, 700), (mx + flat / 2, bot))
    return ol, (lambda y: ol(y) + hl), (lambda y: orr(y) - hr), orr


@glyph('V')
def V_(p):
    c = C(p)
    W = p.v(612, 650, 592, 628)
    flat = p.v(40, 70, 38, 66)
    s = Shape(_vee(W, c.hl, c.hr, flat))
    a, b, d, e = _arms(W, c.hl, c.hr, flat)
    _end(p, c, s, a, b, 36, 32)
    _end(p, c, s, d, e, 34, 36)
    return s, p.v(34, 34, 38, 36), W, p.v(34, 34, 12, 14)


@glyph('W')
def W_(p):
    c = C(p)
    hl, hr = c.hl - p.v(4, 14, 4, 14), c.hr - p.v(2, 8, 2, 8)
    W1 = p.v(522, 580, 506, 562)
    off = W1 - hr                       # the two middle arms start at one point: a clean apex
    flat = p.v(32, 52, 30, 50)
    s = Shape(_vee(W1, hl, hr, flat), move(_vee(W1, hl, hr, flat), off))
    a, b, d, e = _arms(W1, hl, hr, flat)
    _end(p, c, s, a, b, 34, 30)
    _end(p, c, s, lambda y: d(y) + off, lambda y: e(y) + off, 34, 34)
    return s, p.v(32, 32, 40, 36), off + W1, p.v(32, 32, 12, 12)


@glyph('A')
def A_(p):
    """The bold A opens its upper counter: a wider apex, a lower and slightly lighter bar, and a thick
    diagonal that eases towards the apex, so the foot keeps the weight of V and X. The Mono bold A,
    narrowed into its cell, needs lighter diagonals again."""
    c = C(p)
    m = p.mono and p.bold
    W = p.v(584, 646, 566, 628)
    thin = c.hr * p.v(1, .92, 1, .92) * (.95 if m else 1)
    foot_w = c.hl * p.v(1, .98, 1, .98) * (.93 if m else 1)           # thick diagonal at the baseline
    top_w = c.hl * p.v(1, .89, 1, .90) * (.90 if m else 1)            # and at the apex
    flat = p.v(42, 80, 40, 76) * (1.18 if m else 1)
    mx = W * .485
    L, R = mx - flat / 2, W - mx - flat / 2
    t = (W - foot_w - thin) / (L + R - foot_w + top_w)
    s = Shape(poly((0, 0), (L, 706), (mx + flat / 2, 706), (W, 0), (W - foot_w, 0),
                   (thin + L * t, 706 * t), (thin, 0)))
    ol, orr = ln((0, 0), (L, 706)), ln((W, 0), (mx + flat / 2, 706))
    il = lambda y: ol(y) + thin
    ir = ln((W - foot_w, 0), (mx + flat / 2 - top_w, 706))
    by = p.v(204, 172, 204, 172) - (12 if m else 0)
    bt = c.th - p.v(0, 8, 0, 8)
    s.add(poly((il(by) - 6, by), (ir(by) + 6, by), (ir(by + bt - 4) + 6, by + bt - 4),
               (il(by + bt - 4) - 6, by + bt - 4)))
    _end(p, c, s, ol, il, 32, 38, top=False, curve=False)     # the Regular A's flat feet (headline.A, pinned)
    _end(p, c, s, ir, orr, 34, 34, top=False, curve=False)
    return s, p.v(30, 26, 8, 8), W, p.v(30, 26, 28, 26)


@glyph('X')
def X_(p):
    c = C(p)
    W = p.v(576, 624, 558, 606)
    hl, hr = c.hl, c.hr
    i1, i2 = 24, 14
    s = Shape(poly((i1, 700), (i1 + hl, 700), (W, 0), (W - hl, 0)),
              poly((0, 0), (hr, 0), (W - i2, 700), (W - i2 - hr, 700)))
    kl, kr = ln((i1, 700), (W - hl, 0)), ln((i1 + hl, 700), (W, 0))
    nl, nr = ln((0, 0), (W - i2 - hr, 700)), ln((hr, 0), (W - i2, 700))
    _end(p, c, s, kl, kr, 32, 30)
    _end(p, c, s, nl, nr, 32, 34)
    _end(p, c, s, nl, nr, 32, 32, top=False)
    _end(p, c, s, kl, kr, 30, 28, top=False)
    return s, p.v(34, 30, 26, 24), W, p.v(32, 28, 20, 18)


@glyph('Y')
def Y_(p):
    c = C(p)
    S = c.S - 2
    W = p.v(570, 622, 552, 602)
    hl, hr = c.hl - 2, c.hr
    mx = W * .50
    jy = p.v(318, 308, 318, 308)
    left = poly((0, 700), (hl, 700), (mx + S * .34, jy + 44), (mx - S / 2 + 4, jy - 46))
    right = poly((W - hr, 700), (W, 700), (mx + S / 2, jy - 6), (mx + S / 2 - hr * 1.35, jy - 6))
    s = Shape(left, right, rect(mx - S / 2, 2, mx + S / 2, jy + 4))
    _end(p, c, s, ln((0, 700), (mx - S / 2 + 4, jy - 46)), ln((hl, 700), (mx + S * .34, jy + 44)), 30, 30)
    _end(p, c, s, ln((W - hr, 700), (mx + S / 2 - hr * 1.35, jy - 6)), ln((W, 700), (mx + S / 2, jy - 6)), 32, 32)
    s.add(foot(p, mx - S / 2, mx + S / 2, c.r + 8, c.r + 8, T=c.T, k=c.k, curve=True))
    return s, p.v(30, 26, 40, 36), W, p.v(30, 26, 8, 8)


@glyph('K')
def K_(p):
    c = C(p)
    S = c.S
    W = S + p.v(520, 538, 500, 518)
    hl, hr = c.hl, c.hr + p.v(8, 18, 10, 18)
    ax = W - 36                                  # right edge of the arm at the top
    y0 = p.v(268, 250, 268, 250)
    m = (ax - S) / (700 - y0)
    arm = poly((S - 4, y0 - 4 / m), (ax, 700), (ax - hr, 700), (S - 4, y0 + (hr - 4) / m))
    jy = p.v(392, 392, 392, 392)
    jx = S + m * (jy - y0) - hr * .5
    top = (jx - hl * .56, jy - 8), (jx + hl * .44, jy + 46)
    leg = Shape(poly(top[0], top[1], (W, 0), (W - hl, 0)))
    edge = lambda y: S + m * (y - y0) - hr + 1
    leg.cut(poly((edge(150), 150), (edge(800), 800), (-300, 800), (-300, 150)))
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 6, br=c.r - 6)
    s.add(arm, leg)
    al = ln((ax - hr, 700), (ax - hr - m * 100, 600))
    _end(p, c, s, al, lambda y: al(y) + hr, 34, 30)
    _end(p, c, s, ln(top[0], (W - hl, 0)), ln(top[1], (W, 0)), 28, 22, top=False)
    return s, c.sb, W, p.v(16, 12, 8, 6)


@glyph('M')
def M_(p):
    c = C(p)
    tl = p.v(72, 82, 68, 78)
    tr = p.v(88, 142, 86, 138)
    W = p.v(668, 760, 648, 738)
    mx = W * p.v(.505, .495, .505, .495)
    flat = p.v(24, 44, 22, 42)
    dt = p.v(106, 166, 99, 159)         # horizontal width of the heavy diagonal: perpendicular ~ one stem
    thin = p.v(80, 94, 76, 90)
    if p.mono:                          # drawn at its final width: light stems, full diagonal
        tl, tr, dt, thin = p.v(56, 82, 54, 78), p.v(70, 106, 68, 102), p.v(96, 140, 92, 134), p.v(48, 62, 46, 60)
        W, flat = p.v(438, 446, 430, 436), p.v(22, 34, 22, 32)
        mx = W * .50
    s = Shape(rect(0, 2, tl, 700), rect(W - tr, 2, W, 700))
    by = p.v(140, 170, 140, 170)
    # prop: inner edge parallel to the outer one, so the diagonal does not swell toward the vertex
    bx = mx + flat * .9 if p.mono else (700 - by) / 712 * (mx - flat / 2) + dt
    s.add(poly((0, 700), (dt, 700), (bx, by), (mx + flat / 2, -12), (mx - flat / 2, -12)))
    s.add(poly((mx - flat / 2, -12), (mx + flat / 2, -12), (W - tr + 20, 640), (W - tr + 20, 700),
               (W - tr - 22, 700), (mx - flat / 2 - thin * .42, 78)))
    s.add(cap_serif(p, 0, tl, 46, 0, T=c.T, k=c.k, curve=True))
    s.add(cap_serif(p, W - tr, W, 0, 46, T=c.T, k=c.k, curve=True))
    s.add(foot(p, 0, tl, 42, 42, T=c.T, k=c.k, curve=True))
    s.add(foot(p, W - tr, W, p.v(40, 34, 38, 32), 46, T=c.T, k=c.k, curve=True))
    return s, p.v(70, 60, 64, 56), W, p.v(62, 58, 56, 52)


@glyph('N')
def N_(p):
    c = C(p)
    t = p.v(72, 86, 68, 82)
    W = p.v(578, 626, 560, 606)
    d = p.v(118, 182, 114, 174) if p.mono else p.v(118, 192, 126, 186)   # prop diagonal ~ 0.92 stem
    t, d = t * p.hx, d * p.hx
    s = Shape(rect(0, 2, t, 700), rect(W - t, -10, W, 700))
    s.add(poly((0, 700), (d, 700), (W, 30), (W, -10), (W - t - 6, -10), (t - 8, 700 - (d - t) * .9)))
    s.add(cap_serif(p, 0, t, 52, 0, T=c.T, k=c.k, curve=True))
    s.add(cap_serif(p, W - t, W, 52, 52, T=c.T, k=c.k, curve=True))
    s.add(foot(p, 0, t, 52, 52, T=c.T, k=c.k, curve=True))
    return s, p.v(66, 60, 62, 56), W, p.v(64, 60, 56, 52)


@glyph('Z')
def Z_(p):
    c = C(p)
    W = p.v(466, 520, 450, 502)
    th = p.v(54, 72, 50, 68)
    hd = p.v(124, 172, 102, 164)         # perpendicular width of the diagonal ~ one stem
    tip = p.v(30, 40, 28, 38)
    base, yt, yb = 52, 700 - 184, 196                    # the same hollow bracket as the other beaks
    h = 700 - th - yt
    top = [(18, 700), (W - 10, 700), (W - 10, 700 - th), (18 + tip + base, 700 - th),
           (18 + tip + base * .48, 700 - th, 18 + tip + base * .10, yt + h * .54, 18 + tip, yt), (18, yt)]
    h = yb - th
    bot = [(0, 0), (W, 0), (W, yb), (W - tip, yb),
           (W - tip - base * .10, th + h * .54, W - tip - base * .48, th, W - tip - base, th), (0, th)]
    diag = poly((W - 10 - hd, 700 - th + 1), (W - 10, 700 - th + 1), (hd, th - 1), (0, th - 1))
    return Shape(top, bot, diag), p.v(48, 40, 38, 32), W, p.v(46, 38, 30, 26)


@glyph('J')
def J_(p):
    c = C(p)
    e = p.ext                                  # Mono: the hook reaches further and the serif grows
    bx = p.v(-188, -188, -182, -182) - e * .7 if p.mono else p.v(-204, -196, -196, -190)
    s = jay(p, c.S, c.r + e * .3, c.r + e * .3, bx, k=c.k, T=c.T)
    left = bx - p.v(52, 66, 49, 62) * p.bsx
    return s, -left - 8, c.S, p.v(94, 80, 88, 76) + e * .3


# The hand-drawn capitals of the Regulars at every weight (handkit.py, 2026-12-16)
import handkit  # noqa: E402
handkit.install(UC)
