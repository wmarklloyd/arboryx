"""Accented letters from the redrawn bases and the new marks, plus the matching GPOS anchors."""
import unicodedata as ud

import numpy as np

import marks as M
from kit import TAN, SHEAR_Y, Shape, move

ASCENDER = set('bdhklſfþßбђћф')
# Cyrillic letters that take the attachment points of the Latin letter of the same shape
LOOK = dict(zip('АВЕКМНОРСТХІаеорсухһі', 'ABEKMHOPCTXIaeopcyxhi'))
LATVIAN = set(map(ord, 'ĢĶĻŅŖķļņŗ'))
APOSTROPHE = {0x10F: 'd', 0x13E: 'l', 0x165: 't', 0x13D: 'L'}
SPACING = {0xB4: 0x301, 0x2C6: 0x302, 0x2C7: 0x30C, 0x2D8: 0x306, 0x2D9: 0x307, 0x2DA: 0x30A,
           0x2DB: 0x328, 0x2DC: 0x303, 0x2DD: 0x30B, 0xA8: 0x308, 0xAF: 0x304, 0xB8: 0x327}
GLYPH_ORIGIN = {'top': (0, 580), 'dot': (0, 580)}        # height at which a combining glyph keeps its origin


APART = 17          # white between two accents, or a letter and its comma caron (fitting and rounding take a unit or two)


def _outline(p, contours):
    """Points along cubic contours, a few units apart, leaned as the finished glyph is."""
    out = []
    for c in contours:
        p0 = c[0]
        for s in list(c[1:]) + [c[0]]:
            end = s[-2:]
            t = np.linspace(0, 1, 60)[:, None]
            if len(s) == 2:
                out.append(np.array(p0) + (np.array(end) - p0) * t)
            else:
                out.append((1 - t) ** 3 * np.array(p0) + 3 * (1 - t) ** 2 * t * np.array(s[0:2])
                           + 3 * (1 - t) * t * t * np.array(s[2:4]) + t ** 3 * np.array(end))
            p0 = end
    out = np.vstack(out).astype(float)
    if p.italic:
        out[:, 0] += (out[:, 1] - SHEAR_Y) * TAN
    return out


def _gap(p, a, b):
    """Least distance between two groups of contours that do not cross (near 0 where they do)."""
    a, b = _outline(p, a), _outline(p, b)
    return float(np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1).min()))


def mark_x(p):
    """Where a combining glyph is centred, left of its zero width (over the preceding letter)."""
    return -286 if p.mono else -299


def bounds(shape):
    return shape.p.bounds


def anchors(p, ch, shape, ref):
    """Attachment points of a base letter in its own upright design coordinates."""
    ch = LOOK.get(ch, ch)
    x0, y0, x1, y1 = bounds(shape)
    c = (x0 + x1) / 2
    S, C = p.S, p.SC
    top = {'b': S / 2, 'h': S / 2, 'k': S / 2, 'l': S / 2, 'ſ': S / 2 + 20, 'ı': S / 2, 'ȷ': S / 2,
           'L': C / 2, 'J': C / 2, 't': S / 2 + 10, 'd': ref - S / 2, 'f': S / 2 + 40,
           'r': (S / 2 + c) / 2 + 12, 'a': c - 4, 'c': c + 8, 'C': c + 10, 'E': c + 8, 'F': c + 8,
           'G': c + 6}.get(ch, c)
    if ch.isupper():
        ty = 756
    elif ch in ASCENDER:
        ty = 806
    elif ch == 't':
        ty = 690
    else:
        ty = 592
    below = {'F': C / 2, 'P': C / 2, 'ı': S / 2, 'i': S / 2, 'r': S / 2 + 10, 'l': S / 2, 'f': S / 2,
             't': S / 2 + 40, 'a': c - 6, 'R': c - 10}.get(ch, c)
    cedilla = {'c': c + 20, 'C': c + 24, 't': S / 2 + 36, 'e': c + 6, 'r': S / 2, 'R': c - 10}.get(ch, below)
    w = x1 - x0
    ogonek = {'a': ref - S / 2 - 34, 'A': x1 - C * .78, 'e': x0 + w * .54, 'E': x1 - 100,
              'i': S / 2 - 24, 'ı': S / 2 - 24, 'I': C / 2 - 24, 'u': ref - S / 2 - 34,
              'U': x0 + w * .60}.get(ch, c)
    if p.mono and p.italic and ch in 'iı':              # the tailed i: under the bottom of its curve, as the e
        ogonek = S * .95
    horn = {'o': (x1 - 34, 452), 'O': (x1 - 54, 628), 'u': (ref - 22, 486), 'U': (ref - 18, 664)}.get(
        ch, (x1 - 30, 460))
    below_x = below + (96 + p.v(4, 4, 8, 20) if ch == 'y' else 0)
    return {'top': (top, ty), 'dot': (top, ty), 'below': (below, 0), 'dotbelow': (below_x, 0),
            'cedilla': (cedilla, 0), 'ogonek': (ogonek, 0), 'horn': horn}


def decompose(cp):
    nfd = ud.normalize('NFD', chr(cp))
    if len(nfd) < 2:
        return None
    return nfd[0], [ord(m) for m in nfd[1:]]


def composable(cp, drawn):
    if cp in APOSTROPHE or cp in SPACING or cp == 0x123:
        return True
    d = decompose(cp)
    return bool(d) and d[0] in drawn and all(m in M.MARKS for m in d[1])


def _place(result, cuts, mark, x, y):
    for op, c in mark:
        c = move(c, x, y)
        if op == 'cut':
            cuts.append(c)
        else:
            result.add(c)


def compose(p, cp, drawn, parts=None):
    """(shape, lsb, ref, rsb, anchors) of a precomposed letter or spacing accent."""
    if cp in SPACING:
        kind, mark = M.build(p, SPACING[cp])
        s, cuts = Shape(), []
        _place(s, cuts, mark, 0, 592 if kind in M.ABOVE else 0)
        for c in cuts:
            s.cut(c)
        x0, _, x1, _ = bounds(s)
        adv = p.v(280, 300, 280, 300)
        side = (adv - (x1 - x0)) / 2
        return s, side - x0, x1 + x0, side - x0 + 0, None
    if cp in APOSTROPHE:
        base = APOSTROPHE[cp]
        shape, lsb, ref, rsb = drawn[base](p)
        s = Shape(shape)
        left = {'d': ref, 'l': p.S, 't': p.S + 20, 'L': p.SC}[base] + p.v(40, 34, 38, 32)
        if base == 'L':
            left += 26
        size = p.v(92, 112, 88, 108)
        top = {'t': 718, 'L': 700}.get(base, 750)
        mark = M._comma(p, left + size / 2, top, size)
        if base == 't':                 # the bold t: the comma's tail touched the crossbar
            body = shape.contours()
            while _gap(p, body, [mark]) < APART - 3:        # upwards first: in the Mono there is little room to the right
                mark = move(mark, 0, 1) if max(v for q in mark for v in q[1::2]) < 760 else move(mark, 1, 0)
        s.add(mark)
        right = max(bounds(s)[2], ref)
        if base == 'd':
            return s, lsb, ref, right - ref + 14, anchors(p, base, shape, ref)
        return s, lsb, ref, max(rsb, right - ref + 14), anchors(p, base, shape, ref)

    if parts:
        base, seq = parts
    elif cp == 0x123:
        base, seq = 'g', [0x312]
    else:
        base, seq = decompose(cp)
    if cp in LATVIAN:
        seq = [0x326 if m == 0x327 else m for m in seq]
    if base in 'ij' and any(M.MARKS[m][0] in M.ABOVE for m in seq):
        base = {'i': 'ı', 'j': 'ȷ'}[base]
    shape, lsb, ref, rsb = drawn[base](p)
    s, cuts = Shape(shape), []
    case = base.isupper()
    a = anchors(p, base, shape, ref)
    if cp == 0x123:
        a['top'] = (a['top'][0] - 10, 586)
    top_x, top_y = a['top']
    level, prev, low = top_y, None, 0
    for m in seq:
        kind, mark = M.build(p, m, case)
        if kind in M.ABOVE:
            xs = [v for _, c in mark for q in c for v in q[0::2]]
            h = M.height(mark)
            if prev and prev[0] == 0x302 and m in (0x300, 0x301, 0x309):
                side = -1 if m == 0x300 else 1
                k = .78
                mark = [(op, [tuple(v * k for v in q) for q in c]) for op, c in mark]
                x, y = top_x + side * (prev[2] * .46 + 22), prev[1] + prev[3] * .52
                tone = [c for _, c in mark]
                while _gap(p, hat, [move(c, x, y) for c in tone]) < APART:      # clear of the circumflex
                    x, y = x + (side if not p.mono else -2 * TAN if p.italic else 0), y + 2
                _place(s, cuts, mark, x, y)
                level = max(level, y + h * k + 18)
            else:
                if prev and case:
                    mark = [(op, [tuple(v * (.84 if i % 2 else 1) for i, v in enumerate(q)) for q in c])
                            for op, c in mark]
                    h *= .84
                extra = 4 if case and prev and prev[0] == 0x306 and m in (0x300, 0x301) else 0      # capital breve
                _place(s, cuts, mark, top_x, level + extra)
                level += extra
                hat = [move(c, top_x, level) for op, c in mark if op != 'cut']
                prev = (m, level, max(xs) - min(xs), h)
                level += h + (12 if case else 20)
        elif kind == 'horn':
            _place(s, cuts, mark, *a['horn'])
        else:
            x, y = a[kind]
            _place(s, cuts, mark, x, y + low)
    for c in cuts:
        s.cut(c)
    a['top'] = a['dot'] = (top_x, level)
    if 0x31B in seq:                    # the horn stands inside the letter's own advance
        rsb = max(rsb, bounds(s)[2] - ref + 4)
    return s, lsb, ref, rsb, a


def combining(p, cp):
    """Final cubic contours of a zero-width combining mark."""
    kind, mark = M.build(p, cp)
    x, y = mark_x(p), GLYPH_ORIGIN.get(kind, (0, 0))[1]
    s, cuts = Shape(), []
    _place(s, cuts, mark, x, y)
    for c in cuts:
        s.cut(c)
    return kind, s, M.height(mark)


def _connect(font, name, kind):
    """The point of a mark glyph that has to stay put against its letter."""
    glyf = font['glyf']
    g = glyf[name]
    co = g.getCoordinates(glyf)[0] if g.numberOfContours else []
    if not co:
        return 0, 0
    xs, ys = [q[0] for q in co], [q[1] for q in co]
    if kind in M.ABOVE:
        return (min(xs) + max(xs)) / 2, min(ys)
    if kind == 'horn':
        return min(xs), min(ys)
    if kind in ('cedilla', 'ogonek'):                    # joined to the letter by its top
        top = [x for x, y in zip(xs, ys) if y > max(ys) - 6]
        return sum(top) / len(top), max(ys)
    return (min(xs) + max(xs)) / 2, max(ys)


def set_anchors(p, font, bases, marks_h, live):
    """Fit the redrawn marks and letters into the mark frame of the live font.

    Every redrawn mark glyph is moved so that it joins a letter where the live one did, so all
    carried letters, carried marks and their anchors stay exactly as released (letters without
    anchors included). Only the points of redrawn letters, and of redrawn marks that take a second
    mark, are rewritten.

    bases: glyph name -> (anchors, design x offset); marks_h: above-mark glyph -> height;
    live: the unchanged source font."""
    table = font['GPOS'].table
    cmap = font.getBestCmap()
    inv = {v: k for k, v in cmap.items()}
    kinds = {n: M.MARKS[inv[n]][0] for n in inv if inv[n] in M.MARKS}
    order = ('top', 'dot', 'below', 'dotbelow', 'cedilla', 'ogonek', 'horn')
    symmetric = [cmap.get(c) for c in (0x304, 0x308, 0x307, 0x323)]
    below = cmap[0x323]

    def lean(y):
        return (y - SHEAR_Y) * TAN if p.italic else 0

    def frame(kind):
        """Where the design draws the joining point of a mark of this kind."""
        y = GLYPH_ORIGIN.get(kind, (0, 0))[1]
        return mark_x(p) + lean(y), y

    def move_of(name, kind):
        """How far the new mark glyph moves to join where the live one did."""
        a, b = _connect(live, name, kind), _connect(font, name, kind)
        return a[0] - b[0], (a[1] - b[1] if kind in M.ABOVE or kind == 'horn' else 0)

    lookups = []
    for look in table.LookupList.Lookup:
        t, subs = look.LookupType, look.SubTable
        if t == 9:
            t, subs = subs[0].ExtensionLookupType, [x.ExtSubTable for x in subs]
        lookups += [(t, st) for st in subs if t in (4, 6)]

    # per lookup: class -> (kind, move t, difference d between design and live coordinates)
    moves, info = {}, []
    for t, st in lookups:
        cov = st.MarkCoverage if t == 4 else st.Mark1Coverage
        arr = st.MarkArray if t == 4 else st.Mark1Array
        members, anchors_of = {}, {}
        for name, rec in zip(cov.glyphs, arr.MarkRecord):
            members.setdefault(rec.Class, []).append((name, rec.MarkAnchor))
        cls = {}
        for c, group in members.items():
            anchors_of[c] = [a for _, a in group]
            redrawn = [(n, a) for n, a in group if n in kinds]
            if redrawn:
                kind = min((kinds[n] for n, _ in redrawn), key=order.index)
                rep, old = min(redrawn, key=lambda r: symmetric.index(r[0]) if r[0] in symmetric else 9)
            else:                                           # a class of carried below-marks only
                kind, rep, old = 'below', below, group[0][1]
            mv = move_of(rep, kind)
            f = frame(kind)
            d = (f[0] - old.XCoordinate + mv[0], f[1] - old.YCoordinate + mv[1])
            for n, _ in redrawn:
                moves.setdefault(n, mv)
            cls[c] = (kind, d)
        info.append((cls, anchors_of))

    glyf = font['glyf']
    for name, (dx, dy) in moves.items():
        g = glyf[name]
        if g.numberOfContours > 0:
            g.coordinates.translate((int(round(dx)), int(round(dy))))
            g.recalcBounds(glyf)
            font['hmtx'][name] = (0, g.xMin)

    def unstick(name, anchor, mark_anchors):
        """Shapers read a (0, 0) offset as 'not attached': nudge the letter's point by one unit."""
        adv = font['hmtx'][name][0]
        while any((anchor.XCoordinate - adv - m.XCoordinate, anchor.YCoordinate - m.YCoordinate) == (0, 0)
                  for m in mark_anchors):
            anchor.XCoordinate += 1

    def put(anchor, x, y):
        anchor.XCoordinate, anchor.YCoordinate = int(round(x)), int(round(y))

    for (t, st), (cls, anchors_of) in zip(lookups, info):
        if t == 4:
            for name, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                for i, an in enumerate(rec.BaseAnchor):
                    if an is None or i not in cls:
                        continue
                    kind, d = cls[i]
                    if name in bases:
                        a, off = bases[name]
                        x, y = a[kind]
                        put(an, x + off + lean(y) - d[0], y - d[1])
                    unstick(name, an, anchors_of[i])
        else:
            for name, rec in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                for i, an in enumerate(rec.Mark2Anchor):
                    if an is None or i not in cls:
                        continue
                    kind, d = cls[i]
                    if name in marks_h and kind in M.ABOVE:
                        y = GLYPH_ORIGIN[kind][1] + marks_h[name] + 18
                        own = moves.get(name, (0, 0))
                        put(an, mark_x(p) + lean(y) - d[0] + own[0], y - d[1] + own[1])
