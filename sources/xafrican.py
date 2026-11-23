"""GF_Latin_African completion (v1.2): the letters, modifier letters and combining marks the
Google Fonts African Latin glyphset needs beyond GF_Latin_Core. Built on the helpers in xextra."""
import math
from scipy.ndimage import maximum_filter1d

import xcore as X
from xcore import reg, field, shift, mirror_x, rot180, resample, scale, bbox
from engine import rect, circle, line, poly, U, I, D, SU, stroke, Pen, keep_above, keep_below
from glyphs import foot, bracket, hook_with_ball, beak, dbowl, ustem
from xlatin import squeeze, sup, smallcap, _circled_letter
from xextra import (F, runs, hbar, hooktop_right, arm_hook, descending_hook_left, _hook_cap)

# letters Python's Unicode tables (15.0) do not know yet: treat as letters of this kind
X.KIND_OVERRIDE.update({0xA7CB: 'uc'})
X.ASC_LETTERS.update('ɦƥƭƀƃ')


# ------------------------------------------------------------------ helpers
def tall(f, y0, y1, h0, h1, e=0.0):
    """Stretch the band y0..y1 of a field vertically onto h0..h1, then erode vertically by `e`
    units each side so horizontal strokes keep their thickness."""
    s = (h1 - h0 + 2 * e) / (y1 - y0)
    g = resample(f, 1.0, s, 300, y0, 300, h0 - e)
    if e >= 0.5:
        g = maximum_filter1d(g, size=int(2 * e + 1), axis=0)
    return g


def tail_right(p, f, sl, sr, dr=56, dend=136, cut=None):
    """Mirror of descending_hook_left: the stem continues below the baseline and curls right."""
    return mirror_x(descending_hook_left(p, mirror_x(f), 600 - sr, 600 - sl, dleft=dr, dend=dend, cut=cut))


def stem(f, y, which=0):
    return runs(f, y)[which]


def stroked(ch_or_cp, p, y_of, bar_y, which=0, l=58, r=58):
    """Letter with a horizontal stroke through its stem (ƀ Ƀ Ɉ ɉ Ɍ ɍ ᵽ Ᵽ Ꟈ ꟈ)."""
    f = F(ch_or_cp, p) if isinstance(ch_or_cp, str) else field(ch_or_cp, p)
    sl, sr = stem(f, y_of, which)
    return U(f, hbar(p, sl - l, sr + r, bar_y))


def top_hook(p, f, ytop, x_cut=330, rise=110):
    """C-like letters: replace the upper terminal by a hook rising over the top right (Ƈ ƈ Ɠ)."""
    pen = p.penU if ytop > p.xh + 50 else p.pen
    wt = pen.width(0) + 4
    f = D(f, rect(x_cut, ytop - 240, 640, ytop + 200))
    nodes = [(x_cut - 20, ytop + p.o - wt / 2, 0), (x_cut + 80, ytop + 6, 24), (x_cut + 124, ytop + rise, 70)]
    return U(f, hook_with_ball(p, nodes, [wt, p.C * 1.3, p.C], pen=pen, drop=-0.25, dx=-4, R=p.ball * 0.85))


# ------------------------------------------------------------------ stroked letters
reg(0x0180)(lambda p: stroked('b', p, p.xh + 60, p.asc - 150, l=60, r=70))     # ƀ
reg(0x0243)(lambda p: stroked('B', p, p.cap - 150, 300, l=60, r=60))           # Ƀ
reg(0x0248)(lambda p: stroked('J', p, p.cap - 200, 400, which=-1, l=70, r=60))  # Ɉ
reg(0x0249)(lambda p: stroked('j', p, 200, 230, which=-1, l=70, r=60))         # ɉ
reg(0x024C)(lambda p: stroked('R', p, 200, 230, l=60, r=60))                   # Ɍ
reg(0x024D)(lambda p: stroked('r', p, 200, 230, l=60, r=60))                   # ɍ
reg(0x1D7D)(lambda p: stroked('p', p, -100, -110, l=60, r=60))                 # ᵽ
reg(0x2C63)(lambda p: stroked('P', p, 150, 200, l=60, r=60))                   # Ᵽ
reg(0xA7C7)(lambda p: stroked('D', p, p.cap / 2, p.cap / 2, l=56, r=56))       # Ꟈ
reg(0xA7C8)(lambda p: stroked('d', p, p.xh + 60, p.asc - 150, which=-1))       # ꟈ
reg(0x01E5)(lambda p: stroked(0x0261, p, -60, -80, which=-1, l=70, r=66))       # ǥ (on ɡ)
reg(0x01E4)(lambda p: U(F('G', p), hbar(p, 404, 590, 150)))                      # Ǥ

# ------------------------------------------------------------------ reversed / turned / borrowed
reg(0x0189)(lambda p: field(0x0110, p))                                          # Ɖ = Đ
reg(0x018E)(lambda p: mirror_x(F('E', p)))                                        # Ǝ
reg(0x01DD)(lambda p: field(0x0259, p))                                           # ǝ = ə
reg(0x01B8)(lambda p: mirror_x(field(0x01B7, p)))                                 # Ƹ
reg(0x01B9)(lambda p: mirror_x(field(0x0292, p)))                                 # ƹ
reg(0x2C6F)(lambda p: rot180(F('A', p), p.cap / 2))                               # Ɐ
reg(0x0241)(lambda p: field(0x0294, p))                                           # Ɂ
reg(0x0242)(lambda p: smallcap(field(0x0294, p), p))                              # ɂ
reg(0x0269)(lambda p: field(0x03B9, p))                                           # ɩ
reg(0xA7B5)(lambda p: field(0x03B2, p))                                           # ꞵ
reg(0xA7B7)(lambda p: field(0x03C9, p))                                           # ꞷ
reg(0xA7CB)(lambda p: field(0x0194, p))                                           # Ɤ
reg(0x0298)(lambda p: U(F('O', p), circle(300, p.cap / 2, p.dot * 0.9)))         # ʘ
reg(0x01C3)(lambda p: F('!', p))                                                  # ǃ


@reg(0x0264)                                                                      # ɤ rams horn
def g_ramshorn(p):
    g = field(0x03B3, p)
    b = bbox(g)
    sy = (p.xh + p.o) / (b[3] - b[1])
    return resample(g, 1.04, sy, 300, b[1], 300, -p.o, embolden=-(1 - sy) * 6)


def _e(p):
    return (p.cap / p.xh - 1) * p.C / 2


reg(0x0196)(lambda p: tall(field(0x03B9, p), -p.o, p.xh, -p.o, p.cap, _e(p)))    # Ɩ
reg(0x2C6D)(lambda p: tall(field(0x0251, p), -p.o, p.xh + p.o, -p.o, p.cap + p.o, _e(p)))  # Ɑ
reg(0xA7B6)(lambda p: tall(field(0x03C9, p), -p.o, p.xh + p.o, -p.o, p.cap + p.o, _e(p)))  # Ꞷ


@reg(0xA7B4)                                                                      # Ꞵ beta
def g_Betalatin(p):
    f = F('B', p)
    sl, sr = stem(f, p.cap - 150)
    f = D(f, rect(-120, -60, sl, p.T + p.k * 2))
    return U(f, rect(sl, p.desc + 20, sr, 40))


@reg(0x0182)                                                                      # Ƃ B with topbar
def g_Btopbar(p):
    S = p.SC
    sl, sr = 110, 110 + S
    bw = dbowl(sl + 10, 0, 420, 524, S * 1.05, p.C * 0.9, p.C + 4)
    top = rect(sl, p.cap - p.Hb, 482, p.cap)
    f = U(ustem(p, sl, sr), bw, top, beak(p, 482, p.cap, 150, 'down', 'right'))
    return bracket(p, f, foot(p, sl - 50, sr + 8), foot(p, sl - 50, sl + 4, y=p.cap, top=True))


@reg(0x0183)                                                                      # ƃ b with topbar
def g_btopbar(p):
    f = F('b', p)
    sl, sr = stem(f, p.xh + 60)
    f = D(f, rect(sl - 90, p.asc - 150, sr + 8, p.asc + 80))
    return U(f, rect(sl, p.asc - 160, sr, p.asc), rect(sl, p.asc - p.Hb - 4, sr + 230, p.asc),
             beak(p, sr + 230, p.asc, 120, 'down', 'right'))


# ------------------------------------------------------------------ hooks and tails
reg(0x0187)(lambda p: top_hook(p, F('C', p), p.cap, rise=80))                              # Ƈ
reg(0x0188)(lambda p: top_hook(p, F('c', p), p.xh, x_cut=320, rise=80))          # ƈ
reg(0x0193)(lambda p: top_hook(p, F('G', p), p.cap, rise=80))                              # Ɠ
reg(0x01A4)(lambda p: _hook_cap('P', p))                                          # Ƥ


@reg(0x0260)                                                                      # ɠ
def g_ghook(p):
    f = shift(field(0x0261, p), -40, 0)
    sl, sr = stem(f, p.xh - 100, -1)
    f = U(f, rect(sl, p.xh - 40, sr, p.xh + 150))
    return hooktop_right(p, f, sl, sr, p.xh + 170, dtop=84, dend=142, cut_l=6)


@reg(0x0266)                                                                      # ɦ
def g_hhook(p):
    f = F('h', p)
    sl, sr = stem(f, p.xh + 60)
    return hooktop_right(p, f, sl, sr, p.asc, dtop=128, dend=214)


@reg(0xA7AA)                                                                      # Ɦ
def g_Hhook(p):
    f = F('H', p)
    sl, sr = stem(f, p.cap - 200)
    return hooktop_right(p, f, sl, sr, p.cap, dtop=118, dend=196, pen=p.penU, cut_r=70)


@reg(0x0191)                                                                      # Ƒ
def g_Fhook(p):
    f = squeeze(F('F', p), 0.9, 150, 0, p.SC * 0.05)
    sl, sr = stem(f, 200)
    return descending_hook_left(p, f, sl, sr, w=p.penU.width(0) + 4)


@reg(0x01A5)                                                                      # ƥ
def g_phook(p):
    f = F('p', p)
    sl, sr = stem(f, 200)
    f = D(f, rect(sl - 90, p.xh - 140, sl, p.xh + 80))        # head serif
    f = U(f, rect(sl, p.xh - 20, sr, p.asc - 100))
    return hooktop_right(p, f, sl, sr, p.asc, dtop=128, dend=214)


@reg(0x01AC)                                                                      # Ƭ
def g_Thook(p):
    f = F('T', p)
    x0 = runs(f, p.cap - 20)[0][0]
    f = D(f, rect(-120, p.cap - 240, x0 + 70, p.cap + 60))
    t = p.Hb
    nodes = [(x0 + 110, p.cap - t / 2, 180), (x0 + 20, p.cap - 40, 210), (x0 + 6, p.cap - 120, -90)]
    return U(f, hook_with_ball(p, nodes, [t, t * 1.3, p.C], pen=Pen(t * 1.6, p.C), drop=0.1, dx=10,
                                R=p.ball * 0.8))


@reg(0x01AD)                                                                      # ƭ
def g_thook(p):
    f = F('t', p)
    sl, sr = stem(f, p.xh + 60)
    f = U(f, rect(sl, p.xh, sr, p.asc - 100))
    return hooktop_right(p, f, sl, sr, p.asc)


@reg(0x01AE)                                                                      # Ʈ
def g_Tretro(p):
    f = F('T', p)
    f = D(f, rect(-120, -60, 720, p.T + p.k * 2))             # the whole foot
    return tail_right(p, f, *stem(f, 200))


@reg(0x0288)                                                                      # ʈ
def g_tretro(p):
    f = F('t', p)
    sl, sr = stem(f, 300)
    return tail_right(p, f, sl, sr, cut=250)


@reg(0x027D)                                                                      # ɽ
def g_rtail(p):
    f = F('r', p)
    return tail_right(p, f, *stem(f, 200))


@reg(0x2C64)                                                                      # Ɽ
def g_Rtail(p):
    f = F('R', p)
    return tail_right(p, f, *stem(f, 200))


@reg(0x0256)                                                                      # ɖ
def g_dtail(p):
    f = shift(F('d', p), -36, 0)
    sl, sr = stem(f, p.xh + 60, -1)
    return tail_right(p, f, sl, sr, dr=46, dend=110)


def _vhook(p, H, S, pen):
    """ʋ / Ʋ: straight left arm with a head serif, round bottom, right arm curling in at the top."""
    wt = pen.width(0) + 4
    c1 = 112 + S / 2
    c2 = 500 - S * 0.45
    nodes = [(c1, H - 6, -90), (c1, H * 0.44, -90), (300, -p.o + wt / 2, 0), (c2, H * 0.5, 90),
             (c2 - 44, H - 22, 160)]
    f = stroke(nodes, pen, widths=[S, S, wt, S * 0.84, p.C * 1.1])
    f = SU(f, circle(c2 - 70, H - 46, p.ball * 0.85), p.k)
    return bracket(p, f, foot(p, c1 - S / 2 - 50, c1 + S / 2 + 6, y=H, top=True), k=p.k * 0.7)


reg(0x028B)(lambda p: _vhook(p, p.xh, p.S, p.pen))                                # ʋ
reg(0x01B2)(lambda p: _vhook(p, p.cap, p.SC, p.penU))                             # Ʋ


@reg(0x2C72)                                                                      # Ⱳ
def g_Whook(p):
    f = shift(mirror_x(F('W', p)), -12, 0)
    return mirror_x(arm_hook(p, f, p.cap - 260, dtop=34, dend=96, wtk=0.75))


@reg(0x2C73)                                                                      # ⱳ
def g_whook(p):
    f = shift(mirror_x(F('w', p)), -12, 0)
    return mirror_x(arm_hook(p, f, p.xh - 230, dtop=30, dend=84, ytop=p.xh, wtk=0.75))


def _crossed_tail(p, f, sl, sr, top_y):
    """j / J with crossed tail: the stem drops into a loop that crosses back over itself."""
    c = (sl + sr) / 2
    S = sr - sl
    wt = p.pen.width(0) + 2
    f = I(f, keep_above(top_y))
    nodes = [(c, top_y + 30, -90), (c - 40, p.desc + wt / 2 + 20, 220), (c - 140, p.desc + 90, 90),
             (c - 40, -40, 10), (c + 140, -30, 0)]
    return U(f, stroke(nodes, p.pen, widths=[S, wt, p.C, p.C * 1.3, p.C * 1.1]))


def _jcrossed(p, dotless=False):
    f = shift(field(0x0237, p) if dotless else F('j', p), 20, 0)
    sl, sr = stem(f, 200, -1)
    return _crossed_tail(p, f, sl, sr, 20)


reg(0x029D)(lambda p: _jcrossed(p))                                               # ʝ

# soft-dotted letters added here: dotless forms for ccmp
import xextra
xextra.DOTLESS.update({
    0x029D: lambda p: _jcrossed(p, dotless=True),                                # ʝ
    0x0249: lambda p: stroked(0x0237, p, 200, 230, which=-1, l=70, r=60),       # ɉ
    0x1DA4: lambda p: field(0x1DA4, p),                                          # ᶤ (drawn dotless)
})


@reg(0xA7B2)                                                                      # Ʝ
def g_Jcrossed(p):
    S = p.SC
    sl, sr = 300 - S / 2 + 30, 300 + S / 2 + 30
    st = bracket(p, rect(sl, 0, sr, p.cap), foot(p, sl - 100, sr + 60, y=p.cap, top=True))
    return _crossed_tail(p, st, sl, sr, 20)


# ------------------------------------------------------------------ clicks
@reg(0x01C0)                                                                      # ǀ
def g_click_dental(p):
    w = p.S * 0.9
    return rect(300 - w / 2, p.desc + 40, 300 + w / 2, p.asc)


@reg(0x01C1)                                                                      # ǁ
def g_click_lateral(p):
    w = p.S * 0.8
    return U(rect(220 - w / 2, p.desc + 40, 220 + w / 2, p.asc),
             rect(380 - w / 2, p.desc + 40, 380 + w / 2, p.asc))


@reg(0x01C2)                                                                      # ǂ
def g_click_alveolar(p):
    w = p.S * 0.9
    return U(rect(300 - w / 2, p.desc + 40, 300 + w / 2, p.asc), hbar(p, 120, 480, 200), hbar(p, 120, 480, 400))


# ------------------------------------------------------------------ saltillo, modifier letters
@reg(0xA78C)                                                                      # ꞌ
def g_saltillo(p):
    w = p.OP * 1.1
    return poly([(300 - w / 2, p.asc), (300 + w / 2, p.asc), (300 + w * 0.32, p.asc - 270),
                 (300 - w * 0.32, p.asc - 270)])


@reg(0xA78B)                                                                      # Ꞌ
def g_Saltillo(p):
    w = p.OP * 1.3
    return poly([(300 - w / 2, p.asc), (300 + w / 2, p.asc), (300 + w * 0.32, p.asc - 360),
                 (300 - w * 0.32, p.asc - 360)])


reg(0xA789)(lambda p: scale(F(':', p), 0.82, 300, 0, 300, 30))                    # ꞉
reg(0xA78A)(lambda p: U(rect(176, 210, 424, 210 + p.OP * 0.8), rect(176, 330, 424, 330 + p.OP * 0.8)))  # ꞊
reg(0x02D7)(lambda p: rect(196, 250 - p.OP * 0.4, 404, 250 + p.OP * 0.4))       # ˗
reg(0x02EE)(lambda p: field(0x201D, p))                                           # ˮ
reg(0x02C0)(lambda p: sup(field(0x0294, p), p))                                   # ˀ
reg(0x02C1)(lambda p: sup(field(0x0295, p), p))                                   # ˁ
reg(0x1D4B)(lambda p: sup(field(0x025B, p), p))                                   # ᵋ
reg(0x1D53)(lambda p: sup(field(0x0254, p), p))                                   # ᵓ
reg(0x1DA4)(lambda p: sup(field(0x0268, p), p))                                   # ᶤ
reg(0x1DB6)(lambda p: sup(field(0x0289, p), p))                                   # ᶶ
reg(0x24B6)(lambda p: _circled_letter('A', p))                                    # Ⓐ
reg(0x24D0)(lambda p: _circled_letter('a', p))                                    # ⓐ


# ------------------------------------------------------------------ combining marks
def _tone(p, case, first, second):
    """Two-part tone mark; segments left to right: 'lo', 'hi' (level) or 'up', 'down' (sloped)."""
    h = 120 if case else 150
    w = p.OP * (1.05 if not p.bold else 0.95)
    t = p.Hb + 6
    parts = []
    for seg, (x0, x1) in ((first, (300 - 136, 306)), (second, (294, 300 + 136))):
        if seg == 'lo':
            parts.append(rect(x0, 0, x1, t))
        elif seg == 'hi':
            parts.append(rect(x0, h - t, x1, h))
        elif seg == 'up':
            parts.append(line(x0, t / 2, x1, h - t / 2, w * 0.8, w))
        else:
            parts.append(line(x0, h - t / 2, x1, t / 2, w, w * 0.8))
    return I(U(*parts), keep_above(0), keep_below(h))


def m_macron_acute(p, case=False):
    return _tone(p, case, 'lo', 'up')


def m_grave_macron(p, case=False):
    return _tone(p, case, 'down', 'lo')


def m_macron_grave(p, case=False):
    return _tone(p, case, 'hi', 'down')


def m_acute_macron(p, case=False):
    return _tone(p, case, 'up', 'hi')


def m_dblmacronbelow(p, case=False):
    # spans this letter's centre to the next one's: buildx places it 300 units right of a normal
    # below-mark (DOUBLE_MARKS)
    return rect(300 - 262, -p.Hb - 30, 300 + 262, -30)


X.MARKS.update({
    0x1DC4: ('uni1DC4', 'top', m_macron_acute),
    0x1DC5: ('uni1DC5', 'top', m_grave_macron),
    0x1DC6: ('uni1DC6', 'top', m_macron_grave),
    0x1DC7: ('uni1DC7', 'top', m_acute_macron),
    0x035F: ('uni035F', 'bottom', m_dblmacronbelow),
})
DOUBLE_MARKS = {0x035F}
