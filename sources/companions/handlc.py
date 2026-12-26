"""Lowercase letters of the Regulars, drawn with the classic serif of the original n (serif.py, 2026-12-15).

(A separate module because Windows cannot hold both handN.py and handn.py: handn.py is the capital N.)

n (approved 2026-12-15): the released Regular n, redrawn cleanly: stems 88 (99 to 187, 415 to 503), the flag on
the left stem peaking at 532, the arch springing from the stem at 459 just below the flag (a small notch between
them), highest at 323, 532; the counter leaves the left stem at 374 in an acute crotch. Feet 50 outside, 46
inside. The Mono n is the same drawing (the released Mono n is this n moved 10 left).

h: the n with the left stem raised to the ascender, its flag peaking at 758 (as the original h).
m: two n arches; the first one's outside runs down into the second one's spring in one sharp crotch. Mono: its
    own narrow drawing (stems 73, as the original Mono m), same flag angle, smaller feet.
u: the original u redrawn: a flag on each stem, the bowl leaving the right stem low (80) in an acute crotch,
    the right stem's foot on its outer side only.
l: the h's stem alone, feet 46 each side. Mono: the original tailed l (not to be read as 1 or I), with the
    n's flag drawn longer at the same angle.
i: the n's stem with a round dot. Mono: the original wide-footed i, same flag angle, foot 43 high as every foot.

b p: one bowl on the right of the stem (top 532, right 512, bottom -12; counter 49 to 471, right 416), springing
    from the stem just below the flag (p) or at 462 (b) and returning low into it. b ends in the original spur
    bottom left; p has a descender foot. d q: one bowl on the left (left 55), joining the stem low in an acute
    crotch; d has a flag at the ascender and a foot on the right; q the original spur at the top right (the flag's
    angle) and a descender foot. k: the original arm and leg, the arm capped by a slab 43 high at the x-height.
All five are the same drawing in Mono (the released Mono ones are these moved 2 to 7 units).

r: the n's stem, flag and spring; the arm is the n's arch cut short (2026-12-21: the n's own curve to its top, at 118
    from the stem, the arm 134 long as the c's top portion is 185; the ball at the a's and c's height, 414, not 442, so
    that the neck stays as thick as theirs), running down into the
    a's ball (serif.ball, the owner's standard terminal). The foot reaches 72 on the right (a wide foot under a narrow letter); Mono 96
    each side, centred in the cell, as the original.
j: the i's flag and dot; the stem turns at the descender into a hook ending in the a's ball, turned upside down.
    Mono: the original longer hook; the flag as long as the Mono i's.
a: the original two-storey a: the ball (the standard, serif.ball) at the end of the top stroke, the bowl joining
    the stem low in an acute crotch, the stem's foot on its outer side only.
c: the a's ball mirrored at the top; the lower terminal the original cut.
f: the stem with the n's foot (50 left, 66 right, as the original), the bar, and the hook over the top into the
    a's ball mirrored. Mono: the original wider bar and foot.
y: the original y: slabs 43 high on both diagonals (the k's arm slab), the tail ending in the a's ball turned so
    the tail arrives at its bottom. Mono: the same drawings for a, c and y (the released ones are these moved).
v w x: the originals' diagonals (each pair of edges parallel), every slab 43 high (477 to 520 at the top, 0 to 43
    at the foot of the x) with a small bracket on its outer side, as the y. Mono w: its own narrow drawing.
z: the original z made point-symmetric: bars 66 thick, the diagonal's edges parallel, a beak on the top left and
    the bottom right, each bracketed with one curve from the bar as the n's flag (owner, 2026-12-15).
o e: the original o and e, curves with points only at their extremes; e's lower end the c's cut.
g: the original two-storey g: ear, upper bowl, link and lower bowl, with points only at extremes and corners.
t: the original t; its slanted top at the flag's angle, the hook ending in the c's cut. Mono: longer hook and bar.
s: the original s; terminals either the original flat cuts or the a's ball at both ends (owner to choose).
All of o e g s are the same drawing in Mono.
"""
import handr
import penkit
from serif import W, XH, OV, ASC, T, BALL, flag, foot, ball

L, R = 99, 415              # left edges of the n's two stems
TOP = XH + OV               # 532: top of the arch and peak of the flag
K = 0.5523                  # circle handles


def _pt(seg, t):
    p0, c1, c2, p3 = seg
    u = 1 - t
    return tuple(u ** 3 * p0[k] + 3 * u * u * t * c1[k] + 3 * u * t * t * c2[k] + t ** 3 * p3[k] for k in (0, 1))


def _split(seg, t):
    p0, c1, c2, p3 = seg
    lerp = lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    a, b, c = lerp(p0, c1), lerp(c1, c2), lerp(c2, p3)
    d, e = lerp(a, b), lerp(b, c)
    m = lerp(d, e)
    return (p0, a, d, m), (m, e, c, p3)


def _rise(a):
    """The outside of an n arch from its spring (just below the flag, on the stem's right edge a) to its top."""
    return [('L', (a, 462)), ('L', (a + 4, 459)), ('C', (a + 33, 497), (a + 88, TOP), (a + 136, TOP))]


def _fall(a, b):
    """From an arch's top down its outside to the right stem's outer edge b."""
    return ('C', (a + 233, TOP), (b, 430), (b, 320))


def _counter(a, r):
    """An n counter: up the right stem's inner edge r, over the top, down into the crotch on the left stem (a)."""
    return [('L', (r, 320)), ('C', (r, 420), (r - 40, 470), (r - 95, 470)),
            ('C', (r - 150, 470), (r - 200, 420), (a, 374))]


def _n(peak=TOP):
    a, b = L + W, R + W                                  # right edges: 187, 503
    return ([('M', (a, peak))] + _rise(a) + [_fall(a, b)]
            + foot(R, left=46, right=50)
            + _counter(a, R)
            + foot(L, left=50, right=46)
            + flag(L, peak=peak)[:-1])


def _m(stems=(100, 416, 732)):
    s1, s2, s3 = stems
    a1, a2, b = s1 + W, s2 + W, s3 + W
    top1 = (a1 + 136, TOP)
    fall1 = (top1, (a1 + 233, TOP), (a2, 430), (a2, 320))          # the n's falling side, ...
    lo, hi = 0.0, 1.0                                               # ... cut where it reaches 417 (the crotch)
    for _ in range(50):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if _pt(fall1, t)[1] > 417 else (lo, t)
    keep, _ = _split(fall1, lo)
    v = keep[3]
    top2 = (a2 + 136, TOP)
    return ([('M', (a1, TOP))] + _rise(a1) + [('C', keep[1], keep[2], v),
             ('C', (v[0] + 18, v[1] + 26), (a2 + 88, TOP), top2), _fall(a2, b)]
            + foot(s3, left=46, right=50)
            + _counter(a2, s3)
            + foot(s2, left=46, right=46)
            + _counter(a1, s2)
            + foot(s1, left=50, right=46)
            + flag(s1)[:-1])


def _m_mono():
    """The Mono m: three 73 stems in the cell (54, 253, 449, as the original), the same flag at the same angle
    (shorter tip), feet 29 outside and 23 inside."""
    w = 73
    s1, s2, s3 = 54, 253, 449
    a1, a2, b = s1 + w, s2 + w, s3 + w
    v = (305, 477)                                                  # the crotch between the arches
    return ([('M', (a1, TOP)), ('L', (a1, 512)), ('L', (a1 + 4, 509)),
             ('C', (145, 522), (172, TOP), (205, TOP)),             # first arch: up
             ('C', (250, TOP), (290, 505), v),                       # and down into the crotch
             ('C', (318, 505), (355, TOP), (403, TOP)),             # second arch: up
             ('C', (470, TOP), (b, 480), (b, 380))]                 # and down to the right stem
            + foot(s3, w, left=23, right=29)
            + [('L', (s3, 399)), ('C', (s3, 450), (430, 478), (398, 478)),
               ('C', (362, 478), (338, 452), (a2, 415))]
            + foot(s2, w, left=23, right=23)
            + [('L', (s2, 394)), ('C', (s2, 450), (232, 478), (200, 478)),
               ('C', (166, 478), (142, 452), (a1, 423))]
            + foot(s1, w, left=29, right=23)
            + flag(s1, w, tip=33)[:-1])


def _u():
    a, b = 85, 401                                       # left edges of the stems
    return ([('M', (b + W, TOP))]
            + foot(b, left=0, right=50)[:-1]              # right stem: foot on its outer side only
            + [('L', (b, 0)), ('L', (b, 80)),             # the stem's spur, then the crotch
               ('C', (388, 28), (335, -12), (259, -12)),  # bowl, outside: bottom (draft 43: lower on the right)
               ('C', (175, -12), (a, 62), (a, 212))]      # and up into the left stem
            + flag(a)
            + [('L', (a + W, 204)), ('C', (a + W, 110), (205, 64), (261, 64)),   # bowl, inside (draft 43: 14 higher)
               ('C', (330, 64), (401, 150), (401, 196))]
            + flag(b)[:-1])


def _l(sx=99):
    return [('M', (sx + W, ASC))] + foot(sx, left=46, right=46) + flag(sx, peak=ASC)[:-1]


def _l_mono(sx=225):
    """The Mono l: the original tailed l, stem 225 to 313, tail ending in a slanted cut at 510."""
    a = sx + W
    return ([('M', (a, ASC)), ('L', (a, 220)),
             ('C', (a, 120), (360, 47), (422, 47)), ('C', (437, 47), (450, 60), (464, 84)),
             ('L', (510, 48)),
             ('C', (482, 5), (445, -10), (403, -10)), ('C', (290, -10), (sx, 90), (sx, 220))]
            + flag(sx, peak=ASC, tip=104)[:-1])


def _dot(cx, cy=692, r=58):
    k = r * K
    return [('M', (cx, cy + r)), ('C', (cx + k, cy + r), (cx + r, cy + k), (cx + r, cy)),
            ('C', (cx + r, cy - k), (cx + k, cy - r), (cx, cy - r)),
            ('C', (cx - k, cy - r), (cx - r, cy - k), (cx - r, cy)),
            ('C', (cx - r, cy + k), (cx - k, cy + r), (cx, cy + r))]


def _i(sx=104):
    return [[('M', (sx + W, TOP))] + foot(sx, left=46, right=46) + flag(sx)[:-1], _dot(sx + W / 2 - 2)]


def _i_mono(sx=255):
    """The Mono i: stem 255 to 343, wide foot (to 121 and 465, as the original), long flag at the n's angle."""
    return [[('M', (sx + W, TOP))] + foot(sx, left=134, right=122) + flag(sx, tip=104)[:-1], _dot(292)]


DESC = -230


def _bowl_r(a, spring):
    """Outside of a right-hand bowl from the stem's right edge a (at spring) round to its return at (a, 22)."""
    return [('C', (a + 27, spring + 43), (a + 92, TOP), (a + 157, TOP)),
            ('C', (a + 262, TOP), (a + 334, 420), (a + 334, 270)),
            ('C', (a + 334, 110), (a + 244, -12), (a + 137, -12)),
            ('C', (a + 75, -12), (a + 30, 5), (a, 22))]


def _counter_r(a):
    return [('M', (a, 372)), ('L', (a, 86)), ('C', (a + 27, 62), (a + 82, 49), (a + 131, 49)),
            ('C', (a + 202, 49), (a + 238, 150), (a + 238, 264)),
            ('C', (a + 238, 390), (a + 192, 471), (a + 133, 471)),
            ('C', (a + 87, 471), (a + 32, 420), (a, 372))]


def _b(sx=90):
    a = sx + W
    return [[('M', (a, ASC)), ('L', (a, 462))] + _bowl_r(a, 462)
            + [('C', (a - 38, 2), (a - 78, -6), (a - 118, -6)), ('L', (a - 122, 6)),   # the spur
               ('C', (sx - 10, 24), (sx, 44), (sx, 70))]
            + flag(sx, peak=ASC)[:-1], _counter_r(a)]


def _p(sx=94):
    a = sx + W
    return [[('M', (a, TOP)), ('L', (a, 466)), ('L', (a + 3, 463))] + _bowl_r(a, 463)
            + foot(sx, left=50, right=46, base=DESC)
            + flag(sx)[:-1], _counter_r(a)]


def _bowl_l(s):
    """Outside of a left-hand bowl, from the crotch low on the stem's left edge s round to the top, into the stem."""
    return [('L', (s, 30)), ('C', (s - 32, 5), (s - 85, -12), (s - 133, -12)),
            ('C', (s - 257, -12), (s - 332, 100), (s - 332, 280)),
            ('C', (s - 332, 440), (s - 247, TOP), (s - 153, TOP)),
            ('C', (s - 87, TOP), (s - 32, 495), (s, 463))]


def _counter_l(s):
    return [('M', (s, 90)), ('L', (s, 370)), ('C', (s - 27, 430), (s - 77, 471), (s - 132, 471)),
            ('C', (s - 207, 471), (s - 242, 370), (s - 242, 260)),
            ('C', (s - 242, 140), (s - 202, 49), (s - 147, 49)),
            ('C', (s - 87, 49), (s - 32, 62), (s, 90))]


def _d(sx=387):
    return [[('M', (sx + W, ASC))] + foot(sx, left=0, right=50)[:-1] + [('L', (sx, 0))] + _bowl_l(sx)
            + flag(sx, peak=ASC)[:-1], _counter_l(sx)]


def _q(sx=387):
    a = sx + W
    spur = (a, 526 - round(42 * W / 142))                  # the top right spur, at the flag's angle
    return [[('M', (sx, 526)), ('L', spur)] + foot(sx, left=46, right=50, base=DESC) + _bowl_l(sx),
            _counter_l(sx)]


def _k(sx=94):
    a = sx + W
    return ([('M', (a, ASC)), ('L', (a, 237)), ('L', (366, 470)),                 # arm, upper edge
             ('L', (358, 477)), ('L', (358, XH)), ('L', (553, XH)), ('L', (553, 477)),   # its slab
             ('L', (468, 477)), ('C', (456, 477), (448, 472), (441, 463)),       # into the arm, lower edge
             ('L', (347, 340)), ('L', (503, 65)),                                 # leg, right edge
             ('C', (510, 53), (518, 44), (532, 43)), ('L', (554, 43)), ('L', (554, 0)),   # its foot
             ('L', (398, 0)), ('L', (398, 43)), ('C', (405, 43), (411, 52), (406, 61)),
             ('L', (291, 264)), ('L', (a, 124))]                                  # leg, left edge; arm, lower
            + foot(sx, left=50, right=50) + flag(sx, peak=ASC)[:-1])


def _r(sx=102, left=50, right=72, arm=0):
    a = sx + W
    cx, cy = a + 252 - BALL + arm, 414                          # ball: right edge 442 (30 further out than the original r), at the height of the a's and c's
    return ([('M', (a, TOP)), ('L', (a, 462)), ('L', (a + 4, 459)),
             ('C', (a + 33, 497), (a + 76, TOP), (a + 118, TOP)),            # the arm: the n's arch, over the top
             ('C', (a + 182 + round(.6 * arm), TOP), (cx + BALL, 492), (cx + BALL, cy))]     # and down into the ball
            + ball(cx, cy, sx=-1)
            + [('C', (cx - 85, cy + 29), (a, 440), (a, 380))]               # under the arm, into the stem
            + foot(sx, left=left, right=right) + flag(sx)[:-1])


def _j(sx=134, cx=23, tip=None):
    a = sx + W
    cy = -137
    bx = cx + 0.26 * (a - cx)                             # bottom of the hook
    jx, jy = cx + BALL - 9, cy - 29                       # where the ball turns into the hook's inner edge
    kw = {} if tip is None else {'tip': tip}
    return [[('M', (a, TOP)), ('L', (a, -62)),
             ('C', (a, -160), (bx + 0.5 * (a - bx), -236), (bx, -236)),
             ('C', (bx - 0.6 * (bx - cx), -236), (cx - BALL, -200), (cx - BALL, cy))]
            + ball(cx, cy, sy=-1)
            + [('C', (jx + 0.45 * (sx - jx), -180), (sx, -140), (sx, -76))]
            + flag(sx, **kw)[:-1], _dot(a - W / 2 - 2)]


def _a():
    sx = 326                                              # stem 326 to 414
    a = sx + W
    cx, cy = 114, 414                                     # the ball
    return [[('M', (237, TOP)), ('C', (360, TOP), (a, 450), (a, 374))]
             + foot(sx, left=0, right=50)[:-1]
             + [('L', (sx, 0)), ('L', (sx, 48)),                               # spur, crotch
                ('C', (290, 10), (240, -12), (178, -12)),                      # bowl, outside
                ('C', (100, -12), (43, 50), (43, 142)),
                ('C', (43, 240), (150, 300), (sx, 327)),
                ('L', (sx, 380)), ('C', (sx, 420), (290, 472), (230, 472)),     # under the top stroke
                ('C', (198, 472), (172, 460), (cx + BALL - 9, cy + 29))]
             + ball(cx, cy, reverse=True)
             + [('C', (cx - BALL, 480), (150, TOP), (237, TOP))],
            [('M', (sx, 282)), ('C', (230, 270), (127, 240), (127, 150)),      # the bowl's counter
             ('C', (127, 85), (170, 47), (218, 47)), ('C', (275, 47), (sx, 100), (sx, 150))]]


def _c():
    cx, cy = 404, 414
    return ([('M', (273, 476)), ('C', (190, 476), (139, 380), (139, 260)),
             ('C', (139, 130), (200, 43), (279, 43)), ('C', (330, 43), (385, 68), (424, 110)),
             ('L', (464, 70)),                                                   # the lower terminal, cut
             ('C', (420, 22), (355, -12), (278, -12)), ('C', (140, -12), (45, 100), (45, 258)),
             ('C', (45, 420), (150, TOP), (270, TOP)), ('C', (380, TOP), (cx + BALL, 480), (cx + BALL, cy))]
            + ball(cx, cy, sx=-1)
            + [('C', (337, 465), (308, 476), (273, 476))])


def _f(sx=114, bl=22, br=308, fl=50, fr=66, cx=340):
    a = sx + W
    cy = 667
    top = cx - 64
    return ([('M', (top, 762)), ('C', (top + 59, 762), (cx + BALL, 730), (cx + BALL, cy))]
            + ball(cx, cy, sx=-1)
            + [('C', (cx - 70, cy + 29), (a, 680), (a, 600)),                    # inside the hook, into the stem
               ('L', (a, XH)), ('L', (br, XH)), ('L', (br, 456)), ('L', (a, 456))]   # the bar, right
            + foot(sx, left=fl, right=fr)
            + [('L', (sx, 456)), ('L', (bl, 456)), ('L', (bl, XH)), ('L', (sx, XH)),   # the bar, left
               ('L', (sx, 596)), ('C', (sx, 690), (top - 96, 762), (top, 762))])


def _y():
    cx, cy = 76, -146                                     # the tail's ball; its underside round, as the j's (2026-12-26)
    return ([('M', (-11, XH)), ('L', (171, XH)), ('L', (171, 477)), ('L', (153, 477)),   # left slab
             ('C', (152, 477), (151, 475), (151, 472)),
             ('L', (266, 176)), ('L', (368, 474)),                               # the V
             ('C', (367, 476), (366, 477), (364, 477)), ('L', (346, 477)),
             ('L', (346, XH)), ('L', (499, XH)), ('L', (499, 477)), ('L', (452, 477)),    # right slab
             ('C', (444, 477), (440, 473), (438, 466)),
             ('L', (225, -136)), ('C', (211, -178), (182, -230), (136, -230)),   # the tail
             ('C', (104, -230), (cx - BALL, -194), (cx - BALL, cy))]
            + ball(cx, cy, sy=-1)
            + [('C', (134, -181), (150, -155), (159, -128)),
               ('L', (223, 53)), ('L', (54, 468)),                               # thick diagonal, left edge
               ('C', (52, 474), (46, 477), (38, 477)), ('L', (-11, 477))])


SL = XH - 43                 # 477: underside of the top slabs of v w x y


def _v():
    return [('M', (-11, XH)), ('L', (165, XH)), ('L', (165, SL)), ('L', (155, SL)),
            ('C', (152, SL), (150, 475), (150, 471)),
            ('L', (255, 178)), ('L', (260, 178)), ('L', (368, 474)),                 # the counter's point
            ('C', (367, 476), (366, SL), (364, SL)), ('L', (348, SL)),
            ('L', (348, XH)), ('L', (501, XH)), ('L', (501, SL)), ('L', (452, SL)),
            ('C', (440, SL), (434, 472), (431, 463)),
            ('L', (257, -10)), ('L', (233, -10)),                                    # the vertex
            ('L', (58, 462)), ('C', (55, 471), (48, SL), (38, SL)), ('L', (-11, SL))]


def _w():
    return [('M', (-2, XH)), ('L', (157, XH)), ('L', (157, SL)), ('L', (150, SL)),
            ('C', (147, SL), (144, 475), (144, 470)),
            ('L', (233, 187)), ('L', (359, 490)), ('L', (377, 490)), ('L', (522, 176)),
            ('L', (615, 465)), ('C', (615, 472), (610, SL), (602, SL)),
            ('L', (602, XH)), ('L', (738, XH)), ('L', (738, SL)), ('L', (696, SL)),
            ('C', (686, SL), (683, 471), (681, 466)),
            ('L', (532, -10)), ('L', (508, -10)), ('L', (362, 314)), ('L', (228, -10)), ('L', (204, -10)),
            ('L', (55, 466)), ('C', (52, 474), (46, SL), (36, SL)), ('L', (-2, SL))]


def _w_mono():
    return [('M', (21, XH)), ('L', (161, XH)), ('L', (161, SL)), ('L', (150, SL)),
            ('C', (147, SL), (145, 475), (145, 472)),
            ('L', (203, 202)), ('L', (277, 424)), ('L', (295, 424)), ('L', (383, 190)),
            ('L', (445, 474)), ('C', (445, 476), (444, SL), (442, SL)),
            ('L', (426, SL)), ('L', (426, XH)), ('L', (551, XH)), ('L', (551, SL)), ('L', (515, SL)),
            ('C', (507, SL), (502, 470), (500, 460)),
            ('L', (415, -10)), ('L', (360, -10)), ('L', (283, 247)), ('L', (212, -10)), ('L', (157, -10)),     # feet 55 wide: at 23 the bottom pixel row was grey
            ('L', (72, 463)), ('C', (70, 472), (64, SL), (55, SL)), ('L', (21, SL))]


def _x():
    return [('M', (16, XH)), ('L', (183, XH)), ('L', (183, SL)), ('L', (168, SL)),
            ('L', (265, 328)), ('L', (365, SL)), ('L', (346, SL)),                   # the top crotch
            ('L', (346, XH)), ('L', (499, XH)), ('L', (499, SL)), ('L', (450, SL)),
            ('C', (438, SL), (431, 473), (427, 466)),
            ('L', (300, 275)), ('L', (447, 52)),                                     # the right crotch
            ('C', (451, 46), (457, T), (468, T)), ('L', (505, T)), ('L', (505, 0)),
            ('L', (332, 0)), ('L', (332, T)), ('L', (349, T)),
            ('L', (250, 199)), ('L', (148, T)), ('L', (166, T)),                     # the bottom crotch
            ('L', (166, 0)), ('L', (13, 0)), ('L', (13, T)), ('L', (60, T)),
            ('C', (71, T), (77, 46), (81, 53)),
            ('L', (214, 253)), ('L', (72, 468)),                                     # the left crotch
            ('C', (68, 474), (62, SL), (52, SL)), ('L', (16, SL))]


def _z():
    """Point-symmetric about (241.5, 260). Each beak is bracketed as the n's flag is: one curve from the bar's
    underside, level where it leaves the bar, sweeping down into the beak's point on the outer edge."""
    return [('M', (54, XH)), ('L', (429, XH)), ('L', (429, 436)), ('L', (142, 66)), ('L', (353, 66)),
            ('C', (387, 66), (423, 100), (429, 146)),                              # the bottom beak
            ('L', (429, 0)), ('L', (54, 0)), ('L', (54, 84)), ('L', (341, 454)), ('L', (130, 454)),
            ('C', (96, 454), (60, 420), (54, 374))]                                # the top beak


def _o():
    return [[('M', (256, TOP)), ('C', (376, TOP), (470, 411), (470, 259)),
             ('C', (470, 104), (376, -12), (258, -12)), ('C', (140, -12), (44, 104), (44, 261)),
             ('C', (44, 413), (138, TOP), (256, TOP))],
            [('M', (255, 478)), ('C', (190, 478), (138, 392), (138, 261)),
             ('C', (138, 128), (194, 42), (259, 42)), ('C', (324, 42), (376, 128), (376, 259)),
             ('C', (376, 392), (320, 478), (255, 478))]]


def _e():
    """The e (owner's choice C, 2026-12-19, build/e-2026-12-19/): the loop as heavy as the o's right side (the earlier eye
    leaned left and its shoulder was the heaviest round stroke), widest just above the bar and coming back in to it, the
    letter 16 units narrower than the o, the bar 10 units higher; the c's lower terminal and cut."""
    return [[('M', (412, 110)), ('L', (452, 70)),                                  # the c's lower terminal and cut
             ('C', (408, 22), (349, -12), (272, -12)), ('C', (138, -12), (43, 100), (43, 260)),
             ('C', (43, 413), (138, TOP), (252, TOP)), ('C', (364, TOP), (450, 446), (450, 336)),
             ('C', (450, 312), (449, 292), (446, 272)),
             ('L', (139.5, 272)), ('C', (141, 130), (200, 43), (273, 43)),
             ('C', (324, 43), (373, 68), (412, 110))],
            [('M', (251, 479)), ('C', (192, 479), (146, 410), (140, 325)), ('L', (359, 325)),
             ('C', (358, 416), (314, 479), (251, 479))]]


def _g():
    return [[('M', (325, 494)), ('C', (365, 515), (420, 535), (460, 535)),           # the ear
             ('C', (482, 535), (495, 512), (495, 490)), ('C', (495, 468), (478, 451), (458, 451)),
             ('C', (440, 451), (430, 470), (412, 470)), ('C', (392, 470), (372, 461), (364, 447)),
             ('C', (380, 420), (388, 385), (388, 343)),                              # upper bowl
             ('C', (388, 232), (320, 160), (226, 160)), ('C', (180, 160), (139, 148), (139, 118)),
             ('C', (139, 80), (190, 62), (250, 62)),                                 # the link
             ('C', (340, 62), (460, 20), (460, -86)),                               # lower bowl
             ('C', (460, -180), (360, -231), (244, -231)), ('C', (120, -231), (32, -170), (32, -85)),
             ('C', (32, -5), (60, 20), (102, 33)),
             ('C', (80, 55), (61, 85), (61, 119)), ('C', (61, 165), (90, 190), (116, 202)),
             ('C', (90, 240), (68, 290), (68, 344)), ('C', (68, 450), (140, 524), (228, 524)),
             ('C', (265, 524), (300, 510), (325, 494))],
            [('M', (228, 473)), ('C', (180, 473), (151, 420), (151, 342)),
             ('C', (151, 265), (190, 211), (236, 211)), ('C', (282, 211), (305, 260), (305, 322)),
             ('C', (305, 410), (270, 473), (228, 473))],
            [('M', (246, 4)), ('C', (175, 4), (120, -35), (120, -84)),
             ('C', (120, -135), (180, -172), (246, -172)), ('C', (315, -172), (372, -135), (372, -87)),
             ('C', (372, -38), (315, 4), (246, 4))]]


def _t(sx=100, bl=10, br=312, h=1.0):
    a = sx + W
    x = lambda d: sx + d * h
    rise = round(42 * W / 142)                            # the top: the flag's angle
    return [('M', (a, 646)), ('L', (a, XH)), ('L', (br, XH)), ('L', (br, 456)), ('L', (a, 456)),
            ('L', (a, 200)), ('C', (a, 110), (x(120), 47), (x(167), 47)),
            ('C', (x(192), 47), (x(208), 70), (x(216), 93)), ('L', (x(264), 59)),      # the c's cut
            ('C', (x(240), 20), (x(210), -10), (x(148), -10)),
            ('C', (x(50), -10), (sx, 80), (sx, 200)),
            ('L', (sx, 456)), ('L', (bl, 456)), ('L', (bl, XH)), ('L', (sx, XH)), ('L', (sx, 646 - rise))]


def _s(balls=False):
    top = ([('C', (310, TOP), (400, 480), (400, 414))] + ball(349, 414, sx=-1)
           + [('C', (290, 465), (260, 472), (221, 472))]) if balls else \
          [('C', (310, TOP), (391, 466), (393, 408)), ('L', (335, 408)),
           ('C', (335, 440), (290, 472), (221, 472))]
    bottom = ([('C', (130, -12), (30, 40), (30, 106))] + ball(81, 106, sy=-1)
              + [('C', (140, 60), (175, 48), (215, 48))]) if balls else \
             [('C', (110, -12), (32, 40), (30, 112)), ('L', (88, 112)), ('C', (88, 70), (150, 48), (215, 48))]
    return ([('M', (221, 472)), ('C', (160, 472), (117, 430), (117, 385)),
             ('C', (117, 368), (136, 355), (160, 344)), ('L', (297, 280)),
             ('C', (330, 265), (407, 228), (407, 137)), ('C', (407, 50), (330, -12), (216, -12))]
            + bottom
            + [('C', (270, 48), (321, 85), (321, 136)), ('C', (321, 165), (300, 183), (276, 194)),
               ('L', (177, 241)), ('C', (100, 275), (36, 304), (36, 384)),
               ('C', (36, 470), (120, TOP), (220, TOP))]
            + top)


def _one(c):
    return c if isinstance(c[0], list) else [c]


DRAWN = {'n': _one(_n()), 'u': _one(_u()), 'h': _one(_n(ASC)), 'm': _one(_m()), 'l': _one(_l()), 'i': _i(),
         'b': _b(), 'd': _d(), 'p': _p(), 'q': _q(), 'k': _one(_k()),
         'r': _one(_r()), 'j': _j(), 'a': _a(), 'c': _one(_c()), 'f': _one(_f()), 'y': _one(_y()),
         'v': _one(_v()), 'w': _one(_w()), 'x': _one(_x()), 'z': _one(_z()),
         'o': _o(), 'e': _e(), 'g': _g(), 't': _one(_t()), 's': _one(_s(balls=True))}
def _v_mono():
    """The Mono v: _v with its vertex 56 wide instead of 24, so that it sits dark on the baseline."""
    wider = {(257, -10): (273, -10), (233, -10): (217, -10)}
    return [(cmd[0], *[wider.get(pt, pt) for pt in cmd[1:]]) for cmd in _v()]


DRAWN_MONO = {'v': _one(_v_mono()), 'w': _one(_w_mono()), 't': _one(_t(179, 79, 459, 1.2)),
              'f': _one(_f(185, 83, 449, 102, 135, 449)),
              'r': _one(_r(left=96, right=96, arm=47)), 'j': _j(293, 122, tip=104),     # Mono: the arm 47 longer (ink 0.95 of the n's)
              'm': _one(_m_mono()), 'l': _one(_l_mono()), 'i': _i_mono()}


FOLLOW = 'e'               # letters whose accents move with them (handr.replace_letter)


def glyph(ch, mono=False):
    """A drawn lowercase letter as a TrueType glyph (Mono: its own drawing where it has one)."""
    return penkit.glyph((DRAWN_MONO if mono else {}).get(ch, DRAWN[ch]))


def _stem(contours):
    """The contours of a dotted letter without its dot (the dot: the contour standing wholly above the x-height)."""
    return [c for c in contours if min(y for _, y in c[0]) < XH]


def _dotted(font, ch, mono, assemble):
    """i or j: replace the letter, then put the new stem (without the dot) into every glyph that carries the old
    stem without the dot (dotless forms and the letters accented on them), keeping their marks."""
    import headline
    from headline import _glyph_contours, _moved_by, shifted
    base = font.getBestCmap()[ord(ch)]
    old = _stem(_glyph_contours(font, base))
    old_adv = font['hmtx'][base][0]
    whole = set(headline.scan(font, ch)[ch][0])          # glyphs with the whole letter, dot too: replace_letter's
    carriers = {}
    for name in font.getGlyphOrder():
        if name == base or font['glyf'][name].isComposite():
            continue
        have = _glyph_contours(font, name)
        used, dxs = [], []
        for w in old:
            for i, h in enumerate(have):
                if i not in used and (dx := _moved_by(w, h)) is not None:
                    used.append(i)
                    dxs.append(dx)
                    break
        if len(used) == len(old) and max(dxs) - min(dxs) <= 2 and name not in whole:
            carriers[name] = (used, round(sum(dxs) / len(dxs)), have)
    names, widths, shifts = handr.replace_letter(font, ch, glyph(ch, mono), mono, assemble, skip=set(carriers))
    new = _stem(_glyph_contours(font, base))
    for name, (used, sdx, have) in carriers.items():
        rest = [c for i, c in enumerate(have) if i not in used]
        font['glyf'][name] = assemble(font, [shifted(c, sdx) for c in new] + rest)
        adv = widths[base] if font['hmtx'][name][0] == old_adv else font['hmtx'][name][0]
        font['hmtx'][name] = (adv, font['glyf'][name].xMin)
        names.append(name)
        widths[name] = adv
        shifts[name] = shifts[base]
    return names, widths, shifts


def redraw(font, mono, assemble, letters=None):
    """Replace each drawn letter (and every glyph carrying its outline) in a dehinted base Regular or Mono.
    Returns (names, advances, centre shifts) as handr.redraw does."""
    names, advances, centre = [], {}, {}
    for ch in (letters or DRAWN):
        if ch in 'ij':                                   # the dotless stem is carried by ı ȷ ì í ĵ ǰ ...
            more, widths, shifts = _dotted(font, ch, mono, assemble)
        else:
            more, widths, shifts = handr.replace_letter(font, ch, glyph(ch, mono), mono, assemble, follow=ch in FOLLOW)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
    return names, advances, centre
