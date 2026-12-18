"""Spacing of the Latin letters of the four proportional faces (approved by the owner 2026-12-11).

Two things had made the spacing uneven. The automatic kerning (xkern.py) pulls every pair towards the mean of
the two letters' self-pair gaps: it closed AB and pushed ordinary pairs apart (Bold bc +32, ab +18, EF +20).
And the sidebearings followed "equal white area", which well-spaced serif faces do not follow.

rhythm.json pins, per face, the left sidebearing and advance of a-z and A-Z ('set') and the kerning of every
lowercase pair, capital pair and capital + lowercase pair ('kern'; a pair that is absent has none). 'kept' lists
the few pairs (fb, vv ...) whose older clearance exception is a unit or two wider and wins. The values
were fitted with a proximity measure calibrated on the spacing of 24 serif faces, all letters and both sides
at once (build/rhythm-2026-12-11/respacing.py, kept on the owner's PC). Like the 7 (sevens.py) they are the
agreed state: do not refit them without the owner's word.

apply() is the last step of build.package(), on the finished font. Glyphs only move sideways, and ttfautohint
hints heights only, so the hinting stays valid. Accented letters, Greek and Cyrillic twins and joined letters
move with the letters they are made of; mark anchors and ligature carets move along. Figures, punctuation,
small capitals, other Greek and Cyrillic, lowercase + capital kerning and Arboryx Mono are not touched.
check() is the release gate.

2026-12-15: the Regular's capitals B-Z except R were redrawn by hand (handuc.py); their 'set' and the kerning of their
capital and capital + lowercase pairs were refitted so that each pair keeps the optical gap it had (capkern.py, which
also holds their other pairs).
"""
import json
import os
import unicodedata

import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'rhythm.json')
LOWER = 'abcdefghijklmnopqrstuvwxyz'
UPPER = LOWER.upper()
CLEAR = 12                      # no accented pair comes closer than this, or than it was if it was closer
JOINED = {'ø': 'oo', 'Ø': 'OO', 'đ': 'dd', 'Đ': 'DD', 'Ð': 'DD', 'ħ': 'hh', 'Ħ': 'HH', 'ı': 'ii', 'ł': 'll',
          'Ł': 'LL', 'ŧ': 'tt', 'Ŧ': 'TT', 'ŋ': 'nn', 'Ŋ': 'NN', 'þ': 'pp', 'æ': 'ae', 'Æ': 'AE', 'œ': 'oe',
          'Œ': 'OE', 'ß': 'fs', 'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'fi', 'ﬄ': 'fl'}     # left, right letter


def pinned(face):
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)[face]


def kerned_here(a, b):
    """Lowercase + capital keeps its automatic kerning."""
    return not (a in LOWER and b in UPPER)


def kern_lookups(font):
    table = font['GPOS'].table
    found = sorted({i for r in table.FeatureList.FeatureRecord if r.FeatureTag == 'kern'
                    for i in r.Feature.LookupListIndex})
    return [[getattr(s, 'ExtSubTable', s) for s in table.LookupList.Lookup[i].SubTable] for i in found]


def latin_kern(font):
    """(glyph exceptions or None, class matrix) of the lookup that kerns the Latin letters."""
    first = kern_lookups(font)[0]
    single = next((s for s in first if s.Format == 1), None)
    return single, next(s for s in first if s.Format == 2 and 'a' in s.Coverage.glyphs)


def extra_kern(font):
    """The glyph-pair lookup whose values are added to the others'."""
    return next(s[0] for s in kern_lookups(font)[1:] if len(s) == 1 and s[0].Format == 1)


def amount(record):
    return getattr(record, 'XAdvance', 0) or 0


def pairs_of(subtable):
    return {(g, r.SecondGlyph): amount(r.Value1) for g, ps in zip(subtable.Coverage.glyphs, subtable.PairSet)
            for r in ps.PairValueRecord} if subtable else {}


FOLLOW = {'Ə': 'O'}     # spaced against the O before this step (handuc._sides_as, space.SIDES_AS): moves with it


def moves(font, data):
    """(glyph -> (left, right) change, glyph -> letter it is on the left side of a pair, same for the right)"""
    glyf, hmtx, cmap = font['glyf'], font['hmtx'], font.getBestCmap()
    _, matrix = latin_kern(font)
    c1, c2 = matrix.ClassDef1.classDefs, matrix.ClassDef2.classDefs

    def shape(name):
        g = glyf[name]
        return tuple((x - g.xMin, y) for x, y in g.coordinates) if g.numberOfContours > 0 else None

    change, move, left, right = {}, {}, {}, {}
    for ch in LOWER + UPPER:
        name = cmap[ord(ch)]
        adv, lsb = hmtx[name]
        new_lsb, new_adv = data['set'][ch]
        change[ch] = (new_lsb - lsb, (new_adv - adv) - (new_lsb - lsb))
        lefts = {g for g in matrix.Coverage.glyphs if c1.get(g, 0) == c1.get(name, 0)}
        rights = {g for g, v in c2.items() if v == c2[name]}
        left.update(dict.fromkeys(lefts, ch))
        right.update(dict.fromkeys(rights, ch))
        move.update(dict.fromkeys((lefts & rights) | {name}, change[ch]))
        own = shape(name)
        for cp, g in cmap.items():              # Greek and Cyrillic twins of the same drawing
            if g not in move and 0x370 <= cp < 0x530 and hmtx[g][0] == adv and shape(g) == own:
                move[g] = change[ch]
    for cp, g in cmap.items():
        ch = chr(cp)
        pair = JOINED.get(ch if 0xFB00 <= cp < 0xFB05 else unicodedata.normalize('NFD', ch)[0])
        if pair and g not in move:
            move[g] = (change[pair[0]][0], change[pair[1]][1])
    for ch, model in FOLLOW.items():
        g = cmap.get(ord(ch))
        if g and g not in move:
            move[g] = change[model]
    return move, left, right


def apply(path, face):
    """Space the finished font file as pinned."""
    font, before, data = TTFont(path, recalcTimestamp=False), TTFont(path), pinned(face)
    glyf, hmtx, cmap = font['glyf'], font['hmtx'], font.getBestCmap()
    move, left, right = moves(font, data)
    for name, (dl, dr) in move.items():
        g = glyf[name]
        if g.numberOfContours > 0:
            g.coordinates.translate((dl, 0))
            g.recalcBounds(glyf)
            adv, lsb = hmtx[name]
            hmtx[name] = (adv + dl + dr, lsb + dl)
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for s in lookup.SubTable:
            s = getattr(s, 'ExtSubTable', s)
            if s.__class__.__name__ != 'MarkBasePos':
                continue
            seen = set()
            for name, record in zip(s.BaseCoverage.glyphs, s.BaseArray.BaseRecord):
                for anchor in record.BaseAnchor:
                    if anchor is not None and name in move and id(anchor) not in seen:
                        seen.add(id(anchor))
                        anchor.XCoordinate += move[name][0]
    carets = getattr(font['GDEF'].table, 'LigCaretList', None)
    if carets:
        for name, lig in zip(carets.Coverage.glyphs, carets.LigGlyph):
            for caret in lig.CaretValue:
                if name in move:
                    caret.Coordinate += move[name][0]

    single, matrix = latin_kern(font)
    c1, c2, old = matrix.ClassDef1.classDefs, matrix.ClassDef2.classDefs, {}
    for a in LOWER + UPPER:
        for b in LOWER + UPPER:
            record = matrix.Class1Record[c1.get(cmap[ord(a)], 0)].Class2Record[c2[cmap[ord(b)]]]
            old[a, b] = amount(record.Value1)
            if kerned_here(a, b):
                if record.Value1 is None:
                    record.Value1 = ot.ValueRecord()
                record.Value1.XAdvance = data['kern'].get(a + b, 0)
    if single:                                  # an exception made for clearance keeps that clearance
        for g, ps in zip(single.Coverage.glyphs, single.PairSet):
            for r in ps.PairValueRecord:
                a, b = left.get(g), right.get(r.SecondGlyph)
                if a and b and kerned_here(a, b):
                    value, new = r.Value1.XAdvance, data['kern'].get(a + b, 0)
                    if value > old[a, b]:
                        new = max(new, value - move.get(g, (0, 0))[1] - move.get(r.SecondGlyph, (0, 0))[0])
                    r.Value1.XAdvance = int(new)
    raised = keep_clear(font, before, left, right)
    font['OS/2'].recalcAvgCharWidth(font)
    font['hhea'].advanceWidthMax = max(w for w, _ in hmtx.metrics.values())
    font.save(path)
    print(f'rhythm of {face}: {len(move)} glyphs spaced, {len(data["kern"])} kerned pairs, '
          f'{raised} accented pairs kept clear', flush=True)
    settle(path, face)


def settle(path, face):
    """Give the plain-letter pairs exactly their agreed values: a clearance exception worked out from the
    outlines can differ by a unit or two when points are redrawn. The difference goes into the glyph-pair
    lookup, so no other pair moves."""
    import uharfbuzz as hb
    data, font = pinned(face), TTFont(path, recalcTimestamp=False)
    cmap, gid, kern = font.getBestCmap(), font.getGlyphID, {**data['kern'], **data['kept']}
    shaper = hb.Font(hb.Face(hb.Blob(open(path, 'rb').read())))
    table, count = extra_kern(font), 0
    for a in LOWER + UPPER:
        for b in LOWER + UPPER:
            if not kerned_here(a, b):
                continue
            buf = hb.Buffer()
            buf.add_str(a + b)
            buf.guess_segment_properties()
            hb.shape(shaper, buf, {'kern': True, 'liga': False})
            left, right = cmap[ord(a)], cmap[ord(b)]
            off = kern.get(a + b, 0) - (buf.glyph_positions[0].x_advance - font['hmtx'][left][0])
            if off:
                add_extra(table, gid, left, right, off)
                count += 1
    if count:
        font.save(path)
    print(f'rhythm of {face}: {count} pairs set to the agreed value', flush=True)


def add_extra(table, gid, a, b, value):
    """Add `value` to the pair a, b of the glyph-pair lookup."""
    cover = table.Coverage.glyphs
    if a not in cover:
        at = sum(gid(g) < gid(a) for g in cover)
        cover.insert(at, a)
        table.PairSet.insert(at, ot.PairSet())
        table.PairSet[at].PairValueRecord = []
    records = table.PairSet[cover.index(a)].PairValueRecord
    record = next((r for r in records if r.SecondGlyph == b), None)
    if record is None:
        record = ot.PairValueRecord()
        record.SecondGlyph, record.Value1 = b, ot.ValueRecord()
        record.Value1.XAdvance = 0
        records.append(record)
        records.sort(key=lambda r: gid(r.SecondGlyph))
    record.Value1.XAdvance += value


def edges(font, names):
    """Leftmost and rightmost ink of each glyph on 10-unit rows from -350 up; the right edge grown by a row."""
    glyphs = font.getGlyphSet()
    lo, hi = np.full((len(names), 150), 1e6), np.full((len(names), 150), -1e6)
    for n, name in enumerate(names):
        pen = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(pen)

        def trace(points):
            for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
                t = np.linspace(0, 1, max(2, int(abs(y1 - y0) / 4) + 1))
                row = np.clip((y0 + (y1 - y0) * t + 350) // 10, 0, 149).astype(int)
                np.minimum.at(lo[n], row, x0 + (x1 - x0) * t)
                np.maximum.at(hi[n], row, x0 + (x1 - x0) * t)

        cur = start = None
        for op, args in pen.value:
            if op == 'moveTo':
                cur = start = args[0]
            elif op == 'lineTo':
                trace([cur, args[0]])
                cur = args[0]
            elif op == 'qCurveTo':
                if args[-1] is None:                   # a closed contour of off-curve points only (TrueType allows it)
                    first, last = args[0], args[-2]
                    cur = start = ((first[0] + last[0]) / 2, (first[1] + last[1]) / 2)
                    args = tuple(args[:-1]) + (start,)
                for i in range(len(args) - 1):
                    c, nxt = args[i], args[i + 1]
                    end = nxt if i == len(args) - 2 else ((c[0] + nxt[0]) / 2, (c[1] + nxt[1]) / 2)
                    trace([tuple((1 - u) ** 2 * cur[k] + 2 * (1 - u) * u * c[k] + u * u * end[k] for k in (0, 1))
                           for u in np.linspace(0, 1, 9)])
                    cur = end
            elif op == 'closePath':
                trace([cur, start])
                cur = start
    return lo, np.maximum(np.maximum(np.roll(hi, 1, 1), np.roll(hi, -1, 1)), hi)


def closest(font, lefts, rights):
    """Closest horizontal distance of every pair, kerning included."""
    single, matrix = latin_kern(font)
    c1, c2 = matrix.ClassDef1.classDefs, matrix.ClassDef2.classDefs
    table = np.array([[amount(c.Value1) for c in r.Class2Record] for r in matrix.Class1Record], float)
    kern = table[[c1.get(g, 0) for g in lefts]][:, [c2.get(g, 0) for g in rights]]
    row, col = {g: i for i, g in enumerate(lefts)}, {g: i for i, g in enumerate(rights)}
    for (a, b), v in pairs_of(single).items():
        if a in row and b in col:
            kern[row[a], col[b]] = v
    for (a, b), v in pairs_of(extra_kern(font)).items():
        if a in row and b in col:
            kern[row[a], col[b]] += v
    hi, lo = edges(font, lefts)[1], edges(font, rights)[0]
    return np.array([(font['hmtx'][g][0] - hi[i] + lo).min(1) + kern[i] for i, g in enumerate(lefts)])


def keep_clear(font, before, left, right):
    """Pair exceptions for accents and hooks that the new spacing would bring too close."""
    lefts, rights, gid = sorted(left), sorted(right), font.getGlyphID
    need = np.minimum(np.maximum(closest(before, lefts, rights), -200), CLEAR) - closest(font, lefts, rights)
    table, count = extra_kern(font), 0
    for i, j in zip(*np.where(need > .5)):
        a, b, v, cover = lefts[i], rights[j], int(np.ceil(need[i, j])), table.Coverage.glyphs
        if a not in cover:
            at = sum(gid(g) < gid(a) for g in cover)
            cover.insert(at, a)
            table.PairSet.insert(at, ot.PairSet())
            table.PairSet[at].PairValueRecord = []
        records = table.PairSet[cover.index(a)].PairValueRecord
        record = next((r for r in records if r.SecondGlyph == b), None)
        if record is None:
            record = ot.PairValueRecord()
            record.SecondGlyph, record.Value1 = b, ot.ValueRecord()
            record.Value1.XAdvance = 0
            records.append(record)
            records.sort(key=lambda r: gid(r.SecondGlyph))
        record.Value1.XAdvance += v
        count += 1
    return count


def check(path, face):
    """Letters and pairs of a font that are not spaced as pinned, measured by shaping them."""
    import uharfbuzz as hb
    font, data = TTFont(path), pinned(face)
    cmap, kern = font.getBestCmap(), {**data['kern'], **data['kept']}
    off = [ch for ch in LOWER + UPPER if tuple(data['set'][ch]) != (font['hmtx'][cmap[ord(ch)]][1],
                                                                  font['hmtx'][cmap[ord(ch)]][0])]
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    for a in LOWER + UPPER:
        for b in LOWER + UPPER:
            if kerned_here(a, b):
                buf = hb.Buffer()
                buf.add_str(a + b)
                buf.guess_segment_properties()
                hb.shape(shaper, buf, {'kern': True, 'liga': False})
                if buf.glyph_positions[0].x_advance - font['hmtx'][cmap[ord(a)]][0] != kern.get(a + b, 0):
                    off.append(a + b)
    return off
