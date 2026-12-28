"""The last hint repairs, written into the finished fonts (2026-12-27, version 3.108).

hintedges.json and hintnudges.json steer ttfautohint; what it still got wrong is repaired here afterwards: single edges moved
by a quarter to a whole pixel at single sizes, added to a glyph's own instructions just before its last IUP[y]. Every
other glyph keeps its bytes. The repairs were computed by the truetype-hinting skill (patch.py, run on the release of 3.107)
and are kept in hintpatches.json, with the sizes that were rejected by eye. The repairs chosen by hand are in handhints.py,
which writes its glyphs itself, so --take does not wipe them.

A repair fits one outline and the heights ttfautohint gave it. If either changes, the glyph is skipped and named: run
patch.py again on the new build and take over its report:

    python sources/companions/hintpatch.py --take DIR       # DIR holds the reports, FACE.json (after the owner approves)
"""
import hashlib
import json
import os
import re
import sys

import freetype
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.ttProgram import Program

from hintedges import face_key, fingerprint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'hintpatches.json')


def points_of(text):
    out = []
    for part in text.split(','):
        a, _, b = part.strip().partition('-')
        out += range(int(a), int(b or a) + 1)
    return out


def heights(face, gid, px):
    face.set_pixel_sizes(0, px)
    face.load_glyph(gid, freetype.FT_LOAD_NO_AUTOHINT | freetype.FT_LOAD_NO_BITMAP)
    return np.array([p[1] for p in face.glyph.outline.points], float) / 64


def words(program):
    return [re.sub(r'\s*/\*.*?\*/', '', x).strip() for x in program.getAssembly()]


def delta_code(moves):
    """moves: {(points, shift): sizes}. Each point is touched, moved, and the untouched ones follow at the IUP."""
    by, touched = {1: [], 2: [], 3: []}, set()
    for (points, shift), sizes in sorted(moves.items()):
        n = int(round(shift * 8))
        code = n + 7 if n > 0 else n + 8
        for px in sorted(sizes):
            for p in points:
                by[(px - 6) // 16 + 1].append(((px - 6) % 16 * 16 + code, p))
                touched.add(p)
    out = ['SVTCA[0]', 'PUSHB[ ]', '1', 'SZPS[ ]', 'PUSHB[ ]', '6', 'SDB[ ]', 'PUSHB[ ]', '3', 'SDS[ ]']
    for n, pairs in by.items():
        for i in range(0, len(pairs), 60):
            part = pairs[i:i + 60]
            flat = [str(v) for pair in part for v in pair] + [str(len(part))]
            out += ['PUSH[ ]'] + flat + [f'DELTAP{n}[ ]']
    return out, touched


def with_moves(old, moves, autohinted):
    """the program with the moves put in before its last IUP[y]; None where that is not possible"""
    code, depth, at = list(old), 0, None
    for i, w in enumerate(code):
        if w.startswith('IF['):
            depth += 1
        elif w.startswith('EIF['):
            depth -= 1
        elif w.startswith('IUP[0]'):
            at = i if depth == 0 else at
    sizes = sorted({px for z in moves.values() for px in z})
    new, touched = delta_code(moves)
    # touching a point that the font left alone would pin it at every size: touch only at the sizes that are moved
    guard = ['PUSHB[ ]', '0'] + [w for px in sizes for w in ('MPPEM[ ]', 'PUSHB[ ]', str(px), 'EQ[ ]', 'OR[ ]')]
    touch = guard + ['IF[ ]', 'PUSH[ ]'] + [str(p) for p in sorted(touched)] + ['MDAP[0]'] * len(touched) + ['EIF[ ]']
    new = new[:4] + touch + new[4:]
    if at is not None:
        return code[:at] + new + code[at:]
    if not code:
        return new + ['IUP[0]']
    if autohinted:                                         # its hinting function ends in IUP[y] unless cvt 5 is zero
        return ['PUSHB[ ]', '5', '0', 'WCVTP[ ]'] + code + new + ['IUP[0]', 'PUSHB[ ]', '5', '100', 'WCVTP[ ]']
    return None


def is_autohinted(font):
    return 'fpgm' in font and any(w.startswith('IUP[0]') for w in words(font['fpgm'].program))


def write_font(path, moves, out):
    """`path` with {glyph: moves} added; returns the glyphs whose program could not take them"""
    font, no = TTFont(path, recalcTimestamp=False), []
    auto = is_autohinted(font)
    stack = font['maxp'].maxStackElements
    for g, m in moves.items():
        G = font['glyf'][g]
        G.expand(font['glyf'])
        code = with_moves(words(G.program) if hasattr(G, 'program') else [], m, auto)
        if code is None:
            no.append(g)
            continue
        G.program = Program()
        G.program.fromAssembly(code)
        size = len(G.program.getBytecode())
        font['maxp'].maxSizeOfInstructions = max(font['maxp'].maxSizeOfInstructions, size)
        stack = max(stack, font['maxp'].maxStackElements, 200)
    font['maxp'].maxStackElements = stack
    font.save(out)
    return no


def height_mark(face, gid, sizes):
    """the heights a repair was made for: if they differ, the repair no longer fits"""
    return hashlib.sha256(b''.join(np.round(heights(face, gid, px) * 64).astype(np.int32).tobytes() for px in sizes)).hexdigest()[:16]


def apply(path):
    """repairs the finished font in place; returns the glyphs whose repair no longer fits"""
    import handhints                                   # its glyphs are written by handhints.apply, which follows
    sys.path.insert(0, os.path.dirname(HERE))
    import hint
    hint._set_interpreter(40)
    kept = json.load(open(DATA, encoding='utf-8')).get(face_key(path), {}).get('repairs', {})
    font, moves, stale = TTFont(path), {}, []
    with open(path, 'rb') as f:
        face = freetype.Face(f)
        for g, r in sorted(kept.items()):
            if g in handhints.table(face_key(path)):
                continue
            sizes = sorted({px for n in r['nudges'] for px in n['sizes']})
            if g not in font['glyf'].glyphs or fingerprint(font, g) != r['outline'] \
                    or height_mark(face, font.getGlyphID(g), sizes) != r['heights']:
                stale.append(g)
            else:
                moves[g] = {(tuple(points_of(n['points'])), n['shift']): set(n['sizes']) for n in r['nudges']}
        del face
    font.close()
    new = path + '.new'
    write_font(path, moves, new)
    os.replace(new, path)
    print(f'{face_key(path)}: {len(moves)} glyphs with hint repairs' + (f'; {len(stale)} SKIPPED, redrawn or hinted otherwise: '
          + ' '.join(stale[:30]) if stale else ''))
    return stale


def take(folder):
    data = {}
    for name in sorted(os.listdir(folder)):
        if name.startswith('Arboryx') and name.endswith('.json'):
            r = json.load(open(os.path.join(folder, name), encoding='utf-8'))
            data[name[:-5]] = dict(rejected=r['rejected'], repairs=r['repairs'])
    write_data(data)
    print({k: len(v['repairs']) for k, v in data.items()})


def write_data(data):
    with open(DATA, 'w', encoding='utf-8', newline='\n') as f:       # one glyph a line
        f.write('{\n' + ',\n'.join(f' {json.dumps(k)}: {{\n  "rejected": {json.dumps(v["rejected"])},\n  "repairs": {{\n'
                + ',\n'.join(f'   {json.dumps(g)}: {json.dumps(e)}' for g, e in sorted(v['repairs'].items())) + '\n  }}'
                for k, v in data.items()) + '\n}\n')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != '--take':
        raise SystemExit(__doc__)
    take(sys.argv[2])
