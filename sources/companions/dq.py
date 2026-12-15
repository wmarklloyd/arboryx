"""U+211A, the double-struck Q the owner approved on 2026-12-14: the face's own Q with a full-height vertical bar
in the left of the counter, joined to the top and bottom of the bowl. Made from each face's Q, so it follows it."""
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from pathops import Path, PathOp, op

NAME = 'uni211A'


def _bounds(recording):
    pen = BoundsPen(None)
    recording.replay(pen)
    return pen.bounds


def _contours(recording):
    out = []
    for operator, args in recording.value:
        if operator == 'moveTo':
            out.append(RecordingPen())
        out[-1].value.append((operator, args))
    return out


def apply(font):
    """Replace U+211A in place; returns the names changed."""
    glyf, glyphs = font['glyf'], font.getGlyphSet()
    q = RecordingPen()
    glyphs['Q'].draw(q)
    area = lambda b: (b[2] - b[0]) * (b[3] - b[1])
    counter = sorted((_bounds(c) for c in _contours(q)), key=area, reverse=True)[1]
    x0, y0, x1, y1 = counter
    left = round(x0 + 0.22 * (x1 - x0))
    right = round(left + 0.135 * (x1 - x0))
    full, rect, outer = Path(), Path(), Path()
    glyphs['Q'].draw(full.getPen())
    max(_contours(q), key=lambda c: area(_bounds(c))).replay(outer.getPen())
    bottom, top = _bounds(q)[1], _bounds(q)[3]
    pen = rect.getPen()
    pen.moveTo((left, bottom))
    pen.lineTo((right, bottom))
    pen.lineTo((right, top))
    pen.lineTo((left, top))
    pen.closePath()
    bar = op(rect, outer, PathOp.INTERSECTION)      # the bar ends inside the bowl, never past it (italics)
    tt = TTGlyphPen(None)
    op(full, bar, PathOp.UNION).draw(ReverseContourPen(tt))
    glyph = tt.glyph()
    glyph.recalcBounds(glyf)
    glyf[NAME] = glyph
    font['hmtx'][NAME] = (font['hmtx']['Q'][0], glyph.xMin)
    return [NAME]


def patch(path):
    font = TTFont(path)
    apply(font)
    font.save(path)
    font.close()
