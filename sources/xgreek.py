"""Greek alphabet (monotonic), math variants. Lowercase Greek follows the unserifed academic
tradition (Porson/Didot), drawn with the same pen and weights as the Latin."""
import math
import numpy as np

import glyphs as G
import xcore as X
import xcompose
from xcore import reg, field, shift, mirror_x, mirror_y, rot180, scale, resample, bbox
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, Pen, stroke, empty,
                    keep_right, keep_left, keep_above, keep_below)
from glyphs import (foot, bracket, stem_with_flag, ring, dbowl, diag, dgw, c_stroke, hook_with_ball,
                    n_arch, ustem, userifs, beak, HS, vee)

F = lambda ch, p: field(ord(ch), p)

# capitals shared with Latin
for _g, _l in zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ', 'ABEZHIKMNOPTYX'):
    reg(ord(_g))((lambda l: (lambda p: F(l, p)))(_l))
reg(0x03BF)(lambda p: F('o', p))          # omicron
reg(0x03BA)(lambda p: field(0x0138, p))   # kappa = kra form
reg(0x2126)(lambda p: field(0x03A9, p))   # ohm sign
reg(0x2206)(lambda p: field(0x0394, p))   # increment
reg(0x212A)(lambda p: F('K', p))          # kelvin
reg(0x212B)(lambda p: xcompose.get(0x00C5, p))  # angstrom


def _pen(p, k=1.0):
    return Pen(p.S * k, p.C, angle=10, power=1.5)


# ------------------------------------------------------------------ capitals
@reg(0x0393)
def g_Gamma(p):
    S = p.SC
    sl, sr = 110, 110 + S
    f = U(ustem(p, sl, sr), rect(sl, p.cap - p.Hb, 510, p.cap), beak(p, 510, p.cap, 180, 'down', 'right'))
    # Join the cap and baseline feet exactly so both outside alignment edges stay level.
    return U(f, foot(p, sl - 56, sr, y=p.cap, top=True), foot(p, sl - 70, sr + 80))


@reg(0x0394)
def g_Delta(p):
    flat = 26
    L = HS.by_left((300 - flat / 2, p.cap + 8), (56, 0), p.HC * 1.2)
    # thin left side: its LEFT edge is outer; thick right side
    left = I(diag(300 - 12, p.cap + 8, 64, 0, p.HC * 1.25), keep_below(p.cap + 8))
    right = I(diag(300 + 12, p.cap + 8, 540, 0, p.SC * 0.96), keep_below(p.cap + 8))
    base = rect(44, 0, 556, p.Hb + 10)
    f = U(left, right, base)
    return I(f, keep_above(0), keep_right(40), keep_left(560))


@reg(0x0398)
def g_Theta(p):
    o = F('O', p)
    bh = p.C * 1.15                                  # a bar inside a closed bowl: the bowl's thin weight
    b = rect(190, 350 - bh / 2, 410, 350 + bh / 2)
    # The serif end blocks crowd the side counter in light faces; a plain bar
    # keeps those clearances open while preserving the Bold construction.
    return U(o, b)


@reg(0x039B)
def g_Lambda(p):
    apex_x = 300
    left = diag(88, 0, apex_x - 16, p.cap, dgw(70, 0, 300, p.cap, p.HC * 1.2), ylo=0, yhi=p.cap)
    right = diag(apex_x - 30, p.cap, 512, 0, dgw(300, p.cap, 512, 0, p.SC * 1.08), ylo=0, yhi=p.cap)
    f = I(U(left, right), keep_below(p.cap + 4))
    right_foot_start = 428 if p.bold else 398
    return bracket(p, f, foot(p, 36, 190), foot(p, right_foot_start, 566), k=p.k * 0.7)


@reg(0x039E)
def g_Xi(p):
    top = rect(90, p.cap - p.Hb, 510, p.cap)
    bot = rect(80, 0, 520, p.Hb + 6)
    mid = rect(170, 340, 430, 340 + p.Hb)
    upright_extend = 25 if p.bold else 50
    upright_width = 0.7 if p.bold else 0.8
    f = U(top, bot, mid, beak(p, 90, p.cap, 150, 'down', 'left'), beak(p, 510, p.cap, 150, 'down', 'right'),
          beak(p, 80, 0, 160, 'up', 'left'), beak(p, 520, 0, 160, 'up', 'right'))
    f = U(f, rect(170, 340 - upright_extend, 170 + p.T * upright_width, 340 + p.Hb + upright_extend),
          rect(430 - p.T * upright_width, 340 - upright_extend, 430, 340 + p.Hb + upright_extend))
    return f


@reg(0x03A0)
def g_Pi(p):
    S = p.SC * 0.96
    l0, l1 = 86, 86 + S
    r1 = 514
    r0 = r1 - S
    f = U(ustem(p, l0, l1), ustem(p, r0, r1), rect(l0, p.cap - p.Hb, r1, p.cap))
    f = bracket(p, f, foot(p, l0 - 48, r1 + 48, y=p.cap, top=True), foot(p, l0 - 48, l1 + 40),
                foot(p, r0 - 40, r1 + 48))
    # The smooth union at the cap serif can swell above the flat cap line.
    return I(f, keep_below(p.cap))


@reg(0x03A3)
def g_Sigma(p):
    top = rect(80, p.cap - p.Hb, 500, p.cap)
    bot = rect(70, 0, 520, p.Hb + 6)
    d1 = diag(100, p.cap - 10, 330, 350, p.SC * 0.95, ylo=340, yhi=p.cap - 10)
    d2 = diag(330, 350, 96, p.Hb, p.SC * 0.95, ylo=p.Hb / 2, yhi=360)
    join = p.SC * 0.22
    upper = SU(top, d1, join)
    lower = SU(bot, d2, join)
    f = U(upper, lower, d1, d2, beak(p, 500, p.cap, 170, 'down', 'right'), beak(p, 520, 0, 180, 'up', 'right'))
    return I(f, keep_right(60))


@reg(0x03A6)
def g_Phi(p):
    S = p.SC
    st = rect(300 - S / 2, 0, 300 + S / 2, p.cap)
    sidewall = S * (0.82 if p.bold and not p.prop else 0.95)
    o = ring(300, 350, 250, 215, sidewall, p.C, rot=0)
    f = U(st, o)
    return bracket(p, f, foot(p, 300 - S / 2 - 90, 300 + S / 2 + 90, y=p.cap, top=True),
                   foot(p, 300 - S / 2 - 90, 300 + S / 2 + 90))


@reg(0x03A8)
def g_Psi(p):
    S = p.SC
    st = rect(300 - S / 2, 0, 300 + S / 2, p.cap)
    cup = stroke([(100, p.cap, -90), (130, 420, -70), (300, 250, 0), (470, 420, 70), (500, p.cap, 90)],
                 p.penU, widths=[p.HC * (0.8 if p.bold else 1.4), None,
                                p.C, None, p.HC * (0.8 if p.bold else 1.4)])
    f = U(st, I(cup, keep_below(p.cap)))
    inset = 8 if p.bold else 32
    return bracket(p, f, foot(p, 300 - S / 2 - inset, 300 + S / 2 + inset, y=p.cap, top=True),
                   foot(p, 300 - S / 2 - 100, 300 + S / 2 + 100),
                   foot(p, 40, 150 if p.bold else 160, y=p.cap, top=True),
                   foot(p, 450 if p.bold else 440, 560, y=p.cap, top=True), k=p.k * 0.7)


@reg(0x03A9)
def g_Omega(p):
    S = p.SC
    pen = p.penU
    wt = pen.width(0) + 2
    nodes = [(196, p.Hb + 2, 110), (80 + S / 2, 380, 90), (300, p.cap + p.o - wt / 2, 0),
             (520 - S / 2, 380, -90), (404, p.Hb + 2, -110)]
    arc = stroke(nodes, pen, widths=[p.HC * 1.3, S, wt, S, p.HC * 1.3])
    # In the heavy cuts, narrow the inner ends of the foot slabs so they do not
    # crowd the descending arch where it turns into the feet. Keep the outside
    # edges and the high inner arch fixed.
    foot_inner = 232 if p.bold else 250
    left_foot = rect(60, 0, foot_inner, p.Hb + 4)
    right_foot = rect(600 - foot_inner, 0, 540, p.Hb + 4)
    join_k = 0.35 * p.k
    f = SU(SU(arc, left_foot, join_k), right_foot, join_k)
    return U(f, beak(p, 60, 0, 90, 'up', 'left'), beak(p, 540, 0, 90, 'up', 'right'))


# ------------------------------------------------------------------ lowercase
@reg(0x03B1)
def g_alpha(p, lower_join_factor=1.0, bold_counter_open=True):
    S = p.S
    o = ring(250, p.xh / 2, 182, p.xh / 2 + p.o,
             S * p.rnd - (10 if p.bold and bold_counter_open else 0), p.C)
    st = stroke([(452, p.xh + 6, -96), (440, 220, -88), (468, 40, -60), (540, 6, -8)], _pen(p),
                widths=[S * 0.9, S * 0.95, S * 0.85 * lower_join_factor, p.C])
    return U(o, I(st, keep_below(p.xh + 6)))


@reg(0x03B2)
def g_beta(p, upper_waist=0.0):
    S = p.S
    sl = 108
    if p.bold and upper_waist > 0:
        # Extend only the lower edge of the upper counter toward the waist; its top edge,
        # outside bowl, lower counter, and descender stay fixed. Default calls keep ring().
        cy, ry = 560, 190 + p.o
        up = D(ellipse(272, cy, 164, ry),
               ellipse(272, cy - upper_waist / 2, 164 - S,
                       ry - p.C + upper_waist / 2, 2.1, 0))
    else:
        up = ring(272, 560, 164, 190 + p.o, S, p.C, rot=0)
    lo = ring(296, 200, 196, 200 + p.o, S * p.rnd, p.C, rot=0)
    lo = D(lo, I(rect(100, 300, 300, 420), keep_left(250)))
    st = rect(sl, p.desc, sl + S, 560)
    return U(up, lo, st)


@reg(0x03B3)
def g_gamma(p, ipa_bold_loop=False, rams_horn=False):
    S = p.S
    pen = _pen(p)
    nodes = ([(96, p.xh, -62), (212, 300, -64), (300, 78, -70), (312, -62, -90)]
             if rams_horn else
             [(96, p.xh, -62), (200, 300, -64), (300, 40, -80), (306, -90, -90)])
    left = stroke(nodes, pen, widths=[S * 0.9, S * 0.8, p.C * 1.3, S * 0.6])
    if ipa_bold_loop and p.bold:
        # Give the IPA gamma a vertical Bold loop and carry its right neck into the loop.
        right = diag(498, p.xh, 316, -54, p.HC * 1.15, ylo=-54, yhi=p.xh)
        loop = ring(300, -150, 100, 120, 64, 72, rot=0)
    elif rams_horn and p.bold:
        # The IPA ram's horn has a more generous, lighter counter than gamma.
        right = diag(498, p.xh, 324, -30, p.HC * 1.12, ylo=-30, yhi=p.xh)
        loop = ring(300, -150, 126, 134, 64, 72, rot=0)
    else:
        right = diag(498, p.xh, 316, -40, p.HC * 1.15, ylo=-40, yhi=p.xh)
        loop = ring(300, -150, 64, 92, p.C * 1.4, p.C * (0.82 if p.bold else 1.1), rot=0)
    return U(I(left, keep_below(p.xh)), right, I(loop, keep_below(-40)))


@reg(0x03B4)
def g_delta(p):
    S = p.S
    o = ring(300, 240, 204, 240 + p.o, S * p.rnd, p.C)
    hook = stroke([(196, 440, 124), (170, 580, 80), (300, p.asc + p.o - p.C / 2 - 4, 0), (452, 670, -40)],
                  _pen(p), widths=[S * 0.75, S * 0.85, p.C + 4, p.C])
    hook = SU(hook, circle(440, 660, p.ball * 0.9), p.k)
    return U(o, I(hook, keep_above(400)))


@reg(0x03B5)
def g_epsilon(p):
    S = p.S
    pen = _pen(p)
    wt = pen.width(0) + 2
    if p.bold:
        wt *= 0.68
    nodes = [(450, p.xh - 92, 104), (300, p.xh + p.o - wt / 2, 180), (160, p.xh - 120, -90),
             (290, 272, -10), (370, 270, 0)]
    up = stroke(nodes, pen, widths=[p.C, wt, S * 0.85, p.C * 1.1, p.C])
    lo = stroke([(300, 272, 190), (118 + S / 2, 140, -90), (300, -p.o + wt / 2, 0), (470, 88, 44)], pen,
                widths=[p.C * 1.1, S, wt, p.C * 1.05])
    return U(SU(up, circle(440, p.xh - 108, p.ball * 0.9), p.k), lo)


reg(0x025B)(lambda p: field(0x03B5, p))   # latin open e
reg(0x025C)(lambda p: mirror_x(field(0x03B5, p)))


@reg(0x03B6)
def g_zeta(p):
    S = p.S
    top = rect(150, p.asc - p.Hb, 470, p.asc)
    nodes = [(450, p.asc - 30, -132), (180, 330, -100), (210, 40, -30), (380, -20, -10), (440, -110, -110),
             (360, -210, 200)]
    st = stroke(nodes, _pen(p), widths=[p.HC * 1.3, S, S * 0.6, p.C, S * 0.7, p.C])
    return U(top, st)


@reg(0x03B7)
def g_eta(p):
    S = p.S
    sl, sr = 98, 98 + S
    rr = 492
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    right = rect(rl, p.desc, rr, p.xh - 210)
    arch = n_arch(p, sl, sr, rl, rr, shoulder=238 if p.bold else 220)
    return U(left, arch, right)


@reg(0x03B8)
def g_theta(p):
    S = p.S
    r = ring(300, p.asc / 2, 196, p.asc / 2 + p.o, S * p.rnd, p.C, rot=0)
    bh = p.C * (0.90 if p.bold else 1.05)             # open both counter poles in the heavy cut
    return U(r, rect(130, p.asc / 2 - bh / 2, 470, p.asc / 2 + bh / 2))


@reg(0x03B9)
def g_iota(p):
    S = p.S
    sl = 250
    st = rect(sl, 160, sl + S, p.xh)
    tip_angle = 28 if p.bold else 52
    tip_width = p.C if p.bold else p.C * 1.1
    tail = stroke([(sl + S / 2, 170, -90), (sl + S / 2 + 120, p.C / 2 - p.o + 4, 0), (470, 70, tip_angle)], p.pen,
                  widths=[S, None, tip_width])
    return U(st, tail)


@reg(0x03BB)
def g_lambda(p):
    S = p.S
    d1 = diag(150, p.asc, 496, 0, S * 0.95, ylo=0, yhi=p.asc)
    d2 = diag(308, 390, 96, 0, p.HC * 1.15, ylo=0, yhi=400)
    top = stroke([(80, p.asc - 40, 30), (150, p.asc - 6, 0), (200, p.asc - 40, -60)], _pen(p),
                 widths=[p.C, p.C * 1.2, S * 0.9])
    return U(I(d1, keep_below(p.asc - 30)), d2, top)


@reg(0x03BC)
def g_mu(p):
    S = p.S
    end_factor = 0.56 if p.bold or p.italic else 0.62
    if p.italic:
        import xitalic
        u = xitalic.i_u(p, bowl_end_factor=end_factor)
    elif p.bold:
        u = G.g_u(p, bowl_end_factor=end_factor)
        # The Mono Bold cell recentres this topology 3 units left, retaining its
        # established left bearing after the changed union at the bowl contact.
        if not p.prop:
            u = shift(u, -3, 0)
    else:
        u = F('u', p)
    return U(u, rect(98 + 3 * 0 - 3, p.desc, 98 + S - 3, 220))


@reg(0x03BD)
def g_nu(p):
    S = p.S
    # Ease the heavy left-arm turn as it arrives at the foot: carry a little more
    # weight into the terminal and finish it nearer the baseline, so Bold Italic
    # does not acquire the uneven clipped end seen in the unmodified stroke.
    left_end_y = -2 if p.bold else -8
    left_end_angle = -70 if p.bold else -74
    left_end_weight = 0.78 if p.bold else 0.7
    left = stroke([(104, p.xh, -70), (220, 240, -66), (300, left_end_y, left_end_angle)], _pen(p),
                  widths=[S * 0.95, S * 0.95, S * left_end_weight])
    right = stroke([(300, -8, 66), (440, 300, 72), (492, p.xh, 84)], _pen(p), widths=[p.HC, p.HC * 1.1, p.HC * 1.4])
    return I(U(left, right), keep_above(-8), keep_below(p.xh))


@reg(0x03BE)
def g_xi(p):
    S = p.S
    top = rect(160, p.asc - p.Hb, 460, p.asc)
    up = stroke([(420, p.asc - 40, -150), (210, 600, -110), (300, 430, -10), (380, 420, 0)], _pen(p),
                widths=[p.HC * 1.2, S * 0.85, p.C, p.C])
    lo = stroke([(370, 420, 190), (170, 250, -100), (240, 30, -20), (400, -20, -20), (430, -110, -120),
                 (360, -210, 200)], _pen(p), widths=[p.C, S, p.C * 1.2, p.C, S * 0.7, p.C])
    return U(top, up, lo)


@reg(0x03C0)
def g_pi(p):
    S = p.S
    spread = 16 if p.bold else 0
    bar = stroke([(70, p.xh - 70, 60), (140, p.xh - p.Hb / 2, 10), (540, p.xh - p.Hb / 2, 0)], _pen(p),
                 widths=[p.C, p.Hb, p.Hb])
    l = rect(168 - spread, 0, 168 + S - spread, p.xh - 10)
    r = stroke([(400 + spread, p.xh - 10, -90), (400 + spread, 110, -90),
                (450 + spread, 6, -30), (520 + spread, 30, 40)], _pen(p),
               widths=[S, S, S * 0.7, p.C])
    return U(bar, l, r)


@reg(0x03C1)
def g_rho(p):
    S = p.S
    cy = p.xh / 2
    expand = 16 if p.bold else 0
    outer = ellipse(310, cy, 200, cy + p.o, 2.1)
    inner = ellipse(310 + expand, cy, 200 - S * p.rnd + expand,
                    cy + p.o - p.C, 2.1, 8)
    o = D(outer, inner)
    st = rect(110, p.desc, 110 + S, p.xh / 2)
    return U(o, st)


@reg(0x03C2)
def g_finalsigma(p):
    S = p.S
    wt = p.pen.width(0) + 4
    turn = -25 if p.bold else -10
    nodes = [(470, p.xh - 96, 104), (310, p.xh + p.o - wt / 2, 180), (120 + S / 2, 270, -90),
             (300, 60, turn), (430, -40, -70), (360, -190, 220)]
    f = stroke(nodes, p.pen, widths=[p.C, wt, S, p.C * 1.3, S * 0.7, p.C])
    return SU(f, circle(452, p.xh - 112, p.ball), p.k)


@reg(0x03C3)
def g_sigma(p):
    S = p.S
    o = ring(270, 250, 186, 250 + p.o, S * p.rnd, p.C)
    o = D(o, rect(330, 380, 560, 600, r=28))
    bar = rect(260, p.xh - p.Hb, 548, p.xh)
    return U(o, bar)


@reg(0x03C4)
def g_tau(p):
    S = p.S
    bar = stroke([(66, p.xh - 70, 60), (140, p.xh - p.Hb / 2, 10), (530, p.xh - p.Hb / 2, 0)], _pen(p),
                 widths=[p.C, p.Hb, p.Hb])
    st = rect(250, 160, 250 + S, p.xh)
    tip_angle = 28 if p.bold else 52
    tip_width = p.C if p.bold else p.C * 1.1
    mid_angle = -12 if p.bold else 0
    tail = stroke([(250 + S / 2, 170, -90), (250 + S / 2 + 120, p.C / 2 - p.o + 4, mid_angle), (470, 70, tip_angle)], p.pen,
                  widths=[S, None, tip_width])
    return U(bar, st, tail)


@reg(0x03C5)
def g_upsilon(p):
    S = p.S
    right_turn = 72 if p.bold else 90
    nodes = [(80, p.xh - 50, 40), (140 + S / 2 - 20, p.xh - 20, -80), (140 + S / 2, 200, -90),
             (300, -p.o + p.C / 2 + 4, 0), (500 - S * 0.45, 260, right_turn), (480, p.xh, 104)]
    return stroke(nodes, _pen(p), widths=[p.C, S * 0.9, S, None, S * 0.9, S * 0.8])


@reg(0x03C6)
def g_phi(p, left_tip_angle=None):
    S = p.S
    if left_tip_angle is None:
        left_tip_angle = 128 if p.bold and p.italic else 124
    # one stroke: a small hook at the top left, round the bottom, up the right side, over the top in
    # a wide arc and down the middle, where it becomes the stem
    S = S * p.dn                                     # density relief: two strokes and a stem in one cell
    pen = _pen(p, p.dn)
    wt = pen.width(0) + 2
    # The loop is laid out on an ellipse, a node every 45 degrees with the exact tangent, and the
    # pen model sets the weights (as in the o): thick sides, thin top and bottom. Hand-placed nodes
    # with hand-set widths made the inside of the curve wobble.
    cx, cy = 300, p.xh / 2
    rx = 205 - S / 2
    ry = p.xh / 2 + p.o - wt / 2

    def at(deg):
        a = math.radians(deg)
        tang = math.degrees(math.atan2(ry * math.cos(a), -rx * math.sin(a)))   # exact ellipse tangent
        return (cx + rx * math.cos(a), cy + ry * math.sin(a), tang)
    loop = stroke([at(left_tip_angle), at(180), at(225), at(270), at(315), at(360), at(45), at(90)], pen,
                  widths=[p.C, None, None, None, None, None, None, None])
    # the stem is straight and meets the loop's top (the loop's last stretch ends inside it)
    # (the top follows the loop's outer curve: the stem becomes part of the loop's top)
    st = U(rect(300 - S / 2, p.desc, 300 + S / 2, cy + 3),
           I(rect(300 - S / 2, cy, 300 + S / 2, p.xh + 40), ellipse(cx, cy, 205, p.xh / 2 + p.o)))
    return U(loop, st)


@reg(0x03C7)
def g_chi(p):
    S = p.S
    def diagonal(x0, y0, x1, y1, width, center_factor):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        ex, ey = ux * 80, uy * 80
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        nodes = [(x0 - ex, y0 - ey, math.degrees(math.atan2(dy, dx))),
                 (cx - ux * 60, cy - uy * 60, math.degrees(math.atan2(dy, dx))),
                 (cx, cy, math.degrees(math.atan2(dy, dx))),
                 (cx + ux * 60, cy + uy * 60, math.degrees(math.atan2(dy, dx))),
                 (x1 + ex, y1 + ey, math.degrees(math.atan2(dy, dx)))]
        f = stroke(nodes, p.pen, widths=[width, width, width * center_factor, width, width])
        return I(f, keep_above(p.desc), keep_below(p.xh))

    if p.bold:
        a = diag(110, p.xh, 490, p.desc, S * 0.95, ylo=p.desc, yhi=p.xh)
        # Let the thinner rising stroke yield at the crossing; retain both outer arms and clipped ends.
        b = diagonal(110, p.desc, 490, p.xh, p.HC * 1.05, 0.72)
    else:
        a = diag(110, p.xh, 490, p.desc, S * 0.95, ylo=p.desc, yhi=p.xh)
        b = diag(110, p.desc, 490, p.xh, p.HC * 1.05, ylo=p.desc, yhi=p.xh)
    return U(a, b)


@reg(0x03C8)
def g_psi(p):
    S = p.S
    spread = 24 if p.bold else 0
    cup = stroke([(100, p.xh, -96), (120 - spread, 200, -80), (300, 40, 0), (480 + spread, 200, 80), (500, p.xh, 96)], _pen(p),
                 widths=[S * 0.8, S * 0.9, p.C, S * 0.9, S * 0.8])
    st = rect(300 - S / 2, p.desc, 300 + S / 2, p.asc)
    return U(cup, st)


@reg(0x03C9)
def g_omega(p):
    S = p.S * 0.86
    pen = Pen(S, p.C, angle=10, power=1.5)
    inner_turn = 78 if p.bold else 90
    l = stroke([(150, p.xh, -110), (60 + S / 2, 220, -90), (180, -p.o + p.C / 2 + 2, 0), (300 - S * 0.0, 220, inner_turn)],
               pen, widths=[S * 0.7, S, None, p.C * 1.3])
    r = stroke([(300, 220, -inner_turn), (420, -p.o + p.C / 2 + 2, 0), (540 - S / 2, 220, 90), (450, p.xh, 110)],
               pen, widths=[p.C * 1.3, None, S, S * 0.7])
    return U(l, r, rect(300 - p.C * 0.65, 150, 300 + p.C * 0.65, 300))


# variants used in mathematics
@reg(0x03D1)
def g_thetasym(p):
    """Script theta: a u-shaped left stroke rises on the right into a tall loop, which curls back
    over the top and comes down to cross the right side as a horizontal stroke."""
    S = p.S
    pen = _pen(p, 0.9)
    wt = pen.width(0) + 2
    lower_turn = -45 if p.bold else -30
    nodes = [(118, 404, -64), (178, 120, -84), (270, -p.o + wt / 2, 0), (408, 200, 82), (432, 520, 90),
             (346, p.asc + p.o - wt / 2, 180), (248, 560, -92), (300, 404, lower_turn), (410, 380, 0), (540, 380, 0)]
    return stroke(nodes, pen, widths=[p.C, S * 0.82, wt, S * 0.88, S * 0.85, wt, S * 0.7, p.C * 1.1, p.C, p.C])


@reg(0x03D5)
def g_phisym(p):
    S = p.S
    # Bold: a stem as wide as the loop's counter would split it into two slivers; the loop is wider,
    # its walls and the stem lighter, so each half of the counter stays about a stem's width wide
    rx, th, sw = (226, S * 0.8, S * 0.30) if p.bold else (200, S * 0.9, S * 0.42)
    r = ring(300, p.xh / 2, rx, p.xh / 2 + p.o, th, p.C, rot=0)
    st = rect(300 - sw, p.desc, 300 + sw, p.asc)
    return U(r, st)


@reg(0x03D6)
def g_pisym(p):
    om = field(0x03C9, p)
    bar = rect(60, p.xh - p.Hb, 540, p.xh)
    return U(I(om, keep_below(p.xh - p.Hb / 2)), bar)


@reg(0x03F1)
def g_rhosym(p):
    S = p.S
    o = ring(310, p.xh / 2, 200, p.xh / 2 + p.o, S * p.rnd, p.C)
    root_width = S * (0.9 if p.bold else 1.0)
    tail = stroke([(110 + S / 2, p.xh / 2, -90), (180, -60, -60), (360, -110, -10), (480, -150, -20)], _pen(p),
                  widths=[root_width, S * 0.8, p.C * 1.2, p.C])
    return U(o, tail)


@reg(0x03F5)
def g_lunateepsilon(p):
    S = p.S
    c = c_stroke(p, 318, p.xh + p.o, -p.o, 96, 470, 496, S=S * p.rnd, ball=False)
    arm = p.Hb * (0.82 if p.bold else 1.0)
    return U(c, rect(120, p.xh / 2 - arm / 2, 400, p.xh / 2 + arm / 2))


reg(0x03F6)(lambda p: mirror_x(field(0x03F5, p)))
reg(0x03D0)(lambda p: field(0x03B2, p))
@reg(0x0263)                             # latin gamma
def g_latin_gamma(p):
    if p.bold:
        return g_gamma(p, ipa_bold_loop=True)
    return field(0x03B3, p)
@reg(0x0278)   # latin phi
def g_lphi(p):
    tip = 136 if p.bold and p.italic else 124
    return g_phi(p, left_tip_angle=tip)
# U+03DC digamma removed: it was a copy of F with no lowercase partner (case_mapping)

# ------------------------------------------------------------------ tonos capitals
def _tonos_cap(cp, base, accent_dx=0, accent_dy=0):
    def fn(p):
        f = field(base, p)
        b = bbox(f)
        g = resample(f, 0.86, 1.0, b[2], 0, min(b[2] + 20, 588), 0)
        acc = X.mark_field(0x0301, p, True)
        return U(g, shift(acc, 60 - 300 + accent_dx, p.cap - 20 + accent_dy))
    reg(cp)(fn)


_tonos_cap(0x0386, 0x0391, -30)
_tonos_cap(0x0388, 0x0395, -50)
_tonos_cap(0x0389, 0x0397, -50)
_tonos_cap(0x038A, 0x0399, accent_dy=50)
_tonos_cap(0x038E, 0x03A5, -50)
for _cp, _b in ((0x038C, 0x039F), (0x038F, 0x03A9)):
    _tonos_cap(_cp, _b)
reg(0x0387)(lambda p: field(0x00B7, p))   # ano teleia
reg(0x037E)(lambda p: F(';', p))          # greek question mark
@reg(0x0384)
def g_tonos_spacing(p):
    # The spacing tonos has more room than the combining acute. Pare only
    # the broad upper end in bold, keeping the lower tip and rise fixed.
    acute = X.m_acute(p, bold_top_factor=0.92 if p.bold else 1.0)
    return shift(acute, 0, p.xh + X.TOP_GAP_LC)


@reg(0x0385)
def g_dialytikatonos(p):
    y = p.xh + X.TOP_GAP_LC
    dots = X.mark_field(0x0308, p)
    acute = X.mark_field(0x0301, p)
    dot_bounds = bbox(dots)
    return U(shift(dots, 0, y), shift(acute, 0, y + dot_bounds[3] + 115))


@reg(0x0391)
def g_Alpha(p):
    """Open the lower right counter of Bold Greek Alpha without changing Latin A."""
    f = G.g_A(p)
    if p.bold:
        # Taper a local relief into the inner edge of the right leg. It ends
        # before the crossbar and leaves the foot slab and outer wedge intact.
        f = D(f, poly([(250, 60), (455, 60), (400, 160), (300, 186), (250, 186)]))
    return f
