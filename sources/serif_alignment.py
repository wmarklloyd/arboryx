"""Flat upper serif alignment for constructions with a prescribed top edge."""
from dataclasses import dataclass
import unicodedata


LOWERCASE = frozenset(map(ord, 'wxy'))
CAPITALS = frozenset(map(ord, 'WXYΦΨ'))
ROMAN_TEN = {0x2169: ord('X'), 0x2179: ord('x')}
SMALL = {0x02b7: 318, 0x02b8: 318, 0x02e3: 318, 0x2093: -150}


@dataclass(frozen=True)
class UpperSerif:
    height: int
    has_accents: bool


def upper_serif(codepoint, *, x_height, cap_height, small_embolden, fit_expansion=0):
    decomposed = unicodedata.normalize('NFD', chr(codepoint))
    base = ROMAN_TEN.get(codepoint, ord(decomposed[0]))
    if codepoint in SMALL:
        height = SMALL[codepoint] + 0.6 * x_height + small_embolden
    elif base in LOWERCASE:
        height = x_height
    elif base in CAPITALS:
        height = cap_height
    else:
        return None
    return UpperSerif(round(height) + fit_expansion, len(decomposed) > 1)


def fitted_body(glyph, spec):
    """Find the body at the specified alignment, excluding detached marks."""
    candidates = []
    start = 0
    for end in getattr(glyph, 'endPtsOfContours', []):
        ys = [y for _, y in glyph.coordinates[start:end+1]]
        if min(ys) <= spec.height-80 and spec.height-1 <= max(ys) <= spec.height+12:
            candidates.append(range(start, end+1))
        start = end+1
    if len(candidates) != 1:
        raise ValueError(f'Expected one serif body at {spec.height}, found {len(candidates)}')
    return candidates[0]


def align_fitted_serif(glyph, spec):
    """Constrain fitted extrema and controls after curve fitting and rounding."""
    if spec is None:
        return ()
    touched = []
    for index in fitted_body(glyph, spec):
        x, y = glyph.coordinates[index]
        if y > spec.height:
            glyph.coordinates[index] = (x, spec.height)
            touched.append(index)
    return tuple(touched)
