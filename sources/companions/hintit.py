"""Hint the draft faces with the project's own hinting settings, entirely inside the draft folder.

usage: python sources/companions/hintit.py VDIR [prop|mono ...]      (build.py runs this)

Reads VDIR/ArboryxNew[Mono]-*.ttf, writes VDIR/unhinted, VDIR/hinting (control files) and
VDIR/hinted. Blue zones come from the base Regular of the same family (stripped of its instructions
into VDIR/unhinted). Nothing under fonts/ttf, sources/hinting or build/unhinted is written.
"""
import os
import shutil
import sys
import tempfile

VDIR = os.path.abspath(sys.argv[1])
os.environ['ARBORYX_HINT_DIR'] = os.path.join(VDIR, 'hinting')
sys.dont_write_bytecode = True
from fontTools.ttLib import TTFont  # noqa: E402

from paths import BASE  # noqa: E402
import hint  # noqa: E402
import hintedges  # noqa: E402
import hintmodel  # noqa: E402
import cyrtables  # noqa: E402
import sevens  # noqa: E402
import nines  # noqa: E402

assert os.path.abspath(hint.CONTROL_DIR).startswith(VDIR), 'control files would leave the draft folder'
hintmodel.on()
STYLES = ('Bold', 'Italic', 'BoldItalic')
SMALLCAPS = os.environ.get('ARBORYX_SMALLCAPS', '1') == '1'      # small capitals (proportional faces only), see scfont.py


def add_smallcaps(path, style, mono=False):
    """Give a dehinted face its small capitals before it is hinted: ttfautohint reads the smcp feature
    and hints them as a style of their own (one height for all of them), which it cannot do for a
    feature added afterwards."""
    import scfont
    font = TTFont(path)
    if mono:
        print('small capitals', style, scfont.install_mono(font, style), flush=True)
        font.save(path)
        return
    print('small capitals', style, scfont.install(font, style, path + '.tmp'), flush=True)
    font.save(path)
    os.unlink(path + '.tmp')


def flatten(path, label):
    """Serif humps in the glyphs these faces still take from the traced base fonts (humps.py)."""
    import humps
    font = TTFont(path)
    flat = humps.flatten(font)
    if flat:
        font.save(path)
    print(f'flattened in {label}: {len(flat)} glyphs, {sum(map(len, flat.values()))} humps', flush=True)


def dehint(src, out):
    f = TTFont(src)
    glyf = f['glyf']
    for name in f.getGlyphOrder():
        glyf[name].removeHinting()
    for tag in ('fpgm', 'prep', 'cvt ', 'TTFA', 'hdmx', 'LTSH', 'VDMX', 'gasp'):
        if tag in f:
            del f[tag]
    f.save(out)
    assert not hint.is_hinted(out), out


def kinned(path, base, mono, italic):
    """The IPA and African letters made again from the face's redrawn letters (kin.py), anchors moved with them."""
    import kin
    import letters
    font = TTFont(path)
    names, _, centre, report = kin.apply(font, base, mono, italic)
    import superiors                             # the superior and inferior letters (2026-12-19)
    style = next(s for s in ('BoldItalic', 'Italic', 'Bold') if s in os.path.basename(path))
    code = {'Bold': 'B', 'Italic': 'I', 'BoldItalic': 'BI'}[style]
    centre.update(superiors.apply(font, code, mono)[2])
    import phonetic                              # the full-size epsilon, gamma and glottal stops (2026-12-19)
    import regular
    centre.update(phonetic.apply(font, code, mono, regular.assemble)[2])
    import redrawn                               # ezh, hooked v, ... and the Mono's joined letters (2026-12-27)
    centre.update(redrawn.early(font, style, mono, regular.assemble)[2])
    import hooks                                 # hooks, tails, ogoneks on the redrawn letters (2026-12-26)
    centre.update(hooks.moved(font, ('ArboryxMono-' if mono else 'Arboryx-') + style)[1])
    letters.move_anchors(font, centre)
    font.save(path)
    font.close()
    print(f'remade from the new letters in {os.path.basename(path)}: {len(names)};',
          ' '.join(f'{c}: {why}' for c, why in report.items() if why != 'remade') or 'none skipped', flush=True)


def redraw(path, label):
    """Clean points for every outline of the unhinted face, shapes kept (fit.py). The letters drawn from the sources
    (the build's status file) keep their curves as drawn."""
    import json
    import fit
    style = next(s for s in ('BoldItalic', 'Italic', 'Bold') if s in os.path.basename(path))
    tag = style + ('-Mono' if 'Mono' in os.path.basename(path) else '')
    with open(os.path.join(VDIR, f'status-{tag}.json'), encoding='utf8') as f:
        drawn = [n for n, how in json.load(f).items() if how == 'redrawn']
    font = TTFont(path)
    if tag in ('BoldItalic', 'BoldItalic-Mono'):         # made from the agreed s and c: their curves, not straightened ones
        drawn += [font.getBestCmap()[ord(c)] for c in 'şгçɔ']
    if tag in ('Bold', 'Bold-Mono'):                     # made from the agreed c
        drawn += [font.getBestCmap()[ord(c)] for c in 'çɔ']
    import agreed
    face = ('ArboryxMono-' if 'Mono' in tag else 'Arboryx-') + style
    drawn += agreed.glyphs(font, face)                   # and the letters agreed on 2026-12-26, in every accented form
    import copies
    import letters
    shifts = {}
    import geometry
    import redrawn
    drawn += redrawn.glyphs(font, 'Mono' in face)
    fit.redraw(font, label, drawn=drawn)
    if tag in ('BoldItalic', 'BoldItalic-Mono'):         # the agreed letters exactly as pinned (bi_set.py)
        import bi_set
        print(f'agreed Bold Italic letters put in {bi_set.settle(font, tag != 'BoldItalic')} glyphs', flush=True)
    import symbols
    print(f'symbols cleaned in {face}: {len(symbols.apply(font, face))}; agreed drawings: {len(agreed.settle(font, face))}', flush=True)
    signs = geometry.apply(font, style, 'Mono' in face) + redrawn.late(font, style, 'Mono' in face) + copies.late(font, style, 'Mono' in face, shifts=shifts)
    letters.move_anchors(font, shifts)
    print(f'signs drawn anew in {face}: {len(signs)}', flush=True)
    import clearance
    import twins
    print(f'accented letters given their plain letter in {face}: {len(twins.lower(font, 'Mono' in face))}', flush=True)
    print(f'marks moved clear of their letters in {face}: {len(clearance.apply(font))}', flush=True)
    font.save(path)
    font.close()


def check_widths(font, face):
    """The usual stroke widths of the Greek letters and the small capitals must stay those of 3.108 (hintwidths.json); other ones
    move the hinting of hundreds of letters. hintmodel.py keeps them: ttfautohint reads them from Ο, ο and the small capital ο."""
    import json
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hintwidths.json'), encoding='utf8') as f:
        wrong = {i: (v, font['cvt '].values[int(i)]) for i, v in json.load(f)[face].items() if font['cvt '].values[int(i)] != v}
    if wrong:
        raise SystemExit(f'{face}: stroke widths for hinting have changed (hintmodel.py): {wrong}')


def run(family):
    un, done = os.path.join(VDIR, 'unhinted'), os.path.join(VDIR, 'hinted')
    os.makedirs(un, exist_ok=True)
    os.makedirs(done, exist_ok=True)
    os.makedirs(hint.CONTROL_DIR, exist_ok=True)
    mono = family == 'mono'
    live = 'ArboryxMono' if mono else 'Arboryx'
    reference = os.path.join(un, f'{live}-Regular.ttf')
    dehint(os.path.join(BASE, f'{live}-Regular.ttf'), reference)
    if SMALLCAPS:
        # the Regular draft (Latin, Cyrillic, small capitals; base outlines of the zone letters) that regular.py,
        # which runs first, left in VDIR
        shutil.copyfile(os.path.join(VDIR, f'reference-{live}-Regular.ttf'), reference)
    for style in STYLES:
        base = f'ArboryxNew{"Mono" if mono else ""}-{style}.ttf'
        src = os.path.join(un, base)
        dehint(os.path.join(VDIR, base), src)
        sevens.patch(src, base[:-4].replace('ArboryxNew', 'Arboryx'))      # the agreed 7 (sevens.py)
        nines.patch(src, base[:-4].replace('ArboryxNew', 'Arboryx'))       # the redrawn 9 (nines.py)
        kinned(src, os.path.join(BASE, f'{live}-{style}.ttf'), mono, 'Italic' in style)   # IPA, African (kin.py)
        flatten(src, base)                         # before the small capitals, which are made from the capitals
        if SMALLCAPS:
            import copies
            font = TTFont(src)
            import letters
            shifts = {}
            copies.early(font, style, mono, shifts)     # capitals made from the present letters, before their small capitals
            letters.move_anchors(font, shifts)
            font.save(src)
            font.close()
            add_smallcaps(src, style, mono)
            flatten(src, base)
        import dq
        dq.patch(src)                              # the approved double-struck Q
        if SMALLCAPS:
            import smallr
            font = TTFont(src)
            smallr.apply(font)                     # IPA small capital R and B from the small capitals
            font.save(src)
            font.close()
        redraw(src, base)
        hint.make_controls(src, reference, hintedges.lines(src), hintedges.finish(src))
        tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
        hint.autohint(src, tmp, reference=reference, control_file=hint.control_path(src))
        t = TTFont(tmp)
        check_widths(t, f'{live}-{style}')
        cyrtables.layout(t)      # after hinting: ttfautohint assigns styles by GSUB coverage, and a cyrl
        t['head'].flags |= 1 << 3                       # script there moves a few Latin glyphs' hints
        if SMALLCAPS:
            import scfont
            print('small capitals, finished', style, scfont.finish(t, style, mono), flush=True)
        t.save(os.path.join(done, base))
        t.close()
        os.unlink(tmp)
        print('hinted', base, flush=True)
    for style in ('Regular',):
        if SMALLCAPS:
            continue                                   # regular.py ran first and has written this Regular
        shutil.copyfile(os.path.join(BASE, f'{live}-{style}.ttf'),
                        os.path.join(done, f'{live}-{style}.ttf'))


if __name__ == '__main__':
    for fam in (sys.argv[2:] or ['prop', 'mono']):
        run(fam)
