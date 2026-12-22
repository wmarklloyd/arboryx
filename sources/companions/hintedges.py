"""Edges ttfautohint misses, and the release check for broken strokes (2026-12-22).

ttfautohint does not see the tops and bottoms of small or tightly curved parts, so it moves one side of a stroke
and leaves the other: the rings of the Mono percent sign opened, the middle of the g filled up at 9-11 px.
hintedges.json pins, per face and glyph, control lines that say which way such an edge runs (`l`, `r`) or release
an edge it should not have used (`n`). They were chosen by eye from before/after pictures (docs: CLAUDE.md, "Hinting
of small parts"); an automatic search that only counted broken strokes filled glyphs with black blobs, so do not
replace them by one. hint.make_controls puts them before the accent corrections, which are measured afterwards.

The lines address points by index, so each glyph carries a fingerprint of its outline: when the drawing changes
the build stops, and the lines must be chosen again (or the glyph taken out of hintedges.json).

hintnudges.json holds the second kind of repair: at one size, an edge moved by a quarter to a whole pixel (`touch`
lines) where a stroke was still broken. Each was accepted only when the fault went, the character came closer to its
drawing, and letters kept their exact height, crispness and accent distance; then reviewed by eye. `marks` lists the
sizes at which the nudges also place the accent, so that the automatic accent correction leaves those sizes alone.
When a drawing changes, its nudges are skipped with a message, and the check below decides.

check(): for every glyph, the sizes from 9 to 36 px at which a stroke of at least 0.45 px is thinner than 0.2 px, or a
gap of at least 0.9 px narrower than 0.25 px, in two or more columns. No glyph may have more than the number recorded.

    python sources/companions/hintedges.py --record DIR     # after the owner approves a build: DIR holds its ttf
    python sources/companions/hintedges.py FONT...          # report
"""
import hashlib
import json
import os
import sys

import numpy as np
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'hintedges.json')
NUDGES = os.path.join(HERE, 'hintnudges.json')
PPEMS = range(9, 37)
STEPS = 6


def face_key(path):
    """ArboryxNewMono-Bold.ttf and ArboryxMono-Bold.ttf -> ArboryxMono-Bold"""
    return os.path.splitext(os.path.basename(path))[0].replace('ArboryxNew', 'Arboryx')


def load():
    return json.load(open(DATA, encoding='utf-8'))


def fingerprint(font, name):
    coords, ends, flags = font['glyf'][name].getCoordinates(font['glyf'])
    text = repr(([tuple(p) for p in coords], list(ends), [f & 1 for f in flags]))
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def lines(src):
    """The pinned control lines for the unhinted font `src`; stops when an outline is not the one they were made for."""
    font = TTFont(src)
    out = []
    for name, entry in sorted(load()['edges'].get(face_key(src), {}).items()):
        if name not in font['glyf'].glyphs or fingerprint(font, name) != entry['outline']:
            raise SystemExit(f'{face_key(src)}: the outline of {name} changed; choose its hint edges again (hintedges.py)')
        out += entry['lines']
    return out


def finish(src):
    """A function for hint.make_controls: takes its accent corrections, returns them with this face's nudges."""
    font = TTFont(src)
    pinned = json.load(open(NUDGES, encoding='utf-8')).get(face_key(src), {})
    good = {g: e for g, e in pinned.items() if g in font['glyf'].glyphs and fingerprint(font, g) == e['outline']}
    if len(good) < len(pinned):
        print(f'{face_key(src)}: {len(pinned) - len(good)} glyphs were redrawn, their hint nudges are skipped: '
              + ' '.join(sorted(set(pinned) - set(good))[:20]))

    def merge(accents):
        out = []
        for line in accents:
            name = line.split()[0]
            if ' touch ' in line and good.get(name, {}).get('marks'):
                head, sizes = line.split(' @ ')
                left = [s for s in sizes.split(', ') if int(s) not in good[name]['marks']]
                if not left:
                    continue
                line = f'{head} @ {", ".join(left)}'
            out.append(line)
        return out + ['# Single edges nudged at single sizes, pinned in companions/hintnudges.json'] + [
            f'{g} touch {n}' for g, e in sorted(good.items()) for n in e['nudges']]
    return merge


# ---------------------------------------------------------------- the check
def _flatten(on, ends, n):
    """Each closed contour as an array of weights over the points: positions are weights @ coordinates."""
    out, s = [], 0
    for e in ends:
        idx = list(range(s, e + 1))
        s = e + 1
        if len(idx) < 3:
            continue
        nodes = []
        for a, b in zip(idx, idx[1:] + idx[:1]):
            w = np.zeros(n)
            w[a] = 1
            nodes.append((w, on[a]))
            if not on[a] and not on[b]:
                w = np.zeros(n)
                w[a] = w[b] = .5
                nodes.append((w, 1))
        k = next((i for i, p in enumerate(nodes) if p[1]), 0)
        nodes = nodes[k:] + nodes[:k]
        nodes.append(nodes[0])
        rows, i = [], 0
        while i < len(nodes) - 1:
            if nodes[i + 1][1]:
                rows.append(nodes[i][0])
                i += 1
            else:
                a, b, c = (nodes[i + j][0] for j in range(3))
                rows += [(1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c for t in np.arange(STEPS) / STEPS]
                i += 2
        out.append(np.array(rows))
    return out


def strokes(font, name):
    """(weights, heights, ink) of the strokes and gaps of a glyph along vertical columns. Hinting moves points only up
    and down, so the same weights give each stroke's thickness at any size."""
    glyf = font['glyf']
    coords, ends, flags = glyf[name].getCoordinates(glyf)
    if not ends:
        return None
    co = np.array(coords)
    x_all, y_all = (co[:, 0] - co[:, 0].min()).astype(float), co[:, 1].astype(float)   # the same count wherever it stands
    flat = [(r, r @ x_all, r @ y_all) for r in _flatten([f & 1 for f in flags], ends, len(co))]
    cols = set(np.linspace(x_all.min(), x_all.max(), 14)[1:-1] + .37)
    for _, x, y in flat:
        m = len(y)
        cols |= {round((x[i] + x[(i + 1) % m]) / 2) + .37 for i in range(m)
                 if (y[i] - y[i - 1]) * (y[(i + 1) % m] - y[i]) <= 0}
    weights, heights, ink = [], [], []
    for c in sorted(cols):
        cross = []
        for r, x, y in flat:
            after = np.roll(x, -1)
            for i in np.where((x < c) != (after < c))[0]:
                j = (i + 1) % len(r)
                t = (c - x[i]) / (x[j] - x[i])
                w = (1 - t) * r[i] + t * r[j]
                cross.append((w @ y_all, 1 if x[j] > x[i] else -1, w))
        cross.sort(key=lambda k: k[0])
        wind = 0
        for a, b in zip(cross, cross[1:]):
            wind += a[1]
            if b[0] - a[0] > 4:
                weights.append(b[2] - a[2])
                heights.append(b[0] - a[0])
                ink.append(wind != 0)
    return (np.array(weights), np.array(heights), np.array(ink)) if weights else None


def faults(path):
    """{glyph: number of sizes with a broken stroke or a closed gap}, glyphs without any left out."""
    import freetype
    sys.path.insert(0, os.path.dirname(HERE))
    import hint
    hint._set_interpreter(40)
    font = TTFont(path)
    face = freetype.Face(path)
    skip = {g for c, g in font.getBestCmap().items() if 0x2500 <= c < 0x25A0} | {'.notdef'}
    names = [g for g in font.getGlyphOrder() if g not in skip]
    hinted = {g: [] for g in names}
    for ppem in PPEMS:
        face.set_pixel_sizes(0, ppem)
        for g in names:
            face.load_glyph(font.getGlyphID(g), freetype.FT_LOAD_NO_AUTOHINT | freetype.FT_LOAD_NO_BITMAP)
            hinted[g].append([p[1] / 64 for p in face.glyph.outline.points])
    out = {}
    for g in names:
        s = strokes(font, g)
        if s is None:
            continue
        weights, heights, ink = s
        real = weights @ np.array(hinted[g]).T
        ideal = heights[:, None] * np.array(PPEMS) / 1000
        broken = np.where(ink[:, None], (ideal >= .45) & (real < .2), (ideal >= .9) & (real < .25))
        n = int((broken.sum(0) >= 2).sum())
        if n:
            out[g] = n
    return out


def check(path, known=None):
    """Glyphs with more broken sizes than recorded: {glyph: (recorded, now)}."""
    known = known if known is not None else load()['faults'][face_key(path)]
    return {g: (known.get(g, 0), n) for g, n in faults(path).items() if n > known.get(g, 0)}


def _faults_of(path):
    return face_key(path), faults(path)


def all_faults(paths, workers=4):
    from multiprocessing import Pool
    with Pool(min(workers, len(paths))) as pool:
        return dict(pool.map(_faults_of, paths, chunksize=1))


def main(argv):
    if argv[:1] == ['--record']:
        paths = [os.path.join(argv[1], f) for f in sorted(os.listdir(argv[1])) if f.endswith('.ttf')]
        data = load()
        data['faults'] = all_faults(paths)
        with open(DATA, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, indent=1, sort_keys=True, ensure_ascii=False)
            f.write('\n')
        print({k: sum(v.values()) for k, v in data['faults'].items()})
        return 0
    known, bad = load()['faults'], 0
    for key, now in all_faults(argv).items():
        worse = {g: (known.get(key, {}).get(g, 0), n) for g, n in now.items() if n > known.get(key, {}).get(g, 0)}
        bad += len(worse)
        print(f'{key}: {len(now)} glyphs with broken strokes at {sum(now.values())} sizes; worse than recorded: {worse or "none"}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
