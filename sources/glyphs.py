"""Arboryx Mono glyph designs (original drawings, parametric).

Grid: 1000 UPM, every glyph advances 600 units. Proportions follow the
lessons of Go Mono / Lucida Typewriter (generous width, tall x-height, open
counters); detailing follows the transitional book faces (Georgia, Noto Serif):
modulated strokes with near-vertical stress, bracketed serifs, ball terminals.
"""
import math
import numpy as np
import engine as E
from engine import (rect, circle, ellipse, halfplane, poly, line, U, I, D, SU, SD,
                    Pen, stroke, stroke_end, ellipse_point, wedge, empty, bezier_path, _bez,
                    keep_right, keep_left, keep_above, keep_below)
import xfigures

GLYPHS = {}


def glyph(*chars):
    def deco(fn):
        for c in chars:
            GLYPHS[c] = fn
        return fn
    return deco


class P:
    def __init__(self, bold=False, italic=False, prop=False):
        self.bold = b = bold
        self.italic = italic
        self.prop = prop                     # proportional family (Arboryx) instead of Arboryx Mono
        self.slant = 10.0 if italic else 0.0   # degrees; italics are designed upright, sheared last
        self.tan = math.tan(math.radians(self.slant))
        self.W = 600
        self.xh = 520
        self.cap = 700
        self.asc = 750
        self.desc = -230
        self.o = 12                      # overshoot
        self.S = 134 if b else 88        # lowercase stem
        self.SC = 142 if b else 94       # uppercase stem
        if italic:
            # slanted stems cannot snap to whole pixels the way upright ones do, so at terminal
            # sizes they render greyer: a little more weight keeps comments as dark as code
            k = 1.03 if b else 1.05
            self.S, self.SC = self.S * k, self.SC * k
        # Terminal-size contrast (docs/terminal-design-research.md): thin strokes, bars, hairline
        # diagonals and serifs stay above ~0.5 px at 12 px, so they read as strokes, not grey haze.
        self.T = 54 if b else 44         # serif thickness
        self.C = 72 if b else 54         # thin of curves
        # bars and hairlines at screen contrast: bars about two-thirds of the stem, hairline
        # diagonals about 60 %, so crossbars and thin diagonals do not fall to half the stem's
        # pixel weight at 16-20 px (stems round up to 2 px while light bars stay at 1)
        self.Hb = 94 if b else 64        # bars
        self.HC = 82 if b else 58        # hairline diagonals / thin stems
        self.OP = 104 if b else 68       # operators & punctuation strokes
        self.k = 26 if b else 22         # bracket radius
        self.ma = 290                    # math axis
        self.pen = Pen(self.S, self.C, angle=10, power=1.5)
        self.penU = Pen(self.SC, self.C + 2, angle=10, power=1.5)
        self.ball = (0.54 if b else 0.60) * self.S
        self.dot = (0.60 if b else 0.66) * self.S
        self.dn = 0.80 if b else 1.0     # density relief for busy glyphs in bold
        self.rnd = 1.04 if b else 1.07   # optical weight gain for round strokes


# ------------------------------------------------------------------ helpers
def foot(p, x0, x1, y=0, top=False, t=None):
    t = p.T if t is None else t
    if top:
        return rect(x0, y - t, x1, y, r=2)
    return rect(x0, y, x1, y + t, r=2)


def bracket(p, f, *serifs, k=None):
    """Join serifs to the stems with a bracket of radius k. engine.SUF, not SU: SU also bulges the outer face a
    serif shares with its stem (the cap line, the baseline) by k/4, which left humps in the traced Regulars."""
    for s in serifs:
        f = E.SUF(f, s, p.k if k is None else k)
    return f


def flag(p, sl, sr, ytop, L, rise=8, drop=34):
    """Lowercase head serif on the left of stem [sl, sr]. Returns (flag, stem cut)."""
    t = p.T
    P1 = (sl - L, ytop - drop)
    P2 = (sl - L, ytop - drop - t * 0.92)
    P3 = (sr - 4, ytop - drop - t - 60)
    P4 = (sr, ytop + rise)
    f = poly([P2, P3, P4, P1])
    cut = halfplane(P4[0], P4[1], P1[0], P1[1])
    return f, cut


def stem_with_flag(p, sl, sr, y0, ytop, L, rise=8, drop=34):
    fl, cut = flag(p, sl, sr, ytop, L, rise, drop)
    st = I(rect(sl, y0, sr, ytop + 40), cut)
    # the smooth union brackets the serif's underside; along the shared top edge it would bulge,
    # so the top stays the straight, sharp cut (Dwiggins: crisp outside, soft inside)
    return I(SU(st, fl, p.k * 0.8), cut, keep_left(sr))


def ring(cx, cy, rx, ry, thx, thy, n=2.1, rot=8.0):
    return D(ellipse(cx, cy, rx, ry, n), ellipse(cx, cy, rx - thx, ry - thy, n, rot))


def dbowl(xl, y0, y1, xr, thx, tht, thb, rx=None, n=2.3):
    """D-shaped bowl: flat on the left at xl, round on the right reaching xr."""
    h = (y1 - y0) / 2
    cy = (y0 + y1) / 2
    rx = min(xr - xl, h * 1.02) if rx is None else rx
    xc = xr - rx
    outer = U(I(ellipse(xc, cy, rx, h, n), keep_right(xc)), rect(xl, y0, xc + 1, y1))
    hi = h - (tht + thb) / 2
    cyi = (y0 + thb + y1 - tht) / 2
    inner = U(I(ellipse(xc, cyi, rx - thx, hi, n, 6), keep_right(xc)),
              rect(xl - 60, y0 + thb, xc + 1, y1 - tht))
    return D(outer, inner)


def diag(x0, y0, x1, y1, w, ylo=None, yhi=None):
    """Diagonal stroke extended past its ends and clipped horizontally."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ex, ey = dx / L * 80, dy / L * 80
    f = line(x0 - ex, y0 - ey, x1 + ex, y1 + ey, w)
    lo = min(y0, y1) if ylo is None else ylo
    hi = max(y0, y1) if yhi is None else yhi
    return I(f, keep_above(lo), keep_below(hi))


def dgw(x0, y0, x1, y1, wh):
    """Perpendicular stroke width so that the horizontal section = wh."""
    a = math.atan2(abs(x1 - x0), abs(y1 - y0))
    return wh * math.cos(a)


def hook_with_ball(p, nodes, widths, pen=None, R=None, drop=0.45, dx=0.0):
    """Stroke ending in a ball terminal. The ball sits on the inside of the hook's curve with its
    outer edge flush with the stroke's outer edge, and is pulled back over the stroke's end, so the
    square end of the stroke is swallowed and stroke and ball read as one teardrop. (`drop`/`dx`
    only apply where the stroke ends straight and there is no inside.)"""
    pen = p.pen if pen is None else pen
    s = stroke(nodes, pen, widths=widths)
    (ex, ey), u = stroke_end(nodes)
    R = p.ball if R is None else R
    we = widths[-1] if widths[-1] is not None else pen.width(math.degrees(math.atan2(u[1], u[0])))
    seg = bezier_path(nodes)[-1]
    _, der = _bez(seg, [0.6])
    u0 = der[0] / np.linalg.norm(der[0])
    turn = u0[0] * u[1] - u0[1] * u[0]                # >0: the hook turns left (counter-clockwise)
    if abs(turn) < 0.02:
        b = circle(ex + dx, ey - R * drop, R)
    else:
        nx, ny = (-u[1], u[0]) if turn > 0 else (u[1], -u[0])   # towards the inside of the curve
        # centre on the stroke's end, flush with its outer edge: the end cap's corners then lie
        # inside the ball (pulling the ball back along the stroke would let the outer corner show)
        off = R - we / 2 + 1
        b = circle(ex + nx * off - u[0] * R * 0.08, ey + ny * off - u[1] * R * 0.08, R)
    return SU(s, b, p.k * 1.1)


def open_ink(f, r):
    """Morphological opening of the ink with a disc of radius r: removes spurs and rounds convex
    corners tighter than r (the folded inside of a heavy turn), leaves broad curves untouched."""
    from scipy.ndimage import binary_opening
    ink = f < 0
    kept = binary_opening(ink, structure=_disc(r))
    return _rebuild(f, kept, ink & ~kept)


def _rebuild(f, ink, changed):
    """Field for the new ink mask: exact where nothing changed, a Euclidean distance (to pixel
    edges) within a few units of the changed pixels, so the outline stays smooth there."""
    from scipy.ndimage import distance_transform_edt, binary_dilation
    if not changed.any():
        return f
    sd = np.where(ink, -distance_transform_edt(ink), distance_transform_edt(~ink)) 
    sd = (sd - np.sign(sd) * 0.5) * E.STEP
    # a narrow band: the pixel-quantised distance is only accurate to about a pixel, and a wide band
    # of it makes the traced outline stair-step (30% more points per glyph)
    near = binary_dilation(changed, iterations=max(1, round(4 / E.STEP)))
    g = f.copy()
    g[near] = sd[near]
    return g


def _disc(r):
    n = int(math.ceil(r / E.STEP))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    return (xx * E.STEP) ** 2 + (yy * E.STEP) ** 2 <= r * r


def close_ink(f, r):
    """Morphological closing of the ink with a disc: white corners tighter than r are rounded to r,
    gaps narrower than 2r filled."""
    from scipy.ndimage import binary_closing
    ink = f < 0
    pad = int(math.ceil(r / E.STEP)) + 2
    big = np.pad(ink, pad)
    closed = binary_closing(big, structure=_disc(r))[pad:-pad, pad:-pad]
    return _rebuild(f, closed, closed & ~ink)


def clean_field(f, r=3, hole=400):
    """Last step before tracing (every glyph): fill enclosed white specks smaller than `hole` square
    units, and close slits and notches narrower than 2r units. Such features are invisible below
    ~170 ppem and are never designed; at text sizes they only make the rasteriser and the hinting
    stumble (a speck can switch a pixel off; a slit splits a stem's edge)."""
    if E.STEP != 1:
        from resolution_cleanup import cleanup
        return cleanup(f, E.STEP, r, hole)
    from scipy.ndimage import label
    ink = f < 0
    if not ink.any():
        return f
    lab, n = label(~ink)
    new = ink.copy()
    if n > 1:
        sizes = np.bincount(lab.ravel())
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
        for k in range(1, n + 1):
            if k not in edge and sizes[k] < hole:
                new |= lab == k
    # close each ink piece on its own, so gaps between a letter and its accent are left alone
    from scipy.ndimage import binary_closing, find_objects
    plab, pn = label(new)
    D_ = _disc(r)
    closed = new.copy()
    for k, sl in enumerate(find_objects(plab), 1):
        y0, y1 = max(sl[0].start - r - 2, 0), sl[0].stop + r + 2
        x0, x1 = max(sl[1].start - r - 2, 0), sl[1].stop + r + 2
        part = plab[y0:y1, x0:x1] == k
        pad = r + 2
        c = binary_closing(np.pad(part, pad), structure=D_)[pad:-pad, pad:-pad]
        closed[y0:y1, x0:x1] |= c
    return _rebuild(f, closed, closed & ~ink)


def close_slivers(f, r=2):
    """Fill hairline gaps (narrower than ~2r units): where a heavy pen stroke folds in a tight turn,
    or where heavy strokes meet at a junction, the union can leave a sliver of white. Far below
    anything visible; keeps the outline clean."""
    from scipy.ndimage import binary_closing
    ink = f < 0
    n = int(round(r / E.STEP))
    closed = binary_closing(ink, structure=np.ones((2 * n + 1, 2 * n + 1), bool))
    g = f.copy()
    g[closed & ~ink] = -0.5
    return g


def mirror(f):
    """Mirror a field horizontally about x=300 (grid is symmetric about 300)."""
    return f[:, ::-1].copy()


def rot180(f, shift_y=0):
    """Rotate 180 deg about (300, 340), then shift up by shift_y units."""
    g = f[::-1, ::-1].copy()
    if shift_y:
        g = np.roll(g, int(round(shift_y / E.STEP)), axis=0)
    return g


# ------------------------------------------------------------------ edge-defined straight strokes
class HS:
    """Straight stroke described by its LEFT edge x = x0 + (y - y0) * t and horizontal width wh.
    Lets vertices be built the way a designer places them: from the outer edges."""

    def __init__(self, x0, y0, t, wh):
        self.x0, self.y0, self.t, self.wh = x0, y0, t, wh

    def xl(self, y):
        return self.x0 + (y - self.y0) * self.t

    def xr(self, y):
        return self.xl(y) + self.wh

    @staticmethod
    def by_left(A, B, w):
        t = (B[0] - A[0]) / (B[1] - A[1])
        return HS(A[0], A[1], t, w * math.sqrt(1 + t * t))

    @staticmethod
    def by_right(A, B, w):
        t = (B[0] - A[0]) / (B[1] - A[1])
        wh = w * math.sqrt(1 + t * t)
        return HS(A[0] - wh, A[1], t, wh)

    @staticmethod
    def by_lr(L, R, w):
        """Left edge passes L, right edge passes R (different heights), perpendicular width w."""
        dy = R[1] - L[1]
        lo, hi = -5.0, 5.0
        for _ in range(80):
            t = (lo + hi) / 2
            val = L[0] + dy * t + w * math.sqrt(1 + t * t) - R[0]
            # val increases with t when dy > 0
            if (val > 0) == (dy > 0):
                hi = t
            else:
                lo = t
        t = (lo + hi) / 2
        return HS(L[0], L[1], t, w * math.sqrt(1 + t * t))

    def field(self, ylo=-600, yhi=1400):
        return poly([(self.xl(ylo), ylo), (self.xr(ylo), ylo), (self.xr(yhi), yhi), (self.xl(yhi), yhi)])

    def right_of_left_edge(self):
        return halfplane(self.xl(1400), 1400, self.xl(-600), -600)

    def left_of_right_edge(self):
        return halfplane(self.xr(-600), -600, self.xr(1400), 1400)


def vee(p, top, bot, xl, xr, xv, wl, wr, flat):
    """Pointed V from outer edges: left arm's left edge (xl,top)->(xv-flat/2,bot), right arm's
    right edge (xr,top)->(xv+flat/2,bot). Returns (field, left arm, right arm)."""
    L = HS.by_left((xl, top), (xv - flat / 2, bot), wl)
    R = HS.by_right((xr, top), (xv + flat / 2, bot), wr)
    f = U(I(L.field(), R.left_of_right_edge()), I(R.field(), L.right_of_left_edge()))
    return I(f, keep_above(bot), keep_below(top)), L, R


# ------------------------------------------------------------------ lowercase
def n_arch(p, sl, sr, rl, rr, top_x=None, spring=190, shoulder=220, xh=None, tens=1.0,
           spring_dir=62, pen=None, wjoin=None, end_weight_factor=1.0, top_weight_factor=1.0):
    xh = p.xh if xh is None else xh
    pen = p.pen if pen is None else pen
    wt = pen.width(0) + 6
    top_x = (sl + rr) / 2 + 22 if top_x is None else top_x
    rc = (rl + rr) / 2
    nodes = [((sl + sr) / 2, xh - spring, spring_dir, {'t': tens}),
             (top_x, xh + p.o - wt / 2, 0, {'t': tens}),
             (rc, xh - shoulder, -90, {'t': tens})]
    return stroke(nodes, pen, widths=[p.C * 0.62 if wjoin is None else wjoin, wt * top_weight_factor, (rr - rl) * end_weight_factor])


def n_like(p, asc=False, h_variant=False, h_end_weight_factor=1.0, shoulder_factor=1.0, top_weight_factor=1.0):
    S = p.S
    sl, sr = 98, 98 + S
    rr = 502
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 0, (p.asc if asc else p.xh + 4), 54)
    right = rect(rl, 0, rr, p.xh - 210)
    shoulder = (238 if p.bold else 220) * shoulder_factor
    tension = 1.12 if h_variant and p.italic else 1.0
    arch = n_arch(p, sl, sr, rl, rr, shoulder=shoulder, tens=tension,
                  end_weight_factor=h_end_weight_factor if h_variant else 1.0, top_weight_factor=top_weight_factor)
    f = close_ink(U(left, arch, right), 4)              # no slit in the crotch where the arch springs
    return I(bracket(p, f, foot(p, sl - 50, sr + 46), foot(p, rl - 46, rr + 50)),
             keep_above(0))


@glyph('n')
def g_n(p, shoulder_factor=1.0, top_weight_factor=None):
    if top_weight_factor is None:
        top_weight_factor = 0.85 if p.bold else 1.0
    return n_like(p, shoulder_factor=shoulder_factor, top_weight_factor=top_weight_factor)


@glyph('h')
def g_h(p, end_weight_factor=1.0, shoulder_factor=1.0):
    return n_like(p, asc=True, h_variant=True, h_end_weight_factor=end_weight_factor,
                   shoulder_factor=shoulder_factor)


@glyph('m')
def g_m(p):
    S = p.S * (0.78 if p.bold else 0.83)
    sl, sr = 62, 62 + S
    rr = 540
    rl = rr - S
    mc = (sr + rl) / 2 + 1                  # equal counters (the right one a hair wider, as the eye wants)
    ml, mr = mc - S / 2, mc + S / 2
    pen = Pen(S, p.C * 0.86, angle=10, power=1.5)
    left = stem_with_flag(p, sl, sr, 0, p.xh + 4, 34)
    kw = dict(spring=150, shoulder=172, tens=1.16, spring_dir=70, pen=pen, wjoin=p.C * 0.55)
    a1 = n_arch(p, sl, sr, ml, mr, top_x=(sl + mr) / 2 + 14, **kw)
    a2 = n_arch(p, ml, mr, rl, rr, top_x=(ml + rr) / 2 + 14, **kw)
    mid = rect(ml, 0, mr, p.xh - 165)
    right = rect(rl, 0, rr, p.xh - 165)
    f = close_ink(U(left, a1, a2, mid, right), 4)
    return I(bracket(p, f, foot(p, sl - 30, sr + 24), foot(p, ml - 24, mr + 24),
                     foot(p, rl - 24, rr + 30)), keep_above(0))


def r_arm(p, sl, sr, return_factor=1.0):
    """The r's arm is the n's arch cut short: it springs from the stem where the n's does, rounds
    over the same shoulder, and turns down into a ball terminal (no flat top, no separate blob)."""
    wt = p.pen.width(0) + 6
    c = (sl + sr) / 2
    nodes = [(c, p.xh - 190, 62), (c + 138, p.xh + p.o - wt / 2, 0), (c + 256, p.xh - 82, -70)]
    end_weight = p.C * (0.95 if p.bold else 1.1) * return_factor
    return hook_with_ball(p, nodes, [p.C * 0.62, wt, end_weight],
                          R=p.ball * (0.84 if p.bold else 0.9))


@glyph('r')
def g_r(p, return_factor=1.0):
    # Terminal r: the stem sits nearer the middle of the cell and the foot is centred under it, so
    # arm and foot balance. A foot running out to the right reads as a crossbar (Γ on a slab) at
    # 11-14 px.
    S = p.S
    sl = 196
    sr = sl + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 58)
    f = U(st, r_arm(p, sl, sr, return_factor=return_factor))
    return I(bracket(p, f, foot(p, sl - 96, sr + 96)), keep_above(0))


@glyph('u')
def g_u(p, bowl_end_factor=0.62):
    S = p.S
    sl, sr = 98, 98 + S
    rr = 502
    rl = rr - S
    left = stem_with_flag(p, sl, sr, 226, p.xh + 4, 54)
    right = stem_with_flag(p, rl, rr, 0, p.xh + 4, 54)
    f = U(left, right, u_bowl(p, sl, sr, rl, rr, join_y=p.xh * 0.50, join_angle=70,
                              end_factor=bowl_end_factor))
    return bracket(p, f, foot(p, rl - 8, rr + 40))


def u_bowl(p, sl, sr, rl, rr, join_y=None, join_angle=64, end_factor=0.62):
    """The u's bowl: the n's arch turned over. The left stem flows down into the bowl; the lowest
    point sits a little left of centre (the bowl is asymmetric, as in the best book faces); the
    stroke rises into the right stem as a hairline high enough (~0.45 x-height) to leave a clean
    crotch above the foot -- a low join fills with the foot's bracket."""
    wb = p.pen.width(0) + 6
    S = p.S
    lc, rc = (sl + sr) / 2, (rl + rr) / 2
    bx = sl + (rr - sl) * 0.43
    join_y = p.xh * 0.45 if join_y is None else join_y
    return stroke([(lc, 236, -90), (bx, -p.o + wb / 2, 0), (rc, join_y, join_angle)],
                  p.pen, widths=[S, wb, p.C * end_factor])


@glyph('o')
def g_o(p, counter_factor=1.0):
    side = p.S * p.rnd * (0.89 if p.bold else 1.0)
    return ring(300, p.xh / 2, 212, p.xh / 2 + p.o, side / counter_factor,
                p.C / counter_factor, rot=0)


def c_stroke(p, cx, top, bot, left, right_top, right_bot, pen=None, S=None, beak=False,
             ball=True, top_end_y=None, bot_end_y=None, ball_scale=1.0,
             top_turn_factor=1.0):
    pen = p.pen if pen is None else pen
    S = p.S if S is None else S
    wt = (pen.width(0) + 4) * (0.90 if p.bold and beak else 1.0)
    te = (top - 105) if top_end_y is None else top_end_y
    be = (bot + 100) if bot_end_y is None else bot_end_y
    nodes = [(right_top, te, 104 if not beak else 90),
             (cx, top - wt / 2, 180),
             (left + S / 2, (top + bot) / 2, -90),
             (cx + 6, bot + wt / 2, 0),
             (right_bot, be, 44)]
    widths = [p.C if not beak else S * 0.62, wt * top_turn_factor, S, wt, p.C * 1.05]
    f = stroke(nodes, pen, widths=widths)
    if ball:
        R = p.ball * ball_scale
        f = SU(f, circle(right_top - 16, te - R * 0.28, R), p.k * 0.9)
    return f


@glyph('c')
def g_c(p):
    return c_stroke(p, 318, p.xh + p.o, -p.o, 96, 470, 496, S=p.S * p.rnd,
                    ball_scale=0.90 if p.bold else 1.0)


def bold_e(p, bar_weight_factor=1.0):
    """Bold e. The weights follow the Bold o; the eye is an arch whose sides meet the bar upright; the
    lower right is one pen stroke that thins into the terminal."""
    cx, cy = 300, p.xh / 2
    rx, ry, n = 212, p.xh / 2 + p.o, 2.15
    side, top, bot, yb = 122, 72, 76, 247
    bw = 63 * bar_weight_factor
    outer = ellipse(cx, cy, rx, ry, n)
    ey = yb + bw - 14
    eye = I(ellipse(cx + 3, ey, rx - side, p.xh + p.o - top - ey, 2.2), keep_above(yb + bw))
    low = I(ellipse(cx + 2, yb + 6, rx - side, yb + 6 - (-p.o + bot), n), keep_below(yb))
    upper = I(D(outer, eye), keep_above(yb))
    floor = U(low, rect(cx + 2, -p.o + bot, cx + 120, yb))     # counter floor runs on, level, under the tail
    left = I(D(outer, floor), keep_left(cx + 40), keep_below(yb + 1))
    tail = stroke([(cx + 4, -p.o + bot / 2, 0), (492, 142, 58)], p.pen, widths=[bot, 44])
    bar = I(rect(cx - rx + 40, yb, cx + rx + 20, yb + bw), outer)
    return U(upper, left, tail, bar)


@glyph('e')
def g_e(p, upper_eye_open=None, bar_weight_factor=1.0):
    if p.bold:
        return bold_e(p, bar_weight_factor)
    if upper_eye_open is None:
        # Open the shared Bold e eye without changing the outer bowl or the baseline fit.
        upper_eye_open = (32 if p.italic else 24) if p.bold else 0
    cx, cy = 300, p.xh / 2
    rx, ry = 212, p.xh / 2 + p.o
    yb = 250 if p.bold else 262
    bar_weight = p.C * (0.82 if p.bold and p.italic else 0.90 if p.bold else 1.05) * bar_weight_factor
    if upper_eye_open > 0:
        inner = ellipse(cx, cy, rx - p.S * p.rnd, ry - p.C)
        upper = ellipse(cx, cy + upper_eye_open / 2, rx - p.S * p.rnd,
                        ry - p.C + upper_eye_open / 2)
        inner = U(inner, I(upper, keep_above(yb + bar_weight)))
        r = D(ellipse(cx, cy, rx, ry), inner)
    else:
        r = ring(cx, cy, rx, ry, p.S * p.rnd, p.C)
    A = (cx - 10, yb)
    B = (cx + 400 * math.cos(math.radians(-30)), cy + 400 * math.sin(math.radians(-30)))
    Cc = (cx + 500, yb)
    r = D(r, poly([A, B, Cc]))
    # a bar inside a small lowercase bowl takes the bowl's thin-stroke weight, not the capitals'
    # crossbar weight (which would close the eye in Bold)
    bar = I(rect(cx - rx + 20, yb, cx + rx, yb + bar_weight), ellipse(cx, cy, rx, ry, 2.1))
    return U(r, bar)


@glyph('i')
def g_i(p):
    return U(g_dotlessi(p), circle(306, p.xh + 172, p.dot))


def tapered_foot(p, stem, x0, x1, sl, sr):
    """Quiet the serif tips while keeping a flat baseline and soft inner brackets."""
    tip = p.T - 8
    serif = poly([(x0, 0), (x1, 0), (x1, tip), (sr, p.T), (sl, p.T), (x0, tip)])
    return I(bracket(p, stem, serif, k=p.k + 6), keep_above(0))


def g_dotlessi(p, foot_factor=1.0):
    S = p.S
    sl = 300 - S / 2 + 12
    sr = sl + S
    st = stem_with_flag(p, sl, sr, 0, p.xh + 4, 104, rise=6, drop=30)
    x0 = 300 + (134 - 300) * foot_factor
    x1 = 300 + (478 - 300) * foot_factor
    return tapered_foot(p, st, x0, x1, sl, sr)


@glyph('j')
def g_j(p, hook_factor=1.0):
    S = p.S
    sl = 330 - S / 2 + 20
    sr = sl + S
    st = stem_with_flag(p, sl, sr, -60, p.xh + 4, 132, rise=6, drop=30)
    c = (sl + sr) / 2
    wb = p.pen.width(0) + 4
    nodes = [(c, -50, -90), (c - 140, p.desc + wb / 2 - p.o + 6, 180), (112, p.desc + 80, 125)]
    hook = hook_with_ball(p, nodes, [S, wb * hook_factor, p.C * hook_factor],
                          R=p.ball * (0.76 if p.bold else 1.0) * hook_factor,
                          drop=-0.2, dx=16)
    return U(st, hook, circle(c - 6, p.xh + 172, p.dot))


def g_dotlessj(p, hook_factor=1.0):
    S = p.S
    sl = 330 - S / 2 + 20
    sr = sl + S
    st = stem_with_flag(p, sl, sr, -60, p.xh + 4, 132, rise=6, drop=30)
    c = (sl + sr) / 2
    wb = p.pen.width(0) + 4
    nodes = [(c, -50, -90), (c - 140, p.desc + wb / 2 - p.o + 6, 180), (112, p.desc + 80, 125)]
    return U(st, hook_with_ball(p, nodes, [S, wb * hook_factor, p.C * hook_factor],
                                R=p.ball * (0.76 if p.bold else 1.0) * hook_factor,
                                drop=-0.2, dx=16))


@glyph('l')
def g_l(p, turn_factor=1.0):
    S = p.S
    sl = 300 - S / 2 - 6
    sr = sl + S
    st = stem_with_flag(p, sl, sr, 230, p.asc, 104, rise=6, drop=30)
    mid_width = None if turn_factor == 1.0 else p.pen.width(0) * turn_factor
    tail = stroke([((sl + sr) / 2, 240, -90), ((sl + sr) / 2 + 150, p.C / 2 - p.o + 4, 0),
                   (512, 66, 60 if p.bold else 52)], p.pen, widths=[S, mid_width, p.C * 1.1])
    return U(st, tail)


@glyph('a')
def g_a(p, bowl_factor=1.0):
    S = p.S
    rr = 478
    rl = rr - S
    stem = rect(rl, 0, rr, p.xh - 160)
    wt = p.pen.width(0) + 4
    hn = [((rl + rr) / 2, p.xh - 168, 90), (296, p.xh + p.o - wt / 2, 180), (156, p.xh - 96, 236)]
    hood = hook_with_ball(p, hn, [S, wt, p.C], R=p.ball * 0.96, dx=10)
    bp = Pen(S * 0.96 * p.dn * bowl_factor,
             p.C * (0.9 if p.bold else 1.0) * bowl_factor, angle=10, power=1.5)
    bx = 106 + S * p.dn / 2
    # the bowl springs from inside the stem and returns into it as a hairline: its end caps stay
    # buried in the stem (a cap at the stem's edge pokes out as a spur)
    bowl = stroke([(rl + S * 0.4, 304 if p.bold else 310, 186), (bx, 150, -90), (250, p.C / 2 - p.o + 2, 0),
                   (rl + S * 0.45, 124, 46)], bp,
                  widths=[p.C * 0.8 * bowl_factor, None, None, p.C * 0.7 * bowl_factor])
    bowl = open_ink(close_ink(bowl, int(S * 0.2)), max(5, int(S * 0.1)))
    f = U(stem, hood, bowl)
    return bracket(p, f, foot(p, rl - 6, rr + 54))


def bowl_right(p, sl, sr, xr, y0, y1, corner_close=0.24):
    """Bowl to the right of a stem (b p þ; mirrored for d q ɑ ɡ and the italic a d q).

    Drawn the way the n's arch is: one pen stroke that springs from inside the stem as a hairline,
    runs over the top at the thin weight, swells to full round weight on the outside (stress a
    little above the middle) and returns into the stem as a hairline near the bottom. The counter
    therefore meets the stem in acute crotches -- not an oval butted against the stem at full weight,
    which darkens both joins and presses the counter into a D."""
    S = p.S * p.rnd
    # a broad-nib pen sets the width along the curve (thick on vertical travel, thin on horizontal):
    # explicit widths at the nodes make heavy (Bold) counters wobble between them
    pen = Pen(S, p.C, angle=10, power=1.5)
    wt = pen.width(0) + 6
    h = y1 - y0
    span = xr - sr
    nodes = [(sr - p.S * 0.6, y1 - 0.40 * h, 64),          # springs from the stem as a hairline
             (sr + span * 0.42, y1 + p.o - wt / 2, 0),       # over the top, thin
             (xr - S / 2, y0 + h * 0.53, -90),               # full weight on the outside
             (sr + span * 0.44, y0 - p.o + wt / 2, 180),     # under the bottom, thin
             (sr - p.S * 0.6, y0 + 0.22 * h, 118)]           # back into the stem as a hairline (deep inside: no cap shows)
    f = stroke(nodes, pen, widths=[p.C * 0.6, None, None, None, p.C * 0.74])
    # where the heavy stroke turns its inside edge folds, leaving square corners with small lobes in
    # the counter. Closing the bowl alone (its counter is open towards the stem) with a disc rounds
    # the counter's corners to a radius tied to the stem; the opening takes off any spur left
    return open_ink(close_ink(f, int(p.S * corner_close)), max(6, int(p.S * 0.12)))


@glyph('b')
def g_b(p, corner_close=0.24):
    S = p.S
    sl, sr = 92, 92 + S
    st = stem_with_flag(p, sl, sr, 10, p.asc, 48)
    bw = bowl_right(p, sl, sr, 512, 0, p.xh, corner_close=corner_close)
    spur = poly([(sl, 60), (sl - 30, -6), (sl + 40, 0)])
    return SU(U(st, bw), I(spur, keep_above(-4)), 10)


@glyph('p')
def g_p(p, corner_close=None):
    S = p.S
    sl, sr = 92, 92 + S
    st = stem_with_flag(p, sl, sr, p.desc, p.xh + 4, 48)
    if corner_close is None:
        corner_close = 0.12 if p.bold else 0.24
    bw = bowl_right(p, sl, sr, 512, 0, p.xh, corner_close=corner_close)
    f = U(st, bw)
    return bracket(p, f, foot(p, sl - 52, sr + 64, y=p.desc))


@glyph('d')
def g_d(p):
    S = p.S
    rr = 508
    rl = rr - S
    st = stem_with_flag(p, rl, rr, 0, p.asc, 54)
    bw = mirror(bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh))
    f = U(st, bw)
    return bracket(p, f, foot(p, rl - 4, rr + 52))


@glyph('q')
def g_q(p):
    S = p.S
    rr = 508
    rl = rr - S
    st = I(rect(rl, p.desc, rr, p.xh + 6), halfplane(rr + 30, p.xh - 30, rl - 10, p.xh + 10))
    bw = mirror(bowl_right(p, 600 - rr, 600 - rl, 512, 0, p.xh))
    f = U(st, bw)
    return bracket(p, f, foot(p, rl - 64, rr + 52, y=p.desc))


@glyph('g')
def g_g(p):
    S = p.S
    # Keep the upper loop open at terminal sizes, especially after bold grid fitting.
    side = S * (0.70 if p.bold else 0.96)
    cross = p.C * (0.88 if p.bold else 0.93)
    ub = ring(282, 342, 160, 182, side, cross, rot=6)
    ear = stroke([(392, 470, 30), (520, 506, 6)], p.pen, widths=[p.C, p.C * 1.1])
    ear = SU(ear, circle(512, 488, p.ball * 0.7), 12)
    wl = p.C * p.dn + 6
    # the link turns tightly: density relief keeps its width below what the turn can carry
    link = stroke([(254, 198, -150), (154, 124, -94), (238, 38, -12)], p.pen,
                  widths=[p.C * p.dn, p.C * (1.30 if p.bold else 1.45) * p.dn, wl * 1.1])
    lo = ring(300, -84, 214, 146, S * p.dn, p.C * p.dn + 4, rot=0)
    return close_slivers(SU(U(ub, ear, link), lo, 18), 4)    # the link folds at Bold weight


@glyph('s')
def g_s(p, lower_turn_factor=1.0):
    S = p.S
    wt = p.pen.width(0) + 4
    nodes = [(458, p.xh - 112, 90),
             (298, p.xh + p.o - wt / 2, 180),
             (122 + S * 0.46, p.xh - 136, -90),
             (298, 268, -26),
             (476 - S * 0.48, 136, -90),
             (288, -p.o + wt / 2, 180),
             (126, 112, 90)]
    lower_weight = S * (0.92 if p.bold else 0.98)
    if not p.italic:
        left = 112 - (S - 88) * 0.39        # outer edge of the upper bowl
        right = 483 + (S - 88) * 0.28       # outer edge of the lower bowl
        nodes = [(right - 14 - S * 0.33, p.xh - 112, 90),
                 (295, p.xh + p.o - wt / 2, 180),
                 (left + S * 0.46, p.xh - 136, -90),
                 (297, 268, -26),
                 (right - S * 0.49, 136, -90),
                 (293, -p.o + wt / 2, 180),
                 (left - 6 + S * 0.33, 112, 90)]
    widths = [S * 0.66, wt, S * 0.92, lower_weight * lower_turn_factor,
              lower_weight, wt, S * 0.66]
    return stroke(nodes, p.pen, widths=widths)


@glyph('t')
def g_t(p, return_factor=1.0):
    S = p.S
    sl = 196
    sr = sl + S
    # the stem rises a modest distance above the x-height and is cut at a gentle angle, rising to
    # the right, like a pen's entry -- not a tall spike
    top = p.xh + 128
    st = I(rect(sl, 220, sr, top), halfplane(sr + 4, top, sl - 4, top - 40))
    bar = rect(96, p.xh - p.Hb, 476, p.xh)
    bar = SU(bar, st, 8)
    tail = stroke([((sl + sr) / 2, 230, -90), ((sl + sr) / 2 + 150, p.C / 2 - p.o + 4, 0),
                   (488, 76, 54)], p.pen,
                  widths=[S, (p.C * 0.9 * return_factor if p.bold else None),
                          p.C * (0.95 if p.bold else 1.1)])
    return U(bar, tail)


@glyph('f')
def g_f(p):
    S = p.S
    sl = 206
    sr = sl + S
    c = (sl + sr) / 2
    st = rect(sl, 0, sr, p.asc - 160)
    wt = p.pen.width(0) + 4
    nodes = [(c, p.asc - 170, 90), (c + 140, p.asc + p.o - wt / 2, 0), (492, p.asc - 70, -62)]
    hook = hook_with_ball(p, nodes, [S, wt, p.C], drop=0.3, dx=-14)
    bar = rect(104, p.xh - p.Hb, 470, p.xh)
    f = U(st, hook)
    f = SU(f, bar, 8)
    return I(bracket(p, f, foot(p, 104, 430)), keep_above(0))


@glyph('k')
def g_k(p):
    S = p.S
    sl, sr = 96, 96 + S
    st = stem_with_flag(p, sl, sr, 0, p.asc, 50)
    arm = diag(sr - 20, 150, 452, p.xh, p.HC * 1.08, ylo=120, yhi=p.xh)
    arm = I(arm, keep_right(sr - 30))
    lx, ly = (318, 300) if p.bold else (300, 330)
    leg = diag(lx, ly, 494, 0, S * (0.82 if p.bold and p.italic else 0.88 if p.bold else 0.95),
               ylo=0, yhi=ly + 30)
    ax0, ay0, ax1, ay1 = sr - 20, 150, 452, p.xh
    al = math.hypot(ax1 - ax0, ay1 - ay0)
    nx, ny = -(ay1 - ay0) / al, (ax1 - ax0) / al          # up-left normal
    off = p.HC * 1.08 / 2
    under_arm = halfplane(ax1 + nx * off, ay1 + ny * off, ax0 + nx * off, ay0 + ny * off)
    leg = I(leg, keep_right(sr + (14 if p.bold else 0)), under_arm)
    f = U(st, arm, leg)
    f = close_slivers(f, 4)                            # arm, leg and stem meet in a narrow wedge
    f = bracket(p, f, foot(p, 362, 556, y=p.xh, top=True), k=p.k * 0.6)
    return bracket(p, f, foot(p, sl - 50, sr + 50), foot(p, 400, 556))


def v_shape(p, y_top, y_bot, xl, xr, xv, wthick, wthin, serif=True, sl=56, sr_=56):
    left = diag(xl, y_top, xv, y_bot, dgw(xl, y_top, xv, y_bot, wthick), ylo=y_bot, yhi=y_top)
    right = diag(xv, y_bot, xr, y_top, dgw(xv, y_bot, xr, y_top, wthin), ylo=y_bot, yhi=y_top)
    f = U(left, right)
    if serif:
        f = bracket(p, f, foot(p, xl - sl, xl + 60, y=y_top, top=True),
                    foot(p, xr - 50, xr + sr_, y=y_top, top=True), k=p.k * 0.7)
    return f


@glyph('v')
def g_v(p, sup_opening=0, weight_factor=1.0):
    flat = 34 if p.bold else 24
    xl, xr = 92 - sup_opening, 508 + sup_opening
    f, L, R = vee(p, p.xh, -10, xl, xr, 300, p.S * (0.92 if p.bold else 0.97) * weight_factor,
                  p.HC * 1.08 * weight_factor, flat)
    return I(bracket(p, f, foot(p, xl - 48, xl + L.wh + 38, y=p.xh, top=True),
                     foot(p, xr - R.wh - 38, xr + 48, y=p.xh, top=True), k=p.k * 0.7),
             keep_below(p.xh))

@glyph('w')
def g_w(p, inner_factor=1.0):
    S = p.S * (0.66 if p.bold else 0.8)
    th = p.HC * (0.80 if p.bold else 0.95)
    top, bot, mid = p.xh, -10, p.xh - 96
    fl, fa = (30, 22) if p.bold else (22, 16)
    v1, v2, xa = 196, 404, 300
    d1 = HS.by_left((70, top), (v1 - fl / 2, bot), S)
    d2 = HS.by_lr((xa - fa / 2, mid), (v1 + fl / 2, bot), th * inner_factor)
    d3 = HS.by_lr((v2 - fl / 2, bot), (xa + fa / 2, mid), S * inner_factor)
    d4 = HS.by_right((530, top), (v2 + fl / 2, bot), th)
    f = U(I(d1.field(), d2.left_of_right_edge(), keep_below(top)),
          I(d2.field(), d1.right_of_left_edge(), d3.left_of_right_edge(), keep_below(mid)),
          I(d3.field(), d2.right_of_left_edge(), d4.left_of_right_edge(), keep_below(mid)),
          I(d4.field(), d3.right_of_left_edge(), keep_below(top)))
    f = I(f, keep_above(bot))
    return bracket(p, f, foot(p, 70 - 40, 70 + d1.wh + 30, y=top, top=True),
                   foot(p, 530 - d4.wh - 30, 530 + 40, y=top, top=True), k=p.k * 0.6)

@glyph('x')
def g_x(p):
    a = diag(134, p.xh, 474, 0, p.S * 0.95)
    b = diag(126, 0, 470, p.xh, p.HC * 1.02)
    f = U(a, b)
    return bracket(p, f, foot(p, 60, 216, y=p.xh, top=True), foot(p, 400, 544, y=p.xh, top=True),
                   foot(p, 56, 200), foot(p, 384, 548), k=p.k * 0.6)


@glyph('y')
def g_y(p, terminal_turn_factor=None, inner_arm_factor=1.0):
    if terminal_turn_factor is None:
        terminal_turn_factor = 0.90 if p.bold else 1.0
    flat = 30 if p.bold else 22
    slope = 0.348
    xr = 508
    R = HS.by_right((xr, p.xh), (xr - slope * 1000, p.xh - 1000), p.HC * 1.1 * inner_arm_factor)
    L = HS.by_left((92, p.xh), (R.xr(-10) - flat, -10), p.S * (0.93 if p.bold else 0.97))
    left = I(L.field(), R.left_of_right_edge(), keep_above(-10), keep_below(p.xh))
    right = I(R.field(), keep_above(p.desc + 86), keep_below(p.xh))
    cx = R.xl(p.desc + 100) + R.wh / 2
    tail = stroke([(cx, p.desc + 100, -112), (cx - 58, p.desc + 50, 196), (122, p.desc + 64, 170)],
                  p.pen, widths=[R.wh * 0.92, p.C * 1.2 * terminal_turn_factor,
                                p.C * terminal_turn_factor])
    tail = SU(tail, circle(132, p.desc + 64 + p.ball * 0.2,
                           p.ball * (0.84 if p.bold else 0.92)), 12)
    f = U(left, right, tail)
    return bracket(p, f, foot(p, 92 - 48, 92 + L.wh + 36, y=p.xh, top=True),
                   foot(p, xr - R.wh - 36, xr + 46, y=p.xh, top=True), k=p.k * 0.7)

@glyph('z')
def g_z(p):
    top = rect(120, p.xh - p.Hb, 486, p.xh)
    bot = rect(112, 0, 492, p.Hb + 4)
    dg = diag(480, p.xh - p.Hb / 2, 120, p.Hb / 2, p.S * 0.95,
              ylo=0, yhi=p.xh)
    dg = I(dg, keep_right(112), keep_left(492))
    # Keep the upper-left finish and lower-right beak equally substantial against their bars.
    beak_w = p.T * 1.2
    beak1 = poly([(120, p.xh), (120, p.xh - 150), (120 + beak_w, p.xh)])
    beak2 = poly([(492, 0), (492, 150), (492 - beak_w, 0)])
    f = U(top, bot, dg)
    return bracket(p, f, beak1, beak2, k=p.k * 0.6)


# ------------------------------------------------------------------ uppercase
def ustem(p, x0, x1, y0=0, y1=None):
    return rect(x0, y0, x1, p.cap if y1 is None else y1)


def userifs(p, x0, x1, left=52, right=52, top=True, bottom=True, tl=None, tr=None, bl=None, br=None):
    out = []
    if top:
        out.append(foot(p, x0 - (left if tl is None else tl), x1 + (right if tr is None else tr),
                        y=p.cap, top=True))
    if bottom:
        out.append(foot(p, x0 - (left if bl is None else bl), x1 + (right if br is None else br)))
    return out


def beak(p, x, y, h, direction='down', side='left', w=None):
    """Vertical serif (beak) at the end of a horizontal arm."""
    w = p.T * 1.1 if w is None else w
    if direction == 'down':
        if side == 'right':
            return poly([(x, y), (x - w * 1.6, y), (x - 4, y - h), (x, y - h)])
        return poly([(x, y), (x + w * 1.6, y), (x + 4, y - h), (x, y - h)])
    else:
        if side == 'right':
            return poly([(x, y), (x - w * 1.6, y), (x - 4, y + h), (x, y + h)])
        return poly([(x, y), (x + w * 1.6, y), (x + 4, y + h), (x, y + h)])


def oe_bowl(p, left, xs, stem, side):
    """The O half of the capital OE. The E's stem closes the bowl, so the counter is a D with the stem
    as its straight side. The left of the bowl has the O's curve; its top and bottom are level with the
    E's arms and run into them without a join (no overshoot, as the edge is flat there)."""
    cy = p.cap / 2
    reach = min(300, 0.8 * (xs - left))                         # half-width of the O side
    oc = left + reach
    outer = U(I(ellipse(oc, cy, reach, cy, 2.1), keep_left(oc + 1)), rect(oc - 1, 0, xs + 8, p.cap))
    top = (p.C + p.Hb) / 2 - 4
    bot = top + 2
    mid, half = (bot + p.cap - top) / 2, (p.cap - top - bot) / 2
    inner = U(I(ellipse(oc, mid, oc - (left + side), half, 2.25), keep_left(oc + 1)),
              rect(oc - 1, bot, xs, p.cap - top))
    return D(outer, inner)


@glyph('A')
def g_A(p, apex_spread=0):
    apex_x = 300
    left = diag(88, 0, apex_x - 16 - apex_spread, p.cap, dgw(70, 0, 300, p.cap, p.HC * 1.2), ylo=0, yhi=p.cap)
    right = diag(apex_x - 30 + apex_spread, p.cap, 512, 0, dgw(300, p.cap, 512, 0, p.SC * 1.08), ylo=0, yhi=p.cap)
    apex = I(U(left, right), keep_below(p.cap + 4))
    hb = p.Hb * (0.82 if p.bold else 1.0)            # Bold: keep the small counter above the bar open
    by = 186 if p.bold else 200
    bar = rect(150, by, 452, by + hb)
    f = U(apex, bar)
    return I(bracket(p, f, foot(p, 36, 190), foot(p, 398, 566), k=p.k * 0.7), keep_above(0))


@glyph('B')
def g_B(p, junction_factor=1.0, counter_factor=1.0):
    S = p.SC
    sl, sr = 98, 98 + S
    st = ustem(p, sl, sr)
    up = dbowl(sl + 10, 360, p.cap, 482, S * (0.87 if p.bold else 1.0) * counter_factor,
               p.C, p.C * (0.78 if p.bold else 0.9) * junction_factor)
    lo = dbowl(sl + 10, 0, 384, 516, S * 1.05 * counter_factor, p.C * 0.9 * junction_factor, p.C + 4)
    f = U(st, up, lo)
    return bracket(p, f, *userifs(p, sl, sr, left=50, right=8))


@glyph('C')
def g_C(p, top_turn_factor=1.0):
    return c_stroke(p, 320, p.cap + p.o, -p.o, 66, 494, 516, pen=p.penU, S=p.SC * p.rnd, beak=True,
                    ball=False, top_end_y=p.cap - 190, bot_end_y=128,
                    top_turn_factor=top_turn_factor)


@glyph('D')
def g_D(p):
    S = p.SC
    sl, sr = 90, 90 + S
    st = ustem(p, sl, sr)
    bw = dbowl(sl + 10, 0, p.cap, 536, S * p.rnd, p.C, p.C, rx=250)
    f = U(st, bw)
    return I(bracket(p, f, *userifs(p, sl, sr, left=46, right=8)),
             keep_above(0), keep_below(p.cap))


def e_like(p, bottom=True, mid=True, top_x=500, mid_x=432, mid_y=340,
           mid_tip=None, stem_pad_overhang=50):
    S = p.SC
    sl, sr = 98, 98 + S
    st = ustem(p, sl, sr)
    top = rect(sl, p.cap - p.Hb, top_x, p.cap)
    f = U(st, top, beak(p, top_x, p.cap, 170, 'down', 'right'))
    if mid:
        m = rect(sl, mid_y, mid_x, mid_y + p.Hb)
        tip = (40 if p.bold and bottom else 56) if mid_tip is None else mid_tip
        mb = poly([(mid_x, mid_y - tip), (mid_x, mid_y + p.Hb + tip), (mid_x - 28, mid_y + p.Hb),
                   (mid_x - 28, mid_y)])
        f = U(f, m, mb)
    if bottom:
        b = rect(sl, 0, 520, p.Hb + 6)
        f = U(f, b, beak(p, 520, 0, 190, 'up', 'right'))
        f = bracket(p, f, *userifs(p, sl, sr, left=stem_pad_overhang, right=0, tr=0, br=0))
    else:
        f = bracket(p, f, foot(p, sl - 50, sr, y=p.cap, top=True), foot(p, sl - 50, sr + 60))
    return I(f, keep_above(0), keep_below(p.cap))


@glyph('E')
def g_E(p, stem_pad_overhang=50):
    return e_like(p, stem_pad_overhang=stem_pad_overhang)


@glyph('F')
def g_F(p):
    # longer arms than E: with no base the right side of F is otherwise empty
    return e_like(p, bottom=False, top_x=520, mid_x=462, mid_y=330)


@glyph('G')
def g_G(p, spur_y=300):
    S = p.SC * p.rnd
    f = c_stroke(p, 320, p.cap + p.o, -p.o, 64, 494, 504, pen=p.penU, S=S, beak=True, ball=False,
                 top_end_y=p.cap - 190, bot_end_y=60)
    # Keep the lower end of the bowl behind the spur's outer edge.
    f = I(f, U(keep_left(504), keep_above(120)))
    spur_factor = 0.88 if p.bold else 1.0
    st = rect(504 - p.SC * spur_factor, 20, 504, spur_y)
    bar = rect(330, spur_y - p.T, 560, spur_y)
    f = U(f, st)
    f = bracket(p, f, bar, k=p.k * 0.7)
    # The bracket belongs below the bar, not on its upper edge.
    return I(f, U(keep_left(325), keep_below(spur_y), keep_above(spur_y + 80)))


@glyph('H')
def g_H(p):
    S = p.SC * 0.96
    l0, l1 = 86, 86 + S
    r1 = 514
    r0 = r1 - S
    f = U(ustem(p, l0, l1), ustem(p, r0, r1), rect(l1 - 2, 348, r0 + 2, 348 + p.Hb))
    f = bracket(p, f, *userifs(p, l0, l1, left=48, right=40), *userifs(p, r0, r1, left=40, right=48))
    return I(f, keep_above(0), keep_below(p.cap))


@glyph('I')
def g_I(p):
    S = p.SC
    sl = 300 - S / 2
    f = ustem(p, sl, sl + S)
    return I(bracket(p, f, *userifs(p, sl, sl + S, left=150, right=150)),
             keep_above(0), keep_below(p.cap))


@glyph('J')
def g_J(p):
    S = p.SC
    sl = 370
    sr = sl + S
    c = (sl + sr) / 2
    st = rect(sl, 200, sr, p.cap)
    wb = p.penU.width(0) + 4
    nodes = [(c, 210, -90), (c - 160, -p.o + wb / 2, 180), (100, 120, 120)]
    hook = hook_with_ball(p, nodes, [S, wb, p.C], pen=p.penU, drop=-0.15, dx=22)
    f = U(st, hook)
    return bracket(p, f, foot(p, 200, sr + 64, y=p.cap, top=True))


@glyph('K')
def g_K(p, smallcap_leg_factor=None):
    S = p.SC
    sl, sr = 86, 86 + S
    st = ustem(p, sl, sr)
    arm = diag(sr - 20, 250, 478, p.cap, p.HC * 1.12, ylo=200, yhi=p.cap)
    arm = I(arm, keep_right(sr - 10))
    leg_weight = S * (smallcap_leg_factor if smallcap_leg_factor is not None else
                      (0.90 if p.bold else 0.96))
    if p.bold and p.italic and smallcap_leg_factor is None:
        # Taper the hidden root of the lower branch at the crowded crossing;
        # restore its normal Bold weight as the leg clears the upper arm.
        leg = stroke([(290, 420, -65), (486 if p.bold else 506, 0, -65)], p.pen,
                     widths=[leg_weight * 0.86, leg_weight])
        leg = I(leg, keep_above(0), keep_below(460))
    else:
        leg = diag(290, 420, 486 if p.bold else 506, 0, leg_weight, ylo=0, yhi=460)
    # the leg springs from the arm: its top end stays inside the arm (an end poking out above the
    # arm's upper edge reads as a notch at the junction)
    ax, ay, bx, by = sr - 20, 250, 478, p.cap
    L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * p.HC * 0.56, (bx - ax) / L * p.HC * 0.56
    leg = I(leg, keep_right(sr), halfplane(bx + nx, by + ny, ax + nx, ay + ny))
    f = U(st, arm, leg)
    f = close_slivers(f, 4)                            # arm, leg and stem meet in a narrow wedge
    f = bracket(p, f, foot(p, 380, 562, y=p.cap, top=True), foot(p, 408, 566), k=p.k * 0.6)
    return bracket(p, f, *userifs(p, sl, sr, left=50, right=56))


@glyph('L')
def g_L(p):
    S = p.SC
    sl, sr = 110, 110 + S
    f = U(ustem(p, sl, sr), rect(sl, 0, 532, p.Hb + 6), beak(p, 532, 0, 210, 'up', 'right'))
    return I(bracket(p, f, foot(p, sl - 56, sr + 66, y=p.cap, top=True),
                     foot(p, sl - 56, sr)), keep_above(0))


@glyph('M')
def g_M(p):
    b = p.bold
    l0 = 64 if b else 70
    l1 = l0 + p.HC * 1.22                      # thin left stem
    r1 = 536 if b else 530
    r0 = r1 - p.SC * (0.8 if b else 0.85)      # thick right stem
    bot, xv = -12, 290 if b else 300
    flat = 32 if b else 24
    d1 = HS.by_left((l0, p.cap), (xv - flat / 2, bot), p.SC * (0.74 if b else 0.83))
    d2 = HS.by_lr((r0, p.cap), (xv + flat / 2, bot), p.HC * (1.0 if b else 1.1))
    dd = U(I(d1.field(), d2.left_of_right_edge(), keep_right(l0)),
           I(d2.field(), d1.right_of_left_edge(), keep_left(r1)))
    dd = I(dd, keep_above(bot), keep_below(p.cap))
    f = U(rect(l0, 0, l1, p.cap), rect(r0, 0, r1, p.cap), dd)
    return bracket(p, f,
                   foot(p, l0 - 46, l0 + 24, y=p.cap, top=True),
                   foot(p, r0 - 34, r1 + 44, y=p.cap, top=True),
                   foot(p, l0 - 42, l1 + 40), foot(p, r0 - (8 if b else 38), r1 + 44), k=p.k * 0.75)

@glyph('N')
def g_N(p):
    th = p.HC * 1.2
    l0, l1 = 92, 92 + th
    r1 = 508
    r0 = r1 - th
    diagonal_weight = p.SC * (0.98 if p.bold else 1.08)
    dd = diag(l0 + 10, p.cap, r1 - 10, 0, dgw(l0, p.cap, r1, 0, diagonal_weight), ylo=-10, yhi=p.cap)
    dd = I(dd, keep_right(l0), keep_left(r1))
    f = U(rect(l0, 0, l1, p.cap - 40), rect(r0, 0, r1, p.cap), dd)
    f = I(f, keep_above(-10))
    return bracket(p, f, foot(p, l0 - 54, l1 + 10, y=p.cap, top=True), foot(p, l0 - 46, l1 + 46),
                   foot(p, r0 - 46, r1 + 50, y=p.cap, top=True), k=p.k * 0.7)


@glyph('O')
def g_O(p, counter_factor=1.0):
    if p.bold and not p.prop:
        # Give the narrow mono counter more room at its shoulders.
        rx, ry = 238, p.cap / 2 + p.o
        return D(ellipse(300, p.cap / 2, rx, ry, 2.1),
                 ellipse(300, p.cap / 2, rx - p.SC * p.rnd / counter_factor, ry - p.C - 2, 2.4, 0))
    return ring(300, p.cap / 2, 238, p.cap / 2 + p.o,
                p.SC * p.rnd / counter_factor, p.C + 2, rot=0)


@glyph('Q')
def g_Q(p):
    # same bowl as O; the tail drops more steeply and finishes inside the cell
    o = g_O(p)
    revise_tail = p.bold and not p.italic
    italic_tail = p.bold and p.italic
    # The italic heavy tail gets a restrained version of the upright correction:
    # lift the barb only enough to smooth its weight jump, and lighten its middle
    # transition without closing the small counter at text sizes.
    tail_start_y = 36 if revise_tail else (24 if italic_tail else 16)
    tail_middle_weight = 0.7 if revise_tail else (0.76 if italic_tail else 0.8)
    tail = stroke([(262, tail_start_y, -42), (382, -84, -32), (532, -158, -14)], p.penU,
                  widths=[p.C * 1.15, p.SC * tail_middle_weight, p.C * 0.62])
    return SU(o, tail, 10)

@glyph('P')
def g_P(p):
    S = p.SC
    sl, sr = 96, 96 + S
    st = ustem(p, sl, sr)
    bw = dbowl(sl + 10, 292, p.cap, 532, S * 1.05, p.C,
               (p.C + 4) * (0.80 if p.bold else 1.0))
    f = U(st, bw)
    return I(bracket(p, f, foot(p, sl - 50, sr + 8, y=p.cap, top=True),
                     foot(p, sl - 52, sr + 70)), keep_below(p.cap))


@glyph('R')
def g_R(p, lower_join_factor=0.0):
    S = p.SC
    sl, sr = 92, 92 + S
    st = ustem(p, sl, sr)
    bw = dbowl(sl + 10, 330, p.cap, 500, S * 1.05, p.C,
               (p.C + 4) * (0.84 if p.bold else 1.0))
    leg = diag(300, 350, 500, 0, dgw(300, 350, 500, 0, S * (0.98 if p.bold else 1.1)),
               ylo=0, yhi=360)
    leg = I(leg, keep_right(sr))
    if lower_join_factor:
        lower = SU(bw, leg, p.k * lower_join_factor)
        f = U(st, lower)
    else:
        f = U(st, bw, leg)
    return bracket(p, f, foot(p, sl - 50, sr + 8, y=p.cap, top=True), foot(p, sl - 50, sr + 50),
                   foot(p, 400, 566), k=p.k * 0.8)


@glyph('S')
def g_S(p, lower_turn_factor=1.0):
    S = p.SC
    pen = p.penU
    wt = pen.width(0) + 4
    nodes = [(476, p.cap - 196, 90),
             (300, p.cap + p.o - wt / 2, 180),
             (104 + S * 0.46, p.cap - 176, -90),
             (300, 368, -30),
             (500 - S * 0.48, 182, -90),
             (290, -p.o + wt / 2, 180),
             (102, 190, 90)]
    lower_weight = S * (0.94 if p.bold else 1.0)
    if not p.italic:
        left = 90 - (S - 94) * 0.29
        right = 504 + (S - 94) * 0.21
        nodes = [(right - 14 - S * 0.31, p.cap - 196, 90),
                 (298, p.cap + p.o - wt / 2, 180),
                 (left + S * 0.46, p.cap - 176, -90),
                 (299, 368, -30),
                 (right - S * 0.49, 182, -90),
                 (295, -p.o + wt / 2, 180),
                 (left - 8 + S * 0.31, 190, 90)]
    widths = [S * 0.62, wt, S * 0.94, lower_weight * lower_turn_factor,
              lower_weight, wt, S * 0.62]
    return stroke(nodes, pen, widths=widths)


def bold_T(p, left, right, tip, root, depth, sag, foot_ext, k=None):
    """Bold T: each arm ends in a solid terminal (flat end `tip` wide, `depth` below the cap line)
    whose inner edge sweeps in a gentle concave curve into the crossbar `root` units from the end."""
    S = p.SC
    sl = 300 - S / 2
    parts = [rect(sl, 0, sl + S, p.cap), rect(left, p.cap - p.Hb, right, p.cap)]
    ry = depth - p.Hb + sag
    rx = (root - tip) / (1 - (sag / ry) ** 2) ** 0.5
    for x, d in ((left, 1), (right, -1)):
        end = rect(x, p.cap - depth, x + d * root, p.cap)
        under = D(ellipse(x + d * root, p.cap - depth - sag, rx, ry),
                  rect(-330, p.cap - p.Hb, 930, p.cap + 60))
        parts.append(D(end, under))
    f = U(*parts)
    return I(bracket(p, f, foot(p, sl - foot_ext, sl + S + foot_ext), k=p.k if k is None else k),
             keep_above(0))


@glyph('T')
def g_T(p, smallcap_foot_bracket=None, bottom_foot_bracket_factor=1.0):
    S = p.SC
    sl = 300 - S / 2
    k = p.k if smallcap_foot_bracket is None else p.k * smallcap_foot_bracket
    if p.bold:
        return bold_T(p, 70, 530, tip=48, root=128, depth=176, sag=80, foot_ext=62,
                      k=k * bottom_foot_bracket_factor)
    f = U(rect(sl, 0, sl + S, p.cap), rect(70, p.cap - p.Hb, 530, p.cap),
          beak(p, 70, p.cap, 190, 'down', 'left'),
          beak(p, 530, p.cap, 190, 'down', 'right'))
    return I(bracket(p, f, foot(p, sl - 104, sl + S + 104),
                     k=k * bottom_foot_bracket_factor), keep_above(0))


@glyph('U')
def g_U(p, right_k_factor=1.0):
    S = p.SC
    l0, l1 = 82, 82 + S
    th = p.HC * 1.25
    r1 = 520
    r0 = r1 - th
    wb = p.penU.width(0) + 4
    bowl = stroke([((l0 + l1) / 2, 240, -90), (300, -p.o + wb / 2, 0),
                   ((r0 + r1) / 2, 240, 90)],
                  p.penU, widths=[S, wb, th])
    f = U(rect(l0, 230, l1, p.cap), rect(r0, 230, r1, p.cap), bowl)
    f = bracket(p, f, foot(p, l0 - 44, l1 + 46, y=p.cap, top=True), k=p.k * 0.8)
    return bracket(p, f, foot(p, r0 - 48, r1 + 44, y=p.cap, top=True),
                   k=p.k * 0.8 * right_k_factor)


@glyph('V')
def g_V(p):
    flat = 24 if p.bold else 26
    f, L, R = vee(p, p.cap, -12, 62, 538, 300, p.SC * 0.99, p.HC * 1.16, flat)
    return I(bracket(p, f, foot(p, 62 - 44, 62 + L.wh + 40, y=p.cap, top=True),
                     foot(p, 538 - R.wh - 40, 538 + 44, y=p.cap, top=True), k=p.k * 0.7),
             keep_below(p.cap))

@glyph('W')
def g_W(p, inner_factor=1.0, inner_left_factor=1.0, inner_right_factor=1.0):
    S = p.SC * (0.72 if p.bold else 0.84)
    th = p.HC * (0.9 if p.bold else 1.05)
    top, bot, mid = p.cap, -12, p.cap - 150
    fl, fa = (32, 24) if p.bold else (24, 18)
    v1, v2, xa = 190, 410, 300
    d1 = HS.by_left((44, top), (v1 - fl / 2, bot), S * (0.94 if p.bold else 1.0))
    d2 = HS.by_lr((xa - fa / 2, mid), (v1 + fl / 2, bot), th * inner_factor * inner_left_factor)
    d3 = HS.by_lr((v2 - fl / 2, bot), (xa + fa / 2, mid), S * inner_factor * inner_right_factor)
    d4 = HS.by_right((556, top), (v2 + fl / 2, bot), th)
    f = U(I(d1.field(), d2.left_of_right_edge(), keep_below(top)),
          I(d2.field(), d1.right_of_left_edge(), d3.left_of_right_edge(), keep_below(mid)),
          I(d3.field(), d2.right_of_left_edge(), d4.left_of_right_edge(), keep_below(mid)),
          I(d4.field(), d3.right_of_left_edge(), keep_below(top)))
    f = I(f, keep_above(bot))
    return bracket(p, f, foot(p, 44 - 30, 44 + d1.wh + 30, y=top, top=True),
                   foot(p, 556 - d4.wh - 30, 556 + 30, y=top, top=True), k=p.k * (0.9 if not p.prop else 0.6))

@glyph('X')
def g_X(p):
    a = diag(116, p.cap, 470 if p.bold else 486, 0, p.SC * (0.82 if p.bold else 0.95))
    b = diag(108, 0, 478, p.cap, p.HC * 1.1)
    f = U(a, b)
    return bracket(p, f, foot(p, 46, 214, y=p.cap, top=True), foot(p, 404, 548, y=p.cap, top=True),
                   foot(p, 40, 190), foot(p, 392, 560), k=p.k * 0.6)


@glyph('Y')
def g_Y(p, fork_overlap=10):
    S = p.SC
    jy = 330
    sl = 300 - S / 2 + 4
    xj = sl + S / 2
    left_top = S * 1.06
    right_top = p.HC * 1.2
    # Match both diagonal roots to the stem width at the fork, then ease
    # back to each arm's original cap width. This aligns the two junction edges.
    a = I(line(108, p.cap, xj, jy,
               dgw(108, p.cap, xj, jy, left_top),
               dgw(108, p.cap, xj, jy, S)),
          keep_above(jy), keep_below(p.cap))
    b = I(line(xj, jy, 494, p.cap,
               dgw(xj, jy, 494, p.cap, S),
               dgw(xj, jy, 494, p.cap, right_top)),
          keep_above(jy), keep_below(p.cap))
    st = rect(sl, 0, sl + S, jy + fork_overlap)
    f = U(a, b, st)
    return bracket(p, f, foot(p, 46, 196, y=p.cap, top=True), foot(p, 420, 556, y=p.cap, top=True),
                   foot(p, sl - 100, sl + S + 100), k=p.k * 0.7)


@glyph('Z')
def g_Z(p):
    top = rect(100, p.cap - p.Hb, 500, p.cap)
    bot = rect(92, 0, 512, p.Hb + 6)
    dg = diag(492, p.cap - p.Hb / 2, 100, p.Hb / 2, p.SC * 0.95, ylo=0,
              yhi=p.cap)
    dg = I(dg, keep_right(92), keep_left(500))
    return U(top, bot, dg, beak(p, 100, p.cap, 180, 'down', 'left'), beak(p, 512, 0, 200, 'up', 'right'))


# ------------------------------------------------------------------ figures
# Upright Bold figures come from xfigures (drawn as outlines); the functions below still draw the others.
@glyph('0')
def g_0(p, slash_factor=1.0):
    if xfigures.active(p):
        return xfigures.field(xfigures.slashed_zero(width=62.0 * slash_factor))
    S = p.SC * 1.0 * p.dn
    cy, rx, ry = p.cap / 2, 210, p.cap / 2 + p.o
    thy = p.C + 4
    side_thickness = S * (0.92 if p.bold else 1.0)
    r = ring(300, cy, rx, ry, side_thickness, thy, rot=0)
    # slash confined to the counter, its ends buried in the ring
    w = p.HC * (1.06 if p.bold else 1.3) * slash_factor
    a = math.radians(62)
    dx, dy = 400 * math.cos(a), 400 * math.sin(a)
    if p.bold and not p.prop:
        angle = math.degrees(a)
        slash_nodes = [(300 - dx, cy - dy, angle),
                       (300 - dx * 0.72, cy - dy * 0.72, angle),
                       (300 + dx * 0.72, cy + dy * 0.72, angle),
                       (300 + dx, cy + dy, angle)]
        sl = stroke(slash_nodes, Pen(w, w, angle=angle),
                    widths=[w * 1.05, w, w, w * 1.05])
    else:
        sl = line(300 - dx, cy - dy, 300 + dx, cy + dy, w)
    # Clip the slash to the outer oval as well as burying its ends in the
    # sidewalls. The outer clip is an explicit invariant for every weight.
    sl = I(sl, ellipse(300, cy, rx - S * 0.45, ry - thy * 0.45, 2.1),
           ellipse(300, cy, rx, ry, 2.1))
    return U(r, sl)

@glyph('1')
def g_1(p, foot_join=None):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['1'])
    S = p.SC
    sl = 300 - S / 2 + 18
    sr = sl + S
    # One straight top edge runs from the stem's top-right corner down into the flag, so stem and
    # flag read as one stroke with a crisp outside; the bracket sits only underneath the flag.
    ax, ay = sr, p.cap + 8                         # top-right corner of the stem
    bx, by = 128, p.cap - 140                      # end of the flag's top edge
    L = math.hypot(ax - bx, ay - by)
    ux, uy = (ax - bx) / L, (ay - by) / L          # along the top edge, towards the stem
    nx, ny = uy, -ux                               # normal pointing below the top edge
    t = p.HC * 1.4                                 # flag thickness, square to its edge
    below_top = halfplane(ax, ay, bx, by)
    above_low = halfplane(bx + nx * t, by + ny * t, ax + nx * t, ay + ny * t)
    tip = halfplane(bx, by, bx + nx, by + ny)      # end of the flag cut square to its edge
    band = I(below_top, above_low, tip)
    st = I(rect(sl, 0, sr, p.cap + 40), below_top)
    f = I(SU(st, I(band, keep_left(sr)), 16), below_top, keep_left(sr), keep_right(bx - 40))
    return I(bracket(p, f, foot(p, 120, 490), k=foot_join), keep_above(0))


@glyph('2')
def g_2(p, foot_join=18):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['2'])
    # A round, open top and a spine that sweeps down in one curve, steep under the bowl and
    # flattening into the base -- unmistakably not a Z (straight diagonal) at terminal sizes.
    # Drawn from the base up so the ball terminal ends the stroke (flush, see hook_with_ball).
    S = p.SC
    wt = p.penU.width(0) + 2
    xr = 486 - S * 0.5
    nodes = [(130, 40, 35), (260, 170, 46), (390, 340, 60), (xr, p.cap - 206, 90),
             (300, p.cap + p.o - wt / 2, 180), (142, p.cap - 150, -104)]
    sp = hook_with_ball(p, nodes, [S * 0.82, S * 0.88, S * 0.94, S * 0.98, wt, p.C],
                        pen=p.penU, R=p.ball * 0.92)
    sp = I(sp, keep_above(0))
    bot = rect(98, 0, 508, p.Hb + 8)
    return I(U(SU(sp, bot, foot_join), beak(p, 508, 0, 150, 'up', 'right')), keep_above(0))


@glyph('3')
def g_3(p, upper_waist_factor=1.0):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['3'])
    S = p.SC
    wt = p.penU.width(0)
    up = [(130, p.cap - 140, 78), (290, p.cap + p.o - wt / 2, 0), (462 - S * 0.46, p.cap - 166, -90),
          (300, 398, 188), (236, 394, 180)]
    a = stroke(up, p.penU, widths=[p.C, wt, S * 0.92,
                                  p.C * 1.1 * upper_waist_factor,
                                  p.C * upper_waist_factor])
    a = SU(a, circle(150, p.cap - 158, p.ball), p.k)
    lo = [(236, 394, 0), (330, 398, -12), (500 - S * 0.5, 208, -90), (290, -p.o + wt / 2, 180),
          (96, 130, 112)]
    b = stroke(lo, p.penU, widths=[p.C, p.C * 1.4, S, wt, p.C])
    b = SU(b, circle(120, 150, p.ball), p.k)
    return U(a, b)


@glyph('4')
def g_4(p):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['4'])
    S = p.SC
    sl, sr = 372, 372 + S
    st = rect(sl, 0, sr, p.cap)
    dg = diag(sl + 20, p.cap, 70, 210, dgw(sl, p.cap, 70, 210, p.HC * 1.3), ylo=200, yhi=p.cap)
    dg = I(dg, keep_right(70))
    bar = rect(70, 200, 548, 200 + p.Hb + 4)
    f = U(st, dg, bar)
    return I(bracket(p, f, foot(p, sl - 76, sr + 70)), keep_above(0))


@glyph('5')
def g_5(p, shoulder_join=0, stem_x=138, inner_curve=True):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['5'])
    S = p.SC
    x0 = stem_x
    top = rect(x0, p.cap - p.Hb - 4, 486, p.cap)
    stem = rect(x0, 400, x0 + p.HC * 1.5, p.cap)
    wt = p.penU.width(0)
    nodes = [(x0 + 30, 410, 50), (310, 452 - wt / 2, 0), (496 - S * 0.5, 228, -90), (290, -p.o + wt / 2, 180),
             (96, 130, 112)]
    bw = stroke(nodes, p.penU, widths=[p.HC * 1.2, wt, S, wt, p.C])
    bw = SU(bw, circle(120, 150, p.ball), p.k)
    if inner_curve:
        # The thick stroke offset produces an extended vertical inside edge.
        # Give the white space a gradual convex turn while leaving the outer
        # bowl and lower terminal largely untouched. This is still a candidate
        # field construction; variable-master curve matching is separate.
        from scipy.ndimage import map_coordinates
        center_x = 496 - S
        amount = 20.0 if p.bold else 12.0
        dx = (amount * np.exp(-((E.YY - 215) / 85) ** 2)
              * np.exp(-((E.XX - center_x) / 48) ** 2))
        ri = (E.YY - E.Y0) / E.STEP
        ci = (E.XX - dx - E.X0) / E.STEP
        bw = map_coordinates(bw, [ri, ci], order=1, mode='constant', cval=float(E.BIG)).astype(np.float32)
    joined = SU(stem, bw, shoulder_join) if shoulder_join > 0 else U(stem, bw)
    joined = I(joined, U(keep_right(x0), keep_below(330)))
    joined = I(joined, U(keep_right(260), keep_below(330), halfplane(x0, 425, 260, 370)))
    return U(top, joined)

@glyph('6')
def g_6(p, counter_shift=(0, 0)):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['6'])
    S = p.SC
    S = S * p.dn
    inner = ellipse(300 + counter_shift[0], 228 + counter_shift[1], 214 - S, 228 + p.o - p.C, 2.0, 6)
    r = D(ellipse(300, 228, 214, 228 + p.o, 2.1), inner)
    wt = p.penU.width(0)
    # the stroke runs down into the bowl flush with the ring's outer edge (x = 86) and ends below the
    # ring's widest point, so the two read as one stroke (an offset leaves a step at the join)
    xo = 300 - 214 + S / 2
    nodes = [(468, p.cap - 120, 104), (330, p.cap + p.o - wt / 2, 180), (xo, 330, -90),
             (xo, 180, -90)]
    sw = stroke(nodes, p.penU, widths=[p.C, wt, S, S])
    sw = SU(sw, circle(448, p.cap - 140, p.ball), p.k)
    return U(r, I(D(sw, inner), keep_above(228)))  # preserve the bowl's inside curve at the join


@glyph('9')
def g_9(p):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['9'])
    return rot180(g_6(p), shift_y=20)


@glyph('7')
def g_7(p):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['7'])
    S = p.SC
    top = rect(96, p.cap - p.Hb - 4, 506, p.cap)
    # Lower diagonal redraw: a calmer centerline and steadier optical width.
    st = stroke([(486, p.cap - p.Hb, -110), (326, 290, -101), (257, 0, -86)],
                p.penU, widths=[p.HC * 1.28, S * 1.0, S * 0.98])
    st = I(st, keep_above(0), keep_below(p.cap - 10))
    whole = U(top, st, beak(p, 96, p.cap, 160, 'down', 'left'))
    return I(whole, halfplane(256, p.cap - 1000, 506, p.cap))


@glyph('8')
def g_8(p, counter_clearance=0):
    if xfigures.active(p):
        return xfigures.field(xfigures.FIG['8'])
    S = p.SC
    if p.bold:
        up = D(ellipse(300, 530, 176, 170 + p.o, 2.1),
               ellipse(300, 524, 176 - S * 0.92 * p.dn, 170 + p.o - p.C + counter_clearance, 2.1, -8))
        lo = D(ellipse(300, 196, 206, 196 + p.o, 2.1),
               ellipse(300, 202, 206 - S * p.dn, 196 + p.o - p.C + counter_clearance, 2.1, -8))
    else:
        up = ring(300, 530, 176, 170 + p.o, S * 0.92 * p.dn, p.C, rot=-8)
        lo = ring(300, 196, 206, 196 + p.o, S * p.dn, p.C, rot=-8)
    return U(up, lo)


# ------------------------------------------------------------------ punctuation
def period_dot(p, x=300, y=None):
    r = p.dot
    return circle(x, r - 2 if y is None else y, r)


@glyph('.')
def g_period(p):
    return period_dot(p)


def g_comma(p, shoulder=0.1, tail_factor=1.0):
    """A teardrop drawn as geometry: the period's round head, and a tail between two circular arcs
    that leave the head with vertical tangents (outer arc from its rightmost point, inner arc from
    its lower left) and meet in a sharp tip below and to the left. Quotes are built from this."""
    r = p.dot
    cy = r - 2
    head = circle(300, cy, r)
    T = (300 - 0.8 * r * tail_factor, cy - 2.7 * r * tail_factor)  # tip
    a, b = T[0] - (300 + r), T[1] - cy
    Ro = -(a * a + b * b) / (2 * a)
    outer = circle(300 + r - Ro, cy, Ro)
    P = (300 - 0.45 * r, cy - 0.88 * r)               # inner arc leaves the head here
    a2, b2 = T[0] - P[0], T[1] - P[1]
    Ri = (a2 * a2 + b2 * b2) / (-2 * a2)
    inner = circle(P[0] - Ri, P[1], Ri)
    tail = I(outer, D(keep_below(cy), inner), keep_above(T[1]))
    return SU(head, tail, r * shoulder)


@glyph(',')
def g_comma_glyph(p):
    # Let the short descender survive rasterization beside the period at text sizes.
    return g_comma(p, tail_factor=1.3)


@glyph(':')
def g_colon(p):
    return U(period_dot(p), period_dot(p, y=p.xh - p.dot + 2))


@glyph(';')
def g_semicolon(p):
    return U(g_comma(p, tail_factor=1.3), period_dot(p, y=p.xh - p.dot + 2))


@glyph('!')
def g_excl(p):
    bottom = 0.28 if p.bold and p.italic else 0.34
    st = poly([(300 - p.OP * 0.78, p.cap), (300 + p.OP * 0.78, p.cap), (300 + p.OP * bottom, 230),
               (300 - p.OP * bottom, 230)])
    st = I(U(st, circle(300, p.cap - 2, p.OP * 0.78)), keep_below(p.cap + p.o))
    return U(st, period_dot(p))


@glyph('?')
def g_quest(p, terminal_ball_scale=1.0):
    S = p.S
    wt = p.pen.width(0) + 4
    turn = (340, 405, -130) if p.bold else (330, 400, -150)
    nodes = [(132, p.cap - 150, 80), (296, p.cap + p.o - wt / 2, 0), (472 - S * 0.5, p.cap - 180, -90),
             turn, (300, 300, -90), (300, 250 if p.bold else 230, -90)]
    h = stroke(nodes, p.pen, widths=[p.C, wt, S, S * 0.8, p.OP * 0.9, p.OP * 0.8])
    h = SU(h, circle(150, p.cap - 166, p.ball * terminal_ball_scale), p.k)
    return U(h, period_dot(p))


def quote_mark(p, x, top, ln=210, width_factor=1.0):
    return poly([(x - p.OP * 0.62 * width_factor, top), (x + p.OP * 0.62 * width_factor, top),
                 (x + p.OP * 0.26 * width_factor, top - ln),
                 (x - p.OP * 0.26 * width_factor, top - ln)])


@glyph('"')
def g_dquote(p):
    return U(quote_mark(p, 200, p.cap + 30), quote_mark(p, 400, p.cap + 30))


@glyph("'")
def g_squote(p):
    # Keep the ASCII apostrophe's wedge visible beside dots at small text sizes.
    return quote_mark(p, 300, p.cap + 30, ln=260, width_factor=1.25)


@glyph('`')
def g_grave(p):
    # In Bold, align both endpoint tangents with the actual diagonal so the taper edge doesn't
    # change facet just before the terminal cut.
    angle = -45 if p.bold else -40
    return stroke([(220, p.cap + 40, angle), (360, p.cap - 100, angle)], p.pen,
                  widths=[p.OP * 1.3, p.HC * 0.9])


@glyph('-')
def g_hyphen(p):
    w = p.OP * (0.9 if p.bold else 1.0)
    return rect(140, p.ma - w / 2 - 10, 460, p.ma + w / 2 - 10, r=4)


@glyph('_')
def g_under(p):
    return rect(30, -150, 570, -150 + p.OP * 0.9)


@glyph('+')
def g_plus(p):
    w = p.OP
    return U(rect(90, p.ma - w / 2, 510, p.ma + w / 2), rect(300 - w / 2, p.ma - 210, 300 + w / 2, p.ma + 210))


@glyph('=')
def g_equal(p):
    w = p.OP * 0.92
    g = 82 if p.bold else 76
    return U(rect(90, p.ma + g - w / 2, 510, p.ma + g + w / 2),
             rect(90, p.ma - g - w / 2, 510, p.ma - g + w / 2))


@glyph('<')
def g_less(p):
    w = p.OP * 0.95
    tip, end, h = 110, 486, 220
    slope = h / (end - tip)
    vertical = w * math.sqrt(1 + slope * slope)
    inner = tip + vertical / slope
    # Each arm is convex; overlap their inside edges so the outside makes
    # one miter rather than the notched meeting of two stroke caps.
    upper = poly([(tip, p.ma - 3), (end, p.ma + h),
                  (end, p.ma + h - vertical), (inner, p.ma - 3)])
    lower = poly([(tip, p.ma + 3), (inner, p.ma + 3),
                  (end, p.ma - h + vertical), (end, p.ma - h)])
    return U(upper, lower)


@glyph('>')
def g_greater(p):
    return mirror(g_less(p))


@glyph('/')
def g_slash(p):
    return diag(112, p.desc + 40, 488, p.asc + 30, dgw(112, 0, 488, 1000, p.OP * 1.05))


@glyph('\\')
def g_backslash(p):
    if not p.italic:
        return mirror(g_slash(p))
    # The italic shear makes a mirrored slash nearly vertical. Widen its
    # horizontal travel before shearing to retain a distinct backslash.
    return diag(512, p.desc + 40, 88, p.asc + 30, dgw(112, 0, 488, 1000, p.OP * 1.05))


@glyph('|')
def g_bar(p):
    return rect(300 - p.OP / 2, p.desc, 300 + p.OP / 2, p.asc + 40)


@glyph('(')
def g_lparen(p):
    nodes = [(432, p.asc + 40, 238), (240, p.ma, -90), (432, p.desc + 40, -58)]
    return stroke(nodes, p.pen, widths=[p.HC, p.S, p.HC])


@glyph(')')
def g_rparen(p):
    return mirror(g_lparen(p))


@glyph('[')
def g_lbrack(p):
    x0 = 214
    S = p.S * 0.96
    arm = p.Hb + (10 if p.bold else 4)
    return U(rect(x0, p.desc + 30, x0 + S, p.asc + 40), rect(x0, p.asc + 40 - arm, 452, p.asc + 40),
             rect(x0, p.desc + 30, 452, p.desc + 30 + arm))


@glyph(']')
def g_rbrack(p):
    return mirror(g_lbrack(p))


@glyph('{')
def g_lbrace(p):
    """Brace as one written stroke per half (Johnston: the pen makes the form). The terminal hooks
    over and thins, the stem keeps full weight, the stroke swings out to a sharp point on the maths
    axis. Turns are wide enough for the Bold pen (a tight square corner folds and cracks)."""
    S = p.OP * 1.12
    th = p.HC * 0.9
    x = 270
    top = p.asc + 30
    pen = Pen(S, th, angle=0, power=1.6)
    half = [(452, top - th / 2, 178), (x + 8, top - 120, -90), (x, p.ma + 120, -90),
            (166, p.ma + 6, 212)]
    widths = [th, S, S * (0.94 if p.bold else 1.0), th * 0.55]
    up = stroke(half, pen, widths=widths)
    lo = stroke([(xx, 2 * p.ma - yy, -d) for xx, yy, d in half], pen, widths=widths)
    tip = poly([(126, p.ma), (150 + S * 0.75, p.ma + S * 0.42), (150 + S * 0.75, p.ma - S * 0.42)])
    return close_ink(U(up, lo, tip), max(4, int(S * 0.12)))


@glyph('}')
def g_rbrace(p):
    return mirror(g_lbrace(p))


@glyph('~')
def g_tilde(p):
    w = p.OP
    nodes = [(92, p.ma - 40, 60), (210, p.ma + 70, 0), (390, p.ma - 70, 0), (508, p.ma + 40, 60)]
    mid = w * 0.82 if p.bold else None
    return stroke(nodes, Pen(w * 1.15, w * 0.85, angle=0), widths=[w * 0.9, mid, mid, w * 0.9])


@glyph('^')
def g_caret(p):
    w = p.OP * (0.88 if p.bold else 0.95)
    a = line(110, p.cap - 290, 300, p.cap + 10, w)
    b = line(300, p.cap + 10, 490, p.cap - 290, w)
    return I(U(a, b), keep_below(p.cap + 10))


@glyph('*')
def g_star(p):
    cx, cy = 300, p.cap - 170
    f = empty()
    for k in range(6):
        a = math.radians(90 + k * 60)
        L = 175
        tip = (cx + L * math.cos(a), cy + L * math.sin(a))
        w0 = p.OP * (0.32 if p.bold else 0.42)
        w1 = p.OP * 1.12
        pt = stroke([(cx, cy, math.degrees(a)), (tip[0], tip[1], math.degrees(a))],
                    Pen(w1, w0), widths=[w0, w1])
        f = U(f, pt, circle(tip[0] - math.cos(a) * w1 * 0.05, tip[1] - math.sin(a) * w1 * 0.05, w1 * 0.5))
    return f


@glyph('#')
def g_hash(p):
    w = p.OP * 0.92
    spread = 8 if p.bold else 0
    v1 = diag(220 - spread, -10, 254 - spread, p.cap - 10, dgw(0, 0, 34, 700, w))
    v2 = diag(372 + spread, -10, 406 + spread, p.cap - 10, dgw(0, 0, 34, 700, w))
    h1 = rect(80, 210 - w / 2, 532, 210 + w / 2)
    h2 = rect(68, 470 - w / 2, 520, 470 + w / 2)
    return U(v1, v2, h1, h2)


@glyph('$')
def g_dollar(p):
    x0, x1 = 300 - p.OP * 0.42, 300 + p.OP * 0.42
    if p.bold:
        # Bold: the S's counters are too narrow to be cut by a bar (they split into slivers); the
        # bar shows above and below the S only, as in most bold faces
        bar = U(rect(x0, p.cap - 60, x1, p.cap + 90), rect(x0, -100, x1, 60))
    else:
        bar = rect(x0, -100, x1, p.cap + 90)
    # where the bar runs close beside the S's curves it leaves thin lenses of white: fill them
    return close_ink(U(g_S(p), bar), 7)


@glyph('%')
def g_percent(p):
    """Two oval zeros with the figures' contrast (thick sides, thin top and bottom) and open
    counters, on a slash lighter than the zeros' stems."""
    # small-figure weights: ~0.5 of the capital stem, so the counters stay open in Bold too
    w = p.SC * (0.40 if p.bold else 0.47)
    a = ring(166, 546, 110, 130, w, p.C * 0.75, n=2.15, rot=0)
    b = ring(434, 152, 110, 130, w, p.C * 0.75, n=2.15, rot=0)
    d = diag(122, -12, 478, p.cap + 12, dgw(122, 0, 478, 700, p.OP * (0.72 if p.bold else 0.9)))
    return U(a, b, d)


@glyph('&')
def g_amp(p, upper_counter_open=0):
    """Transitional ampersand: a small upper loop whose left side flows straight down into the lower
    bowl (one stroke, same tangent and thickness where they meet), the bowl swinging round the bottom
    and rising into a serifed arm, and a leg from the loop's lower right, thin at the top and thick
    at the baseline. Text weights, open counters."""
    # terminal sizes: near-letter stroke weights and a large loop, so && stays a clear, dark,
    # full-height sign at 11-13 px (a light, fussy & shrinks to a squiggle there)
    S = p.SC * (0.8 if p.bold else 0.86)
    C = p.C * 1.1
    pen = Pen(S, C, angle=10, power=1.5)
    wt = pen.width(0) + 2
    lcx, lcy, lrx, lry = 268, 540, 112, 136
    lth = S * 0.6
    if p.bold:
        # Keep the outer loop and lower counter edge fixed; raise only the inner top edge.
        opening = upper_counter_open or 22
        loop = D(ellipse(lcx, lcy, lrx, lry, 2.1),
                 ellipse(lcx, lcy + opening / 2, lrx - lth,
                         lry - C + opening / 2, 2.1, -8))
    else:
        loop = ring(lcx, lcy, lrx, lry, lth, C, n=2.1, rot=-8)
    x_left, arm_y = 70, 330
    lower = stroke([(lcx - lrx + lth / 2, lcy - 6, -94), (x_left + S / 2, 200, -90),
                    (262, -p.o + wt / 2, 0), (404, 86, 46), (458, arm_y - 20, 78)],
                   pen, widths=[lth, S, wt, C * 1.3, C * 1.05])
    arm = foot(p, 400, 556, y=arm_y + 12, top=True)
    leg = I(line(300, 430, 534, 0, S * 0.7, S * 1.0), keep_above(0), keep_below(450))
    f = I(U(loop, SU(lower, arm, 12), leg), keep_above(-p.o))
    # A tiny enclosed gap at the arm weld grows when the proportional form is
    # widened; remove that isolated speck without altering the two counters.
    return clean_field(f, r=0, hole=600)


@glyph('@')
def g_at(p):
    """A single-storey a whose stem runs on into an outer ring of the same weight: open inner
    counter, ring opened at the lower right where the a's tail flows into it."""
    w = p.OP * (0.72 if p.bold else 0.78)
    cx, cy = 300, 304
    R, Ry = 266, 330
    outer = ring(cx, cy, R, Ry, w * 1.15, w * 0.68, n=2.1, rot=0)
    outer = D(outer, wedge(cx, cy, -68 if p.bold else -52, -8))
    ix = 270
    inner = ring(ix, cy, 112, 146, w * 0.95, w * 0.62, n=2.1, rot=0)
    sx = ix + 112 - w * 0.62
    st = rect(sx, cy - 150, sx + w * 1.25, cy + 146)
    (ex, ey), _ = ellipse_point(cx, cy, R - w * 0.58, Ry - w * 0.34, -8, 2.1)
    tail = stroke([(sx + w * 0.62, cy - 140, -70), (sx + 96, cy - 168, 12), (ex, ey, 70)],
                  Pen(w * 1.25, w * 0.7), widths=[w * 1.2, w * 0.9, w * 1.12])
    return SU(U(outer, inner, st), tail, 10)


@glyph(' ')
def g_space(p):
    return empty()


ORDER = ''.join(chr(c) for c in range(32, 127))


# ------------------------------------------------------------------ optical centering
# Horizontal shifts (font units) applied after drawing, so each glyph sits optically centred
# in its 600-unit cell. Derived from depth-limited side-area balance (center.py), applied at
# ~60%, with judgement overrides where the metric is unstable or a shift would hurt a pair.
SHIFT = {
    False: dict(B=10, C=9, D=5, E=12, F=16, K=6, L=10, P=11, R=8, J=-4,
                b=13, d=-13, p=13, q=-13, a=-6, e=5, f=-8, h=5, k=6, l=-12, m=2, n=4, t=-4, u=-3,
                **{'4': -8, '5': 5, '7': -4, '&': -14}),
    True: dict(A=-6, B=10, C=7, D=5, E=12, F=16, K=5, L=10, P=11, R=5, J=-8,
               b=13, d=-13, p=13, q=-13, a=-4, e=5, f=-10, g=-4, h=5, k=5, l=-12, m=2, n=4, t=-6, u=-3,
               **{'3': 6, '4': -12, '5': 8, '7': -6, '&': -16}),
}


def draw(ch, p, **kwargs):
    f = GLYPHS[ch](p, **kwargs) if kwargs else GLYPHS[ch](p)
    dx = int(SHIFT[p.bold].get(ch, 0))
    if ch in '0123456789' and xfigures.active(p):
        dx = 0                             # drawn in place (xfigures)
    if dx:
        f = np.roll(f, int(round(dx / E.STEP)), axis=1)
    return f
