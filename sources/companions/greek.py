"""Stacked Greek accents, rebuilt from the font's own letters and marks (2026-12-05).

The base fonts were drawn on a grid that ends at y = 1020, and accents stacked on polytonic letters
ran past it: they were sliced flat, some leaving the cut piece below the baseline. Here those letters
are put together again from outlines the font already has, laid out as Noto Serif and Times set them:

  lowercase  breathing and acute or grave side by side; circumflex (perispomeni) above the breathing
  capitals   breathing, acute and grave to the left of the letter, the circumflex above the breathing

The letter is the font's own plain letter and the marks are cut from its single-mark letters, so no
outline is drawn here. Proportional capitals grow to the left by what the accents need. Mono capitals
stay on the cell: the letter is narrowed and its upright strokes are thickened again, to the full
stem in the light faces and part of the way in the bold ones, whose counters would otherwise close.

In the bold base fonts the iota subscript of the eta ran into the long leg and could not be seen;
those twelve letters get the alpha's iota, hung below the eta.

redraw(font, mono, p) rewrites the glyphs of a font in place and returns their names.
"""
import math
import unicodedata as ud

import kit
import numpy as np
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

LOWER = 'αεηιουω'
CAPS = 'ΑΕΗΙΟΡΥΩ'
BREATHING = {0x313: 'psili', 0x314: 'dasia'}
ACCENT = {0x300: 'varia', 0x301: 'oxia'}
PERISPOMENI = 0x342
YPOGEGRAMMENI = 0x345
SOURCE = {'psili': 0x1F00, 'dasia': 0x1F01, 'varia': 0x1F70, 'oxia': 0x1F71, 'perispomeni': 0x1FB6}
SINGLE = dict(zip(LOWER, (0x1F00, 0x1F10, 0x1F20, 0x1F30, 0x1F40, 0x1F50, 0x1F60)))   # with smooth breathing
IOTA = {'α': 0x1FB3, 'η': 0x1FC3, 'ω': 0x1FF3, 'Α': 0x1FBC, 'Η': 0x1FCC, 'Ω': 0x1FFC}
# etas with iota subscript that are not rebuilt below -> the same letter without the iota
BARE = {0x1F90: 0x1F20, 0x1F91: 0x1F21, 0x1FC2: 0x1F74, 0x1FC3: 0x3B7, 0x1FC4: 0x1F75, 0x1FC7: 0x1FC6}
IOTA_CLEAR = 38                 # white between a hung iota and the eta's long leg
CELL = 573
MONO_EDGE = 10                  # least white at either side of a Mono capital with accents
CEILING = 1010
LEAST_AIR = 16                  # least white between a lowercase letter and its accents


def targets(cmap):
    """code point -> (base letter, set of combining marks) of every letter rebuilt here."""
    out = {}
    for cp in sorted(cmap):
        if not (0x386 <= cp <= 0x38F or 0x1F00 <= cp <= 0x1FFF):
            continue
        nfd = ud.normalize('NFD', chr(cp))
        base, marks = nfd[0], {ord(c) for c in nfd[1:]}
        breathing = marks & set(BREATHING)
        accent = marks & set(ACCENT)
        if marks & {0x304, 0x306, 0x308}:
            continue
        if base in LOWER and breathing and (accent or PERISPOMENI in marks):
            out[cp] = base, marks
        elif base in CAPS and (breathing or accent):
            out[cp] = base, marks
    return out


# --- contours: (points, flags) of a TrueType glyph, handled upright (italic lean taken out) --------

def read(font, cp, lean):
    glyph = font['glyf'][font.getBestCmap()[cp]]
    pts, ends, flags = glyph.getCoordinates(font['glyf'])
    out, start = [], 0
    for e in ends:
        out.append(([(x - lean * (y - kit.SHEAR_Y), y) for x, y in pts[start:e + 1]],
                    [f & 1 for f in flags[start:e + 1]]))
        start = e + 1
    return out


def box(contours):
    xs = [x for c in contours for x, _ in c[0]]
    ys = [y for c in contours for _, y in c[0]]
    return min(xs), min(ys), max(xs), max(ys)


def moved(contours, dx=0.0, dy=0.0):
    return [([(x + dx, y + dy) for x, y in pts], f) for pts, f in contours]


def narrowed(contours, k, tall=1.0):
    """Scaled sideways by k and upwards by `tall`, about the middle of its own box."""
    x0, y0, x1, y1 = box(contours)
    c, m = (x0 + x1) / 2, (y0 + y1) / 2
    return [([(c + (x - c) * k, m + (y - m) * tall) for x, y in pts], f) for pts, f in contours]


def partner(parts, p, accent, k):
    """The acute or grave that stands beside a breathing: steeper and taller than alone, so that it
    matches the breathing in size and colour."""
    return narrowed(parts.mark[ACCENT[accent]], k, p.v(1.06, 1.2, 1.06, 1.2))


def flatten(contour, steps=10):
    pts, flags = contour
    full = []
    n = len(pts)
    for i in range(n):                                   # make the implied on-curve points explicit
        full.append((pts[i], flags[i]))
        j = (i + 1) % n
        if not flags[i] and not flags[j]:
            full.append((((pts[i][0] + pts[j][0]) / 2, (pts[i][1] + pts[j][1]) / 2), 1))
    first = next(i for i, (_, f) in enumerate(full) if f)
    full = full[first:] + full[:first]
    line = [full[0][0]]
    i, n = 1, len(full)
    while i <= n:
        q, f = full[i % n]
        if f:
            line.append(q)
            i += 1
            continue
        a, b = line[-1], full[(i + 1) % n][0]
        for s in range(1, steps + 1):
            t = s / steps
            line.append(tuple((1 - t) ** 2 * a[k] + 2 * t * (1 - t) * q[k] + t * t * b[k] for k in (0, 1)))
        i += 2
    return line


def edges(contours):
    """The outline as straight pieces (ax, ay, bx, by)."""
    out = []
    for c in contours:
        line = np.array(flatten(c), float)
        out.append(np.hstack([line[:-1], line[1:]]))
    return np.vstack(out).T


def spans(e, y):
    """x of every crossing of the pieces `e` with the row y."""
    ax, ay, bx, by = e
    m = ((ay <= y) & (y < by)) | ((by <= y) & (y < ay))
    return ax[m] + (y - ay[m]) * (bx[m] - ax[m]) / (by[m] - ay[m])


def clearance(left, right, pad=0, above=None):
    """Least horizontal white between `left` and `right`, over the rows of `left`, each row of it also
    held against the rows of `right` within `pad`. Rows over the top of `right` count as `above`."""
    _, y0, _, y1 = box(left)
    top = box(right)[3]
    a, b = edges(left), edges(right)
    near = {}
    best = None
    for y in range(int(y0) + 1, int(y1) + 1, 3):
        mine = spans(a, y + .37)
        if not mine.size:
            continue
        theirs = None
        for d in range(-pad, pad + 1, 6) if pad else (0,):
            row = y + d + .37
            if above is not None:
                row = min(row, top - 14)
            if row not in near:
                x = spans(b, row)
                near[row] = x.min() if x.size else None
            if near[row] is not None:
                theirs = near[row] if theirs is None else min(theirs, near[row])
        if theirs is not None:
            w = theirs - mine.max()
            best = w if best is None else min(best, w)
    return best


# --- writing --------------------------------------------------------------------------------------

def to_glyph(font, contours, lean):
    g = Glyph()
    g.numberOfContours = len(contours)
    pts, flags, ends = [], bytearray(), []
    for p, f in contours:
        pts += [(int(round(x + lean * (y - kit.SHEAR_Y))), int(round(y))) for x, y in p]
        flags += bytes(f)
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(font['glyf'])
    return g


def _outward(a, b):
    """x of the unit normal pointing out of the ink beside the step a -> b (TrueType direction)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return -dy / math.hypot(dx, dy) if dx or dy else None


def _knots(pts, near=5.0, span=9.0):
    """The points of a contour in runs: those a few units apart (the traced corners) stay together."""
    n = len(pts)
    start = next((i for i in range(n) if math.dist(pts[i - 1], pts[i]) >= near), 0)
    runs = []
    for s in range(n):
        i = (start + s) % n
        if runs and math.dist(pts[i], pts[runs[-1][-1]]) < near and math.dist(pts[i], pts[runs[-1][0]]) < span:
            runs[-1].append(i)
        else:
            runs.append([i])
    return runs


def thickened(contour, by):
    """Every upright edge moved `by` out of the ink, level edges left where they are. A corner follows
    the more upright of its two edges, and moves in one piece, so that it keeps its drawing."""
    pts, flags = contour
    n = len(pts)
    out = list(pts)
    for run in _knots(pts):
        a, b = run[0], run[-1]
        before = next((v for s in range(1, n) if (v := _outward(pts[(a - s) % n], pts[a])) is not None), 0)
        after = next((v for s in range(1, n) if (v := _outward(pts[b], pts[(b + s) % n])) is not None), 0)
        if before * after >= 0:
            nx = max(before, after, key=abs)
        else:
            nx = before + after
        for i in run:
            out[i] = pts[i][0] + by * nx, pts[i][1]
    return out, flags


def _folds(pts, flags, i):
    """Whether the point i is a nick: the control of a curve under three units long that hooks back,
    or the tip of a straight spur that short."""
    c, near = pts[i], (i - 1, (i + 1) % len(pts))
    if flags[i] and not all(flags[j] for j in near):
        return False
    a, b = (pts[j] if flags[j] else ((pts[j][0] + c[0]) / 2, (pts[j][1] + c[1]) / 2) for j in near)
    u, v = (a[0] - c[0], a[1] - c[1]), (b[0] - c[0], b[1] - c[1])
    if u[0] * v[0] + u[1] * v[1] <= 0:
        return False
    if flags[i]:
        return u[0] * v[1] == u[1] * v[0] and min(math.hypot(*u), math.hypot(*v)) < 3
    return math.dist(a, b) < 3


def rounded(contour):
    """The contour on whole units, without points that fall on the one before them and without the
    tiny folds that rounding leaves."""
    pts = [(int(round(x)), int(round(y))) for x, y in contour[0]]
    flags = list(contour[1])
    i = 0
    while i < len(pts) and len(pts) > 2:
        if pts[i] == pts[i - 1]:
            drop = i if not flags[i] or flags[i - 1] else (i - 1) % len(pts)       # keep the on-curve one
            del pts[drop], flags[drop]
            i = 0
        elif _folds(pts, flags, i):
            del pts[i], flags[i]
            i = 0
        else:
            i += 1
    return pts, flags


def condensed(contours, target, stem, back):
    """The letter at the width `target`: scaled sideways, then thickened sideways by the share `back`
    of what the scaling took from a stem (all of it in a light face; less in a bold one, whose
    counters would otherwise close). Its right edge stays put."""
    x0, _, x1, _ = box(contours)
    k = (target - back * stem) / (x1 - x0 - back * stem)
    grow = back * stem * (1 - k) / 2
    shrunk = [([(x1 - grow + (x - x1) * k, y) for x, y in pts], f) for pts, f in contours]
    return [rounded(thickened(c, grow)) for c in shrunk], lambda x: x1 - grow + (x - x1) * k


# --- the eta whose iota subscript was lost -------------------------------------------------------

def fused(font, lean):
    """Whether the eta's iota subscript is one outline with its long leg, where it cannot be seen,
    as the bold base fonts drew it."""
    return not any(box([c])[3] < 0 for c in read(font, IOTA['η'], lean))


def hung(font, lean, body):
    """`body`, an eta with or without marks above, with the alpha's iota hung below it, a little
    narrower and well clear of the long leg."""
    iota = [c for c in read(font, IOTA['α'], lean) if box([c])[3] < 0]
    assert len(iota) == 1
    leg = min(spans(edges(body), -120.3))
    iota = narrowed(iota, .9)
    return body + moved(iota, leg - IOTA_CLEAR - box(iota)[2], -6)


# --- layout ---------------------------------------------------------------------------------------

class Parts:
    def __init__(self, font, lean):
        self.font, self.lean = font, lean
        self.mark = {}
        for name, cp in SOURCE.items():
            above = [c for c in read(font, cp, lean) if box([c])[1] > 540]
            assert len(above) == 1, (name, len(above))
            self.mark[name] = above
        # where each lowercase letter carries its single breathing, from its left edge
        self.centre = {}
        for ch, cp in SINGLE.items():
            whole = read(font, cp, lean)
            mark = [c for c in whole if box([c])[1] > 540]
            body = [c for c in whole if box([c])[1] <= 540]
            assert len(mark) == 1, (ch, len(mark))
            x0, _, x1, _ = box(mark)
            self.centre[ch] = (x0 + x1) / 2 - box(body)[0]

    def letter(self, ch):
        return read(self.font, ord(ch), self.lean)

    def iota(self, ch):
        """The iota subscript of a letter, in the coordinates of the plain letter."""
        whole = read(self.font, IOTA[ch], self.lean)
        under = [c for c in whole if box([c])[3] < 0 and box([c])[1] > -300]
        body = [c for c in whole if box([c])[3] >= 0]
        assert len(under) == 1, (ch, len(under))
        return moved(under, box(self.letter(ch))[0] - box(body)[0])


def _beside(left, right, gap):
    """`right` moved so that it stands `gap` after `left`, their outer box centred on 0."""
    right = moved(right, box(left)[2] + 200 - box(right)[0])
    right = moved(right, gap - clearance(left, right, pad=6))
    x0 = box(left)[0]
    x1 = box(right)[2]
    return moved(left, -(x0 + x1) / 2), moved(right, -(x0 + x1) / 2)


def above(upper, lower):
    """Least upright white between `upper` and `lower`, over the columns they share."""
    def turned(c):
        return [([(y, x) for x, y in pts], f) for pts, f in c]
    return clearance(turned(lower), turned(upper))


def lowercase(parts, p, ch, marks):
    body = parts.letter(ch)
    x = box(body)[0] + parts.centre[ch]
    if YPOGEGRAMMENI in marks:
        if ch == 'η' and fused(parts.font, parts.lean):
            body = hung(parts.font, parts.lean, body)
        else:
            whole = read(parts.font, IOTA[ch], parts.lean)
            body = moved(whole, box(body)[0] - box([c for c in whole if box([c])[3] >= 0])[0])
    breathing = parts.mark[BREATHING[min(marks & set(BREATHING))]]
    if PERISPOMENI in marks:
        bx0, _, bx1, by1 = box(breathing)
        low = moved(breathing, x - (bx0 + bx1) / 2)
        top = parts.mark['perispomeni']
        tx0, ty0, tx1, _ = box(top)
        top = moved(top, x - (tx0 + tx1) / 2, by1 + p.v(36, 30, 34, 28) - ty0)
        group = low + top
    else:
        accent = partner(parts, p, min(marks & set(ACCENT)), p.v(.84, .92, .84, .92))
        _, by0, _, by1 = box(breathing)
        _, ay0, _, ay1 = box(accent)
        accent = moved(accent, 0, (by0 + by1) / 2 + 18 - (ay0 + ay1) / 2)
        low, accent = _beside(breathing, accent, p.v(20, 22, 20, 22))
        group = moved(low + accent, x)
    air = above(group, body)
    if air is not None and air < LEAST_AIR:
        group = moved(group, 0, LEAST_AIR - air)
    assert box(group)[3] <= CEILING, (ch, box(group))
    return body + group


def capital_marks(parts, p, mono, marks):
    """The accent group of a capital, at its final height."""
    breathing = min(marks & set(BREATHING), default=None)
    accent = min(marks & set(ACCENT), default=None)
    if breathing is None:
        a = parts.mark[ACCENT[accent]]
        if mono:
            a = narrowed(a, .8)
        return moved(a, 0, p.v(742, 756, 742, 756) - box(a)[3]), None
    low = parts.mark[BREATHING[breathing]]
    if mono and (accent or PERISPOMENI in marks):
        low = narrowed(low, p.v(.88, .76, .88, .76))
    if PERISPOMENI in marks:
        high = narrowed(parts.mark['perispomeni'], p.v(.74, .66, .74, .66) if mono else .82)
        high = moved(high, 0, p.v(822, 860, 822, 860) - box(high)[3])
        low = moved(low, 0, box(high)[1] - p.v(28, 26, 28, 26) - box(low)[3])
        x0, _, x1, _ = box(low)
        hx0, _, hx1, _ = box(high)
        high = moved(high, (x0 + x1) / 2 - (hx0 + hx1) / 2)
        return low, high
    low = moved(low, 0, p.v(730, 766, 730, 766) - box(low)[3])
    if accent is None:
        return low, None
    grave = accent == 0x300
    if mono:                                      # an italic grave narrowed as far as the acute stands upright
        k = p.v(.64, .6, .76, .72) if grave else p.v(.64, .6, .64, .6)
    else:
        k = p.v(.84, .92, .84, .92)
    a = partner(parts, p, accent, k)
    _, by0, _, by1 = box(low)
    _, ay0, _, ay1 = box(a)
    lift = 60 if mono and grave else 0            # in the cell a low grave would push the letter narrow
    a = moved(a, 0, (by0 + by1) / 2 + 18 + lift - (ay0 + ay1) / 2)
    low, a = _beside(low, a, p.v(18, 16, 18, 16) if mono else p.v(22, 22, 22, 22))
    return low + a, None


def place(p, mono, body, low, high):
    """The accent group moved up against the left side of the letter."""
    group = low + (high or [])
    gap = p.v(30, 26, 30, 26) if mono else p.v(44, 42, 44, 42)
    group = moved(group, box(body)[0] - 100 - box(group)[2])
    low, high = group[:len(low)], group[len(low):]
    push = clearance(low, body, pad=24, above=True) - gap
    top = spans(edges(body), box(body)[3] - 14).min()      # left edge of the letter at its top
    over = 150 if mono else 40                            # how far a circumflex may stand over it
    if high:
        h = clearance(high, body, pad=18)                 # only rows it shares with the letter
        if h is not None:
            push = min(push, h - gap)
        push = min(push, top + over - box(high)[2])
    push = min(push, top + 24 - box(low)[2])
    return moved(low + high, push)


def capital(parts, p, mono, ch, marks, lsb_room):
    """(contours, advance change, map of an upright x on the plain letter to the new glyph)."""
    body = parts.letter(ch)
    low, high = capital_marks(parts, p, mono, marks)
    iota = parts.iota(ch) if YPOGEGRAMMENI in marks else []
    group = place(p, mono, body, low, high)
    lean = parts.lean

    def inked_left(c):                                    # left edge of the leaning outline
        return min(x + lean * (y - kit.SHEAR_Y) for part in c for x, y in part[0])

    def inked_right(c):
        return max(x + lean * (y - kit.SHEAR_Y) for part in c for x, y in part[0])

    if not mono:
        # measured upright, so that in the italics the leaning marks keep clear of the letter before
        dx = max(0, int(round(lsb_room - box(group)[0])))
        return moved(body + group + iota, dx), dx, lambda x: x + dx
    squeeze = lambda x: x                                 # noqa: E731
    new, width_wanted = body, None
    for _ in range(8):
        width = max(inked_right(new), inked_right(group)) - min(inked_left(new), inked_left(group))
        spare = width - (CELL - 2 * MONO_EDGE)
        if spare <= .5:
            break
        x0, _, x1, _ = box(new)
        width_wanted = x1 - x0 - spare - 1                # always condensed from the letter as drawn
        new, squeeze = condensed(body, width_wanted, p.SC, p.v(.75, .3, .75, .3))
        group = place(p, mono, new, low, high)
    left = min(inked_left(new), inked_left(group))
    right = max(inked_right(new), inked_right(group))
    assert right - left <= CELL - 2 * MONO_EDGE + 2, (ch, right - left)
    dx = int(round((CELL - right - left) / 2))
    if iota:
        a, _, b, _ = box(iota)
        mid = (box(body)[0] + box(body)[2]) / 2
        iota = moved(iota, squeeze(mid) - mid)
    return moved(new + group + iota, dx), 0, lambda x: squeeze(x) + dx


def redraw(font, mono, p):
    """Rebuild every stacked Greek letter of a font; returns their glyph names."""
    lean = kit.TAN if p.italic else 0.0
    cmap = font.getBestCmap()
    parts = Parts(font, lean)
    todo = targets(cmap)
    new, anchors = {}, {}
    for cp, (ch, marks) in todo.items():
        name, plain = cmap[cp], cmap[ord(ch)]
        adv = font['hmtx'][plain][0]
        if ch in LOWER:
            new[name] = lowercase(parts, p, ch, marks), adv
        else:
            contours, grow, across = capital(parts, p, mono, ch, marks, p.v(62, 50, 62, 50))
            new[name] = contours, adv + grow
            anchors[name] = plain, across
    if fused(font, lean):
        for cp, bare in BARE.items():
            if cp in cmap and bare in cmap:
                new[cmap[cp]] = hung(font, lean, read(font, bare, lean)), font['hmtx'][cmap[bare]][0]
    for name, (contours, adv) in new.items():             # written only now: all parts were read first
        g = to_glyph(font, contours, lean)
        font['glyf'][name] = g
        font['hmtx'][name] = (adv, g.xMin)
    move_anchors(font, anchors, lean)
    return list(new), anchors


def move_anchors(font, anchors, lean):
    """Capitals that carry mark anchors take those of their plain letter, moved with the letter."""
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if not hasattr(sub, 'BaseCoverage'):
                continue
            covered = sub.BaseCoverage.glyphs
            for name, (plain, across) in anchors.items():
                if name not in covered or plain not in covered:
                    continue
                mine = sub.BaseArray.BaseRecord[covered.index(name)]
                theirs = sub.BaseArray.BaseRecord[covered.index(plain)]
                for a, b in zip(mine.BaseAnchor, theirs.BaseAnchor):
                    if a is None or b is None:
                        continue
                    s = lean * (b.YCoordinate - kit.SHEAR_Y)
                    a.XCoordinate = int(round(across(b.XCoordinate - s) + s))
                    a.YCoordinate = b.YCoordinate
