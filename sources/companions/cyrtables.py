"""Cyrillic in the finished fonts: what each glyph is made of, and the tables around it.

Letters that share their shape with a Latin letter are copies of the finished Latin glyph (their own
glyphs, not a second code point on one glyph, so that text copied out of a document stays Cyrillic).
The rest are drawn in cyrillic.py, or put together from such a letter and an accent. The localised
forms (Bulgarian, Bashkir, Serbian and Macedonian) are reached through the `locl` feature.

The companions (assemble.py) add everything to their drafts. The Regulars (regular.py) add it to the
draft that is hinted and carry the new glyphs into the base font. There is no composite glyph in these
fonts, and none is added.
"""
import copy
import io
import os
import unicodedata as ud
from types import SimpleNamespace

import numpy as np
import uharfbuzz as hb
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

import compose as C
import kern as K
import kit
import marks as M
import xkern
from cyrillic import CYR, FIT_AS, ITALIC_SIDES, LOCL, SIDES
from mono import CELL, Mono, inside

# Google Fonts' Cyrillic Core, and the letters Macedonian adds
CORE = ('ЁЂЄІЇЈЉЊЋЎЏАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюяёђєіїјљњћўџ'
        'ҐґҒғҖҗҚқҢңҮүҰұҲҳҶҷҺһӘәӢӣӨөӮӯ')
BULGARIAN = 'ѢѣѪѫ'                                 # yat and big yus (2026-12-06): the auxiliary letters of Google Fonts' Bulgarian
BASHKIR = 'ҘҙҠҡҪҫ'                                 # the letters Bashkir adds (2026-12-27)
# what Google Fonts' Cyrillic Plus has besides (2026-12-27): with the six Bashkir letters the fonts cover enough of that set for
# fontspector to ask for every language in it (Chuvash, Komi, Udmurt, Mari, Sakha, Kabardian ...)
PLUS = 'ҔҕҜҝҤҥҸҹӀӏӐӑӔӕӖӗӜӝӞӟӤӥӦӧӰӱӲӳӴӵ'
LETTERS = ''.join(sorted(set(CORE) | set('ЀЃЅЌЍѐѓѕќѝ') | set(BULGARIAN) | set(BASHKIR) | set(PLUS)))
HOMOGLYPHS = dict(zip('АВЕКМНОРСТХІЈЅҮаеорсухіјѕһЁёЇїЀѐ', 'ABEKMHOPCTXIJSYaeopcyxijshËëÏïÈè'))
HOMOGLYPHS.update(zip('Ҫҫ' 'ӀӏӐӑӔӕӖӗӦӧӱ', 'Çç' 'IIĂăÆæĔĕÖöÿ'))
ITALIC_HOMOGLYPHS = dict(zip('ипт' 'йӣѝӥ', 'unm' 'ŭūùü'))
ACCENTED = {'Ѓ': ('Г', 0x301), 'Ќ': ('К', 0x301), 'Ѝ': ('И', 0x300), 'Й': ('И', 0x306), 'Ӣ': ('И', 0x304),
            'Ў': ('У', 0x306), 'Ӯ': ('У', 0x304), 'ѓ': ('г', 0x301), 'ќ': ('к', 0x301), 'ѝ': ('и', 0x300),
            'й': ('и', 0x306), 'ӣ': ('и', 0x304), 'ў': ('у', 0x306), 'ӯ': ('у', 0x304),
            'Ӝ': ('Ж', 0x308), 'ӝ': ('ж', 0x308), 'Ӟ': ('З', 0x308), 'ӟ': ('з', 0x308), 'Ӥ': ('И', 0x308), 'ӥ': ('и', 0x308),
            'Ӱ': ('У', 0x308), 'Ӵ': ('Ч', 0x308), 'ӵ': ('ч', 0x308), 'Ӳ': ('У', 0x30B), 'ӳ': ('у', 0x30B)}
# the Latin letters of the Regular whose own accents its accented Cyrillic letters take
DONORS = {(0x300, True): 'Ù', (0x301, True): 'Ú', (0x304, True): 'Ū', (0x306, True): 'Ŭ',
          (0x300, False): 'ù', (0x301, False): 'ú', (0x304, False): 'ū', (0x306, False): 'ŭ',
          (0x308, True): 'Ü', (0x308, False): 'ü', (0x30B, True): 'Ű', (0x30B, False): 'ű'}
LANGUAGES = {'BGR ': 'BGR', 'BSH ': 'BSH', 'MKD ': 'SRB', 'SRB ': 'SRB'}
REGULAR_STEM = 88
PARTED = 'їЇʼïÏ'                                # see part_dots (the Latin ï and Ï have the same wide dots)
ASCII = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
BESIDE = '()[]{}?!.,:;-–—\'"‘’‚“”„«»‹›'            # the punctuation they are checked against


def uni(ch):
    return 'uni%04X' % ord(ch)


def localised(italic):
    """tag -> {character: what stands for it}: ('draw', glyph name) or ('copy', Latin letter)."""
    drawn = lambda tag, chars: {c: ('draw', f'{uni(c)}.locl{tag}') for c in chars}
    bgr = drawn('BGR', 'ДЛФвжзлю')
    srb = drawn('SRB', 'б')
    if italic:
        bgr.update({'к': ('copy', 'k'), 'д': ('draw', 'uni0434.loclSRB')})
        srb.update(drawn('SRB', 'дтш'))
        srb.update({'г': ('copy', 'ī'), 'п': ('copy', 'ū')})
    else:
        bgr.update({c: ('copy', l) for c, l in zip('ийѝкпт', 'uŭùknm')})
    return {'BGR': bgr, 'BSH': drawn('BSH', 'Ғғ'), 'SRB': srb}


def plan(italic):
    """(glyphs, substitutions). glyphs: name -> dict(ch, cp, kind, data), in glyph order: copies and
    drawn letters first, then the accented ones. substitutions: tag -> {name: localised name}."""
    glyphs, accents = {}, {}
    for ch in LETTERS:
        copies = {**HOMOGLYPHS, **(ITALIC_HOMOGLYPHS if italic else {})}
        if ch in copies:
            glyphs[uni(ch)] = dict(ch=ch, cp=ord(ch), kind='copy', data=copies[ch])
        elif ch in ACCENTED:
            accents[uni(ch)] = dict(ch=ch, cp=ord(ch), kind='accent', data=ACCENTED[ch])
        else:
            glyphs[uni(ch)] = dict(ch=ch, cp=ord(ch), kind='draw', data=CYR[ch])
    subs = {}
    for tag, forms in localised(italic).items():
        for ch, (kind, what) in sorted(forms.items()):
            if kind == 'draw':
                name = what
                if name not in glyphs:
                    glyphs[name] = dict(ch=ch, cp=None, kind='draw', data=LOCL[name][1])
            else:
                name = f'{uni(ch)}.locl{tag}'
                glyphs[name] = dict(ch=ch, cp=None, kind='copy', data=what)
            subs.setdefault(tag, {})[uni(ch)] = name
    glyphs.update(accents)
    return glyphs, subs


def sides_of(p, name, ch):
    """(left model, right model) for the spacing of a drawn letter."""
    key = name if name in LOCL else ch
    if p.italic and key in ITALIC_SIDES:
        return ITALIC_SIDES[key]
    return SIDES.get(key, (None, None))


def drawings(p, glyphs, hand, mono):
    """name -> drawing function of every drawn glyph, spaced (proportional) or fitted to the cell."""
    chosen = {n: g for n, g in glyphs.items() if g['kind'] == 'draw'}
    if mono:
        shared = Mono({**hand, **CYR})

        def fitted(name, g):
            ch = FIT_AS.get(name, g['ch'])
            fitter = shared if name == uni(g['ch']) else Mono({**hand, **CYR, ch: g['data']})
            return lambda q: fitter.fit(q, ch)
        return {n: fitted(n, g) for n, g in chosen.items()}
    from space import spaced
    extra = {n: (g['data'], g['ch'], *sides_of(p, n, g['ch'])) for n, g in chosen.items()}
    done = spaced(hand, extra=extra)
    return {n: done[n] for n in chosen}


# ---------------------------------------------------------------- the glyph tables
def mark_subtables(font):
    """(lookup type, subtable) of every mark-to-base and mark-to-mark subtable, in a fixed order."""
    out = []
    for look in font['GPOS'].table.LookupList.Lookup:
        t, subs = look.LookupType, look.SubTable
        if t == 9:
            t, subs = subs[0].ExtensionLookupType, [x.ExtSubTable for x in subs]
        out += [(t, st) for st in subs if t in (4, 6)]
    return out


def register(font, new):
    """Append glyphs. new: list of (name, code point or None, glyph, advance, template glyph name);
    a new letter takes the mark anchors of its template until they are set."""
    font.ensureDecompiled()
    order = list(font.getGlyphOrder())
    assert not {n[0] for n in new} & set(order)
    order += [n[0] for n in new]
    font.setGlyphOrder(order)
    glyf = font['glyf']
    glyf.glyphOrder = order
    if hasattr(glyf, '_reverseGlyphOrder'):
        del glyf._reverseGlyphOrder
    classes = font['GDEF'].table.GlyphClassDef.classDefs
    tables = mark_subtables(font)
    for name, cp, glyph, adv, template in new:
        glyf.glyphs[name] = glyph
        glyph.recalcBounds(glyf)
        font['hmtx'].metrics[name] = (adv, getattr(glyph, 'xMin', 0))
        if cp:
            for table in font['cmap'].tables:
                table.cmap[cp] = name
        classes[name] = 1
        for t, st in tables:
            if t == 4 and template in st.BaseCoverage.glyphs:
                record = st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(template)]
                st.BaseCoverage.glyphs.append(name)
                st.BaseArray.BaseRecord.append(copy.deepcopy(record))
                st.BaseArray.BaseCount = len(st.BaseArray.BaseRecord)


def _copy(font, latin):
    name = font.getBestCmap()[ord(latin)]
    glyph = font['glyf'][name]
    glyph.expand(font['glyf'])
    return name, copy.deepcopy(glyph), font['hmtx'][name][0]


def add_companion(font, p, mono, hand, drawn, offset):
    """Add the Cyrillic to a companion draft whose Latin letters are final.
    hand: the unspaced Latin registry; drawn: the registry the face's own letters come from.
    Returns name -> (anchors, design x offset) for compose.set_anchors, and the new names."""
    glyphs, _ = plan(p.italic)
    fns = drawings(p, glyphs, hand, mono)
    cmap = font.getBestCmap()
    bases, new, made = {}, [], {}
    for name, g in glyphs.items():
        ch = g['ch']
        if g['kind'] == 'copy':
            template, glyph, adv = _copy(font, g['data'])
            made[name] = ('copy', template)
        else:
            template = cmap[ord('O' if ch.isupper() else 'o')]
            if g['kind'] == 'draw':
                shape, lsb, ref, rsb = fns[name](p)
                anchors = C.anchors(p, ch, shape, ref)
                off = lsb + offset(p, ch)
            else:
                base, mark = g['data']
                if uni(base) in fns:
                    under = fns[uni(base)]
                else:
                    under = drawn[HOMOGLYPHS[base]]
                shape, lsb, ref, rsb, anchors = C.compose(p, None, {base: under}, (base, [mark]))
                off = lsb + offset(p, ch)
                if mono:
                    shape, off = inside(shape, off)
            adv = CELL if mono else int(round(ref + lsb + rsb))
            glyph = kit.ttglyph(kit.finish(p, shape, off))
            bases[name] = (anchors, off)
        new.append((name, g['cp'], glyph, adv, template))
    register(font, new)
    return bases, made, [n[0] for n in new]


def copied_anchors(font, made, bases, latin_bases):
    """A copy whose Latin letter was redrawn takes that letter's anchors."""
    for name, (_, template) in made.items():
        if template in latin_bases:
            bases[name] = latin_bases[template]


# ---------------------------------------------------------------- features and font-wide fields
def layout(font):
    """The soft dot of і and ј, the localised forms, the cyrl script, and the coverage bits."""
    glyphs, subs = plan(font['post'].italicAngle != 0)
    gsub = font['GSUB'].table
    cmap = font.getBestCmap()
    soft = {cmap[0x456]: 'i', cmap[0x458]: 'j'}
    lookups = gsub.LookupList.Lookup
    done = 0
    for look in lookups:
        for st in look.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            mapping = getattr(st, 'mapping', None)
            if mapping and 'i' in mapping and 'j' in mapping and mapping['i'] == 'dotlessi':
                for new, old in soft.items():
                    mapping[new] = mapping[old]
                done += 1
            for cover in getattr(st, 'InputCoverage', []) or []:
                if 'i' in cover.glyphs and 'j' in cover.glyphs:
                    cover.glyphs = sorted(set(cover.glyphs) | set(soft), key=font.getGlyphID)
                    done += 1
    assert done >= 2, 'soft-dot lookups not found'

    features = gsub.FeatureList.FeatureRecord
    fresh = {}
    for tag, mapping in sorted(subs.items()):
        st = ot.SingleSubst()
        st.mapping = dict(mapping)
        look = ot.Lookup()
        look.LookupType, look.LookupFlag, look.SubTable, look.SubTableCount = 1, 0, [st], 1
        lookups.append(look)
        record = ot.FeatureRecord()
        record.FeatureTag = 'locl'
        record.Feature = ot.Feature()
        record.Feature.FeatureParams = None
        record.Feature.LookupListIndex = [len(lookups) - 1]
        record.Feature.LookupCount = 1
        fresh[tag] = record
    gsub.LookupList.LookupCount = len(lookups)
    old = list(features)
    ordered = sorted(old + list(fresh.values()), key=lambda r: r.FeatureTag)
    where = {id(r): i for i, r in enumerate(ordered)}
    remap = {i: where[id(r)] for i, r in enumerate(old)}
    seen = set()
    for script in gsub.ScriptList.ScriptRecord:
        for system in [script.Script.DefaultLangSys] + [x.LangSys for x in script.Script.LangSysRecord]:
            if system is None or id(system) in seen:
                continue
            seen.add(id(system))
            system.FeatureIndex = sorted(remap[i] for i in system.FeatureIndex)
            assert system.ReqFeatureIndex == 0xFFFF
    gsub.FeatureList.FeatureRecord = ordered
    gsub.FeatureList.FeatureCount = len(ordered)

    for table in (gsub, font['GPOS'].table):
        records = table.ScriptList.ScriptRecord
        assert not any(r.ScriptTag == 'cyrl' for r in records)
        latin = next(r for r in records if r.ScriptTag == 'latn')
        record = ot.ScriptRecord()
        record.ScriptTag = 'cyrl'
        record.Script = copy.deepcopy(latin.Script)
        record.Script.LangSysRecord = []
        if table is gsub:
            for language, tag in sorted(LANGUAGES.items()):
                entry = ot.LangSysRecord()
                entry.LangSysTag = language
                entry.LangSys = copy.deepcopy(record.Script.DefaultLangSys)
                entry.LangSys.FeatureIndex = sorted(entry.LangSys.FeatureIndex + [where[id(fresh[tag])]])
                entry.LangSys.FeatureCount = len(entry.LangSys.FeatureIndex)
                record.Script.LangSysRecord.append(entry)
        record.Script.LangSysCount = len(record.Script.LangSysRecord)
        records.append(record)
        records.sort(key=lambda r: r.ScriptTag)
        table.ScriptList.ScriptCount = len(records)

    os2 = font['OS/2']
    os2.ulUnicodeRange1 |= 1 << 9
    os2.ulCodePageRange1 |= 1 << 2
    if 'meta' in font:
        for key in ('dlng', 'slng'):
            text = font['meta'].data.get(key)
            if text and 'Cyrl' not in text:
                font['meta'].data[key] = text + ', Cyrl'


# ---------------------------------------------------------------- kerning (proportional faces)
def join_classes(font, kin):
    """kin: new glyph -> Latin glyph. The new glyph is kerned exactly as the Latin one, on both sides."""
    table = font['GPOS'].table
    kerning = {i for r in table.FeatureList.FeatureRecord if r.FeatureTag == 'kern' for i in r.Feature.LookupListIndex}
    kin = sorted(kin.items(), key=lambda item: font.getGlyphID(item[0]))
    for index in sorted(kerning):
        look = table.LookupList.Lookup[index]
        for st in look.SubTable:
            st = getattr(st, 'ExtSubTable', st)
            for new, latin in kin:
                if st.Format == 2:
                    first, second = st.ClassDef1.classDefs, st.ClassDef2.classDefs
                    if latin in st.Coverage.glyphs:
                        st.Coverage.glyphs.append(new)
                        if first.get(latin):
                            first[new] = first[latin]
                    if second.get(latin):
                        second[new] = second[latin]
                else:
                    if latin in st.Coverage.glyphs:
                        pairs = copy.deepcopy(st.PairSet[st.Coverage.glyphs.index(latin)])
                        st.Coverage.glyphs.append(new)
                        st.PairSet.append(pairs)
                        st.PairSetCount = len(st.PairSet)
            if st.Format == 1:
                for pairs in st.PairSet:
                    records = {r.SecondGlyph: r for r in pairs.PairValueRecord}
                    for new, latin in kin:
                        if latin in records and new not in records:
                            record = copy.deepcopy(records[latin])
                            record.SecondGlyph = new
                            pairs.PairValueRecord.append(record)
                    pairs.PairValueRecord.sort(key=lambda r: font.getGlyphID(r.SecondGlyph))
                    pairs.PairValueCount = len(pairs.PairValueRecord)


def kern_classes(font, italic):
    """(kin, drawn classes, copied classes). kin: new glyph -> the Latin glyph it is kerned as.
    A class is (character, [glyph names]); drawn letters and their accented forms are measured, the
    copies only as partners of the drawn ones."""
    glyphs, _ = plan(italic)
    cmap = font.getBestCmap()
    kin, drawn, copied = {}, {}, {}

    def copy_class(latin, name, ch):
        base = ud.normalize('NFD', latin)[0]
        base = {'ı': 'i'}.get(base, base)
        copied.setdefault(base, (ch, []))[1].append(name)

    for name, g in glyphs.items():
        ch = g['ch']
        if g['kind'] == 'copy':
            kin[name] = cmap[ord(g['data'])]
            copy_class(g['data'], name, ch)
        elif g['kind'] == 'draw':
            drawn[name] = (ch, [name])
    for name, g in glyphs.items():
        if g['kind'] != 'accent':
            continue
        base = g['data'][0]
        under = uni(base)
        if under in drawn:
            drawn[under][1].append(name)
        else:
            latin = (glyphs[under]['data'])
            kin[name] = cmap[ord(latin)]
            copy_class(latin, name, g['ch'])
    return kin, drawn, copied


def kern(font, style):
    """Kern the Cyrillic of a proportional face that already carries its Latin kerning.
    style: Regular, Bold, Italic or BoldItalic."""
    italic = 'Italic' in style
    cmap = font.getBestCmap()
    kin, drawn, copied = kern_classes(font, italic)
    join_classes(font, kin)
    metrics = {n: font['hmtx'][n] for n in font.getGlyphOrder()}
    stem = K.STEM.get(style, REGULAR_STEM)
    punct = {cmap[ord(c)]: (c, [cmap[ord(c)]]) for c in xkern.PUNCT if ord(c) in cmap}
    classes = [(ch, names, True) for ch, names in drawn.values()]
    classes += [(ch, names, False) for ch, names in copied.values()]
    classes += [(ch, names, False) for ch, names in punct.values()]
    glyf = font['glyf']
    prof, own = [], []
    for ch, names, _ in classes:
        lo, hi = xkern.profile(glyf[names[0]], glyf)
        prof.append((metrics[names[0]][0], lo, hi))
        st = xkern.gap_stats(prof[-1], prof[-1])
        own.append(st[0] if st else None)
    level = K.white(glyf, metrics, cmap[ord('n')], cmap[ord('n')]) if style == 'Italic' else 0
    pairs = []
    for i, (a, an, ad) in enumerate(classes):
        for j, (b, bn, bd) in enumerate(classes):
            if not (ad or bd):
                continue
            if style == 'Italic' and a.isalpha() and b.isalpha() and b.islower() and a.islower():
                need = K.AREA_SHARE * (level - K.white(glyf, metrics, an[0], bn[0]))
                value = int(round(min(max(need, K.AREA_LOW), K.AREA_HIGH) / 2) * 2)
                if abs(value) >= K.AREA_MIN:
                    pairs.append((i, j, value))
                continue
            st = xkern.gap_stats(prof[i], prof[j])
            if st is None or own[i] is None or own[j] is None:
                continue
            value = xkern.K * ((own[i] + own[j]) / 2 - st[0])
            value = max(value, stem * .30 - st[1])
            value = int(round(min(max(value, xkern.MAX_NEG), xkern.MAX_POS) / 2) * 2)
            if style == 'Italic' and a.isupper() and b.islower():
                value = min(value, 0)
            if abs(value) >= xkern.MIN_KERN:
                pairs.append((i, j, value))
    label = [xkern._cls(names[0]) for _, names, _ in classes]
    lines = []
    for (_, names, _), key in zip(classes, label):
        lines += [f"@kL_{key} = [{' '.join(names)}];", f"@kR_{key} = [{' '.join(names)}];"]
    lines += ['feature kern {', '  lookupflag IgnoreMarks;']
    lines += [f'  pos @kL_{label[i]} @kR_{label[j]} {v};' for i, j, v in pairs]
    lines.append('} kern;')
    fea = K.calm_quotes(cmap, '\n'.join(lines))
    measured = {n for _, names, d in classes if d for n in names}
    chars = {n: ch for ch, names, _ in classes for n in names}
    fea, exceptions = K.clearance(font, cmap, metrics, fea, lower=int(round(.3 * stem)), glyphs=chars,
                                  keep=lambda a, b: a in measured or b in measured)
    _append_kern(font, fea)
    return dict(face=style, drawn_classes=len(drawn), class_pairs=len(pairs), exceptions=exceptions,
                joined=len(kin), parted=part_dots(font, style))


def _append_kern(font, fea):
    """Compile fea and add its lookups to every kern feature, after those already there."""
    work = TTFont()
    work.setGlyphOrder(font.getGlyphOrder())
    addOpenTypeFeaturesFromString(work, 'languagesystem DFLT dflt;\n' + fea, tables=['GPOS'])
    new = work['GPOS'].table.LookupList.Lookup
    table = font['GPOS'].table
    start = len(table.LookupList.Lookup)
    table.LookupList.Lookup.extend(new)
    table.LookupList.LookupCount = len(table.LookupList.Lookup)
    added = list(range(start, start + len(new)))
    count = 0
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern':
            record.Feature.LookupListIndex = list(record.Feature.LookupListIndex) + added
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
            count += 1
    assert count


def part_dots(font, style):
    """Open every pair with U+0457, U+0407 or U+02BC that the kerning so far leaves closer than the
    face's clearance. The two dots of the yi are wider than its stem, and the modifier apostrophe is no
    punctuation the automatic kerning knows; a copy took its Latin twin's pairs, collisions and all.
    Returns pair -> units added."""
    data = io.BytesIO()
    font.save(data)
    shaper = hb.Font(hb.Face(hb.Blob(data.getvalue())))
    cmap = font.getBestCmap()
    glyf, metrics = font['glyf'], font['hmtx']
    stem = K.STEM.get(style, REGULAR_STEM)
    chars = [c for c in dict.fromkeys(LETTERS + ASCII + BESIDE + PARTED) if ord(c) in cmap]
    seen = {}

    def edges(c):
        if c not in seen:
            glyph = glyf[cmap[ord(c)]]
            lo, hi = xkern.profile(glyph, glyf)
            fine_lo, fine_hi = K.fine_profile(glyph, glyf)
            seen[c] = (lo, hi, fine_lo.astype(np.float32),
                       K.swell(fine_hi[None].astype(np.float32), K.CLEAR)[0])
        return seen[c]

    def closest(adv, right, left):
        gap = adv - right + left
        return float(gap[np.isfinite(gap)].min()) if np.isfinite(gap).any() else 1e9

    added = {}
    for a in chars:
        for b in chars:
            if not (a in PARTED or b in PARTED) or not (a in LETTERS + ASCII or b in LETTERS + ASCII):
                continue
            text = hb.Buffer()
            text.add_str(a + b)
            text.guess_segment_properties()
            hb.shape(shaper, text, {'liga': False})
            assert len(text.glyph_infos) == 2, a + b
            adv = metrics[cmap[ord(a)]][0]
            kerned = text.glyph_positions[0].x_advance - adv
            floor = int(round(.3 * stem)) if a.islower() and b.islower() else K.CLEAR
            gap = closest(adv, edges(a)[1], edges(b)[0])
            spare = closest(adv, edges(a)[3], edges(b)[2])
            need = max(floor - gap - kerned, -spare - kerned)
            if need > 0:
                added[a + b] = min(int(np.ceil(need / 2) * 2), 150)
    if added:
        lines = [f'  pos {cmap[ord(a)]} {cmap[ord(b)]} {v};' for (a, b), v in added.items()]
        _append_kern(font, '\n'.join(['feature kern {', '  lookupflag IgnoreMarks;', *lines, '} kern;']))
    return added


def kern_file(path, style):
    font = TTFont(path)
    report = kern(font, style)
    font.save(path)
    return report


# ---------------------------------------------------------------- the Regulars
def redraw_marks(font, p):
    """The combining marks as marks.py draws them, the frame the anchors are worked out in."""
    cmap = font.getBestCmap()
    for cp in M.MARKS:
        name = cmap.get(cp)
        if name:
            shape = C.combining(p, cp)[1]
            glyph = kit.ttglyph([kit.add_extrema(kit.smooth_joins(c)) for c in shape.contours()])
            font['glyf'][name] = glyph
            glyph.recalcBounds(font['glyf'])
            font['hmtx'][name] = (0, getattr(glyph, 'xMin', 0))


def _anchored(plain, base_path, p, bases, templates):
    """Anchor records of new letters in the frame of a Regular: returns subtable index -> {name: record}.
    plain: the dehinted base Regular; base_path: the base Regular."""
    scratch = TTFont(plain)
    blank = scratch['glyf'][scratch.getBestCmap()[ord('O')]]
    register(scratch, [(n, None, copy.deepcopy(blank), 600, templates[n]) for n in bases])
    redraw_marks(scratch, p)
    C.set_anchors(p, scratch, bases, {}, TTFont(base_path))
    out = {}
    for index, (t, st) in enumerate(mark_subtables(scratch)):
        if t == 4:
            out[index] = {n: st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(n)]
                          for n in bases if n in st.BaseCoverage.glyphs}
    return out


def _top(font, records, name, mark):
    """The anchor record index and anchor of `name` for the class of `mark`."""
    cmap = font.getBestCmap()
    for index, (t, st) in enumerate(mark_subtables(font)):
        if t == 4 and cmap[mark] in st.MarkCoverage.glyphs:
            cls = st.MarkArray.MarkRecord[st.MarkCoverage.glyphs.index(cmap[mark])].Class
            if name in records.get(index, {}):
                return records[index][name].BaseAnchor[cls]
            if name in st.BaseCoverage.glyphs:
                return st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(name)].BaseAnchor[cls]
    raise KeyError((name, hex(mark)))


def draft_regular(draft, mono, plain, base_path, hand, contours, assemble):
    """Add the Cyrillic to the dehinted Regular draft that is going to be hinted.
    contours(font, glyph) and assemble(font, contours) are regular.py's.
    Returns what finish_regular needs."""
    p = kit.P('R', mono=mono)
    glyphs, _ = plan(False)
    fns = drawings(p, glyphs, hand, mono)
    cmap = draft.getBestCmap()
    new, bases, templates, source = [], {}, {}, {}
    for name, g in glyphs.items():
        ch = g['ch']
        if g['kind'] == 'copy':
            template, glyph, adv = _copy(draft, g['data'])
            source[name] = template
        elif g['kind'] == 'draw':
            template = cmap[ord('O' if ch.isupper() else 'o')]
            shape, lsb, ref, rsb = fns[name](p)
            adv = CELL if mono else int(round(ref + lsb + rsb))
            glyph = kit.ttglyph(kit.finish(p, shape, lsb))
            bases[name] = (C.anchors(p, ch, shape, ref), lsb)
            templates[name] = template
        else:
            continue
        new.append((name, g['cp'], glyph, adv, template))
    records = _anchored(plain, base_path, p, bases, templates)
    register(draft, new)
    original = TTFont(base_path)
    accented = []
    for name, g in glyphs.items():
        if g['kind'] != 'accent':
            continue
        base, mark = g['data']
        under = uni(base)
        donor = DONORS[mark, g['ch'].isupper()]
        letter = ud.normalize('NFD', donor)[0]
        at = _top(original, records if under in bases else {}, under if under in bases else source[under], mark)
        was = _top(original, {}, original.getBestCmap()[ord(letter)], mark)
        dx = at.XCoordinate - was.XCoordinate
        full = contours(draft, draft.getBestCmap()[ord(donor)])
        height = 700 if g['ch'].isupper() else 520
        accent = [c for c in full if min(y for _, y in c[0]) > height + 20]
        assert accent and len(accent) < len(full), (name, donor)
        parts = contours(draft, under) + [([(x + dx, y) for x, y in pts], flags) for pts, flags in accent]
        glyph = assemble(draft, parts)
        accented.append((name, g['cp'], glyph, draft['hmtx'][under][0], under))
        source[name] = (under, original.getBestCmap()[ord(donor)], dx)
    register(draft, accented)
    return dict(new=new + accented, records=records, source=source)


def finish_regular(base, hinted, info):
    """Carry the hinted Cyrillic into the base Regular, with anchors and features."""
    new = []
    for name, cp, _, adv, template in info['new']:
        glyph = hinted['glyf'][name]
        glyph.expand(hinted['glyf'])
        new.append((name, cp, copy.deepcopy(glyph), adv, template))
    register(base, new)
    tables = mark_subtables(base)
    for index, found in info['records'].items():
        st = tables[index][1]
        for name, record in found.items():
            if name in st.BaseCoverage.glyphs:
                st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(name)] = copy.deepcopy(record)
    # accented letters: the letter's own points, raised where the accented Latin letter raises them
    for name, how in info['source'].items():
        if not isinstance(how, tuple):
            continue
        under, donor, dx = how
        for t, st in tables:
            if t != 4 or name not in st.BaseCoverage.glyphs:
                continue
            cover, array = st.BaseCoverage.glyphs, st.BaseArray.BaseRecord
            if under not in cover:
                continue
            record = copy.deepcopy(array[cover.index(under)])
            if donor in cover:
                for mine, theirs in zip(record.BaseAnchor, array[cover.index(donor)].BaseAnchor):
                    if mine is not None and theirs is not None and theirs.YCoordinate > mine.YCoordinate:
                        mine.YCoordinate = theirs.YCoordinate
            array[cover.index(name)] = record
    layout(base)
    return [n[0] for n in new]
