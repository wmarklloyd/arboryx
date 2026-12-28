"""The Greek capitals that are Latin letters (2026-12-27): Α Β Ε Ζ Η Ι Κ Μ Ν Ο Ρ Τ Υ Χ take the approved Latin drawings.

They still had the traced outlines of the base fonts, and stood beside the redrawn Latin capitals narrower, with other serifs.
`redraw` runs before greek.py, which builds the accented capitals from the plain ones, and gives Ϊ Ϋ Ᾰ Ᾱ ᾼ ῌ (not greek.py's) the
Latin body under their own marks. `again` runs after the fitting step and makes the fourteen exact copies once more: rhythm.py
then spaces and kerns them as twins. `space` (after rhythm.py) gives the accented ones the sides of their plain letter, and
all pairs of these capitals the kerning of the Latin pair. ttfautohint's reference keeps the old outlines (regular.py)."""
import copy
import io
import os
import unicodedata as ud

import greek
import numpy as np
from fontTools.ttLib import TTFont

TWINS = dict(zip('ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ', 'ABEZHIKMNOPTYX'))
EXTRA = {'Ϊ': 'I', 'Ϋ': 'Y', 'Ᾰ': 'A', 'Ᾱ': 'A', 'ᾼ': 'A', 'ῌ': 'H', 'Ῐ': 'I', 'Ῑ': 'I', 'Ῠ': 'Y', 'Ῡ': 'Y', 'ῼ': 'Ω'}
PAIRED = {**TWINS, 'Ϊ': 'Ï', 'Ϋ': 'Ÿ', 'Ᾰ': 'Ă', 'Ᾱ': 'Ā'}       # whose kerning a capital takes


def _contours(font, name):
    g = font['glyf'][name]
    if g.numberOfContours <= 0:
        return []
    pts, ends, flags = g.getCoordinates(font['glyf'])
    out, start = [], 0
    for e in ends:
        out.append((list(pts[start:e + 1]), [f & 1 for f in flags[start:e + 1]]))
        start = e + 1
    return out


def _is_body(c):
    _, y0, _, y1 = greek.box([c])
    return y0 > -30 and y1 < 717


def _body(font, name):
    return [c for c in _contours(font, name) if _is_body(c)]


def _subtables(font):
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if hasattr(sub, 'BaseCoverage'):
                yield sub


def anchors(font):
    """The fourteen carry the mark anchors of their Latin letters (where both have some)."""
    cmap = font.getBestCmap()
    for sub in _subtables(font):
        cover, records = sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord
        for ch, latin in TWINS.items():
            a, b = cmap[ord(ch)], cmap[ord(latin)]
            if a in cover and b in cover:
                records[cover.index(a)] = copy.deepcopy(records[cover.index(b)])


def _move_anchors(font, name, dx):
    for sub in _subtables(font):
        if name in sub.BaseCoverage.glyphs:
            for a in sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(name)].BaseAnchor:
                if a is not None:
                    a.XCoordinate = int(round(a.XCoordinate + dx))


def again(font):
    """The fourteen as exact copies of the Latin glyphs; returns their names."""
    cmap = font.getBestCmap()
    for ch, latin in TWINS.items():
        font['glyf'][cmap[ord(ch)]] = copy.deepcopy(font['glyf'][cmap[ord(latin)]])
        font['hmtx'][cmap[ord(ch)]] = font['hmtx'][cmap[ord(latin)]]
    return [cmap[ord(ch)] for ch in TWINS]


def redraw(font):
    """Before greek.redraw. Returns (names, {name: shift of its marks}) of the fourteen and the six."""
    cmap, kept, shifts = font.getBestCmap(), {}, {}
    for ch in EXTRA:
        cs = _contours(font, cmap[ord(ch)])
        body = [c for c in cs if _is_body(c)]
        x0, _, x1, _ = greek.box(body)
        kept[ch] = [c for c in cs if not _is_body(c)], (x0 + x1) / 2
        assert kept[ch][0], f'{ch}: no mark found beside the letter'
    names = again(font)
    anchors(font)
    for ch, latin in EXTRA.items():
        name, base = cmap[ord(ch)], cmap[ord(latin)]
        body, (marks, centre) = _contours(font, base), kept[ch]
        x0, _, x1, _ = greek.box(body)
        dx = shifts[name] = round((x0 + x1) / 2 - centre)
        g = greek.to_glyph(font, body + [([(x + dx, y) for x, y in p], f) for p, f in marks], 0.0)
        font['glyf'][name] = g
        font['hmtx'][name] = (font['hmtx'][base][0], g.xMin)
        _move_anchors(font, name, dx)
        names.append(name)
    return names, shifts


def _main(font, name):
    """(contours of the letter itself, contours of its marks): the largest part with its counters, and the rest."""
    import clearance
    glyph, cs = font['glyf'][name], _contours(font, name)
    if len(cs) != len(glyph.endPtsOfContours) or not cs:
        return [], []
    own = set(clearance._parts(glyph, font['glyf'])[0][0])
    body, marks, start = [], [], 0
    for c in cs:
        (body if start in own else marks).append(c)
        start += len(c[0])
    return body, marks


def _apart(a, b):
    """Largest distance between two letters laid over each other by the middle of their boxes."""
    import clearance
    from scipy.spatial import cKDTree
    lines = []
    for cs in (a, b):
        line = np.vstack([clearance._curve(list(zip(p, f))) for p, f in cs])
        lines.append(line - [(line[:, 0].min() + line[:, 0].max()) / 2, 0])
    return max(cKDTree(lines[0]).query(lines[1])[0].max(), cKDTree(lines[1]).query(lines[0])[0].max())


FOLLOWERS = 'αεηιορυωy'                   # letters whose accented forms carry their exact outline
JOINED = '\u0327\u0328\u031b'             # marks that grow out of the letter
ALSO = {'у': 'y', 'ў': 'y', 'ӯ': 'y'}


def followers(font):
    """{glyph name: name of the plain letter whose outline it carries}."""
    cmap, out = font.getBestCmap(), {}
    for cp, name in cmap.items():
        d = ud.normalize('NFD', chr(cp))
        plain = ALSO.get(chr(cp)) or (d[0] if len(d) > 1 and d[0] in FOLLOWERS and not set(d) & set(JOINED) else None)
        if plain and name != cmap[ord(plain)]:
            out[name] = cmap[ord(plain)]
    return out


def lower(font, mono):
    """After the agreed drawings are in: ο is the Latin o in every face, as in the Regulars, and an accented letter carries
    the outline of its plain letter. Some kept the letter of the base font, and the bold ά a scrap of it at its foot (the
    foot had been taken for a cedilla, handr.replace_letter; in the releases since 3.105). Returns the changed names."""
    cmap, changed = font.getBestCmap(), []
    omicron, o = cmap[ord('ο')], cmap[ord('o')]
    pairs = {omicron: o, **followers(font)}
    for name, plain in pairs.items():
        body, marks = _main(font, name)
        new = _contours(font, plain)
        if not body or _apart(body, new) <= 2.5:
            continue
        x0, _, x1, _ = greek.box(body)
        n0, _, n1, _ = greek.box(new)
        wider = (n1 - n0) - (x1 - x0)
        grow = 0 if mono else round(wider)
        move = round((x0 + x1) / 2 - (n0 + n1) / 2 + grow / 2)
        g = greek.to_glyph(font, [([(x + move, y) for x, y in p], f) for p, f in new]
                           + [([(x + round(grow / 2), y) for x, y in p], f) for p, f in marks], 0.0)
        font['glyf'][name] = g
        font['hmtx'][name] = (font['hmtx'][name][0] + grow, g.xMin)
        _move_anchors(font, name, grow / 2)
        changed.append(name)
    return changed


def check(font):
    """Release check: accented letters whose letter is not the plain one."""
    return [n for n, plain in followers(font).items() if (b := _main(font, n)[0]) and _apart(b, _contours(font, plain)) > 4]


def space(path):
    """Proportional faces, after rhythm.py and capkern.py and before morekern.py."""
    import uharfbuzz as hb

    import rhythm
    font = TTFont(path, recalcTimestamp=False)
    cmap, glyf, hmtx = font.getBestCmap(), font['glyf'], font['hmtx']
    moved = 0
    for name, latin in [(cmap[cp], TWINS[ch]) for cp, (ch, _) in greek.targets(cmap).items() if ch in TWINS] + \
                       [(cmap[ord(ch)], latin) for ch, latin in EXTRA.items()]:
        base = cmap[ord(latin)]
        b0, _, b1, _ = greek.box(_body(font, base))
        x0, _, x1, _ = greek.box(_body(font, name))
        dl = round(b0 - x0) if name in {cmap[ord(ch)] for ch in EXTRA} else 0      # an accent on the left has its own room
        adv = round(x1 + dl + hmtx[base][0] - b1)
        moved += bool(dl or adv != hmtx[name][0])
        if dl:
            glyf[name].coordinates.translate((dl, 0))
            glyf[name].recalcBounds(glyf)
            _move_anchors(font, name, dl)
        hmtx[name] = (adv, hmtx[name][1] + dl)
    omicrons = [cmap[ord('ο')]] + [n for n, plain in followers(font).items() if plain == cmap[ord('ο')]]
    for name in omicrons:                                        # ο and its accented forms stand as the o does
        b0 = greek.box(_contours(font, 'o'))[0]
        dl = round(b0 - greek.box(_main(font, name)[0])[0])
        glyf[name].coordinates.translate((dl, 0))
        glyf[name].recalcBounds(glyf)
        _move_anchors(font, name, dl)
        hmtx[name] = (hmtx['o'][0], hmtx[name][1] + dl)
    buf = io.BytesIO()
    font.save(buf)
    shaper = hb.Font(hb.Face(buf.getvalue()))

    def value(a, b):
        run = hb.Buffer()
        run.add_str(a + b)
        run.guess_segment_properties()
        hb.shape(shaper, run, {'kern': True, 'liga': False})
        return run.glyph_positions[0].x_advance - hmtx[cmap[ord(a)]][0]
    table, count = rhythm.extra_kern(font), 0
    for a in PAIRED:
        for b in PAIRED:
            off = value(PAIRED[a], PAIRED[b]) - value(a, b)
            if off:
                rhythm.add_extra(table, font.getGlyphID, cmap[ord(a)], cmap[ord(b)], off)
                count += 1
    font['OS/2'].recalcAvgCharWidth(font)
    font['hhea'].advanceWidthMax = max(w for w, _ in hmtx.metrics.values())
    font.save(path)
    print(f'Greek capitals in {os.path.basename(path)}: {moved} accented ones spaced as their letter, {count} pairs kerned '
          'as the Latin ones', flush=True)
