"""Diacritics, drawn upright about x = 0.

Marks above stand on y = 0; marks below hang from y = 0 (their own gap included); cedilla, ogonek and
horn start at their attachment point. `case` gives the flatter capital form.
"""
import math

from kit import K, drop, meet, move, oval, poly, tf, turn


def _flip(c, h):
    return tf(c, lambda x, y: -x, lambda x, y: y)


def acute(p):
    w, h = p.v(158, 180, 152, 174), 152
    return [[(-w * .50, 16), (-w * .22, h * .42, -w * .05, h * .74, w * .08, h * .93),
             (w * .20, h * 1.07, w * .50, h * 1.00, w * .50, h * .83),
             (w * .50, h * .66, w * .05, h * .36, -w * .34, 0),
             (-w * .44, -4, -w * .55, 6, -w * .50, 16)]]


def grave(p):
    return [_flip(c, 0) for c in acute(p)]


def circumflex(p):
    w, h = p.v(252, 262, 246, 256), 150
    t, d = p.v(60, 90, 56, 86), p.v(66, 88, 62, 84)
    tw = p.v(54, 78, 50, 74)
    return [poly((-w / 2, 10), (-tw / 2, h), (tw / 2, h), (w / 2, 10), (w / 2 - t, 0), (0, h - d), (-w / 2 + t, 0))]


def caron(p):
    return [tf(c, lambda x, y: x, lambda x, y: 150 - y) for c in circumflex(p)]


def dieresis(p):
    d, g = p.v(104, 126, 100, 122), p.v(86, 66, 84, 64)
    return [oval(-g / 2 - d, 0, -g / 2, d + 4, k=.58), oval(g / 2, 0, g / 2 + d, d + 4, k=.58)]


def dotabove(p):
    d = p.v(114, 150, 110, 146)
    return [oval(-d / 2, 0, d / 2, d + 2, k=.58)]


def macron(p):
    w, t = p.v(236, 244, 230, 238), p.v(52, 64, 48, 60)
    return [poly((-w / 2, 6), (w / 2, 6), (w / 2, 6 + t), (-w / 2, 6 + t))]


def _bowl(p, w, h):
    s, tt = p.v(40, 62, 44, 58), p.v(44, 56, 44, 56)
    return [(-w / 2, h), (-w / 2, h * .34, -w * .30, 0, 0, 0), (w * .30, 0, w / 2, h * .34, w / 2, h),
            (w / 2 - s, h), (w / 2 - s - 4, h * .62, w * .19, tt, 0, tt),
            (-w * .19, tt, -w / 2 + s + 4, h * .62, -w / 2 + s, h)]


def breve(p):
    return [_bowl(p, p.v(250, 268, 244, 262), p.v(118, 124, 116, 122))]


def invbreve(p):
    h = p.v(118, 124, 116, 122)
    return [tf(c, lambda x, y: x, lambda x, y: h - y) for c in breve(p)]


def ring(p):
    d, t = p.v(148, 176, 150, 172), p.v(38, 56, 45, 57)
    o = oval(-d / 2, 0, d / 2, d, k=K)
    i = oval(-d / 2 + t, t, d / 2 - t, d - t, k=K)
    i = [i[0]] + i[1:]
    return [o, ('cut', i)]


def tilde(p):
    t = p.v(48, 68, 44, 64)
    w, a, mid = p.v(266, 286, 260, 280), 24, 62
    hi, lo = mid + a, mid - a
    top = [(-w / 2, lo + t * .35),
           (-w * .47, mid + a * .4 + t / 2, -w * .36, hi + t / 2, -w * .21, hi + t / 2),
           (-w * .04, hi + t / 2, w * .06, lo + t / 2, w * .21, lo + t / 2),
           (w * .33, lo + t / 2, w * .43, mid - a * .2 + t / 2, w / 2, hi + t * .35)]
    under = tf(top, lambda x, y: -x, lambda x, y: 2 * mid - y)
    return [top + under]


def doubleacute(p):
    k = .80
    g = p.v(66, 86, 64, 84)
    return [tf(c, lambda x, y: x * k + s * g, lambda x, y: y) for c in acute(p) for s in (-1, 1)]


def doublegrave(p):
    return [_flip(c, 0) for c in doubleacute(p)]


def _comma(p, cx, top, size):
    """A comma whose dot has its top at `top`."""
    from punct import comma
    r = size / 2
    d = p.v(116, 156, 112, 152)
    c = comma(p, 0, 0, size / d)
    ys = [v for s in c for v in s[1::2]]
    return move(c, cx - r, top - max(ys))


def commabelow(p):
    return [_comma(p, 6, -52, p.v(100, 126, 96, 122))]


def turnedcomma(p):
    c = _comma(p, 0, 0, p.v(100, 122, 96, 118))
    ys = [v for s in c for v in s[1::2]]
    xs = [v for s in c for v in s[0::2]]
    c = turn(c, (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2)
    ys = [v for s in c for v in s[1::2]]
    return [move(c, 0, -min(ys))]


def hook(p):
    """Vietnamese hook above: a ball-less hook, thin over the top, full on the shoulder, falling in one
    S curve into a short stem, so the inside stays open in the bold weights."""
    t, tt = p.v(46, 66, 50, 64), p.v(36, 56, 44, 56)
    h = 186
    r = 98 - t                                            # inner side of the shoulder
    return [[(-72, 130), (-62, 168, -26, h, 20, h),
             (68, h, 100, 160, 100, 124), (100, 74, 34, 62, 34, 0),
             (34 - t, 0), (34 - t, 64, r, 70, r, 120),
             (r, 134, r - 10, h - tt, 16, h - tt),
             (-6, h - tt, -22, h - tt - 3, -34, h - tt - 14), (-46, h - tt - 30, -76, 108, -72, 130)]]


def _below(contours, h, gap=50):
    return [move(c, 0, -gap - h) for c in contours]


def dotbelow(p):
    d = p.v(114, 148, 110, 144)
    return [oval(-d / 2, -48 - d, d / 2, -48, k=.58)]


def dieresisbelow(p):
    d = p.v(104, 126, 100, 122)
    return _below(dieresis(p), d + 4, 48)


def ringbelow(p):
    d = p.v(148, 162, 144, 158)
    return [('cut', move(c[1], 0, -d - 44)) if isinstance(c, tuple) else move(c, 0, -d - 44) for c in ring(p)]


def circumflexbelow(p):
    return _below(circumflex(p), 150)


def brevebelow(p):
    return _below(breve(p), p.v(118, 124, 116, 122))


def tildebelow(p):
    return _below(tilde(p), 124, 34)


def macronbelow(p):
    t = p.v(52, 64, 48, 60)
    return _below(macron(p), t + 6, 52)


def cedilla(p):
    t = p.v(38, 58, 44, 56)
    return [[(-26, 14), (30, 14), (10, -40), (24, -34, 38, -34, 50, -34),
             (104, -36, 138, -72, 138, -122), (138, -182, 80, -222, 6, -222), (-34, -222, -66, -214, -84, -204),
             (-68, -222 + t + 4), (-46, -222 + t - 6, -22, -222 + t - 6, 6, -222 + t - 6),
             (52, -222 + t - 6, 138 - t - 4, -164, 138 - t - 4, -126),
             (138 - t - 4, -94, 62, -80, 34, -80), (14, -80, -8, -82, -30, -88)]]


def ogonek(p):
    t = p.v(46, 68, 44, 64)
    e = -222 + t                                          # inner bottom of the hook; the tip rises off it
    return [[(18, 26), (80, -2), (40, -30, 8 - 66 + t, -72, -58 + t, -122),
             (-58 + t, -156, -36 + t, e, 36, e), (62, e, 80, e + 3, 98, e + 10),
             (118, e - 16), (92, -226, 64, -234, 30, -234), (-30, -234, -58, -194, -58, -140),
             (-58, -80, -22, -30, 18, 4)]]


def horn(p):
    t = p.v(56, 78, 52, 74)
    return [[(-30, -16), (24, -4, 54, 24, 54, 62), (54, 82, 42, 96, 22, 104),
             (40, 150), (104, 132, 54 + t, 96, 54 + t, 60), (54 + t, -6, 50, -58, -14, -74)]]


# code point -> (class, builder)
MARKS = {
    0x300: ('top', grave), 0x301: ('top', acute), 0x302: ('top', circumflex), 0x303: ('top', tilde),
    0x304: ('top', macron), 0x306: ('top', breve), 0x307: ('dot', dotabove), 0x308: ('top', dieresis),
    0x309: ('top', hook), 0x30A: ('top', ring), 0x30B: ('top', doubleacute), 0x30C: ('top', caron),
    0x30F: ('top', doublegrave), 0x311: ('top', invbreve), 0x312: ('top', turnedcomma),
    0x31B: ('horn', horn), 0x323: ('dotbelow', dotbelow), 0x324: ('below', dieresisbelow),
    0x325: ('below', ringbelow), 0x326: ('below', commabelow), 0x327: ('cedilla', cedilla),
    0x328: ('ogonek', ogonek), 0x32D: ('below', circumflexbelow), 0x32E: ('below', brevebelow),
    0x330: ('below', tildebelow), 0x331: ('below', macronbelow),
}
ABOVE = ('top', 'dot')


def build(p, cp, case=False):
    """(class, [('add'|'cut', contour)]) of a mark; capitals get a flatter form."""
    kind, fn = MARKS[cp]
    out = []
    for c in fn(p):
        op = 'add'
        if isinstance(c, tuple) and c and c[0] == 'cut':
            op, c = c
        if case and kind in ABOVE and cp not in (0x307, 0x308, 0x312):
            c = tf(c, lambda x, y: x, lambda x, y: y * .76)
        out.append((op, c))
    return kind, out


def height(contours):
    return max(v for _, c in contours for s in c for v in s[1::2])
