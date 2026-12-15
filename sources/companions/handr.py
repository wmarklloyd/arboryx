"""The R of the Regulars, drawn by hand (owner, 2026-12-13: 'use this foot').

The old R's foot ran about 5 units under the baseline and its serif had a hump, which the outline checks
and humps.py did not catch. The outline below is the drawing the owner approved, unchanged: flat foot at 0,
serif 44 high, a plain corner where the leg meets the foot on the inside, one bracket on the outside.

redraw() puts it into a dehinted base Regular in the place of the old R, keeps the R's optical spacing
(letters._placement, as for a, c, B, C) and gives it to every glyph that holds the R's outline (Ŕ, Ř, Ṙ ...).
Mono: the same drawing narrowed to the 573 cell (see MONO_RIGHT).
"""
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

import headline
import letters
from headline import shifted, tt_contours

OUTER = [('M', (58, 700)), ('L', (340, 700)),
         ('C', (490, 700), (585, 622), (585, 510)),     # bowl, upper quarter
         ('C', (585, 418), (522, 358), (423, 332)),     # bowl, lower quarter into the leg
         ('L', (601, 69)), ('C', (611, 54), (630, 44), (648, 44)),     # outer bracket of the foot
         ('L', (663, 44)), ('L', (663, 0)), ('L', (466, 0)), ('L', (466, 44)),
         ('L', (512, 44)),                              # inner corner of the foot: a plain straight join
         ('L', (309, 330)), ('L', (211, 330)),
         ('L', (211, 66)), ('C', (211, 54), (221, 44), (233, 44)),
         ('L', (270, 44)), ('L', (270, 0)), ('L', (58, 0)), ('L', (58, 44)), ('L', (95, 44)),
         ('C', (107, 44), (117, 54), (117, 66)),
         ('L', (117, 634)), ('C', (117, 646), (107, 656), (95, 656)),
         ('L', (58, 656))]
INNER = [('M', (211, 646)), ('L', (211, 388)), ('L', (320, 388)),
         ('C', (425, 388), (488, 432), (488, 510)),
         ('C', (488, 590), (425, 646), (316, 646))]


# The Mono R: the same drawing in the 573 cell. Everything left of the stem keeps its place; the bowl and the
# leg, right of the stem's right edge (211), are narrowed so the ink ends at MONO_RIGHT (the Mono R's old ink ended
# at 551). The foot's serif and bracket narrow with them. Stems and heights are unchanged.
MONO_STEM = 211
MONO_RIGHT = 551
MONO_F = (MONO_RIGHT - MONO_STEM) / (663 - MONO_STEM)


def _mono(c):
    out = []
    for op, *pts in c:
        out.append((op, *[(x if x <= MONO_STEM else MONO_STEM + (x - MONO_STEM) * MONO_F, y) for x, y in pts]))
    return out


def glyph(mono=False):
    """The approved R as a TrueType glyph (quadratic curves, max error 1 unit). mono: the 573-cell drawing."""
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, max_err=1.0, reverse_direction=False)
    for c in ((_mono(OUTER), _mono(INNER)) if mono else (OUTER, INNER)):
        for op, *p in c:
            {'M': q.moveTo, 'L': q.lineTo, 'C': q.curveTo}[op](*p)
        q.closePath()
    return pen.glyph()


def replace_letter(font, ch, g, mono, assemble):
    """Put the drawn glyph g in place of letter ch (and of every glyph carrying its outline) in a dehinted base
    Regular or Mono. Returns (names, advances, centre shift) in the form letters.redraw returns them."""
    cmap = font.getBestCmap()
    base = cmap[ord(ch)]
    found = headline.scan(font, ch)
    before = {n: headline._glyph_contours(font, n) for n in [base] + list(found[ch][0]) + found[ch][1]}
    g.recalcBounds(font['glyf'])
    dx, width, shift = letters._placement(font, ch, g, mono)
    new = [shifted(c, dx) for c in tt_contours(font, g)]
    was = font['hmtx'][base][0]
    swap, other = found[ch]
    glyphs, adv, centre = {base: new}, {base: width}, {base: shift}
    for n, (used, sdx) in swap.items():                       # the glyph keeps its marks, moved as the letter was
        rest = [c for i, c in enumerate(before[n]) if i not in used]
        glyphs[n] = [shifted(c, sdx) for c in new] + rest
        adv[n] = width if font['hmtx'][n][0] == was else font['hmtx'][n][0]
        centre[n] = shift
    top = max(y for pts, _ in new for _, y in pts) + 6
    for n in other:                                           # a cedilla or caron joined to the new letter
        glyphs[n] = letters._with_tail(font, assemble, before[n], new, top)
        adv[n] = width if font['hmtx'][n][0] == was else font['hmtx'][n][0]
        centre[n] = shift
    for name, contours in glyphs.items():
        font['glyf'][name] = assemble(font, contours)
        font['hmtx'][name] = (adv[name], font['glyf'][name].xMin)
    return list(glyphs), adv, centre


def redraw(font, mono, assemble):
    """The approved R (and every glyph carrying its outline) in a dehinted base font."""
    return replace_letter(font, 'R', glyph(mono), mono, assemble)
