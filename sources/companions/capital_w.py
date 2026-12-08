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
        starts = [i for i in range(len(coords) - len(original) + 1)
                  if coords[i:i + len(original)] == original]
        assert len(starts) == 1, (name, starts)
        start = starts[0]
        for i, (x, y) in enumerate(coords):
            if start <= i < start + len(original):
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
