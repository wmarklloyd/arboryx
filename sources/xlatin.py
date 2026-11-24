"""Extended Latin letters, Latin-1 symbols, IPA subset, spacing modifiers, superscripts."""
import math
import numpy as np
from scipy.ndimage import minimum_filter1d

import glyphs as G
import xcore as X
import xcompose
from xcore import reg, field, shift, mirror_x, mirror_y, rot180, scale, resample, bbox
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, Pen, stroke, empty,
                    keep_right, keep_left, keep_above, keep_below, stroke_end)
from glyphs import (foot, bracket, stem_with_flag, ring, dbowl, diag, dgw, c_stroke, hook_with_ball,
                    n_arch, ustem, userifs, beak, HS, vee, period_dot)

F = lambda ch, p: field(ord(ch), p)


# ------------------------------------------------------------------ helpers
def squeeze(f, sx, x0, x1, dil):
    """Compress horizontally into x0..x1, then thicken vertical strokes by `dil` units each side."""
    b = bbox(f)
    g = resample(f, sx, 1.0, b[0], 0, x0, 0)
    if dil > 0:
        g = minimum_filter1d(g, size=int(2 * dil + 1), axis=1)
    return g


def small_bold(p, k):
    """Extra weight for scaled-down forms (small sizes need relatively heavier strokes). Bold is
    already heavy: the same addition there closes small counters and joins balls to bowls."""
    return p.SC * k * (0.55 if p.bold else 1.0)


def sup(f, p, base_y=318, s=0.6, cx=300):
    """Superior (raised, scaled, emboldened) version of a field whose baseline is y=0."""
    return scale(f, s, 300, 0, cx, base_y, embolden=small_bold(p, 0.075))


def inf(f, p, base_y=-150, s=0.6, cx=300):
    return scale(f, s, 300, 0, cx, base_y, embolden=small_bold(p, 0.075))


def smallcap(f, p):
    s = (p.xh + 8) / p.cap
    return scale(f, s, 300, 0, 300, 0, embolden=(p.S - s * p.SC) / 2)


def bar(p, x0, x1, y, t=None):
    t = p.Hb if t is None else t
    return rect(x0, y - t / 2, x1, y + t / 2)


# ------------------------------------------------------------------ special decompositions
def _sp(cp, base, marks, **ov):
    xcompose.SPECIAL[cp] = {'parts': (base, marks), 'ov': ov}


# Latvian/Livonian: comma below (not cedilla); g takes a turned comma above
for _cp, _b in ((0x0122, 'G'), (0x0136, 'K'), (0x0137, 'k'), (0x013B, 'L'), (0x013C, 'l'),
                (0x0145, 'N'), (0x0146, 'n'), (0x0156, 'R'), (0x0157, 'r')):
    _sp(_cp, ord(_b), [0x0326])
_sp(0x0123, ord('g'), [0x0313])


# apostrophe-style caron on d, l, t, L
def _caronalt(cp, base, x, y):
    def fn(p):
        f = field(ord(base), p)
        m = X.m_caronalt(p)
        # heavier stems and the italic's slanted head crowd the apostrophe: stand it further right
        dx = ((22 if p.bold else 0) + (10 if p.italic else 0)) if x < 500 else 0   # ď: already at the cell edge
        return U(f, shift(m, x + dx - 300, y))
    reg(cp)(fn)


_caronalt(0x010F, 'd', 566, 586)
_caronalt(0x013E, 'l', 420, 590)
_caronalt(0x0165, 't', 372, 536)
_caronalt(0x013D, 'L', 330, 540)


# ------------------------------------------------------------------ Latin-1 punctuation & symbols
@reg(0x00A1)
def g_exclamdown(p):
    return rot180(F('!', p), 262)


@reg(0x00BF)
def g_questiondown(p):
    return rot180(F('?', p), 262)


@reg(0x00A2)
def g_cent(p):
    c = F('c', p)
    return U(c, rect(312 - p.OP * 0.34, -90, 312 + p.OP * 0.34, p.xh + 90))


@reg(0x00A3)
def g_sterling(p):
    S = p.SC
    pen = p.penU
    wt = pen.width(0)
    nodes = [(466, p.cap - 132, 98), (352, p.cap + p.o - wt / 2, 180), (240, p.cap - 150, -90),
             (236, 130, -92), (234, p.Hb * 0.5, -90)]       # the stem runs straight into the base
    st = stroke(nodes, pen, widths=[p.C, wt, S, S, S])
    st = I(st, keep_above(0))
    st = SU(st, circle(450, p.cap - 150, p.ball), p.k)
    base = rect(110, 0, 506, p.Hb + 8)
    xbar = rect(120, 320, 410, 320 + p.Hb)
    return U(SU(st, base, 16), xbar, G.beak(p, 506, 0, 120, "up", "right"))


@reg(0x00A4)
def g_currency(p):
    w = p.OP * 0.85
    c = (300, p.ma)
    r = ring(c[0], c[1], 150, 150, w, w, n=2, rot=0)
    f = r
    for a in (45, 135, 225, 315):
        aa = math.radians(a)
        f = U(f, line(c[0] + 130 * math.cos(aa), c[1] + 130 * math.sin(aa),
                      c[0] + 220 * math.cos(aa), c[1] + 220 * math.sin(aa), w))
    return f


@reg(0x00A5)
def g_yen(p):
    y = F('Y', p)
    return U(y, bar(p, 130, 470, 250), bar(p, 130, 470, 160))


@reg(0x00A6)
def g_brokenbar(p):
    w = p.OP
    return U(rect(300 - w / 2, p.desc, 300 + w / 2, p.ma - 60), rect(300 - w / 2, p.ma + 60, 300 + w / 2, p.asc + 40))


@reg(0x00A7)
def g_section(p):
    S = p.S
    wt = p.pen.width(0) + 2
    nodes = [(444, 604, 96), (300, 724 - wt / 2, 180), (156 + S * 0.4, 606, -90), (300, 470, -22),
             (454 - S * 0.42, 330, -90), (330, 190, -160)]
    a = stroke(nodes, p.pen, widths=[p.C, wt, S * 0.85, S * 0.8, S * 0.85, p.C * 1.2])
    a = SU(a, circle(426, 596, p.ball * 0.85), p.k)
    return U(a, rot180(a, 332))


def _spacing_mark(cp, mark_cp, y=None, case=False):
    def fn(p):
        m = X.mark_field(mark_cp, p, case)
        yy = (p.xh + X.TOP_GAP_LC) if y is None else y
        return shift(m, 0, yy)
    reg(cp)(fn)


_spacing_mark(0x00A8, 0x0308)
_spacing_mark(0x00AF, 0x0304)
_spacing_mark(0x00B4, 0x0301)
_spacing_mark(0x02C6, 0x0302)
_spacing_mark(0x02C7, 0x030C)
_spacing_mark(0x02D8, 0x0306)
_spacing_mark(0x02D9, 0x0307)
_spacing_mark(0x02DA, 0x030A)
_spacing_mark(0x02DC, 0x0303)
_spacing_mark(0x02DD, 0x030B)
_spacing_mark(0x02C9, 0x0304)


@reg(0x00B8)
def g_cedilla_sp(p):
    return X.m_cedilla(p)


@reg(0x02DB)
def g_ogonek_sp(p):
    return X.m_ogonek(p)


def _circled_letter(ch, p):
    w = p.OP * 0.72
    r = ring(300, 330, 266, 300, w * 1.05, w * 0.95, n=2, rot=0)
    inner = scale(F(ch, p), 0.5, 300, 350, 300, 330, embolden=small_bold(p, 0.05))
    return U(r, inner)


@reg(0x00A9)
def g_copyright(p):
    return _circled_letter('C', p)


@reg(0x00AE)
def g_registered(p):
    return _circled_letter('R', p)


@reg(0x2117)
def g_published(p):
    return _circled_letter('P', p)


@reg(0x00AA)
def g_ordfeminine(p):
    a = sup(F('a', p), p, base_y=352, s=0.58)
    return U(a, _ord_bar(p))


@reg(0x00BA)
def g_ordmasculine(p):
    o = sup(F('o', p), p, base_y=352, s=0.58)
    return U(o, _ord_bar(p))


def _ord_bar(p, base_y=352):
    """The underline of ª º: clear of the letter by a gap that survives at text sizes."""
    t = p.Hb * 0.8
    top = base_y - 44
    return rect(170, top - t, 430, top)


def _chev(p, x, y, w, h, left=True, sz=1.0):
    t = p.OP * 0.82
    if left:
        a = line(x + w, y + h, x, y, t)
        b = line(x, y, x + w, y - h, t)
    else:
        a = line(x - w, y + h, x, y, t)
        b = line(x, y, x - w, y - h, t)
    return U(a, b, circle(x, y, t * 0.5))


@reg(0x00AB)
def g_guillemetleft(p):
    y = p.xh / 2
    return U(_chev(p, 150, y, 120, 140), _chev(p, 320, y, 120, 140))


@reg(0x00BB)
def g_guillemetright(p):
    return mirror_x(g_guillemetleft(p))


@reg(0x2039)
def g_guilsinglleft(p):
    return _chev(p, 236, p.xh / 2, 130, 150)


@reg(0x203A)
def g_guilsinglright(p):
    return mirror_x(g_guilsinglleft(p))


@reg(0x00AC)
def g_logicalnot(p):
    w = p.OP
    return U(rect(90, p.ma + 40 - w / 2, 510, p.ma + 40 + w / 2), rect(510 - w, p.ma - 130, 510, p.ma + 40))


# U+00AD soft hyphen: not encoded (fontspector soft_hyphen; GF drops it)


@reg(0x00B0)
def g_degree(p):
    w = p.OP * 0.85
    return ring(300, p.cap - 120, 112, 120, w * 1.05, w * 0.95, n=2, rot=0)


@reg(0x00B1)
def g_plusminus(p):
    w = p.OP
    pl = U(rect(110, p.ma + 70 - w / 2, 490, p.ma + 70 + w / 2), rect(300 - w / 2, p.ma - 110, 300 + w / 2, p.ma + 250))
    return U(pl, rect(110, p.ma - 190 - w / 2, 490, p.ma - 190 + w / 2))


@reg(0x2213)
def g_minusplus(p):
    w = p.OP
    pl = U(rect(110, p.ma - 70 - w / 2, 490, p.ma - 70 + w / 2), rect(300 - w / 2, p.ma - 250, 300 + w / 2, p.ma + 110))
    return U(pl, rect(110, p.ma + 190 - w / 2, 490, p.ma + 190 + w / 2))


@reg(0x00B5)
def g_micro(p):
    return field(0x03BC, p)


@reg(0x00B6)
def g_pilcrow(p):
    S = p.S
    bowl = ellipse(250, 520, 150, 180)
    s1 = rect(300, p.desc + 30, 300 + S * 0.75, p.cap)
    s2 = rect(440, p.desc + 30, 440 + S * 0.75, p.cap)
    top = rect(250, p.cap - p.Hb, 440 + S * 0.75, p.cap)
    return U(I(bowl, keep_left(320)), s1, s2, top)


@reg(0x00B7)
def g_middot(p):
    return circle(300, p.ma, p.dot * 0.92)


@reg(0x2219)
def g_bullet_op(p):
    return circle(300, p.ma, p.dot * 0.92)


@reg(0x22C5)
def g_dotmath(p):
    return circle(300, p.ma, p.dot * 0.8)


@reg(0x00D7)
def g_multiply(p):
    w = p.OP
    d = 165
    return U(line(300 - d, p.ma - d, 300 + d, p.ma + d, w), line(300 - d, p.ma + d, 300 + d, p.ma - d, w))


@reg(0x00F7)
def g_divide(p):
    w = p.OP
    return U(rect(100, p.ma - w / 2, 500, p.ma + w / 2), circle(300, p.ma + 175, p.dot * 0.9),
             circle(300, p.ma - 175, p.dot * 0.9))


# ------------------------------------------------------------------ Latin letters
@reg(0x00C6)
def g_AE(p):
    S = p.SC * 0.84
    xs = 268
    st = rect(xs, 0, xs + S, p.cap)
    dg = diag(52, 0, xs + 30, p.cap, p.HC * 1.2, ylo=0, yhi=p.cap)
    dg = I(dg, keep_left(xs + S))
    cb = rect(110, 230, xs + 4, 230 + p.Hb)
    top = rect(150, p.cap - p.Hb, 520, p.cap)
    mid = rect(xs, 344, 486, 344 + p.Hb)
    bot = rect(xs, 0, 540, p.Hb + 6)
    f = U(st, dg, cb, top, mid, bot, beak(p, 520, p.cap, 150, 'down', 'right'),
          beak(p, 540, 0, 170, 'up', 'right'),
          poly([(486, 344 - 46), (486, 344 + p.Hb + 46), (462, 344 + p.Hb), (462, 344)]))
    return bracket(p, f, foot(p, 20, 140), foot(p, xs - 40, xs + S, y=0), k=p.k * 0.7)


@reg(0x00E6)
def g_ae(p):
    a = squeeze(F('a', p), 0.56, 52, 0, 8)
    e = squeeze(F('e', p), 0.56, 300, 0, 8)
    a = I(a, keep_left(330))
    return U(a, e)


@reg(0x0152)
def g_OE(p):
    S = p.SC * 0.8
    xs = 300
    o = ring(190, p.cap / 2, 150, p.cap / 2 + p.o, S, p.C, rot=0)
    o = I(o, keep_left(xs + 4))
    st = rect(xs, 0, xs + S, p.cap)
    top = rect(190, p.cap - p.Hb, 540, p.cap)
    bot = rect(190, 0, 550, p.Hb + 6)
    mid = rect(xs, 344, 500, 344 + p.Hb)
    return U(o, st, top, bot, mid, beak(p, 540, p.cap, 140, 'down', 'right'),
             beak(p, 550, 0, 160, 'up', 'right'),
             poly([(500, 344 - 44), (500, 344 + p.Hb + 44), (476, 344 + p.Hb), (476, 344)]))


@reg(0x0153)
def g_oe(p):
    o = squeeze(F('o', p), 0.56, 46, 0, 8)
    e = squeeze(F('e', p), 0.56, 300, 0, 8)
    return U(I(o, keep_left(330)), e)


@reg(0x00D8)
def g_Oslash(p):
    o = F('O', p)
    return U(o, diag(92, -40, 508, p.cap + 40, p.HC * 1.25))


@reg(0x00F8)
def g_oslash(p):
    o = F('o', p)
    return U(o, diag(110, -40, 490, p.xh + 40, p.HC * 1.2))


@reg(0x00D0, 0x0110)
def g_Eth(p):
    d = F('D', p)
    return U(d, rect(30, 330, 230, 330 + p.Hb))


@reg(0x0111)
def g_dcroat(p):
    d = F('d', p)
    return U(d, rect(360, p.asc - 160, 540, p.asc - 160 + p.Hb))


@reg(0x00F0)
def g_eth(p):
    S = p.S
    o = ring(300, 250, 206, 250 + p.o, S * p.rnd, p.C, rot=8)
    wt = p.pen.width(0)
    nodes = [(250 + 206 - S * 0.5, 250, 90), (420, 560, 112), (230, p.asc - 10, 150)]
    arm = stroke(nodes, p.pen, widths=[S, S * 0.75, p.C])
    crs = line(260, 560, 440, 680, p.Hb)
    return U(o, I(arm, keep_above(240)), crs)


@reg(0x00DE)
def g_Thorn(p):
    S = p.SC
    sl, sr = 96, 96 + S
    st = ustem(p, sl, sr)
    bw = dbowl(sl + 10, 140, 560, 520, S * 1.05, p.C, p.C + 4)
    f = U(st, bw)
    return bracket(p, f, foot(p, sl - 50, sr + 60, y=p.cap, top=True), foot(p, sl - 52, sr + 70))


@reg(0x00FE)
def g_thorn(p):
    S = p.S
    sl, sr = 92, 92 + S
    st = stem_with_flag(p, sl, sr, p.desc, p.asc, 48)
    bw = G.bowl_right(p, sl, sr, 512, 0, p.xh)
    f = U(st, bw)
    return bracket(p, shift(f, 13, 0), foot(p, sl - 52 + 13, sr + 64 + 13, y=p.desc))


@reg(0x00DF)
def g_germandbls(p):
    S = p.S
    sl, sr = 96, 96 + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.asc - 170)
    wt = p.pen.width(0) + 4
    up = stroke([(c, p.asc - 180, 90), (300, p.asc + p.o - wt / 2, 0), (450, p.asc - 160, -90),
                 (330, 420, -150), (320, 400, -60)],
                p.pen, widths=[S, wt, S * 0.95, p.C * 1.2, p.C * 1.2])
    lo = stroke([(322, 404, -20), (490 - S * 0.5, 210, -90), (350, -p.o + wt / 2, 180), (286, 56, 140)],
                p.pen, widths=[p.C * 1.2, S, wt, p.C])
    lo = SU(lo, circle(296, 70, p.ball * 0.82), p.k)
    f = U(st, up, lo)
    return bracket(p, f, foot(p, sl - 50, sr + 30))


@reg(0x1E9E)
def g_Germandbls(p):
    S = p.SC
    sl, sr = 96, 96 + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.cap - 170)
    wt = p.penU.width(0)
    up = stroke([(c, p.cap - 180, 90), (290, p.cap + p.o - wt / 2, 0), (500, p.cap - 40, -20),
                 (330, 410, -128)], p.penU, widths=[S, wt, p.HC * 1.3, p.HC * 1.3])
    lo = stroke([(322, 404, -20), (500 - S * 0.5, 210, -90), (330, -p.o + wt / 2, 180), (250, 40, 150)],
                p.penU, widths=[p.C * 1.2, S, wt, p.C])
    f = U(st, up, lo)
    return bracket(p, f, foot(p, sl - 50, sr + 30))


@reg(0x0126)
def g_Hbar(p):
    return U(F('H', p), rect(40, 520, 560, 520 + p.Hb))


@reg(0x0127)
def g_hbar(p):
    return U(F('h', p), rect(40, p.asc - 160, 330, p.asc - 160 + p.Hb))


@reg(0x0132)
def g_IJ(p):
    i = squeeze(F('I', p), 0.5, 40, 0, 12)
    j = squeeze(F('J', p), 0.52, 290, 0, 12)
    return U(i, j)


@reg(0x0133)
def g_ij(p):
    i = squeeze(F('i', p), 0.54, 30, 0, 12)
    j = squeeze(F('j', p), 0.56, 270, 0, 12)
    return U(i, j)


@reg(0x0138)
def g_kgreenlandic(p):
    S = p.S
    sl, sr = 96, 96 + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 50)
    arm = diag(sr - 20, 120, 452, p.xh, p.HC * 1.08, ylo=100, yhi=p.xh)
    arm = I(arm, keep_right(sr - 30))
    leg = diag(300, 260, 494, 0, S * 0.95, ylo=0, yhi=280)
    leg = I(leg, keep_right(sr))
    f = U(st, arm, leg)
    f = bracket(p, f, foot(p, 362, 556, y=p.xh, top=True), k=p.k * 0.6)
    return bracket(p, f, foot(p, sl - 50, sr + 50), foot(p, 400, 556))


@reg(0x013F)
def g_Ldot(p):
    return U(F('L', p), circle(420, 360, p.dot))


@reg(0x0140)
def g_ldot(p):
    return U(shift(F('l', p), -40, 0), circle(470, 360, p.dot))


@reg(0x0141)
def g_Lslash(p):
    return U(F('L', p), line(40, 260, 330, 460, p.Hb * 1.05))


@reg(0x0142)
def g_lslash(p):
    l = F('l', p)
    return U(l, line(150, 300, 440, 480, p.Hb * 1.05))


@reg(0x0149)
def g_napostrophe(p):
    n = squeeze(F('n', p), 0.8, 130, 0, 6)
    ap = scale(field(0x2019, p), 0.9, 300, 600, 70, 640)
    return U(n, ap)


@reg(0x014A)
def g_Eng(p):
    S = p.SC
    th = p.HC * 1.2
    l0, l1 = 92, 92 + S * 0.96
    r1 = 508
    r0 = r1 - S
    arch = n_arch(p, l0, l1, r0, r1, xh=p.cap, spring=230, shoulder=250, pen=p.penU)
    st = rect(r0, 20, r1, p.cap - 240)
    c = (r0 + r1) / 2
    wb = p.penU.width(0) + 4
    hook = hook_with_ball(p, [(c, 30, -90), (c - 120, p.desc + 80, 180), (230, p.desc + 150, 130)],
                          [S, wb, p.C], pen=p.penU, drop=-0.1, dx=14)
    f = U(rect(l0, 0, l1, p.cap), arch, st, hook)
    return bracket(p, f, foot(p, l0 - 46, l1 + 46), foot(p, l0 - 46, l1 + 10, y=p.cap, top=True))


@reg(0x014B)
def g_eng(p):
    S = p.S
    sl, sr = 98, 98 + S
    rr = 502
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 54)
    right = rect(rl, -40, rr, p.xh - 210)
    arch = n_arch(p, sl, sr, rl, rr)
    c = (rl + rr) / 2
    wb = p.pen.width(0) + 4
    hook = hook_with_ball(p, [(c, -30, -90), (c - 130, p.desc + wb / 2 - p.o + 6, 180), (260, p.desc + 80, 125)],
                          [S, wb, p.C], drop=-0.2, dx=16)
    f = U(left, arch, right, hook)
    return bracket(p, f, foot(p, sl - 50, sr + 46))


@reg(0x017F)
def g_longs(p):
    S = p.S
    sl = 206
    sr = sl + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.asc - 160)
    wt = p.pen.width(0) + 4
    hook = hook_with_ball(p, [(c, p.asc - 170, 90), (c + 140, p.asc + p.o - wt / 2, 0), (492, p.asc - 70, -62)],
                          [S, wt, p.C], drop=0.3, dx=-14)
    return bracket(p, U(st, hook), foot(p, 104, 430))


@reg(0x0166)
def g_Tbar(p):
    return U(F('T', p), rect(170, 330, 430, 330 + p.Hb))


@reg(0x0167)
def g_tbar(p):
    return U(F('t', p), rect(120, 300, 380, 300 + p.Hb))


@reg(0x0192)
def g_florin(p):
    S = p.S
    c = 300
    wt = p.pen.width(0) + 4
    up = stroke([(c, 300, 90), (c + 110, p.asc + p.o - wt / 2, 0), (476, p.asc - 70, -62)], p.pen,
                widths=[S, wt, p.C])
    up = SU(up, circle(476 - 14, p.asc - 70 - p.ball * 0.3, p.ball), p.k * 0.9)
    lo = stroke([(c, 310, -90), (c - 110, p.desc + wt / 2, 180), (124, p.desc + 70, 118)], p.pen,
                widths=[S, wt, p.C])
    lo = SU(lo, circle(124 + 14, p.desc + 70 + p.ball * 0.3, p.ball), p.k * 0.9)
    return U(up, lo, rect(130, p.xh - p.Hb, 470, p.xh))


@reg(0x018F)
def g_Schwa(p):
    e = F('e', p)
    e = resample(e, 1.12, 1.35, 300, 0, 300, 0)
    return rot180(e, p.cap / 2)


@reg(0x0259)
def g_schwa(p):
    return rot180(F('e', p), p.xh / 2)


@reg(0x01B7)
def g_Ezh(p):
    S = p.SC
    top = rect(110, p.cap - p.Hb, 490, p.cap)
    dg = diag(480, p.cap - p.Hb, 250, 420, p.S * 0.9, ylo=410, yhi=p.cap - p.Hb / 2)
    wt = p.penU.width(0)
    lo = stroke([(250, 424, -10), (500 - S * 0.5, 210, -90), (290, -p.o + wt / 2, 180), (96, 130, 112)],
                p.penU, widths=[p.C * 1.2, S, wt, p.C])
    lo = SU(lo, circle(120, 150, p.ball), p.k)
    return U(top, dg, lo, beak(p, 110, p.cap, 140, 'down', 'left'))


@reg(0x0292)
def g_ezh(p):
    S = p.S
    top = rect(116, p.xh - p.Hb, 476, p.xh)
    dg = diag(470, p.xh - p.Hb, 250, 270, p.S * 0.9, ylo=262, yhi=p.xh - p.Hb / 2)
    wt = p.pen.width(0)
    lo = stroke([(250, 276, -10), (496 - S * 0.5, 40, -90), (290, p.desc + wt / 2, 180), (100, p.desc + 110, 112)],
                p.pen, widths=[p.C * 1.2, S, wt, p.C])
    lo = SU(lo, circle(122, p.desc + 130, p.ball), p.k)
    return U(top, dg, lo, beak(p, 116, p.xh, 120, 'down', 'left'))


@reg(0x01A0)
def g_Ohorn(p):
    return X.compose(ord('O'), [0x031B], p)


# ------------------------------------------------------------------ IPA (subset)
reg(0x0250)(lambda p: rot180(F('a', p), p.xh / 2))           # turned a
reg(0x0254)(lambda p: mirror_x(F('c', p)))                   # open o
reg(0x0258)(lambda p: mirror_x(F('e', p)))                   # reversed e
reg(0x025F)(lambda p: rot180(F('f', p), p.xh / 2))           # dotless j with stroke
reg(0x0265)(lambda p: rot180(F('h', p), p.xh / 2))           # turned h
reg(0x026F)(lambda p: rot180(F('m', p), p.xh / 2))           # turned m
reg(0x0279)(lambda p: rot180(F('r', p), p.xh / 2))           # turned r
reg(0x028C)(lambda p: rot180(F('v', p), p.xh / 2))           # turned v
reg(0x028D)(lambda p: rot180(F('w', p), p.xh / 2))           # turned w
reg(0x028E)(lambda p: rot180(F('y', p), p.xh / 2))           # turned y
reg(0x0281)(lambda p: mirror_y(smallcap(F('R', p), p), p.xh / 2))  # inverted small capital R
for _cp, _ch in ((0x026A, 'I'), (0x028F, 'Y'), (0x0280, 'R'), (0x0299, 'B'), (0x0262, 'G'),
                 (0x029C, 'H'), (0x029F, 'L'), (0x0274, 'N'), (0x1D00, 'A'), (0x1D07, 'E'),
                 (0x1D0B, 'K'), (0x1D0D, 'M'), (0x1D1B, 'T'), (0x1D1C, 'U')):
    reg(_cp)((lambda ch: (lambda p: smallcap(F(ch, p), p)))(_ch))


@reg(0x0251)
def g_alphalatin(p):
    S = p.S
    rr = 504
    rl = rr - S
    st = rect(rl, 0, rr, p.xh + 4)
    bw = mirror_x(G.bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh))
    f = U(st, bw)
    return shift(bracket(p, f, foot(p, rl - 4, rr + 52)), -10, 0)


reg(0x0252)(lambda p: rot180(field(0x0251, p), p.xh / 2))


@reg(0x0261)
def g_scriptg(p):
    S = p.S
    rr = 500
    rl = rr - S
    st = rect(rl, -40, rr, p.xh + 4)
    bw = mirror_x(G.bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh))
    c = (rl + rr) / 2
    wb = p.pen.width(0) + 4
    hook = hook_with_ball(p, [(c, -30, -90), (c - 150, p.desc + wb / 2 - p.o + 6, 180), (130, p.desc + 84, 125)],
                          [S, wb, p.C], drop=-0.2, dx=16)
    return shift(U(st, bw, hook), -10, 0)


@reg(0x0268)
def g_ibar(p):
    return U(field(0x0131, p), rect(150, 250, 460, 250 + p.Hb))


@reg(0x0289)
def g_ubar(p):
    return U(F('u', p), rect(40, 250, 560, 250 + p.Hb))


@reg(0x0275)
def g_obar(p):
    return U(F('o', p), rect(110, 260 - p.C * 0.52, 490, 260 + p.C * 0.52))    # bowl-bar weight


@reg(0x026B)
def g_lmidtilde(p):
    t = X.m_tilde(p)
    return U(F('l', p), shift(t, -6, 330))


@reg(0x0283)
def g_esh(p):
    return field(0x222B, p)


@reg(0x0294)
def g_glottal(p):
    q = F('?', p)
    q = I(q, keep_above(200))
    return U(q, rect(300 - p.S * 0.45, 0, 300 + p.S * 0.45, 260))


reg(0x0295)(lambda p: mirror_x(field(0x0294, p)))


@reg(0x02C8)
def g_vertline_mod(p):
    return rect(300 - p.OP * 0.38, p.xh + 60, 300 + p.OP * 0.38, p.cap + 40)


@reg(0x02CC)
def g_lowvertline(p):
    return rect(300 - p.OP * 0.38, -200, 300 + p.OP * 0.38, -20)


@reg(0x02D0)
def g_triangcolon(p):
    t = p.dot * 1.35
    a = poly([(300 - t * 0.8, p.xh), (300 + t * 0.8, p.xh), (300, p.xh - t * 1.3)])
    b = poly([(300 - t * 0.8, 0), (300 + t * 0.8, 0), (300, t * 1.3)])
    return U(a, b)


@reg(0x02D1)
def g_halftriangcolon(p):
    t = p.dot * 1.35
    return poly([(300 - t * 0.8, p.xh), (300 + t * 0.8, p.xh), (300, p.xh - t * 1.3)])


@reg(0x02BC)
def g_apostrophemod(p):
    return field(0x2019, p)


@reg(0x02BB)
def g_turnedcomma(p):
    return field(0x2018, p)


@reg(0x02B9)
def g_primemod(p):
    return field(0x2032, p)


@reg(0x02BA)
def g_dblprimemod(p):
    return field(0x2033, p)


for _cp, _ch in ((0x02B0, 'h'), (0x02B2, 'j'), (0x02B7, 'w'), (0x02B8, 'y'), (0x02E1, 'l'),
                 (0x02E2, 's'), (0x02E3, 'x'), (0x207F, 'n'), (0x2071, 'i'), (0x1D43, 'a'),
                 (0x1D49, 'e'), (0x1D52, 'o'), (0x1D57, 't'), (0x1D58, 'u'), (0x1D5B, 'v')):
    reg(_cp)((lambda ch: (lambda p: sup(F(ch, p), p)))(_ch))
for _cp, _ch in ((0x2090, 'a'), (0x2091, 'e'), (0x2092, 'o'), (0x2093, 'x'), (0x2095, 'h'),
                 (0x2096, 'k'), (0x2097, 'l'), (0x2098, 'm'), (0x2099, 'n'), (0x209A, 'p'),
                 (0x209B, 's'), (0x209C, 't'), (0x1D62, 'i'), (0x2C7C, 'j'), (0x1D63, 'r'),
                 (0x1D64, 'u'), (0x1D65, 'v')):
    reg(_cp)((lambda ch: (lambda p: inf(F(ch, p), p)))(_ch))
reg(0x02E0)(lambda p: sup(field(0x0263, p), p))
reg(0x02E4)(lambda p: sup(field(0x0295, p), p))

# superscript / subscript figures and signs
_SUPS = {0x2070: '0', 0x00B9: '1', 0x00B2: '2', 0x00B3: '3', 0x2074: '4', 0x2075: '5', 0x2076: '6',
         0x2077: '7', 0x2078: '8', 0x2079: '9', 0x207A: '+', 0x207B: 0x2212, 0x207C: '=', 0x207D: '(',
         0x207E: ')'}
for _cp, _ch in _SUPS.items():
    def _mk(ch):
        def fn(p):
            src = field(ch, p) if isinstance(ch, int) else F(ch, p)
            if ch in ('(', ')'):
                return sup(src, p, base_y=318 + 0.6 * 200, s=0.6)
            if ch in ('+', '=', 0x2212):
                return sup(shift(src, 0, -p.ma + 350), p)
            return sup(src, p)
        return fn
    reg(_cp)(_mk(_ch))
    _sub = 0x2080 + (int(_ch) if isinstance(_ch, str) and _ch.isdigit() else
                     {'+': 10, 0x2212: 11, '=': 12, '(': 13, ')': 14}[_ch])

    def _mki(ch):
        def fn(p):
            src = field(ch, p) if isinstance(ch, int) else F(ch, p)
            if ch in ('(', ')'):
                return inf(src, p, base_y=-150 + 0.6 * 200)
            if ch in ('+', '=', 0x2212):
                return inf(shift(src, 0, -p.ma + 350), p)
            return inf(src, p)
        return fn
    reg(_sub)(_mki(_ch))


def _frac(num, den, p):
    a = scale(F(num, p) if isinstance(num, str) else num, 0.48, 300, 0, 150, 330, embolden=p.SC * 0.07)
    b = scale(F(den, p), 0.48, 300, 0, 450, -10, embolden=p.SC * 0.07)
    sl = diag(140, -40, 460, p.cap + 40, p.HC * 1.2)
    return U(a, b, sl)


for _cp, (_n, _d) in {0x00BC: ('1', '4'), 0x00BD: ('1', '2'), 0x00BE: ('3', '4'), 0x2153: ('1', '3'),
                      0x2154: ('2', '3'), 0x2155: ('1', '5'), 0x2156: ('2', '5'), 0x2157: ('3', '5'),
                      0x2158: ('4', '5'), 0x2159: ('1', '6'), 0x215A: ('5', '6'), 0x215B: ('1', '8'),
                      0x215C: ('3', '8'), 0x215D: ('5', '8'), 0x215E: ('7', '8'), 0x2150: ('1', '7'),
                      0x2151: ('1', '9'), 0x2189: ('0', '3')}.items():
    reg(_cp)((lambda n, d: (lambda p: _frac(n, d, p)))(_n, _d))


@reg(0x028A)
def g_upsilonlatin(p):
    S = p.S
    nodes = [(70, p.xh, -20), (150, p.xh - 70, -80), (116 + S / 2, 230, -90), (300, -p.o + p.C / 2 + 4, 0),
             (484 - S / 2, 230, 90), (450, p.xh - 70, 100), (530, p.xh, 20)]
    return I(stroke(nodes, p.pen, widths=[p.C, S * 0.8, S, None, S, S * 0.8, p.C]), keep_below(p.xh + 6))


@reg(0x027E)
def g_rfishhook(p):
    S = p.S
    sl = 196
    sr = sl + S
    st = rect(sl, 0, sr, p.xh - 140)
    wt = p.pen.width(0) + 4
    nodes = [((sl + sr) / 2, p.xh - 150, 90), (340, p.xh + p.o - wt / 2, 0), (468, p.xh - 70, -60)]
    arm = hook_with_ball(p, nodes, [S, wt, p.C], drop=0.3, dx=-14)
    return bracket(p, U(st, arm), foot(p, 130, 420))
