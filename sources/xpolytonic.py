"""Polytonic Greek (U+1F00-1FFF) and the marks it needs: smooth and rough breathings, perispomeni
and iota subscript.

Unicode assignments: smooth breathing U+0313 (comma above, the Greek mark) and rough breathing U+0314
are drawn here; the turned comma above that Latvian g uses moved to U+0312 (xlatin, xcore). Perispomeni
U+0342 and iota subscript U+0345 are also drawn here. Spacing (non-combining) forms U+1FBD-1FFE are
left out.
"""
import unicodedata

import glyphs as G
import xcore as X
import xcompose
import xgreek  # noqa: F401  (Greek letters must be registered before the composites)

MARK_SMOOTH = 0x0313                 # Greek smooth breathing (see module docstring)
SKIP = {0x1FBD, 0x1FBF, 0x1FC0, 0x1FC1, 0x1FCD, 0x1FCE, 0x1FCF, 0x1FDD, 0x1FDE, 0x1FDF,
        0x1FED, 0x1FEE, 0x1FEF, 0x1FFD, 0x1FFE}
RANGES = [(0x0314, 0x0315), (0x0342, 0x0343), (0x0345, 0x0346),
          (0x1F00, 0x1FBD), (0x1FC2, 0x1FCD), (0x1FD0, 0x1FDD), (0x1FE0, 0x1FED), (0x1FF2, 0x1FFD)]


BREATHING_SCALE = 0.8     # a breathing is a small mark: the full comma stood taller than the capitals
BREATHING_DROP = -40      # its tail sits this far below the letter's top anchor (closer to the letter)


def m_smooth_greek(p, case=False):
    """Smooth breathing: a raised comma (head above, tail down to the left), scaled down."""
    c = G.g_comma(p, shoulder=(0.18 if p.bold else 0.1))
    b = X.bbox(c)
    c = X.scale(c, BREATHING_SCALE, 300, b[1], 300, BREATHING_DROP)
    return c


def m_rough_greek(p, case=False):
    """Rough breathing: the smooth breathing mirrored (tail down to the right)."""
    return X.mirror_x(m_smooth_greek(p, case))


def m_perispomeni(p, case=False):
    return X.m_tilde(p, case)


def m_iota_sub(p, case=False):
    """Iota subscript: a small iota hanging below the baseline, centred under the letter."""
    c = X.field(0x03B9, p)
    b = X.bbox(c)
    c = X.scale(c, 0.42, 300, b[3], 300, b[3])
    b = X.bbox(c)
    c = X.shift(c, 300 - (b[0] + b[2]) / 2, 0)
    b = X.bbox(c)
    return X.shift(c, 0, -4 - b[3])


X.MARKS[MARK_SMOOTH] = ('uni0313', 'top', m_smooth_greek)
X.MARKS[0x0314] = ('uni0314', 'top', m_rough_greek)
X.MARKS[0x0342] = ('uni0342', 'top', m_perispomeni)
X.MARKS[0x0345] = ('uni0345', 'bottom', m_iota_sub)

for _cp in range(0x1F00, 0x2000):
    if _cp in SKIP:
        continue
    _d = unicodedata.normalize('NFD', chr(_cp))
    if len(_d) < 2:
        continue
    _base = ord(_d[0])
    _marks = [ord(c) for c in _d[1:]]
    if _base not in X.UNI or any(m not in X.MARKS for m in _marks):
        continue
    xcompose.SPECIAL[_cp] = {'parts': (_base, _marks), 'ov': {}}


# U+1FBE GREEK PROSGEGRAMMENI is a spacing iota (its compatibility decomposition is U+03B9).
@X.reg(0x1FBE)
def g_prosgegrammeni(p):
    return X.field(0x03B9, p)
