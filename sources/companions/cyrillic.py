"""Cyrillic: Google Fonts' Cyrillic Core, a few Macedonian letters and the localised forms.

Authored cubics in the project's drawing kit, one description for all four styles: weights come from the
face parameters, italics are the same drawings sheared by kit.finish, except for the cursive lowercase
forms the italic needs (the p.italic branches). Letters that share their shape with a Latin letter are
not drawn here (cyrtables.py copies the finished Latin glyph). Georgia and Noto Serif
were looked at for the essential structure of each letter; no outline was copied.

Each function returns (shape, left_sidebearing, right_reference, right_sidebearing), as uc.py and lc.py.
"""
from kit import (Shape, arch, ball, bowl, cap_serif, drop, dserif, flag, foot, ln, meet, move, on, oval, poly,
                 rect, spring_from, tf, turn)
from lc import LC, _end as lend, _hw, _o, _tops, _varms, _vee, head
from latin import _flat_head
from uc import UC, C, _arc_C, _beak, _lobe, _O, beak_down, stem

CYR = {}          # character -> drawing
LOCL = {}         # glyph name of a localised form -> (its character, drawing)
SIDES = {}        # character or glyph name -> Latin letters whose spacing each side follows (None: as drawn)
# the sides of the italic's cursive forms, which differ from those of the upright letter
# localised forms the Mono fits to its cell as another letter, the one they are drawn from
FIT_AS = {'uni0442.loclSRB': 'ш'}
ITALIC_SIDES = {'в': ('o', 'o'), 'г': ('s', 's'), 'ґ': ('n', None), 'д': ('o', 'o'), 'ц': ('u', None), 'ш': ('u', 'u'),
                'щ': ('u', None), 'џ': ('u', 'u'), 'м': (None, 'n'), 'uni0448.loclSRB': ('u', 'u'),
                'uni0442.loclSRB': ('u', 'u'), 'uni0434.loclSRB': ('o', None)}


def glyph(ch, left=None, right=None):
    def deco(fn):
        CYR[ch] = fn
        SIDES[ch] = (left, right)
        return fn
    return deco


def local(ch, tag, left=None, right=None):
    def deco(fn):
        name = 'uni%04X.locl%s' % (ord(ch), tag)
        LOCL[name] = (ch, fn)
        SIDES[name] = (left, right)
        return fn
    return deco


def latin(p, ch):
    """A private copy of a Latin capital or lowercase drawing."""
    s, lsb, ref, rsb = (UC if ch in UC else LC)[ch](p)
    return Shape(s), lsb, ref, rsb


def mirrored(shape, width):
    """The shape mirrored across x = width / 2."""
    return shape.mapped(lambda x, y: width - x, lambda x, y: y)


def moved(shape, dx, dy=0):
    return shape.mapped(lambda x, y: x + dx, lambda x, y: y + dy)


def rotated(shape, cx, cy):
    return shape.mapped(lambda x, y: 2 * cx - x, lambda x, y: 2 * cy - y)


def ink_right(shape, y0=1, y1=12):
    """Rightmost ink in a horizontal band."""
    band = Shape(shape).keep(rect(-3000, y0, 3000, y1))
    return band.p.bounds[2]


# ---------------------------------------------------------------- lowercase straight parts
def lserif(p, x0, x1, rl, rr, y=520):
    """Flat serif on top of a lowercase stem (the cap-derived lowercase letters)."""
    return cap_serif(p, x0, x1, rl, rr, y=y, T=p.v(40, 54, 40, 54), k=p.v(16, 22, 16, 22))


def lstem(p, s, x0, top=(None, None), bot=(None, None), w=None, flagged=True, footed=True):
    """x-height stem. Upright: flat top serif and foot with the given reaches (None: the face's own,
    0: flush). Italic: the head flag of n and u (unless a bar runs into the top) and a plain end."""
    w = p.S if w is None else w
    r = p.reach - 3
    tl, tr = (r if v is None else v for v in top)
    bl, br = (r if v is None else v for v in bot)
    if p.italic:
        if flagged:
            s.add(rect(x0, 0, x0 + w, 440), flag(p, x0, x0 + w, 532))
        else:
            s.add(rect(x0, 0, x0 + w, 519))
        return s
    s.add(rect(x0, 2, x0 + w, 518))
    if tl or tr:
        s.add(lserif(p, x0, x0 + w, tl, tr))
    if footed and (bl or br):
        s.add(foot(p, x0, x0 + w, bl, br))
    return s


def bar_t(p):
    """Thickness of a lowercase bar (the top of п т д, the arm of г)."""
    return p.v(53, 66, 49, 63)


def arm_beak(e, top, th, depth):
    """The hanging beak of a lowercase arm that ends at x = e."""
    return _beak(e, top, top - th, top - th - depth, th * .60, th * .62 + 10)


def left_beak(e, top, th, depth, tip, base):
    """A hanging beak whose upright face is at x = e, pointing left."""
    return tf(_beak(0, top, top - th, top - th - depth, tip, base), lambda x, y: e - x, lambda x, y: y)


def cap_left_beak(c, e, th, drop_=None):
    d = 700 - th - 98 if drop_ is None else drop_
    return left_beak(e, 700, th, 700 - th - d, c.th * .54, c.th * .62 + 12)


# ---------------------------------------------------------------- descenders
def tabs(s, width, shelf, depth, tip, base):
    """The two descenders of De: hanging beaks, the same hollow bracket as the arm beaks."""
    right = _beak(width, shelf, 0, depth, tip, base)
    s.add(right, tf(right, lambda x, y: width - x, lambda x, y: y))


def tail(p, s, cap, th=None, e=None):
    """Descender hung under the right end of a foot (the letters made from К Н Х Ч Ж). Returns the new
    right edge."""
    if th is None:
        th = p.v(58, 72, 54, 70) if cap else bar_t(p)
    e = ink_right(s) if e is None else e
    tip = p.v(34, 44, 32, 42) if cap else p.v(30, 40, 28, 38)
    base = p.v(48, 58, 46, 56) if cap else p.v(40, 50, 38, 48)
    depth = -150 if cap else -130
    end = e + p.v(14, 16, 14, 16)
    left = end - tip - base - 22
    edge = ink_right(s, th - 1.5, th + 1.5)                  # the shelf's corner is buried in the stem or
    left = max(left - 60, min(left, edge - 14))              # bracket above it, or it shows as a tooth
    s.add(rect(left, 0, end - 6, th))
    s.add(_beak(end, th, 0, depth, tip, base))
    return end


def centre_tail(p, s, m, cap):
    """The single descender under the middle of Dzhe. Under the italic's round floor it has no flare:
    a flat shoulder would leave the curve as a spur."""
    w = p.v(66, 96, 62, 92) if cap else p.v(56, 84, 54, 80)
    d = -150 if cap else -130
    h, f = w / 2, 26
    if p.italic and not cap:
        s.add([(m - h, 20), (m + h, 20), (m + h + 6, d), (m - h - 6, d)])
        return
    s.add([(m - h - f, 3), (m + h + f, 3), (m + h + 8, 1, m + h, -10, m + h, -34),
           (m + h + 7, d), (m - h - 7, d), (m - h, -34), (m - h, -10, m - h - 8, 1, m - h - f, 3)])


# ---------------------------------------------------------------- shared constructions
def aserif(xl, xr, left, right, y, up, T, k, curve=False):
    """The serif of a diagonal end, as kit.dserif, but the side where the stroke leans away from its
    serif (an open angle) is a plain corner: the tiny bracket of dserif shows there as a knob.
    curve: the capitals' curved serif (kit.curved_dserif), which has no bracket knob."""
    if curve:
        return dserif(xl, xr, left, right, y=y, up=up, T=T, k=k, curve=True)
    s = 1 if up else -1
    yt, yk = y + s * T, y + s * (T + k)
    c = dserif(xl, xr, left, right, y=y, up=up, T=T, k=k)
    lean_r, lean_l = xr(yk) > xr(yt), xl(yk) < xl(yt)
    if lean_r and right:
        end = max(xr(y), xr(yt) - 4) + right
        a = c.index((xr(yk + 2 * s) - .8, yk + 2 * s))
        c = [c[0], (end, y), (end, yt), (xr(yt), yt), (xr(yk), yk)] + c[a:]
    if lean_l and left:
        end = min(xl(y), xl(yt) + 4) - left
        a = c.index((xl(yk + 2 * s) + .8, yk + 2 * s))
        c = [(end, y)] + c[1:a + 1] + [(xl(yk), yk), (xl(yt), yt), (end, yt)]
    return c


def side(p, width, top, y0, jy, hr, hl, arm_serif, leg_serif, T, k):
    """Arm and leg of Ka to the right of a stem whose right edge is x = 0. In the italic lowercase
    they end in plain cuts, like the Latin italic k and x."""
    hr, hl = hr * p.hx, hl * p.hx
    ax = width - 30 * (1 if top > 600 else .75)
    plain = p.italic and top < 600
    if plain:
        ax = width - 6
    m = ax / (top - y0)
    arm = poly((-4, y0 - 4 / m), (ax, top), (ax - hr, top), (-4, y0 + (hr - 4) / m))
    jx = m * (jy - y0) - hr * .5
    high = top > 600
    a = (jx - hl * .56, jy - (8 if high else 6))
    b = (jx + hl * .44, jy + (46 if high else 40))
    leg = Shape(poly(a, b, (width, 0), (width - hl, 0)))
    edge = lambda y: m * (y - y0) - hr + 1
    leg.cut(poly((edge(110), 110), (edge(900), 900), (-300, 900), (-300, 110)))
    s = Shape(arm, leg)
    if not plain:
        al = ln((ax - hr, top), (ax - hr - m * 100, top - 100))
        s.add(aserif(al, lambda y: al(y) + hr, *arm_serif, y=top, up=False, T=T, k=k))
        s.add(aserif(ln(a, (width - hl, 0)), ln(b, (width, 0)), *leg_serif, y=0, up=True, T=T, k=k))
    return s


def curved_leg(p, top, x, w, turn_at, r, ball_x):
    """The thin left leg of El: upright under the top bar, sweeping out into a ball. The outer edge runs
    into the lowest point of the ball with a level tangent, so there is no flat sole."""
    bx, by = ball_x, -12 + r
    start = on(bx, by, r, 25)
    return [(x, top), (x + w, top), (x + w, turn_at),
            (x + w, turn_at * .38, bx + (x + w - bx) * .60, -12, bx, -12),
            *drop(bx, by, r, 270, -3.0 + 25 / 90),
            (start[0] + 9, start[1] - 20, x, turn_at * .36, x, turn_at + 36)]


def reversed_e(W, e, mid, mb, mt, xm, notch, ur, bu, bl, it, ib, top, cut_t, cut_b, wt, wb):
    """Ze: two bowls open to the left, each ending in a level cut like the S of the Regular. e is the
    left of the terminals, cut_t / cut_b their heights, wt / wb their widths; mb..mt the middle tongue,
    reaching left to xm; notch the waist on the right."""
    return [(e, cut_b), (e + wb, cut_b),
            (e + wb + 5, cut_b * .56, W * .31, ib, W * .48, ib),
            (W * .66, ib, W - bl, mid * .28, W - bl, mid * .52),
            (W - bl, mid * .76, W * .64, mb, W * .42, mb),
            (xm, mb), (xm, mt),
            (W * .61, mt, ur - bu, mt + (it - mt) * .21, ur - bu, mt + (it - mt) * .52),
            (ur - bu, mt + (it - mt) * .80, W * .61, it, W * .45, it),
            (W * .28, it, e + wt + 7, cut_t + (it - cut_t) * .58, e + wt, cut_t),
            (e, cut_t),
            (e + 2, cut_t + (top - cut_t) * .62, W * .24, top, W * .48, top),
            (W * .76, top, ur, top - (top - notch) * .20, ur, top - (top - notch) * .49),
            (ur, notch + (top - notch) * .28, W * .85, notch + 27 * top / 712, W * .725, notch),
            (W * .88, notch - 23 * top / 712, W, notch * .77, W, mid * .52),
            (W, mid * .19, W * .76, -12, W * .48, -12),
            (W * .22, -12, e, cut_b * .40, e, cut_b)]


def soft(p, c, s, x0, right, cap):
    """The bowl of the soft sign, springing from the stem that ends at x0."""
    if cap:
        outer, inner = _lobe(c, x0, right, 0, 418, c.O - 4, c.th + 2, c.th - 4, a=x0 + p.v(158, 146, 152, 140))
    else:
        t = bar_t(p)
        outer, inner = _lobe(None, x0, right, 0, p.v(300, 308, 296, 304), p.O - 8, t + 3, t - 3,
                             a=x0 + p.v(104, 94, 100, 90))
    s.add(outer)
    s.cut(inner)
    return s


def hung_hook(p, x1, x2, from_y, floor, bx, br):
    """A right leg x1..x2 that comes down from from_y, turns under and ends in a ball at the left."""
    by = floor + br
    c = on(bx, by, br, 25)
    turn_y = floor + (202 if floor < -100 else 150)
    fi = floor + p.v(52, 74, 50, 72)
    xf = c[0] + (x1 - c[0]) * .42
    return [(x1, from_y), (x2, from_y), (x2, turn_y),
            (x2, floor + (turn_y - floor) * .36, bx + (x2 - bx) * .62, floor, bx, floor),
            *drop(bx, by, br, 270, -3.0 + 25 / 90),
            meet(c, (.42, -.91), (xf, fi), (1, 0)),
            (xf + (x1 - xf) * .58, fi, x1, turn_y - (turn_y - fi) * .56, x1, turn_y + 4),
            (x1, from_y)]


# ================================================================ capitals
@glyph('Б', 'H', 'B')
def Be(p):
    c = C(p)
    S, th = c.S, c.th
    top, right = S + p.v(338, 336, 326, 324), S + p.v(394, 398, 380, 384)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=0)
    s.add(rect(S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, p.v(542, 530, 546, 534)))
    soft(p, c, s, S, right, True)
    return s, c.sb, right, p.v(42, 34, 40, 32)


def ghe(p, c, s, top, beaked=True):
    S, th = c.S, c.th
    stem(p, c, s, 0, tr=0, br=c.r + (22 if p.mono else 4))
    if beaked:
        s.add(rect(S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, p.v(540, 530, 544, 534)))
    else:
        s.add(rect(S - 2, 700 - th, top, 700))
    return s


def ghe_width(p, c):
    return c.S + p.v(318, 308, 304, 296) + (30 if p.mono else 0)


@glyph('Г', 'H')
def Ghe(p):
    c = C(p)
    top = ghe_width(p, c)
    return ghe(p, c, Shape(), top), c.sb, top, p.v(30, 22, 24, 18)


@glyph('Ґ', 'H')
def Gheup(p):
    c = C(p)
    top = ghe_width(p, c) - p.v(10, 10, 10, 10)
    s = ghe(p, c, Shape(), top, beaked=False)
    w = p.v(70, 100, 66, 96)
    s.add([(top - w, 700 - c.th), (top, 700 - c.th), (top + 14, 862), (top - w * .56, 848),
           (top - w * .62, 780, top - w * .82, 730, top - w, 698)])
    return s, c.sb, top + 14, p.v(24, 18, 20, 14)


def ghe_bar(p, c, s):
    th = c.th - 6
    s.add(rect(-p.v(60, 50, 56, 48), 352 - th / 2, c.S + p.v(150, 132, 142, 126), 352 + th / 2))
    return s


@glyph('Ғ')
def Ghestroke(p):
    c = C(p)
    top = ghe_width(p, c)
    s = ghe_bar(p, c, ghe(p, c, Shape(), top))
    return s, c.sb - p.v(22, 20, 22, 20), top, p.v(30, 22, 24, 18)


@local('Ғ', 'BSH')
def Ghestroke_bsh(p):
    """Bashkir preference: the stem carries on below the line and turns into a hook."""
    c = C(p)
    S = c.S
    top = ghe_width(p, c)
    s = Shape()
    stem(p, c, s, 0, tr=0, bot=False)
    s.add(rect(S - 2, 700 - c.th, top - 20, 700), beak_down(c, top, 700 - c.th, p.v(540, 530, 544, 534)))
    s.add(hung_hook(p, 0, S, 40, -236, -p.v(96, 84, 92, 80), p.v(48, 64, 46, 60)))
    ghe_bar(p, c, s)
    return s, p.v(176, 176, 170, 170), top, p.v(30, 22, 24, 18)


def tse(p, c, s, x1, e_extra=True):
    """Two capital stems on a bottom bar (Ц), the descender at the right."""
    S, th = c.S, c.th + 4
    stem(p, c, s, 0, tr=c.r - 8, br=0)
    stem(p, c, s, x1, tl=c.r - 8, bot=False)
    s.add(rect(S - 4, 0, x1 + S, th))
    e = x1 + S + p.v(48, 38, 46, 36)
    s.add(rect(x1 + S - 4, 0, e - 8, th))
    s.add(_beak(e, th, 0, -150, c.th * .54, c.th * .62 + 12))
    return e


@glyph('П', 'H', 'H')
def Pe(p):
    c = C(p)
    S = c.S
    x1 = S + p.v(370, 344, 356, 332)
    s = Shape()
    stem(p, c, s, 0, tr=0, br=c.r - 6)
    stem(p, c, s, x1, tl=0, bl=c.r - 6)
    s.add(rect(S - 2, 700 - c.th, x1 + 2, 700))
    return s, c.sb, x1 + S, c.sb


@glyph('Ц', 'H')
def Tse(p):
    c = C(p)
    s = Shape()
    e = tse(p, c, s, c.S + p.v(344, 316, 332, 306))
    return s, c.sb, e, p.v(26, 20, 22, 16)


def sha(p, c, s):
    S = c.S - p.v(4, 14, 4, 14)
    cn = p.v(236, 196, 228, 188)
    x1, x2 = S + cn, 2 * (S + cn)
    th = c.th + 4
    stem(p, c, s, 0, w=S, tr=c.r - 14, br=0)
    stem(p, c, s, x1, w=S, tl=c.r - 16, tr=c.r - 16, bot=False)
    stem(p, c, s, x2, w=S, tl=c.r - 14, bl=0)
    s.add(rect(S - 4, 0, x2 + 4, th))
    return x2 + S, th


@glyph('Ш', 'H', 'H')
def Sha(p):
    c = C(p)
    s = Shape()
    w, _ = sha(p, c, s)
    return s, c.sb, w, c.sb


@glyph('Щ', 'H')
def Shcha(p):
    c = C(p)
    s = Shape()
    S = c.S - p.v(4, 14, 4, 14)
    cn = p.v(236, 196, 228, 188)
    x1, x2 = S + cn, 2 * (S + cn)
    th = c.th + 4
    stem(p, c, s, 0, w=S, tr=c.r - 14, br=0)
    stem(p, c, s, x1, w=S, tl=c.r - 16, tr=c.r - 16, bot=False)
    stem(p, c, s, x2, w=S, tl=c.r - 14, bot=False)
    s.add(rect(S - 4, 0, x2 + S, th))
    e = x2 + S + p.v(48, 38, 46, 36)
    s.add(rect(x2 + S - 4, 0, e - 8, th))
    s.add(_beak(e, th, 0, -150, c.th * .54, c.th * .62 + 12))
    return s, c.sb, e, p.v(26, 20, 22, 16)


@glyph('Џ', 'H', 'H')
def Dzhe(p):
    c = C(p)
    S, th = c.S, c.th + 4
    x1 = S + p.v(356, 328, 344, 318)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 8, br=0)
    stem(p, c, s, x1, tl=c.r - 8, bl=0)
    s.add(rect(S - 4, 0, x1 + 4, th))
    centre_tail(p, s, (x1 + S) / 2, True)
    return s, c.sb, x1 + S, c.sb


def che(p, c, s):
    """The left arm of Че turning into the bar, and the full right stem."""
    S = c.S
    a = S - p.v(6, 12, 6, 12)
    x1 = S + p.v(310, 286, 300, 278)
    th = c.th - p.v(2, 4, 2, 4)
    low = 270
    s.add(cap_serif(p, 0, a, c.r - 8, c.r - 14, T=c.T, k=c.k, curve=True))
    s.add([(0, 698), (a, 698), (a, 478),
           (a, low + th + 54, a + 58, low + th, a + 160, low + th),
           (a + 228, low + th, x1 - 44, low + th + 18, x1 + 4, low + th + 40),
           (x1 + 4, low + 44),
           (x1 - 60, low + 14, x1 - 140, low, a + 136, low),
           (a * .30, low, 0, low + 70, 0, low + 190)])
    stem(p, c, s, x1, tl=c.r - 8)
    return x1


@glyph('Ч', None, 'H')
def Che(p):
    c = C(p)
    s = Shape()
    x1 = che(p, c, s)
    return s, c.sb - p.v(22, 18, 20, 16), x1 + c.S, c.sb


@glyph('Ҷ')
def Chedesc(p):
    c = C(p)
    s = Shape()
    che(p, c, s)
    e = tail(p, s, True)
    return s, c.sb - p.v(22, 18, 20, 16), e, p.v(26, 20, 22, 16)


@glyph('Ь', 'H', 'B')
def Soft(p):
    c = C(p)
    S = c.S
    right = S + p.v(388, 390, 374, 376)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 8, br=0)
    soft(p, c, s, S, right, True)
    return s, c.sb, right, p.v(42, 34, 40, 32)


@glyph('Ъ', None, 'B')
def Hard(p):
    c = C(p)
    S, th = c.S, c.th
    x0 = p.v(150, 150, 146, 146)
    right = x0 + S + p.v(382, 382, 368, 368)
    s = Shape()
    stem(p, c, s, x0, tl=0, tr=c.r - 10, br=0)
    s.add(rect(30, 700 - th, x0 + 2, 700), cap_left_beak(c, 10, th, p.v(528, 520, 532, 524)))
    soft(p, c, s, x0 + S, right, True)
    return s, p.v(22, 18, 26, 22), right, p.v(42, 34, 40, 32)


@glyph('Ы', 'H', 'H')
def Yeru(p):
    c = C(p)
    S = c.S
    right = S + p.v(344, 366, 332, 354)
    x1 = right + p.v(104, 78, 100, 74)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 8, br=0)
    soft(p, c, s, S, right, True)
    stem(p, c, s, x1)
    return s, c.sb, x1 + S, c.sb


def yat_leg(p, c, s, x0, cn, hooked, clear=0):
    """The shoulder and right leg of Tshe, Dje and Shha: a capital-height h."""
    S = c.S
    x1, x2 = x0 + S + cn, x0 + 2 * S + cn
    top, th = 474, c.th - p.v(2, 6, 2, 6)
    base = 190 if hooked else 0
    a = arch(p, x0 + S, x1, x2, top=top, thin=th, ys=top - 66, yi=top - 172, drop=196, base=base)
    s.add(a)
    if hooked:
        s.add(hung_hook(p, x1, x2, 200, -12, x0 + S + p.v(126, 114, 120, 108) + clear, p.v(48, 62, 46, 58)))
    else:
        s.add(foot(p, x1, x2, c.r - 8, c.r - 4, T=c.T, k=c.k, curve=True))
    return x2


def tshe_top(p, c, s, x0, short=0):
    """Т-like top of Tshe and Dje: the bar with a beak at each end, the stem and its foot (whose right
    serif can be shortened by `short`)."""
    S, th = c.S, c.th
    e = x0 + S + p.v(222, 192, 212, 184)
    s.add(rect(x0, 2, x0 + S, 699))
    s.add(foot(p, x0, x0 + S, c.r - 2, c.r - 8 - short, T=c.T, k=c.k, curve=True))
    s.add(rect(28, 700 - th, e - 18, 700))
    left = min(10, x0 - c.th * 1.16 - 20)                    # the beak's bracket ends clear of the stem
    s.add(cap_left_beak(c, left, th, p.v(528, 520, 532, 524)))
    s.add(beak_down(c, e, 700 - th, p.v(528, 520, 532, 524)))


@glyph('Ћ')
def Tshe(p):
    c = C(p)
    x0 = p.v(116, 112, 112, 108)
    s = Shape()
    tshe_top(p, c, s, x0)
    x2 = yat_leg(p, c, s, x0, p.v(272, 252, 262, 244), False)
    return s, p.v(22, 18, 24, 20), x2, c.sb - p.v(20, 16, 20, 16)


@glyph('Ђ')
def Dje(p):
    c = C(p)
    x0 = p.v(116, 112, 112, 108)
    s = Shape()
    short, clear = ((32, 18) if p.mono else (10, 5)) if p.bold else (0, 0)     # the ball stays clear of
    tshe_top(p, c, s, x0, short)                                                # the left stem's foot
    x2 = yat_leg(p, c, s, x0, p.v(272, 258, 262, 250), True, clear)
    return s, p.v(22, 18, 24, 20), x2, p.v(52, 42, 48, 38)


@glyph('Һ', 'H')
def Shha(p):
    c = C(p)
    s = Shape()
    stem(p, c, s, 0, br=c.r - 8, tr=c.r - 8)
    x2 = yat_leg(p, c, s, 0, p.v(300, 276, 290, 268), False)
    return s, c.sb, x2, c.sb - p.v(18, 14, 18, 14)


def soft_el(p, c, s, x1, right):
    soft(p, c, s, x1 + c.S, right, True)


@glyph('Љ', None, 'B')
def Lje(p):
    c = C(p)
    S, th = c.S, c.th
    x1, xl, w = p.v(430, 424, 416, 410), p.v(158, 152, 152, 146), p.v(66, 94, 62, 90)
    right = x1 + S + p.v(300, 300, 290, 290)
    s = Shape()
    stem(p, c, s, x1, tl=0, tr=c.r - 18, br=0)
    s.add(rect(xl + w - 4, 700 - (th - 6), x1 + 2, 700))
    s.add(curved_leg(p, 700, xl, w, 372, p.ball, p.ball + 2))
    s.add(cap_serif(p, xl, xl + w, 42, 0, T=c.T, k=c.k, curve=True))
    soft_el(p, c, s, x1, right)
    return s, 22, right, p.v(42, 34, 40, 32)


@glyph('Њ', 'H', 'B')
def Nje(p):
    c = C(p)
    S = c.S
    x1 = S + p.v(300, 262, 290, 254)
    right = x1 + S + p.v(300, 300, 290, 290)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 8, br=c.r - 8)
    stem(p, c, s, x1, tl=c.r - 8, bl=c.r - 8, tr=c.r - 18, br=0)
    s.add(rect(S - 2, 346 - (c.th - 64) / 2, x1 + 2, 412 + (c.th - 64) / 2))
    soft_el(p, c, s, x1, right)
    return s, c.sb, right, p.v(42, 34, 40, 32)


@glyph('Ю', 'H', 'O')
def Yu(p):
    c = C(p)
    S = c.S
    ox = S + p.v(130, 102, 124, 98)
    w = p.v(506, 540, 492, 524)
    outer, inner = _O(p, c, w)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 6, br=c.r - 6)
    s.add(rect(S - 2, 346 - (c.th - 64) / 2, ox + c.O * .5, 412 + (c.th - 64) / 2))
    s.add(moved(Shape(outer), ox))
    s.cut(moved(Shape(inner), ox))
    return s, c.sb, ox + w, c.sbr


def ukr_e(p, c):
    """The hand-drawn C with a middle bar (Є); mirrored it is Э (2026-12-27: the earlier ones kept an older C)."""
    import handkit                                        # here: handkit imports the modules that import this one
    s, _, w, _ = handkit._C(p)
    th = c.th - p.v(4, 6, 4, 6)
    s.add(rect(c.O - 12, 356 - th / 2, w * .70, 356 + th / 2))
    return s, w


@glyph('Є', 'O')
def Ie(p):
    c = C(p)
    s, w = ukr_e(p, c)
    return s, c.sbr, w, p.v(26, 20, 18, 16)


@glyph('Э', None, 'O')
def Erev(p):
    c = C(p)
    s, w = ukr_e(p, c)
    return mirrored(s, w), p.v(30, 24, 30, 24), w, c.sbr


def tcap_bar(c, s, x0, x1, y):
    th = c.th - 8
    s.add(rect(x0, y - th / 2, x1, y + th / 2))


@glyph('Ө', 'O', 'O')
def Obar(p):
    c = C(p)
    s, lsb, w, rsb = latin(p, 'O')
    tcap_bar(c, s, c.O - 10, w - c.O + 10, 352)
    return s, lsb, w, rsb


def turned_e(w, T, O, it, ib, y0, y1):
    """The construction of the Latin e at any height T."""
    k = (T + 12) / 544
    outer = [(w, y0), (w, y0 + 4),
             (w, y0 + (T - y0) * .60, w * .815, T, w * .495, T),
             (w * .185, T, 0, y0 + (T - y0) * .54, 0, y0 - 8),
             (0, y0 * .37, w * .21, -12, w * .50, -12),
             (w * .745, -12, w * .895, 48 * k, w * .965, 146 * k),
             (w * .795, 180 * k),
             (w * .745, 90 * k, w * .655, ib, w * .53, ib),
             (w * .365, ib, O, y0 * .50, O, y0)]
    eye = [(O, y1),
           (O + 2, y1 + (it - y1) * .66, w * .335, it, w * .485, it),
           (w * .645, it, w - O - 2, y1 + (it - y1) * .64, w - O + 2, y1)]
    s = Shape(outer)
    s.cut(eye)
    return s


@glyph('Ә', 'O', 'O')
def Schwa(p):
    c = C(p)
    w = p.v(560, 600, 544, 584)
    y0 = p.v(348, 338, 348, 338)
    s = turned_e(w, 712, c.O - 4, 712 - c.tt, -12 + c.tt, y0, y0 + c.th - 6)
    return rotated(s, w / 2, 350), c.sbr - 8, w, c.sbr


@glyph('Ұ')
def Ustraightstroke(p):
    c = C(p)
    s, lsb, W, rsb = latin(p, 'Y')
    th = c.th - 12
    mx = W * .50
    s.add(rect(mx - c.S / 2 - p.v(104, 90, 100, 86), 188 - th / 2, mx + c.S / 2 + p.v(104, 90, 100, 86),
               188 + th / 2))
    return s, lsb, W, rsb


@glyph('Қ', 'H')
def Kadesc(p):
    c = C(p)
    s, lsb, W, rsb = latin(p, 'K')
    e = tail(p, s, True)
    return s, lsb, e, p.v(16, 12, 12, 8)


@glyph('Ң', 'H')
def Endesc(p):
    c = C(p)
    S = c.S
    x1 = S + p.v(370, 344, 356, 332)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 6)
    stem(p, c, s, x1, tl=c.r - 6, bl=c.r - 6)
    s.add(rect(S - 2, 346 - (c.th - 64) / 2, x1 + 2, 412 + (c.th - 64) / 2))
    e = tail(p, s, True)
    return s, c.sb, e, p.v(26, 20, 22, 16)


@glyph('Ҳ')
def Hadesc(p):
    s, lsb, W, rsb = latin(p, 'X')
    e = tail(p, s, True)
    return s, lsb, e, p.v(18, 14, 12, 10)


def zhe_cap(p, c, s):
    S = c.S
    half = p.v(392, 392, 380, 380)
    right = side(p, half, 700, 266, 390, c.hr / p.hx + 6, c.hl / p.hx - 6, (30, 28), (24, 24), c.T, 16)
    stem(p, c, s, half, tl=c.r - 10, tr=c.r - 10, bl=c.r - 8, br=c.r - 8)
    s.add(moved(right, half + S), mirrored(right, half))
    return 2 * half + S


@glyph('Ж')
def Zhe(p):
    c = C(p)
    s = Shape()
    w = zhe_cap(p, c, s)
    return s, p.v(38, 32, 30, 26), w, p.v(38, 32, 30, 26)


@glyph('Җ')
def Zhedesc(p):
    c = C(p)
    s = Shape()
    zhe_cap(p, c, s)
    e = tail(p, s, True)
    return s, p.v(38, 32, 30, 26), e, p.v(16, 12, 12, 8)


@glyph('Д')
def De(p):
    c = C(p)
    S = c.S
    W = p.v(656, 690, 638, 672)
    shelf = c.th - p.v(6, 4, 4, 2)
    xr = W - 48 - S                             # left edge of the right stem
    lt, w = p.v(176, 166, 170, 160), p.v(68, 96, 64, 92)    # the thin leg: outer edge at the top, width
    s = Shape(rect(xr, 2, xr + S, 698))
    s.add(cap_serif(p, xr, xr + S, 0, c.r - 8, T=c.T, k=c.k, curve=True))
    s.add(rect(lt + w - 4, 700 - (c.th - 6), xr + 2, 700))
    b = p.v(112, 132, 108, 128)
    s.add([(lt, 700), (lt + w, 700), (lt + w, 430),
           (lt + w, 246, lt + 32, 118, lt - 24, shelf - 4),
           (lt - b, shelf - 4),
           (lt - 46, 150, lt, 288, lt, 482)])
    s.add(cap_serif(p, lt, lt + w, 44, 0, T=c.T, k=c.k, curve=True))
    s.add(rect(2, 0, W - 2, shelf))
    tabs(s, W, shelf, -150, c.th * .53, c.th * .62 + 11)
    return s, 26, W, 26


@local('Д', 'BGR')
def De_bgr(p):
    """Bulgarian De: pointed, on the same base and descenders."""
    c = C(p)
    W = p.v(650, 710, 632, 692)
    shelf = c.th - p.v(6, 4, 4, 2)
    inset = p.v(52, 44, 50, 42)
    a = W - 2 * inset
    flat = p.v(40, 72, 38, 68)
    mx = inset + a * .49
    thin, heavy = c.hr, c.hl * .96
    L, R = inset, inset + a
    ol, orr = ln((L, shelf), (mx - flat / 2, 706)), ln((R, shelf), (mx + flat / 2, 706))
    il = lambda y: ol(y) + thin
    ir = ln((R - heavy, shelf), (mx + flat / 2 - heavy * .92, 706))
    y = (ir(shelf) - il(shelf)) / ((il(700) - il(shelf)) / (700 - shelf) - (ir(700) - ir(shelf)) / (700 - shelf)) + shelf
    s = Shape(poly((ol(shelf - 4), shelf - 4), (mx - flat / 2, 706), (mx + flat / 2, 706),
                   (orr(shelf - 4), shelf - 4), (ir(shelf - 4), shelf - 4), (il(y), y),
                   (il(shelf - 4), shelf - 4)))
    s.add(rect(2, 0, W - 2, shelf))
    tabs(s, W, shelf, -150, c.th * .53, c.th * .62 + 11)
    return s, 26, W, 26


@glyph('Л', None, 'H')
def El(p):
    c = C(p)
    S, th = c.S, c.th
    x1, xl, w = p.v(484, 478, 468, 462), p.v(164, 156, 158, 150), p.v(66, 94, 62, 90)
    s = Shape()
    stem(p, c, s, x1, tl=0)
    s.add(rect(xl + w - 4, 700 - (th - 6), x1 + 2, 700))
    s.add(curved_leg(p, 700, xl, w, 372, p.ball, p.ball + 2))
    s.add(cap_serif(p, xl, xl + w, 42, 0, T=c.T, k=c.k, curve=True))
    return s, 22, x1 + S, c.sb


@local('Л', 'BGR')
def El_bgr(p):
    """Bulgarian El: the A without its bar."""
    c = C(p)
    W = p.v(578, 640, 560, 622)
    thin = c.hr
    foot_w, top_w = c.hl * p.v(1, .98, 1, .98), c.hl * p.v(1, .89, 1, .90)
    flat = p.v(42, 80, 40, 76)
    mx = W * .485
    L, R = mx - flat / 2, W - mx - flat / 2
    t = (W - foot_w - thin) / (L + R - foot_w + top_w)
    s = Shape(poly((0, 0), (L, 706), (mx + flat / 2, 706), (W, 0), (W - foot_w, 0),
                   (thin + L * t, 706 * t), (thin, 0)))
    ol, orr = ln((0, 0), (L, 706)), ln((W, 0), (mx + flat / 2, 706))
    il = lambda y: ol(y) + thin
    ir = ln((W - foot_w, 0), (mx + flat / 2 - top_w, 706))
    for a, b, l, r in ((ol, il, 32, 38), (ir, orr, 34, 34)):
        s.add(dserif(a, b, l * p.rx, r * p.rx, y=0, up=True, T=c.T, k=p.v(16, 22, 15, 20), curve=True))
    return s, p.v(30, 26, 10, 10), W, p.v(30, 26, 28, 26)


@glyph('З')
def Ze(p):
    c = C(p)
    W = p.v(468, 512, 452, 496)                              # bold strokes as heavy as the C's (2026-12-27)
    it, ib = 712 - c.tt, -12 + c.tt
    body = reversed_e(W, 12, 371, p.v(345, 336, 345, 336), p.v(397, 406, 393, 402), p.v(152, 158, 146, 152), 373,
                      W - 26, p.v(90, 149, 88, 143), p.v(98, 156, 96, 150), it, ib, 712, p.v(506, 498, 506, 498),
                      p.v(188, 194, 188, 194), p.v(53, 64, 50, 60), p.v(55, 68, 52, 64))
    return Shape(body), p.v(36, 30, 32, 28), W, p.v(42, 34, 36, 30)


@glyph('И', 'H', 'H')
def Ii(p):
    c = C(p)
    S = c.S
    x1 = S + p.v(378, 352, 364, 340)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 8, br=c.r - 6)
    stem(p, c, s, x1, tl=c.r - 6, bl=c.r - 8)
    y0, tv = p.v(72, 54, 70, 52), p.v(90, 132, 84, 124)
    y1 = 700 - y0 - tv
    k = (y1 - y0) / (x1 - S)
    s.add(poly((S - 4, y0 - 4 * k), (x1 + 4, y1 + 4 * k), (x1 + 4, y1 + tv + 4 * k), (S - 4, y0 + tv - 4 * k)))
    return s, c.sb, x1 + S, c.sb


@glyph('У')
def Ucyr(p):
    c = C(p)
    W = p.v(586, 628, 568, 610)
    hl, hr = c.hl - 4, c.hr + p.v(4, 8, 4, 8)
    mx, flat = W * .50, p.v(34, 60, 32, 56)
    left_edge = ln((0, 700), (mx - flat / 2, 120))
    right_edge = ln((W, 700), (mx + flat / 2 + 8, 150))
    yb = 150
    br = p.ball
    bx, by = W * .17, -12 + br
    cr = on(bx, by, br, 25)
    slope = (W - right_edge(yb)) / (700 - yb)
    ax = right_edge(yb)
    floor_in = -12 + p.v(54, 72, 50, 68)
    # the inside of the hook turns one way only: it leaves the stroke along its slope and flattens into
    # a floor that lies between the ball's flank and the point where that slope would reach it
    flank = cr[0] + (cr[1] - floor_in) * .46
    reach = ax - hr - (yb + 2 - floor_in) * slope
    xf = flank + (reach - flank) * .42
    s = Shape(poly((W - hr, 700), (W, 700), (ax, yb), (ax - hr, yb)))
    r_in = lambda y: right_edge(y) - hr
    cross = lambda f, g: (g(0) - f(0)) / ((f(1) - f(0)) - (g(1) - g(0)))
    y1 = cross(lambda y: left_edge(y) + hl, r_in)            # the crotch, and where the outer edge lands
    y0 = cross(left_edge, r_in)
    s.add(poly((0, 700), (hl, 700), (left_edge(y1 - 14) + hl, y1 - 14), (r_in(y0) + 12, y0 - 14), (r_in(y0), y0)))
    top = yb + 3                                             # a short overlap with the straight stroke
    ax_top = right_edge(top)
    s.add([(ax_top, top), (ax - 52 * slope, 52, ax - 100, -12, ax - 174, -12),
           (bx + br * .8, -12, bx + br * .4, -12, bx, -12),
           *drop(bx, by, br, 270, -3.0 + 25 / 90),
           meet(cr, (.42, -.91), (xf, floor_in), (1, 0)),
           meet((xf, floor_in), (1, 0), (ax_top - hr, top), (slope, 1)),
           (ax_top - hr, top)])
    for xl, xr, l, r in ((ln((0, 700), (mx - flat / 2, 120)), lambda y: left_edge(y) + hl, 30, 30),
                         (lambda y: right_edge(y) - hr, right_edge, 32, 32)):
        s.add(dserif(xl, xr, l * p.rx, r * p.rx, y=700, up=False, T=c.T, k=p.v(16, 22, 15, 20), curve=True))
    return s, p.v(30, 26, 38, 34), W, p.v(30, 26, 8, 8)


@glyph('Ф')
def Ef(p):
    c = C(p)
    S = c.S
    W = p.v(724, 790, 704, 770)
    return _ef_cap(p, c, S, W, 82, 618), p.v(44, 36, 40, 34), W, p.v(44, 36, 40, 34)


def _ef_cap(p, c, S, W, yb, yt):
    m = (W - S) / 2
    thick, thin = c.O - p.v(6, 10, 6, 10), c.tt - 3
    mid = (yb + yt) / 2
    left = [(m, yt - thin),
            (thick + (m - thick) * .36, yt - thin, thick, mid + (yt - thin - mid) * .62, thick, mid),
            (thick, mid - (mid - yb - thin) * .62, thick + (m - thick) * .36, yb + thin, m, yb + thin)]
    s = Shape(oval(0, yb, W, yt, k=.58))
    s.cut(left, tf(left, lambda x, y: W - x, lambda x, y: y))
    stem(p, c, s, m)
    return s


@local('Ф', 'BGR')
def Ef_bgr(p):
    """Bulgarian Ef: smaller bowls, so that the stem stands out above and below them."""
    c = C(p)
    S = c.S
    W = p.v(688, 756, 670, 736)
    return _ef_cap(p, c, S, W, 142, 566), p.v(44, 36, 40, 34), W, p.v(44, 36, 40, 34)


@glyph('Я', None, 'H')
def Ya(p):
    c = C(p)
    S = c.S
    right = S + p.v(368, 372, 356, 360)             # drawn as an R, then mirrored
    yb = p.v(322, 314, 322, 314)
    foot_r = S + p.v(486, 494, 470, 478)
    hl = c.hl - 6
    top_l = S + p.v(96, 58, 92, 54)
    outer, inner = _lobe(c, S, right, yb, 700, c.O - 6, c.th - 8, c.th - 6, a=S + p.v(138, 136, 132, 130))
    s = Shape()
    stem(p, c, s, 0, tr=0)
    s.add(outer)
    s.cut(inner)
    edge = ln((top_l + hl, yb + 26), (foot_r - 8, 0))
    cy = yb + 26                    # the leg's outer corner stays inside the bowl: where the bowl has already
    for _ in range(8):              # turned upward (condensed Bold) it moves up the leg's own line
        x = edge(cy)
        low = Shape(outer).keep(rect(x - 1, yb - 60, x + 1, yb + 200)).p.bounds[1]
        cy = max(yb + 26, min(low + 5, yb + c.th - 14))
    s.add(poly((top_l, yb + 6), (edge(cy), cy), (foot_r - 8, 0), (foot_r - 8 - hl, 0)))
    s.add(aserif(ln((top_l, yb + 6), (foot_r - 8 - hl, 0)), ln((top_l + hl, yb + 26), (foot_r - 8, 0)),
                 22 * p.rx, 24 * p.rx, y=0, up=True, T=c.T, k=p.v(16, 22, 15, 20), curve=True))
    return mirrored(s, foot_r), p.v(34, 28, 28, 22), foot_r, c.sb


# ================================================================ lowercase
@glyph('б', 'o', 'o')
def be(p):
    O = p.O
    W = p.co + 2 * O
    top = 506
    outer = oval(0, -12, W, top, tx=.512 * W, bx=.516 * W, ly=256, ry=238, k=.575)
    inner = oval(O, -12 + p.tb, W - O, top - p.tt, tx=.488 * W, bx=.505 * W, ly=248, ry=246, k=.585, ky=.60)
    t = O - p.v(4, 6, 6, 8)
    d = p.v(0, 20, 2, 20)
    rise = [(0, 256),
            (0, 560, 64, 700, 212, 724),
            (270, 733, 318, 740, 350, 764),
            (386, 742),
            (340, 672 - d, 284, 664 - d, 222, 658 - d),
            (t + 46, 648 - d, t, 566, t, 420),
            (t, 256)]
    s = Shape(outer, rise)
    s.cut(inner)
    return s, p.sb_rd, W, p.sb_rd


@local('б', 'SRB')
def be_srb(p):
    """Serbian be: the ascender runs from the bowl up to the left and over to the right, like delta."""
    O = p.O
    W = p.co + 2 * O - p.v(4, 4, 4, 4)
    top = 462
    outer = oval(0, -12, W, top, tx=.50 * W, bx=.505 * W, ly=226, ry=222, k=.578)
    inner = oval(O, -12 + p.tb, W - O, top - p.tt, tx=.49 * W, bx=.50 * W, ly=222, ry=224, k=.59, ky=.60)
    t = p.v(66, 96, 62, 92)
    h = p.v(62, 80, 58, 76)
    up = [(W * .86, 330),
          (W * .70, 448, W * .13, 500, W * .13, 626),
          (W * .13, 714, W * .32, 760, W * .56, 760),
          (W * .70, 760, W * .77, 752, W * .84, 766),
          (W * .93, 742),
          (W * .84, 760 - h - 6, W * .72, 760 - h, W * .56, 760 - h),
          (W * .40, 760 - h, W * .13 + t, 668, W * .13 + t, 632),
          (W * .13 + t, 560, W * .82, 520, W * .96, 316)]
    s = Shape(outer, up)
    s.cut(inner)
    return s, p.sb_rd, W, p.sb_rd


def ve_italic(p):
    """The cursive ve: one rounded left side carrying a small upper bowl on a larger lower one. Both
    counters rest on the bar with a corner at the left side, which keeps it from reading as a figure 8."""
    O = p.O
    W = p.co + 2 * O - p.v(14, 14, 16, 16)
    wb = p.v(262, 252, 264, 254)                        # under side of the bar
    wt = wb + p.v(46, 56, 44, 54)                       # its upper side
    ur = W - p.v(30, 26, 30, 26)                        # the upper bowl stands inside the lower
    nx = ur - p.v(58, 54, 58, 54)                       # where the two bowls meet on the right
    tx, bx = .54 * W, .49 * W
    outer = [(tx, 532),
             (tx + .64 * (ur - tx), 532, ur, 494, ur, 425),
             (ur, 366, nx + .60 * (ur - nx), 322, nx, wt - 8),
             (nx + .70 * (W - nx), wt - 30, W, 218, W, 142),
             (W, 50, bx + .60 * (W - bx), -12, bx, -12),
             (.34 * bx, -12, 0, 74, 0, 232),
             (0, 416, .34 * tx, 532, tx, 532)]
    li, ri = O + 2, W - O                               # the lower counter
    bot = -12 + p.tb
    low = [(li, wb),
           (.50 * W, wb + 8),
           (ri - .30 * (ri - .50 * W), wb + 2, ri, 214, ri, 142),
           (ri, 82, bx + .62 * (ri - bx), bot, bx - 4, bot),
           (li + .30 * (bx - li), bot, li, bot + 44, li, 138)]
    ul, ux, top = O + 8, ur - O + p.v(12, 20, 12, 20), 532 - p.tt       # the upper counter
    mid = .56 * W
    up = [(ul, wt),
          (ul + 14, wt + .55 * (top - wt), ul + .45 * (mid - ul), top, mid, top),
          (mid + .62 * (ux - mid), top, ux, top - 36, ux, 418),
          (ux, 358, mid + .20 * (ux - mid), wt + 6, .42 * W, wt)]
    s = Shape(outer)
    s.cut(low, up)
    return s, p.sb_rd, W, p.sb_rd


@glyph('в', 'n', None)
def ve(p):
    if p.italic:
        return ve_italic(p)
    S = p.S
    t = p.v(48, 60, 45, 57)
    ur, lr = S + p.v(228, 222, 218, 212), S + p.v(258, 254, 248, 244)
    waist = 270
    o1, i1 = _lobe(None, S, ur, waist - t / 2, 520, p.O - p.v(24, 30, 24, 30), t, t, a=S + p.v(86, 76, 82, 72))
    o2, i2 = _lobe(None, S, lr, 0, waist + t / 2, p.O - p.v(12, 16, 12, 16), t + 4, t, a=S + p.v(98, 88, 94, 84))
    s = lstem(p, Shape(), 0, top=(None, 0), bot=(None, 0))
    s.add(o1, o2)
    s.cut(i1, i2)
    return s, p.sb_st, lr, p.v(36, 28, 34, 26)


@local('в', 'BGR', 'n', None)
def ve_bgr(p):
    """Bulgarian ve: with an ascender, the upper bowl standing above the x-height."""
    S = p.S
    t = p.v(50, 62, 47, 59)
    ur, lr = S + p.v(212, 214, 204, 206), S + p.v(274, 266, 264, 256)
    waist = 416
    top = 758 if p.italic else 750                  # italic: the bowl runs out of the head's high corner
    o1, i1 = _lobe(None, S, ur, waist - t / 2, top, p.O - p.v(24, 32, 24, 32), t, t, a=S + p.v(80, 70, 76, 66))
    low = 0 if p.italic else -4                     # italic: level with the stem's plain end
    o2, i2 = _lobe(None, S, lr, low, waist + t / 2, p.O - p.v(8, 12, 8, 12), t + 4, t, a=S + p.v(104, 94, 100, 90))
    if p.italic:
        s = Shape(rect(0, 0, S, 690), head(p, 0, top))
    else:
        s = Shape(rect(0, 2, S, 748), lserif(p, 0, S, p.reach - 3, 0, y=750), foot(p, 0, S, p.reach - 3, 0))
    s.add(o1, o2)
    s.cut(i1, i2)
    return s, p.sb_st, lr, p.v(36, 28, 34, 26)


def ghe_low_width(p):
    return p.S + p.v(230, 222, 220, 214) + (30 if p.mono else 0)


def ghe_low(p, s, top, beaked=True):
    t = bar_t(p)
    lstem(p, s, 0, top=(None, 0), bot=(None, p.reach + (22 if p.mono else 4)), flagged=False)
    if beaked:
        s.add(rect(p.S - 2, 520 - t, top - 16, 520), arm_beak(top, 520, t, p.v(72, 74, 70, 72)))
    else:
        s.add(rect(p.S - 2, 520 - t, top, 520))
    return s


@glyph('г', 'n')
def ge(p):
    if p.italic:
        return ge_italic(p)
    top = ghe_low_width(p)
    return ghe_low(p, Shape(), top), p.sb_st, top, p.v(24, 18, 20, 14)


def ge_italic(p):
    """The cursive ge: the s turned the other way."""
    s, lsb, W, rsb = latin(p, 's')
    return mirrored(s, W), rsb, W, lsb


@glyph('ґ', 'n')
def geup(p):
    top = ghe_low_width(p) - 8
    s = ghe_low(p, Shape(), top, beaked=False)
    t, w = bar_t(p), p.v(60, 86, 56, 82)
    s.add([(top - w, 520 - t), (top, 520 - t), (top + 12, 668), (top - w * .56, 656),
           (top - w * .62, 592, top - w * .82, 548, top - w, 519)])
    return s, p.sb_st, top + 12, p.v(18, 14, 14, 10)


def ge_bar(p, s):
    t = bar_t(p) - 6
    s.add(rect(-p.v(46, 38, 42, 36), 252 - t / 2, p.S + p.v(124, 110, 118, 104), 252 + t / 2))
    return s


@glyph('ғ')
def gestroke(p):
    top = ghe_low_width(p)
    s = ge_bar(p, ghe_low(p, Shape(), top))
    return s, p.sb_st - p.v(16, 14, 16, 14), top, p.v(24, 18, 20, 14)


@local('ғ', 'BSH')
def gestroke_bsh(p):
    S = p.S
    top = ghe_low_width(p)
    t = bar_t(p)
    s = lstem(p, Shape(), 0, top=(None, 0), footed=False, flagged=False)
    s.add(rect(S - 2, 520 - t, top - 16, 520), arm_beak(top, 520, t, p.v(72, 74, 70, 72)))
    s.add(hung_hook(p, 0, S, 40, -236, -p.v(88, 76, 84, 72), p.v(45, 60, 43, 58)))
    ge_bar(p, s)
    return s, p.v(158, 160, 152, 154), top, p.v(24, 18, 20, 14)


@glyph('д')
def de(p):
    if p.italic:
        return de_italic(p)
    S = p.S
    W = p.v(488, 520, 470, 502)
    shelf = bar_t(p) - 2
    xr = W - 42 - S
    lt, w = p.v(126, 116, 122, 112), p.v(60, 88, 56, 84)
    s = Shape(rect(xr, 2, xr + S, 518))
    s.add(lserif(p, xr, xr + S, 0, 40))
    s.add(rect(lt + w - 4, 520 - bar_t(p) + 2, xr + 2, 520))
    s.add([(lt, 520), (lt + w, 520), (lt + w, 330),
           (lt + w, 200, lt + 28, 102, lt - 14, shelf - 4),
           (lt - p.v(94, 112, 90, 108), shelf - 4),
           (lt - 38, 118, lt, 214, lt, 356)])
    s.add(lserif(p, lt, lt + w, 36, 0))
    s.add(rect(2, 0, W - 2, shelf))
    tabs(s, W, shelf, -128, p.v(30, 39, 28, 37), p.v(42, 52, 40, 50))
    return s, 24, W, 24


def de_italic(p):
    """The cursive de: a round bowl whose right side rises into an ascender and bends back to the left."""
    O = p.O
    W = p.co + 2 * O
    top = 486
    outer = oval(0, -12, W, top, tx=.49 * W, bx=.49 * W, ly=232, ry=236, k=.578)
    inner = oval(O, -12 + p.tb, W - O, top - p.tt, tx=.49 * W, bx=.49 * W, ly=232, ry=234, k=.59, ky=.60)
    t = O - p.v(10, 18, 10, 18)
    h = p.v(58, 74, 55, 71)
    neck = [(W, 236),
            (W, 560, W * .80, 762, W * .49, 762),
            (W * .34, 762, W * .22, 738, W * .12, 694),
            (W * .19, 652),
            (W * .27, 686, W * .37, 762 - h, W * .49, 762 - h),
            (W * .68, 762 - h, W - t, 578, W - t, 380),
            (W - t, 236)]
    s = Shape(outer, neck)
    s.cut(inner)
    return s, p.sb_rd, W, p.sb_rd


def de_g(p):
    """The g-like cursive de of Serbian (and Bulgarian) italic: a single-storey g."""
    S, br = p.S, p.ball * .96
    right = S + p.co + p.O - p.v(0, 0, 6, 6)
    outer, inner = bowl(p, S, right)
    s = Shape(turn(outer, right / 2, 260))
    s.cut(turn(inner, right / 2, 260))
    s.add(poly((right - S, 0), (right, 0), (right, 534), (right - S, 508)))
    s.add(hung_hook(p, right - S, right, 20, -236, right - S - p.v(168, 160, 164, 156), br))
    return s, p.sb_rd, right, p.sb_st


def _zhe_low(p, mid_top=None):
    S = p.S
    half = p.v(312, 318, 302, 308)
    right = side(p, half, 520, 172, 294, 66, p.v(94, 146, 90, 140), (28, 26), (24, 20), p.v(40, 54, 40, 54),
                 p.v(13, 18, 12, 17))
    s = Shape()
    if mid_top:
        s.add(rect(half, 0, half + S, 690), head(p, half, 758))
        if not p.italic:
            s.add(foot(p, half, half + S, 40, 40))
    else:
        lstem(p, s, half, top=(38, 38), bot=(40, 40))
    s.add(moved(right, half + S), mirrored(right, half))
    return s, 2 * half + S


@glyph('ж')
def zhe(p):
    s, w = _zhe_low(p)
    return s, p.v(34, 28, 28, 24), w, p.v(34, 28, 28, 24)


@local('ж', 'BGR')
def zhe_bgr(p):
    s, w = _zhe_low(p, mid_top=True)
    return s, p.v(34, 28, 28, 24), w, p.v(34, 28, 28, 24)


@glyph('җ')
def zhedesc(p):
    s, w = _zhe_low(p)
    e = tail(p, s, False)
    return s, p.v(34, 28, 28, 24), e, p.v(14, 10, 10, 8)


@glyph('з')
def ze(p):
    W = p.v(390, 436, 376, 422)
    it, ib = 532 - p.tt + 2, -12 + p.tb - 2
    body = reversed_e(W, 10, 275, p.v(251, 244, 251, 244), p.v(299, 308, 295, 304), p.v(128, 134, 122, 128), 275,
                      W - 22, p.v(80, 133, 78, 133), p.v(88, 140, 86, 140), it, ib, 532, p.v(398, 392, 398, 392),
                      p.v(124, 130, 124, 130), p.v(52, 62, 48, 58), p.v(55, 66, 51, 62))
    return Shape(body), p.v(28, 24, 26, 22), W, p.v(34, 28, 30, 24)


@local('з', 'BGR')
def ze_bgr(p):
    """Bulgarian ze: the lower bowl drops below the line and ends in a ball."""
    W = p.v(392, 436, 378, 422)
    it = 532 - p.tt + 2
    wt = p.v(52, 62, 48, 58)
    ur = W - 22
    bu, bl = p.v(80, 133, 78, 133), p.v(88, 140, 86, 140)
    mb, mt = p.v(236, 228, 236, 228), p.v(286, 294, 282, 290)
    br = p.v(48, 64, 46, 62)
    floor = -240
    fi = floor + p.v(56, 70, 52, 66)
    bx, by = 8 + br, floor + br
    cr = on(bx, by, br, 25)
    body = [(10, 398), (10 + wt, 398),
            (10 + wt + 7, 398 + (it - 398) * .58, W * .28, it, W * .45, it),
            (W * .61, it, ur - bu, mt + (it - mt) * .80, ur - bu, mt + (it - mt) * .52),
            (ur - bu, mt + (it - mt) * .21, W * .61, mt, W * .38, mt),
            (W * .31, mt), (W * .31, mb),
            (W * .66, mb, W - bl, 150, W - bl, 50),
            (W - bl, -84, W * .72, fi, W * .54, fi),
            meet((W * .54, fi), (-1, 0), cr, (-.42, .91)),
            *drop(bx, by, br, 25, 3.0 - 25 / 90),
            (bx + (W * .50 - bx) * .5, floor, W * .40, floor, W * .52, floor),
            (W * .80, floor, W, -112, W, 60),
            (W, 168, W * .86, 240, W * .70, 262),
            (W * .84, 286, ur, 330, ur, 400),
            (ur, 480, W * .76, 532, W * .48, 532),
            (W * .24, 532, 12, 398 + 134 * .62, 10, 398)]
    return Shape(body), p.v(28, 24, 26, 22), W, p.v(34, 28, 30, 24)


@glyph('и', 'n', 'n')
def ii(p):
    S = p.S
    x1 = S + p.v(246, 204, 236, 196)
    s = Shape()
    lstem(p, s, 0, top=(None, p.reach - 12), bot=(None, p.reach - 10))
    lstem(p, s, x1, top=(p.reach - 10, None), bot=(p.reach - 12, None))
    y0, tv = p.v(46, 34, 46, 34), p.v(96, 134, 90, 126)
    y1 = 520 - y0 - tv
    k = (y1 - y0) / (x1 - S)
    s.add(poly((S - 4, y0 - 4 * k), (x1 + 4, y1 + 4 * k), (x1 + 4, y1 + tv + 4 * k), (S - 4, y0 + tv - 4 * k)))
    return s, p.sb_st, x1 + S, p.sb_st


def _ka(p, s):
    S = p.S
    reach = p.v(326, 332, 314, 320)
    right = side(p, reach, 520, 168, 292, 68, p.v(98, 150, 94, 144), (30, 28), (26, 20), p.v(40, 54, 40, 54),
                 p.v(13, 18, 12, 17))
    lstem(p, s, 0, top=(p.reach - 6, p.reach - 10), bot=(p.reach - 3, p.reach - 8))
    s.add(moved(right, S))
    return S + reach


@glyph('к', 'n')
def ka(p):
    s = Shape()
    w = _ka(p, s)
    return s, p.sb_st, w, p.v(32, 26, 20, 16)


@glyph('қ', 'n')
def kadesc(p):
    s = Shape()
    _ka(p, s)
    e = tail(p, s, False)
    return s, p.sb_st, e, p.v(12, 10, 8, 6)


@glyph('л', None, 'n')
def el(p):
    S = p.S
    x1, xl, w = p.v(334, 340, 322, 328), p.v(118, 112, 112, 106), p.v(60, 88, 56, 84)
    s = Shape()
    lstem(p, s, x1, top=(0, 42), flagged=False)
    s.add(rect(xl + w - 4, 520 - bar_t(p) + 2, x1 + 2, 520))
    s.add(curved_leg(p, 520, xl, w, 276, p.v(45, 62, 43, 60), p.v(47, 64, 45, 62)))
    if not p.italic:
        s.add(lserif(p, xl, xl + w, 34, 0))
    return s, 20, x1 + S, p.sb_st - 4


@local('л', 'BGR')
def el_bgr(p):
    """Bulgarian el: the small lambda, an inverted v."""
    W = p.v(444, 496, 430, 470)
    hl, hr = _hw(p)
    flat = p.v(40, 64, 38, 60)
    s = Shape(turn(_vee(W, hl, hr, flat, top=530, bot=0), W / 2, 265))
    (ol, il), (ir, orr) = _varms(W, hl, hr, flat, top=530, bot=0)
    if not p.italic:
        es = p.v(36, 28, 36, 28)
        for a, b in ((orr, ir), (il, ol)):
            xl = (lambda f: lambda y: W - f(530 - y))(a)
            xr = (lambda f: lambda y: W - f(530 - y))(b)
            lend(p, s, xl, xr, es, es, y=0, up=True)
    return s, p.v(34, 28, 20, 18), W, p.v(34, 28, 30, 26)


@glyph('м', 'n', 'n')
def em(p):
    S = p.S
    tl = p.v(64, 78, 60, 74)
    tr = p.v(84, 130, 80, 124)
    W = p.v(560, 640, 540, 620)
    dt = p.v(98, 150, 92, 142)
    thin = p.v(72, 86, 68, 82)
    flat = p.v(24, 40, 22, 38)
    if p.mono:
        tl, tr, dt, thin = p.v(54, 76, 52, 72), p.v(68, 104, 66, 100), p.v(86, 128, 82, 122), p.v(48, 62, 46, 60)
        W, flat = p.v(436, 452, 428, 444), p.v(20, 32, 20, 30)
    mx = W * .50
    by = 104
    bx = mx + flat * .9 if p.mono else (520 - by) / 530 * (mx - flat / 2) + dt
    s = Shape(rect(W - tr, 2, W, 519))
    s.add(poly((tl * .2, 520), (dt + 8, 520), (bx, by), (mx + flat / 2, -10), (mx - flat / 2, -10)))
    s.add(poly((mx - flat / 2, -10), (mx + flat / 2, -10), (W - tr + 18, 470), (W - tr + 18, 520),
               (W - tr - 20, 520), (mx - flat / 2 - thin * .42, 66)))
    if p.italic:
        s.add(curved_leg(p, 520, tl * .2 + 4, tl, 300, p.v(40, 54, 38, 52), p.v(2, 0, 0, -2) - 20))
        s.add(rect(W - tr, 0, W, 519))
    else:
        s.add(rect(0, 2, tl, 519))
        s.add(lserif(p, 0, tl, 40, 0), foot(p, 0, tl, 36, 36))
        s.add(lserif(p, W - tr, W, 0, 40), foot(p, W - tr, W, p.v(34, 28, 34, 28), 40))
    return s, p.v(58, 52, 56, 50), W, p.v(56, 50, 52, 48)


def _en(p, s, x1):
    S = p.S
    lstem(p, s, 0, top=(None, p.reach - 12), bot=(None, p.reach - 10))
    lstem(p, s, x1, top=(p.reach - 12, None), bot=(p.reach - 10, None))
    t = bar_t(p)
    s.add(rect(S - 2, 270 - t / 2, x1 + 2, 270 + t / 2))


def en_x(p):
    return p.S + p.v(244, 200, 232, 192)


@glyph('н', 'n', 'n')
def en(p):
    s = Shape()
    x1 = en_x(p)
    _en(p, s, x1)
    return s, p.sb_st, x1 + p.S, p.sb_st


@glyph('ң', 'n')
def endesc(p):
    s = Shape()
    _en(p, s, en_x(p))
    e = tail(p, s, False)
    return s, p.sb_st, e, p.v(20, 16, 18, 14)


@glyph('п', 'n', 'n')
def pe(p):
    S = p.S
    x1 = S + p.v(244, 200, 232, 192)
    s = Shape()
    lstem(p, s, 0, top=(None, 0), bot=(None, p.reach - 8))
    lstem(p, s, x1, top=(0, None), bot=(p.reach - 8, None))
    s.add(rect(S - 2, 520 - bar_t(p), x1 + 2, 520))
    return s, p.sb_st, x1 + S, p.sb_st


@glyph('т')
def te(p):
    S = p.S
    W = p.v(430, 478, 414, 462)
    t = bar_t(p) + 2
    x0 = (W - S) / 2
    s = Shape(rect(x0, 2, x0 + S, 519))
    s.add(foot(p, x0, x0 + S, p.v(62, 52, 58, 50), p.v(62, 52, 58, 50)))
    s.add(rect(24, 520 - t, W - 24, 520))
    right = _beak(W, 520, 520 - t, 520 - t - p.v(76, 80, 74, 78), t * .62, t * .66 + 12)
    s.add(right, tf(right, lambda x, y: W - x, lambda x, y: y))
    return s, p.v(18, 16, 20, 18), W, p.v(18, 16, 12, 12)


def _tse(p, s, x1):
    S, t = p.S, bar_t(p)
    lstem(p, s, 0, top=(None, p.reach - 12), bot=(None, 0))
    lstem(p, s, x1, top=(p.reach - 12, None), footed=False)
    s.add(rect(S - 4, 0, x1 + S, t))
    e = x1 + S + p.v(42, 34, 40, 32)
    s.add(rect(x1 + S - 4, 0, e - 6, t))
    s.add(_beak(e, t, 0, -130, p.v(30, 40, 28, 38), p.v(40, 50, 38, 48)))
    return e


def _u_tail(p):
    """Italic tse: the Latin italic u with the descender at its right."""
    s, lsb, x2, rsb = latin(p, 'u')
    e = tail(p, s, False, e=x2 + p.v(26, 20, 26, 20))
    return s, lsb, e, p.v(20, 16, 18, 14)


@glyph('ц', 'n')
def tse_low(p):
    if p.italic:
        return _u_tail(p)
    s = Shape()
    e = _tse(p, s, p.S + p.v(228, 188, 218, 180))
    return s, p.sb_st, e, p.v(24, 18, 22, 16)


def sha_measures(p):
    S = p.S - p.v(4, 14, 4, 14)
    cn = p.v(176, 138, 170, 132)
    return S, cn


def _sha(p, s, right_open):
    """Upright sha (three stems on a bar); returns the right edge."""
    S, cn = sha_measures(p)
    x1, x2 = S + cn, 2 * (S + cn)
    t = bar_t(p)
    r = p.reach - 14
    lstem(p, s, 0, top=(None, r), bot=(None, 0), w=S)
    lstem(p, s, x1, top=(r, r), w=S, footed=False)
    lstem(p, s, x2, top=(r, None), bot=(0, None), w=S, footed=not right_open)
    s.add(rect(S - 4, 0, x2 + (S if right_open else 4), t))
    return x2 + S


def sha_italic(p):
    """The cursive sha: the m turned over."""
    S = p.S
    cm = p.cm or p.v(176, 150, 166, 142)
    a2, a3 = S + cm, 2 * S + 2 * cm
    W = a3 + S
    kw = dict(base=200, apex=p.v(.45, .45, .51, .51), drop=p.v(230, 226, 252, 246))
    if p.cm:                            # narrow Mono counters: the flatter shoulder of the Mono m, turned
        kw.update(drop=p.v(170, 160, 188, 180), ys=p.v(463, 458, 428, 426), yi=p.v(386, 380, 336, 330),
                  apex=p.v(.45, .45, .49, .49))
    first = arch(p, S, a2, a2 + S, **kw)
    second = spring_from(first, arch(p, a2 + S, a3, a3 + S, **kw), S * .22)
    s = Shape(turn(first, W / 2, 260), turn(second, W / 2, 260))
    for x, low in ((0, 290), (a2, 290), (a3, 0)):
        s.add(rect(x, low, x + S, 440), head(p, x))
    return s, W


@glyph('ш', 'n', 'n')
def sha_low(p):
    if p.italic:
        s, W = sha_italic(p)
        return s, p.sb_st - 4, W, p.sb_st
    s = Shape()
    w = _sha(p, s, False)
    return s, p.sb_st, w, p.sb_st


@glyph('щ', 'n')
def shcha_low(p):
    if p.italic:
        s, W = sha_italic(p)
        e = tail(p, s, False, e=W + p.v(26, 20, 26, 20))
        return s, p.sb_st - 4, e, p.v(20, 16, 18, 14)
    s = Shape()
    w = _sha(p, s, True)
    t = bar_t(p)
    e = w + p.v(42, 34, 40, 32)
    s.add(rect(w - 4, 0, e - 6, t))
    s.add(_beak(e, t, 0, -130, p.v(30, 40, 28, 38), p.v(40, 50, 38, 48)))
    return s, p.sb_st, e, p.v(24, 18, 22, 16)


@glyph('џ', 'n', 'n')
def dzhe_low(p):
    S = p.S
    if p.italic:
        s, lsb, x2, rsb = latin(p, 'u')
        centre_tail(p, s, x2 * .40, False)                   # under the lowest point of the bowl
        return s, lsb, x2, rsb
    x1 = S + p.v(236, 196, 226, 188)
    t = bar_t(p)
    s = Shape()
    lstem(p, s, 0, top=(None, p.reach - 12), bot=(None, 0))
    lstem(p, s, x1, top=(p.reach - 12, None), bot=(0, None))
    s.add(rect(S - 4, 0, x1 + 4, t))
    centre_tail(p, s, (x1 + S) / 2, False)
    return s, p.sb_st, x1 + S, p.sb_st


def _che(p, s):
    S = p.S
    a = S - p.v(4, 8, 4, 8)
    x1 = S + p.v(224, 192, 214, 184)
    t = bar_t(p)
    low = 190
    if p.italic:
        s.add(flag(p, 0, a, 532))
        top = 440
    else:
        s.add(lserif(p, 0, a, p.reach - 8, p.reach - 14))
        top = 518
    s.add([(0, top), (a, top), (a, 350),
           (a, low + t + 44, a + 44, low + t, a + 118, low + t),
           (a + 164, low + t, x1 - 30, low + t + 14, x1 + 4, low + t + 32),
           (x1 + 4, low + 34),
           (x1 - 46, low + 10, x1 - 104, low, a + 100, low),
           (a * .30, low, 0, low + 54, 0, low + 142)])
    lstem(p, s, x1, top=(p.reach - 10, None))
    return x1


@glyph('ч', None, 'n')
def che_low(p):
    s = Shape()
    x1 = _che(p, s)
    return s, p.sb_st - p.v(16, 14, 16, 14), x1 + p.S, p.sb_st


@glyph('ҷ')
def chedesc(p):
    s = Shape()
    _che(p, s)
    e = tail(p, s, False)
    return s, p.sb_st - p.v(16, 14, 16, 14), e, p.v(20, 16, 18, 14)


@glyph('ь', 'n')
def soft_low(p):
    S = p.S
    right = S + p.v(266, 262, 256, 252)
    s = lstem(p, Shape(), 0, top=(None, p.reach - 12), bot=(None, 0))
    soft(p, None, s, S, right, False)
    return s, p.sb_st, right, p.v(36, 28, 34, 26)


@glyph('ъ')
def hard_low(p):
    S, t = p.S, bar_t(p)
    x0 = p.v(104, 100, 100, 96)
    right = x0 + S + p.v(262, 256, 252, 246)
    s = lstem(p, Shape(), x0, top=(0, p.reach - 14), bot=(p.reach - 10, 0), flagged=False)
    s.add(rect(26, 520 - t, x0 + 2, 520), left_beak(8, 520, t, p.v(68, 72, 66, 70), t * .62, t * .62 + 10))
    soft(p, None, s, x0 + S, right, False)
    return s, p.v(18, 14, 22, 18), right, p.v(36, 28, 34, 26)


@glyph('ы', 'n', 'n')
def yeru_low(p):
    S = p.S
    right = S + p.v(240, 252, 232, 244)
    x1 = right + p.v(78, 56, 76, 54)
    s = lstem(p, Shape(), 0, top=(None, p.reach - 12), bot=(None, 0))
    soft(p, None, s, S, right, False)
    lstem(p, s, x1)
    return s, p.sb_st, x1 + S, p.sb_st


@glyph('ю', 'n', 'o')
def yu_low(p):
    return _yu_low(p, False)


@local('ю', 'BGR', 'n', 'o')
def yu_low_bgr(p):
    return _yu_low(p, True)


def _yu_low(p, tall):
    S, t = p.S, bar_t(p)
    ox = S + p.v(94, 72, 90, 68)
    w = p.v(348, 372, 338, 362)
    O = p.O - p.v(4, 14, 4, 14)
    outer, inner, _ = _o(p, w, O)
    s = Shape()
    if tall:
        s.add(rect(0, 0, S, 690), head(p, 0, 758))
        if not p.italic:
            s.add(foot(p, 0, S, p.reach - 3, p.reach - 3))
    else:
        lstem(p, s, 0, top=(None, p.reach - 10), bot=(None, p.reach - 10))
    s.add(rect(S - 2, 268 - t / 2, ox + O * .5, 268 + t / 2))
    s.add(moved(Shape(outer), ox))
    s.cut(moved(Shape(inner), ox))
    return s, p.sb_st, ox + w, p.sb_rd


def ukr_ie(p):
    """c with a middle bar (є); mirrored it is э."""
    s, lsb, w, rsb = latin(p, 'c')
    t = bar_t(p) - 4
    s.add(rect(p.O - 14, 262 - t / 2, w * .72, 262 + t / 2))
    return s, w


@glyph('є', 'o')
def ie(p):
    s, w = ukr_ie(p)
    return s, p.sb_rd, w, p.v(22, 18, 20, 16)


@glyph('э', None, 'o')
def erev(p):
    s, w = ukr_ie(p)
    return mirrored(s, w), p.v(24, 20, 24, 20), w, p.sb_rd


@glyph('ө', 'o', 'o')
def obar(p):
    s, lsb, w, rsb = latin(p, 'o')
    t = bar_t(p) - 6
    s.add(rect(p.O - 14, 262 - t / 2, w - p.O + 14, 262 + t / 2))
    return s, lsb, w, rsb


@glyph('ә', 'o', 'o')
def schwa(p):
    s, lsb, w, rsb = latin(p, 'e')
    return rotated(s, w / 2, 260), rsb - 6, w, lsb


def _ya(p):
    S = p.S
    right, yb, foot_r = S + p.v(262, 260, 252, 250), p.v(218, 208, 218, 208), S + p.v(342, 350, 330, 338)
    hl, top_l = p.v(94, 142, 90, 136) * p.hx, S + p.v(54, 26, 52, 24)
    t = p.v(52, 62, 48, 58)
    outer, inner = _lobe(None, S, right, yb, 520, p.O - p.v(8, 14, 8, 14), t, t, a=S + p.v(104, 96, 100, 92))
    s = Shape()
    lstem(p, s, 0, top=(p.reach - 7, 0), flagged=False)
    s.add(outer)
    s.cut(inner)
    s.add(poly((top_l, yb + 6), (top_l + hl, yb + 22), (foot_r - 8, 0), (foot_r - 8 - hl, 0)))
    if not p.italic:
        s.add(aserif(ln((top_l, yb + 6), (foot_r - 8 - hl, 0)), ln((top_l + hl, yb + 22), (foot_r - 8, 0)),
                     20 * p.rx, 22 * p.rx, y=0, up=True, T=p.v(40, 56, 44, 56), k=p.v(13, 18, 12, 17)))
    return mirrored(s, foot_r), foot_r


@glyph('я', None, 'n')
def ya(p):
    s, w = _ya(p)
    return s, p.v(28, 24, 20, 18), w, p.sb_st - 4


@glyph('ф', 'o', 'o')
def ef(p):
    S = p.S
    right = S + p.v(286, 264, 276, 256)
    outer, inner = bowl(p, S, right)
    lo, li = turn(outer, S / 2, 260), turn(inner, S / 2, 260)
    s = Shape(outer, lo)
    s.cut(inner, li)
    s.add(rect(0, -228, S, 690), head(p, 0, 758), foot(p, 0, S, p.reach - 2, p.reach - 2, y=-230))
    reach = right - S                           # the left bowl reaches this far left of the stem
    return s, p.sb_rd + reach, right, p.sb_rd


def _h_bar(p, hooked):
    """h with a bar through the ascender (tshe); with the right leg dropping into a hook (dje)."""
    S, cn = p.S, p.cn
    x2 = 2 * S + cn
    s = Shape(rect(0, 0, S, 690), head(p, 0, 758))
    a = arch(p, S, S + cn, x2, base=150 if hooked else 0, apex=p.v(.43, .43, .50, .50),
             drop=p.v(232, 230, 256, 250))
    s.add(a)
    if not p.italic:
        s.add(foot(p, 0, S, p.reach, p.reach))
        if not hooked:
            s.add(foot(p, S + cn, x2, p.reach, p.reach))
    if hooked:
        s.add(hung_hook(p, S + cn, x2, 160, -236, S + p.v(60, 40, 56, 36), p.v(46, 62, 44, 60)))
    top = _flat_head(p, s, 0)
    t = p.v(52, 66, 48, 62)
    s.add(rect(-p.v(60, 50, 56, 48), top - t, S + p.v(146, 120, 138, 114), top))
    return s, x2


@glyph('ћ')
def tshe_low(p):
    s, x2 = _h_bar(p, False)
    return s, p.sb_st - p.v(16, 14, 16, 14), x2, p.sb_st - 4


@glyph('ђ')
def dje_low(p):
    s, x2 = _h_bar(p, True)
    return s, p.sb_st - p.v(16, 14, 16, 14), x2, p.sb_st - p.v(10, 10, 10, 10)


@glyph('љ', None, 'o')
def lje_low(p):
    S = p.S
    x1, xl, w = p.v(292, 300, 282, 290), p.v(112, 106, 108, 102), p.v(60, 86, 56, 82)
    right = x1 + S + p.v(238, 232, 228, 222)
    s = Shape()
    lstem(p, s, x1, top=(0, p.reach - 14), bot=(p.reach - 8, 0), flagged=False)
    s.add(rect(xl + w - 4, 520 - bar_t(p) + 2, x1 + 2, 520))
    s.add(curved_leg(p, 520, xl, w, 276, p.v(45, 60, 43, 58), p.v(47, 62, 45, 52 if p.mono else 60)))
    if not p.italic:
        s.add(lserif(p, xl, xl + w, 34, 0))
    soft(p, None, s, x1 + S, right, False)
    return s, 20, right, p.v(36, 28, 34, 26)


@glyph('њ', 'n', 'o')
def nje_low(p):
    S = p.S
    x1 = S + p.v(196, 156, 188, 150)
    right = x1 + S + p.v(238, 232, 228, 222)
    s = Shape()
    lstem(p, s, 0, top=(None, p.reach - 14), bot=(None, p.reach - 12))
    lstem(p, s, x1, top=(p.reach - 14, p.reach - 14), bot=(p.reach - 12, 0))
    t = bar_t(p)
    s.add(rect(S - 2, 270 - t / 2, x1 + 2, 270 + t / 2))
    soft(p, None, s, x1 + S, right, False)
    return s, p.sb_st, right, p.v(36, 28, 34, 26)


def _straight_u(p):
    S = p.S
    W = p.v(444, 496, 430, 470)
    hl, hr = _hw(p)
    mx = W * .50
    jy = 54
    left = poly((0, 520), (hl, 520), (mx + S * .34, jy + 52), (mx - S / 2 + 4, jy - 34))
    right = poly((W - hr, 520), (W, 520), (mx + S / 2, jy - 6), (mx + S / 2 - hr * 1.35, jy - 6))
    s = Shape(left, right, rect(mx - S / 2, -228, mx + S / 2, jy + 8))
    arms = [(ln((0, 520), (mx - S / 2 + 4, jy - 34)), ln((hl, 520), (mx + S * .34, jy + 52))),
            (ln((W - hr, 520), (mx + S / 2 - hr * 1.35, jy - 6)), ln((W, 520), (mx + S / 2, jy - 6)))]
    _tops(p, s, arms)
    s.add(foot(p, mx - S / 2, mx + S / 2, p.reach + 6, p.reach + 6, y=-230))
    return s, W, mx


@glyph('ү')
def ustraight(p):
    s, W, _ = _straight_u(p)
    return s, p.v(38, 30, 42, 32), W, p.v(36, 28, 24, 18)


@glyph('ұ')
def ustraightstroke(p):
    s, W, mx = _straight_u(p)
    t = bar_t(p) - 10
    a = p.S / 2 + p.v(82, 70, 78, 66)
    s.add(rect(mx - a, -92 - t / 2, mx + a, -92 + t / 2))
    return s, p.v(38, 30, 42, 32), W, p.v(36, 28, 24, 18)


@glyph('ҳ')
def hadesc(p):
    s, lsb, W, rsb = latin(p, 'x')
    e = tail(p, s, False)
    return s, lsb, e, p.v(14, 12, 8, 6)


# ================================================================ Serbian italic
@local('ш', 'SRB')
def sha_srb(p):
    """Serbian italic sha: a bar below."""
    s, lsb, W, rsb = CYR['ш'](p)
    s = Shape(s)
    t = p.v(48, 62, 46, 60)
    s.add(rect(W * .08, -150 - t, W * .90, -150))
    return s, lsb, W, rsb


@local('т', 'SRB')
def te_srb(p):
    """Serbian italic te: the cursive sha with a bar above."""
    s, lsb, W, rsb = CYR['ш'](p)
    s = Shape(s)
    t = p.v(48, 62, 46, 60)
    s.add(rect(W * .08, 604, W * .96, 604 + t))
    return s, lsb, W, rsb


@local('д', 'SRB')
def de_srb(p):
    return de_g(p)


# ================================================================ old Bulgarian letters (2026-12-06)
# Yat and big yus, the two letters Google Fonts' Bulgarian orthography lists beyond the Cyrillic Core.
def bar_ends(p, x0, x1, top, th, drop_, tip, base):
    """A bar x0..x1 whose underside is top - th, with a hanging beak at each end (as the arms of Tshe and Te)."""
    s = Shape(rect(x0 + 14, top - th, x1 - 14, top))
    s.add(left_beak(x0, top, th, drop_, tip, base))
    s.add(arm_beak(x1, top, th, drop_))
    return s


@glyph('Ѣ', None, 'B')
def Yat(p):
    """Soft sign with a bar across its stem."""
    c = C(p)
    S, th = c.S, c.th
    x0 = p.v(134, 134, 130, 130)
    right = x0 + S + p.v(382, 382, 368, 368)
    s = Shape()
    stem(p, c, s, x0, tr=c.r - 8, br=0)
    soft(p, c, s, x0 + S, right, True)
    top = p.v(590, 584, 590, 584)
    reach = p.v(124, 112, 120, 108)
    s.add(bar_ends(p, x0 - reach, x0 + S + reach, top, th - 4, p.v(50, 48, 50, 48), c.th * .54, c.th * .62 + 12))
    return s, p.v(24, 20, 28, 24), right, p.v(42, 34, 40, 32)


@glyph('ѣ', 'n')
def yat_low(p):
    """Soft sign with a tall stem and a bar across it."""
    S = p.S
    right = S + p.v(266, 262, 256, 252)
    s = Shape(rect(0, 2, S, 690), head(p, 0, 758))
    if not p.italic:
        s.add(foot(p, 0, S, p.reach - 3, 0))
    soft(p, None, s, S, right, False)
    t = bar_t(p)
    top = p.v(548, 544, 548, 544)
    reach = p.v(96, 84, 92, 80)
    s.add(bar_ends(p, -reach, S + reach, top, t, p.v(46, 50, 44, 48), t * .60, t * .62 + 10))
    return s, p.sb_st - p.v(4, 4, 4, 4) + 0, right, p.v(36, 28, 34, 26)


def yus(p, cap):
    """Big yus: a bar with a V under it, the V's point on a middle stem, and two arches from the stem to feet
    at the baseline. cap: capital proportions; otherwise lowercase at the x-height. In the Mono the letter is
    drawn for the cell (mono.DIRECT): thinner uprights, as in its m, and a narrower V."""
    if cap:
        c = C(p)
        S, th, top = c.S, c.th, 700
        r, T, k = c.r - 8, c.T, c.k
        half = p.v(384, 384, 378, 378)               # the middle stem's axis, from the left edge
        run = p.v(236, 222, 224, 212)                 # from the middle stem to the leg
        vy, atop = 392, 350
        wl, wr = S * .90, c.hr * .95
        bar_half = p.v(300, 296, 294, 290)
        beak_drop, tip, base = 98, c.th * .54, c.th * .62 + 12
        thin = p.v(60, 70, 54, 66)
        leg_top, ys_up, yi_up = 170, 69, 150
        width = 520
    else:
        S, th, top = p.S, bar_t(p), 520
        r, T, k = p.reach - 3, p.T, p.k
        half = p.v(318, 318, 312, 312)
        run = p.v(196, 186, 186, 176)
        vy, atop = 284, 252
        wl, wr = S * .90, p.HC * .95
        bar_half = p.v(236, 232, 232, 228)
        beak_drop, tip, base = p.v(64, 68, 62, 66), th * .60, th * .62 + 10
        thin = p.A
        leg_top, ys_up, yi_up = 120, 56, 126
        width = 500
    leg_w = S
    if p.mono:
        g = p.v(.84, .70, .80, .68)
        S, leg_w = S * g, S * g
        r *= .4
        run = (width - 3 * S - 2 * r) / 2
        bar_half = (.70 * width) / 2
        wl, wr = wl * g, wr * g
        th = th * (1 if cap else 1)
        half = r + leg_w + run + S / 2
    cx = half
    s = Shape()
    # middle stem and its foot
    s.add(rect(cx - S / 2, 2, cx + S / 2, vy + 24))
    s.add(foot(p, cx - S / 2, cx + S / 2, r, r, T=T, k=k))
    # arches: the right one, mirrored for the left
    x1 = cx + S / 2 + run
    x2 = x1 + leg_w
    a = arch(p, cx + S / 2, x1, x2, top=atop, thin=thin, ys=atop - ys_up, yi=atop - yi_up,
             apex=.42, drop=atop - leg_top, base=leg_top)
    right = Shape(a, rect(x1, 2, x2, leg_top + 10), foot(p, x1, x2, r, r, T=T, k=k))
    s.add(right, mirrored(right, 2 * cx))
    # the bar and the V
    bx0, bx1 = cx - bar_half, cx + bar_half
    s.add(bar_ends(p, bx0, bx1, top, th - (4 if cap else 0), beak_drop, tip, base))
    inset = 30 if not p.mono else 22
    hl, hr = wl * 1.18, wr * 1.18                     # horizontal widths of the two arms
    s.add(poly((bx0 + inset, top - 2), (bx0 + inset + hl, top - 2), (min(cx - S / 2 + hl, cx + S / 2), vy), (cx - S / 2, vy)))
    s.add(poly((bx1 - inset - hr, top - 2), (bx1 - inset, top - 2), (cx + S / 2, vy), (cx + S / 2 - hr, vy)))
    return s, x2 + r


@glyph('Ѫ')
def Yus(p):
    c = C(p)
    s, W = yus(p, True)
    return s, p.v(34, 30, 30, 26), W, p.v(34, 30, 30, 26)


@glyph('ѫ')
def yus_low(p):
    s, W = yus(p, False)
    return s, p.v(30, 26, 26, 22), W, p.v(30, 26, 26, 22)


# ---------------------------------------------------------------- Bashkir (2026-12-27; Ҫ ҫ are copies of Ç ç, cyrtables.py)
def _with_cedilla(p, ch, draw):
    """The letter with the font's own cedilla, as Ҫ has it: the hook under Ҙ ҙ."""
    import compose
    return compose.compose(p, None, {ch: draw}, (ch, [0x327]))[:4]


@glyph('Ҙ')
def Zedesc(p):
    return _with_cedilla(p, 'З', Ze)


@glyph('ҙ')
def zedesc(p):
    return _with_cedilla(p, 'з', ze)


@glyph('Ҡ')
def Kabashkir(p):
    """The K with the hard sign's arm: the bar runs from the top of the stem to a hanging beak at the left."""
    c = C(p)
    shape, lsb, W, rsb = latin(p, 'K')
    x0, th = p.v(140, 134, 136, 130), c.th
    shape.cut(rect(-300, 400, 0, 760))                       # the stem's own serif gives way to the bar
    s = Shape(moved(shape, x0))
    s.add(rect(26, 700 - th, x0 + 4, 700), cap_left_beak(c, 6, th, p.v(538, 530, 542, 534)))
    return s, p.v(22, 18, 26, 22), W + x0, rsb


@glyph('ҡ')
def kabashkir(p):
    t = bar_t(p)
    k = Shape()
    w = _ka(p, k)
    x0 = p.v(100, 96, 96, 92)
    k.cut(rect(-300, 300, 0, 600))                           # the head's flag likewise; the stem's top is level
    k.cut(rect(-300, 520, p.S + 4, 620))
    s = Shape(moved(k, x0))
    s.add(rect(26, 520 - t, x0 + p.S - 2, 520), left_beak(8, 520, t, p.v(62, 66, 60, 64), t * .62, t * .62 + 10))
    return s, p.v(18, 14, 22, 18), w + x0, p.v(32, 26, 20, 16)


# ================================================================ the rest of Google Fonts' Cyrillic Plus (2026-12-27)
def _hooked_leg(p, c, s):
    """The middle hook of Ҕ: the leg of Dje, springing from the stem of the Г."""
    S = c.S
    return yat_leg(p, c, s, 0, p.v(286, 262, 276, 254), True, p.v(2, 10, 2, 10) + (12 if p.mono and p.bold else 0))


@glyph('Ҕ', 'H')
def Ghemidhook(p):
    c = C(p)
    S, th = c.S, c.th
    s = Shape()
    stem(p, c, s, 0, tr=0, br=c.r - p.v(16, 30, 16, 30) - (12 if p.mono and p.bold else 0))
    top = S + p.v(318, 308, 304, 296)
    s.add(rect(S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, p.v(566, 556, 570, 560)))
    x2 = _hooked_leg(p, c, s)
    return s, c.sb, x2, p.v(44, 34, 40, 30)


@glyph('ҕ', 'n')
def gemidhook(p):
    S, cn, t = p.S, p.v(204, 178, 196, 172), bar_t(p)
    x1, x2 = S + cn, 2 * S + cn
    s = Shape()
    lstem(p, s, 0, top=(None, 0), bot=(None, p.reach - 6), flagged=False)
    top = S + p.v(236, 226, 226, 218)
    s.add(rect(S - 2, 520 - t, top - 16, 520), arm_beak(top, 520, t, p.v(52, 50, 50, 48)))
    high = p.v(352, 356, 350, 354)
    s.add(arch(p, S, x1, x2, top=high, thin=t - 2, ys=high - 60, yi=high - 136, drop=p.v(150, 140, 146, 136), base=10))
    s.add(hung_hook(p, x1, x2, 60, -236, S + p.v(26, 10, 22, 6), p.v(44, 58, 42, 56)))
    return s, p.sb_st, x2, p.v(34, 26, 30, 22)


def _barred_ka(p, s, x, dx, reach, top, y0, jy, hr, hl, arm_serif, leg_serif, T, k, t, stroke, tall):
    """Arm and leg of a Ka that stand dx to the right of x, on a bar that a short vertical stroke crosses. The bar's floor is
    the arm's lower corner, and the arm's upper edge runs on into the bar, so that the join is no blunt end."""
    s.add(moved(side(p, reach, top, y0, jy, hr, hl, arm_serif, leg_serif, T, k), x + dx))
    ax = reach - (6 if p.italic and top < 600 else 30 * (1 if top > 600 else .75))
    m = ax / (top - y0)
    high = hr * p.hx / m
    end = x + dx
    s.add(poly((end + 3, y0), (end + 3, y0 + high + 3 / m), (end - (high - t) * m, y0 + t), (end - (high - t) * m, y0)))
    s.add(rect(x - 4, y0, end + 2, y0 + t))
    mid = x + (dx - (high - t) * m) / 2 + 2
    s.add(rect(mid - stroke / 2, y0 + t / 2 - tall, mid + stroke / 2, y0 + t / 2 + tall))
    return x + dx + reach


@glyph('Ҝ', 'H')
def Kavertical(p):
    c = C(p)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - (24 if p.mono else 12), br=c.r - (24 if p.mono else 12))
    tight = p.mono and p.bold                              # in the cell the small stroke needs air on both sides
    reach = p.v(366, 372, 352, 358) - (90 if tight else 40 if p.mono else 0)
    w = _barred_ka(p, s, c.S, p.v(158, 172, 152, 166) + (96 if tight else 30 if p.mono else 0), reach, 700, 272, 400, c.hr / p.hx + 6, c.hl / p.hx - (20 if tight else 6), (30, 28), (24, 24), c.T, 16,
                   c.th - p.v(4, 14, 4, 14), p.v(54, 70, 50, 66) - (8 if tight else 0), 128)
    return s, c.sb, w, p.v(16, 12, 12, 8)


@glyph('ҝ', 'n')
def kavertical(p):
    s, S = Shape(), p.S
    lstem(p, s, 0, top=(p.reach - 6, p.reach - 12), bot=(p.reach - 3, p.reach - 12))
    tight = p.mono and p.bold
    reach = p.v(300, 306, 290, 296) - (34 if tight else 20 if p.mono else 0)
    w = _barred_ka(p, s, S, p.v(130, 144, 124, 138) + (36 if tight else 14 if p.mono else 0), reach, 520, 196, 304, 68, p.v(98, 150, 94, 144) - (14 if tight else 0),
                   (30, 28), (26, 20), p.v(40, 54, 40, 54), p.v(13, 18, 12, 17), bar_t(p) - p.v(4, 12, 4, 12),
                   p.v(46, 60, 42, 56), 96)
    return s, p.sb_st, w, p.v(32, 26, 20, 16)


@glyph('Ҥ', 'H')
def Enghe(p):
    c = C(p)
    S, th = c.S, c.th
    x1 = S + p.v(340, 312, 328, 302) - (30 if p.mono else 0)
    s = Shape()
    stem(p, c, s, 0, tr=c.r - 6, br=c.r - 6)
    stem(p, c, s, x1, tl=c.r - 6, bl=c.r - 6, tr=0)
    s.add(rect(S - 2, 346 - (th - 64) / 2, x1 + 2, 412 + (th - 64) / 2))
    top = x1 + S + p.v(232, 222, 222, 214) + (56 if p.mono else 0)
    s.add(rect(x1 + S - 2, 700 - th, top - 20, 700), beak_down(c, top, 700 - th, p.v(540, 530, 544, 534)))
    return s, c.sb, top, p.v(30, 22, 24, 18)


@glyph('ҥ', 'n')
def enghe(p):
    S, t = p.S, bar_t(p)
    x1 = en_x(p) - p.v(8, 4, 8, 4)
    s = Shape()
    lstem(p, s, 0, top=(None, p.reach - 12), bot=(None, p.reach - 10))
    lstem(p, s, x1, top=(p.reach - 12, 0), bot=(p.reach - 10, None), flagged=False)
    s.add(rect(S - 2, 270 - t / 2, x1 + 2, 270 + t / 2))
    top = x1 + S + p.v(170, 162, 162, 156) + (24 if p.mono else 0)
    s.add(rect(x1 + S - 2, 520 - t, top - 16, 520), arm_beak(top, 520, t, p.v(72, 74, 70, 72)))
    return s, p.sb_st, top, p.v(24, 18, 20, 14)


@glyph('Ҹ', None, 'H')
def Chevertical(p):
    c = C(p)
    s = Shape()
    x1 = che(p, c, s)
    m, y = (c.S + x1) / 2 + p.v(10, 8, 10, 8), 270 + c.th / 2
    w = p.v(54, 70, 50, 66)
    s.add(rect(m - w / 2, y - 128, m + w / 2, y + 138))
    return s, c.sb - p.v(22, 18, 20, 16), x1 + c.S, c.sb


@glyph('ҹ', None, 'n')
def chevertical(p):
    s = Shape()
    x1 = _che(p, s)
    m, y = (p.S + x1) / 2 + p.v(8, 6, 8, 6), 190 + bar_t(p) / 2
    w = p.v(46, 60, 42, 56)
    s.add(rect(m - w / 2, y - 98, m + w / 2, y + 106))
    return s, p.sb_st - p.v(16, 14, 16, 14), x1 + p.S, p.sb_st
