"""The one change to the pinned proportional Regular: a narrower bar in its slashed zero.

usage: python sources/companions/regular.py OUTDIR          (build.py runs this, after hintit.py)

The slashed zero (feature `zero`) is rebuilt from the Regular's own plain zero. The font is then
hinted with the project settings, which reproduce the base Regular's instructions exactly, and only
the new zero.slash (outline and instructions) is carried into a copy of the base font. Writes
OUTDIR/hinted/Jaspara-Regular.ttf; every other glyph and table stays that of the base.
"""
import math
import os
import sys
import tempfile

VDIR = os.path.abspath(sys.argv[1])
os.environ['JASPARA_HINT_DIR'] = os.path.join(VDIR, 'hinting')
sys.dont_write_bytecode = True
import kit  # noqa: E402,F401      (puts skia-pathops on the path)
import pathops  # noqa: E402
from fontTools.pens.recordingPen import RecordingPen  # noqa: E402
from fontTools.pens.reverseContourPen import ReverseContourPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402

from paths import BASE  # noqa: E402
import hint  # noqa: E402
import hintit  # noqa: E402

assert os.path.abspath(hint.CONTROL_DIR).startswith(VDIR), 'control files would leave the draft folder'
NAME = 'Jaspara-Regular.ttf'
CENTRE, ANGLE = (280.0, 350.0), 62.0          # as in the base slashed zero, whose bar is 75 wide
WIDTH = 54.0                                  # the Regular's thin of curves


def contours(font, name):
    pen = RecordingPen()
    font.getGlyphSet()[name].draw(pen)
    out, cur = [], []
    for op, args in pen.value:
        cur.append((op, args))
        if op in ('closePath', 'endPath'):
            out.append(cur)
            cur = []
    return out


def filled(contour):
    path = pathops.Path()
    pen = path.getPen()
    for op, args in contour:
        getattr(pen, op)(*args)
    return path


def band(width):
    a = math.radians(ANGLE)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    cx, cy = CENTRE
    pts = [(cx + s * 600 * ux + t * width / 2 * nx, cy + s * 600 * uy + t * width / 2 * ny)
           for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [('moveTo', (pts[0],))] + [('lineTo', (p,)) for p in pts[1:]] + [('closePath', ())]


def slashed_zero(font):
    outer, counter = contours(font, 'zero')
    holes = pathops.op(filled(counter), filled(band(WIDTH)), pathops.PathOp.DIFFERENCE)
    shape = pathops.op(filled(outer), holes, pathops.PathOp.DIFFERENCE)

    def draw(reverse):
        pen = TTGlyphPen(None)
        shape.draw(ReverseContourPen(pen) if reverse else pen)
        g = pen.glyph()
        g.recalcBounds(font['glyf'])
        return g

    def first_area(g):
        c, ends, _ = g.getCoordinates(font['glyf'])
        pts = max((list(c[(ends[i - 1] + 1 if i else 0):e + 1]) for i, e in enumerate(ends)),
                  key=lambda q: max(p[0] for p in q) - min(p[0] for p in q))
        return sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))

    g = draw(False)
    if first_area(g) > 0:                      # TrueType outer contours run clockwise
        g = draw(True)
    assert g.numberOfContours == 3, g.numberOfContours
    return g


def build():
    base = TTFont(os.path.join(BASE, NAME), recalcTimestamp=False)
    work = os.path.join(VDIR, 'regular')
    os.makedirs(work, exist_ok=True)
    os.makedirs(hint.CONTROL_DIR, exist_ok=True)
    plain = os.path.join(work, 'dehinted-base.ttf')
    hintit.dehint(os.path.join(BASE, NAME), plain)
    draft = TTFont(plain)
    draft['glyf']['zero.slash'] = slashed_zero(draft)
    src = os.path.join(work, NAME)
    draft.save(src)
    hint.make_controls(src, src)
    tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
    hint.autohint(src, tmp, reference=src, control_file=hint.control_path(src))
    hinted = TTFont(tmp)
    for tag in ('fpgm', 'prep', 'cvt '):       # the new glyph program must fit the base font's own
        assert hinted.reader[tag] == base.reader[tag], tag
    glyph = hinted['glyf']['zero.slash']
    glyph.expand(hinted['glyf'])
    base['glyf']['zero.slash'] = glyph
    base['hmtx']['zero.slash'] = (base['hmtx']['zero.slash'][0], glyph.xMin)
    for field in ('maxSizeOfInstructions', 'maxStackElements', 'maxPoints', 'maxContours'):
        setattr(base['maxp'], field, max(getattr(base['maxp'], field), getattr(hinted['maxp'], field)))
    done = os.path.join(VDIR, 'hinted', NAME)
    os.makedirs(os.path.dirname(done), exist_ok=True)
    base.save(done)
    hinted.close()
    os.unlink(tmp)
    print('slashed zero redrawn in', NAME, flush=True)


if __name__ == '__main__':
    build()
