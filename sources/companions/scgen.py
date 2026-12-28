"""Small capitals for the letters sc.py has no drawing for: Greek, Cyrillic and the rest of the cased letters
(2026-12-06).

Each one is made from the font's own capital, as an outline operation:
  - the capital is unsheared (italics), reduced to the small-cap height and a width of SX, and thickened
    by a stroke of R[style] on each side, which brings stems and bars to about the weights of the hand-drawn
    Latin small capitals (stems 0.96, bars a little lighter than 0.96 of the capital's);
  - sidebearings come from the same optical rule as the Latin ones (sc.small): a share of the difference
    between the depth-limited white of the letter and of the small cap h.
Accents and marks inside a capital are reduced with it. Base-to-mark anchors are carried from the capital.
"""
import math
import os
import sys
import unicodedata as ud
from types import SimpleNamespace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402     (puts skia-pathops on the path)
import sc  # noqa: E402
from fontTools.misc.transform import Transform  # noqa: E402
from fontTools.pens.basePen import BasePen, decomposeQuadraticSegment  # noqa: E402
from fontTools.pens.recordingPen import RecordingPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402
from pathops import simplify, LineCap, LineJoin, Path, PathOp, PathPen, op  # noqa: E402

CAP_H = 700.0
GROW = {'R': 3.5, 'B': 5.0, 'I': 3.5, 'BI': 5.0}       # outline offset per side
MITER = 4.0
CELL_LEFT, CELL_RIGHT = 22.0, 555.0                  # the edges of the ink in the Mono cell (18 and a mitred corner)
SELF = {0x298}              # caseless letters of full capital height whose small capital is their own reduction (the profile
                            # expects smcp to change ʘ: Nǁng and ǃXoon)
NEWER_PAIRS = {0xDF: 0x1E9E,                # ß: its small capital is the one of the capital sharp s (not Unicode 16: the case pair is one-way)
               0x264: 0xA7CB, 0x19B: 0xA7DC, 0xA7CD: 0xA7CC, 0xA7DB: 0xA7DA}     # Unicode 16


def targets(font, have):
    """{lowercase cp: (canonical lowercase cp, capital cp)} for the cased letters that still need a small capital.
    `have` are the lowercase code points already made by the hand-drawn set."""
    cmap = font.getBestCmap()
    out = {}
    for cp in sorted(cmap):
        ch = chr(cp)
        if cp in have or ud.category(ch) != 'Ll':
            continue
        if cp in SELF:
            out[cp] = (cp, cp)
            continue
        up = ch.upper()
        if len(up) != 1:
            up = ch.title()
        if cp in NEWER_PAIRS:                       # case pairs newer than this Python's Unicode data
            up = chr(NEWER_PAIRS[cp])
        if len(up) != 1 or up == ch or ord(up) not in cmap:
            continue
        low = up.lower()
        canon = ord(low) if len(low) == 1 and ord(low) in cmap and cp not in NEWER_PAIRS else cp
        out[cp] = (canon, ord(up))
    return out


def _cubic(p0, q, p2):
    return (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]),
            p2[0] + 2 / 3 * (q[0] - p2[0]), p2[1] + 2 / 3 * (q[1] - p2[1]), p2[0], p2[1])


def _extent(c):
    """Smaller side of the box of the curve itself (not of its control points)."""
    e = flatten([c])
    xs, ys = np.concatenate([e[:, 0], e[:, 2]]), np.concatenate([e[:, 1], e[:, 3]])
    return min(xs.max() - xs.min(), ys.max() - ys.min())


def contours_of(path):
    """Cubic contours (kit's format) of a pathops path."""
    rec = RecordingPen()
    path.draw(rec)
    out, cur, pos = [], None, None
    for verb, pts in rec.value:
        if verb == 'moveTo':
            cur, pos = [tuple(pts[0])], tuple(pts[0])
        elif verb == 'lineTo':
            cur.append(tuple(pts[0]))
            pos = tuple(pts[0])
        elif verb == 'qCurveTo':
            for off, on in decomposeQuadraticSegment(pts):
                cur.append(_cubic(pos, off, on))
                pos = tuple(on)
        elif verb == 'curveTo':
            cur.append(tuple(pts[0]) + tuple(pts[1]) + tuple(pts[2]))
            pos = tuple(pts[2])
        elif verb == 'closePath':
            if cur and len(cur) > 2 and _extent(cur) > 8.0:          # specks of the outline operation are dropped
                out.append(cur)
            cur = None
    return out


def flatten(contours):
    segs = []
    for c in contours:
        p0 = c[0]
        for s in list(c[1:]) + [c[0]]:
            if len(s) == 2:
                segs.append((p0[0], p0[1], s[0], s[1]))
                p0 = s
            else:
                pts = [p0]
                for t in np.linspace(0, 1, 9)[1:]:
                    a = (1 - t) ** 3
                    b = 3 * (1 - t) ** 2 * t
                    cc = 3 * (1 - t) * t * t
                    d = t ** 3
                    pts.append((a * p0[0] + b * s[0] + cc * s[2] + d * s[4],
                                a * p0[1] + b * s[1] + cc * s[3] + d * s[5]))
                for u, v in zip(pts, pts[1:]):
                    segs.append((u[0], u[1], v[0], v[1]))
                p0 = (s[4], s[5])
    return np.array(segs, float)


def _draw(font, name, t):
    path = Path()
    glyf = font['glyf']
    glyf[name].draw(TransformPen(PathPen(path), t), glyf)
    return path


def _apart(path, r, gap=16):
    """Stacked marks of a reduced Mono capital moved up until `gap` is left between them once the outline has grown by r
    on every side (the capitals' own gap of 12 closed and the marks ran together). Returns (path, highest lift)."""
    parts = [Path(c) for c in path.contours]
    marks = sorted((c for c in parts if c.bounds[1] > sc.SC_H + 12), key=lambda c: c.bounds[1])
    levels = []
    for c in marks:
        y0, y1 = c.bounds[1], c.bounds[3]
        if levels and levels[-1][1] - y0 > .3 * min(y1 - y0, levels[-1][1] - levels[-1][0]):     # side by side
            levels[-1][1] = max(levels[-1][1], y1)
            levels[-1][2].append(c)
        else:
            levels.append([y0, y1, [c]])
    lift, moved = 0.0, {}
    for (_, below, _), (y0, _, cs) in zip(levels, levels[1:]):
        lift += max(0.0, gap + 2 * r - (y0 - below))
        moved.update((id(c), lift) for c in cs)
    if not lift:
        return path, 0.0
    out = Path()
    for c in parts:
        c.draw(TransformPen(PathPen(out), Transform(1, 0, 0, 1, 0, moved.get(id(c), 0.0))))
    return out, lift


def _lowered(path, r, lean, gap=17):
    """The iota subscript, dot or line below a reduced capital, moved down until `gap` is left once the outline has grown by r
    on every side (it ran into the letter, 2026-12-27)."""
    parts = [Path(c) for c in path.contours]
    low = [c for c in parts if c.bounds[3] < 40]
    if not low or len(low) == len(parts):
        return path
    letter = np.concatenate([_rim(c, lean) for c in parts if c.bounds[3] >= 40])
    own = np.concatenate([_rim(c, lean) for c in low])
    drop = 0
    while drop < 60 and math.sqrt(((own[:, None, :] - (0, drop) - letter[None, :, :]) ** 2).sum(-1).min()) - 2 * r < gap:
        drop += 1
    out = Path()
    for c in parts:
        c.draw(TransformPen(PathPen(out), Transform(1, 0, 0, 1, 0, -drop if c.bounds[3] < 40 else 0)))
    return out


def _stacked(font, cap_name):
    """Whether the glyph is a letter with two accents (breathing and tone, circumflex or breve and tone)."""
    marks = {0x300, 0x301, 0x302, 0x303, 0x306, 0x309, 0x313, 0x314, 0x342}
    return any(name == cap_name and sum(ord(m) in marks for m in ud.normalize('NFD', chr(cp))[1:]) > 1
               for cp, name in font.getBestCmap().items())


class _Points(BasePen):
    """The outline as straight pieces (takes contours of off-curve points only, as the round capitals have)."""

    def __init__(self):
        super().__init__(None)
        self.pieces = []

    def _moveTo(self, p):
        self.first = p

    def _lineTo(self, p):
        self.pieces.append((*self._getCurrentPoint(), *p))

    def _curveToOne(self, b, c, d):
        a = self._getCurrentPoint()
        t = np.linspace(0, 1, 9)[:, None]
        q = (1 - t) ** 3 * np.array(a) + 3 * (1 - t) ** 2 * t * np.array(b) + 3 * (1 - t) * t * t * np.array(c) \
            + t ** 3 * np.array(d)
        self.pieces += [(*u, *v) for u, v in zip(q, q[1:])]

    def _closePath(self):
        if tuple(self._getCurrentPoint()) != tuple(self.first):
            self._lineTo(self.first)


def _rim(part, lean):
    """Points a few units apart along the contours of a path, leaned as the finished glyph is."""
    pen = _Points()
    part.draw(pen)
    out = []
    for x0, y0, x1, y1 in pen.pieces:
        for t in np.linspace(0, 1, max(2, int(math.hypot(x1 - x0, y1 - y0) / 2))):
            y = y0 + (y1 - y0) * t
            out.append((x0 + (x1 - x0) * t + lean * (y - kit.SHEAR_Y), y))
    return np.array(out)


def _spread(path, r, lean, gap=17):
    """Accents of a reduced capital that would run together once the outline has grown by r on every side are moved
    apart until `gap` is left: side by side, the outer one moves sideways; stacked, the upper one moves up."""
    parts = [c for c in (Path(c) for c in path.contours) if min(c.bounds[2] - c.bounds[0], c.bounds[3] - c.bounds[1]) > 8]
    letter = max(parts, key=lambda c: (c.bounds[2] - c.bounds[0]) * (c.bounds[3] - c.bounds[1]))
    middle = (letter.bounds[0] + letter.bounds[2]) / 2

    def inside(a, b):
        return a.bounds[0] >= b.bounds[0] and a.bounds[1] >= b.bounds[1] and a.bounds[2] <= b.bounds[2] \
            and a.bounds[3] <= b.bounds[3]
    marks = [c for c in parts if c is not letter and not inside(c, letter)
             and c.bounds[3] > sc.SC_H / 2]                                     # not the iota subscript
    marks = [c for c in marks if not any(o is not c and inside(c, o) for o in marks)]
    rims = [_rim(c, lean) for c in marks]
    moved = [[0.0, 0.0] for _ in marks]
    body = _rim(letter, lean)

    def beside(k):                                               # left of a capital, not over it
        return marks[k].bounds[1] < sc.SC_H - 20 and (marks[k].bounds[0] + marks[k].bounds[2]) / 2 < middle

    def near(i, j):
        a, b = rims[i] + moved[i], body if j is None else rims[j] + moved[j]
        return math.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1).min()) - 2 * r
    for _ in range(200):
        close = [(i, j) for i in range(len(marks)) for j in range(i + 1, len(marks)) if near(i, j) < gap]
        crowded = [i for i in range(len(marks)) if beside(i) and near(i, None) < gap - 3]
        if crowded:                                              # a mark against the letter moves out
            moved[crowded[0]][0] -= 2
            continue
        if not close:
            break
        i, j = close[0]
        a, b = ([v + moved[k][n % 2] for n, v in enumerate(marks[k].bounds)] for k in (i, j))
        if min(a[3], b[3]) - max(a[1], b[1]) > .3 * min(a[3] - a[1], b[3] - b[1]):         # side by side
            if beside(i) and beside(j):                          # beside a capital: the outer one moves out
                k, step = (i, -2) if a[0] + a[2] < b[0] + b[2] else (j, -2)
            else:                                                # over it: the smaller one (the tone) moves away
                k, o = (i, j) if abs(marks[i].area) < abs(marks[j].area) else (j, i)
                step = 2 if rims[k][:, 0].mean() + moved[k][0] > rims[o][:, 0].mean() + moved[o][0] else -2
                moved[k][1] += 1
            moved[k][0] += step
        else:
            moved[i if a[1] > b[1] else j][1] += 2
    if not any(dx or dy for dx, dy in moved):
        return path
    shift = {id(c): m for c, m in zip(marks, moved)}
    held = {}                                                    # the counters of a mark travel with it
    for c in (Path(c) for c in path.contours):
        outer = next((m for m in marks if inside(c, m)), None)
        held[len(held)] = (c, shift[id(outer)] if outer is not None else (0.0, 0.0))
    out = Path()
    for c, (dx, dy) in held.values():
        c.draw(TransformPen(PathPen(out), Transform(1, 0, 0, 1, dx, dy)))
    return out


def build(font, p, cap_name, style, mono=False):
    """-> dict(contours (upright, unshifted), shift, adv, sx) for the small capital of the glyph cap_name."""
    r = GROW[style]
    tan = kit.TAN if p.italic else 0.0
    glyf = font['glyf']
    cap = glyf[cap_name]
    adv0, lsb0 = font['hmtx'][cap_name]
    sy = (sc.SC_H - 2 * r) / CAP_H
    bounds = _draw(font, cap_name, Transform(1, 0, -tan, 1, tan * kit.SHEAR_Y, 0)).bounds
    w = bounds[2] - bounds[0]
    sx = sc.SX - 2 * r / w
    path = _draw(font, cap_name, Transform(sx, 0, -sx * tan, sy, sx * tan * kit.SHEAR_Y, r))
    lift = 0.0
    if mono:
        path, lift = _apart(path, r)
    path = _lowered(path, r, tan)
    narrow = path
    if _stacked(font, cap_name):
        path = _spread(path, r, tan)
    band = Path(path)
    band.stroke(2 * r, LineCap.BUTT_CAP, LineJoin.MITER_JOIN, MITER)
    band.convertConicsToQuads()
    grown = op(path, band, PathOp.UNION, clockwise=True)
    if abs(grown.area) < .5 * abs(path.area):    # skia can lose the union to a sub-unit segment: simplify the band
        grown = op(path, simplify(band), PathOp.UNION, clockwise=True)
    cs = contours_of(grown)
    if mono:                                    # the cell is fixed: the small capital keeps the capital's centre
        cx = (bounds[0] + bounds[2]) / 2
        shift = (1 - sx) * cx
        if path is not narrow:                   # accents pushed out to the left: the letter gives way to the right
            old, new = (np.concatenate([_rim(Path(c), tan) for c in q.contours])[:, 0] for q in (narrow, path))
            short = max(old.min() - new.min(), CELL_LEFT - (new.min() - r + shift))
            shift += float(np.clip(short, 0, max(0.0, CELL_RIGHT - (new.max() + r + shift))))
        return dict(contours=cs, shift=shift, adv=adv0, sx=sx, offset=0, lift=lift)
    zl, zr, dl, dr = sc.measure(flatten(cs))
    # sidebearings of the capital, in the upright design, then as for a small capital (sc.small)
    if p.italic:
        white = adv0 - w
        hl0 = hr0 = white / 2
    else:
        hl0, hr0 = lsb0, adv0 - (lsb0 + w)
    hl, hr = hl0 * sc.SX + sc.TRACK, hr0 * sc.SX + sc.TRACK
    mdl = sc.hand(p, 'h')
    tl, tr = mdl[1] + mdl[4] + mdl[6], mdl[2] + mdl[3] - mdl[5] + mdl[7]
    nl = hl + float(np.clip(sc.BLEND * (tl - dl - hl), -sc.LIMIT, sc.LIMIT))
    nr = hr + float(np.clip(sc.BLEND * (tr - dr - hr), -sc.LIMIT, sc.LIMIT))
    if abs(dl - dr) < 2.5:
        d = ((nl - hl) + (nr - hr)) / 2
        nl, nr = hl + d, hr + d
    nl, nr = max(nl, min(hl, 14)), max(nr, min(hr, 14))
    return dict(contours=cs, shift=nl - zl, adv=int(round(nl + (zr - zl) + nr)), sx=sx,
                offset=sc.ITALIC_OFFSET if p.italic else 0)


def make_glyph(p, info):
    off = info['shift'] + info['offset']
    cs = kit.finish(p, SimpleNamespace(contours=lambda: info['contours']), off)
    return kit.ttglyph([c for c in cs if _extent(c) > 8.0])         # no slivers left by the sheared or rounded outline


def add_glyphs(font, p, style, have, mono=False):
    """Add the glyphs; returns ({lowercase cp: sc glyph name}, {sc glyph name: (capital glyph name, info)})."""
    cmap = font.getBestCmap()
    glyf = font['glyf']
    plan = targets(font, have)
    made, info = {}, {}
    new = []

    def put(name, cap_name):
        data = build(font, p, cap_name, style, mono)
        info[name] = (cap_name, data)
        if name not in glyf.glyphs:
            g = make_glyph(p, data)
            glyf[name] = g
            g.recalcBounds(glyf)
            font['hmtx'][name] = (data['adv'], getattr(g, 'xMin', 0))
            new.append(name)

    for cp, (canon, cap) in plan.items():
        name = cmap[canon] + '.sc'
        made[cp] = name
        if canon in have or name in info:       # an alias of a hand-drawn small capital (ſ -> s.sc), or made already
            continue
        put(name, cmap[cap])
    if 0x130 in cmap:                           # İ: the small capital of the Turkish i (see scfont.add_gsub)
        put(cmap[0x130] + '.sc', cmap[0x130])
    order = list(dict.fromkeys(font.getGlyphOrder() + new))
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    font['maxp'].numGlyphs = len(order)
    if 'GDEF' in font and font['GDEF'].table.GlyphClassDef:
        for name in new:
            font['GDEF'].table.GlyphClassDef.classDefs[name] = 1
    return made, info


def move_anchors(font, p, info):
    """Base-to-mark anchors of the generated small capitals, carried from their capitals. Only for glyphs the
    mark lookups do not know yet (so it can run again after the Cyrillic layout, which adds anchors later)."""
    tan = kit.TAN if p.italic else 0.0
    lookups = []
    for look in font['GPOS'].table.LookupList.Lookup:
        t, subs = look.LookupType, look.SubTable
        if t == 9:
            t, subs = subs[0].ExtensionLookupType, [x.ExtSubTable for x in subs]
        if t == 4:
            lookups += subs
    import copy
    added = 0
    for st in lookups:
        cover, array = st.BaseCoverage.glyphs, st.BaseArray.BaseRecord
        for name, (cap, data) in info.items():
            if cap not in cover or name in cover:
                continue
            record = copy.deepcopy(array[cover.index(cap)])
            for anchor in record.BaseAnchor:
                if anchor is None:
                    continue
                x, y = anchor.XCoordinate, anchor.YCoordinate
                yy = y - (CAP_H - sc.SC_H) if y > 300 else y
                if y > CAP_H + 100:                     # above a stack that was moved apart
                    yy += data.get('lift', 0)
                xu = data['sx'] * (x - tan * (y - kit.SHEAR_Y)) + data['shift']
                anchor.XCoordinate = int(round(xu + (yy - kit.SHEAR_Y) * tan + data['offset']))
                anchor.YCoordinate = int(round(yy))
            cover.append(name)
            array.append(record)
            added += 1
        st.BaseCoverage.glyphs = cover
        st.BaseArray.BaseCount = len(array)
    return added
