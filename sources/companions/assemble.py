"""Put the redrawn glyphs into copies of the pinned base fonts (never writing fonts/ttf).

usage: python sources/companions/assemble.py OUTDIR [prop|mono ...]      (build.py runs this)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from fontTools.ttLib import TTFont  # noqa: E402

from paths import BASE  # noqa: E402
import compose as C  # noqa: E402
import kit  # noqa: E402
import cyrtables  # noqa: E402
import marks as M  # noqa: E402
from lc import LC  # noqa: E402
from mono import CELL, Mono, inside  # noqa: E402
from kern import kern_one  # noqa: E402
import greek  # noqa: E402
import widths  # noqa: E402
from num import NUM, figure  # noqa: E402
from punct import PUNCT  # noqa: E402
from uc import UC  # noqa: E402

STYLES = {'Bold': 'B', 'Italic': 'I', 'BoldItalic': 'BI'}
import bi_set  # noqa: E402
import cyrillic  # noqa: E402
import latin  # noqa: E402
bi_set.install(LC, UC, latin.LATIN, cyrillic.CYR, cyrillic.LOCL)      # the Bold Italic's agreed letters (2026-12-26)
import bi_soft  # noqa: E402
bi_soft.install(LC, latin.LATIN)                                       # s j y f of the Bold and the Italic
DRAWN = {**LC, **UC, **NUM, **PUNCT}
from latin import LATIN, LIGATURES  # noqa: E402
DRAWN.update(LATIN)
from space import spaced  # noqa: E402
HAND, DRAWN = DRAWN, spaced(DRAWN)


def respace(p, name, fn):
    """A ligature takes the sidebearing changes of its first and last letters."""
    shape, lsb, ref, rsb = fn(p)
    parts = name.split('_')
    first = HAND[parts[0]](p), DRAWN[parts[0]](p)
    last = {'i': 'i', 'l': 'l', 'f': 'f'}[parts[-1]]
    tail = HAND[last](p), DRAWN[last](p)
    return shape, lsb + first[1][1] - first[0][1], ref, rsb + tail[1][3] - tail[0][3]


def offset(p, base):
    """Italic capitals shear about their own middle."""
    return -14 if p.italic and base.isupper() else 0


def draw_glyph(p, ch):
    shape, lsb, ref, rsb = DRAWN[ch](p)
    cs = kit.finish(p, shape, lsb + offset(p, ch))
    return kit.ttglyph(cs), int(round(ref + lsb + rsb)), cs


def put(font, name, g, adv):
    font['glyf'][name] = g
    g.recalcBounds(font['glyf'])
    font['hmtx'][name] = (adv, getattr(g, 'xMin', 0))


DOTLESS = {'iogonek.dotless': ('ı', [0x328]), 'uni1ECB.dotless': ('ı', [0x323]),
           'uni1E2D.dotless': ('ı', [0x330])}


def build(style, outdir, mono=False, chars=None):
    p = kit.P(STYLES[style], mono=mono)
    family = 'ArboryxMono' if mono else 'Arboryx'
    f = TTFont(os.path.join(BASE, f'{family}-{style}.ttf'))
    cmap = f.getBestCmap()
    fitter = Mono(HAND) if mono else None
    drawn = fitter.registry() if mono else DRAWN
    order = set(f.getGlyphOrder())
    status, bases = {}, {}

    def place(name, shape, lsb, ref, rsb, base, kind):
        off = lsb + offset(p, base)
        adv = int(round(ref + lsb + rsb))
        if mono:
            adv = CELL
            if kind == 'composed':
                shape, off = inside(shape, off)
        put(f, name, kit.ttglyph(kit.finish(p, shape, off)), adv)
        status[name] = kind
        return off

    for ch in (chars or drawn):
        name = cmap.get(ord(ch))
        if not name:
            continue
        shape, lsb, ref, rsb = drawn[ch](p)
        off = lsb + offset(p, ch)
        a = C.anchors(p, ch, shape, ref)
        put(f, name, kit.ttglyph(kit.finish(p, shape, off)), CELL if mono else int(round(ref + lsb + rsb)))
        status[name] = 'redrawn'
        bases[name] = (a, off)
    if not chars:
        if not mono:
            for name, fn in LIGATURES.items():
                if name in order:
                    shape, lsb, ref, rsb = respace(p, name, fn)
                    place(name, shape, lsb, ref, rsb, 'f', 'redrawn')
        if 'zero.slash' in order:
            shape, lsb, ref, rsb = figure(p, '0', slash=True)
            place('zero.slash', shape, lsb, ref, rsb, '0', 'redrawn')
        for name, parts in DOTLESS.items():
            if name in order:
                shape, lsb, ref, rsb, a = C.compose(p, None, drawn, parts)
                bases[name] = (a, place(name, shape, lsb, ref, rsb, 'i', 'composed'))
        for cp, name in cmap.items():
            if chr(cp) in drawn or not C.composable(cp, drawn):
                continue
            shape, lsb, ref, rsb, a = C.compose(p, cp, drawn)
            if cp == 0x123:
                base = 'g'
            elif cp in C.APOSTROPHE:
                base = C.APOSTROPHE[cp]
            elif cp in C.SPACING:
                base = 'x'
            else:
                base = C.decompose(cp)[0]
            off = place(name, shape, lsb, ref, rsb, base, 'composed')
            if a:
                bases[name] = (a, off)
        heights = {}
        for cp in M.MARKS:
            name = cmap.get(cp)
            if not name:
                continue
            kind, shape, h = C.combining(p, cp)
            cs = shape.contours()
            if p.italic:
                cs = [kit.shear(c) for c in cs]
            put(f, name, kit.ttglyph([kit.add_extrema(kit.smooth_joins(c)) for c in cs]), 0)
            status[name] = 'redrawn'
            if kind in M.ABOVE:
                heights[name] = h
        cyrillic, made, added = cyrtables.add_companion(f, p, mono, HAND, drawn, offset)
        cyrtables.copied_anchors(f, made, cyrillic, bases)
        bases.update(cyrillic)
        status.update(dict.fromkeys(added, 'cyrillic'))
        live = TTFont(os.path.join(BASE, f'{family}-{style}.ttf'))
        C.set_anchors(p, f, bases, heights, live)
        import twins                                 # Greek capitals that are Latin letters (2026-12-27)
        for name in twins.redraw(f)[0]:
            status[name] = 'redrawn'
        for name in greek.redraw(f, mono, p)[0]:
            status[name] = 'composed'
        if not mono:
            for name in widths.redraw(f, p)[0]:
                status[name] = 'refitted'
            f['OS/2'].recalcAvgCharWidth(f)
    if mono:
        assert all(f['hmtx'][n][0] in (0, CELL) for n in f.getGlyphOrder() if n != '.notdef'), 'cell width'
    for r in f['name'].names:
        if r.nameID in (1, 3, 4, 6, 16):
            s = r.toUnicode().replace('ArboryxNew', 'Arboryx').replace('Arboryx', 'ArboryxNew')
            r.string = s
    os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, f'ArboryxNew{"Mono" if mono else ""}-{style}.ttf')
    f.save(out)
    return out, status


if __name__ == '__main__':
    families = sys.argv[2:] or ['prop', 'mono']
    for fam in families:
        for st in STYLES:
            mono = fam == 'mono'
            out, status = build(st, sys.argv[1], mono)
            if not mono:
                print(kern_one(out, st))
                print(cyrtables.kern_file(out, st))
            tag = st + ('-Mono' if mono else '')
            json.dump(status, open(os.path.join(sys.argv[1], f'status-{tag}.json'), 'w'), indent=0, sort_keys=True)
            counts = {k: list(status.values()).count(k) for k in sorted(set(status.values()))}
            print(out, counts)
