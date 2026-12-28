"""Characters built on a letter that has been redrawn since, made from the present letter (2026-12-28): the kelvin sign, ŀ ŉ ℏ ℃ ₱ …
kept the old K, l, n, h, C, P. A few others of the same age are drawn anew here too (Ꞷ ⁇ ₸ ℓ ⊢ ∝ …). late() runs after
redrawn.late, on the finished letters, so they follow them at every build."""
import copy

import greeklc
import kit
import pathops
from greeklc import pen
from kit import Shape, poly, rect
from redrawn import CODE, _box, _write, own, runs

EDGE = 20                                                                         # the least white at the sides of the Mono cell


def moved(s, dx=0, dy=0, kx=1, ky=1):
    return s.mapped(lambda x, y: x * kx + dx, lambda x, y: y * ky + dy)


def height(s, x):
    """Ink runs of a Shape at the place x, from below."""
    line = Shape()
    line.p = pathops.op(s.p, Shape(rect(x - .5, -500, x + .5, 1100)).p, pathops.PathOp.INTERSECTION)
    return sorted((min(v for q in c for v in q[1::2]), max(v for q in c for v in q[1::2])) for c in line.contours())


def narrow(s, w, keep=1.0, y=300):
    """The shape as wide as w: its main stem (the first run of ink at the height y) keeps this much of its width, and only
    the rest is squeezed (as handr's Mono letters)."""
    x0, _, x1, _ = s.p.bounds
    a, b = runs(s, y)[0]
    f = (w - (b - a) * keep) / (x1 - x0 - (b - a))
    A, B = x0 + (a - x0) * f, x0 + (a - x0) * f + (b - a) * keep
    return s.mapped(lambda x, y: x0 + (x - x0) * f if x < a else A + (x - a) * keep if x < b else B + (x - b) * f, lambda x, y: y)


def dot_of(s):
    """Centre and radius of the smallest contour."""
    boxes = [(min(v for q in c for v in q[0::2]), min(v for q in c for v in q[1::2]), max(v for q in c for v in q[0::2]), max(v for q in c for v in q[1::2]))
             for c in s.contours()]
    x0, y0, x1, y1 = min(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    return (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) / 2


def query(p, w):
    """A question mark for half a cell (punct.question, narrower)."""
    br, th, sw, mx = p.v(36, 46, 34, 44), p.v(72, 100, 68, 96), p.v(56, 82, 52, 78), w * .48
    it, by = 712 - p.v(48, 60, 44, 56), 560
    s = Shape([(4, by), (4, 650, w * .20, 712, w * .52, 712), (w * .82, 712, w, 634, w, 528), (w, 440, w * .92, 396, w * .76, 352),
               (w * .65, 322, mx + sw / 2, 300, mx + sw / 2, 262), (mx + sw * .42, 206), (mx - sw * .42, 206), (mx - sw / 2, 270),
               (mx - sw / 2, 334, w - th, 400, w - th, 522), (w - th, 604, w * .70, it, w * .54, it), (w * .40, it, br * 2, 640, br * 1.6, by)],
              kit.ball(4 + br, by, br))
    r = p.v(46, 58, 44, 56)
    return s.add(kit.ball(mx, r - 12, r))


def script_l(p, w):
    t, O = p.v(50, 66, 46, 62), p.v(84, 124, 80, 118)
    return Shape(pen((t * .3, 150, 38, t), (w * .80, 600, 80, t), (w * .60, 762 - t / 2, 180, t), (w * .20 + O * .30, 470, 265, O),
                     (w * .62, -12 + t * .6, 0, t * 1.2), (w - t * .2, 118, 52, t)))


def alpha_sign(p, w, b0, b1):
    """∝: one stroke, its loop to the left."""
    import math
    t, m, ry = p.v(62, 88, 58, 84), (b0 + b1) / 2, (b1 - b0) / 2
    d = w * .58                                                                   # the ring's width
    s = Shape(kit.oval(0, b0, d, b1)).cut(kit.oval(t, b0 + t * .94, d - t, b1 - t * .94))
    for c in (1, -1):                                                             # the tails leave the ring's right side
        y = ry - t * .42
        a = math.degrees(math.atan2(y - t * .22, w - d + t * .6))
        s.add(pen((w, m + c * y, 180 + c * (a - 8), t), (d - t * .6, m + c * t * .22, 180 + c * (a + 8), t)))
    return s


BEFORE = 'ƉƂĿƦꟇꟈꞶⱭẞ'      # needed before the small capitals, which are made from the capitals


def early(font, style, mono, shifts):
    return late(font, style, mono, BEFORE, shifts)


def late(font, style, mono, only=None, shifts=None):
    """`shifts`, if given, takes {glyph: how far its ink's middle moved}, for its accents' anchors (letters.move_anchors)."""
    if shifts is not None:
        middle = lambda g: (font['glyf'][g].xMin + font['glyf'][g].xMax) / 2
        before = {g: middle(g) for g in font.getBestCmap().values() if font['glyf'][g].numberOfContours > 0}
        names = late(font, style, mono, only)
        for g in set(names):
            font['glyf'][g].recalcBounds(font['glyf'])
            shifts[g] = shifts.get(g, 0) + middle(g) - before[g]
        return names
    p = kit.P(CODE[style], mono=mono)
    cmap, names = font.getBestCmap(), []
    advance = lambda ch: font['hmtx'][cmap[ord(ch)]][0]

    def same(ch, as_):
        if only and ch not in only:
            return
        a, b = cmap[ord(ch)], cmap[ord(as_)]
        font['glyf'][a], font['hmtx'][a] = copy.deepcopy(font['glyf'][b]), font['hmtx'][b]
        names.append(a)

    def put(ch, s, adv=None):
        """In the Mono centred, and narrowed where it is wider than the cell allows."""
        if only and ch not in only:
            return
        if mono:
            b = s.p.bounds
            room = 573 - 2 * EDGE - (24 if p.italic else 0)
            if b[2] - b[0] > max(room, 545):
                s = narrow(s, room, .94)
                b = s.p.bounds
            s, adv = moved(s, 286.5 - (b[0] + b[2]) / 2), None
        names.append(_write(font, ch, p, s, adv))

    same('\u212a', 'K')                                                      # kelvin
    same('Ɖ', 'Đ')
    if style != 'Regular':
        same('κ', 'ĸ')
        same('Ƃ', 'Б')

    # ---- a letter with something beside it
    for ch, of, y in (('Ŀ', 'L', 350), ('ŀ', 'l', 350)):
        old, s = own(font, ch, p), own(font, of, p)
        cx, cy, r = dot_of(old)
        x = runs(s, y)[0][1] + max(cx - r - runs(old, cy + r + 30)[0][1], p.v(40, 34, 38, 32)) + r
        s.add(kit.ball(x, cy, r))
        put(ch, s, advance(of) if ch == 'Ŀ' else max(advance(of), x + r + p.v(34, 28, 32, 26)))
    n, q = own(font, 'n', p), own(font, '’', p)
    a, b = n.p.bounds, q.p.bounds
    q = moved(q, -b[0], 768 - b[3])
    w, over = b[2] - b[0], p.v(30, 34, 26, 30)
    if mono:
        q = moved(q, 0, 768 * .12, .88, .88)
        w = q.p.bounds[2]
        over = max(over, w + a[2] - a[0] - (573 - 2 * EDGE - (24 if p.italic else 0)))
    dx = w - over - a[0]
    put('ŉ', moved(n, dx + 24).add(moved(q, 24)), advance('n') + dx + 24)

    # ---- strokes through a letter
    s = own(font, 'R', p)                                                          # yr: the stem goes down below the line
    (x0, x1), low = runs(s, 200)[0], runs(s, 14)
    foot = moved(own(font, 'R', p), 0, -180)
    edge = (low[0][1] + low[1][0]) / 2
    foot.keep(rect(-300, -260, edge, -40))
    s.cut(rect(-300, -40, x0, 130), rect(x1, -40, edge, 130))
    put('Ʀ', s.add(foot).add(rect(x0, -100, x1, 200)), advance('R'))
    for ch, of, crossed in (('Ꟈ', 'D', 'Đ'), ('ꟈ', 'd', 'đ')):
        s, c = own(font, of, p), own(font, crossed, p)
        x0, x1 = runs(s, 350)[0] if of == 'D' else runs(s, 600)[-1]
        y0, y1 = min((r for x in (16, 30) for r in height(c, x0 - x)), key=lambda r: abs((r[0] + r[1]) / 2 - (350 if of == 'D' else 620)) + 4 * abs(r[1] - r[0] - 55))
        e = p.v(58, 50, 54, 46)
        put(ch, s.add(rect(x0 - e, y0, x1 + e * (.6 if of == 'd' else 1), y1)), advance(of))
    s = own(font, 'h', p)                                                          # the reduced Planck constant: a rising bar
    x0, x1 = runs(s, 600)[0]
    e, t, m = p.v(76, 62, 72, 60), p.v(48, 60, 44, 56), (x0 + x1) / 2
    half = (x1 - x0) / 2 + e
    put('ℏ', s.add(poly((m - half, 588), (m + half, 588 + half * .56), (m + half, 588 + half * .56 + t), (m - half, 588 + t))), advance('h'))
    s = own(font, 'P', p)                                                          # peso, ruble
    b, t = s.p.bounds, p.v(42, 46, 38, 44) if not mono else p.v(38, 40, 36, 38)
    x0, x1 = runs(s, 200)[0]
    top, bot = height(s, x1 + 40)[-1], height(s, x1 + 40)[-2]
    gap = (top[0] - bot[1] - 2 * t) / 3
    o = 34 if not mono else 26
    peso = own(font, 'P', p)
    for y in (bot[1] + gap, bot[1] + 2 * gap + t):
        peso.add(rect(x0 - o - 40, y, b[2] + o, y + t))
    if not p.bold:                                                                 # the bold ones are pinned (agreed.py)
        put('₱', moved(peso, o * .6), advance('P') + o)
    th = bot[1] - bot[0]
    s.add(rect(x0 - p.v(84, 78, 80, 74), bot[0], x0 + 10, bot[1]),
          rect(x0 - p.v(84, 78, 80, 74), bot[0] - th - p.v(82, 62, 80, 62), (x1 + b[2]) / 2 + 20, bot[0] - p.v(82, 62, 80, 62)))
    put('₽', moved(s, 24), advance('P') + 24)
    s = own(font, 'T', p)                                                          # tenge: two level bars, the stem and foot of the T
    b, (x0, x1), t = s.p.bounds, runs(s, 300)[0], p.v(56, 72, 52, 68)
    y = 700 - 2 * t - 112                                                          # 1 px of white from 9 px up
    s.keep(rect(-300, -50, 900, y + 10)).cut(rect(-300, 250, x0, 720), rect(x1, 250, 900, 720))
    put('₸', s.add(rect(b[0], 700 - t, b[2], 700), rect(b[0], y, b[2], y + t)), advance('T'))
    if style == 'Regular':
        l, r, adv = _box(font, '¥', p)                                             # yen and euro as in the other faces (latin.py)
        s = own(font, 'Y', p)
        b = s.p.bounds
        k = min(1, (r - l + 10) / (b[2] - b[0]))
        s = moved(s, -(b[0] + b[2]) / 2 * k, kx=k)
        e, t = min(158, (b[2] - b[0]) * k * .31), 48
        s.add(rect(-e, 262, e, 262 + t), rect(-e, 144, e, 144 + t))
        put('¥', moved(s, adv / 2), adv)
        l, r, adv = _box(font, '€', p)
        s = own(font, 'C', p)
        b = s.p.bounds
        k = (r - l - 46) / (b[2] - b[0])
        s, w, t = moved(s, 46 - b[0] * k, kx=k), r - l, 50
        s.add(poly((0, 398), (w * .74, 398), (w * .71, 398 + t), (22, 398 + t)), poly((0, 258), (w * .69, 258), (w * .66, 258 + t), (22, 258 + t)))
        put('€', moved(s, (adv - w) / 2), adv)

    # ---- two in one
    for ch, of in (('℃', 'C'), ('℉', 'F')):
        ring, s = own(font, '°', p), own(font, of, p)
        a, b = ring.p.bounds, s.p.bounds
        k = .92 if not mono else .80
        ring = moved(ring, -a[0] * k + p.v(34, 28, 34, 28), 712 - a[3] * k, k, k)
        rw = (a[2] - a[0]) * k
        if mono:
            s = narrow(s, 573 - 2 * EDGE - (24 if p.italic else 0) - rw - (-14 if of == 'C' else 8), .85 if p.bold else .92)
            b = s.p.bounds
        x = ring.p.bounds[2] + (p.v(26, 22, 24, 20) if not mono else (-14 if of == 'C' else 8)) - b[0]
        put(ch, ring.add(moved(s, x)), x + advance(of))
    if mono:
        w = p.v(246, 254, 232, 240)
        s = query(p, w)
        put('⁇', s.add(moved(query(p, w), w + p.v(34, 24, 30, 22))))
    else:
        s = own(font, '?', p)
        b = s.p.bounds
        step = b[2] - b[0] + p.v(48, 40, 46, 38)
        put('⁇', s.add(moved(own(font, '?', p), step)), advance('?') + step)
    for ch, k in (('Ⅱ', 2), ('Ⅲ', 3)):
        if mono:
            room = (573 - 2 * EDGE - (24 if p.italic else 0)) / k
            S = p.v(84, 128, 82, 122) if k == 2 else p.v(68, 94, 66, 90)
            e, s = (room - S) / 2 - 5, Shape()
            for i in range(k):
                x = i * room + 5 + e
                s.add(rect(x, 0, x + S, 700), kit.cap_serif(p, x, x + S, e, e, curve=True), kit.foot(p, x, x + S, e, e, curve=True))
        else:
            s = own(font, 'I', p)
            for i in range(1, k):
                s.add(moved(own(font, 'I', p), i * advance('I') * .97))
        put(ch, s, advance('I') * (1 + (k - 1) * .97))

    # ---- drawn anew
    if style == 'Regular':
        import latin
        s, lsb, w, rsb = latin.Germandbls(p, 'ẞ')
        l, r, _ = _box(font, 'ẞ', p)
        if mono:
            s = narrow(s, r - l)
        put('ẞ', moved(s, lsb), lsb + w + rsb)
    l, r, adv = _box(font, 'Ꞷ', p)
    q = kit.P(p.style, mono=mono)
    v = p.v
    q.v = lambda *a: v(*a) * 1.06
    q.tt = q.tb = p.tb * .80
    lo, hi, _ = _box(font, 'ω', p)
    w = r - l if mono else (hi - lo) * 1.135
    s = moved(greeklc.omega(q, w), kx=1, dy=4, ky=700 / 524)
    put('Ꞷ', moved(s, l), adv + w - (r - l))
    s = own(font, 'ɑ', p)
    b, k = s.p.bounds, 1.0 if mono else 1.12
    put('Ɑ', moved(s, b[0] * (1 - k), kx=k, ky=700 / 520), advance('ɑ') + (b[2] - b[0]) * (k - 1))
    if p.italic:                                                                   # a circled a with two storeys: the other reads as @
        import lc
        s = own(font, 'ⓐ', p)
        b, t = s.p.bounds, runs(s, 330)[0]
        t = t[1] - t[0]
        ring = Shape(kit.oval(*b)).cut(kit.oval(b[0] + t, b[1] + t * .92, b[2] - t, b[3] - t * .92))
        w = 420
        q = kit.P('R')
        a = lc.a_upright(q, w, q.O * .94, 56, 420, 322, 46, 0)
        c, k = a.p.bounds, p.v(0, 0, .56, .62)
        put('ⓐ', ring.add(moved(a, (b[0] + b[2]) / 2 - (c[0] + c[2]) / 2 * k, (b[1] + b[3]) / 2 - (c[1] + c[3]) / 2 * k, k, k)), advance('ⓐ'))
    if p.bold:
        l, r, adv = _box(font, 'ℓ', p)
        w = (r - l) * 1.12
        put('ℓ', moved(script_l(p, w), l), adv + w - (r - l))
        for ch in '⊢⊩⊤':                                                           # plain bars, read from the old drawing
            s, adv = own(font, ch, p), advance(ch)
            x0, y0, x1, y1 = s.p.bounds
            if ch == '⊤':
                t, (a, b) = height(s, x0 + 20)[0], runs(s, y0 + 40)[0]
                s = Shape(rect(x0, t[0], x1, y1), rect(a, y0, b, y1))
            else:
                t = height(s, x1 - 20)[0]
                s = Shape(rect(x0, t[0], x1, t[1]))
                for a, b in runs(own(font, ch, p), y1 - 30):
                    s.add(rect(a, y0, b, y1))
            put(ch, s, adv)
        s, adv = own(font, '∝', p), advance('∝')
        x0, y0, x1, y1 = s.p.bounds
        put('∝', moved(alpha_sign(p, x1 - x0, y0, y1), x0), adv)
        s, adv = own(font, '≔', p), advance('≔')                                   # colon and equals: two round dots
        x0, y0, x1, y1 = s.p.bounds
        r, bars = p.v(0, 54, 0, 52), height(s, x1 - 30)
        eq = Shape(*[rect(x0 + 2 * r + p.v(0, 34, 0, 34), a, x1, b) for a, b in bars])
        m = (bars[0][0] + bars[-1][1]) / 2
        put('≔', eq.add(kit.ball(x0 + r, m - 104, r), kit.ball(x0 + r, m + 104, r)), adv)
    return names
