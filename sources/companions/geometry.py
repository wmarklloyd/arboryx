"""Arrows, ≪ ≫ ≮ ≯ and the glyphs that are other glyphs of the font (2026-12-27).

The arrows had tiny blunt heads that clotted into a blob in the bolds; they are redrawn as one family: an open chevron
with a sharp mitred tip and square arm ends on the old shaft (thickness, centre line, length and advance measured from
the glyph being replaced). ≮ ≯ are the face's own < > with a stroke. Ω ∆ ɸ and the Roman numerals become copies of
their letters, the phonetic small capitals the face's own small capitals at x-height, ɒ the turned ɑ.

apply(font, style, mono) works on an unhinted face that already has its small capitals; returns the changed names."""
import copy
import math

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

import kit
import signs
import smallr
from tidy import tidy

# head of a single arrow: half height (regular, bold), arm angle to the shaft, arm thickness in shafts
HEAD = (150, 185)
ANGLE = 40
ARM = .90
PAIR_HEAD = (136, 162, 43)        # ↔: two lower heads and a wider opening, so that a shaft shows between them
DOUBLE_HEAD = (232, 262, 43)      # ⇒: the chevron stands well beyond the two bars
DOUBLE_PAIR = (236, 262, 57)      # ⇔: a wider opening still, two heads on one short arrow
STACK_HEAD = (126, 150)           # ⇄: smaller heads
STACK_SPREAD = (0, 8)             # the bold shafts of ⇄ move apart, so that the heads keep clear
MATH = (200, 38, 58, 82)          # ≪ ≫: half height, half opening angle, arm (regular, bold)


# ------------------------------------------------------------------ measuring the old glyph
def _box(font, name):
    g = font['glyf'][name]
    g.recalcBounds(font['glyf'])
    return g.xMin, g.yMin, g.xMax, g.yMax


def _swap(path):
    """The path with x and y exchanged, so that signs._runs can scan it vertically."""
    from fontTools.misc.transform import Transform
    from fontTools.pens.transformPen import TransformPen
    p = signs.Path()
    path.draw(TransformPen(signs.PathPen(p), Transform(0, 1, 1, 0, 0, 0)))
    return p


def _v(font, name, x):
    return signs._runs(_swap(signs._glyph_path(font, name)), x + .37)


def _h(font, name, y):
    return signs._runs(signs._glyph_path(font, name), y + .37)


def _mid(run):
    return (run[0] + run[1]) / 2, run[1] - run[0]


# ------------------------------------------------------------------ drawing
class _Frame:
    """(u, v) -> font units: u runs along the arrow and is 0 at the tip, v across it."""

    def __init__(self, tip, direction):
        n = math.hypot(*direction)
        self.t, self.d = tip, (direction[0] / n, direction[1] / n)

    def poly(self, *pts):
        (tx, ty), (dx, dy) = self.t, self.d
        return [(tx + u * dx - v * dy, ty + u * dy + v * dx) for u, v in pts]


def _back(h, a, th):
    """How far a head reaches back from its tip."""
    return h / math.tan(th) + a * math.sin(th)


def _fit(h, a, angle, room):
    """Head (h, angle in radians) reaching back no further than room: first a wider opening, then a lower head."""
    th = math.radians(angle)
    while _back(h, a, th) > room and th < math.radians(46):
        th += math.radians(.5)
    if _back(h, a, th) > room:
        h = (room - a * math.sin(th)) * math.tan(th)
    return h, th


def _chevron(f, h, a, th):
    ox = -h / math.tan(th)
    ix, iy = ox - a * math.sin(th), h - a * math.cos(th)
    return f.poly((0, 0), (ox, h), (ix, iy), (-a / math.sin(th), 0), (ix, -iy), (ox, -h))


def _join(a, th):
    """u of the point where a shaft ends inside the head."""
    return -.7 * a / math.sin(th)


def _arrow(tail, tip, s, h, angle=ANGLE, arm=ARM, both=False, bar=0):
    """Contours of a single-shafted arrow from tail to tip (points on the centre line)."""
    length = math.dist(tail, tip)
    a = arm * s
    if both:
        h, th = _fit(h, a, angle, (length - 40) / 2)
    else:
        th = math.radians(angle)
    d = (tip[0] - tail[0], tip[1] - tail[1])
    f = _Frame(tip, d)
    out = [_chevron(f, h, a, th)]
    u0 = -length
    if both:
        out.append(_chevron(_Frame(tail, (-d[0], -d[1])), h, a, th))
        u0 = -length - _join(a, th)
    u1 = _join(a, th)
    out.append(f.poly((u0, -s / 2), (u1, -s / 2), (u1, s / 2), (u0, s / 2)))
    if bar:
        out.append(f.poly((-length, -bar), (-length + s, -bar), (-length + s, bar), (-length, bar)))
    return out


def _double(tail, tip, g, t, h, both=False, angle=ANGLE):
    """Two bars at +-g from the centre line, thickness t, their ends inside one chevron (or one at each end)."""
    length = math.dist(tail, tip)
    a = .95 * t
    if both:
        h, th = _fit(h, a, angle, (length - 36) / 2)
    else:
        th = math.radians(angle)
    d = (tip[0] - tail[0], tip[1] - tail[1])
    f = _Frame(tip, d)
    out = [_chevron(f, h, a, th)]
    if both:
        out.append(_chevron(_Frame(tail, (-d[0], -d[1])), h, a, th))

    def end(v):                       # half way into the arm
        return -.5 * a / math.sin(th) - abs(v) / math.tan(th)

    for side in (1, -1):
        v0, v1 = side * (g - t / 2), side * (g + t / 2)
        start0 = -length - end(v0) if both else -length
        start1 = -length - end(v1) if both else -length
        out.append(f.poly((start0, v0), (end(v0), v0), (end(v1), v1), (start1, v1)))
    return out


def _shape(contours):
    s = kit.Shape()
    for c in contours:
        s.add(c)
    return s


def _write(font, name, shape, style='R', dx=0.0, italic=False, advance=None):
    p = kit.P(style, font['post'].isFixedPitch)
    p.italic = italic
    g = kit.ttglyph(kit.finish(p, shape, dx))
    g.recalcBounds(font['glyf'])
    font['glyf'][name] = g
    font['hmtx'][name] = (font['hmtx'][name][0] if advance is None else advance, g.xMin)


# ------------------------------------------------------------------ the arrows
def _hook(box, cy, s, h):
    """↩: the head to the left on the lower stroke, a round hook of even thickness to the right."""
    xl, _, xr, yt = box
    if abs(yt - 520) <= 3:                           # the flat top of the hook sits on the x-height
        yt = 520
    drop = (yt - s / 2) - cy                         # between the two centre lines
    ro, ri = drop / 2 + s / 2, drop / 2 - s / 2
    xc, yc = xr - ro, cy + drop / 2
    a = ARM * s
    th = math.radians(ANGLE)
    f = _Frame((xl, cy), (-1, 0))
    stub = max(34, min(84, xc - (xl + _back(h, a, th)) - 16))
    k = kit.K
    bend = [(xc - 2, cy - s / 2), (xc, cy - s / 2),
            (xc + ro * k, yc - ro, xc + ro, yc - ro * k, xc + ro, yc),
            (xc + ro, yc + ro * k, xc + ro * k, yc + ro, xc, yc + ro),
            (xc - stub, yc + ro), (xc - stub, yc + ri), (xc, yc + ri),
            (xc + ri * k, yc + ri, xc + ri, yc + ri * k, xc + ri, yc),
            (xc + ri, yc - ri * k, xc + ri * k, yc - ri, xc, yc - ri),
            (xc - 2, yc - ri)]
    shaft = kit.rect(xl - _join(a, th), cy - s / 2, xc + .5, cy + s / 2)
    return [_chevron(f, h, a, th), shaft, bend]


def _arrows(font, style):
    bold = style in ('Bold', 'BoldItalic')
    w = 1 if bold else 0
    cmap = font.getBestCmap()
    done = {}

    def put(ch, contours, centre=None):
        name = cmap[ord(ch)]
        shape = _shape(contours)
        if centre:                                    # diagonals: centred where the old one was
            pts = [p for c in shape.contours() for p in [c[0]] + [seg[-2:] for seg in c[1:]]]
            mx = (min(x for x, y in pts) + max(x for x, y in pts)) / 2
            my = (min(y for x, y in pts) + max(y for x, y in pts)) / 2
            shape = shape.mapped(lambda x, y: x + centre[0] - mx, lambda x, y: y + centre[1] - my)
        done[name] = shape

    def get(ch):
        name = cmap.get(ord(ch))
        return (name, _box(font, name)) if name else (None, None)

    h = HEAD[w]
    # level arrows; the bar of ↦ ⟼
    for ch in '←→↔⟵⟶⟷↦⟼':
        name, box = get(ch)
        if not name:
            continue
        x0, _, x1, _ = box
        runs = _v(font, name, (x0 + x1) / 2)
        cy, s = _mid(runs[0])
        if ch in '←⟵':
            put(ch, _arrow((x1, cy), (x0, cy), s, h))
        elif ch in '↔⟷':
            put(ch, _arrow((x0, cy), (x1, cy), s, PAIR_HEAD[w], PAIR_HEAD[2], both=True))
        else:
            put(ch, _arrow((x0, cy), (x1, cy), s, h, bar=h * .96 if ch in '↦⟼' else 0))
    for ch in '↑↓↕':
        name, box = get(ch)
        if not name:
            continue
        x0, y0, x1, y1 = box
        cx, s = _mid(_h(font, name, (y0 + y1) / 2)[0])
        if ch == '↑':
            put(ch, _arrow((cx, y0), (cx, y1), s, h))
        elif ch == '↓':
            put(ch, _arrow((cx, y1), (cx, y0), s, h))
        else:
            put(ch, _arrow((cx, y0), (cx, y1), s, h, both=True))      # long enough for full heads
    # diagonals at 45 degrees; one shaft weight and one size for the four
    level = cmap[0x2192]
    lx0, _, lx1, _ = _box(font, level)
    s = _v(font, level, (lx0 + lx1) / 2)[0]
    s = s[1] - s[0]
    for ch, d in (('↖', (-1, 1)), ('↗', (1, 1)), ('↘', (1, -1)), ('↙', (-1, -1))):
        name, box = get(ch)
        if not name:
            continue
        x0, y0, x1, y1 = box
        side = min(x1 - x0 + 16, font['hmtx'][name][0] - 70) - .7 * s
        tip = (d[0] * side / 2, d[1] * side / 2)
        put(ch, _arrow((-tip[0], -tip[1]), tip, s, h), centre=((x0 + x1) / 2, (y0 + y1) / 2))
    # double arrows
    for ch in '⇐⇒⇔⟸⟹⟺':
        name, box = get(ch)
        if not name:
            continue
        x0, _, x1, _ = box
        low, high = _v(font, name, (x0 + x1) / 2)[:2]
        (a, t), (b, t2) = _mid(low), _mid(high)
        cy, g, t = (a + b) / 2, (b - a) / 2, (t + t2) / 2
        tail, tip = ((x1, cy), (x0, cy)) if ch in '⇐⟸' else ((x0, cy), (x1, cy))
        head = DOUBLE_PAIR if ch in '⇔⟺' else DOUBLE_HEAD
        if ch == '⇔':                                 # two heads on the short arrow: it takes the width it can
            edge = 16 if font['post'].isFixedPitch else 20
            x0, x1 = min(x0, edge), max(x1, font['hmtx'][name][0] - edge)
            tail, tip = (x0, cy), (x1, cy)
        put(ch, _double(tail, tip, g, t, head[w], both=ch in '⇔⟺', angle=head[2]))
    for ch in '⇑⇓⇕':
        name, box = get(ch)
        if not name:
            continue
        x0, y0, x1, y1 = box
        left, right = _h(font, name, (y0 + y1) / 2)[:2]
        (a, t), (b, t2) = _mid(left), _mid(right)
        cx, g, t = (a + b) / 2, (b - a) / 2, (t + t2) / 2
        tail, tip = ((cx, y1), (cx, y0)) if ch == '⇓' else ((cx, y0), (cx, y1))
        put(ch, _double(tail, tip, g, t, DOUBLE_HEAD[w], both=ch == '⇕', angle=DOUBLE_HEAD[2]))
    # two arrows, one above the other
    for ch in '⇄⇆':
        name, box = get(ch)
        if not name:
            continue
        x0, _, x1, _ = box
        low, high = _v(font, name, (x0 + x1) / 2)[:2]
        (yb, sb), (yt, st) = _mid(low), _mid(high)
        yb, yt, s = yb - STACK_SPREAD[w], yt + STACK_SPREAD[w], (sb + st) / 2
        inset = 27
        right = lambda y: _arrow((x0 + inset, y), (x1, y), s, STACK_HEAD[w], arm=.85)
        left = lambda y: _arrow((x1 - inset, y), (x0, y), s, STACK_HEAD[w], arm=.85)
        put(ch, right(yt) + left(yb) if ch == '⇄' else left(yt) + right(yb))
    # hooks and the return arrow
    name, box = get('↩')
    if name:
        cy, s = _mid(_v(font, name, (box[0] + box[2]) / 2)[0])
        put('↩', _hook(box, cy, s, h))
    name, box = get('↪')
    if name:
        cy, s = _mid(_v(font, name, (box[0] + box[2]) / 2)[0])
        axis = (box[0] + box[2]) / 2
        put('↪', [kit.flipx(c, axis) for c in _hook(box, cy, s, h)])
    name, box = get('↵')
    if name:
        x0, _, x1, y1 = box
        cy, s = _mid(_v(font, name, (x0 + x1) / 2)[0])
        a, th = ARM * s, math.radians(ANGLE)
        corner = kit.poly((x0 - _join(a, th), cy - s / 2), (x1, cy - s / 2), (x1, y1), (x1 - s, y1),
                          (x1 - s, cy + s / 2), (x0 - _join(a, th), cy + s / 2))
        put('↵', [_chevron(_Frame((x0, cy), (-1, 0)), h, a, th), corner])

    for name, shape in done.items():                  # written last: the diagonals are measured from →
        _write(font, name, shape)
    return list(done)


# ------------------------------------------------------------------ ≪ ≫ ≮ ≯
def _much(font, style):
    """≪ ≫: two chevrons with sharp tips and the upright cut arm ends of < >."""
    cmap = font.getBestCmap()
    bold = style in ('Bold', 'BoldItalic')
    italic = style in ('Italic', 'BoldItalic')
    mono = font['post'].isFixedPitch
    h, angle, regular, heavy = MATH
    a, th = heavy if bold else regular, math.radians(angle)
    run = h / math.tan(th)
    cy, names = 290, []
    for cp, mirror in ((0x226A, False), (0x226B, True)):
        name = cmap.get(cp)
        if not name:
            continue
        adv = font['hmtx'][name][0]
        room = adv - (30 if mono else 24 if italic else 48)
        shear = (2 * h - a / math.cos(th) / 2) * kit.TAN if italic else 0
        d = min(240, room - shear - run)
        cs = []
        for x in (0, d):
            y = h - a / math.cos(th)
            cs.append(kit.poly((x, cy), (x + run, cy + h), (x + run, cy + y), (x + a / math.sin(th), cy),
                               (x + run, cy - y), (x + run, cy - h)))
        if mirror:
            cs = [kit.flipx(c, (d + run) / 2) for c in cs]
        if italic:
            cs = [kit.shear(c) for c in cs]
        xs = [pt[0] for c in cs for pt in c]
        dx = adv / 2 - (min(xs) + max(xs)) / 2
        _write(font, name, _shape([kit.move(c, dx) for c in cs]), advance=adv)
        names.append(name)
    return names


def _stroke_of_unequal(font):
    """(slope dx/dy, horizontal width) of the stroke of ≠."""
    g = font['glyf'][font.getBestCmap()[0x2260]]
    pts = [tuple(p) for p in g.getCoordinates(font['glyf'])[0]]
    lo, hi = min(y for _, y in pts), max(y for _, y in pts)
    bottom = sorted(x for x, y in pts if y <= lo + 1)
    top = sorted(x for x, y in pts if y >= hi - 1)
    width = ((bottom[-1] - bottom[0]) + (top[-1] - top[0])) / 2
    slope = ((top[0] + top[-1]) - (bottom[0] + bottom[-1])) / 2 / (hi - lo)
    return slope, width


def _not_less(font):
    cmap = font.getBestCmap()
    slope, width = _stroke_of_unequal(font)
    slope, half = .48 * slope, .74 * width / 2
    names = []
    for cp, sign in ((0x226E, '<'), (0x226F, '>')):
        name = cmap.get(cp)
        if not name:
            continue
        base = cmap[ord(sign)]
        x0, y0, x1, y1 = _box(font, base)
        off = .17 * (x1 - x0)                         # off the tip and steeper than in ≠: the opening stays white
        cx, cy = round((x0 + x1) / 2 + (off if sign == '<' else -off)), (y0 + y1) / 2
        if font['post'].isFixedPitch:                 # the stroke stays inside the cell
            out = 300 * slope + half
            cx = max(min(cx, int(font['hmtx'][name][0] - 15 - out)), math.ceil(15 + out))
        x = lambda y: cx + slope * (y - cy)
        slash = signs.Path()
        pen = signs.PathPen(slash)
        pen.moveTo((round(x(-10) - half), -10))
        pen.lineTo((round(x(590) - half), 590))
        pen.lineTo((round(x(590) + half), 590))
        pen.lineTo((round(x(-10) + half), -10))
        pen.closePath()
        signs._set(font, name, signs._union([signs._glyph_path(font, base), slash]), font['hmtx'][name][0])
        g = tidy(font['glyf'][name])
        g.recalcBounds(font['glyf'])
        font['hmtx'][name] = (font['hmtx'][name][0], g.xMin)
        names.append(name)
    return names


# ------------------------------------------------------------------ glyphs that are other glyphs
def _copy(font, name, source):
    glyf = font['glyf']
    if glyf[source].isComposite():
        outline = DecomposingRecordingPen(font.getGlyphSet())
        font.getGlyphSet()[source].draw(outline)
        tt = TTGlyphPen(None)
        outline.replay(tt)
        glyph = tt.glyph()
    else:
        glyph = copy.deepcopy(glyf[source])
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    font['hmtx'][name] = (font['hmtx'][source][0], glyph.xMin)


def _copies(font):
    cmap = font.getBestCmap()
    pairs = [(0x2126, 0x3A9), (0x2206, 0x394), (0x278, 0x3D5)]
    pairs += [(0x2160 + i, ord(c)) for i, c in ((0, 'I'), (4, 'V'), (9, 'X'), (12, 'L'), (13, 'C'), (14, 'D'), (15, 'M'))]
    pairs += [(0x2170 + i, ord(c)) for i, c in ((0, 'i'), (4, 'v'), (9, 'x'), (12, 'l'), (13, 'c'), (14, 'd'), (15, 'm'))]
    names = []
    for cp, source in pairs:
        name, src = cmap.get(cp), cmap.get(source)
        if name and src and name != src:
            _copy(font, name, src)
            names.append(name)
    return names


def _blunt(glyph):
    """A beak tip that rounding and reduction left doubled back on itself: open it by moving the handle beside it."""
    pts = glyph.coordinates
    start = 0
    for end in glyph.endPtsOfContours:
        n = end - start + 1
        for k in range(n):
            i, before, after = start + k, start + (k - 1) % n, start + (k + 1) % n
            if not glyph.flags[i] & 1:
                continue
            for off, other in ((before, after), (after, before)):
                if glyph.flags[off] & 1 or not glyph.flags[other] & 1:
                    continue
                if math.dist(pts[off], pts[i]) >= 30:
                    continue
                edge = (pts[other][0] - pts[i][0], pts[other][1] - pts[i][1])

                def opening(q):
                    h = (q[0] - pts[i][0], q[1] - pts[i][1])
                    return math.degrees(abs(math.atan2(edge[0] * h[1] - edge[1] * h[0], edge[0] * h[0] + edge[1] * h[1])))

                x, y = pts[off]
                if opening((x, y)) < 15:
                    moves = [(x + d * s, y) for d in range(1, 8) for s in (1, -1) if opening((x + d * s, y)) >= 16]
                    if moves:
                        pts[off] = moves[0]
        start = end + 1


def _phonetic(font):
    cmap, order = font.getBestCmap(), set(font.getGlyphOrder())
    names = []
    for ch, letter in zip('ɢɴʜʟʏɪᴀᴇᴋᴍᴛᴜ', 'gnhlyiaekmtu'):
        name, source = cmap.get(ord(ch)), letter + '.sc'
        if name and source in order:
            smallr._put(font, name, source)
            _blunt(font['glyf'][name])
            font['glyf'][name].recalcBounds(font['glyf'])
            if font['post'].isFixedPitch:             # keep the reduced letter clear of the cell walls
                g, advance = font['glyf'][name], font['hmtx'][name][0]
                if g.xMax - g.xMin <= advance - 30:
                    dx = max(15 - g.xMin, 0) + min(advance - 15 - g.xMax, 0)
                    if dx:
                        g.coordinates.translate((dx, 0))
                        g.recalcBounds(font['glyf'])
                        font['hmtx'][name] = (advance, g.xMin)
            names.append(name)
    return names


def _turned_alpha(font):
    """ɒ: ɑ turned half round about the middle of the x-height, the sidebearings changing sides."""
    cmap, glyf = font.getBestCmap(), font['glyf']
    name, source = cmap.get(0x252), cmap.get(0x251)
    if not (name and source):
        return []
    advance = font['hmtx'][source][0]
    height = font['OS/2'].sxHeight
    outline = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[source].draw(outline)
    tt = TTGlyphPen(None)
    from fontTools.pens.transformPen import TransformPen
    outline.replay(TransformPen(tt, (-1, 0, 0, -1, advance, height)))
    glyph = tt.glyph()
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    font['hmtx'][name] = (advance, glyph.xMin)
    return [name]


def apply(font, style, mono):
    """Replace the glyphs in place; returns their names. style: Regular, Bold, Italic, BoldItalic."""
    assert bool(font['post'].isFixedPitch) == bool(mono)
    changed = _arrows(font, style)
    changed += _much(font, style)
    changed += _not_less(font)
    changed += _copies(font)
    changed += _phonetic(font)
    changed += _turned_alpha(font)
    return changed
