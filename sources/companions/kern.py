"""Fresh class kerning for the redrawn proportional companions, measured from their own outlines.

Uses the method of sources/xkern.py (row-by-row optical gaps) with Greek and the special letters,
the minimum clearance set from each face's stem, and the b-c rhythm of the Regular. Only the lookups
of the 'kern' feature are replaced; mark and mark-to-mark positioning stay as build.py left them.
"""
import sys
from pathlib import Path
from types import SimpleNamespace
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

import numpy as np
from paths import BASE
import kit
import xkern

GREEK = ''.join(chr(c) for c in list(range(0x391, 0x3A2)) + list(range(0x3A3, 0x3AA)) + list(range(0x3B1, 0x3CA)))
EXTRA = 'ÆæŒœØøÞþßÐðŁłıȷƬƮ'
STEM = {'Bold': 142, 'Italic': 86, 'BoldItalic': 140}

# The r. The automatic kerning measures it against its own wide self-pair and pulls every neighbour in
# until the clearance stops it, so the pairs r + lowercase are set by hand, as in the Regular
# (headline.R_KERN). R_AIM is the self-pair gap of the earlier, longer-armed r: it stays the aim of the
# automatic kerning, so that the other pairs with r keep their optical spacing.
R_AIM = {'Bold': 179.05, 'Italic': 210.31, 'BoldItalic': 198.86}
R_KERN = {
    'Bold': dict(a=-16, b=0, c=-34, d=-30, e=-34, g=-28, h=0, i=2, j=-30, k=0, l=0, m=0, n=0, o=-36,
                 p=2, q=-30, r=0, s=-6, t=10, u=8, v=4, w=4, x=0, y=4, z=-10),
    'Italic': dict(a=-24, b=-8, c=-26, d=-22, e=-22, g=-16, h=-8, i=4, j=-26, k=-8, l=-8, m=2, n=2,
                   o=-22, p=2, q=-24, r=2, s=-4, t=20, u=8, v=18, w=18, x=-16, y=20, z=-6),
    'BoldItalic': dict(a=-26, b=-4, c=-28, d=-26, e=-26, g=-20, h=-4, i=4, j=-36, k=-4, l=-4, m=2, n=2,
                       o=-30, p=2, q=-26, r=2, s=-6, t=10, u=8, v=12, w=12, x=-24, y=12, z=-10),
}


QUOTES = chr(39) + chr(34) + '‘’“”‚„'
UNDER_QUOTE = 'AJLTVWY.,'       # shapes a quote may really tuck into
QUOTE_LIMIT = -52


def calm_quotes(cmap, fea):
    """A quote shares few rows with an x-height letter, so the row measure over-tightens the pair."""
    quotes = {xkern._cls(cmap[ord(c)]) for c in QUOTES if ord(c) in cmap}
    free = {xkern._cls(cmap[ord(c)]) for c in UNDER_QUOTE + QUOTES if ord(c) in cmap}
    out = []
    for line in fea.splitlines():
        w = line.split()
        if len(w) == 4 and w[0] == 'pos':
            a, b, v = w[1][4:], w[2][4:], int(w[3].rstrip(';'))
            if ((a in quotes and b not in free) or (b in quotes and a not in free)) and v < QUOTE_LIMIT:
                line = f'  pos {w[1]} {w[2]} {QUOTE_LIMIT};'
        out.append(line)
    return chr(10).join(out)


DIGITS = '0123456789'
CLEAR = 12                      # no two shaped letters or marks come closer than this
# two lowercase letters keep at least 0.3 stem (checklist S2)
FINE = 2                        # row step of the true-distance check


def fine_profile(glyph, glyf):
    """(xmin, xmax) of the ink on rows FINE units apart."""
    base, xkern.ROW = xkern.ROW, FINE
    try:
        return xkern.profile(glyph, glyf)
    finally:
        xkern.ROW = base


def swell(hi, radius):
    """Right edges grown by a disc: ink of the next glyph must stay beyond this to be `radius` away."""
    n = int(radius // FINE)
    out = np.full_like(hi, np.nan)
    for s in range(-n, n + 1):
        out = np.fmax(out, np.roll(hi, s, axis=1) + np.sqrt(radius ** 2 - (s * FINE) ** 2))
    return out


def clearance(font, cmap, metrics, fea, lower=CLEAR, glyphs=None, keep=None):
    """Glyph-pair exceptions wherever an accent, a hook or a descender would still collide.
    glyphs: name -> character, to check instead of the Latin and Greek; keep: which pairs to report."""
    glyf = font['glyf']
    classes, value = {}, {}
    for line in fea.splitlines():
        w = line.split()
        if line.startswith('@kL_'):
            for n in line[line.index('[') + 1:line.index(']')].split():
                classes[n] = w[0][4:]
        elif len(w) == 4 and w[0] == 'pos':
            value[w[1][4:], w[2][4:]] = int(w[3].rstrip(';'))
    cps = [cp for cp in cmap if (cp < 0x250 or 0x370 <= cp < 0x400 or 0x1E00 <= cp < 0x1F00 or cp in
                                 (0x2018, 0x2019, 0x201A, 0x201C, 0x201D, 0x201E, 0x2013, 0x2014))
           and (chr(cp).isalpha() or chr(cp) in xkern.PUNCT + DIGITS)]
    names = [cmap[cp] for cp in cps if metrics[cmap[cp]][0] > 0]
    chars = {cmap[cp]: chr(cp) for cp in cps}
    if glyphs:
        names, chars = [n for n in glyphs if metrics[n][0] > 0], glyphs
    prof = [xkern.profile(glyf[n], glyf) for n in names]
    lo = np.array([q[0] for q in prof])
    hi = np.array([q[1] for q in prof])
    fine = [fine_profile(glyf[n], glyf) for n in names]
    flo = np.array([q[0] for q in fine], np.float32)
    grown = swell(np.array([q[1] for q in fine], np.float32), CLEAR)

    def closest(edge, adv, left):
        g = adv - edge + left
        return np.where(np.isfinite(g), g, 1e9).min(axis=1)
    lines = []
    for i, a in enumerate(names):
        g = closest(hi[i], metrics[a][0], lo)
        spare = closest(grown[i], metrics[a][0], flo)     # ears, beaks and balls passing above or below
        for j, b in enumerate(names):
            if chars[a] in xkern.PUNCT + DIGITS and chars[b] in xkern.PUNCT + DIGITS:
                continue                              # figures stay tabular
            if keep and not keep(a, b):
                continue
            k = value.get((classes.get(a), classes.get(b)), 0)
            floor = lower if chars[a].islower() and chars[b].islower() else CLEAR
            need = max(floor - g[j], -spare[j])
            if k < need:
                v = int(np.ceil(need / 2) * 2)
                lines.append(f'  pos {a} {b} {min(v, 150)};')
    out = fea.splitlines()
    at = next(i for i, ln in enumerate(out) if ln.strip().startswith('lookupflag')) + 1
    out[at:at] = lines
    return chr(10).join(out), len(lines)


# The Italic is kerned by white area. The self-pair method widens any partner of a letter with an open
# side, because that letter's own pair is wide: it had pushed er, pr, tr, ar, ur, sh apart by 28-42 units.
AREA_DEPTH = 95                  # how far white counts into an open side
AREA_SHARE = .75                 # share of the difference to n|n that is kerned
AREA_LOW, AREA_HIGH, AREA_MIN = -40, 10, 8
LOWER = 'abcdefghijklmnopqrstuvwxyz'
KEEP_APART = {('r', 'n'): -12, ('r', 'm'): -12}          # rn must not read as m
CAP_FLOOR = {('K', 'e'): -44, ('K', 'o'): -44, ('K', 'y'): -52, ('L', 'i'): -20}      # these had closed up
CAP_EXTRA = {**{('T', c): -8 for c in 'acegoqrsuvwxyz'}, **{('Y', c): -6 for c in 'acegoqsu'},
             ('T', 'h'): -16, ('W', 'h'): -12, ('W', 'i'): -10, ('V', 'i'): -8}


def white(glyf, metrics, a, b):
    """White between two italic glyphs inside the x-height, measured upright, depth limited."""
    sides = []
    for name in (a, b):
        e = xkern._edges(glyf[name], glyf).copy()
        e[:, 0] -= kit.TAN * (e[:, 1] - kit.SHEAR_Y)
        e[:, 2] -= kit.TAN * (e[:, 3] - kit.SHEAR_Y)
        ax, ay, bx, by = e.T
        lo, hi = [], []
        for y in np.arange(0, 520, xkern.ROW) + xkern.ROW / 2 + .13:
            m = ((ay <= y) & (y < by)) | ((by <= y) & (y < ay))
            xs = ax[m] + (y - ay[m]) * (bx[m] - ax[m]) / (by[m] - ay[m])
            lo.append(xs.min() if m.any() else np.nan)
            hi.append(xs.max() if m.any() else np.nan)
        sides.append((np.array(lo), np.array(hi)))
    right, left = sides[0][1], sides[1][0]
    zr, zl = np.nanmax(right), np.nanmin(left)
    deep = (np.where(np.isfinite(right), np.minimum(zr - right, AREA_DEPTH), AREA_DEPTH)
            + np.where(np.isfinite(left), np.minimum(left - zl, AREA_DEPTH), AREA_DEPTH))
    return metrics[a][0] - zr + zl + float(deep.mean())


def even_italic(font, cmap, metrics, fea):
    """Replace the lowercase class pairs of the Italic by area kerning and calm some capital pairs."""
    glyf = font['glyf']
    cls = {c: xkern._cls(cmap[ord(c)]) for c in xkern.LETTERS if ord(c) in cmap}
    back = {v: c for c, v in cls.items()}
    old, lines = {}, []
    for line in fea.splitlines():
        w = line.split()
        if len(w) == 4 and w[0] == 'pos':
            a, b = back.get(w[1][4:]), back.get(w[2][4:])
            if a and b and b in LOWER and a.isalpha():
                old[a, b] = int(w[3].rstrip(';'))
                continue
        lines.append(line)
    new = {}
    level = white(glyf, metrics, cmap[ord('n')], cmap[ord('n')])
    for a in LOWER:
        for b in LOWER:
            need = AREA_SHARE * (level - white(glyf, metrics, cmap[ord(a)], cmap[ord(b)]))
            value = min(max(need, KEEP_APART.get((a, b), AREA_LOW)), AREA_HIGH)
            value = int(round(value / 2) * 2)
            if abs(value) >= AREA_MIN:
                new[a, b] = value
    for (a, b), v in old.items():
        if a not in LOWER:                    # capital + lowercase: never pushed apart
            if a.isupper():
                v = min(v, 0)
            new[a, b] = v
    for key, floor in CAP_FLOOR.items():
        if key in new:
            new[key] = max(new[key], floor)
    for key, extra in CAP_EXTRA.items():
        new[key] = max(new.get(key, 0) + extra, -96)
    at = next(i for i, ln in enumerate(lines) if ln.strip().startswith('lookupflag')) + 1
    lines[at:at] = [f'  pos @kL_{cls[a]} @kR_{cls[b]} {v};' for (a, b), v in sorted(new.items()) if v]
    return chr(10).join(lines)


def regular_ratio():
    """b-c over a-b in the Regular as it actually sets, with its own kerning applied."""
    import uharfbuzz as hb
    path = Path(BASE) / 'Arboryx-Regular.ttf'
    f = TTFont(path); cm = f.getBestCmap()
    hf = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    gaps = []
    for pair in ('ab', 'bc'):
        buf = hb.Buffer(); buf.add_str(pair); buf.guess_segment_properties(); hb.shape(hf, buf)
        kern = buf.glyph_positions[0].x_advance - f['hmtx'][cm[ord(pair[0])]][0]
        pr = [xkern.profile(f['glyf'][cm[ord(c)]], f['glyf']) for c in pair]
        o = xkern.gap_stats((f['hmtx'][cm[ord(pair[0])]][0], *pr[0]), (0, *pr[1]))[0]
        gaps.append(float(o) + kern)
    return gaps[1] / gaps[0]


def rhythm_bc(path, font, cmap, fea):
    """Owner-reported 'abc' rhythm: keep b-c as close, relative to a-b, as the Regular has it."""
    def optical(f, fe, pair):
        p = [xkern.profile(f['glyf'][f.getBestCmap()[ord(c)]], f['glyf']) for c in pair]
        o = xkern.gap_stats((f['hmtx'][f.getBestCmap()[ord(pair[0])]][0], *p[0]), (0, *p[1]))[0]
        n = [xkern._cls(f.getBestCmap()[ord(c)]) for c in pair]
        key = f"pos @kL_{n[0]} @kR_{n[1]} "
        v = [int(l.split()[-1].rstrip(';')) for l in fe.splitlines() if l.strip().startswith(key)]
        return float(o) + (v[0] if v else 0), (v[0] if v else 0), key
    ratio = regular_ratio()
    ab = optical(font, fea, 'ab')[0]
    bc, old, key = optical(font, fea, 'bc')
    delta = int(round(ratio * ab - bc))
    if delta >= -4:
        return 0, fea
    value = max(-32, old + delta)
    lines = [l for l in fea.splitlines() if not l.strip().startswith(key)]
    at = next(i for i, l in enumerate(lines) if l.strip().startswith('lookupflag'))
    lines.insert(at + 1, f"  {key}{value};")
    return value, '\n'.join(lines)


def after_r(cmap, fea, values):
    """Replace the class pairs r + lowercase by `values` (before the clearance pass, which still adds
    exceptions where an accent would collide)."""
    left = '@kL_' + xkern._cls(cmap[ord('r')])
    wanted = {'@kR_' + xkern._cls(cmap[ord(c)]): v for c, v in values.items() if ord(c) in cmap}
    lines = []
    for line in fea.splitlines():
        w = line.split()
        if len(w) == 4 and w[0] == 'pos' and w[1] == left and w[2] in wanted:
            continue
        lines.append(line)
    defined = {ln.split()[0] for ln in lines if ln.startswith('@kR_')}
    assert set(wanted) <= defined, set(wanted) - defined
    at = next(i for i, ln in enumerate(lines) if ln.strip().startswith('lookupflag')) + 1
    lines[at:at] = [f'  pos {left} {right} {v};' for right, v in wanted.items() if v]
    return '\n'.join(lines)


def kern_one(path, style):
    path = Path(path)
    font = TTFont(path)
    cmap = font.getBestCmap()
    metrics = {n: font['hmtx'][n] for n in font.getGlyphOrder()}
    base = xkern.LETTERS
    xkern.LETTERS = base + GREEK + EXTRA
    try:
        fea = xkern.kern_feature(font, cmap, metrics, SimpleNamespace(S=STEM[style], aim={'r': R_AIM[style]}))
    finally:
        xkern.LETTERS = base
    fea = calm_quotes(cmap, fea)
    if style == 'Italic':
        fea = even_italic(font, cmap, metrics, fea)
        bc = (0, fea)                          # the area rule already evens b-c against a-b
    else:
        bc = rhythm_bc(path, font, cmap, fea)
    if bc[0]:
        fea = bc[1]
    fea = after_r(cmap, fea, R_KERN[style])
    fea, exceptions = clearance(font, cmap, metrics, fea, lower=int(round(.3 * STEM[style])))
    work = TTFont(path)
    del work['GPOS']
    addOpenTypeFeaturesFromString(work, 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n'
                                        'languagesystem grek dflt;\n' + fea, tables=['GPOS'])
    new = work['GPOS'].table.LookupList.Lookup
    table = font['GPOS'].table
    records = table.FeatureList.FeatureRecord
    old = sorted({i for r in records if r.FeatureTag == 'kern' for i in r.Feature.LookupListIndex})
    other = {i for r in records if r.FeatureTag != 'kern' for i in r.Feature.LookupListIndex}
    assert old and not set(old) & other, 'kern lookups are shared with another feature'
    keep = [i for i in range(len(table.LookupList.Lookup)) if i not in old]
    remap = {i: k for k, i in enumerate(keep)}
    lookups = [table.LookupList.Lookup[i] for i in keep] + list(new)
    added = list(range(len(keep), len(lookups)))
    for r in records:
        if r.FeatureTag == 'kern':
            r.Feature.LookupListIndex = added
        else:
            r.Feature.LookupListIndex = [remap[i] for i in r.Feature.LookupListIndex]
        r.Feature.LookupCount = len(r.Feature.LookupListIndex)
    table.LookupList.Lookup = lookups
    table.LookupList.LookupCount = len(lookups)
    font.save(path)
    return dict(face=path.stem, bc_pair=bc[0], replaced_lookups=len(old), new_lookups=len(added),
                exceptions=exceptions,
                class_pairs=sum(1 for ln in fea.splitlines() if ln.strip().startswith('pos @')))
