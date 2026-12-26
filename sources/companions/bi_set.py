"""Arboryx Bold Italic and Arboryx Mono Bold Italic: the lowercase letters a b d p q n m h u c as one set with e and o,
f j y s, and the capitals N W Z (2026-12-26).

One rule: a curve is thin (72-76) at its top and bottom, as in c e o, and widens into the stem, so that a join is neither
a needle (the old 66) nor a block (the released 110). The counters are as open as the o's. f j y: round hooks (the released f has
a step on its hook, j and y a flat sole). N W Z: the slant had made the N's diagonal too heavy (174) and the strokes of W (125-131)
and Z (108) too thin beside stems of 144; now 160, 138, 134. s: the middle stroke as heavy as a stem, and the capital S's
upright cut ends in place of thin stubs.

bi_set.json holds the agreed outlines and advances. It is the reference: `apply` puts it into a font, `check` compares.
In the build, `install` makes every letter drawn from these (accents, ligatures, African, Cyrillic) take the same rule,
`settle` puts the pinned outlines in before hinting, `finish` after capital_w.py, and build.py refuses to install a face that
fails `check`. The Mono letters are drawn for the 573 cell by the same rule (the MONO_ values; mono.py takes them as they
are, unfitted) and pinned in bi_set_mono.json. The superiors keep their own drawings.

    python sources/companions/bi_set.py draw OUT.ttf      released Bold Italic with the pinned set (unhinted, for study)
    python sources/companions/bi_set.py check [FONT]      the drawing code, and FONT if given, match the pins (Mono: by the file's name)
    python sources/companions/bi_set.py measure FONT...   width and blackness of each letter, slant removed
    python sources/companions/bi_set.py sheet OUT.png FONT...   alphabet, words and text, one block per font
    python sources/companions/bi_set.py pin CHARS [mono]  record the drawing of CHARS; only after the owner's yes
"""
import contextlib
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
from fontTools.ttLib import TTFont, newTable  # noqa: E402,F401
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates  # noqa: E402
from fontTools.ttLib.tables.ttProgram import Program  # noqa: E402
from array import array  # noqa: E402
import uc  # noqa: E402,F401  (before handkit: they import each other)
import handkit  # noqa: E402
import handuc  # noqa: E402
import kit  # noqa: E402
import lc  # noqa: E402

PINS = os.path.join(HERE, 'bi_set.json')
PINS_MONO = os.path.join(HERE, 'bi_set_mono.json')
REL = os.path.join(ROOT, 'fonts', 'ttf', 'Arboryx-BoldItalic.ttf')
SET = 'abdpqnmhucfjysNWZ'
THIN = 72                       # top and bottom of a bowl; an arch is 4 heavier
BOWL, ARCH, EM = 22, 20, 14     # counters wider than the released ones: bowls, n h u, each of the m's
UP, LOW, SPRING = 100, 372, 262  # where the counter meets the stem: bowl (as a b, two ends), arch
C_WIDTH = 434                   # the c's reference width for its advance; it is drawn 440 wide
HOOKS = {'f': 93, 'j': 126, 'y': 38}      # shift from the drawing's zero to the letter's place
W_FIT = .97                     # capital_w.py narrows the W this much after hinting: it is drawn that much wider before
S_WIDTH, S_ADVANCE, S_LEFT = 404, 24, -7    # the s's width, what its advance grows by, its shift (same optical gaps)
MONO_BOWL, MONO_ARCH = 12, 8                # the 573 cell: at the widths above neighbours crowd each other
MONO_M = 92, 90                             # stems and halves of the Mono m
MONO_C, MONO_S = 450, 424
MONO_EXT = {'f': 50.25, 'j': 28.3, 'ȷ': 28.3}                                  # reach of the hooks, as mono.py gave them
# where each drawing's zero stands in the cell
MONO_AT = {'a': 50, 'b': 63, 'd': 44, 'p': 63, 'q': 39, 'n': 75, 'h': 76, 'u': 65, 'm': 71, 'c': 66, 'f': 149, 'j': 272, 'y': 82, 's': 68, 'ȷ': 272}
LIFT, NECK = 13, 238            # j y: the ball stands this much above the hook's lowest point; the sole joins it at this angle


def _bowl(p, S, right):
    q = copy.copy(p)
    q.A = THIN
    W = right - S
    outer, inner = kit.bowl(q, S, right, yi=LOW, ye=UP)
    outer[-1] = (S + .29 * W, -12, S + .13 * W, -3, S, 13)      # curves into the stem's corner, no step
    return outer, inner


def _c(w=440, top=(.40, 390, 132), O=145.5, br=60, by=414, out=16, it=469, ib=52, tail=(100, 140, 92), foot=.40, sh=1.32):
    """The c of the four bold faces (the upright Bold's figures are in bi_soft.py). The ball is small, high and set in from
    the edge; the turns of the left side carry weight halfway between the o's and those of b and d, or the c looks thin
    beside them (owner, 2026-12-26: "Use halfway"). The cut tail is the e's. top, foot: the counter's left side."""
    (il, up, down), (tx, ty, end) = top, tail
    bx = w - br - out
    cr = kit.on(bx, by, br, 145)
    return kit.Shape([(bx + br, by), *kit.drop(bx, by, br, 0, -2.0 - 215 / 90 + 180 / 90),
                      kit.meet(cr, (-.75, .66), (w * .545, it), (-1, 0)),
                      (w * il, it, O, up, O, 258), (O, down, w * foot, ib, w * .56, ib),
                      (w * .67, ib, w - tx, ib + 23, w - tx / 2 - 2, ty), (w, end),
                      (w * .895, 25.5, w * .7425, -12, w * .52, -12), (w * .1975, -12, 0, 100, 0, 258),
                      (0, 413, w * .185, 532, w * .51, 532),
                      (w * .76, 532, bx + br, by + br * sh, bx + br, by)])


def _sole(x, bx, by, br):
    """The underside of a hook: from its lowest point (x, -236) round into the ball, and round the ball to its neck."""
    a = math.radians(270 - NECK)
    return [kit.meet((x, -236), (-1, 0), kit.on(bx, by, br, NECK), (-math.cos(a), math.sin(a))),
            *kit.drop(bx, by, br, NECK, -(NECK - 25) / 90)]


def _f(p):
    """The released f; the outside of its hook is one arch down into the ball."""
    hr, by, shape = 328 + p.ext * .7, 674, lc.Shape

    def arched(*contours):
        c = list(contours)
        hook = list(c[1])
        assert hook[2][5] == 762 and len(hook[3]) == 6
        hook[2:4] = [(0, 690, hr * .21, 762, hr * .60, 762), (hr * .80, 762, hr, 742, hr, by)]
        c[1] = hook
        return shape(*c)
    lc.Shape = arched
    try:
        return lc.f(p)[0]
    finally:
        lc.Shape = shape


def _j(p, dot=True):
    S, br, e = p.S, p.ball, p.ext
    bx, by, low = -110 - br * .45 - e, -236 + br + LIFT, S - 176 - e * .55
    s = kit.Shape([(S, 440), (S, -34), (S, -146, S - 76 - e * .15, -236, low, -236), *_sole(low, bx, by, br),
                   *lc._hook_inner(p, kit.on(bx, by, br, 25), (0, -80), (0, 1)), (0, 440)], kit.flag(p, 0, S, 532, reach=50))
    if dot:
        s.add(lc._dot(p, S / 2))
    return s


def _y(p):
    """lc.y with a wider, round hook."""
    W, flat, yb = 464, 60, -128
    hl, hr = lc._hw(p)
    mx = W * .53
    slope = (W - (mx + flat / 2)) / 530
    ax = W - slope * (520 - yb)
    inner = ax - hr - 18
    s = kit.Shape(lc._vee(W, hl, hr, flat, mx=mx), kit.poly((W - hr, 520), (W, 520), (ax, yb), (inner, yb)))
    br = p.ball * .92
    bx, by = ax - 196, -236 + br + LIFT
    s.add([(ax, yb), (ax - 34, -200, ax - 76, -236, ax - 136, -236), *_sole(ax - 136, bx, by, br),
           *lc._hook_inner(p, kit.on(bx, by, br, 25), (inner, yb), (slope, 1))])
    lc._tops(p, s, lc._varms(W, hl, hr, flat, mx=mx))
    return s


def _s(W=S_WIDTH, a=126, b=132, upper=337, lower=195, cut=88, foot=46, it=478, ib=42):
    """The s: middle stroke `upper` to `lower`, each arm ending in an upright cut as the capital S (handuc._S)."""
    return kit.Shape([(W - 16, 398), (W - 16 - foot, 398), (W - 26 - foot, 446, W * .71, it, W * .52, it),
                      (W * .37, it, a + 6, 444, a + 6, 396), (a + 6, 362, W * .35, upper + 20, W * .51, upper),
                      (W * .74, upper - 32, W, 250, W, 146), (W, 46, W * .785, -12, W * .50, -12),
                      (W * .30, -12, W * .14, 2, 0, 126 - cut), (0, 126), (foot, 126),
                      (foot + 12, 76, W * .29, ib, W * .48, ib), (W * .64, ib, W - b, 78, W - b, 130),
                      (W - b, 166, W * .62, lower - 28, W * .45, lower), (W * .18, lower + 44, 6, 292, 6, 384),
                      (6, 472, W * .23, 532, W * .51, 532), (W * .70, 532, W * .86, 520, W - 16, 398 + cut)])


def _m_mono(p):
    """The Mono m: three lighter stems, the joins of the set, the shoulders lc.m gives a narrow m."""
    from mono import Mono
    s, cm = MONO_M
    q = Mono.compensated(p, 1.0, s / p.S)
    q.hx = q.rx = 1.0
    q.fr, q.reach, q.cm = p.fr, p.reach - 8, cm
    with rule(q) as q:
        return PLAIN['m'](q)


def _capital(ch, p):
    """handkit's N, W or Z with the diagonals corrected for the slant; the W at its released width."""
    p = copy.copy(p)
    v, w, z = p.v, handuc._W, handuc._Z
    if p.mono:
        now, h1, h4, heavy, thin, zed = {(118, 182, 114, 174): 157}, 1.10, 1.06, 1.10, 1.12, 1.155
    else:
        now = {(118, 192, 126, 186): 170, (982, 1084, 950, 1050): 1014}                  # N's diagonal, W's width
        h1, h4, heavy, thin, zed = 1.065, 1.03, 1.02, 1.07, 1.20
    p.v = lambda *t: now.get(t) or v(*t)
    handuc._W = lambda b1, b2, s1, s4, a1, a4, mx, he, th, *a: w(
        b1, b2, s1, s4, a1 * h1, a4 * h4, mx, he * heavy, th * thin, *a)
    handuc._Z = lambda l, lt, rt, r, yd, yb, width, *a: z(l, lt, rt, r, yd, yb, width * zed, *a)
    try:
        return getattr(handkit, '_' + ch)(p)
    finally:
        handuc._W, handuc._Z = w, z


def _tidy(g):
    """Drop points on a straight edge and give each curve a point at its extreme. The shape does not change."""
    pts, on, ends, start = [], [], [], 0
    for end in g.endPtsOfContours:
        c = [(tuple(g.coordinates[i]), g.flags[i] & 1) for i in range(start, end + 1)]
        start = end + 1
        full = []
        for i, (q, f) in enumerate(c):                       # implied on-curve points made explicit
            if not f and not c[i - 1][1]:
                full.append((((c[i - 1][0][0] + q[0]) / 2, (c[i - 1][0][1] + q[1]) / 2), 1))
            full.append((q, f))
        out = []
        for i, (q, f) in enumerate(full):
            a, b = full[i - 1][0], full[(i + 1) % len(full)][0]
            t = None
            if not f:
                for k in (0, 1):
                    den = a[k] - 2 * q[k] + b[k]
                    u = (a[k] - q[k]) / den if den else 0
                    if 0 < u < 1 and max(a[k], b[k]) + 1 < (1 - u) ** 2 * a[k] + 2 * u * (1 - u) * q[k] + u * u * b[k] \
                            or 0 < u < 1 and min(a[k], b[k]) - 1 > (1 - u) ** 2 * a[k] + 2 * u * (1 - u) * q[k] + u * u * b[k]:
                        t = u
            if t is None:
                out.append((q, f))
                continue
            m = [tuple(v[k] + (w[k] - v[k]) * t for k in (0, 1)) for v, w in ((a, q), (q, b))]
            out += [(m[0], 0), (tuple(m[0][k] + (m[1][k] - m[0][k]) * t for k in (0, 1)), 1), (m[1], 0)]
        i = 0
        while i < len(out):
            (x0, y0), f0 = out[i - 1]
            (x1, y1), f1 = out[i]
            (x2, y2), f2 = out[(i + 1) % len(out)]
            L = math.hypot(x2 - x0, y2 - y0)
            if f0 and f1 and f2 and L and abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / L < .6:
                del out[i]
            else:
                i += 1
        pts += [(round(x), round(y)) for (x, y), _ in out]
        on += [f for _, f in out]
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), array('B', on), ends
    return g


def ours(p):
    return p.style == 'BI' and not p.mono


@contextlib.contextmanager
def rule(p):
    """The face's measures and joins as the set has them, for a drawing made of bowls and arches."""
    if getattr(p, 'ruled', False):
        yield p
        return
    q, v, arch = copy.copy(p), p.v, kit.arch
    q.ruled = True
    q.co += MONO_BOWL if p.mono else BOWL
    q.cn += MONO_ARCH if p.mono else ARCH
    q.v = lambda *t: v(*t) + (EM if t in ((226, 150, 192, 146), (176, 150, 166, 142)) else 0)      # counters of m, sha

    def ruled_arch(*a, **k):
        return arch(*a, **{**k, 'thin': THIN + 4, 'yi': k['yi'] if p.cm else SPRING})      # p.cm: a narrow Mono m
    keep = [(lc, '_join_bowl', _bowl), (lc, '_light', _bowl), (lc, 'arch', ruled_arch)]
    if 'cyrillic' in sys.modules:
        keep += [(sys.modules['cyrillic'], 'bowl', _bowl), (sys.modules['cyrillic'], 'arch', ruled_arch)]
    old = [(m, n, getattr(m, n)) for m, n, _ in keep]
    for m, n, fn in keep:
        setattr(m, n, fn)
    try:
        yield q
    finally:
        for m, n, fn in old:
            setattr(m, n, fn)


PLAIN = dict(lc.LC)                 # the released drawings, whatever install() does to the registries
RULED = 'abdpqnmhu' + 'þæŋ' + 'шщфћђ'             # drawn from bowls and arches: the drawing itself under rule()
RULED_LOCAL = ('uni0434.loclSRB', 'uni0434.loclBGR')     # the cursive de


def _redrawn(ch, fn):
    """fn for every other face; in the proportional Bold Italic the letter of the set. .old is fn."""
    def new(p):
        if p.style != 'BI':
            return fn(p)
        if p.mono and ch in MONO_AT:
            return _mono(ch, p)
        if ch in RULED or ch in RULED_LOCAL:
            with rule(p) as q:
                return fn(q)
        shape, lsb, ref, rsb = fn(p)
        if ch == 'c':
            return _c(), lsb, C_WIDTH, rsb
        if ch == 's':
            return _s(), lsb, S_WIDTH, rsb
        if ch == 'W' and not p.mono:
            shape, lsb, ref, rsb = _capital(ch, p)
            return shape.mapped(lambda x, y: x / W_FIT, lambda x, y: y), lsb, ref / W_FIT, rsb
        if ch in 'NWZ':
            return _capital(ch, p)
        return {'f': _f, 'j': _j, 'ȷ': lambda q: _j(q, dot=False), 'y': _y}[ch](p), lsb, ref, rsb
    new.old = fn
    return new


def _mono(ch, p):
    """A Mono letter in its own width: (shape, -, reference width, -)."""
    if ch == 'm':
        return _m_mono(p)
    if ch in 'abdpqnhu':
        q = copy.copy(p)
        q.mono = False                       # without lc.p_'s own Mono bowl
        q.co, q.cn = q.co + MONO_BOWL - BOWL, q.cn + MONO_ARCH - ARCH
        with rule(q) as q:
            return PLAIN[ch](q)
    if ch == 'c':
        return _c(MONO_C, (.385, 378, 140)), 0, MONO_C, 0
    if ch == 's':
        return _s(MONO_S), 0, MONO_S, 0
    q = copy.copy(p)
    q.ext = MONO_EXT.get(ch, 0)
    ref = PLAIN[ch](q)[2]
    return {'f': _f, 'j': _j, 'ȷ': lambda q: _j(q, dot=False), 'y': _y}[ch](q), 0, ref, 0


def in_cell(p, ch):
    """For mono.Mono.fit: a letter of the set as it stands in the cell, or None."""
    if p.style != 'BI' or ch not in MONO_AT:
        return None
    shape, _, ref, _ = _mono(ch, p)
    return shape, MONO_AT[ch], ref, 573 - ref - MONO_AT[ch]


def install(*registries):
    """Wrap the drawings of the set, and those made of the same bowls and arches, in glyph registries (LC, UC, LATIN, CYR,
    LOCL)."""
    for table in registries:
        for ch in list(table):
            if ch in RULED or ch in RULED_LOCAL or ch in 'cfjȷysNWZ':
                now = table[ch]
                if isinstance(now, tuple):                      # cyrillic.LOCL: (letter, drawing)
                    if not hasattr(now[1], 'old'):
                        table[ch] = now[0], _redrawn(ch, now[1])
                elif not hasattr(now, 'old'):
                    table[ch] = _redrawn(ch, now)


def _draw(ch, new):
    """(glyph with its left side at the drawing's zero, reference right edge)."""
    p = kit.P('BI')
    if new and ch == 'c':
        shape, right = _c(), C_WIDTH
        return kit.ttglyph(kit.finish(p, shape, 0)), right
    with rule(p) if new else contextlib.nullcontext(p) as q:
        r = PLAIN[ch](q)
    return kit.ttglyph(kit.finish(p, r[0], 0)), r[2]


def _clean(g):
    """No points on a straight edge, a point at each extreme (repair.py's own step, which leaves no kink)."""
    import repair
    g = repair.polish_glyph(g, None) or g
    pts, on, ends, start = [], [], [], 0
    for end in g.endPtsOfContours:
        c = [(tuple(g.coordinates[i]), g.flags[i] & 1) for i in range(start, end + 1)]
        start, i = end + 1, 0
        while i < len(c):
            (x0, y0), f0 = c[i - 1]
            (x1, y1), f1 = c[i]
            (x2, y2), f2 = c[(i + 1) % len(c)]
            L = math.hypot(x2 - x0, y2 - y0)
            if f0 and f1 and f2 and L and abs((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / L < .6:
                del c[i]
            else:
                i += 1
        pts += [q for q, _ in c]
        on += [f for _, f in c]
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), array('B', on), ends
    return g


def _drawn_mono(ch):
    """The letter in the Mono cell: what bi_set_mono.json records."""
    p = kit.P('BI', mono=True)
    if ch in MONO_AT:
        shape, off = _mono(ch, p)[0], MONO_AT[ch]
    else:                                    # N W Z: fitted to the cell as released
        from mono import Mono
        import uc
        shape, off, _, _ = Mono({**PLAIN, **uc.UC, ch: lambda q: _capital(ch, q)}).fit(p, ch)
        off -= 14                            # assemble.offset
    return _record(_clean(kit.ttglyph(kit.finish(p, shape, off))), 573, [573, 0])


def drawn(ch, mono=False):
    """The letter placed as in release 3.104 (same left side, same right sidebearing): what bi_set.json records."""
    if mono:
        return _drawn_mono(ch)
    f = TTFont(REL)
    glyf = f['glyf']
    adv, lsb = f['hmtx'][f.getBestCmap()[ord(ch)]]
    if ch in pins():                         # placement recorded once, so a later release does not move it
        adv, lsb = pins()[ch]['from']
    if ch in HOOKS:                          # released width and place, a new hook
        g = kit.ttglyph(kit.finish(kit.P('BI'), {'f': _f, 'j': _j, 'y': _y}[ch](kit.P('BI')), 0))
        g.coordinates.translate((HOOKS[ch], 0))
        return _record(_tidy(g), adv, [adv, lsb])
    if ch == 's':                            # its own sidebearings: the optical gaps of the released s
        g = _clean(kit.ttglyph(kit.finish(kit.P('BI'), _s(), 0)))
        g.recalcBounds(glyf)
        g.coordinates.translate((lsb + S_LEFT - g.xMin, 0))
        g.coordinates.toInt()
        return _record(g, adv + S_ADVANCE, [adv, lsb])
    if ch in 'NWZ':                          # released left side and advance
        g = kit.ttglyph(kit.finish(kit.P('BI'), _capital(ch, kit.P('BI'))[0], 0))
        g.recalcBounds(glyf)
        g.coordinates.translate((lsb - g.xMin, 0))
        g.coordinates.toInt()
        return _record(g, adv, [adv, lsb])
    old, r0 = _draw(ch, False)
    g, r1 = _draw(ch, True)
    old.recalcBounds(glyf)
    g.coordinates.translate((lsb - old.xMin, 0))
    g.coordinates.toInt()
    return _record(g, adv + round(r1 - r0), [adv, lsb])


def _record(g, advance, placed):
    return {'advance': advance, 'from': placed, 'points': [list(map(int, c)) for c in g.coordinates],
            'on': [int(b) & 1 for b in g.flags], 'ends': list(g.endPtsOfContours)}


def pins(mono=False):
    path = PINS_MONO if mono else PINS
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}


def _outline(d, dx=0, kx=1.0):
    g = Glyph()
    g.numberOfContours = len(d['ends'])
    g.coordinates = GlyphCoordinates([(round(x * kx) + dx, y) for x, y in d['points']])
    g.flags = array('B', d['on'])
    g.endPtsOfContours = list(d['ends'])
    g.program = Program()
    g.program.fromBytecode(b'')
    return g


def settle(font, mono=False):
    """Before hinting: the exact pinned outline in place of each letter of the set and of every glyph with the same drawing
    (Cyrillic and Greek twins), where the letter stands now. The spacing comes from rhythm.json."""
    glyf, cmap, count = font['glyf'], font.getBestCmap(), 0

    def shape(name):
        g = glyf[name]
        g.recalcBounds(glyf)
        return tuple((x - g.xMin, y) for x, y in g.coordinates) if g.numberOfContours > 0 else None
    shapes = {n: shape(n) for n in font.getGlyphOrder()}
    for ch, d in pins(mono).items():
        name = cmap[ord(ch)]
        kx = 1 / W_FIT if ch == 'W' and not mono else 1.0
        off = min(round(x * kx) for x, _ in d['points'])
        for twin in [n for n, s in shapes.items() if s == shapes[name]]:
            at = glyf[twin].xMin - off
            glyf[twin] = _outline(d, 0 if mono and abs(at) <= 2 else at, kx)
            glyf[twin].recalcBounds(glyf)
            font['hmtx'][twin] = (font['hmtx'][twin][0], glyf[twin].xMin)
            count += 1
    return count


def finish(font):
    """After capital_w.py: the W's points exactly as pinned (rounding in the narrowing moves some by a unit)."""
    glyf, d = font['glyf'], pins()['W']
    g = glyf[font.getBestCmap()[ord('W')]]
    dx = g.xMin - min(x for x, _ in d['points'])
    assert len(g.coordinates) == len(d['points']) and all(
        abs(x - a - dx) <= 3 and y == b for (x, y), (a, b) in zip(g.coordinates, d['points'])), 'W is not the pinned W'
    g.coordinates = GlyphCoordinates([(a + dx, b) for a, b in d['points']])
    g.recalcBounds(glyf)


def apply(font):
    """Put the pinned letters into a Bold Italic (they lose their hinting)."""
    glyf, cmap = font['glyf'], font.getBestCmap()
    for ch, d in pins().items():
        g = _outline(d)
        g.recalcBounds(glyf)
        glyf[cmap[ord(ch)]] = g
        font['hmtx'][cmap[ord(ch)]] = (d['advance'], g.xMin)


def check(font=None, mono=False):
    """Differences from the pins: of the drawing code, and of a font."""
    bad = []
    for ch, d in pins(mono).items():
        n = drawn(ch, mono)
        if any(n[k] != d[k] for k in ('advance', 'points', 'on', 'ends')):
            bad.append(f'{ch}: the drawing code no longer gives the pinned letter')
        if font is not None:
            name = font.getBestCmap()[ord(ch)]
            g = font['glyf'][name]
            if ([list(c) for c in g.coordinates], [b & 1 for b in g.flags], list(g.endPtsOfContours),
                    font['hmtx'][name][0]) != (d['points'], d['on'], d['ends'], d['advance']):
                bad.append(f'{ch}: the font differs from the pinned letter')
    return bad


def study(out):
    f = TTFont(REL)
    for t in ('fpgm', 'prep', 'cvt '):
        if t in f:
            del f[t]
    for n in f.getGlyphOrder():
        if hasattr(f['glyf'][n], 'program'):
            f['glyf'][n].program.fromBytecode(b'')
    apply(f)
    f.save(out)


def measure(path, chars='abdpqnmhuceo'):
    """{letter: (ink width, black share of the x-height box)}, slant removed."""
    from PIL import Image, ImageDraw, ImageFont
    font, out = ImageFont.truetype(path, 1000), {}
    slant = -TTFont(path)['post'].italicAngle
    k = .17633 if slant else 0
    for ch in chars:
        im = Image.new('L', (1900, 1500), 0)
        ImageDraw.Draw(im).text((500, 1000), ch, font=font, fill=255, anchor='ls')
        im = im.transform(im.size, Image.AFFINE, (1, -k, 1000 * k, 0, 1, 0)).crop((0, 480, 1900, 1012)).point(
            lambda v: 255 if v > 127 else 0)
        l, _, r, _ = im.getbbox()
        out[ch] = r - l, im.histogram()[255] / ((r - l) * 532)
    return out


def sheet(out, paths):
    from PIL import Image, ImageDraw, ImageFont
    H = 960
    im = Image.new('L', (2500, H * len(paths)), 255)
    d = ImageDraw.Draw(im)
    label = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'ttf', 'Arboryx-Regular.ttf'), 30)
    for i, path in enumerate(paths):
        d.text((50, i * H + 8), os.path.basename(path), font=label, fill=90)
        for y, text, size in ((290, 'abdpqnmhuceofjy', 270), (510, 'canoe Zebra Wine News', 200),
                              (660, 'abcdefghijklmnopqrstuvwxyz', 150), (775, 'Hamburgefontsiv banana aqueduct', 110),
                              (850, 'We are watching a fast-moving jazz musician make a canoe again', 62),
                              (905, 'The quick brown fox jumped over a pale boundary of hidden marble', 36)):
            d.text((50, i * H + y), text, font=ImageFont.truetype(path, size), fill=0, anchor='ls')
        d.line((0, i * H + H - 2, 2500, i * H + H - 2), fill=170)
    im.save(out)


if __name__ == '__main__':
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ''), sys.argv[2:]
    if cmd == 'draw' and len(args) == 1:
        if os.path.abspath(args[0]).startswith(os.path.join(ROOT, 'fonts')):
            sys.exit('refused: fonts/ holds the released fonts')
        study(args[0])
    elif cmd == 'check':
        kinds = ['Mono' in os.path.basename(args[0])] if args else [False, True]
        bad = [b for k in kinds for b in check(TTFont(args[0]) if args else None, k)]
        print('\n'.join(bad) or ', '.join(f'{len(pins(k))} {"Mono " if k else ""}letters match: {"".join(pins(k))}' for k in kinds))
        sys.exit(bool(bad))
    elif cmd == 'measure' and args:
        for path in args:
            print(os.path.basename(path), '  '.join(f'{c} {w} {b:.0%}' for c, (w, b) in measure(path).items()))
    elif cmd == 'sheet' and len(args) > 1:
        sheet(args[0], args[1:])
    elif cmd == 'pin' and args and set(args[0]) <= set(SET):
        mono = args[1:] == ['mono']
        now = pins(mono)
        now.update({ch: drawn(ch, mono) for ch in args[0]})
        with open(PINS_MONO if mono else PINS, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write('{\n' + ',\n'.join(f' {json.dumps(c)}: {json.dumps(now[c])}' for c in SET if c in now) + '\n}\n')
        print('pinned', args[0])
    else:
        sys.exit(__doc__)
