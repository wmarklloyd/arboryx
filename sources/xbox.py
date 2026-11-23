"""Box drawing (U+2500-257F), block elements (U+2580-259F), geometric shapes.
Box glyphs span the full line box (descent -280 to ascent 960) so they join between lines."""
import math
import unicodedata
import numpy as np
from xcore import reg, field, shift, mirror_x, mirror_y, rot180
from engine import rect, circle, ellipse, poly, line, U, I, D, empty, keep_above, keep_below, keep_left, keep_right
import glyphs as G

YB, YT = -280, 960          # line box
CX, CY = 300, (YB + YT) / 2  # 340


def wts(p):
    light = 66 if not p.bold else 100
    heavy = light * 2.1
    gap = 120                 # centre-to-centre spacing of double lines
    return light, heavy, gap


def _parse(name):
    """Return {dir: weight} with dirs in L R U D and weights 'light','heavy','double'."""
    n = name.replace('BOX DRAWINGS ', '')
    segs = {}
    dirs_of = {'LEFT': 'L', 'RIGHT': 'R', 'UP': 'U', 'DOWN': 'D', 'HORIZONTAL': 'LR', 'VERTICAL': 'UD'}
    parts = n.split(' AND ')
    default = None
    for w in ('LIGHT', 'HEAVY', 'DOUBLE'):
        if n.startswith(w + ' '):
            default = w.lower()
    parsed = []
    for part in parts:
        words = part.split()
        weight = None
        dirs = ''
        for wd in words:
            if wd in ('LIGHT', 'HEAVY', 'DOUBLE', 'SINGLE'):
                weight = {'SINGLE': 'light'}.get(wd, wd.lower())
            elif wd in dirs_of:
                dirs += dirs_of[wd]
        parsed.append([dirs, weight])
    # parts without weight inherit the nearest weight (prefer the following part, else default)
    for i, (dirs, w) in enumerate(parsed):
        if w is None:
            later = [x[1] for x in parsed[i + 1:] if x[1]]
            earlier = [x[1] for x in parsed[:i] if x[1]]
            parsed[i][1] = (earlier[-1] if earlier else (later[0] if later else default or 'light'))
    for dirs, w in parsed:
        for d in dirs:
            segs[d] = w
    return segs


def _seg(d, x0, t):
    """Rectangle for a segment from the centre toward direction d, line thickness t, starting at x0
    distance from centre (negative extends past centre)."""
    if d == 'L':
        return rect(-2, CY - t / 2, CX + x0, CY + t / 2)
    if d == 'R':
        return rect(CX - x0, CY - t / 2, 602, CY + t / 2)
    if d == 'U':
        return rect(CX - t / 2, CY - x0, CX + t / 2, YT + 2)
    return rect(CX - t / 2, YB - 2, CX + t / 2, CY + x0)


def _double(d, x0, light, gap, outer=True, both=None):
    pass


def box(p, segs):
    light, heavy, gap = wts(p)
    T = {'light': light, 'heavy': heavy}
    maxw = max([T.get(w, light) for w in segs.values()] + [light])
    f = empty()
    doubles = {d for d, w in segs.items() if w == 'double'}
    singles = {d: w for d, w in segs.items() if w != 'double'}
    for d, w in singles.items():
        f = U(f, _seg(d, maxw / 2, T[w]))
    if doubles:
        g2 = gap / 2
        if not singles:
            # pipe minus channel: correct double-line joins
            pipe = empty()
            chan = empty()
            for d in doubles:
                pipe = U(pipe, _seg(d, g2 + light / 2, gap + light))
                chan = U(chan, _seg(d, g2 - light / 2, gap - light))
            f = U(f, D(pipe, chan))
        else:
            # double lines meeting a single line: run up to the single line
            sw = max(T[w] for w in singles.values())
            perp_present = any((d in 'LR') != (s in 'LR') for s in singles for d in doubles)
            for d in doubles:
                st = (-sw / 2) if perp_present else (g2 + light / 2)
                if d in 'LR':
                    for off in (-g2, g2):
                        r = _seg(d, st if perp_present else g2 + light / 2, light)
                        f = U(f, shift(r, 0, off))
                else:
                    for off in (-g2, g2):
                        r = _seg(d, st if perp_present else g2 + light / 2, light)
                        f = U(f, shift(r, off, 0))
            # a double crossing a single stops at the single line (handled by start offset)
    return f


def dashed(p, horiz, n, heavy):
    light, hv, gap = wts(p)
    t = hv if heavy else light
    f = empty()
    if horiz:
        L = 600 / n
        for i in range(n):
            f = U(f, rect(i * L + L * 0.18, CY - t / 2, i * L + L * 0.82, CY + t / 2))
    else:
        L = (YT - YB) / n
        for i in range(n):
            f = U(f, rect(CX - t / 2, YB + i * L + L * 0.18, CX + t / 2, YB + i * L + L * 0.82))
    return f


def arc(p, dirs):
    light, _, _ = wts(p)
    r = 260
    t = light
    # quarter ring joining two half-lines
    sx = 1 if 'R' in dirs else -1
    sy = 1 if 'U' in dirs else -1
    ccx, ccy = CX + sx * r, CY + sy * r
    ringf = D(ellipse(ccx, ccy, r + t / 2, r + t / 2), ellipse(ccx, ccy, r - t / 2, r - t / 2))
    q = I(ringf, keep_right(CX - t) if sx > 0 else keep_left(CX + t), keep_above(CY - t) if sy > 0 else keep_below(CY + t))
    q = I(q, (keep_left(ccx) if sx > 0 else keep_right(ccx)), (keep_below(ccy) if sy > 0 else keep_above(ccy)))
    h = rect(ccx, CY - t / 2, 602, CY + t / 2) if sx > 0 else rect(-2, CY - t / 2, ccx, CY + t / 2)
    v = rect(CX - t / 2, ccy, CX + t / 2, YT + 2) if sy > 0 else rect(CX - t / 2, YB - 2, CX + t / 2, ccy)
    return U(q, h, v)


def diag(p, which):
    light, _, _ = wts(p)
    a = line(-2, YB - 4, 602, YT + 4, light * 1.15)
    b = line(-2, YT + 4, 602, YB - 4, light * 1.15)
    f = {'/': a, '\\': b, 'x': U(a, b)}[which]
    return I(f, keep_above(YB), keep_below(YT), keep_right(-1), keep_left(601))


def _make_box(cp):
    name = unicodedata.name(chr(cp))
    def fn(p):
        n = name.replace('BOX DRAWINGS ', '')
        if 'DASH' in n:
            heavy = 'HEAVY' in n
            k = {'DOUBLE': 2, 'TRIPLE': 3, 'QUADRUPLE': 4}[[w for w in ('DOUBLE', 'TRIPLE', 'QUADRUPLE') if w in n][0]]
            return dashed(p, 'HORIZONTAL' in n, k, heavy)
        if 'ARC' in n:
            return arc(p, ''.join({'DOWN': 'D', 'UP': 'U', 'LEFT': 'L', 'RIGHT': 'R'}[w] for w in n.split() if w in ('DOWN', 'UP', 'LEFT', 'RIGHT')))
        if 'DIAGONAL' in n:
            if 'CROSS' in n:
                return diag(p, 'x')
            return diag(p, '/' if 'UPPER RIGHT TO LOWER LEFT' in n else '\\')
        return box(p, _parse(name))
    return fn


for _cp in range(0x2500, 0x2580):
    reg(_cp)(_make_box(_cp))


# ------------------------------------------------------------------ block elements
H = YT - YB


def blk(x0, y0, x1, y1):
    return rect(x0, y0, x1, y1)


reg(0x2580)(lambda p: blk(-2, CY, 602, YT + 2))
for _i in range(1, 9):
    reg(0x2580 + _i)((lambda i: (lambda p: blk(-2, YB - 2, 602, YB + H * i / 8)))(_i))
for _i in range(1, 8):
    reg(0x2588 + _i)((lambda i: (lambda p: blk(-2, YB - 2, 600 * (8 - i) / 8, YT + 2)))(_i))
reg(0x2590)(lambda p: blk(300, YB - 2, 602, YT + 2))
reg(0x2594)(lambda p: blk(-2, YT - H / 8, 602, YT + 2))
reg(0x2595)(lambda p: blk(600 - 75, YB - 2, 602, YT + 2))


def shade(density):
    def fn(p):
        f = empty()
        nx, ny = 4, 8
        cw, ch = 600 / nx, H / ny
        for i in range(nx):
            for j in range(ny):
                x0 = i * cw
                y0 = YB + j * ch
                if density == 1:
                    if (i + j) % 2 == 0:
                        f = U(f, rect(x0 + cw * 0.25, y0 + ch * 0.25, x0 + cw * 0.75, y0 + ch * 0.75))
                elif density == 2:
                    if (i + j) % 2 == 0:
                        f = U(f, rect(x0 - 0.5, y0 - 0.5, x0 + cw + 0.5, y0 + ch + 0.5))
                else:
                    f = U(f, D(rect(x0 - 0.5, y0 - 0.5, x0 + cw + 0.5, y0 + ch + 0.5),
                                rect(x0 + cw * 0.3, y0 + ch * 0.3, x0 + cw * 0.7, y0 + ch * 0.7)) if (i + j) % 2 == 0
                          else rect(x0 - 0.5, y0 - 0.5, x0 + cw + 0.5, y0 + ch + 0.5))
        return I(f, keep_above(YB - 1), keep_below(YT + 1), keep_right(-1), keep_left(601))
    return fn


reg(0x2591)(shade(1))
reg(0x2592)(shade(2))
reg(0x2593)(shade(3))

_Q = {'UL': (-2, CY, 300, YT + 2), 'UR': (300, CY, 602, YT + 2), 'LL': (-2, YB - 2, 300, CY), 'LR': (300, YB - 2, 602, CY)}
for _cp, _qs in {0x2596: ['LL'], 0x2597: ['LR'], 0x2598: ['UL'], 0x2599: ['UL', 'LL', 'LR'], 0x259A: ['UL', 'LR'],
                 0x259B: ['UL', 'UR', 'LL'], 0x259C: ['UL', 'UR', 'LR'], 0x259D: ['UR'], 0x259E: ['UR', 'LL'],
                 0x259F: ['UR', 'LL', 'LR']}.items():
    reg(_cp)((lambda qs: (lambda p: U(*[blk(*_Q[q]) for q in qs]) if len(qs) > 1 else blk(*_Q[qs[0]])))(_qs))


# ------------------------------------------------------------------ geometric shapes
def _ma(p):
    return p.ma


def sq(p, s, filled=True):
    c = p.ma
    f = rect(300 - s, c - s, 300 + s, c + s)
    if filled:
        return f
    w = p.OP * 0.9
    return D(f, rect(300 - s + w, c - s + w, 300 + s - w, c + s - w))


def tri(p, ang, s, filled=True):
    c = p.ma
    pts = [(300 + s * math.cos(math.radians(ang + k * 120)), c + s * math.sin(math.radians(ang + k * 120))) for k in range(3)]
    f = poly(pts)
    if filled:
        return f
    w = p.OP * 0.9
    pts2 = [(300 + (s - 2 * w) * math.cos(math.radians(ang + k * 120)), c + (s - 2 * w) * math.sin(math.radians(ang + k * 120))) for k in range(3)]
    return D(f, poly(pts2))


reg(0x25A0)(lambda p: sq(p, 230))
reg(0x25A1)(lambda p: sq(p, 230, False))
reg(0x25AA)(lambda p: sq(p, 130))
reg(0x25AB)(lambda p: sq(p, 130, False))
reg(0x25AC)(lambda p: rect(40, p.ma - 110, 560, p.ma + 110))
reg(0x25B2)(lambda p: tri(p, 90, 290))
reg(0x25B3)(lambda p: tri(p, 90, 290, False))
reg(0x25B6)(lambda p: tri(p, 0, 290))
reg(0x25B7)(lambda p: tri(p, 0, 290, False))
reg(0x25BC)(lambda p: tri(p, -90, 290))
reg(0x25BD)(lambda p: tri(p, -90, 290, False))
reg(0x25C0)(lambda p: tri(p, 180, 290))
reg(0x25C1)(lambda p: tri(p, 180, 290, False))
reg(0x25B8)(lambda p: tri(p, 0, 170))
reg(0x25C2)(lambda p: tri(p, 180, 170))
reg(0x25B4)(lambda p: tri(p, 90, 170))
reg(0x25BE)(lambda p: tri(p, -90, 170))
reg(0x25BA)(lambda p: tri(p, 0, 230))
reg(0x25C4)(lambda p: tri(p, 180, 230))
reg(0x25C6)(lambda p: poly([(300, p.ma + 270), (540, p.ma), (300, p.ma - 270), (60, p.ma)]))
reg(0x25C7)(lambda p: D(poly([(300, p.ma + 270), (540, p.ma), (300, p.ma - 270), (60, p.ma)]),
                        poly([(300, p.ma + 270 - p.OP * 1.4), (540 - p.OP * 1.4, p.ma), (300, p.ma - 270 + p.OP * 1.4), (60 + p.OP * 1.4, p.ma)])))
reg(0x25CF)(lambda p: circle(300, p.ma, 250))
reg(0x25CB)(lambda p: D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)))
reg(0x25EF)(lambda p: D(circle(300, p.ma, 290), circle(300, p.ma, 290 - p.OP * 0.9)))
reg(0x25CE)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), D(circle(300, p.ma, 140), circle(300, p.ma, 140 - p.OP * 0.9))))
reg(0x25C9)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), circle(300, p.ma, 130)))
reg(0x25E6)(lambda p: D(circle(300, p.ma + 20, 100), circle(300, p.ma + 20, 100 - p.OP * 0.8)))
reg(0x25D0)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), I(circle(300, p.ma, 250), keep_left(300))))
reg(0x25D1)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), I(circle(300, p.ma, 250), keep_right(300))))


@reg(0x2713)
def g_check(p):
    w = p.OP * 1.1
    return U(line(90, p.ma + 10, 230, p.ma - 170, w), line(230, p.ma - 170, 520, p.ma + 330, w * 0.8),
             circle(230, p.ma - 170, w * 0.45))


@reg(0x2717)
def g_ballotx(p):
    w = p.OP * 1.1
    return U(line(110, p.ma + 260, 490, p.ma - 230, w), line(130, p.ma - 230, 480, p.ma + 250, w * 0.8))
