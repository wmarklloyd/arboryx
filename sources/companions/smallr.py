"""U+0280, U+0281 and U+0299 from the font's own small capitals.

The traced drawings had a thin wall across the bowl and, on the R, uneven feet. They are now the small capital
R and B reduced to x-height (the inverted R is that R upside down), with their spacing reduced to match
(Mono keeps the cell).

The same pass clears other leftovers of the tracing: the wall in the R of (R) and the P of (P) (their letters
are now the small capitals), the circled A that ran into its ring in Mono Bold, and the white slivers at the
stem joint of the bold beta, kappa and their kin. Needs the .sc glyphs, so it runs after they are made."""
import math
import unicodedata
from array import array

from fontTools.misc.transform import Transform
from pathops import Path, PathOp, op

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates


def _put(font, name, source, flip=False):
    glyf, glyphs, hmtx = font['glyf'], font.getGlyphSet(), font['hmtx']
    height = font['OS/2'].sxHeight
    s = height / glyf[source].yMax
    slant = math.tan(math.radians(-font['post'].italicAngle))
    if font['post'].isFixedPitch:                 # the cell stays; the reduced drawing is centred in it
        advance = hmtx[name][0]
        dx = advance * (1 - s) / 2
    else:                                         # the small capital's own spacing, reduced
        advance = round(s * hmtx[source][0])
        dx = 0
    yx, sy, dy = 0, s, 0
    if flip:                                      # upside down, then leaning forward again in the italics
        yx, sy, dy = -2 * slant * s, -s, height
        dx += slant * height
    outline = DecomposingRecordingPen(glyphs)
    glyphs[source].draw(outline)
    tt = TTGlyphPen(None)
    pen = ReverseContourPen(tt) if flip else tt          # a mirror image turns the contours round
    outline.replay(TransformPen(pen, (s, 0, yx, sy, dx, dy)))
    glyph = tt.glyph()
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    hmtx[name] = (advance, glyph.xMin)


def _recordings(font, name):
    """The contours of a glyph, each as a recording, largest first, with their bounds."""
    outline = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(outline)
    parts = []
    for operator, args in outline.value:
        if operator == 'moveTo':
            parts.append(RecordingPen())
        parts[-1].value.append((operator, args))
    out = []
    for part in parts:
        bounds = BoundsPen(None)
        part.replay(bounds)
        out.append((bounds.bounds, part))
    return sorted(out, key=lambda p: (p[0][2] - p[0][0]) * (p[0][3] - p[0][1]), reverse=True)


def _circled(font, name, letter):
    """The ring of the copyright sign (clean in every face) with a small capital centred in it."""
    glyf = font['glyf']
    ring = _recordings(font, 'copyright')[:2]
    x0, y0, x1, y1 = ring[1][0]                                   # the inside of the ring
    source = glyf[letter]
    s = min(0.58 * (y1 - y0) / (source.yMax - source.yMin), 0.66 * (x1 - x0) / (source.xMax - source.xMin))
    dx = (x0 + x1) / 2 - s * (source.xMin + source.xMax) / 2
    dy = (y0 + y1) / 2 - s * (source.yMin + source.yMax) / 2
    tt = TTGlyphPen(None)
    for _, part in ring:
        part.replay(tt)
    outline = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[letter].draw(outline)
    outline.replay(TransformPen(tt, (s, 0, 0, s, dx, dy)))
    glyph = tt.glyph()
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    font['hmtx'][name] = (font['hmtx']['copyright'][0], glyph.xMin)


def _slivers(font, name):
    """Drop counters thinner than 9 units and shorter than 200 round: tracing left them at a stem joint."""
    glyf, kept, dropped = font['glyf'], [], 0
    for bounds, part in _recordings(font, name):
        points = [p for _, args in part.value for p in args]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2
        round_ = sum(math.dist(a, b) for a, b in zip(points, points[1:] + points[:1]))
        if area > 0 and round_ < 200 and 2 * area / round_ < 9:
            dropped += 1
        else:
            kept.append(part)
    if not dropped:
        return False
    tt = TTGlyphPen(None)
    for part in kept:
        part.replay(tt)
    glyph = tt.glyph()
    glyph.recalcBounds(glyf)
    glyf[name] = glyph
    font['hmtx'][name] = (font['hmtx'][name][0], glyph.xMin)
    return True


def _waist(font, name):
    """The lower counter of the light beta had a jagged step where its top met the stem. Join the top of the
    bowl to the straight stem edge with one curve. True if the step was there."""
    glyf = font['glyf']
    glyph = glyf[name]
    slant = math.tan(math.radians(-font['post'].italicAngle))
    contours, start = [], 0
    for end in glyph.endPtsOfContours:
        contours.append([((glyph.coordinates[i][0], glyph.coordinates[i][1]), glyph.flags[i] & 1)
                         for i in range(start, end + 1)])
        start = end + 1

    def area(c):
        return sum(a[0][0] * b[0][1] - b[0][0] * a[0][1] for a, b in zip(c, c[1:] + c[:1])) / 2
    counters = [k for k, c in enumerate(contours) if area(c) > 0]
    if not counters:
        return False
    k = min(counters, key=lambda k: min(p[1] for p, _ in contours[k]))          # the lower one
    c = contours[k]
    upright = [(p[0] - slant * p[1], p[1]) for p, _ in c]
    x0, x1 = min(x for x, _ in upright), max(x for x, _ in upright)
    y0, y1 = min(y for _, y in upright), max(y for _, y in upright)
    w, h, n = x1 - x0, y1 - y0, len(c)
    top = max((i for i in range(n) if c[i][1] and upright[i][0] > x0 + 0.4 * w), key=lambda i: upright[i][1])
    low = [i for i in range(n) if c[i][1] and y0 + 0.2 * h < upright[i][1] < y0 + 0.62 * h
           and upright[i][0] < x0 + 0.3 * w]
    if not low:
        return False
    edge = min(upright[i][0] for i in low)
    stem = max((i for i in low if upright[i][0] <= edge + 4), key=lambda i: upright[i][1])
    for step in (1, -1):                              # the way from the top to the stem that keeps to the left
        path, i = [top], top
        while i != stem:
            i = (i + step) % n
            path.append(i)
        if all(upright[j][0] <= upright[top][0] + 5 for j in path):
            break
    else:
        return False
    heights = [upright[j][1] for j in path]
    if all(b <= a + 3 for a, b in zip(heights, heights[1:])):
        return False                                  # it only falls: no step
    y_top = upright[top][1]
    control = ((round(edge + slant * y_top), round(y_top)), 0)
    rest, i = [], stem
    while i != top:
        i = (i + step) % n
        rest.append(c[i])
    ring = [c[top], control] + [c[stem]] + rest[:-1]
    contours[k] = ring if step == 1 else ring[::-1]
    flat = [p for con in contours for p in con]
    glyph.coordinates = GlyphCoordinates([p for p, _ in flat])
    glyph.flags = array('B', [on for _, on in flat])
    ends, total = [], 0
    for con in contours:
        total += len(con)
        ends.append(total - 1)
    glyph.endPtsOfContours = ends
    glyph.recalcBounds(glyf)
    return True


OPEN = 18          # units taken from each stroke of the dense small capitals of the Mono Bolds


def _letter(glyph, glyf):
    """(index, contours) of a glyph's largest contour, the letter under any accents."""
    rec = RecordingPen()
    glyph.draw(rec, glyf)
    contours, cur = [], []
    for op_, pts in rec.value:
        cur.append((op_, pts))
        if op_ in ('closePath', 'endPath'):
            contours.append(cur)
            cur = []

    def size(c):
        xs = [p[0] for _, pts in c for p in pts if p]
        ys = [p[1] for _, pts in c for p in pts if p]
        return (max(xs) - min(xs)) * (max(ys) - min(ys))
    return max(range(len(contours)), key=lambda i: size(contours[i])), contours


def _replay(contour, pen):
    for op_, pts in contour:
        getattr(pen, op_)(*pts)


def _rewrite(font, name, contours):
    pen = TTGlyphPen(None)
    for c in contours:
        _replay(c, pen)
    glyph = pen.glyph()
    glyph.recalcBounds(font['glyf'])
    font['glyf'][name] = glyph
    font['hmtx'][name] = (font['hmtx'][name][0], glyph.xMin)


def _open_dense(font):
    """Mono Bold and Bold Italic: the M and N small capitals had openings a few units wide, and the Greek mu and
    the turned m were solid blots. The mu and the turned m become the m's own small capital (the latter turned
    over); then every M and N shape loses OPEN units of each stroke, sideways only, so heights stay."""
    if not (font['post'].isFixedPitch and font['OS/2'].usWeightClass >= 700):
        return []
    glyf, cmap = font['glyf'], font.getBestCmap()
    if 'm.sc' not in glyf:
        return []
    i, m = _letter(glyf['m.sc'], glyf)
    box = RecordingPen()
    _replay(m[i], box)
    pts = [p for _, ps in box.value for p in ps if p]
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    for name, turn in (('uni03BC.sc', False), ('uni026F.sc', True)):
        if name not in glyf:
            continue
        pen = RecordingPen()
        _replay(m[i], TransformPen(pen, Transform(-1, 0, 0, -1, 2 * cx, 560)) if turn else pen)
        _rewrite(font, name, [pen.value])
    wanted = {'m.sc', 'n.sc', 'uni03BC.sc', 'uni043C.sc', 'uni026F.sc'}
    for cp, name in cmap.items():
        if unicodedata.normalize('NFD', chr(cp))[0] in 'mn' and name + '.sc' in glyf:
            wanted.add(name + '.sc')
    names = sorted(n for n in wanted if n in glyf)
    for name in names:
        i, contours = _letter(glyf[name], glyf)
        thin = Path()
        _replay(contours[i], thin.getPen())
        for dx in range(1, OPEN + 1):           # swept a unit at a time, so a crotch stays one point, not two
            b = Path()
            _replay(contours[i], TransformPen(b.getPen(), Transform(1, 0, 0, 1, dx, 0)))
            thin = op(thin, b, PathOp.INTERSECTION, clockwise=True)
        rec = RecordingPen()
        thin.draw(TransformPen(rec, Transform(1, 0, 0, 1, -OPEN / 2, 0)))
        contours[i] = rec.value
        _rewrite(font, name, contours)
    return names


def _flank(font, name):
    """The beta's stem swelled outward at the waist, on the side away from the bowls. Make that stretch of the
    stem's edge the straight line the rest of it is. True if there was a swelling."""
    glyf = font['glyf']
    glyph = glyf[name]
    slant = math.tan(math.radians(-font['post'].italicAngle))
    contours, start = [], 0
    for end in glyph.endPtsOfContours:
        contours.append([((glyph.coordinates[i][0], glyph.coordinates[i][1]), glyph.flags[i] & 1)
                         for i in range(start, end + 1)])
        start = end + 1
    k = max(range(len(contours)), key=lambda i: (max(p[0] for p, _ in contours[i]) - min(p[0] for p, _ in contours[i]))
            * (max(p[1] for p, _ in contours[i]) - min(p[1] for p, _ in contours[i])))
    c = contours[k]
    n = len(c)
    upright = [p[0] - slant * p[1] for p, _ in c]
    bottom = min(p[1] for p, _ in c)
    edge = min(upright[i] for i in range(n) if c[i][1] and c[i][0][1] <= bottom + 6)     # the foot of the stem
    out = [i for i in range(n) if upright[i] < edge - 3 and c[i][0][1] > bottom + 40]
    if not out:
        return False
    on_edge = lambda i: upright[i] <= edge + 5
    first = last = min(out, key=lambda i: upright[i])
    while on_edge((first - 1) % n) and (first - 1) % n != last:
        first = (first - 1) % n
    while on_edge((last + 1) % n) and (last + 1) % n != first:
        last = (last + 1) % n
    while not c[first][1]:                  # the stretch ends on points of the curve, not on controls
        first = (first + 1) % n
    while not c[last][1]:
        last = (last - 1) % n
    drop = set()
    i = (first + 1) % n
    while i != last:
        drop.add(i)
        i = (i + 1) % n
    if not drop:
        return False
    contours[k] = [c[i] for i in range(n) if i not in drop]
    flat = [p for con in contours for p in con]
    glyph.coordinates = GlyphCoordinates([p for p, _ in flat])
    glyph.flags = array('B', [on for _, on in flat])
    ends, total = [], 0
    for con in contours:
        total += len(con)
        ends.append(total - 1)
    glyph.endPtsOfContours = ends
    glyph.recalcBounds(glyf)
    font['hmtx'][name] = (font['hmtx'][name][0], glyph.xMin)
    return True


def apply(font):
    """Replace the glyphs in place; returns the names changed."""
    cmap = font.getBestCmap()
    r, turned, b = cmap[0x280], cmap[0x281], cmap[0x299]
    _put(font, r, 'r.sc')
    _put(font, turned, 'r.sc', flip=True)
    _put(font, b, 'b.sc')
    names = [r, turned, b]
    for name, letter in (('registered', 'r.sc'), (cmap[0x2117], 'p.sc'), (cmap[0x24B6], 'a.sc')):
        _circled(font, name, letter)
        names.append(name)
    for name in ('beta', 'kappa', 'uni03D0', 'uniA7B5'):
        if name in font['glyf'] and _slivers(font, name):
            names.append(name)
    for name in ('beta', 'uni03D0', 'uniA7B5'):
        if name in font['glyf'] and _waist(font, name) and name not in names:
            names.append(name)
    for name in ('beta', 'uni03D0', 'uniA7B5'):
        if name in font['glyf'] and _flank(font, name) and name not in names:
            names.append(name)
    names += [n for n in _open_dense(font) if n not in names]
    return names
