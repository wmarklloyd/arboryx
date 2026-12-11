"""A, r, b, y and x of the two Regulars, drawn as authored lines and curves (2026-12-05).

Stems, serifs, stroke edges and advances are measured from the base Regulars, so each letter keeps its
design. The exception is the r: its arm is shorter and its ball smaller, and the proportional r advances
8 units more, because the old arm ran 10 units past its own advance into the next letter.

regular.py calls redraw() on a dehinted Regular and, for the proportional family, kern() on the result.
Every glyph that carries the outlines of one of the five letters is redrawn with it.
"""
import unicodedata

import kit
import pathops
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from kit import Shape, bowl, drop, dserif, flag, foot, ln, meet, move, on, poly, rect
from lc import _heel, head

R_BALL = 47
LETTERS = 'Arbyx'

# class kerning of the proportional Regular with r (and its accented forms) on the left, by a character
# standing for the right-hand class. The new r ends sooner and advances more, so the pairs that were
# pulled in to hide its overhang are let out again.
R_KERN = {'O': 0, 'o': -20, 'U': -8, 'a': -8, 'E': -4, 'e': -20, 'I': -2, 'i': 8, 'S': 0, 's': -6,
          'N': 0, 'R': 0, 'Y': -28, 'G': 0, 'H': -2, 'T': -38, 'g': -14, 'l': 0, 'w': 14, 'D': 0,
          'W': -4, 'c': -20, 'd': -14, 'z': -6, 'K': 0, 'B': 0, 'M': 0, 'V': -8, 'j': -24, 'F': 0,
          'q': -14, '*': 20, "'": 24}


# --- the drawings -------------------------------------------------------------------------------

def _arm(S, right, apex, br=R_BALL, by=442):
    """The r's arm and ball, with the stem's left edge at x = 0."""
    bx = right - br
    c = on(bx, by, br, 150)
    top = S + apex
    return [(S - 8, 451),
            (S + 22, 507, S + 62, 532, top, 532),
            (top + .49 * (right - top), 532, bx + br, by + br * 1.30, bx + br, by),
            *drop(bx, by, br, 0, -2.0 - 1 / 3),
            meet(c, (-1, .24), (S, 382), (0, -1)),
            (S - 8, 386)]


def r(p, mono):
    S = 88
    x0 = 183 if mono else 88
    reach_l, reach_r = (96, 96) if mono else (50, 72)
    arm = _arm(S, 319 if mono else 308, 128 if mono else 104)
    s = Shape(rect(x0, 0, x0 + S, 440), flag(p, x0, x0 + S, 532, reach=57), move(arm, x0))
    s.add(foot(p, x0, x0 + S, reach_l, reach_r))
    return s, 573 if mono else 420


def b(p, mono):
    S = p.S
    outer, inner = bowl(p, S, S + p.co + p.O)
    s = Shape(rect(0, 80, S, 690), head(p, 0, 758), _heel(p), outer)
    s.cut(inner)
    return s.mapped(lambda x, y: x + (92 if mono else 79), lambda x, y: y), 573 if mono else 549


def _serif(s, xl, xr, left, right, y, up, T=40, k=18):
    s.add(dserif(xl, xr, left, right, y=y, up=up, T=T, k=k))


def x(p, mono):
    thick = poly((40, 520), (140, 520), (481, 0), (381, 0))
    thin = poly((48, 0), (119, 0), (463.5, 520), (392.5, 520))
    s = Shape(thick, thin)
    kl, kr = ln((40, 520), (381, 0)), ln((140, 520), (481, 0))
    nl, nr = ln((48, 0), (392.5, 520)), ln((119, 0), (463.5, 520))
    _serif(s, kl, kr, 23.4, 22, 520, False)
    _serif(s, nl, nr, 23, 36, 520, False)
    _serif(s, nl, nr, 34.5, 25, 0, True)
    _serif(s, kl, kr, 26, 24.5, 0, True)
    if mono:
        return s.mapped(lambda x, y: x + 30, lambda x, y: y), 573
    return s, 518


def y(p, mono):
    ball = (87, -164, 50)                  # its foot is level with the tail's, so the two make one curve
    start = on(*ball, 25)
    thin = [(396, 520), (467.7, 520), (241, -122),
            (226, -165, 188, -214, 136, -214),
            (118, -214, 103, -214, ball[0], ball[1] - ball[2]),
            *drop(*ball, 270, -3.0 + 25 / 90),
            (start[0] + 6.5, start[1] - 13.5, 166, -143, 172, -125)]
    thick = poly((44.7, 520), (143.7, 520), (312.9, 81.6), (302.8, 53), (233.8, 53))
    s = Shape(thin, thick)
    _serif(s, ln((44.7, 520), (233.8, 53)), ln((143.7, 520), (312.9, 81.6)), 45, 27, 520, False)
    _serif(s, ln((172, -125), (396, 520)), ln((241, -122), (467.7, 520)), 29, 42, 520, False)
    if mono:
        return s.mapped(lambda x, y: x + 30.5, lambda x, y: y), 573
    return s, 511


def A(p, mono):
    if mono:
        xl = lambda v: 57 + .275 * (v - 60)                  # left (thin) leg, outer
        xr = lambda v: 526 + (60 - v) * .3448                # right (thick) leg, outer
        xri = lambda v: 424 + (60 - v) * .3455               # right leg, inner
        hr, spur, cy = 69, 204, 534
        left, right, adv = (18.5, 57.4), (51.5, 4.3), 573
    else:
        xl = lambda v: 48 + .35 * (v - 60)
        xr = lambda v: 614 + (60 - v) * .4326
        xri = lambda v: 458 + (180 - v) * .4313
        hr, spur, cy = 61.5, 234, 540
        left, right, adv = (22, 72.6), (62.6, 7), 653
    xli = lambda v: xl(v) + hr
    body = poly((xl(0), 0), (xl(650), 650), (spur, 700), (xr(700), 700), (xr(0), 0), (xri(0), 0),
                (xri(cy), cy), (xli(cy), cy), (xli(0), 0))
    bar = poly((xli(202) - 6, 202), (xri(202) + 6, 202), (xri(264) + 6, 264), (xli(264) - 6, 264))
    s = Shape(body, bar)
    _serif(s, xl, xli, *left, 0, True, T=44, k=18)
    _serif(s, xri, xr, *right, 0, True, T=44, k=18)
    return s, adv


DRAW = {'A': A, 'r': r, 'b': b, 'y': y, 'x': x}


# --- the glyphs that carry them -----------------------------------------------------------------

def tt_contours(font, glyph):
    c, ends, flags = glyph.getCoordinates(font['glyf'])
    out, start = [], 0
    for e in ends:
        out.append((list(c[start:e + 1]), list(flags[start:e + 1])))
        start = e + 1
    return out


def _glyph_contours(font, name):
    g = font['glyf'][name]
    if not g.numberOfContours:
        return []
    assert not g.isComposite(), name
    return tt_contours(font, g)


def _box(c):
    pts = c[0]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def _moved_by(a, b, tol=1.6):
    """dx if contour b is contour a moved sideways, else None."""
    A_, B_ = _box(a), _box(b)
    dx = B_[0] - A_[0]
    if abs((B_[2] - A_[2]) - dx) > tol or abs(B_[1] - A_[1]) > tol or abs(B_[3] - A_[3]) > tol:
        return None
    for x_, y_ in a[0]:
        if min(abs(x_ + dx - u) + abs(y_ - v) for u, v in b[0]) > 4:
            return None
    for u, v in b[0]:
        if min(abs(x_ + dx - u) + abs(y_ - v) for x_, y_ in a[0]) > 4:
            return None
    return dx


def scan(font, letters=LETTERS):
    """letter -> (swap, other): the glyphs holding the letter's contours moved sideways, as
    name -> (contour indexes, dx), and the glyphs that decompose to it but hold their own drawing."""
    cmap = font.getBestCmap()
    rev = {}
    for cp, n in cmap.items():
        rev.setdefault(n, cp)
    found = {}
    for ch in letters:
        base = cmap[ord(ch)]
        want = _glyph_contours(font, base)
        swap, other = {}, []
        for name in font.getGlyphOrder():
            if name == base:
                continue
            have = _glyph_contours(font, name)
            used, dxs = [], []
            for w in want:
                for i, h in enumerate(have):
                    if i not in used:
                        dx = _moved_by(w, h)
                        if dx is not None:
                            used.append(i)
                            dxs.append(dx)
                            break
                else:
                    break
            cp = rev.get(name)
            nfd = unicodedata.normalize('NFD', chr(cp)) if cp else ''
            if len(used) == len(want) and max(dxs) - min(dxs) <= 2:
                swap[name] = (used, round(sum(dxs) / len(dxs)))
            elif nfd.startswith(ch) and len(nfd) > 1:
                other.append(name)
        found[ch] = (swap, other)
    return found


def shifted(contour, dx):
    pts, flags = contour
    return [(x_ + dx, y_) for x_, y_ in pts], flags


def _squeezed(contours, x_from, x_to):
    """Contours mapped sideways so that the ink span x_from becomes x_to."""
    (a0, a1), (b0, b1) = x_from, x_to
    k = (b1 - b0) / (a1 - a0)
    return [([(int(round(b0 + (x_ - a0) * k)), y_) for x_, y_ in pts], flags) for pts, flags in contours]


def _foot_span(contours):
    """Outer ends of the two feet of an A (the points on its flat foot, y 0..30)."""
    xs = [x_ for pts, _ in contours for x_, y_ in pts if 0 <= y_ <= 30]
    return min(xs), max(xs)


def _box_path(x0, y0, x1, y1):
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()
    return path


def _with_ogonek(font, assemble, old, letter):
    """The new A joined to the ogonek of the base A-ogonek (everything it has below the foot)."""
    def path_of(contours):
        path = pathops.Path()
        assemble(font, contours).draw(path.getPen(), font['glyf'])
        return path

    outer = min(old, key=lambda c: min(y_ for _, y_ in c[0]))
    tail = pathops.op(path_of([outer]), _box_path(-200, -400, 900, 2), pathops.PathOp.INTERSECTION)
    # the largest contour of the new A is its outline, the other its counter
    letter = sorted(letter, key=lambda c: -(max(y_ for _, y_ in c[0]) - min(y_ for _, y_ in c[0])))
    joined = pathops.op(path_of(letter[:1]), tail, pathops.PathOp.UNION)

    def draw(reverse):
        pen = TTGlyphPen(None)
        joined.draw(ReverseContourPen(pen) if reverse else pen)
        g = pen.glyph()
        g.coordinates.toInt()
        g.recalcBounds(font['glyf'])
        return g

    def area(c):
        q = c[0]
        return sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q)))

    cs = tt_contours(font, draw(False))
    assert len(cs) == 1, len(cs)
    if area(cs[0]) > 0:                       # TrueType outer contours run clockwise
        cs = tt_contours(font, draw(True))
    return cs + letter[1:]


def redraw(font, mono, assemble):
    """Redraw the five letters and every glyph carrying them in a dehinted base Regular; `assemble`
    makes a glyph from contours. Returns names and advances."""
    cmap = font.getBestCmap()
    found = scan(font)
    before = {n: _glyph_contours(font, n) for ch, (swap, other) in found.items()
              for n in list(swap) + other + [cmap[ord(ch)]]}
    glyphs, adv = {}, {}
    for ch, (swap, other) in found.items():
        shape, width = DRAW[ch](kit.P('R', mono=mono), mono)
        g = kit.ttglyph(kit.finish(kit.P('R'), shape, 0))
        g.recalcBounds(font['glyf'])
        new = tt_contours(font, g)
        base = cmap[ord(ch)]
        was = font['hmtx'][base][0]
        glyphs[base], adv[base] = new, width
        for n, (used, dx) in swap.items():
            rest = [c for i, c in enumerate(before[n]) if i not in used]
            glyphs[n] = [shifted(c, dx) for c in new] + rest
            adv[n] = width if font['hmtx'][n][0] == was else font['hmtx'][n][0]
        for n in other:                       # A with an ogonek, and the narrowed A of two Mono letters
            assert ch == 'A', (ch, n)
            old = before[n]
            marks = [c for c in old if min(y_ for _, y_ in c[0]) > 690]
            body = [c for c in old if min(y_ for _, y_ in c[0]) <= 690]
            assert len(body) == 2, (n, len(body))
            mine = _squeezed(new, _foot_span(new), _foot_span(body))
            if min(y_ for pts, _ in body for _, y_ in pts) < -100:     # ogonek
                right = _foot_span(before[base])
                left = _foot_span(body)[0]
                counter_old = max(x_ for x_, _ in min(body, key=lambda c: len(c[0]))[0])
                counter_new = max(x_ for x_, _ in min(before[base], key=lambda c: len(c[0]))[0])
                # the feet of the base ogonek glyph run into the tail: size the A by its counter
                if mono and counter_old != counter_new:
                    old_c = min(body, key=lambda c: len(c[0]))[0]
                    base_c = min(before[base], key=lambda c: len(c[0]))[0]
                    k = (max(x_ for x_, _ in old_c) - left) / (max(x_ for x_, _ in base_c) - right[0])
                    mine = _squeezed(new, (right[0], right[0] + 100), (left, left + 100 * k))
                else:
                    mine = new
                glyphs[n] = _with_ogonek(font, assemble, old, mine) + marks
            else:
                glyphs[n] = mine + marks
            adv[n] = font['hmtx'][n][0]
    for name, contours in glyphs.items():
        g = assemble(font, contours)
        font['glyf'][name] = g
        font['hmtx'][name] = (adv[name], g.xMin)
    return list(glyphs), adv


def kern(font):
    """Set R_KERN in the class kerning of the proportional Regular."""
    cmap = font.getBestCmap()
    done = set()
    for lookup in font['GPOS'].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for st in lookup.SubTable:
            if st.Format != 2 or 'r' not in st.Coverage.glyphs:
                continue
            row = st.Class1Record[st.ClassDef1.classDefs.get('r', 0)].Class2Record
            for ch, value in R_KERN.items():
                k = st.ClassDef2.classDefs.get(cmap[ord(ch)])
                if k:
                    assert ch not in done, ch
                    row[k].Value1.XAdvance = value
                    done.add(ch)
    assert done == set(R_KERN), set(R_KERN) - done
