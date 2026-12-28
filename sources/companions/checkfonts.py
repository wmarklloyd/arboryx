"""Check the finished Arboryx fonts without building them.

usage: python sources/companions/checkfonts.py [FOLDER]

FOLDER holds the eight released faces (default fonts/ttf). Runs the release checks of build.outline_checks
(humps, the 7 and 9 forms, the agreed letters, Bold Italic set, spacing, touching pairs, hint repairs), then:

- every spacing glyph of Arboryx Mono advances 573 and every combining mark (Unicode Mn or Me) advances 0;
- the version (name ID 5) and head.fontRevision are the same in all eight faces;
- dist/Arboryx-fonts.zip holds exactly the eight faces of FOLDER, byte for byte.

Exit status 0 when everything passes, 1 otherwise. Nothing is written.
"""
import hashlib
import os
import sys
import unicodedata
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(os.path.dirname(HERE))
ZIP = os.path.join(ROOT, 'dist', 'Arboryx-fonts.zip')
MONO_ADVANCE = 573
FAMILIES = ('Arboryx', 'ArboryxMono')
STYLES = ('Regular', 'Bold', 'Italic', 'BoldItalic')

from fontTools.ttLib import TTFont  # noqa: E402


def names(folder):
    return [f'{family}-{style}.ttf' for family in FAMILIES for style in STYLES]


def mono_advances(path):
    """Spacing glyphs that do not advance 573, and marks that do not advance 0."""
    font = TTFont(path)
    cmap, hmtx = font.getBestCmap(), font['hmtx']
    bad = []
    for cp, glyph in sorted(cmap.items()):
        expect = 0 if unicodedata.category(chr(cp)) in ('Mn', 'Me') else MONO_ADVANCE
        if hmtx[glyph][0] != expect:
            bad.append(f'U+{cp:04X} {glyph} {hmtx[glyph][0]} (want {expect})')
    return bad


def versions(folder, files):
    found = {}
    for name in files:
        font = TTFont(os.path.join(folder, name))
        found[name] = (font['name'].getDebugName(5), round(font['head'].fontRevision, 3))
    return found


def zip_members(folder, files):
    """Problems between dist/Arboryx-fonts.zip and the folder."""
    if not os.path.exists(ZIP):
        return [f'{ZIP} is missing']
    problems = []
    with zipfile.ZipFile(ZIP) as archive:
        inside = {}
        for info in archive.infolist():
            if info.filename.lower().endswith('.ttf'):
                inside[os.path.basename(info.filename)] = archive.read(info)
    for name in sorted(set(inside) - set(files)):
        problems.append(f'zip holds {name}, which is not a face of {folder}')
    for name in files:
        if name not in inside:
            problems.append(f'zip lacks {name}')
            continue
        with open(os.path.join(folder, name), 'rb') as f:
            same = hashlib.sha256(f.read()).digest() == hashlib.sha256(inside[name]).digest()
        if not same:
            problems.append(f'zip copy of {name} differs from {folder}')
    return problems


def main(argv):
    folder = os.path.abspath(argv[0] if argv else os.path.join(ROOT, 'fonts', 'ttf'))
    files = names(folder)
    missing = [f for f in files if not os.path.exists(os.path.join(folder, f))]
    if missing:
        print('FAIL: missing in ' + folder + ': ' + ' '.join(missing))
        return 1
    failures = []

    import build  # the release checks of the build (outline_checks imports the modules it needs)
    count = build.outline_checks(folder)
    if count:
        failures.append(f'{count} outline check failures (see the lines above)')

    for name in files:
        if name.startswith('ArboryxMono'):
            bad = mono_advances(os.path.join(folder, name))
            if bad:
                failures.append(f'{name}: {len(bad)} advances wrong, e.g. ' + '; '.join(bad[:5]))
            else:
                print(f'{name}: spacing glyphs advance {MONO_ADVANCE}, marks 0')

    found = versions(folder, files)
    if len({v for v in found.values()}) != 1:
        failures.append('versions differ: ' + ', '.join(f'{k} {v[0]}/{v[1]}' for k, v in found.items()))
    else:
        name5, revision = next(iter(found.values()))
        print(f'version: {name5} (head.fontRevision {revision}) in all eight faces')

    zipped = zip_members(folder, files)
    if zipped:
        failures += zipped
    else:
        print(f'zip: dist/Arboryx-fonts.zip holds the eight faces of {folder}, byte for byte')

    for line in failures:
        print('FAIL: ' + line)
    if failures:
        print(f'{len(failures)} check(s) failed')
        return 1
    print('all font checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
