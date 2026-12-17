"""The serif of the lowercase (owner, 2026-12-15): the classic serif of the original n is the standard.

Measured on the released Regular n and redrawn cleanly (points only at corners and curve ends):

head (flag): a wedge on the left of the stem. Its top runs straight up from the tip to the stem's top right
    corner, which rises 12 above the x-height (the flag's overshoot); the tip is a short upright face 40 high,
    54 left of the stem; underneath, one curve runs from the tip back into the stem's left edge.
foot: a level slab 43 high on the baseline, 50 beyond the stem's outer side and 46 beyond its inner side
    (the n: outer = left of the left stem, right of the right stem), joined to the stem by a small round
    bracket (radius 18).

Points are listed in contour order (clockwise in y-up: down the right edge of a stem, up its left edge).
An earlier study with a level, Noto-like head serif (u n m h l) is kept in build/terminals/level-serif-2026-12-15/.
"""
W = 88            # lowercase stem
XH = 520          # x-height
OV = 12           # overshoot of the flag's peak and of the arches
T = 43            # foot slab height
R = 18            # foot bracket radius
TIP = 54          # flag tip, left of the stem (longer on the Mono i and l, shorter on the Mono m: same angle)
TIPH = 40         # height of the flag tip's upright face
SLOPE = 42        # the n's flag top rises this much over its 142-unit run (the angle of every flag)
ASC = 758         # peak of an ascender's flag (the ascender, 750, plus the flag's overshoot)
DROP = 45         # the curve under the flag meets the stem this far below the tip's bottom


def flag(sx, w=W, peak=XH + OV, tip=TIP):
    """Head serif of a stem whose left edge is sx: from the stem's left edge (going up) round the wedge
    to the stem's top right corner. The contour continues from (sx + w, peak)."""
    rise = round(SLOPE * (tip + w) / (TIP + W))   # one angle for every flag, long or short
    ty = peak - rise - TIPH               # bottom of the tip's upright face
    f = tip / TIP                         # the n's under-curve, scaled with the flag's length (n: f = 1)
    lo = ty - DROP * f                    # where the under-curve leaves the stem
    return [('L', (sx, lo)),
            ('C', (sx, lo + 20 * f), (sx - 29 * f, ty - 10 * f), (sx - tip, ty)),
            ('L', (sx - tip, ty + TIPH)),
            ('L', (sx + w, peak))]


def foot(sx, w=W, left=50, right=46, base=0):
    """As _foot, standing on y = base (the descender, -230, for p and q)."""
    return [(op, *[(x, y + base) for x, y in pts]) for op, *pts in _foot(sx, w, left, right)]


def _foot(sx, w=W, left=50, right=46):
    """Foot of a stem whose left edge is sx, entered going down its right edge, left going up its left
    edge. left/right: how far the slab runs beyond each side (0 = no slab on that side)."""
    ex = sx + w
    k = 0.45
    out = []
    if right:
        out += [('L', (ex, T + R)), ('C', (ex, T + R * k), (ex + R * k, T), (ex + R, T)),
                ('L', (ex + right, T)), ('L', (ex + right, 0))]
    else:
        out += [('L', (ex, 0))]
    if left:
        out += [('L', (sx - left, 0)), ('L', (sx - left, T)), ('L', (sx - R, T)),
                ('C', (sx - R * k, T), (sx, T + R * k), (sx, T + R))]
    else:
        out += [('L', (sx, 0))]
    return out


BALL = 51         # radius of the ball terminal (the a's, owner's choice 2026-12-15)
KB = 0.5523       # circle handles


def ball(cx, cy, sx=1, sy=1, r=BALL, swap=False, reverse=False):
    """The a's ball terminal, centre (cx, cy). The stroke's outer edge arrives at the ball's extreme on the
    side -sx (the a: its left, going down); the ball runs round to the opposite extreme, rises a little
    further and turns in to the stroke's inner edge at a corner J, where the contour continues.
    sx = -1 mirrors it left for right (the r), sy = -1 top for bottom (the j); swap exchanges x and y (the y's
    tail arrives at the ball's bottom); reverse runs it the other way, from J to the arrival point (the a)."""
    k = r * KB
    start = (-r, 0)
    pts = [((-r, -k), (-k, -r), (0, -r)), ((k, -r), (r, -k), (r, 0)),
           ((r, 32 / 3), (r - 3, 61 / 3), (r - 9, 29))]          # the last turn: one quadratic, as on the a
    if reverse:
        ends = [start] + [seg[2] for seg in pts]
        pts = [(seg[1], seg[0], ends[i]) for i, seg in reversed(list(enumerate(pts)))]
    f = (lambda x, y: (cx + sx * y, cy + sy * x)) if swap else (lambda x, y: (cx + sx * x, cy + sy * y))
    return [('C', *[f(x, y) for x, y in seg]) for seg in pts]
