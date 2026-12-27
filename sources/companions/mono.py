"""The 573-unit faces: the same drawings fitted to the cell the way the live Mono Regular fits them.

Each character takes the ratio of its width in the live Mono Regular to its width in the live
proportional Regular, applied to the new proportional drawing (never wider than the cell allows).
  narrow letters (i l I r t f j J) are widened outside the stem only, so serifs, arms and hooks grow
  while the stem keeps its weight;
  wide letters are redrawn with heavier horizontal weights (and, where crowded, a little relief) and
  then condensed, so that stems come out at the face's weight.
Placement follows the centre of the same glyph in the live Mono Regular (its optical centring).
"""
import copy
import math
import os

from fontTools.ttLib import TTFont

import kit
from paths import BASE
CELL = 573
STEMMED = set('iıIt')
EXTENDED = set('jȷfrJ')              # hooks and arms reach further instead of being stretched
HOOKED = set('ŊŋĲĳƬƮ')                 # condensed, with a ball drawn wide so that it comes out round
DIRECT = set('lMR…ĲѪѫ')                 # drawn for the cell by their own Mono branch (R: handkit._R, 2026-12-16)
DENSITY = {'w': .80, 'W': .76, 'N': 1.0, 'æ': .80, 'œ': .80, 'Æ': .80, 'Œ': .80, '@': .84, '%': .84,
           '©': .84, '®': .84, '™': .84, '‰': .80, '…': .80}
# Cyrillic with three or four uprights, or two bowls: relieved like w and W
DENSITY.update({**dict.fromkeys('ШЩЖЮФЫЉЊҖ', .80), **dict.fromkeys('шщжюыљњҗ', .80), **dict.fromkeys('фмЪЂъ', .88)})
CLOSE = set('ШЩЖҖшщжҗ')                 # three uprights in one cell: shorter serifs
# Bold: further relief where a counter would close to a slit
BOLD_RELIEF = {**dict.fromkeys('ЮЉЊ', .84), **dict.fromkeys('ЫЖҖ', .86), **dict.fromkeys('ШЩ', .93),
               **dict.fromkeys('юыљњжҗ', .90), 'Ф': .92, 'ЂЋ': .96, 'Ђ': .94, 'Ψ': .88}
# the width ratio of letters whose base drawing is no guide: Ə (2026-12-17) was as narrow in the base proportional
# Regular as in the Mono; its hand drawings are 575 and 467 wide (handuc._Schwa, DRAWN and DRAWN_MONO)
RATIO = {'Ə': 467 / 575}
# letters that are their base letter plus a stroke, fitted the way the base letter is (2026-12-17: ł was rescaled by its
# own base-font ratio and came out a different l; Ɨ ɨ were narrowed although their bars fit)
SAME_AS = {'ł': 'l', 'Ɨ': 'I', 'ɨ': 'i'}
FULL = set('—_‗―')                      # meet the neighbouring cell
SOFT = 12.0
# Mono Italic and Bold Italic, applied after the fitting (owner: some characters could be aligned
# better). Everything is sheared about the middle of the x-height, so a character leans out of its
# cell by an amount that grows with its distance from that height:
#   figures and capital-height signs sat 16 units right of the capitals: brought onto them;
#   the underscore sat 64 units left, under the letter before: centred;
#   raised marks sat far right and the period and comma far left: half the lean taken back;
#   a d h m n u had less white on the left of their stems than on the right, i the reverse
#   (i: 13 since 2026-12-24, centred in its cell with its longer flag and tail; l and ł -17 with theirs).
ITALIC_NUDGE = {**dict.fromkeys('0123456789!?%#$&', -16), '_': 64, '‗': 64,
                **dict.fromkeys(chr(34) + chr(39) + '“”‘’`', -30), '^': -26, '*': -24,
                '.': 18, ',': 20, '‚': 20, '„': 20, '@': -8,
                'a': -14, 'd': -14, 'h': -12, 'm': -12, 'n': -12, 'u': -10, 'i': 13, 'ı': 13, 'l': -17, 'ł': -17,
                **dict.fromkeys('нң', -12), **dict.fromkeys('цшщџчҷ', -10)}


class Mono:
    def __init__(self, drawn):
        self.drawn = drawn
        self.mono = TTFont(os.path.join(BASE, 'ArboryxMono-Regular.ttf'))
        self.prop = TTFont(os.path.join(BASE, 'Arboryx-Regular.ttf'))
        self.cache = {}
        self.report = {}
        self.xmaps = {}

    def _box(self, font, ch):
        name = font.getBestCmap().get(ord(ch))
        if not name:
            return None
        g = font['glyf'][name]
        return (g.xMin, g.xMax) if g.numberOfContours else None

    def target(self, p, ch, width):
        m, q = self._box(self.mono, ch), self._box(self.prop, ch)
        if ch in FULL:
            return CELL + 4
        ratio = (m[1] - m[0]) / (q[1] - q[0]) if m and q else 1.0
        ratio = RATIO.get(ch, ratio)
        cap = p.v(520, 530, 518, 528)
        if ch == 'u' and p.style == 'B':  # same counter as the n
            cap = 525
        if ch.islower():                 # two lowercase letters keep 0.3 stem apart
            cap = min(cap, CELL - 2 * self.side(p))
        return min(cap, ratio * width)

    @staticmethod
    def side(p):
        return math.ceil(.15 * p.S)

    @staticmethod
    def compensated(p, k, dens):
        q = kit.P(p.style, mono=True)
        h = dens / k
        for a in ('S', 'SC', 'O', 'OC', 'HC'):
            setattr(q, a, getattr(q, a) * h)
        q.hx = h
        q.rx = min(1.42, max(1.0, k ** -.6))
        q.fr *= q.rx
        return q

    def fit(self, p, ch):
        import bi_set
        agreed = bi_set.in_cell(p, ch)       # Mono Bold Italic: the letters drawn for the cell (2026-12-26)
        if agreed:
            self.report[(p.style, ch)] = 1.0
            return agreed
        key = SAME_AS.get(ch)
        if key and key in self.drawn:
            fitted = self.fit(p, key)
            xmap = self.xmaps.get((p.style, key))
            if xmap:                     # the base letter's own map and place: its stem, serifs and hook exactly
                shape, _, ref, _ = self.drawn[ch](p)
                base = self.drawn[key](p)[0].p
                d = _offset(base, shape.p)                     # where the base letter stands in the drawing
                b0, _, b1, _ = base.bounds                     # past the base letter's edges the stroke only moves

                def f(x):
                    x -= d
                    return xmap(b0) + x - b0 if x < b0 else xmap(b1) + x - b1 if x > b1 else xmap(x)
                shape = shape.mapped(lambda x, y: f(x), lambda x, y: y)
                ref -= d
                off = fitted[1] - ITALIC_NUDGE.get(key, 0) * p.italic + ITALIC_NUDGE.get(ch, 0) * p.italic
                self.report[(p.style, ch)] = self.report.get((p.style, key))
                return shape, off, xmap(ref), CELL - xmap(ref) - off
        if ch == 'y':
            p = q = copy.copy(p)
            p.gauge = True
        shape, _, ref, _ = self.drawn[ch](p)
        x0, _, x1, _ = shape.p.bounds
        width = x1 - x0
        goal = self.target(p, ch, width)
        if ch in STEMMED | EXTENDED:
            box = self._box(self.mono, ch)
            if box:                      # never much wider than the same letter of the Mono Regular
                goal = min(goal, box[1] - box[0] + p.v(48, 52, 44, 50) + (26 if ch == 'r' and p.style == 'B' else 0))   # 2026-12-21: the Mono Bold r 0.96 of its n
        k = goal / width
        xmap = None                      # the horizontal map of the drawing, where the fitting is one
        if ch in DIRECT or (p.italic and ch in 'iı'):
            k = 1.0
            xmap = lambda x: x
        elif ch == 'm' or (p.italic and ch in 'шщ'):     # the cursive sha is the m turned over
            s = p.S * p.v(.80, .66, .76, .63)
            q = self.compensated(p, 1.0, s / p.S)
            q.hx = q.rx = 1.0
            q.fr = p.fr
            q.reach = p.reach - 8
            q.cm = (goal - 3 * s - 2 * (q.reach - p.v(4, 8, 0, 0))) / 2
            if ch != 'm':                                # no foot serifs to allow for
                q.cm = (goal - 3 * s) / 2
            shape, _, ref, _ = self.drawn[ch](q)
            k = s / p.S
            x0, _, x1, _ = shape.p.bounds
            over = (x1 - x0) - min(goal, CELL - 2 * self.side(p))
            if over > 0:                 # take the excess out of the two counters
                q.cm -= over / 2
                shape, _, ref, _ = self.drawn[ch](q)
        elif ch in EXTENDED:
            q = kit.P(p.style, mono=True)
            q.ext = goal - width
            shape, _, ref, _ = self.drawn[ch](q)
            k = goal / width
        elif ch in STEMMED and k > 1.03:
            s = p.SC if ch.isupper() else p.S
            base = 0
            soft = lambda d: d - SOFT * (1 - math.exp(-d / SOFT)) if d > 0 else 0.0
            span = soft(x1 - base - s) + soft(base - x0)
            a = (goal - width) / span

            def fx(x, y):
                return x + a * soft(x - base - s) - a * soft(base - x)
            shape = shape.mapped(fx, lambda x, y: y)
            ref = fx(ref, 0)
            xmap = lambda x: fx(x, 0)
        elif abs(k - 1) > .015 or (ch.islower() and width > CELL - 2 * self.side(p)):
            dens = DENSITY.get(ch, .98 if ch.isupper() else .94 if k < .85 else 1.0)
            if p.bold:
                dens *= BOLD_RELIEF.get(ch, 1.0)
            open_n = p.bold and ch in 'nhu'          # Bold: keep these counters open
            if open_n:
                dens = .98
            for _ in range(24):
                q = self.compensated(p, k, dens)
                q.gauge = ch == 'y'
                if ch in HOOKED:
                    q.bsx = max(1.0, k ** -.8)
                if open_n:
                    q.rx, q.fr = 1.0, p.fr
                if ch in CLOSE:                      # neighbouring serifs must stay apart
                    q.rx *= p.v(.74, .66, .74, .66)
                shape, _, ref, _ = self.drawn[ch](q)
                x0, _, x1, _ = shape.p.bounds
                new = goal / (x1 - x0)
                done = abs(new - k) < .003
                k = new if done else (k + new) / 2
                if done:
                    break
            shape = shape.mapped(lambda x, y: x * k, lambda x, y: y)
            ref *= k
        self.report[(p.style, ch)] = round(k, 3)
        x0, _, x1, _ = shape.p.bounds
        m = self._box(self.mono, ch)
        centre = (m[0] + m[1]) / 2 if m else CELL / 2
        off = centre - (x0 + x1) / 2
        if ch in FULL:
            off = CELL / 2 - (x0 + x1) / 2
        elif x1 - x0 < CELL - 16:
            room = CELL - 2 * self.side(p)
            if ch.islower() and room < x1 - x0 <= room + 6:   # the last units of the clearance
                c, k2 = (x0 + x1) / 2, room / (x1 - x0)
                shape = shape.mapped(lambda x, y: c + (x - c) * k2, lambda x, y: y)
                if xmap:
                    xmap = (lambda f, c, k2: lambda x: c + (f(x) - c) * k2)(xmap, c, k2)
                x0, _, x1, _ = shape.p.bounds
                off = centre - (x0 + x1) / 2
            edge = self.side(p) if ch.islower() and x1 - x0 <= room + .5 else 8
            off = min(max(off, edge - x0), CELL - edge - x1)
        else:
            off = CELL / 2 - (x0 + x1) / 2
        if p.italic:
            off += ITALIC_NUDGE.get(ch, 0)
        if ch == 'y':                    # placed by its earlier tail, so that the letter itself has not moved (2026-12-26)
            q.gauge = False
            shape = self.drawn[ch](q)[0].mapped(lambda x, y: x * k, lambda x, y: y)
        self.xmaps[(p.style, ch)] = xmap
        return shape, off, ref, CELL - ref - off

    def registry(self):
        def fn_for(ch):
            def fn(p):
                key = (p.style, ch)
                if key not in self.cache:
                    self.cache[key] = self.fit(p, ch)
                shape, lsb, ref, rsb = self.cache[key]
                return kit.Shape(shape), lsb, ref, rsb
            return fn
        return {ch: fn_for(ch) for ch in self.drawn if len(ch) == 1 and ord(ch) in self.mono.getBestCmap()}


def _offset(base, path):
    """How far right of its own drawing the base letter stands inside `path` (the shift that leaves least of it
    uncovered)."""
    import pathops
    from fontTools.pens.transformPen import TransformPen

    def missing(dx):
        q = pathops.Path()
        base.draw(TransformPen(q.getPen(), (1, 0, 0, 1, dx, 0)))
        return abs(pathops.op(q, path, pathops.PathOp.DIFFERENCE).area)
    c = min(range(-120, 121, 4), key=missing)
    return min(range(c - 4, c + 5), key=missing)


def inside(shape, off):
    """Keep a composed glyph inside its cell: nudge it, or condense it if it cannot fit."""
    x0, _, x1, _ = shape.p.bounds
    if -24 <= x0 + off and x1 + off <= CELL + 24 and x1 - x0 <= CELL + 6:
        return shape, off               # a mark overhanging a little stays where typed text puts it
    if x1 - x0 > CELL - 6:
        c, k = (x0 + x1) / 2, (CELL - 6) / (x1 - x0)
        shape = shape.mapped(lambda x, y: c + (x - c) * k, lambda x, y: y)
        x0, _, x1, _ = shape.p.bounds
    off = min(max(off, 3 - x0), CELL - 3 - x1)
    return shape, off
