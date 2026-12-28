"""Put the small capitals into a proportional Arboryx face (2026-12-06).

install(font, style) adds, to a TTFont of Arboryx-<style>:
  - one `.sc` glyph for every lowercase letter that sc.py draws or the composer can build from it
    (a-z, the special letters, every precomposed accented letter, ď ľ ť);
  - base-to-mark anchors for them, taken from the lowercase letter and moved to the small capital;
  - GSUB `smcp` (lowercase and the f-ligatures -> small capitals) and `c2sc` (capitals -> small capitals);
  - class kerning between the small capitals, measured from their outlines (xkern).
prototype(style, out) applies it to the released face and writes the result.
"""
import copy
import os
import sys
import unicodedata as ud
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString  # noqa: E402
from fontTools.ttLib import TTFont, newTable  # noqa: E402
from fontTools.ttLib.tables import otTables as ot  # noqa: E402

import compose as Cmp  # noqa: E402
import kit  # noqa: E402
import marks as M  # noqa: E402
import sc  # noqa: E402
import scgen  # noqa: E402
from paths import ROOT  # noqa: E402

STYLES = {'Regular': 'R', 'Bold': 'B', 'Italic': 'I', 'BoldItalic': 'BI'}
SC_TOP = sc.SC_H + 72            # where the accent of a small capital starts (lowercase: 592 over a 520 x-height)
CAPITAL = {'ı': 'I', 'ȷ': 'J', 'ß': 'ẞ'}
LETTERS = ('abcdefghijklmnopqrstuvwxyzıȷæœøđðþħłŋŧßĳ'      # kerned among themselves (xkern)
           'αβγδεζηθικλμνξοπρστυφχψω' 'абвгдежзийклмнопрстуфхцчшщъыьэюя')


def capital_of(ch):
    return CAPITAL.get(ch, ch.upper())


def covered(cmap):
    """Code points of the lowercase letters that get a small capital."""
    out = []
    for cp in sorted(cmap):
        ch = chr(cp)
        if not ch.islower() or (cp > 0x24F and not 0x1E00 <= cp <= 0x1EFF):
            continue
        if ch in sc.SOURCE or cp in Cmp.APOSTROPHE or cp == 0x123 or Cmp.composable(cp, sc.SC):
            out.append(cp)
    return out


# ------------------------------------------------------------------ drawing
_original_anchors = Cmp.anchors


def sc_anchors(p, ch, shape, ref):
    """Attachment points of a small capital: the capital's points, the accent starting at SC_TOP."""
    a = _original_anchors(p, capital_of(ch), shape, ref)
    for kind in ('top', 'dot'):
        a[kind] = (a[kind][0], SC_TOP)
    a['horn'] = (a['horn'][0], a['horn'][1] * sc.SY)
    return a


def apostrophe(p, cp):
    """ľ: the apostrophe-shaped caron stands beside the letter, at the small capital's top."""
    base = Cmp.APOSTROPHE[cp]
    shape, lsb, ref, rsb = sc.SC[base](p)
    s = kit.Shape(shape)
    left = p.SC * sc.SX_W + 20 + p.v(40, 34, 38, 32)
    size = p.v(92, 112, 88, 108) * .92
    mark = M._comma(p, left + size / 2, sc.SC_H + 34, size)
    s.add(mark)
    right = max(Cmp.bounds(s)[2], ref)
    return s, lsb, ref, max(rsb, right - ref + 14), sc_anchors(p, base, shape, ref)


def glyph_of(p, cp):
    """(shape, lsb, ref, rsb, anchors) of the small capital of the lowercase letter cp."""
    ch = chr(cp)
    if cp in Cmp.APOSTROPHE and Cmp.APOSTROPHE[cp] == 'l':
        return apostrophe(p, cp)
    if cp in Cmp.APOSTROPHE:            # a small capital D or T has the capital's shape: the caron stands above, as on Ď Ť
        Cmp.anchors = sc_anchors
        try:
            return Cmp.compose(p, None, sc.SC, (Cmp.APOSTROPHE[cp], [0x30C]))
        finally:
            Cmp.anchors = _original_anchors
    if ch in sc.SOURCE:
        shape, lsb, ref, rsb = sc.SC[ch](p)
        return shape, lsb, ref, rsb, sc_anchors(p, ch, shape, ref)
    Cmp.anchors = sc_anchors
    try:
        return Cmp.compose(p, cp, sc.SC)
    finally:
        Cmp.anchors = _original_anchors


def base_letter(cp):
    ch = chr(cp)
    if ch in sc.SOURCE:
        return ch
    if cp in Cmp.APOSTROPHE:
        return Cmp.APOSTROPHE[cp]
    if cp == 0x123:
        return 'g'
    base, seq = Cmp.decompose(cp)
    if base in 'ij' and any(M.MARKS[m][0] in M.ABOVE for m in seq):
        base = {'i': 'ı', 'j': 'ȷ'}[base]
    return base


# ------------------------------------------------------------------ tables
def add_glyphs(font, p, cps):
    cmap = font.getBestCmap()
    glyf = font['glyf']
    made, base_of = {}, {}
    for cp in cps:
        name = cmap[cp] + '.sc'
        made[cp] = name
        base_of[name] = base_letter(cp)
        if name in glyf.glyphs:                    # already there (carried in with its hinting)
            continue
        shape, lsb, ref, rsb, _ = glyph_of(p, cp)
        off = lsb + (sc.ITALIC_OFFSET if p.italic else 0)
        g = kit.ttglyph(kit.finish(p, shape, off))
        glyf[name] = g
        g.recalcBounds(glyf)
        font['hmtx'][name] = (int(round(ref + lsb + rsb)), getattr(g, 'xMin', 0))
    order = list(dict.fromkeys(font.getGlyphOrder() + list(made.values())))
    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    font['maxp'].numGlyphs = len(order)
    if 'GDEF' in font and font['GDEF'].table.GlyphClassDef:
        for name in made.values():
            font['GDEF'].table.GlyphClassDef.classDefs[name] = 1
    return made, base_of


def centre(font, name):
    g = font['glyf'][name]
    g.recalcBounds(font['glyf'])
    return (g.xMin + g.xMax) / 2


def move_anchors(font, p, made, base_of):
    """Base-to-mark anchors of the small capitals, from the lowercase letters they stand for."""
    from assemble import DRAWN
    cmap = font.getBestCmap()
    tan = kit.TAN if p.italic else 0
    dx = {}
    for letter in set(base_of.values()):
        lc_name = cmap[ord(letter)]
        sc_name = lc_name + '.sc'
        if sc_name not in font['glyf'].glyphs:
            continue
        shape, _, ref, _ = sc.SC[letter](p)
        x0, _, x1, _ = Cmp.bounds(shape)
        rel_sc = sc_anchors(p, letter, shape, ref)['top'][0] - (x0 + x1) / 2
        if letter in DRAWN:
            lshape, _, lref, _ = DRAWN[letter](p)
            y0, _, y1, _ = Cmp.bounds(lshape)
            rel_lc = _original_anchors(p, letter, lshape, lref)['top'][0] - (y0 + y1) / 2
        else:
            rel_lc = rel_sc
        dx[letter] = (centre(font, sc_name) + rel_sc) - (centre(font, lc_name) + rel_lc)
    top_of = {}
    for letter in dx:
        lshape, _, lref, _ = DRAWN[letter](p) if letter in DRAWN else (None, 0, 0, 0)
        top_of[letter] = _original_anchors(p, letter, lshape, lref)['top'][1] if lshape is not None else 592
    lookups = []
    for look in font['GPOS'].table.LookupList.Lookup:
        t, subs = look.LookupType, look.SubTable
        if t == 9:
            t, subs = subs[0].ExtensionLookupType, [x.ExtSubTable for x in subs]
        if t == 4:
            lookups += subs
    added = 0
    for st in lookups:
        cover, array = st.BaseCoverage.glyphs, st.BaseArray.BaseRecord
        for cp, name in made.items():
            lc_name = name[:-3]
            letter = base_of[name]
            if lc_name not in cover or letter not in dx:
                continue
            record = copy.deepcopy(array[cover.index(lc_name)])
            shift = SC_TOP - top_of[letter]
            for anchor in record.BaseAnchor:
                if anchor is None:
                    continue
                ay = anchor.YCoordinate
                dy = shift if ay > 300 else 0
                if ay > 300 and ay < 560 and letter not in 'bdfhklſþßtđħł':     # horns sit lower on the small capital
                    dy = sc.SC_H - 520
                anchor.XCoordinate = int(round(anchor.XCoordinate + dx[letter] + dy * tan))
                anchor.YCoordinate = int(round(ay + dy))
            cover.append(name)
            array.append(record)
            added += 1
        st.BaseCoverage.glyphs = cover
        st.BaseArray.BaseCount = len(array)
    return added


def single(mapping):
    st = ot.SingleSubst()
    st.mapping = dict(mapping)
    return 1, st


def multiple(mapping):
    st = ot.MultipleSubst()
    st.mapping = {k: list(v) for k, v in mapping.items()}
    return 2, st


def shift_lookups(gsub, by):
    """Add `by` to every lookup index the table refers to: in its features and in contextual lookups."""
    for record in gsub.FeatureList.FeatureRecord:
        record.Feature.LookupListIndex = [i + by for i in record.Feature.LookupListIndex]
    seen = set()

    def walk(obj):
        if id(obj) in seen:
            return
        seen.add(id(obj))
        if isinstance(obj, (list, tuple)):
            for item in obj:
                walk(item)
        elif hasattr(obj, '__dict__'):
            if type(obj).__name__ == 'SubstLookupRecord':
                obj.LookupListIndex += by
                return
            for value in vars(obj).values():
                walk(value)
    for look in gsub.LookupList.Lookup:
        if hasattr(look, 'ensureDecompiled'):
            look.ensureDecompiled(recurse=True)
        walk(look.SubTable)


def add_gsub(font, made):
    cmap = font.getBestCmap()
    gsub = font['GSUB'].table
    lower = {cmap[cp]: name for cp, name in made.items()}
    for cp, glyph in ((0x131, 'i'), (0x237, 'j')):               # dotless forms, already in place after ccmp
        if cp in cmap and cmap[ord(glyph)] in lower:
            lower[cmap[cp]] = lower[cmap[ord(glyph)]]
    caps = {}
    for cp, name in cmap.items():
        ch = chr(cp)
        if ((ch.isupper() or ud.category(ch) == 'Lt') and len(ch.lower()) == 1
                and ord(ch.lower()) in made and cp not in made):
            caps[name] = made[ord(ch.lower())]
    for low, cap in scgen.NEWER_PAIRS.items():
        if low in made and cap in cmap:
            caps[cmap[cap]] = made[low]
    if 0x1E9E in cmap and 0xDF in made:
        caps[cmap[0x1E9E]] = made[0xDF]
    ligatures = {}
    for look in gsub.LookupList.Lookup:
        for st in look.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            for first, ligs in getattr(st, 'ligatures', {}).items():
                for lig in ligs:
                    parts = [first] + list(lig.Component)
                    seq = [lower.get(n) for n in parts]
                    if all(seq) and lig.LigGlyph not in ligatures:
                        ligatures[lig.LigGlyph] = seq
    sharp = cmap.get(0xDF)
    if sharp in lower and ord('s') in cmap and cmap[ord('s')] in lower:     # ß sets as SS, as capitals do: the
        ligatures[sharp] = [lower[cmap[ord('s')]]] * 2                      # small sharp S reads as B at text sizes
        del lower[sharp]
    dotted = cmap.get(0x130)                       # İ: small capital of the dotted i in Turkish, Azeri and Crimean Tatar
    turkish = None
    if dotted and dotted + '.sc' in font['glyf'].glyphs and ord('i') in cmap and cmap[ord('i')] in lower:
        caps[dotted] = dotted + '.sc'
        turkish = dict(lower)
        turkish[cmap[ord('i')]] = dotted + '.sc'
    plan = {'smcp': [multiple(ligatures), single(lower)] if ligatures else [None, single(lower)], 'c2sc': [single(caps)]}
    if turkish:
        plan['smcp-tr'] = [None, single(turkish)]        # shares the ligature lookup of smcp (Mono has none)
    # The new lookups go first in the list, so that smcp and c2sc run before liga (fontspector checks this,
    # and it is what makes ffi in small capitals three small capitals, not the ligature of lowercase letters).
    # Every lookup index in the table moves up by their number.
    made_lookups, fresh = [], {}
    shared = None
    for tag, items in sorted(plan.items()):
        indices = []
        for kind, st in [x for x in items if x]:
            look = ot.Lookup()
            look.LookupType, look.LookupFlag, look.SubTable, look.SubTableCount = kind, 0, [st], 1
            indices.append(len(made_lookups))
            made_lookups.append(look)
        if tag == 'smcp':
            shared = indices[0] if ligatures else None
        if tag == 'smcp-tr' and shared is not None:
            indices = [shared] + indices
        record = ot.FeatureRecord()
        record.FeatureTag = tag.split('-')[0]
        record.Feature = ot.Feature()
        record.Feature.FeatureParams = None
        record.Feature.LookupListIndex = indices
        record.Feature.LookupCount = len(indices)
        fresh[tag] = record
    shift_lookups(gsub, len(made_lookups))
    gsub.LookupList.Lookup = made_lookups + list(gsub.LookupList.Lookup)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    old = list(gsub.FeatureList.FeatureRecord)
    ordered = sorted(old + list(fresh.values()), key=lambda r: r.FeatureTag)
    where = {id(r): i for i, r in enumerate(ordered)}
    remap = {i: where[id(r)] for i, r in enumerate(old)}
    new = [where[id(r)] for k, r in fresh.items() if k != 'smcp-tr']
    seen = set()
    for script in gsub.ScriptList.ScriptRecord:
        for system in [script.Script.DefaultLangSys] + [x.LangSys for x in script.Script.LangSysRecord]:
            if system is None or id(system) in seen:
                continue
            seen.add(id(system))
            system.FeatureIndex = sorted([remap[i] for i in system.FeatureIndex] + new)
            system.FeatureCount = len(system.FeatureIndex)
    if turkish:
        general, tr = where[id(fresh['smcp'])], where[id(fresh['smcp-tr'])]
        for script in gsub.ScriptList.ScriptRecord:
            if script.ScriptTag != 'latn':
                continue
            have = {r.LangSysTag: r for r in script.Script.LangSysRecord}
            for tag in ('AZE ', 'CRT ', 'TRK '):
                record = have.get(tag)
                if record is None:
                    record = ot.LangSysRecord()
                    record.LangSysTag = tag
                    record.LangSys = copy.deepcopy(script.Script.DefaultLangSys)
                    script.Script.LangSysRecord.append(record)
                else:
                    record.LangSys = copy.deepcopy(record.LangSys)
                record.LangSys.FeatureIndex = sorted(tr if i == general else i for i in record.LangSys.FeatureIndex)
                record.LangSys.FeatureCount = len(record.LangSys.FeatureIndex)
            script.Script.LangSysRecord.sort(key=lambda r: r.LangSysTag)
            script.Script.LangSysCount = len(script.Script.LangSysRecord)
    gsub.FeatureList.FeatureRecord = ordered
    gsub.FeatureList.FeatureCount = len(ordered)
    return len(lower), len(caps), len(ligatures)


def add_kerning(font, style, made, path):
    """Class kerning between the small capitals (xkern), added to the kern feature."""
    import xkern
    cmap = font.getBestCmap()
    sc_cmap = {cp: name for cp, name in made.items()}
    metrics = {n: font['hmtx'][n] for n in font.getGlyphOrder()}
    stem = {'Regular': 88, 'Bold': 142, 'Italic': 86, 'BoldItalic': 140}[style]
    saved = xkern.LETTERS
    xkern.LETTERS = LETTERS
    try:
        fea = xkern.kern_feature(font, sc_cmap, metrics, SimpleNamespace(S=stem, aim={}))
    finally:
        xkern.LETTERS = saved
    font.save(path)
    work = TTFont(path)
    del work['GPOS']
    addOpenTypeFeaturesFromString(work, 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + fea,
                                  tables=['GPOS'])
    new = work['GPOS'].table.LookupList.Lookup
    table = font['GPOS'].table
    first = len(table.LookupList.Lookup)
    table.LookupList.Lookup.extend(copy.deepcopy(new))
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    added = list(range(first, first + len(new)))
    done = set()
    for r in table.FeatureList.FeatureRecord:
        if r.FeatureTag == 'kern' and id(r.Feature) not in done:
            done.add(id(r.Feature))
            r.Feature.LookupListIndex = list(r.Feature.LookupListIndex) + added
            r.Feature.LookupCount = len(r.Feature.LookupListIndex)
    return sum(1 for ln in fea.splitlines() if ln.strip().startswith('pos @'))


def _single_lookup(gsub, tag):
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == tag:
            for i in record.Feature.LookupListIndex:
                st = gsub.LookupList.Lookup[i].SubTable[0]
                if hasattr(st, 'mapping') and gsub.LookupList.Lookup[i].LookupType == 1:
                    return st.mapping
    raise KeyError(tag)


# Glyphs fontspector's missing_small_caps_glyphs lists although they have no small capital: the letters
# of the IPA and the like (no capital exists), and a few symbols it takes for capitals.
EXTRA_CAPITALS = (0xA7CB, 0x256, 0x264, 0x299, 0x1DA4, 0x2117, 0x211A, 0x2271) + tuple(range(0x2550, 0x256D))


def fill_identity(font):
    """The cased letters that have no small capital map to themselves in smcp and c2sc, so that every one of
    them takes part in the features (the Google Fonts profile asks for it). Run after hinting: ttfautohint
    would otherwise hint those letters as small capitals."""
    cmap = font.getBestCmap()
    gsub = font['GSUB'].table
    lower, caps = _single_lookup(gsub, 'smcp'), _single_lookup(gsub, 'c2sc')
    glyphs = set(font.getGlyphOrder())
    for cp, name in cmap.items():
        cat = ud.category(chr(cp))
        if cat == 'Ll' and name not in lower and name not in caps.values():
            lower[name] = name
        if (cat in ('Lu', 'Lt') or cp in EXTRA_CAPITALS) and name not in caps:
            caps[name] = name
    for name in glyphs:
        if name.endswith('.sc') and name not in caps:
            caps[name] = name
    font['OS/2'].recalcAvgCharWidth(font)             # the glyphs added change the average (fontspector xavgcharwidth)
    return len(lower), len(caps)


SPLIT = {0x1F0: ('j', 0x30C), 0x1E96: ('h', 0x331), 0x1E97: ('t', 0x308), 0x1E98: ('w', 0x30A), 0x1E99: ('y', 0x30A)}


def add_split(font):
    """smcp for the letters that are a small letter with a mark and no capital (ǰ ẖ ẗ ẘ ẙ): the small capital of the
    base letter and the mark, which GPOS attaches (the Mono has no hand-drawn composites of them, as the Arboryx does)."""
    cmap = font.getBestCmap()
    lines = []
    for cp, (letter, mark) in SPLIT.items():
        base = cmap.get(ord(letter), '') + '.sc'
        if cp in cmap and mark in cmap and base in font.getGlyphOrder() and cmap[cp] + '.sc' not in font.getGlyphOrder():
            lines.append(f'  sub {cmap[cp]} by {base} {cmap[mark]};')
    if not lines:
        return 0
    work = TTFont()
    work.setGlyphOrder(font.getGlyphOrder())
    fea = '\n'.join(['languagesystem DFLT dflt;', 'feature smcp {', *lines, '} smcp;', ''])
    addOpenTypeFeaturesFromString(work, fea, tables=['GSUB'])
    new = work['GSUB'].table.LookupList.Lookup
    gsub = font['GSUB'].table
    start = len(gsub.LookupList.Lookup)
    gsub.LookupList.Lookup.extend(new)
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)
    added = list(range(start, start + len(new)))
    seen = set()
    for record in gsub.FeatureList.FeatureRecord:
        if record.FeatureTag == 'smcp' and id(record.Feature) not in seen:
            seen.add(id(record.Feature))
            record.Feature.LookupListIndex = list(record.Feature.LookupListIndex) + added
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    return len(lines)


def finish(font, style, mono=False):
    """After hinting and the Cyrillic layout: anchors of the generated small capitals whose capitals only have
    them now, and the identity entries (fill_identity)."""
    p = kit.P(STYLES[style], mono=mono)
    cps = set() if mono else covered(font.getBestCmap())
    _, info = scgen.add_glyphs(font, p, STYLES[style], set(cps), mono)      # the glyphs exist: this only measures them
    anchors = scgen.move_anchors(font, p, info)
    split = add_split(font) if mono else 0
    return dict(anchored=anchors, identity=fill_identity(font), split=split)


def install_mono(font, style):
    """Arboryx Mono: every small capital is made from the capital (scgen), keeping the capital's place in the
    573 cell; no kerning, no ligatures."""
    p = kit.P(STYLES[style], mono=True)
    made, info = scgen.add_glyphs(font, p, STYLES[style], set(), mono=True)
    anchors = scgen.move_anchors(font, p, info)
    counts = add_gsub(font, made)
    return dict(generated=len(info), anchored=anchors, smcp_caps_ligs=counts)


def install(font, style, scratch):
    p = kit.P(STYLES[style])
    cps = covered(font.getBestCmap())
    made, base_of = add_glyphs(font, p, cps)
    anchors = move_anchors(font, p, made, base_of)
    more, info = scgen.add_glyphs(font, p, STYLES[style], set(made))     # Greek, Cyrillic and the rest, from the capitals
    anchors += scgen.move_anchors(font, p, info)
    everything = {**made, **more}
    counts = add_gsub(font, everything)
    pairs = add_kerning(font, style, everything, scratch)
    return dict(glyphs=len(made), generated=len(info), anchored=anchors, smcp_caps_ligs=counts, kern_pairs=pairs)


def prototype(style, out):
    font = TTFont(os.path.join(ROOT, 'fonts', 'ttf', f'Arboryx-{style}.ttf'))
    info = install(font, style, out + '.tmp')
    font.save(out)
    os.unlink(out + '.tmp')
    print(style, info)
    return info
