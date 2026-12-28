"""The numero sign, the end-of-proof square of the italics and the trademark sign of Arboryx Regular (2026-12-27).

They came from the base fonts and matched nothing: the N of the numero was half or one and a half times as heavy as the
font's own N and ran into its o in the Mono, the square leaned while the other solid shapes stand upright, the trademark
was half as heavy as in the other faces. The numero is now the face's own N, narrowed, with its stems brought back, and its
own ordinal o over a bar. redraw(font, mono, style) works on a draft before it is fitted and hinted; returns the names."""
import copy

import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.misc.transform import Transform
from fontTools.ttLib.tables import ttProgram
import pathops
from pathops import Path, PathPen, PathOp

CAP = 700
TM_WEIGHT = 1.3


class _Flat(BasePen):
    def __init__(self, steps=12):
        super().__init__(None)
        self.polys, self.cur, self.steps = [], None, steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for t in np.linspace(0, 1, self.steps + 1)[1:]:
            m = 1 - t
            self.cur.append((m**3*p0[0] + 3*m*m*t*p1[0] + 3*m*t*t*p2[0] + t**3*p3[0],
                             m**3*p0[1] + 3*m*m*t*p1[1] + 3*m*t*t*p2[1] + t**3*p3[1]))

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for t in np.linspace(0, 1, self.steps + 1)[1:]:
            m = 1 - t
            self.cur.append((m*m*p0[0] + 2*m*t*p1[0] + t*t*p2[0],
                             m*m*p0[1] + 2*m*t*p1[1] + t*t*p2[1]))

    def _closePath(self):
        if self.cur and len(self.cur) > 2:
            self.polys.append(self.cur)
        self.cur = None

    _endPath = _closePath


def _polys(path):
    f = _Flat()
    path.draw(f)
    return f.polys


def _runs(path, y):
    xs = []
    for poly in _polys(path):
        n = len(poly)
        for i in range(n):
            (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def _bounds(path):
    a = np.array([p for poly in _polys(path) for p in poly])
    return float(a[:, 0].min()), float(a[:, 1].min()), float(a[:, 0].max()), float(a[:, 1].max())


def _glyph_path(font, name):
    p = Path()
    font.getGlyphSet()[name].draw(PathPen(p))
    return p


def _affine(path, xx=1.0, yy=1.0, dx=0.0, dy=0.0):
    p = Path()
    path.draw(TransformPen(PathPen(p), Transform(xx, 0, 0, yy, dx, dy)))
    return p


def _union(paths):
    acc = Path(paths[0])
    for q in paths[1:]:
        acc = pathops.op(acc, q, PathOp.UNION)
    return acc


def _rect(x0, y0, x1, y1):
    p = Path()
    pen = PathPen(p)
    pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
    return p


def _signed_area(poly):
    a = np.array(poly)
    x, y = a[:, 0], a[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def _inside(poly, x, y):
    a = np.array(poly)
    inside = False
    for i in range(len(a)):
        x0, y0 = a[i]
        x1, y1 = a[(i + 1) % len(a)]
        if (y0 > y) != (y1 > y) and x0 + (y - y0) * (x1 - x0) / (y1 - y0) > x:
            inside = not inside
    return inside


def _contours(path):
    rec = RecordingPen()
    path.draw(rec)
    out, cur = [], None
    for verb, pts in rec.value:
        if verb == 'moveTo':
            cur = [(verb, pts)]
        elif verb in ('lineTo', 'qCurveTo', 'curveTo') and cur is not None:
            cur.append((verb, pts))
        elif verb in ('closePath', 'endPath'):
            if cur and len(cur) > 1:
                out.append(cur)
            cur = None
    return out


def _replay(c, pen):
    for verb, pts in c:
        getattr(pen, verb)(*pts)
    pen.closePath()


def _to_glyph(path, quad_err=0.5):
    """Path -> TrueType glyph, quadratic, outer contours clockwise (y up), holes counter-clockwise."""
    conts = _contours(path)
    polys = []
    for c in conts:
        f = _Flat(); _replay(c, f); polys.append(f.polys[0])
    tt = TTGlyphPen(None)
    for i, c in enumerate(conts):
        cx, cy = polys[i][0]          # a vertex of the contour (its centroid can lie in a counter)
        depth = sum(1 for j, q in enumerate(polys) if j != i and _inside(q, cx, cy))
        want_cw = depth % 2 == 0
        is_cw = _signed_area(polys[i]) < 0
        cu = Cu2QuPen(tt, quad_err, reverse_direction=False)
        _replay(c, cu if want_cw == is_cw else ReverseContourPen(cu))
    return tt.glyph()


def _set(font, name, path, advance):
    """Write a path into a glyph slot, set its advance and drop its hint program."""
    g = _to_glyph(path)
    font['glyf'][name] = g
    g.recalcBounds(font['glyf'])
    font['hmtx'][name] = (advance, g.xMin if g.numberOfContours else 0)
    if hasattr(g, 'program'):
        prog = ttProgram.Program()
        prog.fromBytecode(b'')
        g.program = prog


def _stem(path, rel=0.5):
    """Width of the leftmost vertical ink run at mid-height of the glyph (its vertical stem)."""
    b = _bounds(path)
    y = b[1] + (b[3] - b[1]) * rel
    runs = _runs(path, y)
    return runs[0][1] - runs[0][0]


def _numero(font, name, mono):
    N = _glyph_path(font, 'N')
    ordm = _glyph_path(font, 'ordmasculine')
    nb = _bounds(N)
    W = nb[2] - nb[0]
    S = _stem(N, 0.5)                     # vertical stem of the N (its thin, straight stroke)
    if mono:
        ratio, stem_target, adv = 0.62, 0.85, 573
    else:
        ratio, stem_target, adv = 0.80, 0.86, None
    # horizontal scale s and a horizontal widening d: ink width -> ratio*W, stem -> stem_target*S
    two_d = (stem_target - ratio) * S / (1 - S / W)
    d = two_d / 2
    s = (ratio * W - two_d) / W
    # 1) scale the N in x, 2) widen it horizontally by d (union of three shifted copies)
    n1 = _affine(N, xx=s, dx=-nb[0] * s)                       # ink left edge at 0
    n2 = _union([_affine(n1, dx=-d), n1, _affine(n1, dx=d)])
    nb2 = _bounds(n2)
    n2 = _affine(n2, dx=-nb2[0])                               # ink left edge at 0 again
    nW = nb2[2] - nb2[0]
    # 3) the o: the font's own ordinal, raised so its top stands on the cap height, with a bar under it
    ob = _bounds(ordm)
    if mono:
        o_w_target = 558 - 15 - nW - 25
        o = _affine(ordm, xx=o_w_target / (ob[2] - ob[0]), dx=-ob[0] * o_w_target / (ob[2] - ob[0]))
    else:
        o = _affine(ordm, dx=-ob[0])
    o_b = _bounds(o)
    o = _affine(o, dy=CAP - o_b[3])                            # top of the o on the cap height
    o_b = _bounds(o)
    stem_bar = S if not mono else S
    t = 0.5 * stem_bar                                          # bar thickness: half the stem
    gap = 28
    bar_top = o_b[1] - gap
    bar = _rect(o_b[0], bar_top - t, o_b[2], bar_top)
    o_all = _union([o, bar])
    if mono:
        left = 15
        n_shift = left - 0
        n3 = _affine(n2, dx=n_shift)
        o_shift = (n3_right := _bounds(n3)[2]) + 25 - _bounds(o_all)[0]
        o_all = _affine(o_all, dx=o_shift)
        ink = _union([n3, o_all])
        _set(font, name, ink, adv)
    else:
        lsb = 40
        n3 = _affine(n2, dx=lsb)
        gap_r = 30
        o_all = _affine(o_all, dx=(_bounds(n3)[2] + gap_r) - _bounds(o_all)[0])
        ink = _union([n3, o_all])
        rsb = 23
        adv_p = int(round(_bounds(ink)[2] + rsb))
        _set(font, name, ink, adv_p)


def _upright_square(font, mono, name):
    """Italic black square small: the upright rectangle of the same weight (same width, height, advance)."""
    if mono:
        box, adv = (137, 0, 437, 360), 573
    else:
        box, adv = (130, 0, 430, 360), 560
    _set(font, name, _rect(*box), adv)


def _trademark():
    """Arboryx Regular: the T and M of the drawings at .46, a little heavier, as latin.trademark makes the other faces'."""
    import kit
    import latin
    p = kit.P('R')
    keep = latin.heavier
    latin.heavier = lambda q, k: keep(q, TM_WEIGHT)
    try:
        shape, lsb, ref, rsb = latin.trademark(p, '™')
    finally:
        latin.heavier = keep
    return kit.ttglyph(kit.finish(p, shape, lsb)), int(round(lsb + ref + rsb))


# ∬ and ∭ (2026-12-27): the base fonts' were the single integral squeezed; their stems kinked and wavered and the balls of
# the ∭ shrank to dots. One sign drawn once: a straight leaning stem, the same hook and ball at both ends, set two or
# three times. style -> count -> (stem, ball radius, white between ball and stem, lean of the axis in units per 1000)
SIGNS = {'Regular': {2: (60, 26, 15, 56), 3: (45, 21, 12, 40)}, 'Bold': {2: (78, 33, 12, 44), 3: (58, 26, 10, 34)},
         'Italic': {2: (57, 25, 15, 34), 3: (43, 20, 12, 24)}, 'BoldItalic': {2: (75, 32, 12, 20), 3: (56, 25, 10, 14)}}


def _sign(w, r, gap, lean, H):
    """One integral sign about (0, 0), H high on each side: the upper half, and the same turned round."""
    s = lean / 1000
    t = .70 * w                                              # the stroke over the top of the hook
    a = 3.4 * r + t                                          # how far below the top the stem begins to turn
    y1, y2 = H - a, H - a * .92
    L = lambda y: s * y - w / 2
    R = lambda y: s * y + w / 2
    by = H - t - 1.15 * r
    bx = R(by) + gap + r
    tx = R(H) + (bx + r - R(H)) * .34
    ix = R(by) + gap * .62 + .12 * r                         # the top of the white between stem and ball
    iy = H - t
    q = .552
    half = [('L', (L(y1), y1)),
            ('C', (L(y1) + s * a * .6, y1 + a * .60), (tx - .62 * (tx - L(H)), H), (tx, H)),
            ('C', (tx + .60 * (bx + r - tx), H), (bx + r, by + .62 * (H - by)), (bx + r, by)),
            ('C', (bx + r, by - q * r), (bx + q * r, by - r), (bx, by - r)),
            ('C', (bx - q * r, by - r), (bx - r, by - q * r), (bx - r, by)),
            ('C', (bx - r, by + .60 * (iy - by)), (ix + .55 * (bx - r - ix), iy), (ix, iy)),
            ('C', (ix - .60 * (ix - R(y2)), iy), (R(y2) + s * a * .5, y2 + .50 * (iy - y2)), (R(y2), y2))]
    turned = [(op,) + tuple((-x, -y) for x, y in pts) for op, *pts in half]
    return half + turned


def _integrals(font, mono, style):
    """∬ and ∭ in place of the base font's, in the height, lean and width of the cell of the old ones."""
    import kit
    cmap, italic, names = font.getBestCmap(), 'Italic' in style, []
    for cp, n in ((0x222C, 2), (0x222D, 3)):
        name = cmap[cp]
        w, r, gap, lean = SIGNS[style][n]
        old = font['glyf'][name]
        H, cy = (old.yMax - old.yMin) / 2, (old.yMax + old.yMin) / 2
        one = _sign(w, r, gap, lean, H)
        xs = [x for op, *pts in one for x, y in pts]
        wide = max(xs) - min(xs)
        adv = font['hmtx'][name][0]
        ink = (adv - 2 * (34 if n == 2 else 24)) if not italic else adv - 2 * (60 if n == 2 else 40)
        pitch = min((ink - wide) / (n - 1), wide + (64 if n == 2 else 40))
        cs = []
        for i in range(n):
            dx = adv / 2 + (i - (n - 1) / 2) * pitch
            c = [(one[-1][-1][0], one[-1][-1][1])] + [tuple(v for pt in pts for v in pt) for op, *pts in one]
            c = [tuple(v + (dx + (seg[j + 1] * kit.TAN if italic else 0) if j % 2 == 0 else cy) for j, v in enumerate(seg)) for seg in c]
            cs.append(kit.add_extrema(c))
        glyph = kit.ttglyph(cs)
        glyph.recalcBounds(font['glyf'])
        font['glyf'][name] = glyph
        font['hmtx'][name] = (adv, glyph.xMin)
        names.append(name)
    return names


def redraw(font, mono, style):
    """Redraw the symbols in one TTFont. Returns the list of changed glyph names."""
    cmap = font.getBestCmap()
    changed = []
    nm = cmap[0x2116]
    _numero(font, nm, mono)
    changed.append(nm)
    changed += _integrals(font, mono, style)
    if style in ('Italic', 'BoldItalic'):
        sq = cmap[0x220E]
        _upright_square(font, mono, sq)
        changed.append(sq)
    if style == 'Regular' and not mono:
        tm = cmap[0x2122]
        g, advance = _trademark()
        font['glyf'][tm] = g
        g.recalcBounds(font['glyf'])
        font['hmtx'][tm] = (advance, g.xMin)
        changed.append(tm)
    if style in ('Bold', 'BoldItalic'):              # the African beta was pinched: it is the Greek one, as in the Regular
        old, new = cmap[0xA7B5], cmap[0x3B2]
        font['glyf'][old] = copy.deepcopy(font['glyf'][new])
        font['hmtx'][old] = font['hmtx'][new]
        changed.append(old)
    return changed
