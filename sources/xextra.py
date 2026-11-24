"""fontspector pass (v1.1): case partners for IPA letters, African Latin hook letters,
dotless variants of soft-dotted letters, and the dotted circle.

Built from the existing letters with field transforms where the form allows it; hooks are
pen strokes in the same system as f, j and the eng.
"""
import math
import numpy as np

import engine as E
import xcore as X
from xcore import reg, field, shift, mirror_x, rot180, resample, bbox
from engine import rect, circle, U, I, D, SU, stroke, Pen
from glyphs import foot, bracket, hook_with_ball
from xlatin import squeeze, sup, inf

F = lambda ch, p: field(ord(ch), p)

# lowercase letters below whose top anchor sits on the ascender
X.ASC_LETTERS.update('ɓɗƙ')


# ------------------------------------------------------------------ helpers
def runs(f, y):
    """Ink runs [(x0, x1), ...] along the row at height y, left to right."""
    row = f[int(round((y - E.Y0) / E.STEP))] < 0
    out, start = [], None
    for i, v in enumerate(row):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((E.X0 + start * E.STEP, E.X0 + (i - 1) * E.STEP))
            start = None
    if start is not None:
        out.append((E.X0 + start * E.STEP, E.X0 + (len(row) - 1) * E.STEP))
    return out


def hooktop_right(p, f, sl, sr, ytop, dtop=140, dend=242, pen=None, cut_l=90, cut_r=8):
    """Replace the head serif of stem [sl, sr] (top at ytop) with a hook curling right, as on f."""
    pen = p.pen if pen is None else pen
    c = (sl + sr) / 2
    S = sr - sl
    f = D(f, rect(sl - cut_l, ytop - 150, sr + cut_r, ytop + 80))
    wt = pen.width(0) + 4
    nodes = [(c, ytop - 170, 90), (c + dtop, ytop + p.o - wt / 2, 0), (c + dend, ytop - 70, -62)]
    return U(f, hook_with_ball(p, nodes, [S, wt, p.C], pen=pen, drop=0.3, dx=-14))


def hooktop_left(p, f, sl, sr, ytop, pen=None):
    """Hook curling left from the top of stem [sl, sr] (Ɓ, Ɗ); the stem keeps its flat right shoulder."""
    pen = p.penU if pen is None else pen
    c = (sl + sr) / 2
    S = sr - sl
    f = D(f, rect(-120, ytop - p.T - 40, sl, ytop + 80))     # top-left serif
    wt = pen.width(0) + 4
    nodes = [(c, ytop - 160, 90), (c - 62, ytop + p.o - wt / 2, 180), (c - 122, ytop - 84, -118)]
    return U(f, hook_with_ball(p, nodes, [S * 0.86, wt * 0.86, p.C], pen=pen, drop=0.3, dx=14,
                                R=p.ball * (0.8 if p.bold else 0.95)))


def arm_hook(p, f, y, ang=None, dtop=18, dend=66, w=None, ytop=None, wtk=1.55):
    """Replace the top serif of a thin diagonal arm (K, Y, y) with a hook curling right.
    The arm is the rightmost ink run at height y and rises at angle `ang` (degrees; measured
    from the arm itself when omitted)."""
    ytop = p.cap if ytop is None else ytop
    x0, x1 = runs(f, y)[-1]
    if ang is None:
        a0, a1 = runs(f, y - 100)[-1]
        ang = math.degrees(math.atan2(100, (x0 + x1) / 2 - (a0 + a1) / 2))
    w = (x1 - x0) * math.sin(math.radians(ang)) if w is None else w
    xc = (x0 + x1) / 2
    f = D(f, rect(x0 - 70, y + 30, 640, ytop + 80))
    wt = w * wtk
    xr = xc + (ytop - y) / math.tan(math.radians(ang))     # where the arm would reach ytop
    nodes = [(xc, y, ang), (xr + dtop, ytop + p.o - wt / 2, 0), (xr + dend, ytop - 72, -70)]
    return U(f, hook_with_ball(p, nodes, [w, wt, p.C], pen=Pen(w * 1.6, p.C), drop=0.3, dx=-12,
                                R=p.ball * 0.8))


def descending_hook_left(p, f, sl, sr, dleft=56, dend=136, w=None, cut=None):
    """Remove the foot of stem [sl, sr] (everything left of sr + 64 below `cut`) and continue the
    stem below the baseline into a hook curling left (Ɲ, ɲ)."""
    c = (sl + sr) / 2
    S = sr - sl
    cut = p.T + p.k * 2 if cut is None else cut
    f = D(f, rect(-120, -60, sr + 64, cut))
    wt = (p.pen.width(0) + 4) if w is None else w
    nodes = [(c, 60, -90), (c - dleft, p.desc + wt / 2 - p.o + 6, 180), (c - dend, p.desc + 84, 125)]
    hook = hook_with_ball(p, nodes, [S, wt, p.C], drop=-0.2, dx=16)
    return U(f, rect(sl, 40, sr, cut + 20), hook)


def hbar(p, x0, x1, y):
    return rect(x0, y - p.Hb / 2, x1, y + p.Hb / 2)


# ------------------------------------------------------------------ case partners
reg(0x0186)(lambda p: mirror_x(F('C', p)))                                        # Ɔ open O
reg(0x019F)(lambda p: U(F('O', p), rect(118, p.cap / 2 - p.C * 0.58, 482, p.cap / 2 + p.C * 0.58)))                 # Ɵ barred O
reg(0x0244)(lambda p: U(F('U', p), hbar(p, 34, 566, 300)))                        # Ʉ barred U
reg(0x0197)(lambda p: U(F('I', p), hbar(p, 128, 472, 330)))                       # Ɨ barred I
reg(0x0245)(lambda p: rot180(F('V', p), p.cap / 2))                               # Ʌ turned V
reg(0x019C)(lambda p: rot180(F('M', p), p.cap / 2))                               # Ɯ turned M
reg(0x01B1)(lambda p: rot180(field(0x03A9, p), p.cap / 2))                        # Ʊ upsilon
reg(0x01A9)(lambda p: field(0x03A3, p))                                           # Ʃ esh


@reg(0xA78D)                                                                      # Ɥ turned H
def g_Hturned(p):
    h = rot180(F('h', p), p.asc / 2)
    s = p.cap / p.asc
    return resample(h, 1.0, s, 300, 0, 300, 0, embolden=-(1 - s) * p.S / 2)


@reg(0xA7AE)                                                                      # Ɪ small capital I
def g_Ismallcap(p):
    S = p.SC
    sl, sr = 300 - S / 2, 300 + S / 2
    f = rect(sl, 0, sr, p.cap)
    return bracket(p, f, foot(p, 128, 472, y=p.cap, top=True), foot(p, 128, 472), k=p.k * 0.8)


@reg(0x01A6)                                                                      # Ʀ yr
def g_Yr(p):
    f = F('R', p)
    sl, sr = runs(f, 200)[0]
    f = D(f, rect(-120, -60, sr + 70, p.T + p.k * 2))
    f = U(f, rect(sl, -190, sr, p.T + p.k * 2 + 20))
    return bracket(p, f, foot(p, sl - 50, sr + 50, y=-190))


@reg(0x0194)                                                                      # Ɣ gamma
def g_Gammalatin(p):
    g = field(0x03B3, p)
    b = bbox(g)
    sy = (p.cap + p.o) / (b[3] - b[1])
    return resample(g, 1.06, sy, 300, b[1], 300, -p.o, embolden=-(sy - 1) * 4)


@reg(0x0190)                                                                      # Ɛ open E
def g_Eopen(p):
    S = p.SC
    H = p.cap
    pen = Pen(S, p.C, angle=10, power=1.5)
    wt = pen.width(0) + 2
    up = stroke([(456, H - 112, 104), (300, H + p.o - wt / 2, 180), (150 + S / 2 - 40, H - 166, -90),
                 (290, 372, -10), (386, 370, 0)], pen, widths=[p.C, wt, S * 0.85, p.C * 1.1, p.C])
    lo = stroke([(300, 372, 190), (96 + S / 2, 190, -90), (300, -p.o + wt / 2, 0), (488, 112, 44)], pen,
                widths=[p.C * 1.1, S, wt, p.C * 1.05])
    return U(SU(up, circle(446, H - 130, p.ball * 0.95), p.k), lo)


# ------------------------------------------------------------------ African Latin hooks
@reg(0x0253)                                                                      # ɓ
def g_bhook(p):
    f = F('b', p)
    sl, sr = runs(f, p.xh + 60)[0]
    return hooktop_right(p, f, sl, sr, p.asc, dtop=128, dend=214)


@reg(0x0257)                                                                      # ɗ
def g_dhook(p):
    f = shift(F('d', p), -46, 0)
    sl, sr = runs(f, p.xh + 60)[-1]
    return hooktop_right(p, f, sl, sr, p.asc, dtop=84, dend=142)


@reg(0x0199)                                                                      # ƙ
def g_khook(p):
    f = F('k', p)
    sl, sr = runs(f, p.xh + 60)[0]
    return hooktop_right(p, f, sl, sr, p.asc, dtop=128, dend=214)


def _hook_cap(ch, p):
    f = squeeze(F(ch, p), 0.88, 156, 0, p.SC * 0.06)
    sl, sr = runs(f, p.cap - 150)[0]
    return hooktop_left(p, f, sl, sr, p.cap)


reg(0x0181)(lambda p: _hook_cap('B', p))                                          # Ɓ
reg(0x018A)(lambda p: _hook_cap('D', p))                                          # Ɗ


@reg(0x0198)                                                                      # Ƙ
def g_Khook(p):
    f = shift(F('K', p), -10, 0)
    return arm_hook(p, f, p.cap - 180, 53, dtop=24, dend=76)


@reg(0x01B3)                                                                      # Ƴ
def g_Yhook(p):
    f = shift(F('Y', p), -16, 0)
    return arm_hook(p, f, p.cap - 180, 62, dtop=24, dend=76)


@reg(0x01B4)                                                                      # ƴ
def g_yhook(p):
    f = shift(F('y', p), -24, 0)
    return arm_hook(p, f, p.xh - 200, 71, dtop=26, dend=76, ytop=p.xh)


@reg(0x019D)                                                                      # Ɲ
def g_Nhook(p):
    f = squeeze(F('N', p), 0.9, 100, 0, 3)
    sl, sr = runs(f, 200)[0]
    w = p.HC * 1.6
    return descending_hook_left(p, f, sl, sr, dleft=54, dend=124, w=w)


@reg(0x0272)                                                                      # ɲ
def g_nhook(p):
    f = squeeze(F('n', p), 0.92, 100, 0, p.S * 0.04)
    sl, sr = runs(f, 200)[0]
    return descending_hook_left(p, f, sl, sr)


# ------------------------------------------------------------------ dotted circle
@reg(0x25CC)
def g_dottedcircle(p):
    cy, r = p.xh / 2, 200
    d = p.OP * 0.42
    return U(*[circle(300 + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), d)
               for a in range(0, 360, 30)])


# ------------------------------------------------------------------ dotless soft-dotted letters
# Unencoded: ccmp swaps these in when a top mark follows (see buildx.features).
# cp of the soft-dotted letter -> builder of its dotless form.
DOTLESS = {
    0x012F: lambda p: X.compose(0x0131, [0x0328], p),         # į
    0x1ECB: lambda p: X.compose(0x0131, [0x0323], p),         # ị
    0x1E2D: lambda p: X.compose(0x0131, [0x0330], p),         # ḭ
    0x0268: lambda p: field(0x0268, p),                       # ɨ (already drawn dotless)
    0x1D62: lambda p: inf(field(0x0131, p), p),               # ᵢ
    0x2071: lambda p: sup(field(0x0131, p), p),               # ⁱ
    0x02B2: lambda p: sup(field(0x0237, p), p),               # ʲ
    0x2C7C: lambda p: inf(field(0x0237, p), p),               # ⱼ
}
