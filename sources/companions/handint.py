"""The double integral U+222C (∬) drawn by hand (2026-12-14), for the Regular draft.

One integral sign is one closed outline: a slanted stem with a ball hook at the foot (bottom left) and a
ball hook at the head (top right). The two signs are the same outline, the second moved right. Drawn at
the scale of the traced base's ∬ (cap height 700, descent to -275, overall 53 to 507), then narrowed
horizontally so both signs fit the 560 advance.
"""
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

SX = 0.6                 # horizontal scale of one sign
SIGN = [                 # one sign, drawn as moveTo, lines and cubic curves
    ('M', (140, -160)),
    ('L', (248, 700)),
    ('C', (262, 760), (290, 812), (330, 835)),           # head: top of the stem's curl
    ('C', (362, 852), (398, 826), (392, 790)),           # head ball, right
    ('C', (388, 758), (364, 742), (338, 736)),
    ('C', (360, 724), (340, 712), (336, 700)),           # inner corner of the head
    ('L', (228, -160)),
    ('C', (226, -222), (196, -275), (160, -275)),        # foot: bottom of the curl
    ('C', (118, -275), (72, -250), (62, -205)),          # foot ball, left
    ('C', (72, -180), (92, -162), (116, -158)),
    ('L', (140, -160)),
]


def _place(p, dx):
    if p is None:
        return None
    return (round(p[0] * SX + dx), p[1])


def _sign(dx):
    out = []
    for seg in SIGN:
        out.append((seg[0],) + tuple(_place(p, dx) for p in seg[1:]))
    return out


def glyph():
    """The double integral as a TrueType glyph (quadratic curves, max error 1 unit)."""
    pen = TTGlyphPen(None)
    q = Cu2QuPen(pen, max_err=1.0, reverse_direction=False)
    for dx in (3, 290):
        for op, *p in _sign(dx):
            {'M': q.moveTo, 'L': q.lineTo, 'C': q.curveTo}[op](*p)
        q.closePath()
    return pen.glyph()
