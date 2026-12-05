"""Box drawing (U+2500-257F), block elements (U+2580-259F), geometric shapes.
Box glyphs span the full line box (descent -280 to ascent 960) so they join between lines."""
import math
import unicodedata
import numpy as np
from xcore import reg, field, shift, mirror_x, mirror_y, rot180
from engine import rect, circle, ellipse, poly, line, U, I, D, SU, empty, keep_above, keep_below, keep_left, keep_right
import glyphs as G

YB, YT = -280, 960          # line box
CX, CY = 300, (YB + YT) / 2  # 340
# Terminal cell widths are rounded to integer pixels. Extend joining line ends
# enough to overlap the neighboring cell at small sizes after rasterization.
LINE_LEFT, LINE_RIGHT = -82, 682
# Carry vertical joins into the existing Windows metric margins without
# increasing ascent or descent; rounded line heights otherwise expose seams.
LINE_BOTTOM, LINE_TOP = -306, 1008


def wts(p):
    light = 66 if not p.bold else 100
    heavy = light * 2.1
    gap = 180 if p.bold else 120  # keep the paired channel proportional to rail weight
    return light, heavy, gap


def _parse(name):
    """Return {dir: weight} with dirs in L R U D and weights 'light','heavy','double'."""
    n = name.replace('BOX DRAWINGS ', '')
    segs = {}
    dirs_of = {'LEFT': 'L', 'RIGHT': 'R', 'UP': 'U', 'DOWN': 'D', 'HORIZONTAL': 'LR', 'VERTICAL': 'UD'}
    parts = n.split(' AND ')
    default = None
    for w in ('LIGHT', 'HEAVY', 'DOUBLE'):
        if n.startswith(w + ' '):
            default = w.lower()
    parsed = []
    for part in parts:
        words = part.split()
        weight = None
        dirs = ''
        for wd in words:
            if wd in ('LIGHT', 'HEAVY', 'DOUBLE', 'SINGLE'):
                weight = {'SINGLE': 'light'}.get(wd, wd.lower())
            elif wd in dirs_of:
                dirs += dirs_of[wd]
        parsed.append([dirs, weight])
    # parts without weight inherit the nearest weight (prefer the following part, else default)
    for i, (dirs, w) in enumerate(parsed):
        if w is None:
            later = [x[1] for x in parsed[i + 1:] if x[1]]
            earlier = [x[1] for x in parsed[:i] if x[1]]
            parsed[i][1] = (earlier[-1] if earlier else (later[0] if later else default or 'light'))
    for dirs, w in parsed:
        for d in dirs:
            segs[d] = w
    return segs


def _seg(d, x0, t, vertical_ends=(LINE_BOTTOM, LINE_TOP)):
    """Rectangle for a segment from the centre toward direction d, line thickness t, starting at x0
    distance from centre (negative extends past centre)."""
    if d == 'L':
        return rect(LINE_LEFT, CY - t / 2, CX + x0, CY + t / 2)
    if d == 'R':
        return rect(CX - x0, CY - t / 2, LINE_RIGHT, CY + t / 2)
    if d == 'U':
        return rect(CX - t / 2, CY - x0, CX + t / 2, vertical_ends[1])
    return rect(CX - t / 2, vertical_ends[0], CX + t / 2, CY + x0)


def _double(d, x0, light, gap, outer=True, both=None):
    pass


def box(p, segs, vertical_ends=(LINE_BOTTOM, LINE_TOP), mixed_join_overlap=None, horizontal_join_overlap=None):
    light, heavy, gap = wts(p)
    T = {'light': light, 'heavy': heavy}
    maxw = max([T.get(w, light) for w in segs.values()] + [light])
    f = empty()
    doubles = {d for d, w in segs.items() if w == 'double'}
    singles = {d: w for d, w in segs.items() if w != 'double'}
    for d, w in singles.items():
        start = maxw / 2
        perp_light = False
        horizontal_light = False
        if w == 'heavy':
            perp_light = any(sw == 'light' and ((d in 'LR') != (other in 'LR'))
                             for other, sw in singles.items())
            horizontal_light = (horizontal_join_overlap is not None and d in 'LR'
                                and singles.get('R' if d == 'L' else 'L') == 'light')
        if perp_light and mixed_join_overlap is not None:
            start = light / 2 + mixed_join_overlap
        elif horizontal_light:
            start = light / 2 + horizontal_join_overlap
        f = U(f, _seg(d, start, T[w], vertical_ends))
    if doubles:
        g2 = gap / 2
        if not singles:
            # pipe minus channel: correct double-line joins
            pipe = empty()
            chan = empty()
            for d in doubles:
                pipe = U(pipe, _seg(d, g2 + light / 2, gap + light, vertical_ends))
                chan = U(chan, _seg(d, g2 - light / 2, gap - light, vertical_ends))
            f = U(f, D(pipe, chan))
        else:
            # double lines meeting a single line: run up to the single line
            sw = max(T[w] for w in singles.values())
            perp_present = any((d in 'LR') != (s in 'LR') for s in singles for d in doubles)
            for d in doubles:
                st = (-sw / 2) if perp_present else (g2 + light / 2)
                if d in 'LR':
                    for off in (-g2, g2):
                        r = _seg(d, st if perp_present else g2 + light / 2, light, vertical_ends)
                        f = U(f, shift(r, 0, off))
                else:
                    for off in (-g2, g2):
                        r = _seg(d, st if perp_present else g2 + light / 2, light, vertical_ends)
                        f = U(f, shift(r, off, 0))
            # a double crossing a single stops at the single line (handled by start offset)
    return f


def _bold_2556_corner(p, radius=24):
    """Fair both double-down rail starts into the light left arm."""
    light, _, gap = wts(p)
    arm = _seg('L', light / 2, light)
    down = _seg('D', -light / 2, light)
    left = shift(down, -gap / 2, 0)
    right = shift(down, gap / 2, 0)
    return SU(SU(arm, left, radius), right, radius)


def _bold_2558_corner(p, radius=24):
    """Fair the paired right rails into the single upstroke."""
    light, _, gap = wts(p)
    stem = _seg('U', light / 2, light)
    rail = _seg('R', -light / 2, light)
    upper = shift(rail, 0, gap / 2)
    lower = shift(rail, 0, -gap / 2)
    return SU(SU(stem, upper, radius), lower, radius)


def _bold_2559_corner(p, radius=24):
    """Fair the paired up rails into the single right arm."""
    light, _, gap = wts(p)
    arm = _seg('R', light / 2, light)
    rail = _seg('U', -light / 2, light)
    left = shift(rail, -gap / 2, 0)
    right = shift(rail, gap / 2, 0)
    return SU(SU(arm, left, radius), right, radius)


def _bold_255c_corner(p, radius=24):
    """Fair the paired up rails into the single left arm."""
    light, _, gap = wts(p)
    arm = _seg('L', light / 2, light)
    rail = _seg('U', -light / 2, light)
    left = shift(rail, -gap / 2, 0)
    right = shift(rail, gap / 2, 0)
    return SU(SU(arm, left, radius), right, radius)


def _bold_255b_corner(p, radius=24):
    """Shape the lower left rail's toe into the single upstroke."""
    light, _, gap = wts(p)
    stem = _seg('U', light / 2, light)
    rail = _seg('L', -light / 2, light)
    upper = shift(rail, 0, gap / 2)
    lower = shift(rail, 0, -gap / 2)
    return SU(U(stem, upper), lower, radius)


def _bold_2553_corner(p, radius=24):
    """Fair the paired down rails into the single right arm."""
    light, _, gap = wts(p)
    arm = _seg('R', light / 2, light)
    down = _seg('D', -light / 2, light)
    left = shift(down, -gap / 2, 0)
    right = shift(down, gap / 2, 0)
    return SU(SU(arm, left, radius), right, radius)


def _double_horizontal_down_single(p, side, radius_factor=0.20):
    """Fair the shallow shoulder where the raised double rail meets the down leg."""
    light, _, gap = wts(p)
    leg = _seg('D', light / 2, light)
    rail = _seg(side, -light / 2, light)
    raised = shift(rail, 0, gap / 2)
    lower = shift(rail, 0, -gap / 2)
    return U(SU(leg, raised, light * radius_factor), lower)


def _double_vertical_through_branch(p, side, overlap_factor=0.24):
    """Keep both uprights continuous and land the single branch on the inner rail."""
    light, _, gap = wts(p)
    rails = empty()
    for offset in (-gap / 2, gap / 2):
        rails = U(rails, rect(CX + offset - light / 2, LINE_BOTTOM,
                              CX + offset + light / 2, LINE_TOP))
    overlap = light * overlap_factor
    reach = gap / 2 - light / 2 + overlap
    branch = _seg(side, reach, light)
    return U(rails, branch)


def _double_horizontal_crossing_down(p, overlap_factor=0.20):
    """Carry the single downstem into the upper rail of U+2564."""
    light, _, gap = wts(p)
    overlap = light * overlap_factor
    stem = _seg('D', light / 2 + overlap, light)
    rails = empty()
    for offset in (-gap / 2, gap / 2):
        reach = -light / 2 + overlap
        left = shift(_seg('L', reach, light), 0, offset)
        right = shift(_seg('R', reach, light), 0, offset)
        rails = U(rails, left, right)
    return U(stem, rails)


def _heavy_vertical_light_cross(p, radius_factor=0.18):
    """Rebuild U+2542's light arms into the heavy spine with a short fairing."""
    light, heavy, _ = wts(p)
    spine = U(_seg('U', 0, heavy), _seg('D', 0, heavy))
    arms = U(_seg('L', heavy / 2, light), _seg('R', heavy / 2, light))
    return SU(spine, arms, light * radius_factor)


def _heavy_vertical_side_cross(p, cp, radius_factor=0.18):
    """Fair only the exposed shoulder where the light side arm meets the heavy spine."""
    light, heavy, _ = wts(p)
    spine = U(_seg('U', 0, heavy), _seg('D', 0, heavy))
    heavy_side = 'L' if cp == 0x2549 else 'R'
    light_side = 'R' if cp == 0x2549 else 'L'
    heavy_arm = _seg(heavy_side, heavy / 2, heavy)
    light_arm = _seg(light_side, heavy / 2, light)
    return U(heavy_arm, SU(spine, light_arm, light * radius_factor))


def _bold_2521_shoulder(p, depth_factor=0.44):
    """Ease the lower shoulder of the heavy U/right elbow into the light downstem.

    Replace a short section of the heavy elbow's lower edge with a concave cubic that leaves
    the light stem vertically and returns tangent to the horizontal arm. The cut is tiled from
    convex quads because engine.poly() accepts convex polygons only.
    """
    light, heavy, _ = wts(p)
    elbow = U(_seg('U', heavy / 2, heavy), _seg('R', heavy / 2, heavy))
    down = _seg('D', heavy / 2, light)
    x0 = CX + light / 2
    x1 = CX + heavy / 2 + light * 0.24
    # The light downstroke meets the underside of the right branch here.
    y0 = CY - heavy / 2
    depth = light * depth_factor
    p0, p1 = (x0, y0), (x0, y0 + depth)
    p2, p3 = (x1 - (x1 - x0) * 0.32, y0), (x1, y0)
    curve = []
    for step in range(25):
        t = step / 24
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        curve.append((x, y))
    cut = U(*(poly([curve[i], curve[i + 1], (curve[i + 1][0], y0 + 1),
                    (curve[i][0], y0 + 1)]) for i in range(len(curve) - 1)))
    return U(D(elbow, cut), down)


def _bold_2522_shoulder(p, depth_factor=0.44):
    """Ease the top shoulder where the light upstroke enters the heavy right/down elbow."""
    light, heavy, _ = wts(p)
    elbow = U(_seg('D', heavy / 2, heavy), _seg('R', heavy / 2, heavy))
    up = _seg('U', heavy / 2, light)
    x0 = CX + light / 2
    x1 = CX + heavy / 2 + light * 0.24
    y0 = CY + heavy / 2
    depth = light * depth_factor
    p0, p1 = (x0, y0), (x0, y0 - depth)
    p2, p3 = (x1 - (x1 - x0) * 0.32, y0), (x1, y0)
    curve = []
    for step in range(25):
        t = step / 24
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        curve.append((x, y))
    cut = U(*(poly([curve[i], curve[i + 1], (curve[i + 1][0], y0 + 1),
                    (curve[i][0], y0 + 1)]) for i in range(len(curve) - 1)))
    return U(D(elbow, cut), up)


def _bold_2529_shoulder(p, depth_factor=0.44):
    """Mirror U+2521's fairing onto the left branch and the same light downstroke."""
    return mirror_x(_bold_2521_shoulder(p, depth_factor))


def _bold_252A_shoulder(p, depth_factor=0.44):
    """Mirror U+2522's fairing onto the left branch and the same light upstroke."""
    return mirror_x(_bold_2522_shoulder(p, depth_factor))


def dashed(p, horiz, n, heavy):
    light, hv, gap = wts(p)
    t = hv if heavy else light
    f = empty()
    if horiz:
        L = 600 / n
        # Four horizontal dashes need slightly more white at text size to stay distinct.
        inset = 0.22 if n == 4 else 0.18
        for i in range(n):
            f = U(f, rect(i * L + L * inset, CY - t / 2, i * L + L * (1 - inset), CY + t / 2))
    else:
        L = (YT - YB) / n
        for i in range(n):
            f = U(f, rect(CX - t / 2, YB + i * L + L * 0.18, CX + t / 2, YB + i * L + L * 0.82))
    return f


def arc(p, dirs):
    light, _, _ = wts(p)
    r = 260
    t = light
    # quarter ring joining two half-lines
    sx = 1 if 'R' in dirs else -1
    sy = 1 if 'U' in dirs else -1
    ccx, ccy = CX + sx * r, CY + sy * r
    ringf = D(ellipse(ccx, ccy, r + t / 2, r + t / 2), ellipse(ccx, ccy, r - t / 2, r - t / 2))
    q = I(ringf, keep_right(CX - t) if sx > 0 else keep_left(CX + t), keep_above(CY - t) if sy > 0 else keep_below(CY + t))
    q = I(q, (keep_left(ccx) if sx > 0 else keep_right(ccx)), (keep_below(ccy) if sy > 0 else keep_above(ccy)))
    h = rect(ccx, CY - t / 2, LINE_RIGHT, CY + t / 2) if sx > 0 else rect(LINE_LEFT, CY - t / 2, ccx, CY + t / 2)
    v = rect(CX - t / 2, ccy, CX + t / 2, LINE_TOP) if sy > 0 else rect(CX - t / 2, LINE_BOTTOM, CX + t / 2, ccy)
    return U(q, h, v)


def diag(p, which):
    light, _, _ = wts(p)
    a = line(-2, YB - 4, 602, YT + 4, light * 1.15)
    b = line(-2, YT + 4, 602, YB - 4, light * 1.15)
    f = {'/': a, '\\': b, 'x': U(a, b)}[which]
    return I(f, keep_above(YB), keep_below(YT), keep_right(-1), keep_left(601))


def _make_box(cp):
    name = unicodedata.name(chr(cp))
    def fn(p):
        n = name.replace('BOX DRAWINGS ', '')
        if 'DASH' in n:
            heavy = 'HEAVY' in n
            k = {'DOUBLE': 2, 'TRIPLE': 3, 'QUADRUPLE': 4}[[w for w in ('DOUBLE', 'TRIPLE', 'QUADRUPLE') if w in n][0]]
            return dashed(p, 'HORIZONTAL' in n, k, heavy)
        if 'ARC' in n:
            return arc(p, ''.join({'DOWN': 'D', 'UP': 'U', 'LEFT': 'L', 'RIGHT': 'R'}[w] for w in n.split() if w in ('DOWN', 'UP', 'LEFT', 'RIGHT')))
        if 'DIAGONAL' in n:
            if 'CROSS' in n:
                return diag(p, 'x')
            return diag(p, '/' if 'UPPER RIGHT TO LOWER LEFT' in n else '\\')
        # The heavy vertical rule needs a little more terminal overdraw than the light rule:
        # cell-clipped 15 px rows otherwise leave a pale seam at their shared baseline.
        ends = (-400, 1100) if cp == 0x2503 else (LINE_BOTTOM, LINE_TOP)
        join_overlap = 0 if cp in (0x2530, 0x2531, 0x2532, 0x2538, 0x2539, 0x253A, 0x2540, 0x2541) else (18 if cp in (0x250D, 0x250E, 0x2511, 0x2512, 0x2515, 0x2516,
                                   0x2519, 0x251A, 0x251D, 0x251E, 0x251F, 0x2525, 0x2526, 0x2527, 0x252D, 0x252E, 0x253D, 0x253E, 0x2543, 0x2544, 0x2545, 0x2546) else None)
        horizontal_overlap = 18 if cp in (0x2531, 0x2532, 0x2535, 0x2536, 0x2539, 0x253A) else None
        if cp == 0x2521 and p.bold:
            return _bold_2521_shoulder(p)
        if cp == 0x2522 and p.bold:
            return _bold_2522_shoulder(p)
        if cp == 0x2529 and p.bold:
            return _bold_2529_shoulder(p)
        if cp == 0x252A and p.bold:
            return _bold_252A_shoulder(p)
        if cp == 0x2556 and p.bold:
            return _bold_2556_corner(p)
        if cp == 0x2558 and p.bold:
            return _bold_2558_corner(p)
        if cp == 0x2559 and p.bold:
            return _bold_2559_corner(p)
        if cp == 0x255C and p.bold:
            return _bold_255c_corner(p)
        if cp == 0x255B and p.bold:
            return _bold_255b_corner(p)
        if cp == 0x2553 and p.bold:
            return _bold_2553_corner(p)
        if cp == 0x255F:
            return _double_vertical_through_branch(p, 'R')
        if cp == 0x2562:
            return _double_vertical_through_branch(p, 'L')
        if cp == 0x2552:
            return _double_horizontal_down_single(p, 'R')
        if cp == 0x2555:
            return _double_horizontal_down_single(p, 'L')
        if cp == 0x2564:
            return _double_horizontal_crossing_down(p)
        if cp == 0x2542 and p.bold:
            return _heavy_vertical_light_cross(p)
        if cp in (0x2549, 0x254A):
            return _heavy_vertical_side_cross(p, cp)
        return box(p, _parse(name), vertical_ends=ends, mixed_join_overlap=join_overlap, horizontal_join_overlap=horizontal_overlap)
    return fn


for _cp in range(0x2500, 0x2580):
    reg(_cp)(_make_box(_cp))


# ------------------------------------------------------------------ block elements
H = YT - YB


def blk(x0, y0, x1, y1):
    return rect(x0, y0, x1, y1)


reg(0x2580)(lambda p: blk(-44, CY, 644, YT + 2))
for _i in range(1, 9):
    # Shared side overdraw keeps fractional horizontal fills continuous across rounded terminal cells.
    x0, x1 = -44, 644
    reg(0x2580 + _i)((lambda i, left=x0, right=x1:
                      (lambda p: blk(left, YB - 2, right, YB + H * i / 8)))(_i))
for _i in range(1, 8):
    # Extend below the nominal line box to balance the top edge and close repeated-row seams.
    reg(0x2588 + _i)((lambda i: (lambda p: blk(-2, LINE_BOTTOM - 24, 600 * (8 - i) / 8, LINE_TOP)))(_i))
reg(0x2590)(lambda p: blk(300, LINE_BOTTOM - 24, 602, LINE_TOP))
reg(0x2594)(lambda p: blk(-44, YT - H / 8, 644, YT + 2))
reg(0x2595)(lambda p: blk(600 - 75, YB - 2, 602, YT + 2))


def shade(density):
    def fn(p):
        f = empty()
        nx, ny = 4, 8
        cw, ch = 600 / nx, H / ny
        for i in range(nx):
            for j in range(ny):
                x0 = i * cw
                y0 = YB + j * ch
                if density == 1:
                    if (i + j) % 2 == 0:
                        f = U(f, rect(x0 + cw * 0.25, y0 + ch * 0.25, x0 + cw * 0.75, y0 + ch * 0.75))
                elif density == 2:
                    if (i + j) % 2 == 0:
                        # Keep diagonal checker corners separate; tiny overlaps raster as dark ties at display size.
                        f = U(f, rect(x0, y0, x0 + cw, y0 + ch))
                else:
                    f = U(f, D(rect(x0 - 0.5, y0 - 0.5, x0 + cw + 0.5, y0 + ch + 0.5),
                                rect(x0 + cw * 0.3, y0 + ch * 0.3, x0 + cw * 0.7, y0 + ch * 0.7)) if (i + j) % 2 == 0
                          else rect(x0 - 0.5, y0 - 0.5, x0 + cw + 0.5, y0 + ch + 0.5))
        return I(f, keep_above(YB - 1), keep_below(YT + 1), keep_right(-1), keep_left(601))
    return fn


reg(0x2591)(shade(1))
reg(0x2592)(shade(2))
reg(0x2593)(shade(3))

_Q = {'UL': (-2, CY, 300, YT + 2), 'UR': (300, CY, 602, YT + 2), 'LL': (-2, YB - 2, 300, CY), 'LR': (300, YB - 2, 602, CY)}
for _cp, _qs in {0x2596: ['LL'], 0x2597: ['LR'], 0x2598: ['UL'], 0x2599: ['UL', 'LL', 'LR'], 0x259A: ['UL', 'LR'],
                 0x259B: ['UL', 'UR', 'LL'], 0x259C: ['UL', 'UR', 'LR'], 0x259D: ['UR'], 0x259E: ['UR', 'LL'],
                 0x259F: ['UR', 'LL', 'LR']}.items():
    reg(_cp)((lambda qs: (lambda p: U(*[blk(*_Q[q]) for q in qs]) if len(qs) > 1 else blk(*_Q[qs[0]])))(_qs))


# ------------------------------------------------------------------ geometric shapes
def _ma(p):
    return p.ma


def sq(p, s, filled=True, outline_factor=1.0):
    c = p.ma
    f = rect(300 - s, c - s, 300 + s, c + s)
    if filled:
        return f
    w = min(p.OP * 0.9, s * 0.5) * (outline_factor if p.bold else 1.0)
    return D(f, rect(300 - s + w, c - s + w, 300 + s - w, c + s - w))


def tri(p, ang, s, filled=True, inner_tip_factor=1.0):
    c = p.ma
    pts = [(300 + s * math.cos(math.radians(ang + k * 120)), c + s * math.sin(math.radians(ang + k * 120))) for k in range(3)]
    f = poly(pts)
    if filled:
        return f
    w = min(p.OP * 0.9, 72)
    inner_s = s - 2 * w * (inner_tip_factor if p.bold else 1.0)
    pts2 = [(300 + inner_s * math.cos(math.radians(ang + k * 120)), c + inner_s * math.sin(math.radians(ang + k * 120))) for k in range(3)]
    return D(f, poly(pts2))


reg(0x25A0)(lambda p: sq(p, 230))
reg(0x25A1)(lambda p: sq(p, 230, False, outline_factor=0.90))
reg(0x25AA)(lambda p: sq(p, 130))
reg(0x25AB)(lambda p: sq(p, 130, False))
reg(0x25AC)(lambda p: rect(40, p.ma - 110, 560, p.ma + 110))
reg(0x25B2)(lambda p: tri(p, 90, 290))
reg(0x25B3)(lambda p: tri(p, 90, 290, False, inner_tip_factor=0.90))
reg(0x25B6)(lambda p: tri(p, 0, 290))
reg(0x25B7)(lambda p: tri(p, 0, 290, False, inner_tip_factor=0.90))
reg(0x25BC)(lambda p: tri(p, -90, 290))
reg(0x25BD)(lambda p: tri(p, -90, 290, False, inner_tip_factor=0.90))
reg(0x25C0)(lambda p: tri(p, 180, 290))
reg(0x25C1)(lambda p: tri(p, 180, 290, False, inner_tip_factor=0.90))
reg(0x25B8)(lambda p: tri(p, 0, 170))
reg(0x25C2)(lambda p: tri(p, 180, 170))
reg(0x25B4)(lambda p: tri(p, 90, 170))
reg(0x25BE)(lambda p: tri(p, -90, 170))
reg(0x25BA)(lambda p: tri(p, 0, 230))
reg(0x25C4)(lambda p: tri(p, 180, 230))
reg(0x25C6)(lambda p: poly([(300, p.ma + 270), (540, p.ma), (300, p.ma - 270), (60, p.ma)]))


@reg(0x25C7)
def g_white_diamond(p, vertical_inset_factor=0.85):
    inset = min(p.OP * 1.4, 110)
    vertical_inset = inset * (vertical_inset_factor if p.bold else 1.0)
    outer = poly([(300, p.ma + 270), (540, p.ma), (300, p.ma - 270), (60, p.ma)])
    inner = poly([(300, p.ma + 270 - vertical_inset), (540 - inset, p.ma),
                  (300, p.ma - 270 + vertical_inset), (60 + inset, p.ma)])
    return D(outer, inner)


reg(0x25CF)(lambda p: circle(300, p.ma, 250))
reg(0x25CB)(lambda p: D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)))
reg(0x25EF)(lambda p: D(circle(300, p.ma, 290), circle(300, p.ma, 290 - p.OP * 0.9)))
reg(0x25CE)(lambda p: U(
    D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)),
    D(circle(300, p.ma, 125),
      circle(300, p.ma, 125 - min(p.OP * 0.9, 65) * (0.85 if p.bold else 1.0)))))
reg(0x25C9)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), circle(300, p.ma, 110 if not p.bold else 82)))
reg(0x25E6)(lambda p: D(circle(300, p.ma + 20, 100), circle(300, p.ma + 20, 100 - min(p.OP * 0.8, 55) * (0.75 if p.bold else 1.0))))
reg(0x25D0)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), I(circle(300, p.ma, 250), keep_left(300))))
reg(0x25D1)(lambda p: U(D(circle(300, p.ma, 250), circle(300, p.ma, 250 - p.OP * 0.9)), I(circle(300, p.ma, 250), keep_right(300))))


@reg(0x2713)
def g_check(p):
    w = p.OP * 1.1
    elbow_w = w * (0.9 if p.bold else 1.0)
    return U(line(90, p.ma + 10, 230, p.ma - 170, elbow_w), line(230, p.ma - 170, 520, p.ma + 330, w * 0.8),
             circle(230, p.ma - 170, elbow_w * 0.45))


@reg(0x2717)
def g_ballotx(p):
    # The descending arm was heavier than its rising partner. Narrow it in
    # Bold styles so the crossing does not become the dominant feature.
    w = p.OP * (0.96 if p.bold else 1.1)
    return U(line(110, p.ma + 260, 490, p.ma - 230, w), line(130, p.ma - 230, 480, p.ma + 250, w * 0.8))

