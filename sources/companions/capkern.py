"""Kerning of the hand-drawn capitals (handuc.py) against what rhythm.py does not pin: lowercase + capital and
punctuation pairs (2026-12-15).

The capitals' sidebearings and their capital and capital + lowercase pairs are pinned in rhythm.json, refitted for the
new drawings so that every pair keeps the optical gap it had in the release before them (proximity measure of
rhythm.py: p 4, c 200 between capitals, p 2, c 80 otherwise; changes capped at 60 units). The other pairs kept the base
font's class kerning, made for the old capitals: capkern.json holds the change to each one, applied once to its class
(so the accented forms follow). apply() runs after rhythm.apply() in build.package(). Study files:
build/pro-pass-2026-12-15/ (capfit.py, kerncheck.py).
"""
import json
import os

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

import rhythm

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capkern.json')


def _glyph_pair(lookups, a, b):
    """The glyph-pair record of a + b, when one comes before the class matrix that would otherwise kern them."""
    for subs in lookups:
        for s in subs:
            if a not in s.Coverage.glyphs:
                continue
            if s.Format == 1:
                for r in s.PairSet[s.Coverage.glyphs.index(a)].PairValueRecord:
                    if r.SecondGlyph == b:
                        return r
                continue
            if s.ClassDef2.classDefs.get(b, 0):
                return None
    return None


def apply(path, face):
    with open(DATA, encoding='utf-8') as f:
        pairs = json.load(f).get(face, {})
    if not pairs:
        return
    font = TTFont(path, recalcTimestamp=False)
    cmap, lookups, done = font.getBestCmap(), rhythm.kern_lookups(font), set()
    for pair, delta in pairs.items():
        a, b = cmap[ord(pair[0])], cmap[ord(pair[1])]
        single = _glyph_pair(lookups, a, b)
        if single is not None:                            # a glyph pair ahead of the classes wins: change it
            if single.Value1 is None:
                single.Value1 = ot.ValueRecord()
                single.Value1.XAdvance = 0
            single.Value1.XAdvance = (single.Value1.XAdvance or 0) + delta
            continue
        for li, subs in enumerate(lookups):
            cell = next(((li, si, s.ClassDef1.classDefs.get(a, 0), s.ClassDef2.classDefs.get(b, 0), s)
                         for si, s in enumerate(subs) if s.Format == 2 and a in s.Coverage.glyphs
                         and s.ClassDef2.classDefs.get(b, 0)), None)
            if cell:
                break
        if cell is None:                                  # no class of its own: a glyph-pair exception
            rhythm.add_extra(rhythm.extra_kern(font), font.getGlyphID, a, b, delta)
            continue
        key = cell[:4]
        assert key not in done, f'{pair}: its class cell is already changed'
        done.add(key)
        record = cell[4].Class1Record[cell[2]].Class2Record[cell[3]]
        if record.Value1 is None:
            record.Value1 = ot.ValueRecord()
            record.Value1.XAdvance = 0
        record.Value1.XAdvance = (record.Value1.XAdvance or 0) + delta
    font.save(path)
    print(f'capital kerning of {face}: {len(pairs)} pairs', flush=True)
