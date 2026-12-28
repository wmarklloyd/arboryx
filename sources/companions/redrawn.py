"""Signs and letters that still had the base fonts' traced outlines, drawn anew (owner, 2026-12-27: "do everything"): the ezh
letters, ʋ Ʋ ʊ, ϱ ϖ, ℵ ℘, the currency signs and the double-struck capitals. The signs built on a letter (₦ ₩ ₿ ₫ ₴, ℂ ℍ ℕ ℙ ℝ ℤ) take
the face's own letter, so they follow it. The double-struck capitals follow the approved ℚ (dq.py): the letter as it is, with
a thin second line. In the Mono, Æ Œ æ œ use the whole cell. Everything is drawn upright and leant last. early() runs before
the accented forms and small capitals are made, late() after the fitting step."""
import math

import greeklc
import kit
import pathops
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib.tables import ttProgram
from greeklc import from_ball, pen
from kit import Shape, flipx, oval, poly, rect

CODE = {'Regular': 'R', 'Bold': 'B', 'Italic': 'I', 'BoldItalic': 'BI'}


# ------------------------------------------------------------------ helpers
def own(font, ch, p):
    """The font's glyph of ch as an upright Shape, where it stands."""
    s = Shape()
    lean = -kit.TAN if p.italic else 0
    font.getGlyphSet()[font.getBestCmap()[ord(ch)]].draw(TransformPen(s.p.getPen(glyphSet=font.getGlyphSet()), (1, 0, lean, 1, -lean * kit.SHEAR_Y, 0)))
    s.p.simplify(clockwise=True)
    return s


def runs(s, y):
    """Ink runs of a Shape at height y."""
    line = Shape()
    line.p = pathops.op(s.p, Shape(rect(-900, y - .5, 2500, y + .5)).p, pathops.PathOp.INTERSECTION)
    out = []
    for c in line.contours():
        xs = [v for q in c for v in q[0::2]]
        out.append((min(xs), max(xs)))
    return sorted(out)


def into_ball(bx, by, r, t, deg):
    """Last node of a stroke that runs clockwise into a ball along its rim."""
    a = math.radians(deg)
    return bx + (r - t / 2) * math.cos(a), by + (r - t / 2) * math.sin(a), deg - 90, t


def rounded(s, l, r):
    """The shape moved so that its ink runs from l to r (only moved, not stretched)."""
    b = s.p.bounds
    d = (l + r) / 2 - (b[0] + b[2]) / 2
    return s.mapped(lambda x, y: x + d, lambda x, y: y)


# ------------------------------------------------------------------ letters
def ezh(p, w, top, bot, m):
    t, d = p.v(58, 76, 54, 72), p.v(74, 104, 72, 100)
    O, tt, br = p.O * .97, p.tt, p.ball
    l, r, x1 = w * .07, w * .90, w * .27
    e = (top - t - m) / (top - m)                                    # the diagonal under the bar
    s = Shape([(l, top), (r, top), (r, top - t * .55), (x1 + d, m - 4), (x1, m - 4),
               (x1 + (r - d * 1.12 - x1) * e, top - t), (l + 62, top - t),
               (l + 46, top - t, l + 28, top - t - 30, l + 24, top - t - 92), (l, top - t - 92)])
    by = bot + br + p.v(62, 58, 62, 58)
    s.add(pen((x1, m - tt * .5 - 4, 0, tt), (w * .50, m - tt * .5 - 4, 0, tt), (w - O / 2, (m + bot) / 2 + 6, 270, O),
              (w * .46, bot + tt / 2, 180, tt), into_ball(br, by, br, tt, 186)))
    return s.add(kit.ball(br, by, br))


def hookv(p, w, top, cap=False):
    """ʋ Ʋ: the head of the u, a round foot, the right side turning in over the top."""
    S, t = (p.SC * .97 if cap else p.S), p.tt
    h = p.v(84, 122, 82, 118) if cap else p.v(76, 112, 74, 108)
    xs = p.v(52, 50, 48, 46)
    k = top / 520
    s = Shape(pen((xs + S / 2, top - 60, 270, S), (xs + S / 2, 210 * k, 270, S), (xs + S + (w - h - xs - S) * .46, -12 + t / 2, 0, t),
                  (w - h / 2, 290 * k, 90, h), (w * p.v(.72, .765, .72, .765), top + 10 - t / 2, 180, t), (w * p.v(.63, .70, .63, .70), top - 26, 214, t * 1.05)))
    return s.add(kit.cap_serif(p, xs, xs + S, xs, 30, y=top, curve=True) if cap else kit.flag(p, xs, xs + S, top + 10))


def rhotail(p, w):
    O, t = p.O * .97, p.tt
    s = Shape(oval(0, -12, w, 532)).cut(oval(O, -12 + p.tb, w - O, 532 - t, ly=265, ry=255))
    return s.add(pen((O / 2, 262, 270, O), (O / 2 + 2, 60, 271, O * .96), (w * .50, -150, 352, t * 1.35), (w * .93, -186, 338, t * 1.25)))


def omegabar(p, w):
    s = greeklc.omega(p, w).mapped(lambda x, y: x, lambda x, y: y if y < 330 else 330 + (y - 330) * .82)
    return s.add(greeklc.bar(p, w))


def aleph(p, w):
    S, t = p.SC, p.HC
    k = S * 1.18
    s = Shape(poly((0, 700), (k, 700), (w, 0), (w - k, 0)))                       # the diagonal
    s.add(pen((w * .86, 700, 270, S * .80), (w * .855, 520, 266, S * .80), (w * .62, 330, 222, t)))
    s.add(pen((w * .36, 452, 224, t), (S * .52, 215, 270, S * .84), (S * .52, 0, 270, S * .84)))
    return s


def weierstrass(p, w):
    S, O, t, r = p.S * p.v(.92, .74, .92, .74), p.O, p.tt, p.ball * p.v(.9, .84, .9, .9)
    xs = w * p.v(.30, .27, .30, .27)
    by = -240 + r + 22
    s = Shape(pen((xs + S * .80, 640, 264, t), (xs + S * .54, 430, 267, S), (xs + S * .5, 0, 270, S), (xs - S * .15, -240 + t / 2, 180, t),
                  into_ball(r, by, r, t, 188)))
    s.add(kit.ball(r, by, r))
    a, b = kit.bowl(p, xs + S, w, thick=p.O * p.v(1, .84, 1, .84))
    s.add(a)
    return s.cut(b)


# ------------------------------------------------------------------ currency
def bars(s, ys, l, r, t):
    for y in ys:
        s.add(rect(l, y - t / 2, r, y + t / 2))
    return s


def rupee(p, w):
    t, O = p.v(60, 82, 56, 78), p.v(86, 124, 84, 120)
    y2, y3 = 512, 318                                                             # the second bar, the bowl's foot
    s = Shape(rect(0, 700 - t, w, 700), rect(0, y2 - t, w, y2))
    r = w * .80
    s.add(pen((w * .20, 700 - t / 2, 0, t), (w * .36, 700 - t / 2, 0, t), (r - O / 2, (700 + y3) / 2, 270, O), (w * .34, y3 + t / 2, 180, t), (w * .04, y3 + t / 2, 180, t)))
    k = O * 1.22
    return s.add(poly((w * .04, y3 + 6), (w * .04 + k * .95, y3 + 6), (w * .92, 0), (w * .92 - k, 0)))


def lira(p, w):
    S, t = p.v(88, 134, 86, 130), p.v(54, 70, 50, 66)
    x = w * .25
    s = Shape(rect(x, 200, x + S, 700))
    h = p.v(84, 124, 82, 118)
    s.add(pen((x + S / 2, 200, 270, S), (x + S * .5 + (w * .60 - x - S * .5) * .62, -12 + t * .6, 4, t * 1.2), (w - h * .5, 330, 88, h)))
    for y in (300, 300 + t + p.v(66, 56, 66, 56)):
        s.add(poly((0, y - 34), (w * .66, y + 116), (w * .66, y + 116 + t), (0, y - 34 + t)))
    return s


def sheqel(p, w):
    v, t = p.v(68, 92, 66, 88), p.v(58, 72, 54, 68)
    g = (w - 4 * v) / 3
    a = v + g                                                                     # left edges: 0, a, 2a, 3a
    left = pen((v / 2, 0, 90, v), (v / 2, 667 - t / 2 - 1, 90, v))
    s = Shape(left, rect(0, 667 - t, a * 1.55, 667))
    s.add(pen((a * 1.5, 667 - t / 2, 0, t), (2 * a + v / 2, 470, 270, v), (2 * a + v / 2, 205, 270, v)))
    r = Shape(rect(3 * a, 0, 3 * a + v, 667), rect(a * 1.45 + v, 0, 3 * a + v, t))
    r.add(pen((a * 1.5 + v, t / 2, 180, t), (a + v / 2, 197, 90, v), (a + v / 2, 462, 90, v)))
    return s.add(r)


# ------------------------------------------------------------------ double-struck capitals
# each line and the white between them, the white narrow enough not to grey the letter at text sizes (Regular, Bold, Italic, Bold Italic), {Mono: ...}
STRUCK = {False: ((46, 56, 44, 54), (32, 50, 32, 48)), True: ((42, 50, 40, 48), (31, 46, 31, 45))}


def struck(font, ch, p):
    """Double-struck: the letter's heavy stroke, a little wider, with a white line down its middle."""
    s = own(font, ch, p)
    m, g = (p.v(*v) for v in STRUCK[p.mono])
    T, lo, hi = 2 * m + g, 60, 640
    if ch in 'HPR':
        a = runs(s, 200)
        stems = [a[0][0]] + ([a[-1][1] - T] if ch == 'H' else [])
        for x in stems:
            s.add(rect(x, 0, x + T, 700))
        for x in stems:
            s.cut(rect(x + m, lo, x + m + g, hi))
    elif ch in 'NZ':
        if ch == 'N':                                                             # the diagonal's edges, read in the two white triangles
            (y1, e1), (y2, e2) = ((y, runs(s, y)[1][0]) for y in (90, 190))
            right = runs(s, 560)
            right = right[-2][1]
        else:
            (y1, e1), (y2, e2) = ((y, runs(s, y)[0][0]) for y in (300, 400))
        k = (e2 - e1) / (y2 - y1)                                                 # run per unit of height
        f = math.hypot(1, k)
        side = right - k * 260 - T * f if ch == 'N' else e1                       # at y 300; wider towards the open side
        x = lambda y, d: side + k * (y - 300) + d * f
        band = lambda d, e, y0, y1: Shape(poly((x(y0, d), y0), (x(y0, e), y0), (x(y1, e), y1), (x(y1, d), y1)))
        box = s.p.bounds
        l, r = (runs(s, 350)[0][0], runs(s, 350)[-1][1]) if ch == 'N' else (box[0], box[2])
        s.add(band(0, T, box[1], 700).keep(rect(l, box[1], r, 700)))
        s.cut(band(m, m + g, 40, 660).keep(rect(l + m, lo + 14, r - m, hi - 14)))
    else:                                                                          # C: the heavy side of the bowl
        l, r = runs(s, 350)[0]
        move = lambda q, d: q.mapped(lambda x, y: x + d, lambda x, y: y)
        half = move(s, 0)
        top = max((q for c in s.contours() for q in [c[0]] + [v[-2:] for v in c[1:]] if q[0] < (l + s.p.bounds[2]) / 2 + 40), key=lambda q: q[1])[0]
        half.keep(rect(l - 50, -20, top, 720))
        s.add(move(half, T - (r - l)))
        inner = move(s, m)
        inner.keep(rect(l, 104, l + T + 60, 596))
        inner._op(move(s, -m).p, pathops.PathOp.INTERSECTION)
        s.cut(inner)
    return s


# ------------------------------------------------------------------ two letters in one cell (Mono)
def _caps(p):
    import uc
    c = uc.C(p)
    c.th = p.v(54, 66, 50, 62)
    c.S = p.v(80, 110, 74, 98)
    return c, uc


def _arms(s, p, c, uc, x, w, th):
    """The three arms of the E to the right of a stem ending at x."""
    mid = x + (w - x) * .66
    s.add(rect(x - 4, 700 - th, w - 14, 700), uc.beak_down(c, w - 8, 700 - th, 700 - p.v(150, 160, 146, 154)))
    s.add(rect(x - 4, 370 - th / 2, mid, 370 + th / 2), uc.mid_spur(mid - 10, 370, th, p.v(34, 30, 32, 28)))
    return s.add(rect(x - 4, 0, w - 14, th), uc.beak_up(c, w, th, p.v(160, 172, 156, 166)))


def cell_AE(p):
    c, uc = _caps(p)
    th, S, w = c.th, c.S, p.v(530, 534, 438, 446)
    x, h = w * p.v(.45, .445, .44, .435), p.v(56, 72, 52, 68)
    s = Shape(rect(x, 0, x + S, 700), poly((0, 20), (h, 20), (x + h * .9, 700 - th / 2), (x + h * .9, 700), (x - h * .25, 700)))
    s.add(rect(x * .27 + h * .4, 188, x + 4, 188 + th * .92))                       # the A's bar
    s.add(rect(x - p.v(34, 30, 30, 26), 700 - th, x + S, 700))
    s.add(rect(-p.v(16, 14, 10, 8), 0, h + p.v(36, 24, 28, 18), p.v(40, 50, 40, 48)))   # the A's foot
    return _arms(s, p, c, uc, x + S, w, th)


def cell_OE(p):
    c, uc = _caps(p)
    th, S, w = c.th, p.v(76, 100, 70, 90), p.v(532, 536, 440, 448)
    x, O = w * p.v(.44, .455, .44, .455), p.v(84, 116, 80, 104)
    t = x + 4
    s = Shape([(x + S, 0), (x + S, 700), (t, 700), (t * .42, 700, 0, 556, 0, 350), (0, 144, t * .42, 0, t, 0)])
    i, b = x - 2, 700 - th
    s.cut([(x, th), (x, b), (i, b), (i - (i - O) * .60, b, O, 350 + (b - 350) * .62, O, 350),
           (O, 350 - (350 - th) * .62, i - (i - O) * .60, th, i, th)])
    return _arms(s, p, c, uc, x + S, w, th)


def _small(p):
    q = kit.P(p.style, mono=True)
    q.S, q.O, q.ball = p.v(70, 90, 66, 84), p.v(74, 98, 70, 90), p.v(40, 52, 38, 48)
    return q


def _cell_e(s, p, q, x, w):
    """An e from x to w added to a shape, its eye open."""
    import lc
    e = w - x
    y0, y1 = lc.e_bar(p)
    s.add(Shape(lc.e_outer(e, q.O, -12 + p.tb, y0, p.v(70, 82, 70, 82), (p.v(36, 44, 34, 42), p.v(108, 124, 106, 122)), p.v(66, 78, 60, 72))).mapped(
        lambda X, Y: X + x, lambda X, Y: Y))
    return s.cut(kit.move(lc.eye(e, q.O, 532 - p.tt, y1, 4), x))


def cell_ae(p):
    import lc
    q = _small(p)
    w = p.v(526, 534, 446, 456)
    if p.italic:
        m = w * .5 + q.S * .5                                                     # the stem's right edge
        s = Shape(oval(0, -12, m, 532, tx=m * .56, bx=m * .46)).cut(oval(q.O, -12 + p.tb, m - q.S, 532 - p.tt, tx=m * .54, bx=m * .50))
        s.add(rect(m - q.S * .9, 120, m - q.S * .1, 410))
    else:
        m = w * p.v(.50, .515, .5, .5)
        s = lc.a_upright(q, m, q.O * .94, p.v(54, 60, 54, 60), p.v(420, 414, 420, 414), p.v(322, 326, 322, 326), p.v(44, 54, 44, 54), 0)
        s.cut(rect(m - 1, -20, m + 60, 80))
    s = _cell_e(s, p, q, m - q.S, w)
    if not p.italic:                                                              # the a's stem runs into the e's foot
        s.cut(poly((m - q.S - 1, -30), (m - q.S + 6, -30), (m - q.S + 6, -11), (m - q.S - 1, -11)))
    return s


def cell_oe(p):
    q = _small(p)
    w = p.v(534, 538, 448, 458)
    o = w * p.v(.54, .55, .54, .55)
    s = Shape(oval(0, -12, o, 532)).cut(oval(q.O, -12 + p.tb, o - q.O, 532 - p.tt))
    return _cell_e(s, p, q, o - q.O, w)


# ------------------------------------------------------------------ into the font
def _write(font, ch, p, shape, adv=None):
    name = font.getBestCmap()[ord(ch)]
    import repair
    g = _glyph(p, shape)
    g = repair.polish_glyph(g, font['glyf']) or g
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    font['glyf'][name] = g
    g.recalcBounds(font['glyf'])
    font['hmtx'][name] = (font['hmtx'][name][0] if adv is None else int(round(adv)), g.xMin)
    return name


def _box(font, ch, p):
    """Upright ink edges and advance of the present glyph."""
    b = own(font, ch, p).p.bounds
    return b[0], b[2], font['hmtx'][font.getBestCmap()[ord(ch)]][0]


def _glyph(p, shape):
    """The finished TrueType glyph, a point at every extreme (the slant and rounding move them)."""
    import superiors
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g = kit.ttglyph([kit.add_extrema(kit.smooth_joins(c)) for c in kit.finish(p, shape, 0)])
    g.coordinates.toInt()
    points, flags, ends, start = [], bytearray(), [], 0
    for end in g.endPtsOfContours:
        q, fl = superiors._tidy([g.coordinates[i] for i in range(start, end + 1)], [v & 1 for v in g.flags[start:end + 1]])
        points, flags = points + q, flags + bytes(fl)
        ends.append(len(points) - 1)
        start = end + 1
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(points), flags, ends
    return g


# drawn before the accented forms, small capitals and fitting: they carry these outlines (as phonetic.py)
LETTERS = 'ƷʒƸƹʋƲϱϖ'
JOINED = 'ÆŒæœ'                                                                   # in the Mono only


def early(font, style, mono, assemble):
    """The letters other glyphs are made from. Returns (names, advances, centre shifts), as phonetic.apply."""
    import handr
    p = kit.P(CODE[style], mono=mono)

    def wide(ch):
        l, r, _ = _box(font, ch, p)
        return r - l
    z, Z = (wide('ʒ'), wide('Ʒ')) if mono else (p.v(470, 489, 470, 489), wide('Ʒ'))
    zs, Zs = ezh(p, z, 520, -230, 214), ezh(p, Z, 700, -12, 408)
    turned = lambda s: Shape(*[flipx(c, 250) for c in s.contours()])
    draw = {'Ʒ': Zs, 'ʒ': zs, 'Ƹ': turned(Zs), 'ƹ': turned(zs),
            'ʋ': hookv(p, wide('ʋ') if mono else p.v(470, 492, 462, 484), 520),
            'Ʋ': hookv(p, wide('Ʋ') if mono else p.v(520, 556, 510, 546), 700, True),
            'ϱ': rhotail(p, wide('ϱ')), 'ϖ': omegabar(p, wide('ϖ'))}
    if mono:
        draw.update({'Æ': cell_AE(p), 'Œ': cell_OE(p), 'æ': cell_ae(p), 'œ': cell_oe(p)})
    names, advances, centre = [], {}, {}
    for ch, shape in draw.items():
        got, adv, shift = handr.replace_letter(font, ch, _glyph(p, shape), mono, assemble, follow=True)
        names += [n for n in got if n not in names]
        advances.update(adv)
        centre.update(shift)
        if mono and ch in JOINED:                                                 # the whole cell is used: centred on it, not on the old letter
            glyf, base = font['glyf'], font.getBestCmap()[ord(ch)]
            d = round(286.5 - (glyf[base].xMin + glyf[base].xMax) / 2)
            for n in got:
                glyf[n].coordinates.translate((d, 0))
                glyf[n].recalcBounds(glyf)
                font['hmtx'][n] = (font['hmtx'][n][0], glyf[n].xMin)
                centre[n] = centre.get(n, 0) + d
    return names, advances, centre


def glyphs(font, mono):
    """Names of the letters of early(), whose curves the fitting step keeps."""
    return [font.getBestCmap()[ord(c)] for c in LETTERS + (JOINED if mono else '')]


def late(font, style, mono):
    """The signs, after the fitting step and the pinned letters: they take the final N W B S C H P R Z and đ."""
    p = kit.P(CODE[style], mono=mono)
    names = []

    def fitted(ch, draw, wide=None):
        """Drawn as wide as the present glyph (or `wide`), about the same middle; more width widens the advance."""
        l, r, adv = _box(font, ch, p)
        w = (r - l) if wide is None else wide
        s = draw(w)
        b = s.p.bounds
        s = s.mapped(lambda x, y: (x - b[0]) * w / (b[2] - b[0]) + l, lambda x, y: y)
        if mono:
            s = rounded(s, l, r)
            names.append(_write(font, ch, p, s))
        else:
            names.append(_write(font, ch, p, s, adv + w - (r - l)))

    if 'uni028A.sc' in font['glyf'].glyphs:                                       # ʊ: its small capital, as ʀ (smallr.py)
        import smallr
        smallr._put(font, font.getBestCmap()[0x28A], 'uni028A.sc')
        names.append(font.getBestCmap()[0x28A])
    if not mono:                                                                  # the Greek phi is the Cyrillic ef: it was narrower and darker
        import copy
        cmap = font.getBestCmap()
        for end in ('', '.sc'):
            a, b = cmap[ord('Φ')] + end, cmap[ord('Ф')] + end
            if a in font['glyf'].glyphs and b in font['glyf'].glyphs:
                font['glyf'][a] = copy.deepcopy(font['glyf'][b])
                font['hmtx'][a] = font['hmtx'][b]
                names.append(a)
    fitted('ℵ', lambda w: aleph(p, w), None if mono else p.v(500, 540, 500, 530))
    fitted('℘', lambda w: weierstrass(p, w), None if mono else p.v(470, 500, 460, 490))
    # currency on the face's own letters
    t = p.v(42, 46, 38, 44) if not mono else p.v(40, 40, 36, 38)
    for ch, of, ys in (('₦', 'N', (436, 264)), ('₩', 'W', (458, 282) if not mono else (468, 292))):
        s = own(font, of, p)
        b, adv = s.p.bounds, font['hmtx'][font.getBestCmap()[ord(of)]][0]
        o = 0 if mono else 12
        l, r = (b[0] - o, b[2] + o) if not mono else (max(b[0] - 14, 8), min(b[2] + 14, 565))
        s = bars(s, ys, l, r, t).mapped(lambda x, y: x + o * .6, lambda x, y: y)
        names.append(_write(font, ch, p, s, None if mono else adv + 2 * o * .6))
    s = own(font, 'B', p)                                                         # bitcoin: two ticks above and below
    a = runs(s, 180)
    v = p.v(48, 60, 46, 58)
    x0 = a[0][1] - v * .55
    for x in (x0, x0 + v + p.v(52, 46, 50, 44)):
        s.add(rect(x, 662, x + v, 790), rect(x, -90, x + v, 38))
    names.append(_write(font, '₿', p, s, None if mono else font['hmtx'][font.getBestCmap()[ord('B')]][0]))
    s = own(font, 'S', p)                                                         # hryvnia: the S turned over sideways, two bars
    b = s.p.bounds
    s = Shape(*[flipx(c, (b[0] + b[2]) / 2) for c in s.contours()])
    l, r, adv = _box(font, '₴', p)
    s = bars(s, (418, 282), b[0] - 16, b[2] + 16, t)
    names.append(_write(font, '₴', p, rounded(s, adv / 2 - 100, adv / 2 + 100)))
    s = own(font, 'đ', p)                                                         # dong: the crossed d, raised, on a bar
    b = s.p.bounds
    f = .90
    q = 560 if not mono else 573
    s = s.mapped(lambda x, y: (x - (b[0] + b[2]) / 2) * f + q / 2, lambda x, y: y * f + 98)
    b = s.p.bounds
    h = p.v(54, 70, 50, 66)
    s.add(rect(b[0] + 14, -20, b[2] - 14, -20 + h))
    names.append(_write(font, '₫', p, s))
    fitted('₹', lambda w: rupee(p, w), p.v(430, 450, 425, 445))
    fitted('₺', lambda w: lira(p, w))
    fitted('₪', lambda w: sheqel(p, w), p.v(480, 506, 470, 496) if not mono else p.v(490, 520, 480, 505))
    for ch, of in zip('ℂℍℕℙℝℤ', 'CHNPRZ'):
        s = struck(font, of, p)
        names.append(_write(font, ch, p, s, font['hmtx'][font.getBestCmap()[ord(of)]][0]))
    import smallfigs                                                              # raised and lowered figures, fractions
    return names + smallfigs.apply(font, style, mono)
