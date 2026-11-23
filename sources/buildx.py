"""Build the full Arbor Mono character set (Regular, Bold) with GPOS mark positioning."""
import os
import sys
import time
import pickle
import unicodedata
from multiprocessing import Pool

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import newTable
from fontTools.ttLib.tables._g_a_s_p import GASP_SYMMETRIC_SMOOTHING, GASP_SYMMETRIC_GRIDFIT, GASP_DOGRAY, GASP_GRIDFIT
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL

FAMILY = "Arbor Mono"          # single source of truth for the family name
VERSION = "1.000"
ADV = 600
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, 'fonts', 'ttf')
BUILD_DIR = os.path.join(ROOT, 'build')
FILE_STEM = FAMILY.replace(' ', '')

RANGES = [(0x0020, 0x007F), (0x00A0, 0x0100), (0x0100, 0x0180), (0x0180, 0x0250), (0x0250, 0x02B0),
          (0x02B0, 0x0300), (0x0370, 0x0400), (0x1D00, 0x1DC0), (0x1E00, 0x1F00), (0x2000, 0x2070),
          (0x2070, 0x20A0), (0x20A0, 0x20C0), (0x2100, 0x2150), (0x2150, 0x2190), (0x2190, 0x2200),
          (0x2200, 0x2300), (0x2300, 0x2400), (0x2500, 0x2600), (0x2600, 0x2800), (0x27C0, 0x2800),
          (0x2C60, 0x2C80), (0x3008, 0x300A)]
SPACES = [0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008, 0x2009, 0x200A, 0x202F, 0x205F]


def load():
    import xcore, xlatin, xgreek, xmath, xbox, xcompose  # noqa: registers everything
    return xcore, xcompose


def charset():
    X, C = load()
    cps = []
    for a, b in RANGES:
        for cp in range(a, b):
            if cp in SPACES:
                continue
            if C.supported(cp):
                cps.append(cp)
    return sorted(set(cps))


ASCII_NAMES = None


def gname(cp):
    if cp == 0x20:
        return 'space'
    n = UV2AGL.get(cp)
    if n and n not in ('.notdef',):
        return n
    return 'uni%04X' % cp if cp <= 0xFFFF else 'u%05X' % cp


def mark_name(cp):
    import xcore as X
    return X.MARKS[cp][0]


def _trace(field, dx=0.0):
    import engine as E
    pen = TTGlyphPen(None)
    if dx:
        tp = TransformPen(pen, (1, 0, 0, 1, dx, 0))
        E.field_to_glyph(field, lambda: tp)
    else:
        E.field_to_glyph(field, lambda: pen)
    return pen.glyph()


def work(args):
    bold, items = args
    X, C = load()
    import glyphs as G
    import numpy as np
    p = G.P(bold)
    out = []
    for kind, cp in items:
        try:
            if kind == 'char':
                f = C.get(cp, p)
                g = _trace(f)
                anc = None
                ch = chr(cp)
                cat = unicodedata.category(ch)
                if cat.startswith('L') and cp not in (0x02B0,):
                    k = X.base_kind(ch)
                    A = X.anchors(f, k, p)
                    if cp in X.STEM_TOP:
                        A['top'] = (X.STEM_TOP[cp], A['top'][1])
                    anc = {kk: (int(round(v[0])), int(round(v[1]))) for kk, v in A.items()}
                out.append((kind, cp, g, anc, None))
            else:  # combining mark
                att = X.MARKS[cp][1]
                mf = X.mark_field(cp, p, False)
                b = X.bbox(mf)
                if att == 'top':
                    dy = p.xh + X.TOP_GAP_LC
                    f = X.shift(mf, 0, dy)
                    top = b[3] + dy
                    extra = {'mkmk': (-300, int(top + X.STACK_GAP - X.TOP_GAP_LC))}
                elif att == 'bottom':
                    f = X.shift(mf, 0, -X.BOTTOM_GAP + 30)
                    extra = {}
                else:
                    f = mf
                    extra = {}
                out.append((kind, cp, _trace(f, -600), None, extra))
        except Exception as e:  # keep going; report
            out.append((kind, cp, None, None, repr(e)))
    return out


def notdef():
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1, rev) in ((80, 0, 520, 700, False), (130, 50, 470, 650, True)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if rev:
            pts = pts[::-1]
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


def features(glyph_of, anchors, mark_info, p):
    import xcore as X
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "languagesystem grek dflt;", ""]
    marks_by = {'top': [], 'bottom': [], 'cedilla': [], 'ogonek': [], 'horn': []}
    for mcp, (att, extra) in mark_info.items():
        marks_by[att].append(mcp)
    cls = {'top': 'TOP', 'bottom': 'BOTTOM', 'cedilla': 'CEDILLA', 'ogonek': 'OGONEK', 'horn': 'HORN'}
    for att, cps in marks_by.items():
        if not cps:
            continue
        names = ' '.join(mark_name(c) for c in cps)
        lines.append(f"markClass [{names}] <anchor -300 {p.xh if att == 'top' else 0}> @{cls[att]};")
    lines.append("")
    # mark feature
    lines.append("feature mark {")
    lines.append("  lookupflag 0;")
    for cp, A in sorted(anchors.items()):
        g = glyph_of[cp]
        tx, ty = A['top']
        bx, by = A['bottom']
        ox, oy = A['ogonek']
        hx, hy = A['horn']
        ytop = ty
        parts = [f"<anchor {tx} {ytop}> mark @TOP", f"<anchor {bx} 0> mark @BOTTOM",
                 f"<anchor {bx} 0> mark @CEDILLA", f"<anchor {ox} 0> mark @OGONEK",
                 f"<anchor {hx - 30} {hy - 40}> mark @HORN"]
        lines.append(f"  pos base {g} " + " ".join(parts) + ";")
    lines.append("} mark;")
    lines.append("")
    lines.append("feature mkmk {")
    for mcp, (att, extra) in mark_info.items():
        if att == 'top' and extra and 'mkmk' in extra:
            ax, ay = extra['mkmk']
            lines.append(f"  pos mark {mark_name(mcp)} <anchor {ax} {ay}> mark @TOP;")
    lines.append("} mkmk;")
    lines.append("")
    tops = ' '.join(mark_name(c) for c in marks_by['top'])
    if 0x0131 in glyph_of and 0x0237 in glyph_of:
        lines.append("lookup DOTLESS { sub i by %s; sub j by %s; } DOTLESS;" % (glyph_of[0x0131], glyph_of[0x0237]))
        lines.append("feature ccmp { sub [i j]' lookup DOTLESS [%s]; } ccmp;" % tops)
    # superscripts / subscripts
    sups = {'zero': 0x2070, 'one': 0x00B9, 'two': 0x00B2, 'three': 0x00B3, 'four': 0x2074, 'five': 0x2075,
            'six': 0x2076, 'seven': 0x2077, 'eight': 0x2078, 'nine': 0x2079, 'plus': 0x207A, 'equal': 0x207C,
            'parenleft': 0x207D, 'parenright': 0x207E}
    subs = {k: (0x2080 + i) for i, k in enumerate(['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven',
                                                     'eight', 'nine', 'plus'])}
    subs.update({'equal': 0x208C, 'parenleft': 0x208D, 'parenright': 0x208E})
    for feat, table in (('sups', sups), ('subs', subs), ('sinf', subs)):
        rules = [f"  sub {k} by {glyph_of[v]};" for k, v in table.items() if v in glyph_of]
        lines.append(f"feature {feat} {{\n" + "\n".join(rules) + f"\n}} {feat};")
    # GDEF
    bases = ' '.join(glyph_of[c] for c in sorted(glyph_of) if c not in mark_info)
    markg = ' '.join(mark_name(c) for c in mark_info)
    lines.append(f"table GDEF {{ GlyphClassDef [{bases}], , [{markg}], ; }} GDEF;")
    return "\n".join(lines)


def build(bold, out, procs=2):
    import glyphs as G
    p = G.P(bold)
    X, C = load()
    cps = charset()
    marks = sorted(X.MARKS)
    items = [('char', cp) for cp in cps] + [('mark', cp) for cp in marks]
    # interleave to balance cost
    chunks = [items[i::procs * 6] for i in range(procs * 6)]
    t = time.time()
    with Pool(procs) as pool:
        results = pool.map(work, [(bold, ch) for ch in chunks])
    res = [r for rr in results for r in rr]
    style = "Bold" if bold else "Regular"
    errors = [(k, hex(cp), e) for k, cp, g, a, e in res if g is None]
    print(f"{style}: {len(res)} glyphs in {time.time() - t:.0f}s; errors: {len(errors)}")
    for e in errors[:40]:
        print("   ", e)

    glyph_of = {}
    glyf = {'.notdef': notdef()}
    order = ['.notdef']
    cmap = {}
    anchors = {}
    mark_info = {}
    used = set(order)
    for kind, cp, g, anc, extra in sorted(res, key=lambda r: (r[0] != 'char', r[1])):
        if g is None:
            continue
        name = gname(cp) if kind == 'char' else mark_name(cp)
        if name in used:
            name = 'uni%04X' % cp
        used.add(name)
        glyf[name] = g
        order.append(name)
        cmap[cp] = name
        glyph_of[cp] = name
        if kind == 'char' and anc:
            anchors[cp] = anc
        if kind == 'mark':
            mark_info[cp] = (X.MARKS[cp][1], extra)
    for sp in SPACES:
        cmap[sp] = 'space'
    cmap[0x00A0] = glyph_of.get(0x00A0, 'space')

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf)
    glyfT = fb.font['glyf']
    metrics = {}
    ymin = ymax = 0
    for name in order:
        g = glyfT[name]
        g.recalcBounds(glyfT)
        lsb = g.xMin if g.numberOfContours else 0
        adv = 0 if name in {mark_name(c) for c in mark_info} else ADV
        metrics[name] = (adv, lsb)
        if g.numberOfContours:
            ymin = min(ymin, g.yMin)
            ymax = max(ymax, g.yMax)
    fb.setupHorizontalMetrics(metrics)
    asc, desc, gap = 960, -280, 0
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=gap)
    fb.setupNameTable({
        'familyName': FAMILY, 'styleName': style,
        'uniqueFontIdentifier': f"{FAMILY.replace(' ', '')}-{style};{VERSION}",
        'fullName': f"{FAMILY} {style}", 'psName': f"{FAMILY.replace(' ', '')}-{style}",
        'version': f"Version {VERSION}",
        'copyright': "Copyright 2026 The Arbor Mono Project Authors",
        'licenseDescription': "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        'licenseInfoURL': "https://openfontlicense.org",
        'designer': "Arbor Mono Project",
        'description': "A serifed monospace for code, terminals and academic writing: extended Latin, "
                       "Greek, IPA, mathematics, arrows and box drawing.",
    })
    fb.setupOS2(version=4, xAvgCharWidth=ADV, usWeightClass=700 if bold else 400, usWidthClass=5, fsType=0,
                achVendID='NONE', fsSelection=(0x20 if bold else 0x40) | 0x80,
                sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=gap,
                usWinAscent=max(asc, ymax), usWinDescent=max(-desc, -ymin),
                sxHeight=p.xh, sCapHeight=p.cap,
                ulCodePageRange1=(1 << 0) | (1 << 1) | (1 << 3) | (1 << 4) | (1 << 7) | (1 << 8),
                panose=dict(bFamilyType=2, bSerifStyle=2, bWeight=8 if bold else 5, bProportion=9, bContrast=4,
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0),
                yStrikeoutPosition=p.ma - 10, yStrikeoutSize=p.OP, usDefaultChar=0, usBreakChar=32, usMaxContext=3)
    fb.setupPost(isFixedPitch=1, underlinePosition=-150, underlineThickness=int(p.OP * 0.9))
    fb.font['head'].macStyle = 1 if bold else 0
    gasp = newTable('gasp')
    gasp.gaspRange = {0xFFFF: GASP_SYMMETRIC_SMOOTHING | GASP_SYMMETRIC_GRIDFIT | GASP_DOGRAY | GASP_GRIDFIT}
    fb.font['gasp'] = gasp
    fea = features(glyph_of, anchors, mark_info, p)
    os.makedirs(BUILD_DIR, exist_ok=True)
    with open(os.path.join(BUILD_DIR, f'features-{style}.fea'), 'w') as fh:
        fh.write(fea)
    addOpenTypeFeaturesFromString(fb.font, fea)
    fb.font['OS/2'].recalcUnicodeRanges(fb.font)
    fb.save(out)
    print("saved", out, len(order), "glyphs")
    return glyph_of




if __name__ == '__main__':
    os.makedirs(FONT_DIR, exist_ok=True)
    which = sys.argv[1:] or ['r', 'b']
    if 'r' in which:
        build(False, os.path.join(FONT_DIR, f'{FILE_STEM}-Regular.ttf'))
    if 'b' in which:
        build(True, os.path.join(FONT_DIR, f'{FILE_STEM}-Bold.ttf'))
