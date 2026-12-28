"""The hint repairs chosen by hand (2026-12-27), on top of the searched repairs of hintpatches.json.

LIFT: the accent stands 1 px higher than the unrepaired hinting puts it. AS_DRAWN: every point at its drawn height, the
lowest on a whole pixel. AS_INSTALLED: the accent's points get the heights they had in the 3.109 fonts, kept in
handhints.json by each point's own coordinates (x from the contour's left edge), so renumbering does not matter.
PLACED (2026-12-28, chosen from pictures): each part of the glyph, largest first, at its drawn height plus so many pixels;
KEEP leaves the part where the hinting puts it, FIT draws it evenly between its hinted top and bottom.
HEIGHTS (handheights.json, 2026-12-28): the height of every point at a size, for the sizes the search could not repair: mostly
accents that stood on their letter. Kept with a mark of the outline's heights, so a redrawn glyph is named, not spoilt.

CLEAR (handclear.json, 2026-12-28): marks above (first number) and below (second) the letter moved away from it by whole pixels,
at the sizes where they rested on it and the line has room; made by the survey resting(),
not chosen one by one. check() names a mark that rests on its letter although there is room.

hintpatch.apply leaves these glyphs alone; apply() then writes, in one go, the searched repair of the other sizes and the
hand repair of the listed ones, measured on the font's own heights. So a new search (hintpatch.py --take) does not wipe
them. A listed glyph or accent that cannot be found is named. Sizes are pixels per em.
"""
import functools
import hashlib
import io
import json
import os
import sys
import tempfile
import unicodedata

import freetype
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.ttProgram import Program

import hintpatch as P
from hintedges import face_key, fingerprint

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'handhints.json')
HEIGHTS = os.path.join(HERE, 'handheights.json')
CLEAR = os.path.join(HERE, 'handclear.json')

LIFT = {
    'Arboryx-Regular': {'uni04E5': [10]},
    'ArboryxMono-Regular': {'uni04DD': [10], 'uni04E5': [10]},
}
AS_DRAWN = {
    'ArboryxMono-Bold': {'uni215A': [11]},
}
AS_INSTALLED = {}
KEEP, FIT = 'keep', 'fit'
PLACED = {
    'Arboryx-Regular': {'uni01EF': {14: (FIT, .75)}, 'uni20B4': {11: (.125,)}, 'uni2157': {13: (.125, .125, .125)},
                        'threeeighths': {13: (.25, .25, .25)}},
    'Arboryx-Italic': {'uni01EF.sc': {10: (.125, .125)}},
    'Arboryx-BoldItalic': {'uni1EAF': {16: (KEEP, .5, .25), 18: (KEEP, .25, .25)}},
    'ArboryxMono-Regular': {'uni01EF': {14: (FIT, .75)}, 'uni215A': {31: (.125, .25, .125)},
                            'fiveeighths': {31: (.375, .25, .375)}},
    'ArboryxMono-Bold': {'uni2070': {9: (.25,)}},
    'ArboryxMono-Italic': {'uni028F': {9: (.25,)}, 'uni215A': {16: (.125,)}, 'fiveeighths': {16: (.25,)}},
    'ArboryxMono-BoldItalic': {'uni1EAF': {16: (KEEP, .5, .25), 18: (KEEP, .25, .25)},
                               'uni2070': {9: (.25,), 11: (-.125,), 12: (-.25,)}, 'uni2080': {11: (-.125,), 12: (-.5,)}},
}
BLOCK = ['SVTCA[0]', 'PUSHB[ ]', '1', 'SZPS[ ]', 'PUSHB[ ]', '0']      # how hintpatch.with_moves starts its code


def table(key):
    """{glyph: (rule, sizes)} of one face"""
    mine = {g: (rule, sizes) for rule, T in (('lift', LIFT), ('drawn', AS_DRAWN), ('installed', AS_INSTALLED), ('placed', PLACED))
            for g, sizes in T.get(key, {}).items()}
    for g, d in _heights().get(key, {}).items():
        assert g not in mine, f'{key} {g}: two hand repairs'
        mine[g] = ('heights', {int(px): (d['mark'], h) for px, h in d['sizes'].items()})
    for g, sizes in _clear().get(key, {}).items():
        assert g not in mine, f'{key} {g}: two hand repairs'
        mine[g] = ('clear', {int(px): tuple(v) for px, v in sizes.items()})
    return mine


@functools.lru_cache(None)
def _clear():
    return json.load(open(CLEAR, encoding='utf-8')) if os.path.exists(CLEAR) else {}


@functools.lru_cache(None)
def _heights():
    return json.load(open(HEIGHTS, encoding='utf-8')) if os.path.exists(HEIGHTS) else {}


def mark(font, g):
    """a mark of the outline's heights and structure (not its x: a letter may move sideways)"""
    c, ends, flags = font['glyf'][g].getCoordinates(font['glyf'])
    return hashlib.sha256(repr(([p[1] for p in c], list(ends), [f & 1 for f in flags])).encode()).hexdigest()[:16]


def unrepaired(code):
    """a glyph program without the moves that hintpatch.with_moves put in (the IUP and cvt 5 frame it may have added
    stay: they render as the program without them, and with_moves would add the same again)"""
    at = next((i for i in range(len(code)) if code[i:i + len(BLOCK)] == BLOCK), None)
    return code if at is None else code[:at] + code[code.index('IUP[0]', at):]


def strip(font, names):
    """takes earlier moves out of the programs of `names`; returns the font's bytes"""
    for g in names:
        G = font['glyf'][g]
        G.expand(font['glyf'])
        if hasattr(G, 'program'):
            old = P.words(G.program)
            new = unrepaired(old)
            if new != old:
                G.program = Program()
                G.program.fromAssembly(new)
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def contours(font, g):
    q = font['glyf'][g]
    xy = np.array(q.getCoordinates(font['glyf'])[0])
    start, out = 0, []
    for e in q.endPtsOfContours:
        out.append(np.arange(start, e + 1))
        start = e + 1
    return out, xy


def accent(c, xy):
    """the contours above the largest one"""
    big = max(c, key=lambda k: np.ptp(xy[k][:, 0]) * np.ptp(xy[k][:, 1]))
    top = xy[big][:, 1].max()
    return [k for k in c if xy[k][:, 1].min() > top - 8]


def parts(c, xy):
    """the glyph's parts, largest first: a contour inside another's box belongs to it"""
    out = []
    for k in sorted(c, key=lambda k: -np.ptp(xy[k][:, 0]) * np.ptp(xy[k][:, 1])):
        for g in out:
            if (xy[g[0]].min(0) <= xy[k].min(0)).all() and (xy[g[0]].max(0) >= xy[k].max(0)).all():
                g.append(k)
                break
        else:
            out.append([k])
    return [np.concatenate(g) for g in out]


def around(c, xy):
    """the parts wholly above and wholly below the largest one"""
    body, *rest = parts(c, xy)
    return ([k for k in rest if xy[k][:, 1].min() > xy[body][:, 1].max()],
            [k for k in rest if xy[k][:, 1].max() < xy[body][:, 1].min()])


def relative(xy, k):
    x0 = xy[k][:, 0].min()
    return [(int(x - x0), int(y)) for x, y in xy[k]]


def targets(font, face, g, rule, sizes, stored):
    """{px: (unrepaired heights, wanted heights)}; a str says what is missing"""
    gid = font.getGlyphID(g)
    c, xy = contours(font, g)
    if rule in ('lift', 'installed'):
        acc = accent(c, xy)
        if not acc:
            return f'{g}: no accent contour found'
    if rule == 'installed':
        kept = {}                                          # point index -> {px: height in 1/64 px}
        for k in acc:
            pts = relative(xy, k)
            m = [s for s in stored.get(g, []) if sorted((x, y) for x, y, _ in s) == sorted(pts)]
            if not m:
                return f'{g}: the accent is not the one stored in handhints.json'
            by = {(x, y): h for x, y, h in m[0]}
            kept.update({int(j): by[p] for j, p in zip(k, pts)})
    out = {}
    for px in sizes:
        h = P.heights(face, gid, px)
        want = h.copy()
        if rule == 'lift':
            want[np.concatenate(acc)] += 1
        elif rule == 'clear':
            above, below = around(c, xy)
            for k in above:
                want[k] += sizes[px][0]
            for k in below:
                want[k] -= sizes[px][1]
        elif rule == 'drawn':
            want = xy[:, 1] * px / 1000.
            want = want + (round(want.min()) - want.min())
        elif rule == 'heights':
            was, kept = sizes[px]
            if was != mark(font, g):
                return f'{g}: redrawn since its heights were chosen (handheights.json)'
            want = np.array(kept) / 64
        elif rule == 'placed':
            group = parts(c, xy)
            if len(group) != len(sizes[px]):
                return f'{g}: {len(group)} parts, {len(sizes[px])} placed'
            for k, how in zip(group, sizes[px]):
                y = xy[k][:, 1] * px / 1000.
                if how == FIT:
                    want[k] = h[k].min() + (y - y.min()) * np.ptp(h[k]) / np.ptp(y)
                elif how != KEEP:
                    want[k] = y + how
        else:
            for j, by in kept.items():
                want[j] = by[str(px)] / 64
        out[px] = (h, h + np.round((want - h) * 8) / 8)
    return out


def ranges(ix):
    r = []
    for i in ix:
        if r and r[-1][1] == i - 1:
            r[-1][1] = i
        else:
            r.append([i, i])
    return ', '.join(f'{a}-{b}' if b > a else str(a) for a, b in r)


def load(key):
    sys.path.insert(0, os.path.dirname(HERE))
    import hint
    hint._set_interpreter(40)
    stored = json.load(open(DATA, encoding='utf-8')).get(key, {})
    return table(key), stored


def add(mv, left, px):
    """the shifts `left` (pixels, per point) added to the moves mv at the size px"""
    while np.abs(left).max() > 0:                          # one delta moves a pixel at most
        step = np.clip(left, -1, 1)
        for s in sorted(set(step) - {0.}):
            mv.setdefault((tuple(int(x) for x in np.where(step == s)[0]), float(s)), set()).add(px)
        left = left - step


def placed(bare, base, aim, shift, problems):
    """adds the moves that bring the points of the PLACED glyphs to the heights `aim`. A point the hinting leaves to the
    interpolation is moved from its drawn height, not from where it ends up, so the shifts are corrected by the result.
    These moves are a block of their own after the searched ones: a block pins its points at all its sizes. Returns the font."""
    if not aim:
        return bare
    moves = {}
    with tempfile.TemporaryDirectory() as tmp:
        a, b = os.path.join(tmp, 'a.ttf'), os.path.join(tmp, 'b.ttf')
        with open(a, 'wb') as f:
            f.write(bare)
        searched = {g: {(tuple(P.points_of(ranges(p))), s): z for (p, s), z in sorted(mv.items())} for g, mv in base.items() if mv}
        problems += [f'{g}: its program cannot take the moves' for g in P.write_font(a, searched, a)]
        for turn in range(8):
            for g in aim:
                mv = {}
                for px, left in shift[g].items():
                    add(mv, np.round(left * 8) / 8, px)
                moves[g] = {(tuple(P.points_of(ranges(p))), s): z for (p, s), z in sorted(mv.items())}
            P.write_font(a, moves, b)
            with open(b, 'rb') as f:
                got = f.read()
            font, face, off = TTFont(io.BytesIO(got)), freetype.Face(io.BytesIO(got)), {}
            for g in aim:
                for px, want in aim[g].items():
                    err = want - P.heights(face, font.getGlyphID(g), px)
                    off[g, px] = np.abs(err).max()
                    new = np.round((shift[g][px] + np.where(np.abs(err) > .07, err, 0)) * 8) / 8
                    was = np.round(shift[g][px] * 8) / 8
                    shift[g][px] = np.where((was != 0) & (new == 0), .125, new)      # a moved point stays a moved point
            if max(off.values()) <= .13:
                break
        problems += [f'{g} at {px} px: {v:.2f} px from its place' for (g, px), v in off.items() if v > .2]
    return got


def repaired(key, data):
    """the font `data` with the hand-listed glyphs repaired afresh: (bytes, glyphs, problems, stale searched repairs)"""
    mine, stored = load(key)
    searched = json.load(open(P.DATA, encoding='utf-8')).get(key, {}).get('repairs', {})
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    problems = [f'{g}: not in the font' for g in mine if g not in font['glyf'].glyphs]
    bare = strip(font, [g for g in mine if g in font['glyf'].glyphs])
    font = TTFont(io.BytesIO(bare), recalcTimestamp=False)
    face = freetype.Face(io.BytesIO(bare))
    moves, stale, base, aim, shift = {}, [], {}, {}, {}
    for g, (rule, sizes) in sorted(mine.items()):
        if g not in font['glyf'].glyphs:
            continue
        mv, old = {}, searched.get(g)
        if old:                                            # the searched repair, at the sizes not chosen by hand
            all_sizes = sorted({px for n in old['nudges'] for px in n['sizes']})
            if fingerprint(font, g) != old['outline'] or P.height_mark(face, font.getGlyphID(g), all_sizes) != old['heights']:
                stale.append(g)
            else:
                for n in old['nudges']:
                    rest = set(n['sizes']) - set(sizes)
                    if rest:
                        mv[(tuple(P.points_of(n['points'])), n['shift'])] = rest
        t = targets(font, face, g, rule, sizes, stored)
        if isinstance(t, str):
            problems.append(t)
        elif rule in ('placed', 'heights', 'clear'):
            base[g], aim[g], shift[g] = mv, {px: w for px, (_, w) in t.items()}, {px: w - h for px, (h, w) in t.items()}
            continue
        else:
            for px, (h, want) in t.items():
                add(mv, want - h, px)
        if mv:
            moves[g] = {(tuple(P.points_of(ranges(p))), s): z for (p, s), z in sorted(mv.items())}
    del face
    bare = placed(bare, base, aim, shift, problems)
    with tempfile.TemporaryDirectory() as tmp:             # write_font works on files
        a, b = os.path.join(tmp, 'a.ttf'), os.path.join(tmp, 'b.ttf')
        with open(a, 'wb') as f:
            f.write(bare)
        problems += [f'{g}: its program cannot take the moves' for g in P.write_font(a, moves, b)]
        with open(b, 'rb') as f:
            out = f.read()
    return out, sorted([*moves, *aim]), problems, stale


def apply(path):
    """writes the hand repairs (and the searched ones of those glyphs) into the finished font; returns the problems"""
    key = face_key(path)
    if not table(key):
        return []
    with open(path, 'rb') as f:
        data = f.read()
    out, done, problems, stale = repaired(key, data)
    with open(path + '.new', 'wb') as f:
        f.write(out)
    os.replace(path + '.new', path)
    print(f'{key}: {len(done)} glyphs with hand repairs' + (f'; searched repair SKIPPED, redrawn or hinted otherwise: '
          + ' '.join(stale) if stale else '') + ('; PROBLEMS: ' + '; '.join(problems) if problems else ''))
    return problems


def resting(path, sizes=range(9, 37)):
    """{glyph: {px: (up, down)}}: letters whose marks above or below rest on them (under 1/4 px, drawn at least .3 px) and could
    move a pixel within the line (usWinAscent, usWinDescent)"""
    font, face = TTFont(path), freetype.Face(path)
    names = {g: chr(c) for c, g in font.getBestCmap().items()}
    os2, out = font['OS/2'], {}
    for gid, g in enumerate(font.getGlyphOrder()):
        letter = g.endswith('.sc') or '.loc' in g or g in names and unicodedata.category(names[g])[0] == 'L'
        if not letter or getattr(font['glyf'][g], 'numberOfContours', 0) < 2:
            continue
        c, xy = contours(font, g)
        body, y0 = parts(c, xy)[0], xy[:, 1]
        above, below = around(c, xy)
        if not (above or below) or np.ptp(y0[body]) < 350:
            continue
        above, below = [np.concatenate(k) if k else None for k in (above, below)]
        for px in sizes:
            y, e, move = P.heights(face, gid, px), px / 1000, [0, 0]
            if above is not None and (y0[above].min() - y0[body].max()) * e >= .3 and y[above].min() - y[body].max() < .25:
                move[0] = int(np.floor(os2.usWinAscent * e) - y[above].max() >= .7)
            if below is not None and (y0[body].min() - y0[below].max()) * e >= .3 and y[body].min() - y[below].max() < .25:
                move[1] = int(np.floor(os2.usWinDescent * e) + y[below].min() >= .7)
            if any(move):
                out.setdefault(g, {})[px] = tuple(move)
    return out


def check(path):
    """At each listed size every listed glyph has the heights (within 1/16 px) that the tables give when its repair is
    made afresh from the font's own unrepaired hinting; returns the problems. A point the autohinter leaves to the
    interpolation is pinned by the move, so this is not exactly "unrepaired height + move" everywhere."""
    key = face_key(path)
    mine = table(key)
    if not mine:
        return []
    with open(path, 'rb') as f:
        data = f.read()
    out, _, problems, _ = repaired(key, data)
    done, want = TTFont(io.BytesIO(data)), TTFont(io.BytesIO(out))
    a, b = freetype.Face(io.BytesIO(data)), freetype.Face(io.BytesIO(out))
    for g, (_, sizes) in sorted(mine.items()):
        if g not in done['glyf'].glyphs:
            continue
        for px in sizes:
            off = np.abs(P.heights(a, done.getGlyphID(g), px) - P.heights(b, want.getGlyphID(g), px)).max()
            if off > 1 / 16:
                problems.append(f'{g} at {px} px: off by {off:.3f} px')
    problems += [f'{g}: a mark rests on the letter at ' + ' '.join(map(str, sizes)) + ' px' for g, sizes in resting(path).items()]
    return problems
