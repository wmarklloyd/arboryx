"""Punctuation and common symbols, drawn upright (sheared with the face for the italics).

Positions and advances follow the live Regular; weights follow the face.
"""
import math

import amp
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
    return amp.ampersand(p)


def _ell(cx, cy, ax, ay, a):
    r = math.radians(a)
    return (cx + ax * math.cos(r), cy + ay * math.sin(r))


def _ell_dir(ax, ay, a):
    """Unit tangent of an ellipse at angle a, anticlockwise."""
    r = math.radians(a)
    d = (-ax * math.sin(r), ay * math.cos(r))
    n = math.hypot(*d)
    return (d[0] / n, d[1] / n)


def _pen_width(d, thick, thin, angle=10.0):
    """Width of a broad-nib stroke moving in direction d (degrees): thin along the nib, thick across it."""
    return thin + (thick - thin) * abs(math.sin(math.radians(d - angle))) ** 1.5


def _hermite(pts, closed, step=7, corners=()):
    """Cubic contour through every step-th point of a dense outline, with tangents from the dense points;
    indices in `corners` are kept as sharp points joined by lines."""
    n = len(pts)
    keep = sorted(set(list(range(0, n, step)) + list(corners) + ([] if closed else [n - 1])))

    def tan(i):
        a, b = pts[(i - 1) % n if closed else max(i - 1, 0)], pts[(i + 1) % n if closed else min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        h = math.hypot(dx, dy) or 1
        return dx / h, dy / h
    out = [tuple(pts[keep[0]])]
    seq = keep[1:] + ([keep[0] + n] if closed else [])
    prev = keep[0]
    for k in seq:
        a, b = pts[prev % n], pts[k % n]
        if prev % n in corners or k % n in corners and k - prev <= 2:
            out.append(tuple(b))
        elif k - prev == 1 or (prev % n in corners) or (k % n in corners):
            # a corner at either end: the tangent there is the neighbouring dense chord
            t0 = tan(prev % n) if prev % n not in corners else ((pts[(prev + 1) % n][0] - a[0]), (pts[(prev + 1) % n][1] - a[1]))
            t1 = tan(k % n) if k % n not in corners else ((b[0] - pts[(k - 1) % n][0]), (b[1] - pts[(k - 1) % n][1]))
            h0, h1 = math.hypot(*t0) or 1, math.hypot(*t1) or 1
            L = math.hypot(b[0] - a[0], b[1] - a[1]) / 3
            out.append((a[0] + t0[0] / h0 * L, a[1] + t0[1] / h0 * L, b[0] - t1[0] / h1 * L, b[1] - t1[1] / h1 * L, b[0], b[1]))
        else:
            t0, t1 = tan(prev % n), tan(k % n)
            L = math.hypot(b[0] - a[0], b[1] - a[1]) / 3
            out.append((a[0] + t0[0] * L, a[1] + t0[1] * L, b[0] - t1[0] * L, b[1] - t1[1] * L, b[0], b[1]))
        prev = k
    return out


def _pen_stroke(centre, thick, thin, factor=lambda u: 1.0, tip=None, angle=10.0, inside=lambda u: .5):
    """Outline of a pen stroke along a dense path [(x, y), ...]: the nib width for the local direction, times
    factor(u) (u = 0..1 along the stroke), laid inside(u) to the left of the path and the rest to the right
    (.5: centred; 1: the path is the stroke's right-hand edge). tip: end in a round cap."""
    n = len(centre)
    left, right = [], []
    for i, (x, y) in enumerate(centre):
        a, b = centre[max(i - 1, 0)], centre[min(i + 1, n - 1)]
        d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        u = i / (n - 1)
        w = _pen_width(d, thick, thin, angle) * factor(u)
        k = inside(u)
        nx, ny = -math.sin(math.radians(d)), math.cos(math.radians(d))
        left.append((x + nx * w * k, y + ny * w * k))
        right.append((x - nx * w * (1 - k), y - ny * w * (1 - k)))
    cap = []
    if tip:
        mx, my = (left[-1][0] + right[-1][0]) / 2, (left[-1][1] + right[-1][1]) / 2
        a = centre[-2]
        d = math.atan2(centre[-1][1] - a[1], centre[-1][0] - a[0])
        hw = math.hypot(left[-1][0] - mx, left[-1][1] - my)
        for k in range(1, 8):
            t = d + math.pi / 2 - math.pi * k / 8
            cap.append((mx + hw * math.cos(t), my + hw * math.sin(t)))
    pts = left + cap + right[::-1]
    return pts, (0, len(pts) - 1)


def _dense(segments, per=60):
    """Points along a chain of cubic segments [(p0, c1, c2, p3), ...]."""
    out = []
    for k, (p0, c1, c2, p3) in enumerate(segments):
        for i in range(0 if k == 0 else 1, per + 1):
            t = i / per
            mt = 1 - t
            out.append((mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p3[0],
                        mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p3[1]))
    return out


def _ell_arcs(cx, cy, a, b, t0, t1, rot=0.0):
    """Cubic segments along the ellipse (cx, cy, a, b) from parametric angle t0 to t1 (degrees, either way),
    rotated by rot degrees about its centre."""
    n = max(1, int(math.ceil(abs(t1 - t0) / 90 - 1e-9)))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda x, y: (cx + x * cr - y * sr, cy + x * sr + y * cr)
    out = []
    for k in range(n):
        u0 = math.radians(t0 + (t1 - t0) * k / n)
        u1 = math.radians(t0 + (t1 - t0) * (k + 1) / n)
        h = 4 / 3 * math.tan((u1 - u0) / 4)
        p0 = (a * math.cos(u0), b * math.sin(u0))
        p3 = (a * math.cos(u1), b * math.sin(u1))
        c1 = (p0[0] - h * a * math.sin(u0), p0[1] + h * b * math.cos(u0))
        c2 = (p3[0] + h * a * math.sin(u1), p3[1] - h * b * math.cos(u1))
        out.append(R(*c1) + R(*c2) + R(*p3))
    return out


def _ell_pt(cx, cy, a, b, t, rot=0.0):
    x, y = a * math.cos(math.radians(t)), b * math.sin(math.radians(t))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return (cx + x * cr - y * sr, cy + x * sr + y * cr)


def _bez(p0, c1, c2, p3, t):
    mt = 1 - t
    return (mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p3[0],
            mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p3[1])


def _fit_dense(pts, corners=(), tol=.6):
    """A closed cubic contour through a dense closed outline: knots at the corners and wherever a Hermite
    cubic (tangents from the dense points) would stray more than tol units."""
    n = len(pts)
    corners = sorted(set(c % n for c in corners)) or [0]

    def tan(i, side):
        if i in corners:
            q = pts[(i + 1) % n] if side > 0 else pts[(i - 1) % n]
            d = (q[0] - pts[i][0], q[1] - pts[i][1]) if side > 0 else (pts[i][0] - q[0], pts[i][1] - q[1])
        else:
            a, b = pts[(i - 2) % n], pts[(i + 2) % n]
            d = (b[0] - a[0], b[1] - a[1])
        h = math.hypot(*d) or 1
        return d[0] / h, d[1] / h

    def seg(i, j):
        a, b = pts[i % n], pts[j % n]
        t0, t1 = tan(i % n, 1), tan(j % n, -1)
        arc = sum(math.hypot(pts[(k + 1) % n][0] - pts[k % n][0], pts[(k + 1) % n][1] - pts[k % n][1]) for k in range(i, j))
        L = arc / 3
        return a, (a[0] + t0[0] * L, a[1] + t0[1] * L), (b[0] - t1[0] * L, b[1] - t1[1] * L), b

    def err(i, j, c):
        curve = [_bez(*c, k / 40) for k in range(41)]
        worst = 0.0
        for k in range(i + 1, j):
            q = pts[k % n]
            worst = max(worst, min(math.hypot(q[0] - u[0], q[1] - u[1]) for u in curve))
        return worst

    out = []

    def run(i, j):
        if j - i <= 1:
            out.append(pts[j % n])
            return
        c = seg(i, j)
        if j - i <= 3 or err(i, j, c) <= tol:
            out.append(c[1] + c[2] + c[3])
            return
        m = (i + j) // 2
        run(i, m)
        run(m, j)
    ks = corners + [corners[0] + n]
    start = pts[ks[0]]
    for a, b in zip(ks, ks[1:]):
        step = max(1, (b - a) // max(1, (b - a) // 60))
        knots = list(range(a, b, step)) + [b]
        for u, v in zip(knots, knots[1:]):
            run(u, v)
    return [tuple(start)] + out[:-1] + [out[-1]]


@glyph('@')
def at(p, ch):
    """The serif @ as the classic ones are built (owner's sheet and the faces on it, studied large; proportions
    measured, nothing traced; 2026-12-16). The a's stem and the ring are ONE stroke: the stem runs down, rounds a
    heel at its foot like the bottom of a u, runs right as a hairline and rises, swelling, into the ring's right
    side; the ring goes on over the top, heavy down the left, light along the bottom, and ends in a tail cut square
    at the lower right, below the heel. The bowl is a separate leaning oval: it meets the stem at the top, and its
    bottom curls up into the stem in a hairline, leaving a small notch above the heel. Fractions are of the ring's
    box: the heel's lowest point at .27 of the height and .70 of the width, the hairline .04 of the height, the
    ring .10 of the width at the left, .055 at the right, .05 of the height at top and bottom."""
    W, H, bot = p.v(650.0, 680.0, 650.0, 680.0), 650.0, -30.0
    F = lambda fx, fy: (fx * W, bot + fy * H)
    Ns = p.v(62, 92, 58, 88)                  # the a's stem
    Tb = p.v(66, 94, 62, 90)                  # the bowl at its left
    tb = p.v(28, 36, 26, 34)                  # the bowl's hairlines and the heel's hairline
    Tl, Tr, Tt = p.v(64, 98, 60, 94), p.v(36, 58, 34, 56), p.v(30, 42, 28, 40)    # ring: left, right, top/bottom
    if p.mono:                                # condensed into the cell: lighter, so the counters stay open
        Ns, Tb, Tl = Ns * .88, Tb * .88, Tl * .86
    cx, cy, A, B = W / 2, bot + H / 2, W / 2, H / 2
    L = math.radians(16)
    lean = math.tan(L)
    down, up = (-math.sin(L), -math.cos(L)), (math.sin(L), math.cos(L))
    ym = cy
    x50 = p.v(.700, .705, .700, .705) * W     # the stem's right edge at half height
    sr = lambda y: x50 + (y - ym) * lean
    sl = lambda y: sr(y) - Ns
    unit = lambda v: (v[0] / math.hypot(*v), v[1] / math.hypot(*v))

    def ring_w(th):
        c = math.cos(math.radians(th))
        return Tt + ((Tl if c < 0 else Tr) - Tt) * c * c

    def ell(th):
        t = math.radians(th)
        return (cx + A * math.cos(t), cy + B * math.sin(t))

    def ell_d(th):                            # anticlockwise tangent
        t = math.radians(th)
        return unit((-A * math.sin(t), B * math.cos(t)))

    def ell_in(th):                           # the ring's inside: the outside moved in by the ring's weight
        t = math.radians(th)
        n = unit((B * math.cos(t), A * math.sin(t)))
        q, w = ell(th), ring_w(th)
        return (q[0] - n[0] * w, q[1] - n[1] * w)
    top = bot + .755 * H                      # the a's top: stem and bowl
    # ---- stem + ring as one contour of a few cubics, with points only at extremes and at the corners:
    # outside: down the stem, the heel, one long sweep up the right side, over the top, down the left, along the
    # bottom to the tail; inside: back from the tail, up the left, over the top, down the right side into the U
    # under which the hairline runs, and up the stem. The right side is one curve from its widest point (above the
    # middle) down to the heel, as on the sheet; the ring is heaviest at the left and thins evenly to top and bottom.
    def arc(p0, d0, p3, d3, k):               # a cubic leaving p0 along d0 and arriving at p3 along d3
        return (p0[0] + d0[0] * k[0], p0[1] + d0[1] * k[0], p3[0] - d3[0] * k[1], p3[1] - d3[1] * k[1], p3[0], p3[1])
    Tbot = Tt * .92
    hair = p.v(25, 34, 24, 32)                # the hairline under the U
    yS1 = bot + .43 * H
    S1 = (sl(yS1), yS1)
    Bo = F(p.v(.700, .705, .700, .705), .267)
    R0, T0, L0, B0 = F(1.0, .60), F(.50, 1.0), F(0.0, .47), F(.47, 0.0)
    ta = math.radians(36)
    Te = F(.855, .118)
    dte = (math.cos(ta), math.sin(ta))
    Ri, Ti0, Li, Bi = (R0[0] - Tr, R0[1]), (T0[0], T0[1] - Tt), (L0[0] + Tl, L0[1]), (B0[0], B0[1] + Tbot)
    Bu = (F(.735, 0)[0], Bo[1] + hair)
    yS2 = bot + .40 * H
    S2 = (sr(yS2), yS2)
    wt = Tbot * 1.04
    Ti = (Te[0] - dte[1] * wt, Te[1] + dte[0] * wt)
    E, N, Wd, S_ = (1, 0), (0, 1), (-1, 0), (0, -1)

    def q(p0, p3, kx, ky):                    # handle lengths for a quarter: kx of the run, ky of the rise
        return (abs(p3[0] - p0[0]) * kx, abs(p3[1] - p0[1]) * ky)
    heel = meet(S1, down, Bo, E, q=.56)
    Q1 = arc(Bo, E, R0, N, (abs(R0[0] - Bo[0]) * .56, abs(R0[1] - Bo[1]) * .56))
    Q2 = arc(R0, N, T0, Wd, (abs(T0[1] - R0[1]) * .60, abs(T0[0] - R0[0]) * .60))
    Q3 = arc(T0, Wd, L0, S_, (abs(T0[0] - L0[0]) * .57, abs(T0[1] - L0[1]) * .57))
    Q4 = arc(L0, S_, B0, E, (abs(L0[1] - B0[1]) * .57, abs(B0[0] - L0[0]) * .57))
    Q5 = meet(B0, E, Te, dte, q=.56)
    I5 = meet(Ti, (-dte[0], -dte[1]), Bi, Wd, q=.56)
    I4 = arc(Bi, Wd, Li, N, (abs(Bi[0] - Li[0]) * .57, abs(Li[1] - Bi[1]) * .57))
    I3 = arc(Li, N, Ti0, E, (abs(Ti0[1] - Li[1]) * .57, abs(Ti0[0] - Li[0]) * .57))
    I2 = arc(Ti0, E, Ri, S_, (abs(Ri[0] - Ti0[0]) * .60, abs(Ti0[1] - Ri[1]) * .60))
    I1 = arc(Ri, S_, Bu, Wd, (abs(Ri[1] - Bu[1]) * .56, abs(Ri[0] - Bu[0]) * .56))
    cup = meet(Bu, Wd, S2, up, q=.58)
    stroke = Shape([(sl(top), top), S1, heel, Q1, Q2, Q3, Q4, Q5, Ti, I5, I4, I3, I2, I1, cup, (sr(top), top)])
    # ---- the bowl, drawn upright with its four extremes placed (a sheared oval turns into a lemon): the top
    # arcs over into the stem as a hairline that joins it below the stem's top (the a's spur); the bottom, heaviest
    # just left of centre, rounds up into the stem like the counter inside it, leaving a small notch above the heel. The
    # counter is a round oval whose top leans against the stem and whose right side the stem itself closes.
    Ctx = sl(bot + .71 * H) - .095 * W
    To = (Ctx - .02 * W, F(0, .752)[1])
    Lx, Bb = F(.265, .43), F(.41, .267)
    E1 = (sl(bot + .60 * H) + .5 * Ns, F(0, .60)[1])
    E2 = (sl(bot + .44 * H) + .45 * Ns, F(0, .44)[1])
    d60 = (-math.cos(math.radians(60)), -math.sin(math.radians(60)))
    hq = lambda a, b, k1, k2: (abs(b[0] - a[0]) * k1, abs(b[1] - a[1]) * k2)
    bowl = [To, arc(To, E, E1, S_, hq(To, E1, .56, .56)), E2, meet(E2, d60, Bb, Wd, q=.60),
            arc(Bb, Wd, Lx, N, hq(Bb, Lx, .56, .56)), arc(Lx, N, To, E, hq(To, Lx, .56, .56)[::-1])]
    Ct = (Ctx, To[1] - tb)
    Rc = (sl(bot + .56 * H) + 8, F(0, .56)[1])
    Cb = (F(.44, 0)[0], Bb[1] + 1.25 * tb)
    Cl = (Lx[0] + Tb, F(0, .43)[1])
    cnt = [Ct, arc(Ct, E, Rc, S_, hq(Ct, Rc, .56, .56)), arc(Rc, S_, Cb, Wd, (abs(Rc[1] - Cb[1]) * .50, abs(Rc[0] - Cb[0]) * .56)),
           arc(Cb, Wd, Cl, N, hq(Cb, Cl, .56, .56)), arc(Cl, N, Ct, E, hq(Ct, Cl, .56, .56)[::-1])]
    s = Shape(bowl)
    s.cut(cnt)
    s.add(*stroke.contours())
    x0, _, x1, _ = s.p.bounds
    s = s.mapped(lambda x, y: x - x0, lambda x, y: y)
    return s, p.v(40, 34, 38, 32), x1 - x0, p.v(36, 30, 34, 28)
