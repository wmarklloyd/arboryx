"""Punctuation and common symbols, drawn upright (sheared with the face for the italics).

Positions and advances follow the live Regular; weights follow the face.
"""
import math

from kit import K, Shape, drop, flipy, meet, move, on, oval, poly, rect, tf, turn
from uc import UC

PUNCT = {}
TAB = 560


def glyph(*chars):
    def deco(fn):
        for ch in chars:
            PUNCT[ch] = (lambda c: lambda p: fn(p, c))(ch)
        return fn
    return deco


def tab(shape, centre, italic_shift=0):
    """A tabular symbol drawn about x = centre."""
    left = TAB / 2 - centre - italic_shift
    return shape, left, 2 * centre, TAB - 2 * centre - left


# ------------------------------------------------------------------ dots, commas, quotes
def _dotw(p):
    return p.v(116, 156, 112, 152)


def dot(p, x0=0, y0=-3):
    d = _dotw(p)
    return oval(x0, y0, x0 + d, y0 + d + 2, k=.58)


def comma(p, x0=0, y0=-3, s=1.0):
    """A dot whose right side runs on into a short wedge tail with a plain cut end (no curl)."""
    r = _dotw(p) / 2 * s
    cx, cy = x0 + r, y0 + r + 1
    q = p.v(1.0, .90, 1.0, .90)             # the heavier weights take a relatively shorter tail
    pt = lambda x, y: (cx + x * r, cy + (y * q if y < -1 else y) * r)
    return [pt(1, 0),
            (*pt(1, -1.22), *pt(.46, -2.20), *pt(-.50, -2.84)),
            pt(-.74, -2.52),
            (*pt(-.14, -2.12), *pt(.22, -1.62), *pt(.174, -.985)),
            *drop(cx, cy, r, 280, -280 / 90)]


def _quote_h(p):
    r = _dotw(p) * .49
    return r


def close_quote(p, x0=0):
    s = p.v(.98, .88, .98, .88)
    d = _dotw(p) * s
    return comma(p, x0, 730 - d - 2, s)


def open_quote(p, x0=0):
    s = p.v(.98, .88, .98, .88)
    d = _dotw(p) * s
    c = comma(p, x0, 730 - d - 2, s)
    ys = [v for seg in c for v in seg[1::2]]
    lo = min(ys)
    mid = (730 + lo) / 2
    return turn(c, x0 + d / 2, mid)


@glyph('.')
def period(p, ch):
    d = _dotw(p)
    return Shape(dot(p)), p.v(71, 62, 70, 62), d, p.v(72, 62, 72, 62)


@glyph(',')
def comma_(p, ch):
    d = _dotw(p)
    return Shape(comma(p)), p.v(66, 56, 66, 56), d, p.v(58, 50, 58, 50)


@glyph(':')
def colon(p, ch):
    d = _dotw(p)
    s = Shape(dot(p), dot(p, 0, 520 - d - 1))
    return s, p.v(48, 46, 48, 46), d, p.v(48, 46, 48, 46)


@glyph(';')
def semicolon(p, ch):
    d = _dotw(p)
    s = Shape(comma(p), dot(p, 0, 520 - d - 1))
    return s, p.v(52, 46, 52, 46), d, p.v(46, 42, 46, 42)


@glyph('…')
def ellipsis(p, ch):
    d = _dotw(p)
    gap = p.v(114, 96, 114, 96)
    if p.mono:                      # three round dots in one cell: a little smaller, never squeezed
        d *= .82
        gap = (478 - 3 * d) / 2
        s = Shape(*[oval(i * (d + gap), -3, i * (d + gap) + d, d - 1, k=.58) for i in range(3)])
        return s, 47, 478, 48
    s = Shape(*[dot(p, i * (d + gap)) for i in range(3)])
    return s, p.v(67, 56, 67, 56), 3 * d + 2 * gap, p.v(67, 56, 67, 56)


@glyph('·')
def middot(p, ch):
    d = _dotw(p)
    return Shape(dot(p, 0, 290 - d / 2 - 1)), p.v(64, 56, 62, 56), d, p.v(65, 56, 64, 56)


@glyph('•')
def bullet(p, ch):
    d = p.v(186, 214, 184, 210)
    return Shape(oval(0, 310 - d / 2, d, 310 + d / 2, k=K)), 58, d, 58


@glyph('’', '‘', '‚')
def single_quote(p, ch):
    d = _dotw(p) * (1 if ch == '‚' else p.v(.98, .88, .98, .88))
    c = {'’': close_quote, '‘': open_quote, '‚': comma}[ch](p)
    return Shape(c), p.v(60, 50, 58, 50), d, p.v(54, 46, 54, 46)


@glyph('”', '“', '„')
def double_quote(p, ch):
    d = _dotw(p) * (1 if ch == '„' else p.v(.98, .88, .98, .88))
    fn = {'”': close_quote, '“': open_quote, '„': comma}[ch]
    gap = p.v(84, 66, 84, 66)
    s = Shape(fn(p), fn(p, d + gap))
    return s, p.v(58, 48, 56, 48), 2 * d + gap, p.v(52, 44, 52, 44)


def _tick(p, x0):
    w = p.v(100, 140, 94, 134)
    t = w * .30
    return [(x0 + w / 2, 732), (x0 + w * .80, 732, x0 + w, 716, x0 + w - 3, 694),
            (x0 + w / 2 + t, 470), (x0 + w / 2 - t, 470), (x0 + 3, 694),
            (x0, 716, x0 + w * .20, 732, x0 + w / 2, 732)]


@glyph("'")
def apostrophe(p, ch):
    w = p.v(100, 140, 94, 134)
    return Shape(_tick(p, 0)), p.v(64, 56, 66, 58), w, p.v(64, 56, 60, 52)


@glyph('"')
def quotedbl(p, ch):
    w = p.v(100, 140, 94, 134)
    gap = p.v(86, 62, 108, 86)
    return Shape(_tick(p, 0), _tick(p, w + gap)), p.v(64, 54, 66, 56), 2 * w + gap, p.v(64, 54, 60, 50)


def _chevron(p, x0, w):
    """Single guillemet pointing left."""
    t = p.v(22, 30, 22, 30)
    a = p.v(76, 112, 72, 108)
    return poly((x0 + w, 424), (x0 + w, 424 - t), (x0 + a, 260), (x0 + w, 96 + t), (x0 + w, 96),
                (x0 + w - 24, 96), (x0, 250), (x0, 270), (x0 + w - 24, 424))


@glyph('‹', '›', '«', '»')
def guillemet(p, ch):
    w = p.v(150, 182, 146, 178)
    gap = p.v(34, 22, 34, 22)
    right = ch in '›»'
    n = 2 if ch in '«»' else 1
    total = n * w + (n - 1) * gap
    cs = [_chevron(p, i * (w + gap), w) for i in range(n)]
    if right:
        cs = [tf(c, lambda x, y: total - x, lambda x, y: y) for c in cs]
    return Shape(*cs), p.v(30, 28, 30, 28), total, p.v(34, 30, 34, 30)


# ------------------------------------------------------------------ ! ?
def _bang(p):
    w = p.v(104, 156, 100, 150)
    n = p.v(50, 76, 48, 74)
    d = _dotw(p)
    low = p.v(214, 240, 224, 238)                  # a gap over the dot that survives 10-13 px
    stem = [(w / 2, 714), (w * .82, 714, w, 700, w - 2, 676),
            (w / 2 + n / 2, low), (w / 2 - n / 2, low), (2, 676), (0, 700, w * .18, 714, w / 2, 714)]
    return stem, dot(p, w / 2 - d / 2), w, d


@glyph('!', '¡')
def exclam(p, ch):
    stem, dt, w, d = _bang(p)
    s = Shape(stem, dt)
    ref = max(w, d)
    s_x = -min(0, w / 2 - d / 2)
    cs = [move(stem, s_x), move(dt, s_x)]
    if ch == '¡':
        cs = [turn(c, ref / 2, 262) for c in cs]
    return Shape(*cs), p.v(52, 54, 52, 54), ref, p.v(50, 52, 50, 52)


@glyph('?', '¿')
def question(p, ch):
    w = p.v(358, 404, 344, 388)
    br = p.ball * .98
    th = p.v(94, 142, 90, 136)
    sw = p.v(68, 104, 64, 100)
    mx = w * .47
    it = 712 - p.v(52, 64, 48, 60)
    ball_ = (br + 6, 552, br)
    body = [(6, 552), (6, 646, w * .22, 712, w * .52, 712),
            (w * .82, 712, w, 628, w, 522),
            (w, 436, w * .90, 394, w * .74, 352),
            (w * .63, 324, mx + sw / 2, 300, mx + sw / 2, 262),
            (mx + sw * .42, 206), (mx - sw * .42, 206), (mx - sw / 2, 270),
            (mx - sw / 2, 332, w - th, 396, w - th, 516),
            (w - th, 600, w * .70, it, w * .55, it),
            meet((w * .55, it), (-1, 0), on(*ball_, 55), (-.72, -.69)),
            *drop(*ball_, 55, -235 / 90)]
    d = _dotw(p)
    cs = [body, dot(p, mx - d / 2)]
    if ch == '¿':
        cs = [turn(c, w / 2, 262) for c in cs]
    return Shape(*cs), p.v(30, 24, 36, 30), w, p.v(24, 20, 20, 16)


# ------------------------------------------------------------------ brackets and bars
@glyph('(', ')')
def paren(p, ch):
    w = p.v(212, 236, 204, 228)
    th = p.v(86, 124, 82, 118)
    t = p.v(24, 34, 22, 32)
    c = [(w - t, 816),
         (w * .34, 678, 0, 506, 0, 300),
         (0, 94, w * .34, -78, w - t, -216),
         (w, -204),
         (w * .52 + th * .36, -66, th, 106, th, 300),
         (th, 494, w * .52 + th * .36, 666, w, 804)]
    if ch == ')':
        c = tf(c, lambda x, y: w - x, lambda x, y: y)
        return Shape(c), p.v(30, 24, 30, 24), w, p.v(62, 56, 62, 56)
    return Shape(c), p.v(62, 56, 62, 56), w, p.v(30, 24, 30, 24)


@glyph('[', ']')
def bracket(p, ch):
    w = p.v(238, 252, 230, 244)
    s = p.v(74, 114, 70, 108)
    t = p.v(44, 64, 40, 60)
    c = poly((0, 790), (w, 790), (w, 790 - t), (s, 790 - t), (s, -200 + t), (w, -200 + t), (w, -200), (0, -200))
    if ch == ']':
        c = tf(c, lambda x, y: w - x, lambda x, y: y)
        return Shape(c), p.v(12, 10, 14, 12), w, p.v(76, 62, 76, 62)
    return Shape(c), p.v(76, 62, 76, 62), w, p.v(12, 10, 14, 12)


@glyph('{', '}')
def brace(p, ch):
    w = p.v(314, 320, 304, 310)
    s = p.v(72, 106, 68, 102)
    xs = w * .34 - p.v(0, 18, 0, 18)
    end = p.v(44, 60, 40, 56)
    top = [(w, 782),
           (w * .60, 782, xs, 746, xs, 648),
           (xs, 428),
           (xs, 362, w * .20, 322, 0, 304),
           (0, 276),
           (w * .20, 258, xs, 218, xs, 152),
           (xs, -68),
           (xs, -166, w * .60, -202, w, -202),
           (w, -202 + end),
           (w * .76, -202 + end + 2, xs + s, -130, xs + s, -60),
           (xs + s, 166),
           (xs + s, 232, w * .40, 276, w * .22, 290),
           (w * .40, 304, xs + s, 348, xs + s, 414),
           (xs + s, 640),
           (xs + s, 710, w * .76, 782 - end - 2, w, 782 - end)]
    if ch == '}':
        top = tf(top, lambda x, y: w - x, lambda x, y: y)
    return Shape(top), p.v(8, 6, 8, 6), w, p.v(10, 8, 10, 8)


@glyph('|', '¦')
def bar(p, ch):
    w = p.v(68, 104, 64, 100)
    if ch == '¦':
        s = Shape(rect(0, -230, w, 190), rect(0, 370, w, 790))
    else:
        s = Shape(rect(0, -230, w, 790))
    return s, p.v(77, 72, 78, 73), w, p.v(77, 72, 78, 73)


@glyph('/', '\\')
def slash(p, ch):
    h = p.v(72, 104, 68, 100)
    run = p.v(376, 384, 366, 376)
    if p.italic:
        run = run - 92 if ch == '/' else run - 40
    if ch == '/':
        c = poly((0, -190), (h, -190), (run + h, 780), (run, 780))
    else:
        c = poly((run, -190), (run + h, -190), (h, 780), (0, 780))
    l = p.v(8, 4, 20, 14)
    return Shape(c), l, run + h, p.v(9, 6, 20, 14)


@glyph('-', '‐', '‑', '–', '—', '−')
def dash(p, ch):
    if ch == '−':
        t = p.v(68, 100, 64, 96)
        return tab(Shape(rect(0, 290 - t / 2, 420, 290 + t / 2)), 210)
    w, t, y, sb = {'-': (p.v(296, 304, 292, 300), p.v(70, 96, 68, 94), 280, p.v(76, 70, 76, 70)),
                   '‐': (p.v(296, 304, 292, 300), p.v(70, 96, 68, 94), 280, p.v(76, 70, 76, 70)),
                   '‑': (p.v(296, 304, 292, 300), p.v(70, 96, 68, 94), 280, p.v(76, 70, 76, 70)),
                   '–': (500, p.v(62, 92, 58, 88), 280, p.v(63, 58, 63, 58)),
                   '—': (960, p.v(62, 92, 58, 88), 280, p.v(57, 52, 57, 52))}[ch]
    return Shape(rect(0, y - t / 2, w, y + t / 2)), sb, w, sb


@glyph('_')
def underscore(p, ch):
    t = p.v(61, 94, 58, 90)
    return Shape(rect(0, -150, 540, -150 + t)), 77, 540, 77


# ------------------------------------------------------------------ operators
def _op(p):
    return p.v(68, 104, 64, 100)


@glyph('+', '±')
def plus(p, ch):
    t = _op(p)
    if ch == '+':
        s = Shape(rect(0, 290 - t / 2, 420, 290 + t / 2), rect(210 - t / 2, 80, 210 + t / 2, 500))
    else:
        s = Shape(rect(0, 350 - t / 2, 420, 350 + t / 2), rect(210 - t / 2, 160, 210 + t / 2, 540),
                  rect(0, 0, 420, t))
    return tab(s, 210)


@glyph('=')
def equal(p, ch):
    t = p.v(64, 94, 62, 90)
    g = p.v(86, 72, 92, 72)                      # italic: wide enough to stay two bars at 10-11 px
    s = Shape(rect(0, 290 - g / 2 - t, 420, 290 - g / 2), rect(0, 290 + g / 2, 420, 290 + g / 2 + t))
    return tab(s, 210)


@glyph('×')
def times(p, ch):
    t = _op(p) * .98
    a = 156
    c = math.sqrt(.5) * t / 2
    bar_ = lambda sx: poly((210 - a * sx - c, 290 - a + c * sx), (210 - a * sx + c, 290 - a - c * sx),
                           (210 + a * sx + c, 290 + a - c * sx), (210 + a * sx - c, 290 + a + c * sx))
    return tab(Shape(bar_(1), bar_(-1)), 210)


@glyph('÷')
def divide(p, ch):
    t = _op(p)
    d = _dotw(p)
    s = Shape(rect(0, 290 - t / 2, 420, 290 + t / 2), oval(210 - d / 2, 420, 210 + d / 2, 420 + d, k=.58),
              oval(210 - d / 2, 160 - d, 210 + d / 2, 160, k=.58))
    return tab(s, 210)


@glyph('<', '>')
def less(p, ch):
    v = p.v(80, 122, 76, 118)               # thickness measured vertically
    w = 376
    c = poly((w, 510), (w, 510 - v), (v * 1.30, 290), (w, 70 + v), (w, 70), (0, 270), (0, 310))
    if ch == '>':
        c = tf(c, lambda x, y: w - x, lambda x, y: y)
    return tab(Shape(c), w / 2)


@glyph('^')
def circumflex(p, ch):
    t = p.v(70, 100, 66, 96)
    w = p.v(434, 456, 424, 446)
    c = poly((0, 394), (w / 2 - t * .36, 712), (w / 2 + t * .36, 712), (w, 394), (w - t, 394),
             (w / 2, 632), (t, 394))
    return Shape(c), 20, w, 20


@glyph('~')
def tilde(p, ch):
    t = p.v(68, 98, 64, 94)
    w = p.v(468, 482, 458, 472)
    a = 36
    hi, lo = 290 + a, 290 - a
    top = [(0, lo + t * .35),
           (w * .03, 290 + a * .4 + t / 2, w * .14, hi + t / 2, w * .29, hi + t / 2),
           (w * .46, hi + t / 2, w * .56, lo + t / 2, w * .71, lo + t / 2),
           (w * .83, lo + t / 2, w * .93, 290 - a * .2 + t / 2, w, hi + t * .35)]
    under = tf(top, lambda x, y: w - x, lambda x, y: 580 - y)
    return Shape(top + under), p.v(33, 26, 32, 26), w, p.v(33, 26, 32, 26)


@glyph('`')
def grave(p, ch):
    w = p.v(110, 140, 106, 136)
    c = [(w * .06, 770), (w * .30, 790, w * .55, 780, w * .66, 756), (w + 50, 590), (w + 24, 580),
         (w * .02, 716), (-w * .08, 736, -w * .08, 758, w * .06, 770)]
    return Shape(c), p.v(46, 38, 50, 42), w + 50, p.v(40, 34, 36, 30)


@glyph('#')
def numbersign(p, ch):
    t = p.v(62, 86, 58, 82)
    u = p.v(62, 88, 58, 84)
    s = Shape(rect(0, 440 + 30 - t / 2, 450, 440 + 30 + t / 2), rect(12, 212 - t / 2, 462, 212 + t / 2))
    for x in (p.v(120, 108, 116, 104), p.v(272, 260, 268, 256)):
        s.add(poly((x, -10), (x + u, -10), (x + u + 36, 690), (x + 36, 690)))
    return tab(s, 231)


@glyph('*')
def asterisk(p, ch):
    L = p.v(208, 214, 204, 210)
    w0 = p.v(16, 24, 16, 24)
    w1 = p.v(58, 84, 56, 80)
    cx, cy = 186, 530
    s = Shape()
    for a in (90, 30, -30, -90, -150, 150):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        n = (-d[1], d[0])
        ex, ey = cx + d[0] * (L - w1 / 2), cy + d[1] * (L - w1 / 2)
        arm = [(cx - n[0] * w0 / 2, cy - n[1] * w0 / 2),
               (ex - n[0] * w1 / 2, ey - n[1] * w1 / 2),
               *drop(ex, ey, w1 / 2, a - 90, 2),
               (cx + n[0] * w0 / 2, cy + n[1] * w0 / 2)]
        s.add(arm)
    return s, p.v(42, 36, 42, 36), 372, p.v(42, 36, 42, 36)


@glyph('°')
def degree(p, ch):
    t = p.v(54, 70, 52, 68)
    s = Shape(oval(0, 440, 272, 712, k=K))
    s.cut(oval(t, 440 + t, 272 - t, 712 - t, k=K))
    return s, 48, 272, 48


# ------------------------------------------------------------------ % $ & @
@glyph('%', '‰')
def percent(p, ch):
    w = p.v(226, 258, 218, 250)
    tk = p.v(60, 86, 58, 82)
    tn = p.v(40, 52, 36, 48)
    right = p.v(588, 648, 618, 634)

    def zero(x0, y0, y1):
        o = oval(x0, y0, x0 + w, y1, k=.58)
        i = oval(x0 + tk, y0 + tn, x0 + w - tk, y1 - tn, k=.58, ky=.62)
        return o, i
    s = Shape()
    zs = [zero(0, 352, 712), zero(right - w, -13, 347)]
    if ch == '‰':
        zs.append(zero(right + 28, -13, 347))
    for o, i in zs:
        s.add(o)
    for o, i in zs:
        s.cut(i)
    hw = p.v(60, 82, 56, 78)
    x = p.v(0, 22, 22, 22)                         # slash held clear of both rings at small sizes
    s.add(poly((54 + x, -12), (54 + x + hw, -12), (540 + x, 712), (540 + x - hw, 712)))
    end = right if ch == '%' else right + 28 + w
    return s, p.v(20, 14, 24, 18), end, p.v(20, 15, 20, 14)


@glyph('$')
def dollar(p, ch):
    shape, _, W, _ = UC['S'](p)
    k = .925
    s = shape.mapped(lambda x, y: x, lambda x, y: 350 + (y - 350) * k)
    b = p.v(52, 74, 50, 70)
    s.add(rect(W / 2 - b / 2, 654, W / 2 + b / 2, 790), rect(W / 2 - b / 2, -100, W / 2 + b / 2, 46))
    return tab(s, W / 2)


@glyph('&')
def ampersand(p, ch):
    h = p.v(76, 124, 72, 118)               # horizontal width of the main diagonal
    th = p.v(80, 124, 76, 118)              # thick left side of the lower bowl
    tl = p.v(44, 62, 40, 58)                # sides of the upper loop
    tt = p.v(50, 64, 46, 60)
    tb = p.v(56, 66, 52, 62)
    # upper loop
    s = Shape(oval(98, 408 - p.v(0, 16, 0, 16), 340 + p.v(0, 16, 0, 16), 686, k=.57))
    # lower bowl: from the left side of the loop down, round the bottom, into the diagonal
    bowl_o = [(100, 560),
              (112, 452, 0, 346, 0, 206),
              (0, 78, 98, -12, 222, -12),
              (330, -12, 420, 52, 466, 156),
              (404, 196),
              (366, 106, 304, tb - 12, 232, tb - 12),
              (146, tb - 12, th, 102, th, 204),
              (th, 296, 150, 360, 210, 440),
              (178, 520)]
    s.add(bowl_o)
    x_top, x_bot = 118, p.v(486, 448, 476, 438)
    diag = poly((x_top, 462), (x_top + h * 1.08, 462), (x_bot + h + 24, 0), (x_bot, 0))
    s.add(diag)
    # arm: a slab serif on a short stroke that curves down into the bowl
    a = p.v(50, 68, 46, 64)
    arm = [(446, 340), (446 + a, 340), (446 + a, 262),
           (446 + a, 182, 440, 132, 396, 94), (360, 130),
           (428, 192, 446, 230, 446, 276)]
    s.add(arm)
    s.add(rect(376, 340 - p.v(44, 52, 40, 50), 566, 340))
    s.cut(oval(98 + tl, 408 + tt, 340 - tl, 686 - tt + 6, k=.58))
    right = max(566, x_bot + h + 24)
    return s, p.v(30, 25, 28, 22), right, p.v(12, 7, 12, 7)


@glyph('@')
def at(p, ch):
    t = p.v(52, 74, 48, 70)                 # ring
    st = p.v(58, 90, 54, 86)                # stem of the a
    bs = p.v(56, 82, 52, 78)                # bowl side
    bt = p.v(46, 58, 42, 54)                # bowl top and bottom
    x0, x1 = 418, 418 + st
    ring = [(x0, 452), (x1, 452), (x1, 190),
            (x1, 164, x1 + 14, 150, x1 + 36, 150),
            (x1 + 84, 150, 612, 210, 612, 304),
            (612, 470, 502, 634 - t, 346, 634 - t),
            (186, 634 - t, 36 + t, 466, 36 + t, 304),
            (36 + t, 140, 186, -26 + t, 350, -26 + t),
            (434, -26 + t, 502, 40, 548, 80),
            (590, 44),
            (524, -4, 444, -26, 350, -26),
            (162, -26, 36, 118, 36, 304),
            (36, 492, 164, 634, 346, 634),
            (530, 634, 662, 492, 662, 304),
            (662, 176, 588, 150 - t - 6, 506, 150 - t - 6),
            (448, 150 - t - 6, x0, 124, x0, 176)]
    s = Shape(ring)
    s.add(oval(178, 148, x0 + 30, 454, tx=312, bx=312, k=.57))
    s.cut(oval(178 + bs, 148 + bt, x0 + 1, 454 - bt, tx=324, bx=324, k=.6))
    return s, p.v(36, 29, 34, 28), 662, p.v(31, 26, 30, 25)
