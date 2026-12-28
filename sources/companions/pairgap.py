"""No two characters of the proportional family may touch (2026-12-27).

apply(): after all other spacing, every pair of Latin, Greek or Cyrillic letters, figures and punctuation whose outlines
come closer than LEAST units on any row is opened to OPEN units (CAPS after the Greek Upsilon of the Regular, the gap of
the Latin YT there). The amounts are added in the glyph-pair lookup whose values add up with the others'
(rhythm.extra_kern); every other pair keeps its spacing. They are measured from the outlines of the font being built, so
a redrawn letter needs no new data. Pairs pinned in rhythm.json are never touched. check() is the release check.

    python sources/companions/pairgap.py FONT...        # list the pairs that are too close
"""
import os
import sys
import unicodedata

import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

import rhythm

LEAST, OPEN, CAPS = 12, 20, 25                       # the tightest pinned pairs (fB, fE of the Regular) stand 12 apart
ROWS = np.arange(-350, 1100, 5)
RANGES = ((0x21, 0x7F), (0xA1, 0x180), (0x386, 0x3CF), (0x400, 0x460), (0x1E00, 0x2000), (0x2013, 0x2027))
UPSILON = 'ΥΎΫ'


def script(ch):
    if unicodedata.category(ch)[0] != 'L' or ch in 'ªºµ':
        return ''
    c = ord(ch)
    return 'greek' if 0x370 <= c < 0x400 or c >= 0x1F00 else 'cyrillic' if 0x400 <= c < 0x530 else 'latin'


def pinned(a, b):
    letters = rhythm.LOWER + rhythm.UPPER
    return a in letters and b in letters and rhythm.kerned_here(a, b)


def sides(glyphs, name):
    """Leftmost and rightmost ink of a glyph near each row."""
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    left, right, lines, at = np.full(len(ROWS), 1e6), np.full(len(ROWS), -1e6), [], None
    for op, args in pen.value:
        if op == 'moveTo':
            at = start = args[0]
        elif op == 'lineTo':
            lines.append((at, args[0]))
            at = args[0]
        elif op == 'qCurveTo':
            if args[-1] is None:                     # a contour without points on the curve
                at = start = tuple((p + q) / 2 for p, q in zip(args[-2], args[0]))
                args = args[:-1] + (at,)
            for i, c in enumerate(args[:-1]):
                last = i == len(args) - 2
                end = args[-1] if last else ((c[0] + args[i + 1][0]) / 2, (c[1] + args[i + 1][1]) / 2)
                t = np.linspace(0, 1, 9)[:, None]
                q = (1 - t) ** 2 * np.array(at) + 2 * t * (1 - t) * np.array(c) + t * t * np.array(end)
                lines += list(zip(q, q[1:]))
                at = end
        elif op == 'closePath':
            lines.append((at, start))
    for a, b in lines:
        low, high = sorted((a[1], b[1]))
        k = np.where((ROWS >= low - 2.5) & (ROWS <= high + 2.5))[0]
        if high == low:
            x = np.array([[min(a[0], b[0])], [max(a[0], b[0])]])
        else:
            x = np.tile(a[0] + (np.clip(ROWS[k], low, high) - a[1]) * (b[0] - a[0]) / (b[1] - a[1]), (2, 1))
        left[k], right[k] = np.minimum(left[k], x[0]), np.maximum(right[k], x[1])
    return left, right


def close(path):
    """{(glyph, glyph): (gap, the pair as text)} for the pairs that stand closer than LEAST, small capitals included."""
    font = TTFont(path)
    cmap, glyphs, width, out = font.getBestCmap(), font.getGlyphSet(), font['hmtx'], {}
    with open(path, 'rb') as f:
        shaper = hb.Font(hb.Face(hb.Blob(f.read())))
    chars = [chr(c) for c in sorted(cmap) if any(a <= c < b for a, b in RANGES) and unicodedata.category(chr(c))[0] in 'LNPS'
             and font['glyf'][cmap[c]].numberOfContours]
    small = [chr(c) for c in sorted(cmap) if cmap[c] + '.sc' in width.metrics and script(chr(c)) and not chr(c).isupper()]
    for some, end, features in ((chars, '', {}), (small, '.sc', {'smcp': True})):
        names = [cmap[ord(c)] + end for c in some]
        edge = [sides(glyphs, n) for n in names]
        lefts, scripts = np.array([e[0] for e in edge]), np.array([script(c) for c in some])
        for i, a in enumerate(some):
            gap = (lefts - edge[i][1]).min(1)
            ok = (scripts == scripts[i]) | (scripts == '') if scripts[i] else np.ones(len(some), bool)
            for j in np.where(ok & (gap + width[names[i]][0] < LEAST + 160))[0]:
                buf = hb.Buffer()
                buf.add_str(a + some[j])
                buf.guess_segment_properties()
                hb.shape(shaper, buf, {'liga': False, 'ccmp': False, **features})
                got = [font.getGlyphName(g.codepoint) for g in buf.glyph_infos]
                now = gap[j] + buf.glyph_positions[0].x_advance + buf.glyph_positions[1].x_offset
                if got == [names[i], names[j]] and now < LEAST and (end or not pinned(a, some[j])):
                    out[names[i], names[j]] = float(now), a + some[j] + end
    return out


def apply(path, face):
    pairs = close(path)
    font = TTFont(path, recalcTimestamp=False)
    table = rhythm.extra_kern(font)
    for (a, b), (gap, text) in pairs.items():
        caps = face.endswith('-Regular') and text[0] in UPSILON and unicodedata.category(text[1]) == 'Lu'
        rhythm.add_extra(table, font.getGlyphID, a, b, int(np.ceil((CAPS if caps else OPEN) - gap)))
    font.save(path)
    print(f'{face}: {len(pairs)} touching pairs opened', flush=True)
    return pairs


def check(path):
    return [f'{text} ({gap:.0f})' for gap, text in sorted(close(path).values())]


if __name__ == '__main__':
    for f in sys.argv[1:]:
        found = check(f)
        print(os.path.basename(f), len(found), 'pairs too close', ' '.join(found[:60]))
