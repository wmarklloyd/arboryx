"""Letterlike glyphs that were drawn wider than the advance they were given (2026-12-06, proportional faces).

Won, naira, subscript m and the Roman numerals III V X D M m kept the 560 tabular advance of the figures
while their outlines are 650 to 940 units wide: they overlapped their neighbours (won by 210 units). Each now has
its own width: the outline is moved so that its left side has a sidebearing and the advance is ink plus the
same sidebearing on the right. Called after the glyphs are drawn and before hinting.
"""
CODE_POINTS = (0x20A9, 0x20A6, 0x2098, 0x2162, 0x2164, 0x2169, 0x216E, 0x216F, 0x217F)


def redraw(font, p):
    """-> (names of the glyphs changed, {name: new advance})."""
    cmap = font.getBestCmap()
    glyf = font['glyf']
    side = p.v(34, 40, 34, 40)
    names, advances = [], {}
    for cp in CODE_POINTS:
        name = cmap.get(cp)
        if not name:
            continue
        g = glyf[name]
        assert not g.isComposite(), name
        g.recalcBounds(glyf)
        dx = int(round(side - g.xMin))
        g.coordinates.translate((dx, 0))
        g.recalcBounds(glyf)
        advance = int(round(g.xMax + side))
        font['hmtx'][name] = (advance, g.xMin)
        names.append(name)
        advances[name] = advance
    return names, advances
