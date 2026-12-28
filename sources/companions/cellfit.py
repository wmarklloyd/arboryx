"""The Mono f and g, set closer (2026-12-28): the pair "fg" stood open, because the f is empty at its lower right.

The f's crossbar reaches further right (in the upright faces its foot too) and the g moves a little left in its cell. Only
horizontal places change, and the hinting works on heights alone, so this is done on the finished fonts, after the hint
repairs. Points are found by their coordinates (the drawing's, upright x), so another drawing of the f stops the build.
"""
import os

from fontTools.ttLib import TTFont

SLANT = .17632698
# the f's points (upright x, y) -> new x; the g's shift
F = {'Regular': {(449, 520): 470, (449, 456): 470, (408, 43): 446, (408, 0): 446},
     'Bold': {(397, 520): 428, (397, 448): 428, (344, 56): 404, (344, 0): 404},
     'Italic': {(337, 520): 378, (337, 464): 378},
     'BoldItalic': {(348, 520): 384, (348, 452): 384}}
G = {'Regular': -14, 'Bold': -8, 'Italic': -8, 'BoldItalic': -8}
F_LETTERS, G_LETTERS = 'fḟ', 'gĝğġģǧǵḡ'


def _style(path):
    return os.path.basename(path)[:-4].partition('-')[2]


def _places(font, name, style, back=False):
    """[(point, new x)] of the f in the glyph `name`; [] when they are not all found"""
    k = SLANT if 'Italic' in style else 0
    g, want, out = font['glyf'][name], F[style], []
    for (x, y), new in want.items():
        a, b = (new, x) if back else (x, new)
        hit = [i for i, (px, py) in enumerate(g.coordinates) if py == y and abs(px - k * y - a) <= (6 if name != 'f' else 1.01)]
        if len(hit) != 1:
            return []
        out.append((hit[0], b - a))
    return out


def _move(font, style, back=False):
    glyf, cmap, sign, bad = font['glyf'], font.getBestCmap(), -1 if back else 1, []
    for ch in F_LETTERS:
        name = cmap[ord(ch)]
        found = _places(font, name, style, back)
        if not found:
            bad.append(f'{ch}: the points of its crossbar were not found (cellfit.py)')
        for i, dx in found:
            x, y = glyf[name].coordinates[i]
            glyf[name].coordinates[i] = (x + dx, y)
        glyf[name].recalcBounds(glyf)
    moved = {cmap[ord(ch)] for ch in G_LETTERS}
    for name in moved:
        glyf[name].coordinates.translate((sign * G[style], 0))
        glyf[name].recalcBounds(glyf)
    for name in moved | {cmap[ord(ch)] for ch in F_LETTERS}:
        font['hmtx'][name] = (font['hmtx'][name][0], glyf[name].xMin)
    if 'GPOS' in font:                                     # the marks of the g go along
        for lookup in font['GPOS'].table.LookupList.Lookup:
            for st in lookup.SubTable:
                st = getattr(st, 'ExtSubTable', st)
                if st.LookupType != 4:
                    continue
                for name, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                    if name in moved:
                        for a in {id(a): a for a in rec.BaseAnchor if a is not None}.values():
                            a.XCoordinate += sign * G[style]
    return bad


def apply(path):
    font = TTFont(path, recalcTimestamp=False)
    bad = _move(font, _style(path))
    if bad:
        raise SystemExit(f'{os.path.basename(path)}: ' + '; '.join(bad))
    font.save(path)


def undone(path):
    """the font with the f and g as drawn, for the check of the pinned letters (bi_set.py)"""
    font = TTFont(path, recalcTimestamp=False)
    _move(font, _style(path), back=True)
    return font


def check(path):
    font, style = TTFont(path), _style(path)
    return [f'{ch}: its crossbar is not at the agreed place (cellfit.py)' for ch in F_LETTERS
            if not _places(font, font.getBestCmap()[ord(ch)], style, back=True)]
