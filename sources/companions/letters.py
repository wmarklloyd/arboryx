"""a, c, B and C of the two Regulars, drawn from the companion faces' own drawings (2026-12-11).

The base Regulars' a, c, B and C were traced from distance fields: a lumpy head on the a, a spike at the B's
waist, plain cut terminals on c and C. They are replaced by the drawings the Bold, Italic and Bold Italic are made
from (lc.py, uc.py), at Regular weight, as the Q was. A, b, r, x and y are headline.py's.

Placement keeps the base letter's optical sidebearings (space.measure, the depth-limited white area per side):
the proportional advance changes by the difference in optical width, so its kerning still holds; the Mono letter
keeps the base letter's balance in the 573 cell. Every glyph holding the letter's contours (the accented forms,
found by headline.scan) takes the new letter; a-ogonek, c-cedilla and C-cedilla (with or without acute) join it
to their old tail. Mark anchors move by the shift of the ink's centre.

regular.py calls redraw() after headline.redraw() and move_anchors() on the finished font.
"""
import copy

import pathops
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

import kit
import headline
import space
from headline import shifted, tt_contours
from lc import LC
from uc import UC
from xkern import _edges

LETTERS = 'acBC'
CELL = 573


def _drawn(ch, mono):
    """The companion drawing at Regular weight, as TrueType contours (x as drawn)."""
    if mono:
        from mono import Mono
        from num import NUM
        from punct import PUNCT
        from latin import LATIN
        shape = Mono({**LC, **UC, **NUM, **PUNCT, **LATIN}).fit(kit.P('R', mono=True), ch)[0]
    else:
        shape = (LC if ch.islower() else UC)[ch](kit.P('R'))[0]
    g = kit.ttglyph(kit.finish(kit.P('R'), shape, 0))
    return g


def _measure(glyph, glyf, capital):
    return space.measure(_edges(glyph, glyf), capital)


def _placement(font, ch, new_glyph, mono):
    """(dx, advance, centre shift) for the new letter in the place of the base one."""
    glyf = font['glyf']
    base = font.getBestCmap()[ord(ch)]
    adv = font['hmtx'][base][0]
    zl, zr, dl, dr = _measure(glyf[base], glyf, ch.isupper())
    nl, nr, ndl, ndr = _measure(new_glyph, glyf, ch.isupper())
    left, right = zl + dl, adv - zr + dr                         # optical sidebearings of the base letter
    if mono:
        dx = ((left - right) + CELL - nr + ndr - nl - ndl) / 2
        width = CELL
    else:
        dx = left - (nl + ndl)
        width = int(round(right + (nr + dx) - ndr))
    dx = int(round(dx))
    return dx, width, ((nl + nr) / 2 + dx) - (zl + zr) / 2


def _path(font, assemble, contours):
    path = pathops.Path()
    assemble(font, contours).draw(path.getPen(), font['glyf'])
    return path


def _with_tail(font, assemble, old, new, top):
    """The new letter joined to the tail (ogonek, cedilla) of an old glyph, with its marks above."""
    marks = [c for c in old if min(y for _, y in c[0]) > top]
    body = [c for c in old if min(y for _, y in c[0]) <= top]
    deep = [x for pts, _ in body for x, y in pts if y < -24]
    x0, x1 = min(deep) - 6, max(deep) + 6
    box = pathops.Path()
    pen = box.getPen()
    pen.moveTo((x0, -400))
    pen.lineTo((x0, 2))
    pen.lineTo((x1, 2))
    pen.lineTo((x1, -400))
    pen.closePath()
    tail = pathops.op(_path(font, assemble, body), box, pathops.PathOp.INTERSECTION)
    joined = pathops.op(_path(font, assemble, new), tail, pathops.PathOp.UNION)
    pen = TTGlyphPen(None)
    joined.draw(ReverseContourPen(pen))                       # pathops winds counter-clockwise
    g = pen.glyph()
    g.coordinates.toInt()
    return tt_contours(font, g) + marks


def redraw(font, mono, assemble):
    """Redraw a, c, B, C and every glyph carrying them in a dehinted base Regular. Returns names, advances and
    the centre shift per glyph (for move_anchors)."""
    cmap = font.getBestCmap()
    found = headline.scan(font, LETTERS)
    before = {n: headline._glyph_contours(font, n) for ch, (swap, other) in found.items()
              for n in list(swap) + other + [cmap[ord(ch)]]}
    glyphs, adv, centre = {}, {}, {}
    for ch, (swap, other) in found.items():
        g = _drawn(ch, mono)
        g.recalcBounds(font['glyf'])
        dx, width, shift = _placement(font, ch, g, mono)
        new = [shifted(c, dx) for c in tt_contours(font, g)]
        base = cmap[ord(ch)]
        was = font['hmtx'][base][0]
        glyphs[base], adv[base], centre[base] = new, width, shift
        for n, (used, sdx) in swap.items():
            rest = [c for i, c in enumerate(before[n]) if i not in used]
            glyphs[n] = [shifted(c, sdx) for c in new] + rest
            adv[n] = width if font['hmtx'][n][0] == was else font['hmtx'][n][0]
            centre[n] = shift
        top = max(y for pts, _ in new for _, y in pts) + 6
        for n in other:                                        # ogonek and cedilla joined to the letter
            glyphs[n] = _with_tail(font, assemble, before[n], new, top)
            adv[n] = width if font['hmtx'][n][0] == was else font['hmtx'][n][0]
            centre[n] = shift
    for name, contours in glyphs.items():
        g = assemble(font, contours)
        font['glyf'][name] = g
        font['hmtx'][name] = (adv[name], g.xMin)
    return list(glyphs), adv, centre


def move_anchors(font, centre):
    """Move the mark-to-base anchors of the redrawn glyphs with the centre of their ink."""
    moved = 0
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if not hasattr(sub, 'BaseCoverage'):
                continue
            for i, name in enumerate(sub.BaseCoverage.glyphs):
                dx = int(round(centre.get(name, 0)))
                if not dx:
                    continue
                record = sub.BaseArray.BaseRecord[i]
                anchors = []
                for a in record.BaseAnchor:
                    if a is not None:
                        a = copy.copy(a)
                        a.XCoordinate += dx
                    anchors.append(a)
                record.BaseAnchor = anchors
                moved += 1
    return moved
