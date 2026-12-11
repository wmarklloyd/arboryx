"""Arboryx Mono glyph engine.

Glyphs are built as signed distance fields (negative = ink) from primitives:
boxes, (super)ellipses, convex polygons, and variable-width pen strokes along
Hermite/Bezier centerlines. Smooth unions give bracketed serifs. The zero
level set is traced with marching squares and fitted with cubic Beziers,
then converted to TrueType quadratics.
"""
import math
import numpy as np
from skimage import measure

STEP = 1.0
X0, X1, Y0, Y1 = -330.0, 930.0, -340.0, 1020.0   # symmetric about x = 300; wide enough for proportional W, Œ, …
xs = np.arange(X0, X1 + STEP / 2, STEP, dtype=np.float32)
ys = np.arange(Y0, Y1 + STEP / 2, STEP, dtype=np.float32)
XX, YY = np.meshgrid(xs, ys)
SHAPE = XX.shape
BIG = np.float32(1e4)


def empty():
    return np.full(SHAPE, BIG, dtype=np.float32)


def _win(x0, y0, x1, y1, m=40.0):
    """Index window (row slice, col slice) of the grid around a bbox."""
    c0 = max(0, int((min(x0, x1) - m - X0) / STEP))
    c1 = min(SHAPE[1], int((max(x0, x1) + m - X0) / STEP) + 2)
    r0 = max(0, int((min(y0, y1) - m - Y0) / STEP))
    r1 = min(SHAPE[0], int((max(y0, y1) + m - Y0) / STEP) + 2)
    return slice(r0, r1), slice(c0, c1)


# ---------------------------------------------------------------- primitives
def rect(x0, y0, x1, y1, r=0.0):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    out = empty()
    rs, cs = _win(x0, y0, x1, y1)
    X, Y = XX[rs, cs], YY[rs, cs]
    dx = np.abs(X - cx) - hx
    dy = np.abs(Y - cy) - hy
    o = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0))
    i = np.minimum(np.maximum(dx, dy), 0)
    out[rs, cs] = o + i - r
    return out


def circle(cx, cy, r):
    out = empty()
    rs, cs = _win(cx - r, cy - r, cx + r, cy + r)
    out[rs, cs] = np.hypot(XX[rs, cs] - cx, YY[rs, cs] - cy) - r
    return out


def ellipse(cx, cy, rx, ry, n=2.0, rot=0.0):
    """Superellipse, approx distance via f/|grad f|. rot in degrees (CCW)."""
    out = empty()
    R = max(rx, ry)
    rs, cs = _win(cx - R, cy - R, cx + R, cy + R, m=60)
    X, Y = XX[rs, cs] - cx, YY[rs, cs] - cy
    if rot:
        a = math.radians(rot)
        X, Y = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
    u, v = np.abs(X / rx) + 1e-9, np.abs(Y / ry) + 1e-9
    s = u ** n + v ** n
    f = s ** (1.0 / n) - 1.0
    # analytic gradient (in rotated frame; rotation preserves magnitude)
    k = s ** (1.0 / n - 1.0)
    gx = k * u ** (n - 1) / rx
    gy = k * v ** (n - 1) / ry
    g = np.maximum(np.hypot(gx, gy), 1e-4)
    out[rs, cs] = f / g
    return out


def keep_right(x):
    return halfplane(x, 1e4, x, -1e4)


def keep_left(x):
    return halfplane(x, -1e4, x, 1e4)


def keep_above(y):
    return halfplane(-1e4, y, 1e4, y)


def keep_below(y):
    return halfplane(1e4, y, -1e4, y)


def halfplane(ax, ay, bx, by):
    """Keeps the region to the LEFT of the directed line a->b."""
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    return (((XX - ax) * dy - (YY - ay) * dx) / L).astype(np.float32)


def poly(pts):
    """Convex polygon (any winding)."""
    pts = [tuple(map(float, p)) for p in pts]
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
               for i in range(len(pts)))
    if area < 0:
        pts = pts[::-1]
    xs_ = [p[0] for p in pts]
    ys_ = [p[1] for p in pts]
    out = empty()
    rs, cs = _win(min(xs_), min(ys_), max(xs_), max(ys_))
    X, Y = XX[rs, cs], YY[rs, cs]
    d = None
    for i in range(len(pts)):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % len(pts)]
        ex, ey = bx - ax, by - ay
        L = math.hypot(ex, ey)
        if L < 1e-9:
            continue
        h = ((X - ax) * ey - (Y - ay) * ex) / L
        d = h if d is None else np.maximum(d, h)
    out[rs, cs] = d
    return out


def line(x0, y0, x1, y1, w0, w1=None):
    """Straight stroke with butt ends, width w0 -> w1."""
    if w1 is None:
        w1 = w0
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    return poly([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                 (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)])


# ---------------------------------------------------------------- operations
def U(*fs):
    fs = [f for f in fs if f is not None]
    out = fs[0]
    for f in fs[1:]:
        out = np.minimum(out, f)
    return out


def I(*fs):
    out = fs[0]
    for f in fs[1:]:
        out = np.maximum(out, f)
    return out


def D(a, *bs):
    for b in bs:
        a = np.maximum(a, -b)
    return a


def SU(a, b, k):
    """Smooth union (polynomial smin) -> fillet/bracket of radius ~k."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def SUF(a, b, k):
    """Smooth union that keeps flat outer faces flat: the bracket of a serif (b) on a stem (a).

    SU adds up to k/4 of ink wherever the two shapes are both within k, which includes the outside of a face they
    share: a serif and a stem that both end on the cap line bulge above it by k/4 (5.5 units in the Regular; the
    humps on B K L M N R U ... of the traced Regulars, found 2026-12-11). Here the serif's outer face is the side
    (top or bottom) past which the stem does not continue in most of the serif's columns; in each column of the
    serif (widened by k), nothing is added beyond the hard union's own extreme on that side. The fillet under the
    serif, on its inner side, stays."""
    s = SU(a, b, k)
    hard = np.minimum(a, b)
    bink = b < 0
    cols = np.where(bink.any(axis=0))[0]
    if cols.size == 0:
        return s
    rows = np.where(bink.any(axis=1))[0]
    b_lo, b_hi = rows[0], rows[-1]
    a_ink = a[:, cols] < 0
    below = a_ink[:b_lo].any(axis=0).mean()           # share of the serif's columns where the stem goes on down
    above = a_ink[b_hi + 1:].any(axis=0).mean()
    c0, c1 = max(cols[0] - int(k), 0), min(cols[-1] + int(k), a.shape[1] - 1)
    ink = hard[:, c0:c1 + 1] < 0
    has = ink.any(axis=0)
    r = np.arange(a.shape[0])[:, None]
    mask = np.zeros_like(ink)
    if below < 0.25:                                   # outer face at the bottom (a foot)
        low = np.where(has, ink.argmax(axis=0), a.shape[0])
        mask |= r < low[None, :]
    if above < 0.25:                                   # outer face at the top (a head serif)
        high = np.where(has, a.shape[0] - 1 - ink[::-1].argmax(axis=0), -1)
        mask |= r > high[None, :]
    if not mask.any():
        return s
    out = s.copy()
    band = out[:, c0:c1 + 1]
    band[mask] = hard[:, c0:c1 + 1][mask]
    return out


def SD(a, b, k):
    """Smooth difference."""
    return -SU(-a, b, k)


def offset(f, d):
    return f - d


# ---------------------------------------------------------------- pen strokes
def _dir(deg):
    a = math.radians(deg)
    return math.cos(a), math.sin(a)


def _handles(p0, d0, p3, d1, tension=1.0):
    """Metafont-like handle lengths from the tangent-line intersection."""
    (x0, y0), (x3, y3) = p0, p3
    chord = math.hypot(x3 - x0, y3 - y0)
    # intersection of p0 + s*d0 and p3 - t*d1
    det = d0[0] * (-d1[1]) - d0[1] * (-d1[0])
    h0 = h1 = chord * 0.39
    if abs(det) > 1e-6:
        rx, ry = x3 - x0, y3 - y0
        s = (rx * (-d1[1]) - ry * (-d1[0])) / det
        t = (d0[0] * ry - d0[1] * rx) / det
        if s > 0 and t > 0:
            cosphi = max(-1.0, min(1.0, d0[0] * d1[0] + d0[1] * d1[1]))
            phi = math.acos(cosphi)  # turning angle
            if phi > 1e-3:
                ratio = (4.0 / 3.0) * math.tan(phi / 4) / math.tan(phi / 2)
            else:
                ratio = 2.0 / 3.0
            h0, h1 = s * ratio, t * ratio
            if phi < math.radians(28):
                h0 = h1 = chord / 3
            h0 = max(min(h0, chord * 0.62), chord * 0.18)
            h1 = max(min(h1, chord * 0.62), chord * 0.18)
    return h0 * tension, h1 * tension


def bezier_path(nodes):
    """nodes: [(x, y, angle_deg, opts)] -> list of cubic segments."""
    segs = []
    for i in range(len(nodes) - 1):
        a, b = nodes[i], nodes[i + 1]
        p0, p3 = (a[0], a[1]), (b[0], b[1])
        d0, d1 = _dir(a[2]), _dir(b[2])
        ta = a[3].get('out', a[3].get('t', 1.0)) if len(a) > 3 else 1.0
        tb = b[3].get('in', b[3].get('t', 1.0)) if len(b) > 3 else 1.0
        h0, h1 = _handles(p0, d0, p3, d1)
        p1 = (p0[0] + d0[0] * h0 * ta, p0[1] + d0[1] * h0 * ta)
        p2 = (p3[0] - d1[0] * h1 * tb, p3[1] - d1[1] * h1 * tb)
        segs.append((p0, p1, p2, p3))
    return segs


def _bez(seg, t):
    p0, p1, p2, p3 = [np.array(p, dtype=float) for p in seg]
    t = np.asarray(t)[:, None]
    mt = 1 - t
    pos = mt ** 3 * p0 + 3 * mt ** 2 * t * p1 + 3 * mt * t ** 2 * p2 + t ** 3 * p3
    der = 3 * mt ** 2 * (p1 - p0) + 6 * mt * t * (p2 - p1) + 3 * t ** 2 * (p3 - p2)
    return pos, der


class Pen:
    """Contrast model: width depends on stroke direction (transitional stress)."""

    def __init__(self, thick, thin, angle=10.0, power=1.6):
        self.thick, self.thin, self.angle, self.power = thick, thin, angle, power

    def width(self, theta_deg):
        s = abs(math.sin(math.radians(theta_deg - self.angle)))
        return self.thin + (self.thick - self.thin) * s ** self.power


def _convex(q):
    """True when the quad's corners all turn the same way (a simple convex quadrilateral)."""
    sg = 0
    for i in range(4):
        ax, ay = q[i]
        bx, by = q[(i + 1) % 4]
        cx, cy = q[(i + 2) % 4]
        z = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
        if abs(z) < 1e-9:
            continue
        s = 1 if z > 0 else -1
        if sg and s != sg:
            return False
        sg = s
    return True


def stroke(nodes, pen, widths=None, step=5.0, return_outline=False):
    """Variable-width stroke. nodes as in bezier_path; widths: per-node width or None
    (None -> pen model). Between nodes widths blend with smoothstep."""
    segs = bezier_path(nodes)
    if widths is None:
        widths = [None] * len(nodes)
    L, R = [], []
    for si, seg in enumerate(segs):
        # sample length
        pos, der = _bez(seg, np.linspace(0, 1, 50))
        length = np.sum(np.hypot(*np.diff(pos, axis=0).T))
        n = max(8, int(length / step))
        ts = np.linspace(0, 1, n + 1)
        if si > 0:
            ts = ts[1:]
        pos, der = _bez(seg, ts)
        wa, wb = widths[si], widths[si + 1]
        for t, p, d in zip(ts, pos, der):
            dl = math.hypot(d[0], d[1])
            if dl < 1e-9:
                continue
            tx, ty = d[0] / dl, d[1] / dl
            th = math.degrees(math.atan2(ty, tx))
            pw = pen.width(th)
            a = pw if wa is None else wa
            b = pw if wb is None else wb
            s = t * t * (3 - 2 * t)
            w = a * (1 - s) + b * s
            nx, ny = -ty, tx
            L.append((p[0] + nx * w / 2, p[1] + ny * w / 2))
            R.append((p[0] - nx * w / 2, p[1] - ny * w / 2))
    out = empty()
    for i in range(len(L) - 1):
        q = [R[i], R[i + 1], L[i + 1], L[i]]
        if _convex(q):
            out = np.minimum(out, poly(q))
        else:
            # where the stroke bends sharply while its width changes, a segment's quad twists or
            # turns concave; poly() assumes a convex shape and would leave a white crack across the
            # stroke. Triangles on both diagonals cover the quad whatever its shape.
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[0], q[1], q[3]), (q[1], q[2], q[3])):
                (ax, ay), (bx, by), (cx, cy) = t
                if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) > 2.0:    # skip slivers (a flat
                    out = np.minimum(out, poly(t))                              # triangle is a line)
    # exact magnitude: distance to the stroke outline, sign from the quad union
    outline = L + R[::-1]
    dist = empty()
    m = 30.0
    for i in range(len(outline)):
        ax, ay = outline[i]
        bx, by = outline[(i + 1) % len(outline)]
        rs, cs = _win(ax, ay, bx, by, m=m)
        X, Y = XX[rs, cs], YY[rs, cs]
        ex, ey = bx - ax, by - ay
        ll = ex * ex + ey * ey
        if ll < 1e-12:
            dd = np.hypot(X - ax, Y - ay)
        else:
            t = np.clip(((X - ax) * ex + (Y - ay) * ey) / ll, 0, 1)
            dd = np.hypot(X - ax - t * ex, Y - ay - t * ey)
        dist[rs, cs] = np.minimum(dist[rs, cs], dd)
    near = dist < m
    inside = out < 0.05
    # specks: a triangle's tip can leave a pixel or two of 'inside' off the stroke; drop them
    from scipy.ndimage import label as _label
    lab, n = _label(inside)
    if n > 1:
        sz = np.bincount(lab.ravel())
        # Component sizes are specified in square font units, not grid cells.
        tiny = sz * STEP * STEP < 12
        tiny[0] = False
        if tiny.any():
            inside = inside & ~tiny[lab]
    out = np.where(inside, -np.minimum(dist, m), np.where(near, dist, out)).astype(np.float32)
    # Where a heavy stroke turns tightly its inner outline loops back on itself; the loop lies in
    # white space, and the distance to it claims ink where there is none (or white inside the ink).
    # Invisible at offset 0, but any later emboldening or erosion turns it into ghost fragments.
    # Bound the field by the exact distance to the stroke's own pixels, in a window around it.
    pts = np.array(L + R)
    x0, y0 = pts.min(0) - m - 2
    x1, y1 = pts.max(0) + m + 2
    rs, cs = _win(x0, y0, x1, y1)
    ins = inside[rs, cs]
    if ins.any() and not ins.all():
        from scipy.ndimage import distance_transform_edt as _edt
        # Convert distances to font units before combining them with the
        # analytic distance field. A grid cell is STEP units wide.
        d_out = (_edt(~ins) - 0.5) * STEP
        d_in = (_edt(ins) - 0.5) * STEP
        w = out[rs, cs]
        out[rs, cs] = np.where(ins, np.minimum(w, -np.maximum(np.minimum(-w, m), d_in - 0.5)),
                               np.maximum(w, np.minimum(d_out - 0.5, m))).astype(np.float32)
    if return_outline:
        return out, L, R
    return out


def path_points(nodes, n=200):
    segs = bezier_path(nodes)
    pts = []
    for seg in segs:
        pos, der = _bez(seg, np.linspace(0, 1, n))
        pts.append((pos, der))
    return pts


def stroke_end(nodes, which='end'):
    """Return (point, unit tangent) at the start or end of a node path."""
    segs = bezier_path(nodes)
    seg = segs[-1] if which == 'end' else segs[0]
    t = 1.0 if which == 'end' else 0.0
    pos, der = _bez(seg, [t])
    d = der[0] / np.linalg.norm(der[0])
    return pos[0], d


def ellipse_point(cx, cy, rx, ry, ang_deg, n=2.0):
    """Point on a superellipse at polar angle ang (from center) and outward normal."""
    a = math.radians(ang_deg)
    c, s = math.cos(a), math.sin(a)
    # radius along direction for superellipse
    r = 1.0 / ((abs(c) / rx) ** n + (abs(s) / ry) ** n) ** (1.0 / n)
    x, y = cx + r * c, cy + r * s
    # normal via gradient
    u, v = (x - cx) / rx, (y - cy) / ry
    gx = math.copysign(abs(u) ** (n - 1), u) / rx
    gy = math.copysign(abs(v) ** (n - 1), v) / ry
    g = math.hypot(gx, gy)
    return (x, y), (gx / g, gy / g)


def wedge(cx, cy, a0, a1, R=900.0):
    """Angular sector from center between polar angles a0..a1 (deg, CCW, span<180)."""
    pts = [(cx, cy)]
    k = max(2, int(abs(a1 - a0) / 20) + 1)
    for i in range(k + 1):
        a = math.radians(a0 + (a1 - a0) * i / k)
        pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    return poly(pts)


# ---------------------------------------------------------------- tracing + fitting
def trace(field):
    """Return list of closed contours (Nx2 arrays, font units)."""
    f = field.copy()
    f[0, :] = f[-1, :] = f[:, 0] = f[:, -1] = BIG
    cs = measure.find_contours(f, 0.0)
    out = []
    for c in cs:
        pts = np.stack([X0 + c[:, 1] * STEP, Y0 + c[:, 0] * STEP], axis=1)
        if np.linalg.norm(pts[0] - pts[-1]) < 1e-6:
            pts = pts[:-1]
        # dedupe
        keep = [0]
        for i in range(1, len(pts)):
            if np.linalg.norm(pts[i] - pts[keep[-1]]) > 0.08:
                keep.append(i)
        pts = pts[keep]
        if len(pts) < 6:
            continue
        a = _area(pts)
        if abs(a) < 6:
            continue
        out.append(pts)
    return out


def _area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def _bezier_fit(pts, t0, t1, tol, depth=0):
    n = len(pts)
    if n == 2 or depth > 12:
        d = np.linalg.norm(pts[-1] - pts[0]) / 3
        return [(pts[0], pts[0] + t0 * d, pts[-1] + t1 * d, pts[-1])]
    u = _chord(pts)
    bez = _gen(pts, u, t0, t1)
    err, split = _maxerr(pts, bez, u)
    if err < tol:
        return [bez]
    if err < tol * 6:
        for _ in range(8):
            u = _reparam(pts, bez, u)
            bez = _gen(pts, u, t0, t1)
            err, split = _maxerr(pts, bez, u)
            if err < tol:
                return [bez]
    split = max(1, min(n - 2, split))
    tc = pts[split - 1] - pts[split + 1]
    tc = tc / (np.linalg.norm(tc) + 1e-12)
    return (_bezier_fit(pts[:split + 1], t0, tc, tol, depth + 1) +
            _bezier_fit(pts[split:], -tc, t1, tol, depth + 1))


def _chord(pts):
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    return d / d[-1]


def _bp(b, u):
    p0, p1, p2, p3 = b
    u = u[:, None]
    mu = 1 - u
    return mu ** 3 * p0 + 3 * mu ** 2 * u * p1 + 3 * mu * u ** 2 * p2 + u ** 3 * p3


def _gen(pts, u, t0, t1):
    p0, p3 = pts[0], pts[-1]
    uu = u[:, None]
    b0 = (1 - uu) ** 3
    b1 = 3 * uu * (1 - uu) ** 2
    b2 = 3 * uu ** 2 * (1 - uu)
    b3 = uu ** 3
    A1 = t0[None, :] * b1
    A2 = t1[None, :] * b2
    C = np.array([[np.sum(A1 * A1), np.sum(A1 * A2)], [np.sum(A1 * A2), np.sum(A2 * A2)]])
    tmp = pts - (p0 * (b0 + b1) + p3 * (b2 + b3))
    Xv = np.array([np.sum(A1 * tmp), np.sum(A2 * tmp)])
    det = C[0, 0] * C[1, 1] - C[0, 1] * C[1, 0]
    seg = np.linalg.norm(p3 - p0)
    if abs(det) > 1e-12:
        a1 = (Xv[0] * C[1, 1] - Xv[1] * C[0, 1]) / det
        a2 = (C[0, 0] * Xv[1] - C[1, 0] * Xv[0]) / det
    else:
        a1 = a2 = seg / 3
    eps = 1e-6 * seg
    if a1 < eps or a2 < eps or a1 > seg * 2 or a2 > seg * 2:
        a1 = a2 = seg / 3
    return (p0, p0 + t0 * a1, p3 + t1 * a2, p3)


def _maxerr(pts, b, u):
    q = _bp(b, u)
    d = np.linalg.norm(q - pts, axis=1)
    i = int(np.argmax(d))
    return d[i], i


def _reparam(pts, b, u):
    p0, p1, p2, p3 = b
    t = u[:, None]
    mt = 1 - t
    q = mt ** 3 * p0 + 3 * mt ** 2 * t * p1 + 3 * mt * t ** 2 * p2 + t ** 3 * p3
    q1 = 3 * mt ** 2 * (p1 - p0) + 6 * mt * t * (p2 - p1) + 3 * t ** 2 * (p3 - p2)
    q2 = 6 * mt * (p2 - 2 * p1 + p0) + 6 * t * (p3 - 2 * p2 + p1)
    num = np.einsum('ij,ij->i', q - pts, q1)
    den = np.einsum('ij,ij->i', q1, q1) + np.einsum('ij,ij->i', q - pts, q2)
    ok = np.abs(den) > 1e-12
    out = u.copy()
    out[ok] = np.clip(u[ok] - num[ok] / den[ok], 0, 1)
    return out


def _arclen(p):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])


def fit_contour(pts, tol=0.5, corner_deg=32.0, win=3.5):
    """Closed polyline -> list of segments ('L', p0, p1) / ('C', p0, p1, p2, p3)."""
    n = len(pts)
    P = np.vstack([pts, pts, pts])
    s = _arclen(P)
    base = n
    J = np.arange(base, base + n)
    A = np.searchsorted(s, s[J] - win, side='right') - 1
    B = np.searchsorted(s, s[J] + win, side='left')
    A = np.clip(A, 0, len(P) - 1)
    B = np.clip(B, 0, len(P) - 1)
    v1 = P[J] - P[A]
    v2 = P[B] - P[J]
    c = np.einsum('ij,ij->i', v1, v2) / (np.linalg.norm(v1, axis=1) * np.linalg.norm(v2, axis=1) + 1e-12)
    ang = np.degrees(np.arccos(np.clip(c, -1, 1)))
    corners = []
    flagged = ang > corner_deg
    i = 0
    visited = np.zeros(n, bool)
    for i in range(n):
        if flagged[i] and not visited[i]:
            # cluster
            j = i
            cl = []
            while flagged[j % n] and not visited[j % n]:
                visited[j % n] = True
                cl.append(j % n)
                j += 1
            k = i - 1
            while flagged[k % n] and not visited[k % n]:
                visited[k % n] = True
                cl.append(k % n)
                k -= 1
            best = max(cl, key=lambda q: ang[q])
            corners.append(best)
    corners = sorted(set(corners))

    # extrema splits (horizontal / vertical tangents) on curved parts
    A2 = np.clip(np.searchsorted(s, s[J] - 2.0, side='right') - 1, 0, len(P) - 1)
    B2 = np.clip(np.searchsorted(s, s[J] + 2.0, side='left'), 0, len(P) - 1)
    T = P[B2] - P[A2]
    T = T / (np.linalg.norm(T, axis=1)[:, None] + 1e-12)
    ext = []
    for comp in (0, 1):
        sgn = np.sign(T[:, comp])
        sj = np.roll(sgn, -1)
        angj = np.roll(ang, -1)
        hit = (sgn != 0) & (sj != 0) & (sgn != sj) & ~((ang < 0.4) & (angj < 0.4))
        for i in np.where(hit)[0]:
            j = (i + 1) % n
            k = i if abs(T[i, comp]) < abs(T[j, comp]) else j
            ext.append((int(k), 1 - comp))  # tangent axis: horizontal if y-extreme
    splits = {c: None for c in corners}
    for k, axis in ext:
        if any(min(abs(k - c), n - abs(k - c)) < 4 for c in corners):
            continue
        if any(min(abs(k - c), n - abs(k - c)) < 4 for c in splits if splits[c] is None):
            continue
        splits[k] = axis
    if not splits:
        # closed smooth curve without extrema (unlikely) -> split at two points
        splits = {0: None, n // 2: None}
    keys = sorted(splits)
    if len(keys) == 1:
        keys = [keys[0], (keys[0] + n // 2) % n]
        splits[keys[1]] = None
        keys = sorted(keys)
    segs = []
    for qi in range(len(keys)):
        a = keys[qi]
        b = keys[(qi + 1) % len(keys)]
        if b <= a:
            run = np.vstack([pts[a:], pts[:b + 1]])
        else:
            run = pts[a:b + 1]
        if len(run) < 2:
            continue
        p0, p1 = run[0], run[-1]
        chord = p1 - p0
        cl = np.linalg.norm(chord)
        if cl < 1e-6:
            continue
        nrm = np.array([-chord[1], chord[0]]) / cl
        dev = np.max(np.abs((run - p0) @ nrm))
        if dev < 0.45:
            segs.append(('L', p0, p1))
            continue

        def end_tan(run, at_start, key):
            ax = splits.get(key)
            if at_start:
                t = run[min(len(run) - 1, 3)] - run[0]
                ss = _arclen(run)
                idx = np.searchsorted(ss, min(ss[-1] * 0.25, 3.0))
                t = run[max(1, idx)] - run[0]
            else:
                ss = _arclen(run[::-1])
                idx = np.searchsorted(ss, min(ss[-1] * 0.25, 3.0))
                t = run[::-1][max(1, idx)] - run[-1]
            t = t / (np.linalg.norm(t) + 1e-12)
            if ax is not None:
                if ax == 0:  # horizontal tangent
                    t = np.array([math.copysign(1.0, t[0]), 0.0])
                else:
                    t = np.array([0.0, math.copysign(1.0, t[1])])
            return t

        t0 = end_tan(run, True, a)
        t1 = end_tan(run, False, b)
        # at smooth (non-corner) splits, use the shared smooth tangent
        if a not in corners and splits.get(a) is None:
            tt = T[a]
            t0 = tt if np.dot(tt, t0) > 0 else -tt
        if b not in corners and splits.get(b) is None:
            tt = T[b]
            t1 = tt if np.dot(tt, t1) > 0 else -tt
        for bz in _bezier_fit(run, t0, t1, tol):
            segs.append(('C',) + tuple(bz))
    return segs


def field_to_glyph(field, pen_factory):
    """Trace + fit; draw into a TT pen. Returns bounds."""
    from fontTools.pens.cu2quPen import Cu2QuPen
    contours = trace(field)
    tt = pen_factory()
    cp = Cu2QuPen(tt, max_err=0.35, reverse_direction=False)
    for c in contours:
        # TrueType: ink on the right -> outer contours clockwise.
        segs = fit_contour(c)
        if not segs:
            continue
        cp.moveTo(tuple(map(float, segs[0][1])))
        for sg in segs:
            if sg[0] == 'L':
                cp.lineTo(tuple(map(float, sg[2])))
            else:
                cp.curveTo(tuple(map(float, sg[2])), tuple(map(float, sg[3])), tuple(map(float, sg[4])))
        cp.closePath()
    return tt, contours
