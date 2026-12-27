"""The tail of the lowercase y (owner, 2026-12-26: Georgia and Times New Roman as guides for the shape, "that will do").

The outer edge leaves the diagonal just under the crotch and sweeps down in one curve; the ball grows out of its end, round
underneath, about the size of the j's. The tail stops at 180 below the line, shorter than the g's (owner, 2026-12-26). Used by handlc._y (both Regulars), bi_soft.y (Bold, Italic) and bi_set._y (Bold Italic);
the letters as approved are pinned in agreed.json, bi_set.json and bi_set_mono.json.
All coordinates are upright; `segments` is the outline from the outer edge round the ball to the inner edge."""
import math

START = 20                                  # where the outer edge leaves the diagonal
NECK, UNDER = 42, 250                       # the ball: where its neck leaves it, where the sweep's underside joins it
# r: ball radius; left: from the outer edge's place on the baseline to the ball's left side; arm: thickness of the sweep at the
# ball; bot: lowest point; ins: where the inner edge leaves its straight line
FORM = {
    ('R', False): dict(r=51, left=-251, arm=48, bot=-180, ins=35),
    ('R', True): dict(r=51, left=-251, arm=48, bot=-180, ins=35),
    ('B', False): dict(r=65, left=-299, arm=62, bot=-180, ins=20),
    ('B', True): dict(r=63, left=-300, arm=62, bot=-180, ins=20),
    ('I', False): dict(r=48, left=-257, arm=44, bot=-180, ins=20),
    ('I', True): dict(r=48, left=-257, arm=44, bot=-180, ins=20),
    ('BI', False): dict(r=62, left=-288, arm=60, bot=-180, ins=10),
    ('BI', True): dict(r=62, left=-288, arm=60, bot=-180, ins=10),
}


def _meet(p, d, q, e):
    det = d[0] * -e[1] + e[0] * d[1]
    t = ((q[0] - p[0]) * -e[1] + e[0] * (q[1] - p[1])) / det
    return p[0] + t * d[0], p[1] + t * d[1]


def _curve(p, d, q, e, k, k2):
    """A cubic from p along d to q along e; k, k2: how far its handles go towards the meeting point of the tangents."""
    m = _meet(p, d, q, e)
    return (p[0] + (m[0] - p[0]) * k, p[1] + (m[1] - p[1]) * k, q[0] + (m[0] - q[0]) * k2, q[1] + (m[1] - q[1]) * k2, *q)


def segments(outer, inner, style, mono=False):
    """outer, inner: two points each (upper, lower) on the straight edges of the thin stroke."""
    o = FORM[style, bool(mono)]
    r, bot = o['r'], o['bot']
    (ax, ay), (bx, by) = outer
    d = (bx - ax) / (ay - by), -1
    (cx_, cy_), (ex, ey) = inner
    e = (ex - cx_) / (cy_ - ey), -1
    s = ax + d[0] * (ay - START), START
    i = cx_ + e[0] * (cy_ - o['ins']), o['ins']
    cx, cy = ax + d[0] * ay + o['left'] + r, bot + r + 2
    low, floor = (cx + 14, bot), bot + o['arm'] + 10

    def at(a):
        a = math.radians(a)
        return (cx + r * math.cos(a), cy + r * math.sin(a)), (math.sin(a), -math.cos(a))

    q, t = at(UNDER)
    out = [s, _curve(s, d, low, (-1, 0), .60, .62), _curve(low, (-1, 0), q, t, .6, .6)]
    for a, b in ((UNDER, 180), (180, 90), (90, NECK)):                  # round the ball
        h = 4 / 3 * math.tan(math.radians(a - b) / 4) * r
        (p0, t0), (p1, t1) = at(a), at(b)
        out.append((p0[0] + h * t0[0], p0[1] + h * t0[1], p1[0] - h * t1[0], p1[1] - h * t1[1], *p1))
    n, t = at(NECK)
    f = _meet(n, t, (0, floor), (1, 0))[0] + .14 * r, floor
    return out + [_curve(n, t, f, (1, 0), .55, .6), _curve(f, (1, 0), i, (-e[0], 1), .62, .52)]
