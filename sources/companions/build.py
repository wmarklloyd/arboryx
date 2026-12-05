"""Build the released Bold, Italic and Bold Italic of Jaspara and Jaspara Mono.

usage: python sources/companions/build.py [--install]

Draws, kerns, hints and names the six companion fonts into build/companions/ttf/, with the two
Regulars beside them (the base Regulars; the proportional one with its narrower slashed-zero bar,
see regular.py), then compares all eight with the fonts in fonts/ttf. Nothing outside
build/companions/ is written unless --install is given. --install copies only the fonts that differ
into fonts/ttf, after saving the replaced files in build/companions/replaced/. Install
only a build the owner has reviewed and approved.

JASPARA_COMPANION_DIR changes the output folder.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fontTools.ttLib import TTFont  # noqa: E402

from paths import BASE, ROOT  # noqa: E402

OUT = os.path.abspath(os.environ.get('JASPARA_COMPANION_DIR') or os.path.join(ROOT, 'build', 'companions'))
LIVE = os.path.join(ROOT, 'fonts', 'ttf')
FAMILIES = ('Jaspara', 'JasparaMono')
STYLES = ('Bold', 'Italic', 'BoldItalic')
OLD_ADDRESS = 'github.com/wmarklloyd/monoserif'
ADDRESS = 'github.com/wmarklloyd/jaspara'


def check_base():
    for line in open(os.path.join(BASE, 'SHA256SUMS'), encoding='utf-8').read().splitlines():
        digest, name = line.split()
        data = open(os.path.join(BASE, name.lstrip('*')), 'rb').read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f'base font changed: {name}')


def step(script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONIOENCODING='utf-8', PYTHONHASHSEED='0')
    subprocess.run([sys.executable, os.path.join(HERE, script), *args], check=True, env=env)


def set_address(font):
    """The pinned base fonts carry the project's earlier address; write the current one."""
    for record in font['name'].names:
        text = record.toUnicode()
        if OLD_ADDRESS in text:
            record.string = text.replace(OLD_ADDRESS, ADDRESS)


def package():
    """Give the hinted drafts their family names and every face the project address."""
    ttf = os.path.join(OUT, 'ttf')
    os.makedirs(ttf, exist_ok=True)
    for family in FAMILIES:
        for style in STYLES:
            draft = f'JasparaNew{"Mono" if family == "JasparaMono" else ""}-{style}.ttf'
            font = TTFont(os.path.join(OUT, 'hinted', draft), recalcTimestamp=False)
            for record in font['name'].names:
                text = record.toUnicode()
                if 'JasparaNew' in text:
                    record.string = text.replace('JasparaNew', 'Jaspara')
            set_address(font)
            font.save(os.path.join(ttf, f'{family}-{style}.ttf'))
        font = TTFont(os.path.join(OUT, 'hinted', f'{family}-Regular.ttf'), recalcTimestamp=False, recalcBBoxes=False)
        set_address(font)
        font.save(os.path.join(ttf, f'{family}-Regular.ttf'))
    return ttf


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
    step('hintit.py', OUT)
    step('regular.py', OUT)
    ttf = package()
    changed = compare(ttf)
    if '--install' in argv:
        install(ttf, changed)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
