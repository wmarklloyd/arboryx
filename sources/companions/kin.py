"""IPA and African letters remade from the face's own redrawn letters (2026-12-16).

The base fonts built these letters from their old Latin letters: Ǝ is the E mirrored, ɐ the a turned, Ɓ the B with a
hooked stem, Ƀ the B with a bar. Once the Latin letters were redrawn (handlc.py, handuc.py, handkit.py) the old forms
no longer matched them. Here each one is made again the way it was made before, from the face's new letter:

  mirror / turn / copy   the new letter mirrored, turned (180 degrees) or copied
  hook                   the new letter with the old letter's hook, tail or arm end in place of one part (a region
                         of the letter: the mask), joined where the old and new strokes run together
  add                    the new letter with the old letter's bar or tilde (the old glyph minus the old letter)
  curl                   the new letter with a hook drawn on the end of one stroke (Ɓ Ɗ Ƥ Ƙ Ƴ ƴ Ⱳ ⱳ, 2026-12-17: the old
                         hooks were too small to tell from serifs): the J's hook turned up (_curl), a counter left
                         between ball and stroke; in the Mono a smaller hook, and the letter narrowed to the cell
  bar                    O o with the old bar, drawn across the new counter

A letter is remade only where its base letter changed in this face, and only if the old glyph was really made that
way (checked on the pinned base font: the transform, or the old glyph outside the mask equal to the old letter);
otherwise it is left as it was and reported. Spacing: the old glyph's own sidebearings (the Mono cell centre); its
mark anchors move with the centre of the ink. Italics are worked upright (kit.SHEAR_Y, kit.TAN) and slanted again.
"""
import pathops
from fontTools.pens.basePen import BasePen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

import kit

INF = 4000
CELL = 573


def _hook(mask, probe):
    return ('hook', mask, probe)


# letter: (method, base letter, ...). mask(r) -> rectangles (x0, y0, x1, y1) in the new letter's upright frame,
# r(y) = the ink runs [(x0, x1), ...] of the new letter at height y. probe = (y, 'L'|'R', run index) for the alignment
# of the old part: the left or right edge of that run at that height, old letter onto new.
# Mono Bold and Bold Italic (2026-12-27): the hooks of Ɓ Ɗ Ƥ ran into their stems and the bowls closed; a smaller ball, a
# wider white, and the narrowed letter gets back only 'relief' of the weight the narrowing took
OPEN_HOOK = dict(gap=.5, r=.3, drop=.95, thick=.5, relief=.6)
SPEC = {
    'Ǝ': ('mirror', 'E'), 'Ɔ': ('mirror', 'C'), 'ɔ': ('mirror', 'c'), 'ɘ': ('mirror', 'e'),
    'ǝ': ('turn', 'e'), 'ə': ('turn', 'e'), 'Ʌ': ('turn', 'V'), 'ʌ': ('turn', 'v'), 'Ɯ': ('turn', 'M'),
    'ɯ': ('turn', 'm'), 'ɐ': ('turn', 'a'), 'ɥ': ('turn', 'h'), 'ɹ': ('turn', 'r'), 'ʎ': ('turn', 'y'),
    'ʍ': ('turn', 'w'), 'ɟ': ('turn', 'f'), 'Ʊ': ('turn', 'Ω'), 'Ɐ': ('turn', 'A'), 'Ʃ': ('copy', 'Σ'),
    # stem hooks above the cap line / ascender, in place of the head serif
    'Ɓ': ('curl', 'B', lambda r: [(-INF, 560, r(560)[0][1] - 2, INF)],
          dict(y=(220, 280), i=0, side='L', top=700, flat=True, weight=(250, 0),
               k_mono_bold=OPEN_HOOK)),
    'Ɗ': ('curl', 'D', lambda r: [(-INF, 560, r(500)[0][1] - 2, INF)],
          dict(y=(400, 500), i=0, side='L', top=700, flat=True, weight=(400, 0),
               k_mono_bold=OPEN_HOOK)),
    'Ƥ': ('curl', 'P', lambda r: [(-INF, 560, r(500)[0][1] - 2, INF)],
          dict(y=(400, 500), i=0, side='L', top=700, flat=True, weight=(400, 0),
               k_mono_bold=OPEN_HOOK)),
    'ɓ': ('hook', 'b', lambda r: [(-INF, 565, INF, INF)], (300, 'L', 0)),
    'ɗ': ('hook', 'd', lambda r: [(-INF, 565, INF, INF)], (300, 'R', -1)),
    'ɦ': ('hook', 'h', lambda r: [(-INF, 565, INF, INF)], (300, 'L', 0)),
    'ƙ': ('hook', 'k', lambda r: [(-INF, 565, INF, INF)], (300, 'L', 0)),
    'ƃ': ('hook', 'b', lambda r: [(-INF, 565, INF, INF)], (300, 'L', 0)),
    'ƥ': ('hook', 'p', lambda r: [(-INF, 545, INF, INF), (-INF, 380, r(200)[0][0] + 2, INF),
                                   (-INF, _join_y(r), r(510)[0][1] - 2, INF)], (510, 'L', 0)),
    'ƭ': ('hook', 't', lambda r: [(-INF, 545, INF, INF)], (300, 'L', 0)),
    # the end of an arm
    'Ƙ': ('curl', 'K', lambda r: [(-INF, 560, (r(560)[0][1] + r(560)[1][0]) / 2, INF)],
          dict(y=(520, 560), i=0, side='R', top=712, weight=(520, 0),          # between stem and arm: a smaller hook
               k=dict(gap=.55, r=.45, drop=.95, out=1.5, inn=1.5),
               k_mono=dict(gap=.5, r=.42, drop=.72, thick=.58, out=1.3, inn=1.3),
               k_mono_bold=dict(gap=.45, r=.3, thick=.5, drop=.75, relief=.6))),
    'Ɦ': ('curl', 'H', lambda r: [(-INF, 545, r(545)[-1][0], INF)],            # the hook on the left stem, inside the letter;
          dict(y=(480, 545), i=0, side='R', top=712, weight=(500, 0),          # the right stem gives up its inner serif
               k=dict(gap=.55, r=.45, drop=.95, out=1.5, inn=1.5),
               k_mono=dict(gap=.42, r=.36, drop=.72, thick=.55, out=1.3, inn=1.3),
               k_mono_bold=dict(gap=.42, r=.22, drop=.8, thick=.5, out=1.2, inn=1.2))),
    'Ƴ': ('curl', 'Y', lambda r: [((r(560)[0][1] + r(560)[1][0]) / 2, 560, INF, INF)],
          dict(y=(480, 560), i=-1, side='R', top=712, weight=(150, 0))),
    'ƴ': ('curl', 'y', lambda r: [((r(400)[0][1] + r(400)[1][0]) / 2, 380, INF, INF)],
          dict(y=(330, 400), i=-1, side='R', top=532, weight=(300, 0))),
    'Ⱳ': ('curl', 'W', lambda r: [(-INF, 560, (r(560)[0][1] + r(560)[1][0]) / 2, INF)],
          dict(y=(480, 560), i=0, side='L', top=712, weight=(480, 0))),
    'ⱳ': ('curl', 'w', lambda r: [(-INF, 380, (r(380)[0][1] + r(380)[1][0]) / 2, INF)],
          dict(y=(330, 380), i=0, side='L', top=532, weight=(330, 0))),
    # the upper terminal of a round letter
    'Ƈ': ('hook', 'C', lambda r: [(_mid(r, 'top'), 430, INF, INF)], (350, 'L', 0)),
    'Ɠ': ('hook', 'G', lambda r: [(_mid(r, 'top'), 430, INF, INF)], (350, 'L', 0)),
    'ƈ': ('hook', 'c', lambda r: [(_mid(r, 'top'), 300, INF, INF)], (260, 'L', 0)),
    # tails below the baseline, in place of the foot serif
    'Ƒ': ('hook', 'F', lambda r: [(-INF, -INF, INF, 70)], (300, 'L', 0)),
    'Ɲ': ('hook', 'N', lambda r: [(-INF, -INF, r(300)[0][1] + 90, 70), (-INF, -INF, INF, -1)], (300, 'L', 0), ('taper', 70, 90)),
    'Ɽ': ('hook', 'R', lambda r: [(-INF, -INF, r(300)[0][1] + 90, 70), (-INF, -INF, INF, -1)], (300, 'L', 0), ('taper', 70, 90)),
    'ɲ': ('hook', 'n', lambda r: [(-INF, -INF, r(300)[0][1] + 70, 70), (-INF, -INF, INF, -1)], (300, 'L', 0), ('taper', 70, 70)),
    'ɽ': ('hook', 'r', lambda r: [(-INF, -INF, r(300)[0][1] + 70, 70), (-INF, -INF, INF, -1)], (300, 'L', 0), ('taper', 70, 70)),
    'ʈ': ('hook', 't', lambda r: [(-INF, -INF, INF, 200)], (300, 'L', 0)),
    'ɖ': ('hook', 'd', lambda r: [(r(300)[-1][0] + 30, -INF, INF, 110), (r(300)[-1][0] - 4, -INF, INF, 2)], (300, 'R', -1)),
    # bars and the tilde
    'Ƀ': ('add', 'B', (500, 'L', 0)), 'ƀ': ('add', 'b', (300, 'L', 0)),
    'Ᵽ': ('add', 'P', (550, 'L', 0)), 'ᵽ': ('add', 'p', (300, 'L', 0)),
    'Ɍ': ('add', 'R', (550, 'L', 0)), 'ɍ': ('add', 'r', (100, 'L', 0)),
    'Ɉ': ('add', 'J', (620, 'R', -1)), 'ɉ': ('add', 'j', (100, 'L', 0)),
    'Ǥ': ('add', 'G', ('bar', 'R', -1), 'R'), 'ǥ': ('add', 'ɡ', ('bar', 'R', -1), 'R'),   # the single-storey g, as the old ǥ was drawn
    'ɫ': ('add', 'l', (300, 'L', 0)),
    'Ɵ': ('bar', 'O'), 'ɵ': ('bar', 'o'),
}


def _mid(r, _):
    return r.top_mid


# ---------------------------------------------------------------- paths

def _rect(x0, y0, x1, y1):
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()
    return p


def _rects(rs):
    out = pathops.Path()
    for r in rs:
        out = pathops.op(out, _rect(*r), pathops.PathOp.UNION)
    return out


def _op(a, b, how):
    return pathops.op(a, b, getattr(pathops.PathOp, how))


def _moved(path, m):
    out = pathops.Path()
    path.draw(TransformPen(out.getPen(), m))
    return pathops.simplify(out)


def upright(font, name, italic):
    """The glyph's outline as a path, in the upright frame of the kit (italics unslanted about kit.SHEAR_Y)."""
    p = pathops.Path()
    pen = p.getPen()
    if italic:
        pen = TransformPen(pen, (1, 0, -kit.TAN, 1, kit.SHEAR_Y * kit.TAN, 0))
    font.getGlyphSet()[name].draw(pen)
    return pathops.simplify(p)


class _Flat(BasePen):
    """Polygons of an outline, curves sampled."""

    def __init__(self):
        super().__init__(None)
        self.out, self.cur = [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _qCurveToOne(self, c, e):
        s = self.cur[-1]
        for k in range(1, 13):
            t = k / 12
            m = 1 - t
            self.cur.append((m * m * s[0] + 2 * m * t * c[0] + t * t * e[0], m * m * s[1] + 2 * m * t * c[1] + t * t * e[1]))

    def _curveToOne(self, a, b, e):
        s = self.cur[-1]
        for k in range(1, 17):
            t = k / 16
            m = 1 - t
            self.cur.append((m ** 3 * s[0] + 3 * m * m * t * a[0] + 3 * m * t * t * b[0] + t ** 3 * e[0],
                             m ** 3 * s[1] + 3 * m * m * t * a[1] + 3 * m * t * t * b[1] + t ** 3 * e[1]))

    def _closePath(self):
        if len(self.cur) > 2:
            self.out.append(self.cur)
        self.cur = []

    _endPath = _closePath


def _polys(path):
    pen = _Flat()
    path.draw(pen)
    return pen.out


class Runs:
    """Ink runs of a path at a height (even-odd on a simplified path), and the middle of its top."""

    def __init__(self, path):
        self.polys = _polys(path)
        self.bounds = path.bounds
        top = self.bounds[3] - 6
        r = self(top)
        self.top_mid = (r[0][0] + r[-1][1]) / 2 if r else (self.bounds[0] + self.bounds[2]) / 2

    def __call__(self, y):
        xs = []
        for c in self.polys:
            for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def _area(path):
    total = 0.0
    for c in _polys(path):
        total += abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]))) / 2
    return total


def _xor(a, b):
    return _area(_op(a, b, 'XOR'))


def _pieces(path, min_area=300, min_width=7):
    """The path without the slivers a subtraction leaves (contours too small or too thin to be a part); curves and
    counters are kept as they are."""
    path = pathops.simplify(path)
    out = pathops.Path()
    for c in path.contours:
        poly = _polys(c)
        if not poly:
            continue
        pts = poly[0]
        area = abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2
        per = sum(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
        if area >= min_area and 2 * area / max(per, 1) >= min_width / 2:
            out.addPath(c)
    return pathops.simplify(out)


def _edge(runs, probe):
    y, side, i = probe
    if side == 'M':
        return runs.top_mid
    r = runs(y)
    return r[i][0] if side == 'L' else r[i][1]


# ---------------------------------------------------------------- the letters

def _protruding(ro, rb, b, side):
    """(y0, y1) of the longest band of rows where the old glyph reaches past the old letter on one side (a bar)."""
    rows = []
    for y in range(int(b[1]) + 2, int(b[3]) - 2):
        a, c = ro(y + .5), rb(y + .5)
        if not a or not c:
            continue
        if (side == 'L' and a[0][0] < c[0][0] - 10) or (side == 'R' and a[-1][1] > c[-1][1] + 10):
            rows.append(y)
    if not rows:
        return None
    bands, cur = [], [rows[0]]
    for y in rows[1:]:
        if y == cur[-1] + 1:
            cur.append(y)
        else:
            bands.append(cur)
            cur = [y]
    bands.append(cur)
    bands = [b for b in bands if 12 <= len(b) <= 130]       # a bar is a thin band; a differing hook or bowl is not
    if not bands:
        return None
    band = max(bands, key=len)
    return band[0], band[-1] + 1


def _no_specks(path, least=1500):
    """Without small detached pieces (a scrap of an old serif left beside the mask); holes and dots stay."""
    cs = list(path.contours)
    if len(cs) < 2:
        return path
    outer = max(cs, key=lambda c: abs(c.area)).clockwise
    out = pathops.Path()
    for c in cs:
        if c.clockwise == outer and abs(c.area) < least:
            continue
        out.addPath(c)
    return out


def _tapered(out, rn, ro, cut, reach, lo=10, y_ref=300):
    """Between lo and just above the foot serif's bracket, the stem drawn again as a straight taper from the
    new stem's edges (above) to the old tail's (below): no step where they differ in width, no bracket ledge."""
    x0, x1 = rn(y_ref)[0]
    top = cut
    for y in range(y_ref, cut, -1):
        a, b = rn(y)[0]
        if a < x0 - 1 or b > x1 + 1:
            top = y + 2
            break
    a0, a1 = ro(lo)[0]
    band = _rect(-INF, lo, x1 + min(reach, 40), top)              # the stem and its bracket only
    q = pathops.Path()
    pen = q.getPen()
    pen.moveTo((a0, lo - 2))
    pen.lineTo((x0, top + 2))
    pen.lineTo((x1, top + 2))
    pen.lineTo((a1, lo - 2))
    pen.closePath()
    return _op(_op(out, band, 'DIFFERENCE'), q, 'UNION')


def _join_y(r, y_stem=200, lo=250, hi=520):
    """Middle of the rows where the bowl joins the stem on its right (the stem's run is much wider there)."""
    w = r(y_stem)[0][1] - r(y_stem)[0][0]
    rows = [y for y in range(lo, hi, 2) if r(y) and r(y)[0][1] - r(y)[0][0] > w + 25]
    return (rows[0] + rows[-1]) / 2 if rows else 470


# the hook drawn on a stroke's end (2026-12-17, owner: the hooks of Ɓ Ƙ Ƴ ƴ Ⱳ were too small to read): the J's hook
# (handuc._J) turned up, at a reach that leaves a counter between ball and stroke. Measures in the hook weight W.
CURL = dict(apex=.5, gap=.7, r=.55, drop=1.25, floor=.6, thick=.62, out=1.9, inn=1.9,
            ho=(.55, .6), hb=(.5, .55), hn=(.5, .6), hf=(.45, .6))
CURL_MONO = dict(CURL, gap=.55, r=.45, drop=1.1, out=1.7, inn=1.7)   # in the 573 cell
HOOK_SIDE = .2                                          # least right sidebearing of a ball at the right edge, in stems
MONO_SIDE = 18                                           # least ink-to-cell clearance of a hooked letter in the Mono


def _condensed(path, italic, stem):
    """A Mono letter that its hook pushed out of the cell, narrowed about its middle to fit (measured slanted, in the
    italics), its vertical strokes given back the weight the narrowing took (a horizontal Minkowski sum: the union of
    three copies across the lost width), as the distance-field build narrowed wide letters (section 5.7)."""
    view = _moved(path, (1, 0, kit.TAN, 1, -kit.SHEAR_Y * kit.TAN, 0)) if italic else path
    x0, _, x1, _ = view.bounds
    room = CELL - 2 * MONO_SIDE
    if x1 - x0 <= room:
        return path
    k = room / (x1 - x0)
    c = (path.bounds[0] + path.bounds[2]) / 2
    path = _moved(path, (k, 0, 0, 1, c * (1 - k), 0))
    e = stem * (1 - k)
    out = path
    for t in (e / 2, e):
        out = _op(out, _moved(path, (1, 0, 0, 1, t, 0)), 'UNION')
    out = _moved(out, (1, 0, 0, 1, -e / 2, 0))
    view = _moved(out, (1, 0, kit.TAN, 1, -kit.SHEAR_Y * kit.TAN, 0)) if italic else out
    k2 = room / (view.bounds[2] - view.bounds[0])         # the emboldening widened it by e again: once more, plainly
    if k2 < 1:
        c = (out.bounds[0] + out.bounds[2]) / 2
        out = _moved(out, (k2, 0, 0, 1, c * (1 - k2), 0))
    return out


def _curl(rn, stroke, W, mono=False):
    return _curl_parts(rn, stroke, W, mono)[0]


def _curl_parts(rn, stroke, W, mono=False):
    """A hook on the end of one stroke of the letter, as a closed path. stroke: dict with y (two heights crossing the
    stroke below its end), i (which ink run), side ('L': curls to the left, 'R': to the right), top (the hook's outer
    extreme), flat (the outer edge meets the top at a corner: a bar runs on from it, as on B D P)."""
    (y0, y1), i, side, top = stroke['y'], stroke['i'], stroke['side'], stroke['top']
    (a0, b0), (a1, b1) = rn(y0)[i], rn(y1)[i]
    sx = -1 if side == 'R' else 1                           # worked as a left curl; a right one mirrored
    if sx < 0:
        a0, b0, a1, b1 = -b0, -a0, -b1, -a1
    sl = (a1 - a0) / (y1 - y0)                               # the stroke's edges: x = edge + (y - y1) * sl
    L = lambda y: a1 + (y - y1) * sl
    R = lambda y: b1 + (y - y1) * sl
    n = (sl * sl + 1) ** .5
    ux, uy = sl / n, 1 / n                                   # along the stroke, upwards
    k = dict(CURL_MONO if mono else CURL, **stroke.get('k', {}))
    if mono:
        k.update(stroke.get('k_mono', {}))
        if W > 120:
            k.update(stroke.get('k_mono_bold', {}))
    xl = L(top)
    gap = k['gap'] * (94 * W) ** .5                           # the counter between ball and stroke: grows slower than W
    r = k['r'] * W
    ax, T = xl - k['apex'] * gap, top
    cx, cy = xl - gap - r, top - k['drop'] * W
    fx, fy = xl - k['floor'] * gap, top - k['thick'] * W
    ys, yi = top - k['out'] * W, top - k['inn'] * W
    lo = min(ys, yi, y1) - 30
    ho, hb, hn, hf = k['ho'], k['hb'], k['hn'], k['hf']
    q = .552
    pts = [('M', (R(lo), lo))]
    if stroke.get('flat'):
        pts += [('L', (R(T), T)), ('L', (ax, T))]
    else:
        h = ho[0] * (T - ys) / uy
        pts += [('L', (R(ys), ys)), ('C', (R(ys) + ux * h, ys + uy * h), (ax + ho[1] * (R(T) - ax), T), (ax, T))]
    h2 = hf[1] * (fy - yi) / uy
    pts += [('C', (ax - hb[0] * (ax - cx + r), T), (cx - r, cy + hb[1] * (T - cy)), (cx - r, cy)),
            ('C', (cx - r, cy - q * r), (cx - q * r, cy - r), (cx, cy - r)),
            ('C', (cx + q * r, cy - r), (cx + r, cy - q * r), (cx + r, cy)),
            ('C', (cx + r, cy + hn[0] * (fy - cy)), (fx - hn[1] * (fx - cx - r), fy), (fx, fy)),
            ('C', (fx + hf[0] * (L(yi) - fx), fy), (L(yi) + ux * h2, yi + uy * h2), (L(yi), yi)),
            ('L', (L(lo), lo))]
    path = pathops.Path()
    pen = Cu2QuPen(path.getPen(), max_err=.5)                # quadratic, as the glyphs it joins
    m = lambda p: (sx * p[0], p[1])
    for op, *ps in pts:
        ps = [m(p) for p in ps]
        if op == 'M':
            pen.moveTo(ps[0])
        elif op == 'L':
            pen.lineTo(ps[0])
        else:
            pen.curveTo(*ps)
    pen.closePath()
    spare = None                                             # the old stroke beside the hook's outer curve: its corner
    if not stroke.get('flat'):                               # stood out as a nick where the old stroke was cut (2026-12-27)
        spare = pathops.Path()
        pen = spare.getPen()
        hi = max(y1, ys) + 60
        for j, p in enumerate([(R(ys) - W / 2, ys), (R(ys) + 8, ys), (R(hi) + 8, hi), (R(hi) - W / 2, hi)]):
            (pen.lineTo if j else pen.moveTo)(m(p))
        pen.closePath()
        spare = pathops.simplify(spare)
    return pathops.simplify(path, clockwise=False), spare


def _wide_band(path, lo=60, hi=460):
    """(y0, y1) of the longest band between lo and hi where the glyph's first run is over 1.6 times its usual width."""
    r = Runs(path)
    w = {y: r(y + .5)[0][1] - r(y + .5)[0][0] for y in range(lo, hi) if r(y + .5)}
    if not w:
        return None
    stem = sorted(w.values())[len(w) // 2]
    rows = [y for y, v in w.items() if v > 1.6 * stem]
    if not rows:
        return None
    bands, cur = [], [rows[0]]
    for y in rows[1:]:
        if y == cur[-1] + 1:
            cur.append(y)
        else:
            bands.append(cur)
            cur = [y]
    bands.append(cur)
    band = max(bands, key=len)
    return band[0], band[-1] + 1


FORCE = set('ɯƱⱯƎɉ')   # 2026-12-17: their old glyphs were older drawings of their own (Bold ɯ narrower, Bold Italic ɯ
#                         with the old cursive curl, Ʊ Ɐ Ǝ from earlier capitals, ɉ from an earlier j), not a reason to
#                         keep them: each is the face's new letter turned, mirrored or barred (build/kinskip-2026-12-17)


def make(ch, spec, new, old_base, old, mono=False, italic=False):
    """(path, None) in the new letter's frame, or (None, reason)."""
    how, base = spec[0], spec[1]
    limit = INF if ch in FORCE else .06
    if how in ('mirror', 'turn', 'copy'):
        b = old_base.bounds
        if how == 'mirror':
            m, c = (-1, 0, 0, 1, 0, 0), None
        elif how == 'turn':
            c = old.bounds[1] + b[3]
            m = (-1, 0, 0, -1, 0, c)
        else:
            m = (1, 0, 0, 1, 0, 0)
        t = _moved(old_base, m)
        t = _moved(t, (1, 0, 0, 1, old.bounds[0] - t.bounds[0], 0))
        miss = _xor(t, old) / max(_area(old), 1)
        if miss > limit:
            return None, f'old glyph is not the {how} of the old {base} ({miss:.1%} differs)'
        if how == 'turn':
            m = (-1, 0, 0, -1, 0, c)
        return _moved(new, m), None
    if how == 'bar':
        ro_, rb = Runs(old), Runs(old_base)                   # the bar: rows where the old glyph is one run across
        b = old.bounds
        h = b[3] - b[1]
        rows = [y for y in range(int(b[1] + .2 * h), int(b[3] - .2 * h))
                if len(ro_(y + .5)) != len(rb(y + .5))]
        if not rows:
            return None, 'no bar found'
        bands, cur = [], [rows[0]]                            # the longest band of such rows is the bar
        for y in rows[1:]:
            if y == cur[-1] + 1:
                cur.append(y)
            else:
                bands.append(cur)
                cur = [y]
        bands.append(cur)
        band = max(bands, key=len)
        e = (None, band[0], None, band[-1] + 1)
        r = Runs(new)((e[1] + e[3]) / 2)                      # the bar's ends buried in the bowl's two sides
        bar = _rect((r[0][0] + r[0][1]) / 2, e[1], (r[-1][0] + r[-1][1]) / 2, e[3])
        return _op(new, bar, 'UNION'), None
    rn, ro = Runs(new), Runs(old_base)
    if how == 'curl':                                     # a drawn hook in place of the stroke's end
        mask_of, stroke = spec[2], spec[3]
        y, i = stroke['weight']
        W = rn(y)[i][1] - rn(y)[i][0]
        hook, spare = _curl_parts(rn, stroke, W, mono)
        out = _op(new, _rects(mask_of(rn)), 'DIFFERENCE')
        out = _op(_op(out, spare, 'DIFFERENCE') if spare else out, hook, 'UNION')
        if mono:
            share = stroke.get('k_mono_bold', {}).get('relief', 1) if W > 120 else 1
            out = _condensed(out, italic, W * share)
        return out, None
    if how == 'add':
        probe = spec[2]
        if probe[0] == 'bar':                                 # old glyph onto the old letter: left edges
            old = _moved(old, (1, 0, 0, 1, old_base.bounds[0] - old.bounds[0], 0))
        else:
            old = _moved(old, (1, 0, 0, 1, _edge(ro, probe) - _edge(Runs(old), probe), 0))
        side = spec[3] if len(spec) > 3 else 'L'
        rows = _protruding(Runs(old), Runs(old_base), old.bounds, side)
        if ch in FORCE:                                       # the old letter differs elsewhere too: the bar is
            rows = _wide_band(old) or rows                    # where its stroke is far wider than the stem
        if not rows:
            return None, 'no bar found beside the old letter'
        rest = _op(old, _rect(-INF, rows[0] - 4, INF, rows[1] + 4), 'DIFFERENCE')
        base_rest = _op(old_base, _rect(-INF, rows[0] - 4, INF, rows[1] + 4), 'DIFFERENCE')
        miss = _xor(rest, base_rest) / max(_area(base_rest), 1)
        if miss > limit:
            return None, f'old glyph is not the old letter plus a bar ({miss:.1%} differs)'
        if spec[1] != 'l':                                    # a straight bar: drawn again as one clean rectangle
            ym = (rows[0] + rows[1]) / 2
            i = 0 if side == 'L' else -1
            (a0, a1), (b0, b1), (c0, c1) = Runs(old)(ym)[i], Runs(old_base)(ym)[i], rn(ym)[i]
            left, right = max(0, b0 - a0), max(0, a1 - b1)    # how far the old bar stood past the old stroke
            bar = _rect(round(c0 - left), rows[0], round(c1 + right), rows[1])
            return _op(new, bar, 'UNION'), None
        if spec[1] == 'l':                                    # a tilde: its right wing stands higher than its left
            other = _protruding(Runs(old), Runs(old_base), old.bounds, 'R') or rows
            rows = (min(rows[0], other[0]), max(rows[1], other[1]))
        band = _rect(-INF, rows[0] - 1, INF, rows[1] + 1)     # only the bar: the old letter's other differences stay out
        extra = _pieces(_op(_op(old, old_base, 'DIFFERENCE'), band, 'INTERSECTION'))
        if not _area(extra):
            return None, 'nothing added to the old letter'
        if spec[1] == 'l':                                    # the tilde's wings, each set onto the new stem's edge
            ym = (rows[0] + rows[1]) / 2
            (b0, b1), (c0, c1) = Runs(old_base)(ym)[0], rn(ym)[0]
            dx = _edge(rn, probe) - _edge(ro, probe)
            wings = pathops.Path()
            for c in extra.contours:
                one = pathops.Path()
                one.addPath(c)
                mid = (c.bounds[0] + c.bounds[2]) / 2
                shift = (c0 - b0 + 3) if mid < (b0 + b1) / 2 else (c1 - b1 - 3)   # 3 units into the stem
                wings = _op(wings, _moved(one, (1, 0, 0, 1, shift, 0)), 'UNION')
            return _op(new, wings, 'UNION'), None
        if probe[0] == 'bar':
            e = extra.bounds
        dx = new.bounds[0] - old_base.bounds[0] if probe[0] == 'bar' else _edge(rn, probe) - _edge(ro, probe)
        return _op(new, _moved(extra, (1, 0, 0, 1, dx, 0)), 'UNION'), None
    mask_of, probe = spec[2], spec[3]
    ru = Runs(old)
    if probe[1] in 'LR':                                     # the old stroke made as wide as the new one there
        (a0, a1), (b0, b1) = ru(probe[0])[probe[2]], rn(probe[0])[probe[2]]
        k = (b1 - b0) / (a1 - a0)
        if .8 < k < 1.25 and abs(k - 1) > .01:
            x0 = a0 if probe[1] == 'L' else a1
            old = _moved(old, (k, 0, 0, 1, x0 * (1 - k), 0))
            ru = Runs(old)
    dx = _edge(rn, probe) - _edge(ru, probe)               # the old glyph's stroke onto the new letter's
    rn_mask = _rects(mask_of(rn))
    part = _op(_moved(old, (1, 0, 0, 1, dx, 0)), rn_mask, 'INTERSECTION')
    if not _area(part):
        return None, 'nothing of the old glyph inside the mask'
    out = _op(_op(new, rn_mask, 'DIFFERENCE'), part, 'UNION')
    if len(spec) > 4 and spec[4][0] == 'taper':           # old tail and new stem of different widths: a taper
        out = _tapered(out, rn, Runs(_moved(old, (1, 0, 0, 1, dx, 0))), *spec[4][1:])
    return out, None


def _glyph(path, italic):
    if italic:
        path = _moved(path, (1, 0, kit.TAN, 1, -kit.SHEAR_Y * kit.TAN, 0))
    pen = TTGlyphPen(None)
    path.draw(ReverseContourPen(pen))                     # pathops winds counter-clockwise
    g = pen.glyph()
    g.coordinates.toInt()
    g = _merged(g)
    for _ in range(3):                                    # rounding can make the joins overlap: union again
        q = pathops.Path()
        g.draw(q.getPen(), None)
        if not _overlaps(q):
            break
        q = pathops.simplify(q, clockwise=True)
        pen = TTGlyphPen(None)
        q.draw(pen)
        g = pen.glyph()
        g.coordinates.toInt()
        g = _merged(g)
    return g


def _overlaps(path):
    s = pathops.simplify(path)
    return abs(abs(s.area) - abs(path.area)) > .5 or len(list(s.contours)) != len(list(path.contours))


def _clamped(pts, limit=3):
    """[(point, flag)] of one quadratic contour with every handle that carries its curve a little (< limit units) past
    both of the curve's ends drawn back between them: the curve then has its extreme on a point."""
    n = len(pts)
    out = list(pts)
    for i in range(n):
        q, fq = out[i]
        if fq & 1:
            continue
        (pa, fa), (pb, fb) = out[i - 1], out[(i + 1) % n]
        a = pa if fa & 1 else ((pa[0] + q[0]) / 2, (pa[1] + q[1]) / 2)
        b = pb if fb & 1 else ((pb[0] + q[0]) / 2, (pb[1] + q[1]) / 2)
        q = list(q)
        for k in (0, 1):
            den = a[k] - 2 * q[k] + b[k]
            if not den:
                continue
            t = (a[k] - q[k]) / den
            if 0 < t < 1:
                v = (1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * b[k]
                over = max(v - max(a[k], b[k]), min(a[k], b[k]) - v)
                if 0 < over < limit:
                    q[k] = round(min(max(q[k], min(a[k], b[k])), max(a[k], b[k])))
        out[i] = (tuple(q), fq)
    return out


def _straightened(pts, tol=2.5):
    """[(point, flag)] of one contour without on-curve points that lie on the straight line through their
    on-curve neighbours (two lines in one direction made one)."""
    changed = True
    while changed and len(pts) > 3:
        changed = False
        n = len(pts)
        for i in range(n):
            (a, fa), (p, fp), (b, fb) = pts[i - 1], pts[i], pts[(i + 1) % n]
            if not (fa & 1 and fp & 1 and fb & 1):
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = (dx * dx + dy * dy) ** .5
            if length < 1:
                continue
            t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (length * length)
            if 0 < t < 1 and abs((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / length < tol:
                del pts[i]
                changed = True
                break
    return pts


def _merged(g, d=2):
    """Consecutive on-curve points closer than d units (left at the joins) made one."""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    pts, flags, ends, start = [], bytearray(), [], 0
    for e in g.endPtsOfContours:
        c = list(zip(list(g.coordinates[start:e + 1]), g.flags[start:e + 1]))
        start = e + 1
        out = []
        for p, f in c:
            if out and f & 1 and out[-1][1] & 1 and abs(p[0] - out[-1][0][0]) + abs(p[1] - out[-1][0][1]) < d:
                continue
            if out and tuple(p) == tuple(out[-1][0]):         # a handle on its own point: the curve is straight there
                if f & 1:
                    out[-1] = (p, f)
                continue
            out.append((p, f))
        out = _clamped(_straightened(out))
        while len(out) > 3 and tuple(out[0][0]) == tuple(out[-1][0]):
            out.pop()
        while len(out) > 3 and out[0][1] & 1 and out[-1][1] & 1 and \
                abs(out[0][0][0] - out[-1][0][0]) + abs(out[0][0][1] - out[-1][0][1]) < d:
            out.pop()
        pts += [p for p, _ in out]
        flags += bytes(f for _, f in out)
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.numberOfContours = len(ends)
    return g


def apply(font, base_path, mono, italic, chars=None):
    """Remake the letters in a font (dehinted, flat glyphs). base_path: the pinned base font of the same face.
    Returns (names, advances, centre shifts, report)."""
    base = TTFont(base_path)
    cmap, bmap = font.getBestCmap(), base.getBestCmap()
    names, advances, centre, report = [], {}, {}, {}
    for ch, spec in SPEC.items():
        if chars and ch not in chars:
            continue
        b = spec[1]
        if ord(ch) not in cmap or ord(b) not in cmap or ord(ch) not in bmap or ord(b) not in bmap:
            continue
        name = cmap[ord(ch)]
        new = upright(font, cmap[ord(b)], italic)
        old_base = upright(base, bmap[ord(b)], italic)
        moved = _moved(old_base, (1, 0, 0, 1, new.bounds[0] - old_base.bounds[0], 0))
        if _xor(moved, new) / max(_area(new), 1) < .01:
            continue                                          # its letter was not redrawn in this face
        old = upright(base, bmap[ord(ch)], italic)
        try:
            path, why = make(ch, spec, new, old_base, old, mono, italic)
        except IndexError:
            path, why = None, 'a measuring line missed the stroke it was meant to cross'
        if path is None:
            report[ch] = why
            continue
        path = _pieces(pathops.simplify(path), min_area=60, min_width=4)
        path = _no_specks(path)
        here = upright(font, name, italic)                    # the old glyph as it stands in this font
        adv = font['hmtx'][name][0]
        h0, h1 = here.bounds[0], here.bounds[2]
        p0, p1 = path.bounds[0], path.bounds[2]
        if mono:
            dx, width = (h0 + h1) / 2 - (p0 + p1) / 2, adv
            if spec[0] == 'curl':                             # a hook pushed it wider: keep it in the cell
                view = _moved(path, (1, 0, kit.TAN, 1, -kit.SHEAR_Y * kit.TAN, 0)) if italic else path
                v0, v1 = view.bounds[0] + dx, view.bounds[2] + dx
                dx += max(0, MONO_SIDE - v0) - max(0, v1 - (CELL - MONO_SIDE))
        else:
            dx = h0 - p0
            width = int(round(adv + (p1 - p0) - (h1 - h0)))
            if spec[0] == 'curl' and spec[3]['side'] == 'R' and spec[3]['i'] == -1:
                y, i = spec[3]['weight']                      # the ball is the right edge now, not the arm (Ƴ ƴ):
                W = Runs(upright(font, cmap[ord(b)], italic))(y)[i]          # a sidebearing of its own
                width += int(round(max(0, HOOK_SIDE * (W[1] - W[0]) - (adv - h1))))
        dx = round(dx)
        path = _moved(path, (1, 0, 0, 1, dx, 0))
        g = _glyph(path, italic)
        g.recalcBounds(font['glyf'])
        font['glyf'][name] = g
        font['hmtx'][name] = (width, g.xMin)
        names.append(name)
        advances[name] = width
        centre[name] = (path.bounds[0] + path.bounds[2]) / 2 - (h0 + h1) / 2
        report[ch] = 'remade'
    return names, advances, centre, report
