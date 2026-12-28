"""The 9 and the 6 and their small forms, redrawn with a smaller bowl (owner request 2026-12-11, 90% bowl chosen from proofs).

The old 9 was the 6 turned over: a bowl 452 wide and 462 high (65% of the figure) that dwarfed the 6, 8 and 0
beside it. The new 9 is drawn as a figure of its own with the 6's construction (ball-ended tail, the same ring
weights and hairlines): bowl about 95% as wide and 90% as high, rounder, with the counter and the stem kept at
the weight of the other figures. The 6 is that 9 turned over (owner, 2026-12-11: "make the 9 and 6 match"), as it was
before the 9 was redrawn. light() is the Regular / Italic weight (stem 88-90, thin 48), bold() the Bold /
Bold Italic weight (stem 134, thin 64); num.py draws the companion faces from them and the italics shear them.

nines.json pins the outlines of U+0039, U+2079, U+2089, U+2151 (the 9, superscript, subscript, one ninth) and
U+0036, U+2076, U+2086, U+2159, U+215A (the same for the 6, one sixth, five sixths) for all eight faces (TrueType points, advances unchanged). The Regulars have no drawn figures: regular.py patches them in
before hinting, as hintit.py does the other six faces; build.py refuses --install when a face has a different 9
(check()). derive() makes the data from the drawings and the fonts they replace: the small forms are the new 9
scaled to the old small form's height, their counter thickened back to the old small form's ring weight.
Regenerate the data only on the owner's instruction (python nines.py --derive OUTDIR; then --extract OUTDIR).
"""
import json
import os
import sys
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates  # noqa: E402

import kit  # noqa: E402
from kit import drop, meet, on  # noqa: E402

DATA = os.path.join(HERE, 'nines.json')
SMALLS = {'9': (0x39, 0x2079, 0x2089, 0x2151), '6': (0x36, 0x2076, 0x2086, 0x2159, 0x215A)}
CODEPOINTS = (0x39, 0x36)              # the small forms are drawn by smallfigs.py since 2026-12-27
FACES = ['%s-%s' % (f, s) for f in ('Arboryx', 'ArboryxMono') for s in ('Regular', 'Bold', 'Italic', 'BoldItalic')]
TOLERANCE = 3
THIN_REGULAR = 58          # hairline of the Regular 9 and 6 (0, 3, 8 of the Regulars: 54-61; the italics' 45-48)
CELL = 573


# ---------------------------------------------------------------- the drawings (cell centred on x = 300)
def _counter(cx0, cx1, cy0, cy1, kx, ky):
    mx, my = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    return [(mx, cy0),
            (mx - kx * (mx - cx0), cy0, cx0, my - ky * (my - cy0), cx0, my),
            (cx0, my + ky * (cy1 - my), mx - kx * (mx - cx0), cy1, mx, cy1),
            (mx + kx * (cx1 - mx), cy1, cx1, my + ky * (cy1 - my), cx1, my),
            (cx1, my - ky * (my - cy0), mx + kx * (cx1 - mx), cy0, mx, cy0)]


def light(xl=102, R=498, yb=292, ring=90, thin=48, ball=(164, 116, 48), tail=296, k=.575):
    """Regular and Italic. The bowl is x 102..498, y 292..712 (the old one 92..510, 248..712)."""
    yt = 712
    xt = (xl + R) / 2                                  # top of the bowl
    yl = (yt + yb) / 2 - 2                             # widest point on the left
    bx, by, r = ball
    C = (R - 88, yb + 31)                              # where the stem's inner edge meets the underside of the bowl
    B = (xt - 6, yb)                                   # bottom of the bowl
    ys = yb + .28 * (yt - yb)                          # where the right side of the bowl becomes the stem
    inner = (bx + 114, 36)                             # lowest point of the tail's inner edge
    outer = [(tail, -12),
             (tail - 104, -12, bx - r, by - 76, bx - r, by),
             *drop(bx, by, r, 180, -235 / 90),
             meet(on(bx, by, r, -55), (.8, -.6), inner, (1, 0)),
             (inner[0] + 70, 36, C[0] - 8, C[1] - 150, C[0], C[1]),
             (C[0] - 34, C[1] - 20, B[0] + 44, yb, B[0], yb),
             (B[0] - k * (B[0] - xl), yb, xl, yl - k * (yl - yb), xl, yl),
             (xl, yl + k * (yt - yl), xt - .58 * (xt - xl), yt, xt, yt),
             (xt + .64 * (R - xt), yt, R, ys + .59 * (yt - ys), R, ys),
             (R, ys - .61 * (ys + 12), tail + .6 * (R - tail), -12, tail, -12)]
    return [outer, _counter(xl + ring, R - ring, yb + thin, yt - thin, .6, .63)]


def bold(xl=85, R=515, yb=294, ring=132, stem=134, thin=64, thin_b=60, k=.575):
    """Bold and Bold Italic. The bowl is x 85..515, y 294..712 (the old one 76..528, 250..712)."""
    yt = 712
    xt = (xl + R) / 2 - 2
    yl = (yt + yb) / 2 - 3
    dx = xl + 89 - 165                                 # the ball keeps its place inside the bowl's left edge
    tb = (165 + dx) + .339 * (R - (165 + dx))          # bottom of the tail
    C = (R - stem, yb + 31)
    B = (xt - 20, yb)
    ys = yb + .277 * (yt - yb)
    i0 = 278 + dx
    outer = [(tb, -12),
             (tb - 84, -12, 137 + dx, 28, 106 + dx, 88),
             (101 + dx, 97, 98 + dx, 110, 98 + dx, 122), (98 + dx, 158, 127 + dx, 186, 165 + dx, 186),
             (203 + dx, 186, 232 + dx, 158, 232 + dx, 120), (232 + dx, 99, 223 + dx, 82, 207 + dx, 70),
             (226 + dx, 55, 250 + dx, 48, i0, 48),
             (i0 + 68, 48, C[0] - 4, C[1] - 146, C[0], C[1]),
             (C[0] - 30, C[1] - 23, B[0] + 42, yb, B[0], yb),
             (B[0] - k * (B[0] - xl), yb, xl, yl - .59 * (yl - yb), xl, yl),
             (xl, yl + .58 * (yt - yl), xt - .58 * (xt - xl), yt, xt, yt),
             (xt + .64 * (R - xt), yt, R, ys + .59 * (yt - ys), R, ys),
             (R, ys - .6 * (ys + 12), tb + .59 * (R - tb), -12, tb, -12)]
    return [outer, _counter(xl + ring, R - ring, yb + thin_b, yt - thin, .61, .62)]


# ---------------------------------------------------------------- pinned outlines
def _load():
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)


def _glyph(entry):
    g = Glyph()
    g.numberOfContours = len(entry['ends'])
    g.coordinates = GlyphCoordinates([tuple(p) for p in entry['points']])
    g.endPtsOfContours = list(entry['ends'])
    g.flags = array('B', entry['flags'])
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    return g


def apply(font, face):
    """Put the pinned 9 forms into a dehinted font (cmap names, advances kept). Returns the glyph names."""
    data, cmap, names = _load()[face], font.getBestCmap(), []
    for cp in CODEPOINTS:
        name = cmap[cp]
        g = _glyph(data[str(cp)])
        font['glyf'][name] = g
        g.recalcBounds(font['glyf'])
        font['hmtx'][name] = (data[str(cp)].get('adv', font['hmtx'][name][0]), g.xMin)
        names.append(name)
    return names


def patch(path, face):
    font = TTFont(path)
    names = apply(font, face)
    font.save(path)
    print(f'9 forms of {face}: {len(names)} glyphs pinned', flush=True)


def check(font, face):
    """Largest distance of any point of the four 9 forms from the pinned drawing (None if the topology differs)."""
    data, cmap, worst = _load()[face], font.getBestCmap(), 0
    for cp in CODEPOINTS:
        coords, ends, _ = font['glyf'][cmap[cp]].getCoordinates(font['glyf'])
        want = data[str(cp)]
        if list(ends) != want['ends'] or len(coords) != len(want['points']):
            return None
        worst = max([worst] + [max(abs(a - b), abs(c - d)) for (a, c), (b, d) in zip(coords, want['points'])])
    return worst


# ---------------------------------------------------------------- deriving the data
def _contours(font, name):
    g = font['glyf'][name]
    coords, ends, flags = g.getCoordinates(font['glyf'])
    out, start = [], 0
    for e in ends:
        out.append(([tuple(map(int, p)) for p in coords[start:e + 1]], [int(f) & 1 for f in flags[start:e + 1]]))
        start = e + 1
    return out


def _box(points):
    xs, ys = [x for x, _ in points], [y for _, y in points]
    return min(xs), min(ys), max(xs), max(ys)


def _small(p, shape, old_nine, target, offset=0):
    """The new 9 (upright shape) as a small form at the place and weight of `target`, a pair of the old small
    form's (outer points, counter points). old_nine: the same pair of the old 9. Returns TrueType contours."""
    import pathops
    o9, c9 = _box(old_nine[0]), _box(old_nine[1])
    ot, ct = _box(target[0]), _box(target[1])
    s = (ot[3] - ot[1]) / (o9[3] - o9[1])
    delta = max(0, ((c9[2] - c9[0]) * s - (ct[2] - ct[0]) + (c9[3] - c9[1]) * s - (ct[3] - ct[1])) / 4)
    x0, y0, x1, y1 = shape.p.bounds
    build = {}

    def make(tx):
        small = shape.mapped(lambda x, y: x * s + tx, lambda x, y: y * s + (ot[1] - y0 * s))
        if delta > .4:
            ring = [c for c in small.contours() if _box([(c[0][0], c[0][1])] + [q[-2:] for q in c[1:]])[0] > 0 and
                    (lambda b: (b[2] - b[0]) < (x1 - x0) * s * .75)(_box([(c[0][0], c[0][1])] + [q[-2:] for q in c[1:]]))]
            thick = pathops.Path()
            for c in ring:
                thick.addPath(kit._path(c))
            thick.stroke(2 * delta, pathops.LineCap.BUTT_CAP, pathops.LineJoin.ROUND_JOIN, 4)
            extra = kit.Shape()
            extra.p = thick
            small.add(extra)
        g = kit.ttglyph(kit.finish(p, small, 0))
        return g

    g = make(0)
    box = _box([tuple(map(int, q)) for q in g.coordinates])
    tx = (ot[0] + ot[2]) / 2 - (box[0] + box[2]) / 2
    g = make(tx)
    coords, ends, flags = g.coordinates, g.endPtsOfContours, g.flags
    out, start = [], 0
    for e in ends:
        out.append(([tuple(map(int, q)) for q in coords[start:e + 1]], [int(f) & 1 for f in flags[start:e + 1]]))
        start = e + 1
    return out


def derive(face, live, out):
    """Study font `out` = the installed font `live` with the new 9 and its small forms."""
    import num
    style = face.split('-')[1]
    mono = face.startswith('ArboryxMono')
    p = kit.P({'Regular': 'R', 'Bold': 'B', 'Italic': 'I', 'BoldItalic': 'BI'}[style], mono=mono)
    if mono:
        from mono import Mono
        from lc import LC
        from uc import UC
        from punct import PUNCT
        from latin import LATIN
        fitter = Mono({**LC, **UC, **num.NUM, **PUNCT, **LATIN}).registry()
    old = TTFont(live)
    font = TTFont(live)
    cmap = old.getBestCmap()
    area = lambda c: (lambda b: (b[2] - b[0]) * (b[3] - b[1]))(_box(c[0]))
    pair = lambda cs: (cs[0][0], cs[1][0])
    for digit in '96':
        if mono:
            shape, lsb, ref, rsb = fitter[digit](p)
        else:
            shape, lsb, ref, rsb = num.NUM[digit](p)
        adv = CELL if mono else int(round(ref + lsb + rsb))
        main, *small = SMALLS[digit]
        assert adv == old['hmtx'][cmap[main]][0], (digit, adv, old['hmtx'][cmap[main]])
        font['glyf'][cmap[main]] = kit.ttglyph(kit.finish(p, shape, lsb))
        oldfig = _contours(old, cmap[main])
        for cp in small:
            cs = _contours(old, cmap[cp])
            if cp in (0x2151, 0x2159, 0x215A):                 # fractions: the denominator is on the right
                den = [c for c in cs if sum(_box(c[0])[::2]) / 2 > 380]
                rest = [c for c in cs if c not in den]
                den.sort(key=area, reverse=True)               # outer, counter (+ a stray piece in one old face)
                assert len(den) >= 2, [(_box(c[0])) for c in cs]
                font['glyf'][cmap[cp]] = _tt(rest + _small(p, shape, pair(oldfig), pair(den)))
            else:
                font['glyf'][cmap[cp]] = _tt(_small(p, shape, pair(oldfig), pair(cs)))
    for cp in CODEPOINTS:
        g = font['glyf'][cmap[cp]]
        g.recalcBounds(font['glyf'])
        font['hmtx'][cmap[cp]] = (old['hmtx'][cmap[cp]][0], g.xMin)
    font.save(out)


def _tt(contours):
    g = Glyph()
    g.numberOfContours = len(contours)
    g.coordinates = GlyphCoordinates([q for pts, _ in contours for q in pts])
    ends, n = [], 0
    for pts, _ in contours:
        n += len(pts)
        ends.append(n - 1)
    g.endPtsOfContours = ends
    g.flags = array('B', [f for _, fl in contours for f in fl])
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    return g


def extract(folder):
    out = {}
    for face in FACES:
        src = TTFont(os.path.join(folder, face + '.ttf'))
        cmap = src.getBestCmap()
        out[face] = {}
        for cp in CODEPOINTS:
            coords, ends, flags = src['glyf'][cmap[cp]].getCoordinates(src['glyf'])
            out[face][str(cp)] = {'points': [[int(x), int(y)] for x, y in coords], 'ends': list(ends),
                                  'flags': [int(f) & 1 for f in flags]}
    with open(DATA, 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))
    print('wrote', DATA, os.path.getsize(DATA), 'bytes')


if __name__ == '__main__':
    if len(sys.argv) in (3, 4) and sys.argv[1] == '--derive':
        os.makedirs(sys.argv[2], exist_ok=True)
        live = sys.argv[3] if len(sys.argv) == 4 else os.path.join(HERE, '..', '..', 'fonts', 'ttf')
        for face in FACES:
            derive(face, os.path.join(live, face + '.ttf'), os.path.join(sys.argv[2], face + '.ttf'))
            print('derived', face, flush=True)
    elif len(sys.argv) == 3 and sys.argv[1] == '--extract':
        extract(sys.argv[2])
    else:
        for path in sys.argv[1:]:
            face = os.path.splitext(os.path.basename(path))[0]
            print(face, check(TTFont(path), face))
