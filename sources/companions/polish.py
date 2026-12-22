"""Table-level corrections applied to the finished, hinted fonts (2026-12-06), the ones the Google Fonts profile
(fontspector) asks for and that touch no outline and no hinting instruction.

  copyright   name ID 0 in the form Google Fonts expects: "Copyright YEAR The Arboryx Project Authors (URL)"; the
              holder is named in AUTHORS.txt and OFL.txt (the owner decision of 2026-12-04 named Mark Lloyd in
              the notice itself, which the profile fails)
  separators  U+2028 and U+2029 map to the space glyph (no ink), as they already do in Arboryx Mono
  soft dots   the dot of i, j and the other soft-dotted letters goes under every mark of combining class 230 (above),
              not only the marks ccmp already listed (the breathing marks U+0312-0314 and U+0342 were missing)
  overlaps    the glyphs whose contours overlap get the OVERLAP_SIMPLE flag, as the profile wants
"""
import json
import os
import unicodedata as ud

COPYRIGHT = 'Copyright 2026 The Arboryx Project Authors (https://github.com/wmarklloyd/arboryx)'
OVERLAP_SIMPLE = 0x40
OVERLAP_COMPOUND = 0x400


def copyright_notice(font):
    n = 0
    for record in font['name'].names:
        if record.nameID == 0:
            record.string = COPYRIGHT
            n += 1
    return n


def separators(font):
    added = []
    space = font.getBestCmap().get(0x20)
    for table in font['cmap'].tables:
        if not table.isUnicode():
            continue
        for cp in (0x2028, 0x2029):
            if cp not in table.cmap and (table.format in (12, 13) or cp <= 0xFFFF):
                table.cmap[cp] = space
                added.append(cp)
    return sorted(set(added))


def _above_marks(font):
    cmap = font.getBestCmap()
    return [name for cp, name in sorted(cmap.items())
            if 0x300 <= cp < 0x370 and ud.combining(chr(cp)) == 230]


def soft_dots(font):
    """Add the marks above to the last lookahead of every ccmp rule that turns i and j into their dotless forms."""
    if 'GSUB' not in font:
        return 0
    gsub = font['GSUB'].table
    wanted = _above_marks(font)
    used = set()
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == 'ccmp':
            used.update(record.Feature.LookupListIndex)
    added = 0
    for index in sorted(used):
        lookup = gsub.LookupList.Lookup[index]
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if type(sub).__name__ != 'ChainContextSubst' or sub.Format != 3:
                continue
            base = sub.InputCoverage[0].glyphs
            if 'i' not in base and 'j' not in base:
                continue
            marks = sub.LookAheadCoverage[-1]
            have = set(marks.glyphs)
            if 'acutecomb' not in have:
                continue                        # not the rule of the marks above
            extra = [m for m in wanted if m not in have]
            if extra:
                marks.glyphs = sorted(have | set(extra), key=font.getGlyphID)
                added += len(extra)
    return added


def overlapping(font):
    """Names of the glyphs the profile's overlaps_bit check reports as overlapping, per face (overlaps.json, taken from
    its report on the fonts without the flag; the check's own test is not one a second program reproduces: it finds
    outlines that only touch, and a flag set on a glyph without overlaps is reported too, and changes how FreeType
    draws that glyph). Regenerate the list after a change to the outlines: run the check, then
    `python sources/companions/overlaps.py REPORT.md ...`."""
    ps = next(r.toUnicode() for r in font['name'].names if r.nameID == 6)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'overlaps.json'), encoding='utf-8') as f:
        return [n for n in json.load(f).get(ps, []) if n in font.getGlyphOrder()]


def set_overlap_flags(font, names):
    glyf = font['glyf']
    for name in names:
        g = glyf[name]
        if g.isComposite():
            g.components[0].flags |= OVERLAP_COMPOUND
        elif len(g.flags):
            g.flags[0] |= OVERLAP_SIMPLE


VERSION = '3.101'


def set_version(font):
    name = font['name']
    old = name.getDebugName(5).split()[-1]
    for record in name.names:
        if record.nameID in (3, 5):
            record.string = record.toUnicode().replace(old, VERSION)
    font['head'].fontRevision = float(VERSION)


def polish(font, summary=False):
    set_version(font)
    report = dict(copyright=copyright_notice(font), separators=separators(font), soft_marks=soft_dots(font))
    names = overlapping(font)
    set_overlap_flags(font, names)
    report['overlaps'] = len(names) if summary else names
    return report
