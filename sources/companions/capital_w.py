"""Narrow the proportional capital W and its marked forms after hinting.

Applied once to freshly built fonts. Preserve point order and existing instructions;
shift mark anchors with the narrowed body. Mono is intentionally excluded.
"""
NAMES = ('W', 'Wcircumflex', 'Wgrave', 'Wacute', 'Wdieresis', 'uni1E86', 'uni1E88')


def apply(font):
    glyf = font['glyf']
    w = glyf['W']
    original = list(w.coordinates)
    center = (w.xMin + w.xMax) / 2
    advance = font['hmtx']['W'][0]
    delta = round(advance * .97) - advance
    shift = round(delta / 2)
    for name in NAMES:
        glyph = glyf[name]
        coords = list(glyph.coordinates)
        # the W's own contours: those within its height (the mark sits above the cap line or below the
        # baseline). Not an exact copy of the W's points: the accented forms are refitted (fit.py) on their own.
        body, s = set(), 0
        for e in glyph.endPtsOfContours:
            ys = [y for _, y in coords[s:e + 1]]
            if min(ys) >= -30 and max(ys) <= 730:
                body.update(range(s, e + 1))
            s = e + 1
        assert body and len(body) >= .7 * len(original), (name, len(body), len(original))
        for i, (x, y) in enumerate(coords):
            if i in body:
                x = round(center + (x - center) * .97)
            glyph.coordinates[i] = (x + shift, y)
        glyph.recalcBounds(glyf)
        a, _ = font['hmtx'][name]
        font['hmtx'][name] = (a + delta, glyph.xMin)
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if lookup.LookupType == 9:
                sub = sub.ExtSubTable
            if not hasattr(sub, 'BaseCoverage'):
                continue
            for name in NAMES:
                if name not in sub.BaseCoverage.glyphs:
                    continue
                record = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(name)]
                for anchor in record.BaseAnchor:
                    if anchor:
                        anchor.XCoordinate = round(center + (anchor.XCoordinate - center) * .97) + shift
