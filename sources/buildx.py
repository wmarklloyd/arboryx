"""Build the full Arboryx Mono character set (Regular, Bold) with GPOS mark positioning."""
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
import xnarrow
from serif_alignment import align_fitted_serif, upper_serif

FAMILY = "Arboryx Mono"          # single source of truth for the family name
PROP_FAMILY = "Arboryx"          # the proportional companion family (xprop.py)
# proportional spaces (U+0020/U+00A0 use SPACE_W): advance widths
SPACE_W = 260
PROP_SPACES = {0x2000: 500, 0x2001: 1000, 0x2002: 500, 0x2003: 1000, 0x2004: 333, 0x2005: 250, 0x2006: 167,
               0x2007: 560, 0x2008: None, 0x2009: 200, 0x200A: 100, 0x202F: 200, 0x205F: 222}
VERSION = "2.100"
REPO_URL = "https://github.com/wmarklloyd/arboryx"
COPYRIGHT = f"Copyright 2026 The Arboryx Project Authors ({REPO_URL})"
UNDERLINE = (-150, 70)      # post.underlinePosition / Thickness, shared by every style
ADV = xnarrow.ADV          # advance of every glyph in Arboryx Mono: 573, the width of Noto Serif Mono (xnarrow.py)
# Combining marks are drawn 1 unit right of the previous cell's centre, with their anchor there
# too: rendering is unchanged, but GPOS never positions a mark by exactly (0, 0), which shapers
# and shaperglot read as "not attached" on centred letters such as I and U.
MARK_X = -299              # proportional family (marks centred 1 unit right of the previous cell's centre)
MARK_X_MONO = 287 - xnarrow.ADV    # mono: cell centre 286.5, anchors 0.5 right of it: -286


def mark_x(p):
    return MARK_X if p.prop else MARK_X_MONO
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Output locations can be redirected (isolated trial builds never touch the live fonts or hint controls):
#   ARBORYX_FONT_DIR, ARBORYX_BUILD_DIR, ARBORYX_HINT_DIR
# Not fonts/ttf: this builder does not reproduce the released fonts there (see sources/companions/).
FONT_DIR = os.environ.get('ARBORYX_FONT_DIR') or os.path.join(ROOT, 'build', 'fields-ttf')
BUILD_DIR = os.environ.get('ARBORYX_BUILD_DIR') or os.path.join(ROOT, 'build')
FILE_STEM = FAMILY.replace(' ', '')

RANGES = [(0x0020, 0x007F), (0x00A0, 0x0100), (0x0100, 0x0180), (0x0180, 0x0250), (0x0250, 0x02B0),
          (0x02B0, 0x0300), (0x0370, 0x0400), (0x1D00, 0x1DC0), (0x1E00, 0x1F00), (0x2000, 0x2070),
          (0x2070, 0x20A0), (0x20A0, 0x20C0), (0x2100, 0x2150), (0x2150, 0x2190), (0x2190, 0x2200),
          (0x2200, 0x2300), (0x2300, 0x2400), (0x2500, 0x2600), (0x2600, 0x2800), (0x27C0, 0x2800),
          (0x2C60, 0x2C80), (0x3008, 0x300A), (0xA720, 0xA800),
          (0x2460, 0x2500)]
SPACES = [0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008, 0x2009, 0x200A, 0x202F, 0x205F,
          0x2028, 0x2029]   # line / paragraph separators: blank, like space


def load():
    import xcore, xlatin, xgreek, xmath, xbox, xextra, xafrican, xitalic, xprop, xcompose, xpolytonic  # noqa: registers everything
    return xcore, xcompose


def charset():
    X, C = load()
    cps = []
    import xpolytonic
    for a, b in RANGES + xpolytonic.RANGES:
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


def _trace(field, dx=0.0, flat_serif=None):
    import engine as E
    import glyphs as G
    field = G.clean_field(field)          # no specks or slits narrower than 6 units (defects.py)
    if flat_serif is not None and not flat_serif.has_accents:
        field = E.I(field, E.keep_below(flat_serif.height))
    pen = TTGlyphPen(None)
    if dx:
        tp = TransformPen(pen, (1, 0, 0, 1, dx, 0))
        E.field_to_glyph(field, lambda: tp)
    else:
        E.field_to_glyph(field, lambda: pen)
    glyph = pen.glyph()
    align_fitted_serif(glyph, flat_serif)
    return clean_glyph(glyph)


def clean_glyph(g):
    """After rounding to integers: drop repeated points (zero-length / degenerate quadratic
    segments) and contours that collapsed to a speck (fontspector overlapping_path_segments,
    outline_direction, contour_count)."""
    from array import array
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    if g.numberOfContours <= 0:
        return g
    coords, flags, start = list(g.coordinates), list(g.flags), 0
    nc, nf, ne = [], [], []
    for end in g.endPtsOfContours:
        pts = list(zip(coords[start:end + 1], flags[start:end + 1]))
        start = end + 1
        out = []
        for pt in pts:
            if out and pt[0] == out[-1][0]:
                if pt[1] & 1:            # keep the on-curve one
                    out[-1] = pt
                continue
            out.append(pt)
        while len(out) > 1 and out[0][0] == out[-1][0]:
            if out[-1][1] & 1:
                out[0] = out[-1]
            out.pop()
        xs = [c[0] for c, _ in out]
        ys = [c[1] for c, _ in out]
        if len(out) < 3 or (max(xs) - min(xs)) * (max(ys) - min(ys)) < 9:
            continue
        nc += [c for c, _ in out]
        nf += [f for _, f in out]
        ne.append(len(nc) - 1)
    g.coordinates = GlyphCoordinates(nc)
    g.flags = array('B', nf)
    g.endPtsOfContours = ne
    g.numberOfContours = len(ne)
    return g


def _carry(A, p, y0, dx):
    """Move anchors measured on the upright glyph through its shift (proportional spacing, italic
    centring) and slant."""
    import xitalic
    if not p.italic and not dx:
        return A
    return {k: xitalic.anchor_xy(x, y, p, y0, dx) for k, (x, y) in A.items()}


def work(args):
    bold, italic, prop, items, clear_after_glyph = args
    X, C = load()
    import glyphs as G
    import numpy as np
    import xitalic
    import xprop
    import xfigures
    from xlatin import small_bold
    p = G.P(bold, italic, prop)

    def place(cp, f):
        if p.prop:
            fin, y0, sdx, adv = xprop.final(cp, p, f)
        else:
            fin, y0, sdx = xitalic.final(cp, p, f)
            adv = ADV
            fin, nmap = xnarrow.apply(cp, p, fin)       # the 573 cell: recentre, narrow what overflows
            return fin, y0, sdx, adv, nmap
        return fin, y0, sdx, adv, None
    out = []
    for item_i, (kind, cp) in enumerate(items, 1):
        try:
            if kind == 'char':
                f = C.get(cp, p)                        # upright (italics: the upright cursive design)
                if cp == 0x0061 and p.bold and p.italic:
                    # Open only direct Bold Italic a; composed accents keep the base default.
                    f = xitalic.i_a(p, exit_waist_factor=0.88, exit_inner_factor=1.08)
                fin, y0, sdx, adv, nmap = place(cp, f)  # spaced / slanted and re-centred
                serif = upper_serif(cp, x_height=p.xh, cap_height=p.cap,
                                    small_embolden=small_bold(p, 0.075))
                if 0x30 <= cp <= 0x39 and xfigures.active(p):
                    assert p.prop or nmap[0] >= 0.9995, chr(cp)  # the figures fit the 573 cell unnarrowed
                    g = xfigures.glyph(chr(cp), p, sdx if p.prop else nmap[2])
                else:
                    g = _trace(fin, sdx if p.prop else nmap[2], flat_serif=serif)
                anc = None
                ch = chr(cp)
                cat = unicodedata.category(ch)
                if (cat.startswith('L') and cp not in (0x02B0,)) or cp == 0x25CC or cp in X.KIND_OVERRIDE:
                    k = 'lc' if cp == 0x25CC else X.base_kind(ch)
                    A = X.anchors(f, k, p)
                    if cp == 0x0061 and p.bold and p.italic:
                        # Keep the direct-a mark anchors at their pre-edit placement.
                        anchor_f = X.field(cp, p)
                        A = X.anchors(anchor_f, k, p)
                        _, anchor_y0, anchor_sdx, _, anchor_nmap = place(cp, anchor_f)
                    elif cp in (0x0391, 0x0386) and p.bold:
                        # The Greek Alpha counter relief changes the bottom-zone
                        # centroid by only a few units. Keep Greek marks at the
                        # established Latin-A-based positions while the outline
                        # remains target-local; for tonos, rebuild its anchor
                        # field with the unrelieved capital base as well.
                        original_alpha = X.UNI[0x0391]
                        X.UNI[0x0391] = lambda q: G.g_A(q)
                        X.clear_cache()
                        try:
                            anchor_f = G.g_A(p) if cp == 0x0391 else C.get(cp, p)
                            A = X.anchors(anchor_f, k, p)
                            _, anchor_y0, anchor_sdx, _, anchor_nmap = place(cp, anchor_f)
                        finally:
                            X.UNI[0x0391] = original_alpha
                            X.clear_cache()
                    elif cp in (0x0132, 0x0133):
                        # Local IJ lower-return relief must not move the existing
                        # mark anchors on the paired letterforms.
                        if p.prop:
                            anchor_f = xprop.ij_anchor_field(cp, p)
                        else:
                            import xlatin
                            anchor_f = xlatin.ij_anchor_field(cp, p)
                        A = X.anchors(anchor_f, k, p)
                        _, anchor_y0, anchor_sdx, _, anchor_nmap = place(cp, anchor_f)
                    else:
                        anchor_y0, anchor_sdx, anchor_nmap = y0, sdx, nmap
                    if cp in (0x0154, 0x1E58) and p.bold:
                        # Keep the source top anchor stable when a precomposed R cap is clipped.
                        A['top'] = X.anchors(X.field(ord('R'), p), 'uc', p)['top']
                    if cp in X.STEM_TOP:
                        A['top'] = (X.STEM_TOP[cp], A['top'][1])
                    A = _carry(A, p, anchor_y0, anchor_sdx)
                    if anchor_nmap:
                        A = {kk: (xnarrow.anchor(v[0], anchor_nmap), v[1]) for kk, v in A.items()}
                    anc = {kk: (int(round(v[0])), int(round(v[1]))) for kk, v in A.items()}
                out.append((kind, cp, g, anc, adv))
            elif kind == 'extra':  # dotless form of a soft-dotted letter (unencoded)
                import xextra
                f = xextra.DOTLESS[cp](p)
                A = X.anchors(f, 'lc', p)
                if cp in (0x012F, 0x1ECB, 0x1E2D, 0x0268):            # i-based: over the stem of ı
                    A['top'] = (X.STEM_TOP[0x0131], A['top'][1])
                fin, y0, sdx, adv, nmap = place(cp, f)
                if cp == 0x02B2 and p.prop and p.bold and not p.italic:
                    # Match the established dotless superscript-j Bold advance.
                    adv = 232
                A = _carry(A, p, y0, sdx)
                if nmap:
                    A = {kk: (xnarrow.anchor(v[0], nmap), v[1]) for kk, v in A.items()}
                anc = {kk: (int(round(v[0])), int(round(v[1]))) for kk, v in A.items()}
                out.append((kind, cp, _trace(fin, sdx if p.prop else nmap[2]), anc, adv))
            elif kind == 'lig':  # proportional ligature (cp holds its glyph name)
                f, adv = xprop.ligature(cp, p)
                if p.italic:
                    f = X.shear(f, p.tan, p.xh / 2)
                out.append((kind, cp, _trace(f, xprop.LIG_ORIGIN), None, adv))
            elif kind == 'alt':  # proportional slashed zero (mono drawing, spaced like the zero)
                f = xprop.mono(ord('0'), p)
                dx, adv = xprop.spacing(ord('0'), p)
                if p.italic:
                    f = X.shear(f, p.tan, p.cap / 2)
                g = xfigures.glyph('0', p, dx, slashed=True) if xfigures.active(p) else _trace(f, dx)
                out.append((kind, cp, g, None, adv))
            else:  # combining mark
                att = X.MARKS[cp][1]
                mf = X.mark_field(cp, p, False)
                b = X.bbox(mf)
                # italics: each mark is slanted about its own attachment height (the class anchor's
                # y), so the anchor point itself does not move and the mark leans from it
                if att == 'top':
                    dy = p.xh + X.TOP_GAP_LC
                    f = X.shear(X.shift(mf, 0, dy), p.tan, p.xh)
                    top = b[3] + dy
                    ymk = top + X.STACK_GAP - X.TOP_GAP_LC
                    extra = {'mkmk': (int(round(mark_x(p) + (ymk - p.xh) * p.tan)), int(ymk))}
                elif att == 'bottom':
                    f = X.shear(X.shift(mf, 0, -X.BOTTOM_GAP + 30), p.tan, 0)
                    extra = {}
                else:
                    f = X.shear(mf, p.tan, 0)
                    extra = {}
                import xafrican
                dx = mark_x(p) + (0 if cp in xafrican.DOUBLE_MARKS else -300)   # double marks span two cells
                out.append((kind, cp, _trace(f, dx), None, extra))
        except Exception as e:  # keep going; report
            out.append((kind, cp, None, None, repr(e)))
        finally:
            if clear_after_glyph and item_i % 64 == 0:
                X.clear_cache()
    return out


def notdef(cx=300):
    pen = TTGlyphPen(None)
    d = cx - 300
    for (x0, y0, x1, y1, rev) in ((80 + d, 0, 520 + d, 700, False), (130 + d, 50, 470 + d, 650, True)):
        pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if rev:
            pts = pts[::-1]
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


def _tackfoot_hosts(glyph_of, dotless_of=None):
    """Glyphs whose heavy baseline feet need extra room before U+031E."""
    hosts = set()
    for cp, glyph in glyph_of.items():
        char = unicodedata.normalize('NFD', chr(cp))
        if char and unicodedata.category(char[0]).startswith('L') and char[0] in 'HIil':
            hosts.add(glyph)
    i_name = glyph_of.get(ord('i'))
    if i_name:
        dotless_name = (dotless_of or {}).get(i_name)
        if dotless_name:
            hosts.add(dotless_name)
    return hosts


def features(glyph_of, anchors, mark_info, p, dotless_of=None, advs=None, kern=''):
    import xcore as X
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "languagesystem grek dflt;", ""]
    marks_by = {'top': [], 'bottom': [], 'cedilla': [], 'ogonek': [], 'horn': [], 'topdot': [],
                'qvline': [], 'tackfoot': [], 'rdotbelow': []}
    for mcp, (att, extra) in mark_info.items():
        if p.bold and att == 'top' and mcp == 0x0307:
            marks_by['topdot'].append(mcp)
        elif att == 'bottom' and mcp == 0x0329:
            marks_by['qvline'].append(mcp)
        elif att == 'bottom' and mcp == 0x031E:
            marks_by['tackfoot'].append(mcp)
        elif p.bold and att == 'bottom' and mcp == 0x0323:
            marks_by['rdotbelow'].append(mcp)
        else:
            marks_by[att].append(mcp)
    cls = {'top': 'TOP', 'bottom': 'BOTTOM', 'cedilla': 'CEDILLA', 'ogonek': 'OGONEK',
           'horn': 'HORN', 'topdot': 'TOPDOT', 'qvline': 'QVLINE', 'tackfoot': 'TACKFOOT',
           'rdotbelow': 'RDOTBELOW'}
    for att, cps in marks_by.items():
        if not cps:
            continue
        names = ' '.join(mark_name(c) for c in cps)
        lines.append(f"markClass [{names}] <anchor {mark_x(p)} {p.xh if att == 'top' else 0}> @{cls[att]};")
    lines.append("")
    # mark feature
    lines.append("feature mark {")
    lines.append("  lookupflag 0;")
    advs = advs or {}
    tackfoot_hosts = _tackfoot_hosts(glyph_of, dotless_of) if p.bold else set()

    def nz(x, y, ymark):
        # a base anchor at advance + MARK_X (at the mark's height) would mean a (0, 0) offset
        return x + 1 if (x == advs.get(g, ADV) + mark_x(p) and y == ymark) else x

    for g, A in sorted(anchors.items()):
        tx, ty = A['top']
        bx, by = A['bottom']
        ox, oy = A['ogonek']
        hx, hy = A['horn']
        ytop = ty
        tx, bx, ox = nz(tx, ty, p.xh), nz(bx, 0, 0), nz(ox, 0, 0)
        parts = [f"<anchor {tx} {ytop}> mark @TOP", f"<anchor {bx} 0> mark @BOTTOM",
                 f"<anchor {bx} 0> mark @CEDILLA", f"<anchor {ox} 0> mark @OGONEK",
                 f"<anchor {hx - 30} {hy - 40}> mark @HORN"]
        qx = bx + (72 if g == glyph_of.get(ord('q')) else 0)
        parts.append(f"<anchor {qx} 0> mark @QVLINE")
        tack_y = -60 if p.bold and g in tackfoot_hosts else 0
        parts.append(f"<anchor {bx} {tack_y}> mark @TACKFOOT")
        if p.bold:
            dotbelow_y = -20 if g == glyph_of.get(ord('r')) else 0
            parts.append(f"<anchor {bx} {dotbelow_y}> mark @RDOTBELOW")
        if p.bold:
            dot_tx = tx - (24 if g == glyph_of.get(ord('r')) else 0)
            parts.append(f"<anchor {dot_tx} {ytop}> mark @TOPDOT")
        lines.append(f"  pos base {g} " + " ".join(parts) + ";")
    lines.append("} mark;")
    lines.append("")
    lines.append("feature mkmk {")
    for mcp, (att, extra) in mark_info.items():
        if att == 'top' and extra and 'mkmk' in extra:
            ax, ay = extra['mkmk']
            lines.append(f"  pos mark {mark_name(mcp)} <anchor {ax} {ay}> mark @TOP;")
            if p.bold:
                lines.append(f"  pos mark {mark_name(mcp)} <anchor {ax} {ay}> mark @TOPDOT;")
    lines.append("} mkmk;")
    lines.append("")
    # soft-dotted letters lose their dot before a top mark, also when below-marks come between
    tops = ' '.join(mark_name(c) for c in marks_by['top'] + marks_by['topdot'])
    below = ' '.join(mark_name(c) for att in ('bottom', 'cedilla', 'ogonek', 'qvline', 'tackfoot', 'rdotbelow') for c in marks_by[att])
    if 0x0131 in glyph_of and 0x0237 in glyph_of:
        pairs = [('i', glyph_of[0x0131]), ('j', glyph_of[0x0237])] + sorted((dotless_of or {}).items())
        lines.append("@SOFT = [%s];" % ' '.join(a for a, b in pairs))
        lines.append("@SOFT_DOTLESS = [%s];" % ' '.join(b for a, b in pairs))
        lines.append("@TOPMARK = [%s];" % tops)
        lines.append("@BELOWMARK = [%s];" % below)
        lines.append("lookup DOTLESS { sub @SOFT by @SOFT_DOTLESS; } DOTLESS;")
        lines += ["feature ccmp {",
                  "  sub @SOFT' lookup DOTLESS @TOPMARK;",
                  "  sub @SOFT' lookup DOTLESS @BELOWMARK @TOPMARK;",
                  "  sub @SOFT' lookup DOTLESS @BELOWMARK @BELOWMARK @TOPMARK;",
                  "} ccmp;"]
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
    extra_bases = ['f_i', 'f_l', 'f_f', 'f_f_i', 'f_f_l', 'zero.slash'] if p.prop else []
    bases = ' '.join([glyph_of[c] for c in sorted(glyph_of) if c not in mark_info] +
                     sorted((dotless_of or {}).values()) + extra_bases)
    markg = ' '.join(mark_name(c) for c in mark_info)
    lines.append(f"table GDEF {{ GlyphClassDef [{bases}], , [{markg}], ; }} GDEF;")
    if p.prop:
        lines.append("feature liga {\n  sub f f i by f_f_i;\n  sub f f l by f_f_l;\n  sub f f by f_f;\n"
                     "  sub f i by f_i;\n  sub f l by f_l;\n} liga;")
        lines.append("feature zero {\n  sub zero by zero.slash;\n} zero;")
    if kern:
        lines.append(kern)
    return "\n".join(lines)


def build(bold, out, italic=False, procs=2, prop=False):
    import glyphs as G
    p = G.P(bold, italic, prop)
    family = PROP_FAMILY if prop else FAMILY
    X, C = load()
    cps = charset()
    marks = sorted(X.MARKS)
    import xextra
    items = [('char', cp) for cp in cps] + [('mark', cp) for cp in marks] + \
            [('extra', cp) for cp in sorted(xextra.DOTLESS) if cp in cps]
    if prop:
        import xprop
        items += [('lig', n) for n in xprop.LIGATURES] + [('alt', 'zero.slash')]
    # interleave to balance cost
    chunks = [items[i::procs * 6] for i in range(procs * 6)]
    t = time.time()
    jobs = [(bold, italic, prop, ch, procs <= 1) for ch in chunks]
    if procs <= 1:
        results = []
        for job in jobs:
            results.append(work(job))
            X.clear_cache()
    else:
        with Pool(procs) as pool:
            results = pool.map(work, jobs)
    res = [r for rr in results for r in rr]
    style = {(False, False): "Regular", (True, False): "Bold", (False, True): "Italic",
             (True, True): "Bold Italic"}[(bold, italic)]
    ps_style = style.replace(' ', '')
    fstem = family.replace(' ', '')
    errors = [(k, hex(cp), e) for k, cp, g, a, e in res if g is None]
    print(f"{style}: {len(res)} glyphs in {time.time() - t:.0f}s; errors: {len(errors)}")
    for e in errors[:40]:
        print("   ", e)

    glyph_of = {}
    glyf = {".notdef": notdef(300 if prop else ADV / 2)}
    order = ['.notdef']
    cmap = {}
    anchors = {}
    mark_info = {}
    used = set(order)
    dotless_of = {}
    advs = {}
    korder = {'char': 0, 'mark': 1, 'extra': 2, 'lig': 3, 'alt': 4}
    for kind, cp, g, anc, extra in sorted(res, key=lambda r: (korder[r[0]], r[1])):
        if g is None:
            continue
        if kind in ('lig', 'alt'):
            glyf[cp] = g
            order.append(cp)
            advs[cp] = extra
            continue
        if kind == 'extra':
            if cp not in glyph_of:
                continue
            name = glyph_of[cp] + '.dotless'
            glyf[name] = g
            order.append(name)
            dotless_of[glyph_of[cp]] = name
            anchors[name] = anc
            advs[name] = extra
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
            anchors[name] = anc
        if kind == 'char':
            advs[name] = extra
        if kind == 'mark':
            mark_info[cp] = (X.MARKS[cp][1], extra)
    if prop:
        # typographic spaces with their own widths (the mono font maps them all to its one space)
        advs['space'] = SPACE_W
        if 0x00A0 in glyph_of:
            advs[glyph_of[0x00A0]] = SPACE_W
        for sp, w in PROP_SPACES.items():
            name = 'uni%04X' % sp
            glyf[name] = TTGlyphPen(None).glyph()
            order.append(name)
            cmap[sp] = name
            advs[name] = w if w is not None else advs.get(glyph_of.get(0x2E), 250)
    else:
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
        adv = 0 if name in {mark_name(c) for c in mark_info} else (advs.get(name, ADV) if prop else ADV)
        metrics[name] = (adv, lsb)
        if g.numberOfContours:
            ymin = min(ymin, g.yMin)
            ymax = max(ymax, g.yMax)
    fb.setupHorizontalMetrics(metrics)
    asc, desc, gap = 960, -280, 0
    # caret slope: rise / run = 1 / tan(slant)
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=gap, caretSlopeRise=1000 if italic else 1,
                             caretSlopeRun=int(round(1000 * p.tan)) if italic else 0)
    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f"{fstem}-{ps_style};{VERSION}",
        'fullName': f"{family} {style}", 'psName': f"{fstem}-{ps_style}",
        'version': f"Version {VERSION}",
        'copyright': COPYRIGHT.replace(FAMILY, family),
        'licenseDescription': "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                              "This license is available with a FAQ at: https://openfontlicense.org",
        'licenseInfoURL': "https://openfontlicense.org",
        'designer': "Mark Lloyd",
        'manufacturer': "Mark Lloyd",
        'vendorURL': REPO_URL,
        'designerURL': REPO_URL,
        'description': ("A serifed text typeface, the proportional companion to Arboryx Mono: extended "
                        "Latin, Greek, IPA, mathematics." if prop else
                        "A serifed monospace for code, terminals and academic writing: extended Latin, "
                        "Greek, IPA, mathematics, arrows and box drawing."),
    }, mac=False)
    nz_adv = [a for n, (a, _) in metrics.items() if a]
    fb.setupOS2(version=4, xAvgCharWidth=int(round(sum(nz_adv) / len(nz_adv))) if prop else ADV, usWeightClass=700 if bold else 400, usWidthClass=5, fsType=0,
                achVendID='NONE', fsSelection=(0x20 if bold else (0 if italic else 0x40)) | (0x01 if italic else 0) | 0x80 | 0x100,
                sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=gap,
                usWinAscent=max(asc, ymax), usWinDescent=max(-desc, -ymin),
                sxHeight=p.xh, sCapHeight=p.cap,
                ulCodePageRange1=(1 << 0) | (1 << 1) | (1 << 3) | (1 << 4) | (1 << 7) | (1 << 8),
                panose=dict(bFamilyType=2, bSerifStyle=2, bWeight=8 if bold else 5, bProportion=3 if prop else 9, bContrast=4,
                            bStrokeVariation=0, bArmStyle=0, bLetterForm=0, bMidline=0, bXHeight=0),
                yStrikeoutPosition=p.ma - 10, yStrikeoutSize=p.OP, usDefaultChar=0, usBreakChar=32, usMaxContext=3)
    fb.setupPost(isFixedPitch=0 if prop else 1, underlinePosition=UNDERLINE[0], underlineThickness=UNDERLINE[1],
                 italicAngle=-p.slant)
    fb.font['head'].macStyle = (1 if bold else 0) | (2 if italic else 0)
    gasp = newTable('gasp')
    gasp.gaspRange = {0xFFFF: GASP_SYMMETRIC_SMOOTHING | GASP_SYMMETRIC_GRIDFIT | GASP_DOGRAY | GASP_GRIDFIT}
    fb.font['gasp'] = gasp
    kern = ''
    if prop:
        import xkern
        kern = xkern.kern_feature(fb.font, glyph_of, metrics, p)
    fea = features(glyph_of, anchors, mark_info, p, dotless_of, advs if prop else None, kern)
    os.makedirs(BUILD_DIR, exist_ok=True)
    with open(os.path.join(BUILD_DIR, f'features-{fstem}-{ps_style}.fea'), 'w') as fh:
        fh.write(fea)
    addOpenTypeFeaturesFromString(fb.font, fea)
    fb.font['OS/2'].recalcUnicodeRanges(fb.font)
    import io
    buf = io.BytesIO()
    fb.save(buf)
    write_bytes_retry(out, buf.getvalue())
    print("saved", out, len(order), "glyphs")
    return glyph_of




def write_bytes_retry(path, data, tries=20, wait=1.5):
    """Write a font file, retrying while another program briefly holds it open (on this machine a
    viewer/indexer opens fonts/ttf/*.ttf right after each write)."""
    import time
    for i in range(tries):
        try:
            with open(path, 'wb') as fh:
                fh.write(data)
            return
        except PermissionError:
            if i == tries - 1:
                raise SystemExit(f'{path} stayed open in another program for {tries * wait:.0f} s; '
                                 f'close it and build again')
            time.sleep(wait)


def save_if_changed(font, path):
    """Write `font` to `path` only if the bytes differ (head.modified is kept), so a font file that
    another program holds open (an installed copy, a viewer) blocks the build only if it really
    has to change."""
    import io
    font.recalcTimestamp = False
    buf = io.BytesIO()
    font.save(buf)
    data = buf.getvalue()
    if os.path.exists(path):
        with open(path, 'rb') as fh:
            if fh.read() == data:
                return False
    write_bytes_retry(path, data)
    return True


def finalize(paths, built=None):
    """Family-level fix-ups after the styles are built: one set of win metrics covering every glyph
    of every style, STAT and meta tables. Every style is read; only the styles in `built` (default:
    all) are written. A style left out must already carry the family's win metrics."""
    from fontTools.ttLib import TTFont
    from fontTools.otlLib.builder import buildStatTable
    paths = [p for p in paths if os.path.exists(p)]
    fonts = [TTFont(p) for p in paths]
    ymax = max(f['head'].yMax for f in fonts)
    ymin = min(f['head'].yMin for f in fonts)
    built = set(paths if built is None else built)
    for f, path in zip(fonts, paths):
        os2 = f['OS/2']
        if path not in built:
            if (os2.usWinAscent, os2.usWinDescent) != (max(os2.sTypoAscender, ymax),
                                                      max(-os2.sTypoDescender, -ymin)):
                raise SystemExit(f'{os.path.basename(path)} needs new win metrics: rebuild every style')
            continue
        f['head'].fontRevision = float(VERSION)
        os2.usWinAscent = max(os2.sTypoAscender, ymax)
        os2.usWinDescent = max(-os2.sTypoDescender, -ymin)
        bold = os2.usWeightClass == 700
        italic = bool(os2.fsSelection & 1)
        buildStatTable(f, [
            dict(tag='wght', name='Weight', values=[
                dict(value=700, name='Bold') if bold else
                dict(value=400, name='Regular', flags=2, linkedValue=700)]),
            dict(tag='ital', name='Italic', values=[
                dict(value=1, name='Italic') if italic else
                dict(value=0, name='Roman', flags=2, linkedValue=1)]),
        ], elidedFallbackName=2)
        meta = newTable('meta')
        meta.data = {'dlng': 'Latn, Grek', 'slng': 'Latn, Grek'}
        f['meta'] = meta
        changed = save_if_changed(f, path)
        print('finalized', os.path.basename(path), 'win', os2.usWinAscent, os2.usWinDescent,
              '' if changed else '(unchanged)')


if __name__ == '__main__':
    import hint
    hint.guard_live([os.path.join(FONT_DIR, 'any.ttf')])        # before an hour of building, not after
    os.makedirs(FONT_DIR, exist_ok=True)
    # r b i bi: Arboryx Mono;  pr pb pi pbi: Arboryx (proportional). No style given: Arboryx Mono, all four.
    worker_args = [a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--workers=')]
    if len(worker_args) > 1:
        raise SystemExit('use --workers=N once')
    try:
        workers = int(worker_args[0]) if worker_args else 2
    except ValueError:
        raise SystemExit('--workers must be a positive integer')
    if workers < 1:
        raise SystemExit('--workers must be a positive integer')
    if '--serial' in sys.argv[1:]:
        workers = 1
    styles = {'r': ('Regular', False, False), 'b': ('Bold', True, False),
              'i': ('Italic', False, True), 'bi': ('BoldItalic', True, True)}
    keys = [a for a in sys.argv[1:] if a in styles or (a[:1] == 'p' and a[1:] in styles) or a == 'p']
    if 'p' in keys:                                     # 'p' alone: the whole proportional family
        keys = [k for k in keys if k != 'p'] + ['p' + k for k in styles]
    keys = keys or list(styles)
    for prop, stem in ((False, FILE_STEM), (True, PROP_FAMILY.replace(' ', ''))):
        which = [k[1:] if prop else k for k in keys if k.startswith('p') == prop and (k[1:] if prop else k) in styles]
        if not which:
            continue
        paths = {name: os.path.join(FONT_DIR, f'{stem}-{name}.ttf') for name, _, _ in styles.values()}
        for key in which:
            name, bold, italic = styles[key]
            build(bold, paths[name], italic, procs=workers, prop=prop)
        built = [paths[styles[k][0]] for k in which]
        finalize(list(paths.values()), built)
        if '--no-hint' not in sys.argv:
            import hint                  # ttfautohint, strongest settings (see hint.py)
            hint.hint_family(built)
