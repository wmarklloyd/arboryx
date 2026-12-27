"""The letters and symbols agreed on 2026-12-26 (owner: "Approve and build"), face by face, in agreed.json: outlines, left
sides and advances. `settle` puts them into a face before it is hinted, `check` compares a finished face with them; build.py
refuses to install one that differs. Never change a pin without the owner's word.

    python sources/companions/agreed.py check FONT...
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = os.path.join(HERE, 'agreed.json')
SPACED = 'sjyfilcŊŋ'            # their place comes from the spacing step (rhythm): only the outline is pinned


MADE = 'ʎƴ'                     # made from the agreed y: fit.py keeps their curves as drawn


def load(face):
    with open(PINS, encoding='utf-8') as f:
        return json.load(f)[face]


def glyphs(font, face):
    cmap = font.getBestCmap()
    return [cmap[ord(ch)] for ch in dict.fromkeys([*load(face), *MADE])]


def _outline(g, glyf):
    pts, ends, flags = g.getCoordinates(glyf)
    return [[int(x), int(y)] for x, y in pts], list(ends), [int(f) & 1 for f in flags]


def settle(font, face):
    """The pinned outlines in a dehinted face. Returns the names of the glyphs."""
    from array import array
    from fontTools.ttLib.tables import ttProgram
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
    glyf, cmap, names = font['glyf'], font.getBestCmap(), []
    for ch, pin in load(face).items():
        name = cmap[ord(ch)]
        g = Glyph()
        g.numberOfContours, g.endPtsOfContours = len(pin['ends']), list(pin['ends'])
        g.coordinates, g.flags = GlyphCoordinates([tuple(q) for q in pin['pts']]), array('B', pin['on'])
        g.program = ttProgram.Program()
        g.program.fromBytecode(b'')
        g.recalcBounds(glyf)
        adv = pin['adv']
        if ch in SPACED and 'Mono' not in face:
            old = glyf[name]
            old.recalcBounds(glyf)
            g.coordinates.translate((old.xMin - g.xMin, 0))
            g.recalcBounds(glyf)
            adv = font['hmtx'][name][0]
        glyf[name] = g
        font['hmtx'][name] = (adv, g.xMin)
        names.append(name)
    return names


def check(font, face):
    """Differences from the pins, as text."""
    glyf, cmap, off = font['glyf'], font.getBestCmap(), []
    for ch, pin in load(face).items():
        name = cmap[ord(ch)]
        pts, ends, on = _outline(glyf[name], glyf)
        free = ch in SPACED and 'Mono' not in face
        dx = pin['pts'][0][0] - pts[0][0] if free else 0
        if ends != pin['ends'] or on != pin['on'] or any(abs(x + dx - u) > 1 or abs(y - v) > 1
                                                         for (x, y), (u, v) in zip(pts, pin['pts'])):
            off.append(f'{face}: {name} is not the agreed drawing (agreed.py)')
        elif not free and font['hmtx'][name][0] != pin['adv']:
            off.append(f'{face}: {name} is {font["hmtx"][name][0]} wide, agreed {pin["adv"]} (agreed.py)')
    return off


if __name__ == '__main__':
    from fontTools.ttLib import TTFont
    for path in sys.argv[2:]:
        print('\n'.join(check(TTFont(path), os.path.basename(path)[:-4])) or path + ': as agreed')
