"""Resolve any supported codepoint to a field: drawn glyphs, or decomposition-based composites."""
import unicodedata
import xcore as X

# per-codepoint overrides: replacement marks / anchors
SPECIAL = {}


def decomp(cp):
    """Return (base_cp, [mark cps]) if cp decomposes into supported parts, else None."""
    if cp in SPECIAL:
        return SPECIAL[cp]['parts']
    d = unicodedata.normalize('NFD', chr(cp))
    if len(d) < 2:
        return None
    base = ord(d[0])
    marks = [ord(c) for c in d[1:]]
    if base not in X.UNI or any(m not in X.MARKS for m in marks):
        return None
    return base, marks


def get(cp, p):
    if cp in X.UNI:
        return X.field(cp, p)
    d = decomp(cp)
    if d is None:
        raise KeyError(hex(cp))
    ov = SPECIAL.get(cp, {}).get('ov')
    return X.compose(d[0], d[1], p, ov)


def supported(cp):
    return cp in X.UNI or decomp(cp) is not None
