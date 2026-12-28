"""Kerning for the letter groups of the proportional family that had none (2026-12-27).

In plain words: the proportional faces kern a-z and A-Z (rhythm.py), but Greek in the Regular, polytonic Greek, the
accented small capitals and some Latin letters beyond the basic set had no kerning at all. apply() measures every pair
of those letters from the outlines with the same optical model as build/pairs-2026-12-27/model.py (row gaps, a
proximity measure with c=120 and power 4, targets from the font's own a-z A-Z pairs), and writes the values as new
class-based pair lookups (flag 8), one per letter group, added to every 'kern' feature. Only pairs whose kerning is 0 now are written, so
no existing value changes. Greek letters with polytonic accents take the kerning of their base letters; Greek
capitals whose accent stands to the left get 0 as the second letter; Greek punctuation uses the Latin lookalike's
kerning; accented small capitals take the kerning of the plain ones, the rest 0.8 of their capital pair. pairgap.apply() runs afterwards as its own step.

    python sources/companions/morekern.py FONT FACE     # both steps, as build.py runs them; e.g. Arboryx-Regular.ttf Arboryx-Regular
"""
import math
import os
import string
import sys
import unicodedata
from collections import defaultdict

import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pairgap                                              # noqa: E402
import rhythm                                               # noqa: E402

ROWS = pairgap.ROWS
ZONE = {'UU': (ROWS >= 0) & (ROWS <= 700), 'Ul': (ROWS >= 0) & (ROWS <= 520)}
K = np.arange(-140, 121, 2)
LO, UP = string.ascii_lowercase, string.ascii_uppercase
BASIC = set(LO + UP)
AFTER = ".,:;·'\"’”»)]"
BEFORE = "«([‘“"
LOOK = {'Α': 'A', 'Β': 'B', 'Γ': 'F', 'Δ': 'A', 'Ε': 'E', 'Ζ': 'Z', 'Η': 'H', 'Ι': 'I', 'Κ': 'K', 'Λ': 'A',
        'Μ': 'M', 'Ν': 'N', 'Ο': 'O', 'Θ': 'O', 'Ρ': 'P', 'Τ': 'T', 'Υ': 'Y', 'Χ': 'X',
        'ο': 'o', 'ν': 'v', 'ρ': 'p', 'υ': 'u', 'γ': 'y', 'ι': 'i', 'κ': 'k'}
SC_FEATURES = {'smcp': True, 'c2sc': True, 'liga': False}


def base(c):
    """First character of the canonical decomposition."""
    d = unicodedata.normalize('NFD', c)
    return d[0] if d else c


def plain_base(c):
    """The basic letter under a plain accent composition (ǻ -> a), else None."""
    d = unicodedata.normalize('NFD', c)
    if len(d) > 1 and d[0] in BASIC and all(unicodedata.category(x) == 'Mn' for x in d[1:]):
        return d[0]
    return None


def is_greek(c):
    cp = ord(c)
    return (0x370 <= cp < 0x400 or 0x1F00 <= cp < 0x2000) and unicodedata.category(c)[0] == 'L'


def case_cat(x, y):
    ux, uy = x.isupper(), y.isupper()
    return 'UU' if ux and uy else 'Ul' if ux else 'ul' if uy else 'll'


def amount(record):
    return (getattr(record, 'XAdvance', 0) or 0) if record is not None else 0


def kerned_glyphs(font):
    """Glyphs that appear with a non-zero value in any kern lookup (the survey's test)."""
    out = set()
    for lookup in rhythm.kern_lookups(font):
        for t in lookup:
            if t.Format == 1:
                for g, ps in zip(t.Coverage.glyphs, t.PairSet):
                    for r in ps.PairValueRecord:
                        if amount(r.Value1):
                            out.update((g, r.SecondGlyph))
            else:
                c1, c2 = defaultdict(list), defaultdict(list)
                for g in t.Coverage.glyphs:
                    c1[t.ClassDef1.classDefs.get(g, 0)].append(g)
                for g, c in t.ClassDef2.classDefs.items():
                    c2[c].append(g)
                for i, r in enumerate(t.Class1Record):
                    for j, q in enumerate(r.Class2Record):
                        if amount(q.Value1):
                            out.update(c1[i])
                            out.update(c2[j])
    return out


class Shape:
    """Outline sides, advances and shaped kerning of the font as it is on disk."""

    def __init__(self, path, font):
        self.font, self.cmap, self.hmtx, self.gs = font, font.getBestCmap(), font['hmtx'], font.getGlyphSet()
        self.shaper = hb.Font(hb.Face(hb.Blob(open(path, "rb").read())))
        self.kerned = kerned_glyphs(font)
        self._sides, self._kern = {}, {}

    def name(self, c):
        return self.cmap.get(ord(c))

    def advance(self, name):
        return self.hmtx[name][0]

    def sides(self, name):
        if name not in self._sides:
            self._sides[name] = pairgap.sides(self.gs, name)
        return self._sides[name]

    def wider(self, name, plain):
        """Whether a glyph has something standing beside its base letter."""
        if plain is None or name == plain:
            return False
        width = [(lambda l, r: r[r > -1e5].max() - l[l < 1e5].min())(*self.sides(n)) for n in (name, plain)]
        return width[0] > width[1] + 30

    def ink(self, name):
        left, right = self.sides(name)
        return bool((left < 1e5).any())

    def kern(self, a, b, feats=None):
        """Kerning the font gives the pair a, b (single characters) when shaped."""
        key = (a, b, feats is not None)
        if key not in self._kern:
            buf = hb.Buffer()
            buf.add_str(a + b)
            buf.guess_segment_properties()
            hb.shape(self.shaper, buf, feats or {'liga': False})
            width = self.advance(self.font.getGlyphName(buf.glyph_infos[0].codepoint))
            self._kern[key] = buf.glyph_positions[0].x_advance - width
        return self._kern[key]

    def gap(self, nx, ny, zone):
        """Row gaps (no kerning) between the right side of nx and the left side of ny over the zone rows."""
        _, rx = self.sides(nx)
        ly, _ = self.sides(ny)
        g = (self.advance(nx) + ly - rx)[zone]
        return np.where(g > 1e5, 1e5, g)


def prox(g):
    return float(np.mean(np.maximum(g + 120.0, 20.0) ** -4.0))


class Model:
    """The calibrated optical model of build/pairs-2026-12-27/model.py, with targets from a-z A-Z."""

    def __init__(self, sh):
        self.sh, self.target = sh, {}
        for cat, pairs in (('UU', [(a, b) for a in UP for b in UP]),
                           ('Ul', [(a, b) for a in UP for b in LO]),
                           ('ll', [(a, b) for a in LO for b in LO])):
            zone = ZONE['UU'] if cat == 'UU' else ZONE['Ul']
            vals = [prox(sh.gap(sh.name(a), sh.name(b), zone) + sh.kern(a, b)) for a, b in pairs]
            self.target[cat] = float(np.median(vals))

    def value(self, nx, ny, cat):
        zone = ZONE['UU'] if cat == 'UU' else ZONE['Ul']
        g = self.sh.gap(nx, ny, zone)
        P = np.mean(np.maximum(g[None, :] + K[:, None] + 120.0, 20.0) ** -4.0, axis=1)
        tk = cat if cat in self.target else 'Ul'
        k = int(K[int(np.argmin(np.abs(np.log(P / self.target[tk]))))])
        v = int(round(0.6 * k))
        if abs(v) < 8:
            v = 0
        v = min(max(v, -90), 60)
        finite = g[g < 1e5]
        if finite.size:
            thr = 25 if cat == 'UU' else 20
            if finite.min() + v < thr:
                v = int(math.ceil(thr - finite.min()))
        if cat == 'ul':
            v = max(v, 0)
        return v


def left_accent(sh, c):
    """A capital with its accent or breathing in front: clearly wider than its base letter."""
    return c.isupper() and base(c) != c and sh.wider(sh.name(c), sh.name(base(c)))


def compute(sh, regular):
    model = Model(sh)
    out = {}
    cmap = sh.cmap

    # 5. Latin letters beyond the basic set that have no kerning
    latin = [chr(cp) for cp in sorted(cmap)
             if (0xC0 <= cp < 0x2B0 or 0x1E00 <= cp < 0x1F00) and unicodedata.category(chr(cp)) in ('Lu', 'Ll')
             and cmap[cp] not in sh.kerned and sh.ink(cmap[cp])]
    lat = sorted(BASIC) + latin
    for x in lat:
        for y in lat:
            if (x in BASIC and y in BASIC) or (x not in latin and y not in latin):
                continue
            if sh.kern(x, y):
                continue
            px, py = plain_base(x), plain_base(y)
            if px or py:
                p, q = px or x, py or y
                v = sh.kern(p, q) if p in BASIC and q in BASIC else \
                    model.value(sh.name(x), sh.name(y), case_cat(x, y))
            else:
                v = model.value(sh.name(x), sh.name(y), case_cat(x, y))
            if v:
                out[sh.name(x), sh.name(y)] = v

    # 3. Greek, polytonic included
    greek = [chr(cp) for cp in sorted(cmap) if is_greek(chr(cp)) and sh.ink(cmap[cp])]
    for x in greek:
        for y in greek:
            if ord(x) < 0x400 and ord(y) < 0x400 and sh.name(x) in sh.kerned and sh.name(y) in sh.kerned:
                continue
            if sh.kern(x, y):
                continue
            if left_accent(sh, y):
                continue
            bx, by = base(x), base(y)
            if sh.name(bx) in sh.kerned and sh.name(by) in sh.kerned:
                v = sh.kern(bx, by)                       # as without the accents, 0 included
            elif regular:
                v = model.value(sh.name(bx), sh.name(by), case_cat(bx, by))
            else:
                v = sh.kern(bx, by) or model.value(sh.name(bx), sh.name(by), case_cat(bx, by))
            if v:
                out[sh.name(x), sh.name(y)] = v
    for g in greek:
        look = base(g) if sh.name(base(g)) in sh.kerned else LOOK.get(base(g))
        if sh.name(g) in sh.kerned or not look:
            continue
        for p in AFTER:
            if sh.name(p) and not sh.kern(g, p) and sh.kern(look, p):
                out[sh.name(g), sh.name(p)] = sh.kern(look, p)
        for p in BEFORE:
            if sh.name(p) and not sh.kern(p, g) and sh.kern(p, look):
                out[sh.name(p), sh.name(g)] = sh.kern(p, look)

    # 4. Small capitals without kerning: the accented ones like their base letter, the others 0.8 of the capital pair
    sc = {chr(cp): n + '.sc' for cp, n in sorted(cmap.items()) if n + '.sc' in sh.hmtx.metrics
          and pairgap.script(chr(cp)) and not chr(cp).isupper()}
    for a, na in sc.items():
        for b, nb in sc.items():
            if na in sh.kerned and nb in sh.kerned or pairgap.script(a) != pairgap.script(b):
                continue
            p, q = base(a), base(b)
            if sh.kern(a, b, SC_FEATURES) or sh.wider(nb, sc.get(q)):
                continue
            if sc.get(p) in sh.kerned and sc.get(q) in sh.kerned:
                v = sh.kern(p, q, SC_FEATURES)
            else:
                A, B = p.upper(), q.upper()
                if len(A) != 1 or len(B) != 1 or not sh.name(A) or not sh.name(B):
                    continue
                pair = sh.name(A), sh.name(B)
                v = round(0.8 * (out.get(pair) or sh.kern(A, B) or model.value(*pair, 'UU')))
            if v:
                out[na, nb] = v
    return out


def add_lookup(font, out):
    """One class-based PairPos (format 2, flag 8) holding out, added to every kern feature."""
    gid = font.getReverseGlyphMap()
    rows, cols = defaultdict(dict), defaultdict(dict)
    for (a, b), v in out.items():
        rows[a][b] = v
        cols[b][a] = v
    rgroups, cgroups = defaultdict(list), defaultdict(list)
    for a, row in rows.items():
        rgroups[tuple(sorted(row.items()))].append(a)
    for b, col in cols.items():
        cgroups[tuple(sorted(col.items()))].append(b)
    rkeys, ckeys = list(rgroups), list(cgroups)
    sub = ot.PairPos()
    sub.Format, sub.ValueFormat1, sub.ValueFormat2 = 2, 4, 0
    sub.Coverage = ot.Coverage()
    sub.Coverage.glyphs = sorted(rows, key=gid.get)
    sub.ClassDef1, sub.ClassDef2 = ot.ClassDef(), ot.ClassDef()
    sub.ClassDef1.classDefs = {g: i + 1 for i, k in enumerate(rkeys) for g in rgroups[k]}
    sub.ClassDef2.classDefs = {g: j + 1 for j, k in enumerate(ckeys) for g in cgroups[k]}
    sub.Class1Count, sub.Class2Count = len(rkeys) + 1, len(ckeys) + 1
    rep_row = [dict(k) for k in rkeys]
    rep_col = [cgroups[k][0] for k in ckeys]
    sub.Class1Record = []
    for i in range(len(rkeys) + 1):
        rec = ot.Class1Record()
        rec.Class2Record = []
        for j in range(len(ckeys) + 1):
            c2 = ot.Class2Record()
            c2.Value1 = ot.ValueRecord()
            c2.Value1.XAdvance = int(rep_row[i - 1].get(rep_col[j - 1], 0)) if i and j else 0
            rec.Class2Record.append(c2)
        sub.Class1Record.append(rec)
    lookup = ot.Lookup()
    lookup.LookupType, lookup.LookupFlag, lookup.SubTable, lookup.SubTableCount = 2, 8, [sub], 1
    gpos = font['GPOS'].table
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
    index = len(gpos.LookupList.Lookup) - 1
    seen = set()
    for record in gpos.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern' and id(record.Feature) not in seen:
            seen.add(id(record.Feature))
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    return index


def apply(path, face):
    """Add the kerning described above to the font file in place; returns {(glyph, glyph): value}."""
    font = TTFont(path, recalcTimestamp=False)
    sh = Shape(path, font)
    out = compute(sh, face.endswith('-Regular'))
    groups, greek = defaultdict(dict), {n for c, n in sh.cmap.items() if is_greek(chr(c))}
    for (a, b), v in out.items():                 # one lookup per group: a single matrix would be mostly zeros
        plain = [n[:-3] if n.endswith('.sc') else n for n in (a, b)]
        groups[a.endswith('.sc') or b.endswith('.sc'), bool(greek & set(plain))][a, b] = v
    index = [add_lookup(font, groups[k]) for k in sorted(groups)]
    font.save(path)
    print(f'{face}: {len(out)} pairs written in lookups {index}', flush=True)
    return out


if __name__ == '__main__':
    apply(sys.argv[1], sys.argv[2])
    pairgap.apply(sys.argv[1], sys.argv[2])
