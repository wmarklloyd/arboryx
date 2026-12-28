"""The 7 and its four dependents, pinned (owner-agreed drawing, 2026-12-03, restored 2026-12-11).

The 7 took many iterations on its upper-right corner and diagonal (build/seven-*-2026-12-0[23]/). The last drawing,
the "controlled sweep" (build/seven-controlled-sweep-2026-12-03/: a shared sloped sweep and a gradual taper from
the bar into the diagonal, so the outer edge runs unbroken from the top corner to the foot), was carried through
the Dec 3 drafts. Rebuilding from the pinned base fonts and the sources then brought back the Dec 2 shape (an S-bend
and a step in the diagonal, a hard notch under the bar): the drawing lived only as a grafted outline, never in
base/ or in the sources.

sevens.json holds the outlines of U+0037, U+2077, U+2087, U+2150 and U+215E for all eight faces (TrueType points, as
drawn; advances are those of the face). Every build patches them in before hinting: regular.py for the two
Regulars, hintit.py for the other six faces. build.py refuses --install when a face has a different 7 (check()).
The upright Bold 7 diagonal is 7 units heavier through its middle since 2026-12-17 (inner control point 14 units left,
build/seven-weight-2026-12-17/; recommended by the Dec 3 weight review); approved by the owner the same day.
Regenerate the data only on the owner's instruction: `python sevens.py --extract DIR` reads Jaspera[Mono]-<style>.ttf.
"""
import json
import os
import sys
from array import array

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'sevens.json')
CODEPOINTS = (0x37,)                   # its small forms are drawn from it by smallfigs.py since 2026-12-27
FACES = ['%s-%s' % (f, s) for f in ('Arboryx', 'ArboryxMono') for s in ('Regular', 'Bold', 'Italic', 'BoldItalic')]
TOLERANCE = 3          # units: the hump flattening of humps.py may move a point of the top bar's face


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
    """Put the pinned 7 forms into a dehinted font (cmap names, advances kept). Returns the glyph names."""
    data = _load()[face]
    cmap = font.getBestCmap()
    names = []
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
    print(f'7 forms of {face}: {len(names)} glyphs pinned', flush=True)


def check(font, face):
    """Largest distance of any point of the five 7 forms from the pinned drawing (None if a form has other topology)."""
    data = _load()[face]
    cmap = font.getBestCmap()
    worst = 0
    for cp in CODEPOINTS:
        g = font['glyf'][cmap[cp]]
        coords, ends, flags = g.getCoordinates(font['glyf'])
        want = data[str(cp)]
        if list(ends) != want['ends'] or len(coords) != len(want['points']):
            return None
        worst = max([worst] + [max(abs(a - b), abs(c - d)) for (a, c), (b, d) in zip(coords, want['points'])])
    return worst


def extract(folder):
    out = {}
    for face in FACES:
        fam, style = face.split('-')
        src = TTFont(os.path.join(folder, 'Jaspera%s-%s.ttf' % ('Mono' if fam.endswith('Mono') else '', style)))
        cmap = src.getBestCmap()
        out[face] = {}
        for cp in CODEPOINTS:
            g = src['glyf'][cmap[cp]]
            if g.isComposite():
                g.expand(src['glyf'])
            coords, ends, flags = g.getCoordinates(src['glyf'])
            out[face][str(cp)] = {'points': [[int(x), int(y)] for x, y in coords], 'ends': list(ends),
                                  'flags': [int(f) & 1 for f in flags]}
    with open(DATA, 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))
    print('wrote', DATA, os.path.getsize(DATA), 'bytes')


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--extract':
        extract(sys.argv[2])
    else:
        for path in sys.argv[1:]:
            font = TTFont(path)
            face = os.path.splitext(os.path.basename(path))[0]
            print(face, check(font, face))
