"""Small capitals of the proportional faces, drawn from the capitals (2026-12-06).

Each small capital is the capital drawing run with other weights, then reduced:
  - every horizontal width (stems, thick rounds, diagonals, serif reach) is raised by 1/SX and
    every vertical thickness (bars, serifs, thin of rounds) by 1/SY, so that after the reduction
    strokes stand a little under the capital's (SX_W, SY_W of it), a touch heavier than lowercase;
  - the drawing is then scaled by (SX, SY): height SC_H, a little wider than a plain reduction;
  - the sidebearings are set from the depth-limited white of each side, as the capitals' are.
SC[ch](p) -> (shape, lsb, ref, rsb) for the lowercase letter ch, like the drawings in uc.py.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402,F401
import latin  # noqa: E402
import uc  # noqa: E402
import bi_set  # noqa: E402
bi_set.install(uc.UC)                            # the Bold Italic's N W Z
from space import shape_edges  # noqa: E402

CAP_H = 700.0
SC_H = float(os.environ.get('SC_H', 560))
SY = SC_H / CAP_H
SX = float(os.environ.get('SC_SX', 0.90))
SX_W = float(os.environ.get('SC_XW', 0.96))     # stroke weight against the capital's, horizontal widths
SY_W = float(os.environ.get('SC_YW', 0.96))     # and vertical thicknesses
TRACK = float(os.environ.get('SC_TRACK', 12))   # sidebearing added to each side before the optical pass
BLEND = .65                                      # share of the optical correction that is applied
LIMIT = 28
ZONE = (0, SC_H, 70)                             # rows measured, depth of white counted
ROW = 10
ITALIC_OFFSET = -3                               # the shear pivots at y = 260, the small cap's middle is 280

SOURCE = {ch: uc.UC[ch.upper()] for ch in 'abcdefghijklmnopqrstuvwxyz'}
SOURCE['ı'] = uc.UC['I']
SOURCE['ȷ'] = uc.UC['J']
SOURCE.update({ch: latin.LATIN[cap] for ch, cap in zip('æœøđðþħłŋŧĳß', 'ÆŒØĐÐÞĦŁŊŦĲẞ')})
SYMMETRIC = set('ahimotuvwxyıo')
POINTED = set('atvwxyjıȷ')                       # diagonals and hooks: serif tips may sit at the line


class SmallC(uc.C):
    """Capital measures, with the weights raised so that the reduction lands on the weights wanted."""

    def __init__(self, p):
        super().__init__(p)
        fx, fy = SX_W / SX, SY_W / SY
        for name in ('S', 'O', 'hl', 'hr', 'thin'):
            setattr(self, name, getattr(self, name) * fx)
        for name in ('T', 'th', 'tt', 'k'):
            setattr(self, name, getattr(self, name) * fy)


def reduced(p, ch):
    saved = uc.C, latin.C
    uc.C = latin.C = SmallC
    try:
        shape, lsb, ref, rsb = SOURCE[ch](p)
    finally:
        uc.C, latin.C = saved
    return shape.mapped(lambda x, y: x * SX, lambda x, y: y * SY), lsb * SX + TRACK, ref * SX, rsb * SX + TRACK


def measure(edges):
    """(leftmost ink, rightmost ink, left depth, right depth) of the rows inside the small-cap zone."""
    y0, y1, depth = ZONE
    ax, ay, bx, by = edges.T
    lo, hi = [], []
    for y in np.arange(y0, y1, ROW) + ROW / 2 + .13:
        m = ((ay <= y) & (y < by)) | ((by <= y) & (y < ay))
        if m.any():
            xs = ax[m] + (y - ay[m]) * (bx[m] - ax[m]) / (by[m] - ay[m])
            lo.append(xs.min())
            hi.append(xs.max())
        else:
            lo.append(np.nan)
            hi.append(np.nan)
    lo, hi = np.array(lo), np.array(hi)
    zl, zr = np.nanmin(lo), np.nanmax(hi)
    dl = np.where(np.isfinite(lo), np.minimum(lo - zl, depth), depth).mean()
    dr = np.where(np.isfinite(hi), np.minimum(zr - hi, depth), depth).mean()
    return zl, zr, dl, dr


_cache = {}


def hand(p, ch):
    key = (p.style, ch)
    if key not in _cache:
        shape, lsb, ref, rsb = reduced(p, ch)
        _cache[key] = (shape, lsb, ref, rsb) + measure(shape_edges(shape))
    return _cache[key]


def small(p, ch):
    """(shape, lsb, ref, rsb) of the small capital of the lowercase letter ch."""
    shape, lsb, ref, rsb, zl, zr, dl, dr = hand(p, ch)
    hl, hr = lsb + zl, ref + rsb - zr                 # sidebearings from the ink, as drawn
    mdl = hand(p, 'h')
    tl, tr = mdl[1] + mdl[4] + mdl[6], mdl[2] + mdl[3] - mdl[5] + mdl[7]
    nl = hl + float(np.clip(BLEND * (tl - dl - hl), -LIMIT, LIMIT))
    nr = hr + float(np.clip(BLEND * (tr - dr - hr), -LIMIT, LIMIT))
    if ch in SYMMETRIC:
        d = ((nl - hl) + (nr - hr)) / 2
        nl, nr = hl + d, hr + d
    if ch in POINTED:
        nl, nr = max(nl, -4), max(nr, -4)
    else:
        nl, nr = max(nl, min(hl, 14)), max(nr, min(hr, 14))
    return shape, nl - zl, ref, zr + nr - ref


SC = {ch: (lambda p, ch=ch: small(p, ch)) for ch in SOURCE}
