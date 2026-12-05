"""The 573-unit cell of Jaspera Mono.

The mono glyphs are drawn in a 600-unit cell centred on x = 300. The built font uses a 573-unit
advance (the same as Noto Serif Mono) with letters that fill the cell, so every glyph is mapped

    x' = dc + (x - dc) * a + tx

where dc is the centre of its ink, a <= 1 narrows it and tx moves it:

* ordinary glyphs keep their optical offset from the cell centre (tx = -13.5) and their width, so the
  sidebearings shrink by the same 27 units the cell does;
* a glyph whose ink would leave less than MIN_SB on a side is narrowed about its centre to fit,
  and the stems are thickened back by half the lost width per side (as `xprop.widen` does for the
  capitals of the proportional family): W V M m w A and a few dozen symbols;
* box drawing, blocks and the em dashes must still tile cell to cell: they are scaled by 573/600 about
  x = 0, so their ends still meet the cell edges.

The map is applied to the field before tracing (only when a < 1) and to the GPOS anchors.
"""
import numpy as np
from scipy.ndimage import minimum_filter1d

import xcore as X
import engine as E

ADV = 573                    # advance of every spacing glyph in Jaspera Mono
OLD = 600                    # the drawing cell
MIN_SB = 22                  # smallest sidebearing a narrowed letter is given (Noto Serif Mono: 18-30)
SHIFT = ADV / 2 - OLD / 2    # -13.5: the cell centre moves by this much

CELL_RANGES = [(0x2500, 0x25A0)]          # box drawing and block elements
CELL_SET = {0x2014, 0x2015, 0x2E3A, 0x2E3B}   # em dashes: line glyphs that run cell to cell


def is_cell(cp):
    return cp in CELL_SET or any(a <= cp < b for a, b in CELL_RANGES)


def plan(cp, p, f):
    """(a, dc, tx) for glyph `cp` whose (italic-final) field is `f`: x' = dc + (x - dc) * a + tx."""
    if is_cell(cp):
        # scale about x = 0: x' = a*x, so with dc = 0: x' = 0 + x*a + 0
        return ADV / OLD, 0.0, 0.0
    b = X.bbox(f)
    if b is None:
        return 1.0, 300.0, SHIFT
    x0, x1 = b[0], b[2]
    w = x1 - x0 + E.STEP
    dc = (x0 + x1) / 2
    limit = ADV - 2 * MIN_SB
    a = min(1.0, limit / w)
    tx = SHIFT
    lo = dc + (x0 - dc) * a + tx
    hi = dc + (x1 - dc) * a + tx
    if lo < MIN_SB:
        tx += MIN_SB - lo
    elif hi > ADV - MIN_SB:
        tx -= hi - (ADV - MIN_SB)
    return a, dc, tx


def apply(cp, p, f):
    """(field narrowed about its ink centre, (a, dc, tx)). The translation `tx` is NOT applied to the
    field (it is applied to the outline when tracing, so nothing can wrap round the grid edge).

    Fit the restored field, not only the horizontally resampled field: stem restoration can grow the
    ink after `plan()` has measured it. Recalculate the final bounds before placing the outline and
    transforming its anchors.
    """
    a, dc, tx = plan(cp, p, f)
    if a >= 0.9995:
        return f, (a, dc, tx)

    def scaled_restored(scale):
        g = X.resample(f, scale, 1.0, dc, 0, dc, 0)
        if not is_cell(cp):
            stem = p.S if chr(cp).islower() else p.SC
            e = int(round((1 - scale) * stem / 2))
            if e >= 1:
                g = minimum_filter1d(g, size=2 * int(round(e / E.STEP)) + 1, axis=1)
        return g

    g = scaled_restored(a)
    if not is_cell(cp):
        limit = ADV - 2 * MIN_SB
        original_width = max(1.0, X.bbox(f)[2] - X.bbox(f)[0] + E.STEP)
        # A conservative secant-like correction converges in a few passes while accounting for the
        # width added back by the horizontal stroke-restoration filter. Keep each step bounded so
        # quantized raster bounds cannot trigger a large jump in a narrow or irregular glyph.
        for _ in range(8):
            b = X.bbox(g)
            width = b[2] - b[0] + E.STEP
            excess = width - limit
            if excess <= 0.01:
                break
            next_a = max(0.0, a - excess / (0.85 * original_width))
            if next_a >= a - 1e-6:
                break
            a = next_a
            g = scaled_restored(a)

        b = X.bbox(g)
        lo = b[0] + SHIFT
        hi = b[2] + SHIFT
        tx = SHIFT
        if lo < MIN_SB:
            tx += MIN_SB - lo
        elif hi > ADV - MIN_SB:
            tx -= hi - (ADV - MIN_SB)
    return g.astype(np.float32), (a, dc, tx)


def anchor(x, nmap):
    a, dc, tx = nmap
    return dc + (x - dc) * a + tx
