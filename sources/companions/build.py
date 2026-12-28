"""Build the released Bold, Italic and Bold Italic of Arboryx and Arboryx Mono.

usage: python sources/companions/build.py [--install]

Draws, kerns, hints and names the six companion fonts into build/companions/ttf/, with the two
Regulars beside them (the base Regulars with the glyphs redrawn by regular.py), then compares
all eight with the fonts in fonts/ttf. Nothing outside
build/companions/ is written unless --install is given. Every face must pass the outline checks (humps.py:
no serif humps on flat edges) or nothing is installed. --install copies only the fonts that differ
into fonts/ttf, after saving the replaced files in build/companions/replaced/. Install
only a build the owner has reviewed and approved.

ARBORYX_COMPANION_DIR changes the output folder.
ARBORYX_SMALLCAPS=0 builds the proportional faces without small capitals (the default has them, since
2026-12-06: see docs/SMALL_CAPS_PLAN.md).
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fontTools.ttLib import TTFont  # noqa: E402

import polish  # noqa: E402
import capital_w  # noqa: E402
import rhythm  # noqa: E402
import bi_set  # noqa: E402
import agreed  # noqa: E402
import capkern  # noqa: E402
import hintpatch  # noqa: E402
import handhints  # noqa: E402
import cellfit  # noqa: E402
import pairgap  # noqa: E402
import twins  # noqa: E402
from paths import BASE, ROOT  # noqa: E402

OUT = os.path.abspath(os.environ.get('ARBORYX_COMPANION_DIR') or os.path.join(ROOT, 'build', 'companions'))
LIVE = os.path.join(ROOT, 'fonts', 'ttf')
FAMILIES = ('Arboryx', 'ArboryxMono')
STYLES = ('Bold', 'Italic', 'BoldItalic')


def check_base():
    for line in open(os.path.join(BASE, 'SHA256SUMS'), encoding='utf-8').read().splitlines():
        digest, name = line.split()
        data = open(os.path.join(BASE, name.lstrip('*')), 'rb').read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f'base font changed: {name}')


def step(script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0')
    subprocess.run([sys.executable, os.path.join(HERE, script), *args], check=True, env=env)


def wrong_bearings(font):
    """Glyphs with contours whose left sidebearing in hmtx is not their xMin."""
    glyf, hmtx = font['glyf'], font['hmtx']
    return [n for n in font.getGlyphOrder() if glyf[n].numberOfContours and hmtx[n][1] != glyf[n].xMin]


def set_bearings(path):
    """lsb = xMin for every glyph with contours, and hhea's bearing extremes with it; glyf is left byte for byte (it is
    read from a second copy of the font and never compiled)."""
    with TTFont(path) as read:
        glyf = read['glyf']
        boxes = {n: (glyf[n].xMin, glyf[n].xMax) for n in read.getGlyphOrder() if glyf[n].numberOfContours}
    font = TTFont(path, recalcTimestamp=False, recalcBBoxes=False)
    hmtx, hhea = font['hmtx'], font['hhea']
    off = [n for n, (x0, _) in boxes.items() if hmtx[n][1] != x0]
    if off:
        for n in off:
            hmtx[n] = (hmtx[n][0], boxes[n][0])
        hhea.minLeftSideBearing = min(x0 for x0, _ in boxes.values())
        hhea.minRightSideBearing = min(hmtx[n][0] - x1 for n, (_, x1) in boxes.items())
        hhea.xMaxExtent = max(x1 for _, x1 in boxes.values())
        font.save(path + '.tmp')
    font.close()
    if off:
        os.replace(path + '.tmp', path)
    return off


def package():
    """Give the hinted drafts their family names and gather the eight faces."""
    ttf = os.path.join(OUT, 'ttf')
    os.makedirs(ttf, exist_ok=True)
    for family in FAMILIES:
        for style in STYLES:
            draft = f'ArboryxNew{"Mono" if family == "ArboryxMono" else ""}-{style}.ttf'
            font = TTFont(os.path.join(OUT, 'hinted', draft), recalcTimestamp=False)
            for record in font['name'].names:
                text = record.toUnicode()
                if 'ArboryxNew' in text:
                    record.string = text.replace('ArboryxNew', 'Arboryx')
            print(family, style, polish.polish(font, summary=True))
            if family == 'Arboryx':
                capital_w.apply(font)
                if style == 'BoldItalic':
                    bi_set.finish(font)
            font.save(os.path.join(ttf, f'{family}-{style}.ttf'))
        font = TTFont(os.path.join(OUT, 'hinted', f'{family}-Regular.ttf'), recalcTimestamp=False)
        print(family, 'Regular', polish.polish(font, summary=True))
        if family == 'Arboryx':
            capital_w.apply(font)
        font.save(os.path.join(ttf, f'{family}-Regular.ttf'))
    for style in ('Regular',) + STYLES:          # the spacing of the Latin letters, as agreed 2026-12-11
        rhythm.apply(os.path.join(ttf, f'Arboryx-{style}.ttf'), f'Arboryx-{style}')
        capkern.apply(os.path.join(ttf, f'Arboryx-{style}.ttf'), f'Arboryx-{style}')   # the drawn capitals
        twins.space(os.path.join(ttf, f'Arboryx-{style}.ttf'))
    jobs = [subprocess.Popen([sys.executable, os.path.join(HERE, 'morekern.py'), os.path.join(ttf, f'Arboryx-{style}.ttf'),
                              f'Arboryx-{style}']) for style in ('Regular',) + STYLES]
    if any([job.wait() for job in jobs]):        # kerning of the other letter groups, then no pair may touch (pairgap.py)
        raise SystemExit('morekern.py failed')
    for family in FAMILIES:                      # last: the hint repairs of the finished fonts (hintpatch.py)
        for style in ('Regular',) + STYLES:
            hintpatch.apply(os.path.join(ttf, f'{family}-{style}.ttf'))
            handhints.apply(os.path.join(ttf, f'{family}-{style}.ttf'))   # the repairs chosen by hand
            if family == 'ArboryxMono':
                cellfit.apply(os.path.join(ttf, f'{family}-{style}.ttf'))     # f and g closer; sideways only, hinting untouched
            set_bearings(os.path.join(ttf, f'{family}-{style}.ttf'))      # hmtx only: lsb = xMin
    return ttf


def outline_checks(ttf):
    """Release gate: no serif humps on flat edges in any face (humps.py; they came from the traced Regulars'
    smooth-union brackets, 2026-12-11), every left side bearing equal to the glyph's xMin, the agreed 7 and the redrawn 9 in every face (sevens.py, nines.py), the agreed Bold Italic letters (bi_set.py) and the agreed
    letter spacing in the proportional faces (rhythm.py), no pair of characters that touches (pairgap.py), no mark that touches its letter (clearance.py), and no glyph with more strokes broken by hinting
    than recorded (hintedges.py). Returns the number of failures."""
    import humps
    import sevens
    import nines
    import hintedges
    bad = 0
    for family in FAMILIES:
        for style in ('Regular',) + STYLES:
            name = f'{family}-{style}.ttf'
            found = humps.check(TTFont(os.path.join(ttf, name)))
            bad += len(found)
            print(f'{name}: ' + (f'{len(found)} glyphs with humps on flat edges: ' + ' '.join(sorted(found)[:30])
                                 if found else 'no humps on flat edges'))
            off = wrong_bearings(TTFont(os.path.join(ttf, name)))
            bad += len(off)
            if off:
                print(f'{name}: {len(off)} glyphs whose left side bearing is not their xMin: ' + ' '.join(off[:20]))
            import clearance
            import twins
            off = twins.check(TTFont(os.path.join(ttf, name)))
            bad += len(off)
            if off:
                print(f'{name}: {len(off)} accented letters differ from their plain letter (twins.py): ' + ' '.join(off[:20]))
            off = clearance.check(TTFont(os.path.join(ttf, name)))
            bad += len(off)
            if off:
                print(f'{name}: {len(off)} letters with a mark too close (clearance.py): ' + '; '.join(off[:12]))
            off = sevens.check(TTFont(os.path.join(ttf, name)), f'{family}-{style}')
            if off is None or off > sevens.TOLERANCE:
                bad += 1
                print(f'{name}: the 7 forms are not the pinned drawing (sevens.py; off by {off})')
            off = nines.check(TTFont(os.path.join(ttf, name)), f'{family}-{style}')
            if off is None or off > nines.TOLERANCE:
                bad += 1
                print(f'{name}: the 9 forms are not the pinned drawing (nines.py; off by {off})')
            off = handhints.check(os.path.join(ttf, name))
            bad += len(off)
            if off:
                print(f'{name}: {len(off)} hand hint repairs missing (handhints.py): ' + '; '.join(off[:12]))
            drawn = TTFont(os.path.join(ttf, name))
            if family == 'ArboryxMono':
                drawn = cellfit.undone(os.path.join(ttf, name))               # the pins hold the f and g as drawn
                off = cellfit.check(os.path.join(ttf, name))
                bad += len(off)
                if off:
                    print(f'{name}: ' + '; '.join(off))
            off = agreed.check(drawn, f'{family}-{style}')
            bad += len(off)
            print('\n'.join(off) or f'{name}: the letters and symbols of 2026-12-26 are as agreed (agreed.py)')
            if style == 'BoldItalic':
                off = bi_set.check(drawn, family != 'Arboryx')
                bad += len(off)
                print('\n'.join(off) or f'{name}: the agreed letters are as pinned (bi_set.py)')
            if family == 'Arboryx':
                loose = rhythm.check(os.path.join(ttf, name), f'{family}-{style}')
                bad += len(loose)
                print(f'{name}: ' + (f'{len(loose)} letters or pairs not spaced as pinned (rhythm.py): '
                                     + ' '.join(loose[:20]) if loose else 'letter spacing as pinned'))
    paths = [os.path.join(ttf, f'Arboryx-{style}.ttf') for style in ('Regular',) + STYLES]
    with Pool(len(paths)) as pool:
        for path, near in zip(paths, pool.map(pairgap.check, paths, chunksize=1)):
            bad += len(near)
            print(f'{os.path.basename(path)}: ' + (f'{len(near)} pairs too close (pairgap.py): ' + ' '.join(near[:20])
                                                   if near else 'no touching pairs'))
    known = hintedges.load()['faults']            # strokes and gaps that hinting breaks at 9-36 px (hintedges.py)
    faces = [os.path.join(ttf, f'{family}-{style}.ttf') for family in FAMILIES for style in ('Regular',) + STYLES]
    for key, now in hintedges.all_faults(faces).items():
        worse = {g: n for g, n in now.items() if n > known.get(key, {}).get(g, 0)}
        bad += len(worse)
        print(f'{key}.ttf: ' + (f'{len(worse)} glyphs with more broken strokes than recorded (hintedges.py): '
                                + ' '.join(sorted(worse)[:30]) if worse else 'no new broken strokes'))
    return bad


def differences(a, b):
    """Tables that differ between two fonts, leaving aside the build time and its checksum."""
    fa, fb = TTFont(a), TTFont(b)
    out = sorted(set(fa.reader.keys()) ^ set(fb.reader.keys()))
    for tag in sorted(set(fa.reader.keys()) & set(fb.reader.keys())):
        if tag == 'head':
            ha, hb = fa['head'], fb['head']
            keys = [k for k in vars(ha) if k not in ('modified', 'checkSumAdjustment', 'tableTag')]
            if any(getattr(ha, k) != getattr(hb, k) for k in keys):
                out.append(tag)
        elif fa.reader[tag] != fb.reader[tag]:
            out.append(tag)
    return out


def compare(ttf):
    changed = []
    for family in FAMILIES:
        for style in ('Regular',) + STYLES:
            name = f'{family}-{style}.ttf'
            diff = differences(os.path.join(ttf, name), os.path.join(LIVE, name))
            print(f'{name}: ' + ('differs from fonts/ttf in ' + ' '.join(diff) if diff else 'same as fonts/ttf'))
            if diff:
                changed.append(name)
    return changed


def install(ttf, changed):
    if not changed:
        print('fonts/ttf already holds this build; nothing written')
        return
    keep = os.path.join(OUT, 'replaced', time.strftime('%Y%m%d-%H%M%S'))
    os.makedirs(keep)
    for name in changed:
        shutil.copy2(os.path.join(LIVE, name), os.path.join(keep, name))
        shutil.copyfile(os.path.join(ttf, name), os.path.join(LIVE, name))
        print('installed', name)
    print('replaced fonts saved in', keep)


def main(argv):
    unknown = [a for a in argv if a != '--install']
    if unknown:
        print(__doc__)
        return 0 if unknown[0] in ('-h', '--help') else 2
    check_base()
    for part in ('unhinted', 'hinting', 'hinted', 'ttf', 'regular'):
        shutil.rmtree(os.path.join(OUT, part), ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    step('assemble.py', OUT)
    if os.environ.get('ARBORYX_SMALLCAPS', '1') == '1':
        step('regular.py', OUT)         # first: its draft is the reference the other faces are hinted against
        step('hintit.py', OUT)
    else:
        step('hintit.py', OUT)
        step('regular.py', OUT)
    ttf = package()
    bad = outline_checks(ttf)
    changed = compare(ttf)
    if '--install' in argv:
        if bad:
            print('not installed: the outline checks above failed')
            return 1
        install(ttf, changed)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
