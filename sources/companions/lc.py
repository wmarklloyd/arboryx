"""Lowercase, drawn upright with the left reference at x = 0. Italics are sheared by kit.finish.

Each function returns (shape, left_sidebearing, right_reference, right_sidebearing): the glyph is
shifted right by the left sidebearing and advances right_reference + both sidebearings.
"""
import copy

from kit import (K, Shape, arch, ball, bowl, drop, dserif, flag, foot, ln, meet, move, on, oval, poly, rect, turn, spring_from)

LC = {}


def glyph(ch):
    def deco(fn):
        LC[ch] = fn
        return fn
    return deco


def head(p, x0, top=532, S=None):
    S = p.S if S is None else S
    return flag(p, x0, x0 + S, top, rise=None if top < 600 else p.v(42, 40, 40, 38),
                th=None if top < 600 else p.fth + 2)


def ascender(p, x0=0):
    return [rect(x0, 0, x0 + p.S, 690), head(p, x0, 758)]


def feet(p, s, *stems, y=0, rl=None, rr=None):
    """Roman foot serifs; the italics keep a plain cut (no exit strokes)."""
    if p.italic:
        return s
    for x in stems:
        s.add(foot(p, x, x + p.S, p.reach if rl is None else rl, p.reach if rr is None else rr, y=y))
    return s


def italic_baseline_foot(p, x0=0):
    """Small, asymmetric baseline serif for proportional italic lowercase stems."""
    return foot(p, x0, x0 + p.S, p.reach * .60, p.reach * .70)


# ---------------------------------------------------------------- arches
def _n(p, left):
    S, cn = p.S, p.cn
    x2 = 2 * S + cn
    s = Shape(*left)
    s.add(arch(p, S, S + cn, x2, base=0, apex=p.v(.43, .43, .50, .50), drop=p.v(232, 230, 256, 250)))
    return s, x2


@glyph('n')
def n(p):
    s, x2 = _n(p, [rect(0, 0, p.S, 440), head(p, 0)])
    feet(p, s, 0, p.S + p.cn)
    return s, p.sb_st, x2, p.sb_st - p.v(2, 2, 4, 4)


@glyph('h')
def h(p):
    s, x2 = _n(p, ascender(p))
    feet(p, s, 0, p.S + p.cn)
    return s, p.sb_st, x2, p.sb_st - p.v(2, 2, 4, 4)


@glyph('m')
def m(p):
    S = p.S
    cm = p.cm or p.v(226, 150, 192, 146)
    a2, a3 = S + cm, 2 * S + 2 * cm
    s = Shape(rect(0, 0, S, 440), head(p, 0))
    kw = dict(base=0, apex=p.v(.45, .45, .51, .51), drop=p.v(230, 226, 252, 246))
    if p.cm:                            # narrow Mono counters: a flatter shoulder keeps them open
        kw.update(drop=p.v(170, 160, 188, 180), ys=p.v(463, 458, 428, 426), yi=p.v(386, 380, 336, 330),
                  apex=p.v(.45, .45, .49, .49))
    first = arch(p, S, a2, a2 + S, **kw)
    s.add(first, spring_from(first, arch(p, a2 + S, a3, a3 + S, **kw), S * .22))
    feet(p, s, 0, a2, a3, rl=p.reach - p.v(4, 8, 0, 0), rr=p.reach - p.v(4, 8, 0, 0))
    return s, p.sb_st, a3 + S, p.sb_st - p.v(2, 2, 4, 4)


@glyph('u')
def u(p):
    S, cn = p.S, p.cn
    x2 = 2 * S + cn
    # draft 43: the bowl's bottom is 110 thick in the Bold Italic (its thin weight, 66, made a sliver at the stem)
    a = arch(p, S, S + cn, x2, thin=110 if p.style == 'BI' else None, base=200, apex=p.v(.43, .43, .50, .50), drop=p.v(232, 230, 256, 250))
    s = Shape(turn(a, x2 / 2, 260))
    s.add(rect(0, 290, S, 440), head(p, 0))
    s.add(rect(S + cn, 0, x2, 440), head(p, S + cn))
    if not p.italic:
        s.add(foot(p, S + cn, x2, 0, p.reach - 6))
    return s, p.sb_st - p.v(4, 4, 2, 2), x2, p.sb_st


@glyph('r')
def r(p):
    S = p.S
    br = p.ball
    right = S + p.v(246, 244, 236, 236) + p.ext + 30     # the arm 30 longer (2026-12-21), nearer the c's
    top = S + 118                                   # the n's arch to its top (2026-12-21), then down into the ball
    ctrl = top + 64
    if not p.mono and p.style != 'R':
        # proportional Bold, Italic and Bold Italic: a shorter arm and a smaller ball, so that the r
        # no longer crowds the next letter (its sidebearing: space.R_RIGHT, its kerning: kern.R_KERN)
        br = p.v(None, 65, 45, 62)
        right -= p.v(None, 24, 24, 22)
        top = S + 112
        ctrl = top + .49 * (right - top)
    bx, by = right - br, p.v(414, 406, 414, 406)        # the ball at the height of the c's
    c = on(bx, by, br, 150)
    arm = [(S - 8, 440),
           (S + 33, 497, S + round(.65 * (top - S)), 532, top, 532),
           (ctrl, 532, bx + br, by + br * 1.30, bx + br, by),
           *drop(bx, by, br, 0, -2.0 - 1 / 3),
           meet(c, (-1, .24), (S, p.v(382, 366, 330, 320)), (0, -1)),
           (S - 8, p.v(386, 370, 334, 324))]
    s = Shape(rect(0, 0, S, 440), head(p, 0), arm)
    feet(p, s, 0, rr=p.reach + 12)
    return s, p.sb_st, right, p.v(-6, 0, -10, -4)


# ---------------------------------------------------------------- straight letters
def _dot(p, cx):
    r = p.v(58, 76, 55, 73)
    return ball(cx, p.v(692, 684, 692, 684), r)


def _tail(p, top, more=0):
    """A stem that turns into a short tail, as the l of the Mono Regular does. more: extra reach of the tail."""
    S = p.S
    e = p.v(196, 180, 190, 176) + more
    ib = -12 + p.v(64, 70, 58, 66)
    tx = S + e
    return [(0, top), (S, top), (S, 216),
            (S, 106, S + e * .14, ib, S + e * .36, ib),
            (S + e * .48, ib, S + e * .58, ib + 16, tx - 43, 96 + p.v(0, 12, 0, 12)),
            (tx, 64 + p.v(0, 4, 0, 4)),
            (tx - 18, 24, S + e * .66, -12, S + e * .30, -12),
            (S * .45, -12, 0, 80, 0, 224)]


@glyph('ı')
def dotlessi(p, wide=True):
    if p.mono and p.italic:
        # draft 45 (owner, width "B"): tail 40 and top flag 32 longer, so the narrow italic i fills its cell
        # wide=False keeps the narrower i, for ĳ, where two letters share the cell
        s = Shape(_tail(p, 440, more=40 if wide else 0), flag(p, 0, p.S, 532, reach=p.v(62, 56, 52, 50) + (32 if wide else 0)))
        return s, p.sb_st, p.S, p.sb_st - p.v(2, 2, 2, 2)
    s = Shape(rect(0, 0, p.S, 440), flag(p, 0, p.S, 532, reach=p.v(62, 56, 52, 50)))
    if p.italic and not p.mono:
        s.add(italic_baseline_foot(p))
    else:
        feet(p, s, 0, rl=p.reach - 3, rr=p.reach - 3)
    return s, p.sb_st, p.S, p.sb_st - p.v(2, 2, 2, 2)


@glyph('i')
def i(p, wide=True):
    s, l, ref, rr = dotlessi(p, wide)
    s.add(_dot(p, p.S / 2 - p.v(6, 6, 0, 0)))
    return s, l, ref, rr


def _hook_inner(p, c, to, direction):
    """Inside of a descending hook: down off the ball into a round floor, then up into the stroke."""
    floor = -236 + p.v(52, 76, 50, 72)
    x = c[0] + (to[0] - c[0]) * .55
    return [meet(c, (.42, -.91), (x, floor), (1, 0)), meet((x, floor), (1, 0), to, direction)]


@glyph('ȷ')
def dotlessj(p):
    S, br = p.S, p.ball
    sx = p.bsx
    rx = br * sx
    bx = -p.v(112, 104, 108, 102) - rx * .45 - p.ext
    by = -236 + br
    c = on(bx, by, br, 25, sx)
    hook = [(S, 440), (S, -34),
            (S, -152, S - 62, -236, S - 146, -236),
            (bx + rx * .6, -236, bx + rx * .3, by - br, bx, by - br),
            *drop(bx, by, br, 270, -3.0 + 25 / 90, sx=sx),
            *_hook_inner(p, c, (0, -80), (0, 1)),
            (0, 440)]
    s = Shape(hook, flag(p, 0, S, 532, reach=p.v(62, 56, 52, 50)))
    return s, p.v(122, 132, 122, 134) + p.ext, S, p.sb_st - p.v(2, 2, 2, 2)


@glyph('j')
def j(p):
    s, l, ref, rr = dotlessj(p)
    s.add(_dot(p, p.S / 2 - p.v(2, 2, 0, 0)))
    return s, l, ref, rr


@glyph('l')
def l(p):
    if p.mono:
        if p.italic:                # width "B" (owner, 2026-12-24): tail 40 and top flag 32 longer, as the i
            top = flag(p, 0, p.S, 758, reach=p.fr + 32, rise=p.v(42, 40, 40, 38), th=p.fth + 2)
            s = Shape(_tail(p, 690, more=40), top)
        else:
            s = Shape(_tail(p, 690), head(p, 0, 758))
        return s, p.sb_st, p.S, p.sb_st - p.v(4, 4, 2, 2)
    s = Shape(*ascender(p))
    if p.italic:
        # The capital F's baseline serif is a useful model for a restrained italic foot.
        s.add(italic_baseline_foot(p))
    else:
        feet(p, s, 0, rl=p.reach - 3, rr=p.reach - 3)
    return s, p.sb_st, p.S, p.sb_st - p.v(4, 4, 2, 2)


# ---------------------------------------------------------------- bowls
def _heel(p, x0=0):
    """Foot of the b stem: the roman spur, or in the italics a rounded heel."""
    S = p.S
    if not p.italic:
        toe = p.v(34, 30, 0, 0)
        return [(x0, 130), (x0, 66), (x0, 46, x0 - toe * .4, 26, x0 - toe, 8), (x0 - toe + 3, -6),
                (x0 + S * .15, -5, x0 + S * .65, 8, x0 + S + 16, 30), (x0 + S + 16, 130)]
    low = x0 + S + .42 * (p.co + p.O)              # where the bowl's underside is level
    return [(x0, 140), (x0, 96), (x0 + S * .05, 30, x0 + S * .8, -12, low, -12),
            (low, 22), (x0 + S, 78), (x0 + S, 140)]


def _join_bowl(p, S, right):
    """bowl(), with the Bold Italic's join "B" (owner, 2026-12-24): top and bottom 110 instead of 66, and the inner
    joins on the stem moved with them so that the counter stays round."""
    if p.style != 'BI':
        return bowl(p, S, right)
    q = copy.copy(p)
    q.A = 110
    return bowl(q, S, right, yi=-12 + 384 - 44, ye=-12 + 98 + 44)


def _light(p, S, right):
    """Mono Bold Italic bowl at 90 instead of the join weight 110, joins halfway back (owner, 2026-12-25)."""
    if p.style == 'BI' and p.mono:
        q = copy.copy(p)
        q.A = 90
        return bowl(q, S, right, yi=-12 + 384 - 22, ye=-12 + 98 + 22)
    return _join_bowl(p, S, right)


def _bowl_b(p, extra=0):
    S = p.S
    right = S + p.co + p.O + extra
    return _light(p, S, right), right


@glyph('b')
def b(p):
    S = p.S
    (outer, inner), right = _bowl_b(p)
    s = Shape(rect(0, 130 if p.italic else 80, S, 690), head(p, 0, 758), _heel(p), outer)
    s.cut(inner)
    return s, p.sb_st, right, p.sb_rd


@glyph('p')
def p_(p):
    S = p.S
    if p.style == 'BI' and p.mono:      # Mono Bold Italic p: bowl 90 (was 110), joins halfway back (owner, 2026-12-25)
        q = copy.copy(p)
        q.A = 90
        right = S + p.co + p.O
        outer, inner = bowl(q, S, right, yi=-12 + 384 - 22, ye=-12 + 98 + 22)
    else:
        (outer, inner), right = _bowl_b(p)
    s = Shape(rect(0, -230, S, 440), head(p, 0), outer)
    s.cut(inner)
    s.add(foot(p, 0, S, p.reach - 4, p.reach + 2, y=-230))
    return s, p.sb_st, right, p.sb_rd


def _bowl_d(p):
    S = p.S
    (outer, inner), right = _bowl_b(p)
    return turn(outer, right / 2, 260), turn(inner, right / 2, 260), right


@glyph('d')
def d(p):
    S = p.S
    outer, inner, right = _bowl_d(p)
    s = Shape(outer)
    s.cut(inner)
    s.add(head(p, right - S, 758))
    if p.italic:
        s.add(rect(right - S, 0, right, 690))
    else:
        s.add(rect(right - S, 0, right, 690), foot(p, right - S, right, 0, p.reach - 2))
    return s, p.sb_rd, right, p.sb_st - p.v(2, 2, 2, 2)


@glyph('q')
def q(p):
    S = p.S
    outer, inner, right = _bowl_d(p)
    s = Shape(outer)
    s.cut(inner)
    s.add(poly((right - S, -230), (right, -230), (right, 534), (right - S, 508)))      # the a's flat head
    s.add(foot(p, right - S, right, p.reach + 2, p.reach - 4, y=-230))
    return s, p.sb_rd, right, p.sb_st - p.v(8, 8, 4, 4)


def _o(p, w=None, O=None):
    w = p.co + 2 * p.O if w is None else w
    O = p.O if O is None else O
    outer = oval(0, -12, w, 532, tx=.512 * w, bx=.516 * w, ly=270, ry=250, k=.575)
    inner = oval(O, -12 + p.tb, w - O, 532 - p.tt, tx=.488 * w, bx=.505 * w, ly=262, ry=258, k=.585, ky=.60)
    return outer, inner, w


@glyph('o')
def o(p):
    outer, inner, w = _o(p)
    s = Shape(outer)
    s.cut(inner)
    return s, p.sb_rd, w, p.sb_rd


@glyph('c')
def c(p):
    w = p.v(419, 464, 402, 440)
    O = p.O - p.v(0, 2, 0, 2)
    br = p.ball
    bx, by = w - br - p.v(9, 6, 9, 6), p.v(414, 406, 414, 406) - getattr(p, 'low', 0)
    it, ib = 532 - p.tt, -12 + p.tb
    cr = on(bx, by, br, 145)
    body = [(bx + br, by),
            *drop(bx, by, br, 0, -2.0 - 215 / 90 + 180 / 90),
            meet(cr, (-.75, .66), (w * .545, it), (-1, 0)),
            (w * .355, it, O, 386, O, 260),
            (O, 134, w * .36, ib, w * .555, ib),
            (w * .66, ib, w - p.v(86, 104, 84, 100), ib + 22, w - p.v(40, 52, 40, 50), p.v(110, 128, 108, 126)),
            (w, p.v(70, 82, 70, 82)),
            (w * .895, 24, w * .75, -12, w * .555, -12),
            (w * .23, -12, 0, 108, 0, 258),
            (0, 408, w * .205, 532, w * .535, 532),
            (w * .755, 532, bx + br, by + br * 1.35, bx + br, by)]
    s = Shape(body)
    return s, p.sb_rd, w, p.v(22, 18, 20, 16)


def e_bar(p):
    """The e's bar: its underside and its top."""
    y0 = p.v(272, 268, 268, 264)
    return y0, y0 + p.v(53, 59, 48, 56)


def e_eye(p, w):
    """The e's eye for an e of width w (also cut into ae and oe: latin.py)."""
    return eye(w, p.O - p.v(2, 6, 4, 6), 532 - p.tt + p.v(1, 2, 0, 2), e_bar(p)[1], p.v(5, 5, 4, 5))


def eye(w, O, it, y1, light):
    er = w - 2 - O + light
    return [(O + 1, y1),
            (O + 7, y1 + (it - y1) * .55, w * .364, it, w * .509, it),
            (w * .663, it, er - 1, y1 + (it - y1) * .59, er, y1)]


@glyph('e')
def e(p):
    """The e of handlc._e (owner's choice C, 2026-12-19) in the face's weights: the loop widest just above the bar and
    coming back in to it, the eye's top centred, the loop a little lighter than the left side."""
    w = p.v(409, 459, 394, 432)
    s = Shape(e_outer(w, p.O - p.v(2, 6, 4, 6), -12 + p.tb, e_bar(p)[0], p.v(70, 82, 70, 82),
                      (p.v(40, 52, 40, 50), p.v(110, 128, 108, 126)), p.v(79, 96, 77, 92)))
    s.cut(e_eye(p, w))
    return s, p.sb_rd, w, p.v(31, 24, 26, 20)


def e_outer(w, O, ib, y0, tip, cut, run):
    """The e's outside and the open inside below its bar. tip: height of the tail's outer corner; cut: its inner corner,
    (in from the right, height); run: the inner curve's last control, in from the right."""
    r = w - 2                                    # the loop's right
    return [(w - 6, y0),
             (w - 3, y0 + 20, r, y0 + 40, r, 336),
             (r, 446, w * .785, 532, w * .511, 532),
             (w * .232, 532, 0, 413, 0, 258),
             (0, 100, w * .21, -12, w * .56, -12),
             # the c's lower terminal and cut (handlc._e, owner 2026-12-16)
             (w * .748, -12, w * .892, 24, w, tip),
             (w - cut[0], cut[1]),
             (w - run, ib + 22, w * .687, ib, w * .56, ib),
             (w * .384, ib, O + 2, 134, O, y0)]


@glyph('a')
def a(p):
    if p.italic:
        return a_italic(p)
    w = p.v(370, 416, 370, 416)          # right edge of the stem, from the left of the bowl
    s = a_upright(p, w, p.v(84, 126, 84, 126), p.v(71, 86, 71, 86), p.v(414, 408, 414, 408), p.v(328, 334, 328, 334),
                  p.v(46, 58, 44, 56), p.v(53, 42, 46, 40))
    return s, p.v(40, 32, 36, 30), w, p.sb_st - p.v(4, 8, 2, 4)


def a_upright(p, w, O, bx, by, ym, bt, reach):
    """The two-storey a (also the superior one: superiors.py). w: the stem's right edge; O: the bowl's side; bx, by: the
    ball; ym: the waist where the bowl meets the stem; bt: the bowl's top thickness; reach: the foot's serif."""
    S, br = p.S, p.ball
    x0 = w - S
    it = 532 - p.A + 1
    cr = on(bx, by, br, 35)
    hood = [(bx - br, by),
            (bx - br, by + br * 1.25, w * .30, 532, w * .525, 532),
            (w * .825, 532, w, 468, w, 352),
            (w, 60), (x0, 60), (x0, 360),
            (x0, 430, w * .645, it, w * .505, it),
            meet((w * .505, it), (-1, 0), cr, (-.8, -.6)),
            *drop(bx, by, br, 35, -2.0 - 35 / 90)]
    s = Shape(hood)
    s.add(rect(x0, 0, w, 100))
    s.add(foot(p, x0, w, 0, reach))
    belly = [(x0 + 10, ym),
             (w * .55, ym - 10, 0, p.v(282, 296, 282, 296), 0, 144),
             (0, 48, w * .165, -12, w * .36, -12),
             (w * .52, -12, x0 - 34, 14, x0 + 4, 52),
             (x0 + 10, 52)]
    s.add(belly)
    counter = [(x0, ym - bt),
               (w * .49, ym - bt - 10, O, p.v(238, 244, 238, 244), O, 150),
               (O, 88, O + (x0 - O) * .20, -12 + p.tb + 4, O + (x0 - O) * .46, -12 + p.tb + 4),
               (O + (x0 - O) * .70, -12 + p.tb + 4, x0 - 20, 84, x0, p.v(108, 112, 108, 112))]
    s.cut(counter)
    return s


def a_italic(p):
    """Single-storey: the d bowl against an x-height stem with a plain foot."""
    S = p.S
    right = S + p.co + p.O - p.v(0, 0, 6, 6)
    outer, inner = _light(p, S, right)
    s = Shape(turn(outer, right / 2, 260))
    s.cut(turn(inner, right / 2, 260))
    s.add(poly((right - S, 0), (right, 0), (right, 534), (right - S, 508)))
    return s, p.sb_rd, right, p.sb_st


@glyph('g')
def g(p):
    """The two-storey g of the Regular in every face."""
    uw = p.v(320, 362, 308, 348)
    us = p.v(83, 120, 82, 116)
    ut = p.v(50, 56, 46, 54)
    ub, utop = 164, 526
    s = Shape(oval(0, ub, uw, utop, tx=uw * .50, bx=uw * .52, ly=345, ry=335, k=.575))
    s.cut(oval(us, ub + ut, uw - us, utop - ut, tx=uw * .48, bx=uw * .52, ly=345, ry=338, k=.58))
    tn = p.v(78, 106, 74, 100)           # thickness of the neck
    nx = -7 + tn
    neck = [(50, 228),
            (10, 196, -7, 160, -7, 118),
            (-7, 62, 40, 26, 120, 20),
            (uw + 6, 12), (uw + 34, -22),
            (uw - 14, 40, uw - 62, 60, 190, 62),
            (nx + 28, 66, nx, 86, nx, 118),
            (nx, 142, nx + 24, 156, nx + 66, 166),
            (nx + 90, 200)]
    lw = p.v(427, 476, 410, 458)
    lx = uw / 2 + 18 - lw / 2
    ls = p.v(87, 118, 84, 112)
    lt, lb = p.v(58, 64, 54, 62), p.v(58, 66, 54, 62)
    loop_o = oval(lx, -234, lx + lw, 62, tx=lx + lw * .51, bx=lx + lw * .51, ly=-98, ry=-90, k=.60)
    loop_i = oval(lx + ls, -234 + lb, lx + lw - ls, 62 - lt, tx=lx + lw * .495, bx=lx + lw * .495,
                  ly=-82, ry=-88, k=.62)
    s.add(neck, loop_o)
    s.cut(loop_i)
    r = p.v(41, 54, 40, 52)
    ex, ey = uw + p.v(107, 116, 106, 112) - r, 534 - r
    th = p.v(0, 14, -2, 10)
    cr = on(ex, ey, r, 235)
    ear = [(uw - 66, 478 - th),
           (uw - 22, 510, uw + 22, 534, ex, 534),
           *drop(ex, ey, r, 90, -2.0 - 35 / 90),
           meet(cr, (-.9, .44), (uw - 46, 440 - th), (-1, -.5))]
    s.add(ear)
    return s, p.v(58, 50, 54, 46), uw + p.v(107, 116, 106, 112), p.v(10, 8, 4, 4)


@glyph('s')
def s_(p):
    W = p.v(377, 418, 360, 394)
    a = p.v(81, 118, 80, 112)
    b = p.v(86, 126, 84, 120)
    it, ib = 532 - p.tt + 4, -12 + p.tb - 2
    tw = p.v(56, 66, 52, 62)
    sp1 = p.v(317, 328, 313, 324)
    sp2 = p.v(229, 206, 232, 210)
    c = [(W - 14, 402),
         (W - 14 - tw, 402),
         (W - 18 - tw, 442, W * .70, it, W * .505, it),
         (W * .35, it, a + 6, 440, a + 6, 390),
         (a + 6, 352, W * .33, sp1 + 20, W * .50, sp1),
         (W * .73, sp1 - 30, W, 248, W, 140),
         (W, 46, W * .785, -12, W * .50, -12),
         (W * .205, -12, 4, 36, 0, 122),
         (tw, 122),
         (tw + 6, 78, W * .31, ib, W * .495, ib),
         (W * .66, ib, W - b, 82, W - b, 136),
         (W - b, 180, W * .64, sp2 - 30, W * .46, sp2),
         (W * .18, sp2 + 46, 6, 296, 6, 386),
         (6, 472, W * .23, 532, W * .505, 532),
         (W * .785, 532, W - 14, 482, W - 14, 402)]
    return Shape(c), p.v(36, 30, 32, 28), W, p.v(36, 30, 30, 26)


# ---------------------------------------------------------------- f t
def _bar(p, x0, x1):
    th = getattr(p, 'bar', None) or p.v(64, 72, 56, 68)
    return rect(x0, 520 - th, x1, 520)


@glyph('f')
def f(p):
    S, br = p.S, p.ball
    hr = p.v(281, 340, 276, 328) + p.ext * .7
    bx, by = hr - br, p.v(668, 674, 668, 674)
    it = p.v(699, 698, 700, 699)
    cr = on(bx, by, br, 160)
    hook = [(0, 480), (0, 556),
            (0, 690, hr * .22, 762, hr * .575, 762),
            (hr * .83, 762, bx + br, by + br * 1.25, bx + br, by),
            *drop(bx, by, br, 0, -2.0 - 20 / 90),
            meet(cr, (-1, .28), (S, 570), (0, -1)),
            (S, 480)]
    s = Shape(rect(0, 0, S, 560), hook, _bar(p, -p.v(92, 66, 84, 64) - p.ext * .3, S + p.v(106, 96, 98, 90) + p.ext * .3))
    if p.italic:
        k = 1.12 if p.bold else 1.0
        tx = -.50 * S * k                      # leftmost point of the rounded tip
        end = (tx + .16 * S, -184)
        desc = [(S, 40), (S, -20),
                (S, -160, S - .16 * S, -240, S - 1.02 * S * k, -238),
                (S - 1.30 * S * k, -238, tx, -230, tx, -210),
                (tx, -194, end[0] - .09 * S, -184 - .02 * S, end[0], end[1]),
                meet(end, (1, .22), (0, -40), (0, 1), q=.66),
                (0, 40)]
        s.add(desc)
    else:
        feet(p, s, 0, rl=p.reach, rr=p.reach + p.v(16, 14, 0, 0))
    return s, p.v(103, 82, 96, 82), S + p.v(106, 96, 98, 90), p.v(49, 36, 44, 36)


@glyph('t')
def t(p):
    S = p.S
    ib = -12 + p.v(64, 70, 58, 66)
    tx = S + p.v(171, 160, 164, 156)
    body = [(0, 600), (S, p.v(648, 656, 646, 654)),
            (S, 216),
            (S, 106, S + p.v(24, 14, 22, 14), ib, S + p.v(74, 56, 70, 54), ib),
            (S + p.v(90, 74, 86, 72), ib, S + p.v(106, 94, 102, 92), ib + 16, tx - 43 - p.v(0, 6, 0, 6), 96 + p.v(0, 12, 0, 12)),
            (tx, 64 + p.v(0, 4, 0, 4)),
            (tx - 18, 24, S + p.v(108, 100, 104, 98), -12, S + p.v(58, 44, 56, 44), -12),
            (S * .45, -12, 0, 80, 0, 224)]
    s = Shape(body, _bar(p, -p.v(90, 62, 82, 60), S + p.v(124, 108, 116, 104)))
    return s, p.v(98, 78, 90, 74), tx, p.v(8, 10, 6, 8)


# ---------------------------------------------------------------- diagonals
def _vee(W, hl, hr, flat, top=520, bot=-10, mx=None):
    mx = W * .51 if mx is None else mx
    u = (W - hr - hl) / (W - flat)
    cy = top - u * (top - bot)
    cx = hl + (mx - flat / 2) * u
    return poly((0, top), (hl, top), (cx, cy), (W - hr, top), (W, top), (mx + flat / 2, bot), (mx - flat / 2, bot))


def _end(p, s, xl, xr, left, right, y=520, up=False):
    """Serif on the end of a lowercase diagonal."""
    left, right = left * p.rx, right * p.rx
    s.add(dserif(xl, xr, left, right, y=y, up=up, T=p.v(40, 56, 44, 56), k=p.v(13, 18, 12, 17)))


def _tops(p, s, arms, es=None):
    """Serifs on diagonal arm tops, each arm given as its (left, right) edge functions; the italics
    get a head wedge on the first arm only."""
    es = p.v(38, 30, 38, 30) if es is None else es
    if not p.italic:
        for xl, xr in arms:
            _end(p, s, xl, xr, es, es)
    else:
        xl, xr = arms[0]
        x0, x1 = xl(520), xr(520)
        w = x1 - x0
        # the same head serif as n and u: straight sloped top, upright cut, soft bracket underneath
        reach, d = p.v(44, 46, 42, 44), 48
        yt = 520 - 34
        yb = yt - (p.fth - 2)
        ys = yb - d
        at = lambda x: yt + (x - x0 + reach) * (520 - yt) / (w + reach)
        s.cut(poly((x0 - 6, at(x0 - 6)), (x0 + w, 520), (x0 + w, 546), (x0 - 6, 546)))
        s.add([(x0 - reach, yt), (x0 + w * .55, at(x0 + w * .55)), (xl(ys - 14) + w * .6, ys - 14),
               (xl(ys - 14) + 4, ys - 14), (xl(ys) + .5, ys),
               (xl(ys + d * .70), ys + d * .70, x0 - reach * .40, yb - 3, x0 - reach, yb)])
    return es


def _varms(W, hl, hr, flat, top=520, bot=-10, mx=None, dx=0):
    """Edge functions of the two arms of a _vee."""
    mx = W * .51 if mx is None else mx
    ol = ln((dx, top), (dx + mx - flat / 2, bot))
    orr = ln((dx + W, top), (dx + mx + flat / 2, bot))
    return (ol, lambda y: ol(y) + hl), (lambda y: orr(y) - hr, orr)


def _hw(p):
    if getattr(p, 'hw', None):                  # the small letters' own (superiors.py)
        return p.hw
    return p.v(100, 156, 96, 148) * p.hx, p.v(62, 78, 62, 76) * p.hx    # horizontal widths: thick, thin


@glyph('v')
def v(p):
    W = p.v(444, 496, 430, 470)
    hl, hr = _hw(p)
    flat = p.v(40, 64, 38, 60)
    s = Shape(_vee(W, hl, hr, flat))
    _tops(p, s, _varms(W, hl, hr, flat))
    return s, p.v(48, 38, 48, 36), W, p.v(46, 36, 28, 22)


@glyph('w')
def w(p):
    """The hand-drawn Regular w (handlc._w, 2026-12-16) at every weight: the middle strokes cross below the x-height
    (apex at 490, no serif), a heavy first and third stroke, light second and fourth; the counters' feet as drawn.
    Measures are the hand drawing's (span 660 from the outer edge of the left arm at the x-height), scaled to the
    face's width and weights; the top serifs are v's (_tops)."""
    hl, hr = _hw(p)
    a, b = hl / 100, hr / 62                         # weight against the Regular
    k = p.v(392, 448, 380, 428) / 392                # width against the Regular
    S = 660 * k
    fl = 24 * p.v(30, 46, 30, 44) / 30
    tL, tM, tm, tr = 89 * a, 96 * a, 76 * b, 66 * b
    vL, vR = .2515 * S, .712 * S
    o1 = ln((0, 520), (vL, -10))                     # outer edge of the first stroke
    i1 = lambda y: o1(y) + tL
    m1r = lambda y: vL + fl + .414 * k * (y + 10)    # second stroke (light), right edge
    m1l = lambda y: m1r(y) - tm
    m2l = lambda y: vR - .45 * k * (y + 10)          # third stroke (heavy), left edge
    m2r = lambda y: m2l(y) + tM
    o4 = ln((S, 520), (vR + fl, -10))                # outer edge of the fourth stroke (light)
    i4 = lambda y: o4(y) - tr

    def meet(f, g, lo=-10, hi=520):
        for _ in range(60):
            m = (lo + hi) / 2
            if (f(m) - g(m)) * (f(lo) - g(lo)) > 0: lo = m
            else: hi = m
        return (f(lo), lo)
    apex = 490
    # Mono upright: each foot 16 wider on both sides after the narrowing to the cell (drawn here before it: the w is
    # condensed by .80 / hx), so that it sits dark on the baseline like the Mono Regular's
    e = 16 * p.hx / .80 if p.mono and not p.italic else 0
    c1, c2 = meet(i1, m1l), meet(m2r, i4)
    crotch = meet(m2l, m1r)
    s = Shape([(o1(520), 520), (i1(520), 520), c1, (m1l(apex), apex), (m2r(apex), apex), c2,
               (i4(520), 520), (o4(520), 520), (vR + fl + e, -10), (vR - e, -10), crotch, (vL + fl + e, -10), (vL - e, -10)])
    _tops(p, s, [(o1, i1), (i4, o4)])
    return s, p.v(46, 36, 48, 36), S, p.v(44, 34, 28, 22)


@glyph('y')
def y(p):
    W = p.v(440, 490, 426, 464)
    hl, hr = _hw(p)
    flat = p.v(40, 64, 38, 60)
    mx = W * .53
    # right arm: its outer edge runs through (W, 520) and the vertex, on past the baseline
    slope = (W - (mx + flat / 2)) / 530
    xr = lambda yy: W - slope * (520 - yy)
    yb = -128
    arm = poly((W - hr, 520), (W, 520), (xr(yb), yb), (xr(yb) - hr - p.v(14, 18, 14, 18), yb))
    left = _vee(W, hl, hr, flat, mx=mx)
    s = Shape(left, arm)
    br = p.ball * .92
    ax = xr(yb)
    bx, by = ax - p.v(172, 190, 166, 182) - getattr(p, 'hook', 0), -236 + br
    cr = on(bx, by, br, 25)
    inner_x = ax - hr - p.v(14, 18, 14, 18)
    tail = [(ax, yb),
            (ax - 32, -206, ax - 72, -236, ax - 120, -236),
            (bx + br * .7, -236, bx + br * .35, by - br, bx, by - br),
            *drop(bx, by, br, 270, -3.0 + 25 / 90),
            *_hook_inner(p, cr, (inner_x, yb), (slope, 1))]
    s.add(tail)
    _tops(p, s, _varms(W, hl, hr, flat, mx=mx))
    return s, p.v(48, 38, 48, 36), W, p.v(46, 36, 28, 22)


@glyph('x')
def x(p):
    W = p.v(432, 482, 412, 454)
    hl, hr = _hw(p)
    inset = 14
    thick = poly((inset, 520), (inset + hl, 520), (W, 0), (W - hl, 0))
    thin = poly((0, 0), (hr, 0), (W - inset, 520), (W - inset - hr, 520))
    s = Shape(thick, thin)
    if not p.italic:
        es = p.v(32, 24, 0, 0)
        kk = ln((inset, 520), (W - hl, 0)), ln((inset + hl, 520), (W, 0))
        nn = ln((0, 0), (W - inset - hr, 520)), ln((hr, 0), (W - inset, 520))
        for xl, xr in (kk, nn):
            _end(p, s, xl, xr, es, es)
            _end(p, s, xl, xr, es, es, y=0, up=True)
    return s, p.v(40, 30, 18, 14), W, p.v(40, 30, 18, 14)


@glyph('z')
def z(p):
    W = p.v(396, 436, 380, 416)
    th = p.v(48, 62, 44, 58)
    tip, drop = p.v(30, 36, 28, 34), p.v(150, 160, 146, 156)
    hd = p.v(112, 172, 108, 164)
    base, yt, yb = 40, 520 - drop, drop + 8              # the same hollow bracket as the capital beaks
    h = 520 - th - yt
    top = [(14, 520), (W - 8, 520), (W - 8, 520 - th), (14 + tip + base, 520 - th),
           (14 + tip + base * .48, 520 - th, 14 + tip + base * .10, yt + h * .54, 14 + tip, yt), (14, yt)]
    h = yb - th
    bot = [(0, 0), (W, 0), (W, yb), (W - tip, yb),
           (W - tip - base * .10, th + h * .54, W - tip - base * .48, th, W - tip - base, th), (0, th)]
    diag = poly((W - 8 - hd, 520 - th + 1), (W - 8, 520 - th + 1), (hd, th - 1), (0, th - 1))
    s = Shape(top, bot, diag)
    return s, p.v(40, 32, 30, 26), W, p.v(38, 32, 28, 24)


@glyph('k')
def k(p):
    S = p.S
    W = S + p.v(374, 384, 358, 366)      # outer corner of the leg's foot
    hl, hr = _hw(p)
    hl = hl - p.v(0, 8, 0, 8)
    ax1 = W - p.v(34, 30, 34, 30)        # right edge of the arm at the top
    y0 = p.v(170, 150, 170, 150)         # where the arm's lower edge leaves the stem
    m = (ax1 - S) / (520 - y0)           # run per unit rise
    arm_w = hr + p.v(10, 20, 20, 30)
    arm = poly((S - 4, y0 - 4 / m), (ax1, 520), (ax1 - arm_w, 520), (S - 4, y0 + (ax1 - arm_w - S + 4) * 0 + (520 - y0) - (ax1 - arm_w - S + 4) / m))
    jy = p.v(318, 322, 318, 322)
    jx = S + m * (jy - y0) - arm_w * .50
    top = (jx - hl * .56, jy - 6), (jx + hl * .44, jy + 40)
    leg = Shape(poly(top[0], top[1], (W, 0), (W - hl, 0)))
    edge = lambda yy: S + m * (yy - y0) - arm_w + 1
    leg.cut(poly((edge(150), 150), (edge(600), 600), (-200, 600), (-200, 150)))
    s = Shape(*ascender(p), arm, leg)
    if not p.italic:
        al = ln((ax1 - arm_w, 520), (ax1 - arm_w - m * 100, 420))
        _end(p, s, al, lambda yy: al(yy) + arm_w, 34, 28)
        _end(p, s, ln(top[0], (W - hl, 0)), ln(top[1], (W, 0)), 30, 22, y=0, up=True)
        feet(p, s, 0, rl=p.reach - 3, rr=p.reach - 8)
    return s, p.sb_st, W, p.v(30, 24, 24, 18)


def _barred(p, ch, y, over):
    """A letter crossed by a bar of the e's bar weight at height y, reaching `over` past its ink on each side."""
    s, lsb, ref, rsb = LC[ch](p)
    s = Shape(s) if not isinstance(s, Shape) else s
    x0, _, x1, _ = s.p.bounds
    t = getattr(p, 'bar', None) or p.v(58, 84, 56, 80)
    s.add(rect(x0 - over, y - t / 2, x1 + over, y + t / 2))
    return s.mapped(lambda x, yy: x + over, lambda x, yy: yy), lsb, ref + 2 * over, rsb


@glyph('ɨ')
def i_bar(p):
    """ɨ (2026-12-16): the i crossed at the middle of the x-height."""
    # the wider Mono italic i (flag +32, tail +40) takes 36 off each end, so the bar keeps its length
    return _barred(p, 'i', 300, p.v(46, 50, 44, 48) - (36 if p.mono and p.italic else 0))


@glyph('ʉ')
def u_bar(p):
    """ʉ (2026-12-16): the u crossed a little below the middle, past both stems."""
    return _barred(p, 'u', 250, p.v(40, 44, 38, 42))
