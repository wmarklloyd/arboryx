"""The N of the Regular, drawn by hand (owner, 2026-12-14: the traced N was crude; draw it).

The same construction as the approved R (handr.py): ink from 58 to 663, cap height 700, baseline 0, serifs 44
high with a bracket on the outside of each stem. As in any text N the uprights are thin (64, as the U's right
side; 117-181 and 540-604) and the diagonal carries the weight (104 across, 0.521 units of run per unit of
rise). It runs from the top of the left stem to the baseline at 486-590. (The first drawing had 94 uprights and
looked heavier than every letter beside it; lightened on the owner's word, 2026-12-14.)

The Mono Regular N (2026-12-14, the traced one had a step at the top left and a notch by the right foot) is the
same construction in the 573 cell: uprights 70 (79-149, 425-495), diagonal 101 across, and, like the other Mono
N's, a pointed foot on the right, 10 below the baseline.
"""
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

import handr

OUTER = [('M', (58, 700)), ('L', (225, 700)),              # top of the left stem and diagonal
         ('L', (540, 95)),                                # the diagonal's upper edge meets the right stem
         ('L', (540, 634)),                               # inner edge of the right stem
         ('C', (540, 646), (530, 656), (518, 656)),
         ('L', (481, 656)), ('L', (481, 700)), ('L', (663, 700)),
         ('L', (663, 656)), ('L', (626, 656)),
         ('C', (614, 656), (604, 646), (604, 634)),       # bracket under the right serif
         ('L', (604, 66)),                                # outer edge of the right stem
         ('C', (604, 54), (614, 44), (626, 44)),          # bracket above the right foot
         ('L', (663, 44)), ('L', (663, 0)),
         ('L', (486, 0)),                                 # the diagonal meets the baseline
         ('L', (181, 586)),                               # the diagonal's lower edge meets the left stem
         ('L', (181, 66)),                                # inner edge of the left stem
         ('C', (181, 54), (191, 44), (203, 44)),
         ('L', (240, 44)), ('L', (240, 0)), ('L', (58, 0)),   # the left foot
         ('L', (58, 44)), ('L', (95, 44)),
         ('C', (107, 44), (117, 54), (117, 66)),
         ('L', (117, 634)),                               # outer edge of the left stem
         ('C', (117, 646), (107, 656), (95, 656)),
         ('L', (58, 656))]                                # back to the top-left serif


MONO_OUTER = [('M', (25, 700)), ('L', (138, 700)),          # top of the left stem and diagonal
              ('L', (425, 193)),                             # the diagonal's upper edge meets the right stem
              ('L', (425, 634)), ('C', (425, 646), (415, 656), (403, 656)),
              ('L', (379, 656)), ('L', (379, 700)), ('L', (541, 700)), ('L', (541, 656)), ('L', (517, 656)),
              ('C', (505, 656), (495, 646), (495, 634)),
              ('L', (495, -10)), ('L', (439, -10)),          # the pointed foot
              ('L', (149, 502)),                             # the diagonal's lower edge meets the left stem
              ('L', (149, 66)), ('C', (149, 54), (159, 44), (171, 44)),
              ('L', (194, 44)), ('L', (194, 0)), ('L', (34, 0)), ('L', (34, 44)), ('L', (57, 44)),
              ('C', (69, 44), (79, 54), (79, 66)),
              ('L', (79, 634)), ('C', (79, 646), (69, 656), (57, 656)),
              ('L', (25, 656))]


def glyph(mono=False):
    """The drawn N as a TrueType glyph (quadratic curves, max error 1 unit)."""
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, max_err=1.0, reverse_direction=False)
    for op, *p in (MONO_OUTER if mono else OUTER):
        {'M': q.moveTo, 'L': q.lineTo, 'C': q.curveTo}[op](*p)
    q.closePath()
    return pen.glyph()


def redraw(font, mono, assemble):
    """Replace the N (and every glyph carrying its outline) in a dehinted base Regular or Mono Regular."""
    return handr.replace_letter(font, 'N', glyph(mono), mono, assemble)
