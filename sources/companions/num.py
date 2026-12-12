"""Figures for the three companions.

Upright Bold: the owner-accepted outlines of sources/xfigures.py, used directly. Bold Italic: the same
outlines sheared. Italic: the same construction redrawn at text weight (stem 90, thin 48, ball 48).
Figures are tabular (advance 560) and drawn in a cell centred on x = 300.
"""
import math
import os
import sys

from kit import Shape, drop, meet, on, oval, poly, turn
import paths  # noqa: F401  (puts sources/ on the path)

sys.dont_write_bytecode = True
import xfigures  # noqa: E402
import nines  # noqa: E402

NUM = {}
TAB = 560


def _light():
    f = {}
    f['0'] = [
        [(300, 712), (424, 712, 508, 566, 508, 350), (508, 134, 424, -12, 300, -12),
         (176, -12, 92, 134, 92, 350), (92, 566, 176, 712, 300, 712)],
        [(300, 666), (370, 666, 414, 548, 414, 350), (414, 152, 370, 34, 300, 34),
         (230, 34, 186, 152, 186, 350), (186, 548, 230, 666, 300, 666)]]
    f['1'] = [[
        (370, 708), (370, 90), (370, 62, 390, 44, 424, 44), (486, 44), (486, 0), (160, 0), (160, 44),
        (226, 44), (260, 44, 280, 62, 280, 90), (280, 584), (244, 566, 198, 546, 146, 528), (128, 564),
        (204, 604, 272, 656, 306, 708)]]
    two = (146, 558, 48)
    f['2'] = [[
        (98, 558), (98, 646, 188, 712, 300, 712), (420, 712, 498, 628, 498, 520),
        (498, 420, 440, 340, 336, 236), (280, 180, 228, 122, 192, 58), (428, 58),
        (462, 58, 480, 76, 492, 142), (510, 142), (500, 0), (94, 0), (94, 28),
        (172, 106, 238, 182, 302, 264), (374, 356, 404, 430, 404, 516),
        (404, 606, 366, 664, 296, 664), meet((296, 664), (-1, 0), on(*two, 55), (-.8, -.6)),
        *drop(*two, 55, -235 / 90)]]
    up, low = (140, 558, 48), (140, 134, 48)
    f['3'] = [[
        (92, 558), (92, 646, 186, 712, 296, 712), (408, 712, 486, 648, 486, 552),
        (486, 474, 440, 416, 358, 392), (450, 372, 508, 300, 508, 202), (508, 78, 420, -12, 290, -12),
        (170, -12, 92, 48, 92, 134), *drop(*low, 180, -235 / 90),
        meet(on(*low, -55), (.8, -.6), (292, 36), (1, 0)), (362, 36, 414, 100, 414, 202),
        (414, 306, 356, 368, 270, 368), (216, 368), (216, 416), (262, 416),
        (334, 416, 394, 460, 394, 540), (394, 616, 354, 664, 292, 664),
        meet((292, 664), (-1, 0), on(*up, 55), (-.8, -.6)), *drop(*up, 55, -235 / 90)]]
    f['4'] = [[
        (352, 700), (436, 700), (436, 240), (540, 240), (540, 188), (436, 188), (436, 86),
        (436, 60, 454, 44, 484, 44), (508, 44), (508, 0), (274, 0), (274, 44), (298, 44),
        (328, 44, 346, 60, 346, 86), (346, 188), (56, 188), (56, 228)],
        [(346, 592), (118, 240), (346, 240)]]
    f['5'] = [[
        (146, 700), (472, 700), (460, 642), (196, 642), (188, 434), (220, 448, 258, 456, 300, 456),
        (420, 456, 506, 362, 506, 234), (506, 90, 418, -12, 290, -12), (170, -12, 92, 48, 92, 134),
        *drop(*low, 180, -235 / 90), meet(on(*low, -55), (.8, -.6), (290, 36), (1, 0)),
        (360, 36, 412, 106, 412, 224), (412, 336, 362, 406, 276, 406), (222, 406, 176, 390, 140, 366),
        (122, 376)]]
    six = (446, 584, 48)
    f['6'] = [[
        (306, 712), (416, 712, 494, 660, 494, 584), *drop(*six, 0, -235 / 90),
        meet(on(*six, 125), (-.8, .6), (318, 664), (-1, 0)), (240, 664, 186, 574, 178, 418),
        (214, 440, 258, 452, 306, 452), (422, 452, 508, 356, 508, 222), (508, 86, 420, -12, 300, -12),
        (166, -12, 90, 124, 90, 322), (90, 560, 176, 712, 306, 712)],
        [(300, 404), (368, 404, 414, 336, 414, 222), (414, 108, 370, 36, 298, 36),
         (228, 36, 184, 108, 184, 226), (184, 320, 226, 404, 300, 404)]]
    f['7'] = [[
        (96, 700), (508, 700), (436, 490, 310, 250, 300, 0), (206, 0),
        (212, 236, 292, 446, 428, 646), (196, 646), (150, 646, 128, 618, 114, 548), (96, 548)]]
    f['8'] = [
        [(300, 712), (408, 712, 482, 648, 482, 552), (482, 480, 444, 430, 376, 396),
         (460, 360, 510, 292, 510, 200), (510, 76, 424, -12, 300, -12), (176, -12, 90, 76, 90, 200),
         (90, 292, 140, 360, 224, 396), (156, 430, 118, 480, 118, 552), (118, 648, 192, 712, 300, 712)],
        [(300, 666), (356, 666, 392, 620, 392, 548), (392, 474, 356, 420, 300, 420),
         (244, 420, 208, 474, 208, 548), (208, 620, 244, 666, 300, 666)],
        [(300, 372), (366, 372, 420, 306, 420, 206), (420, 100, 372, 36, 300, 36),
         (228, 36, 180, 100, 180, 206), (180, 306, 234, 372, 300, 372)]]
    f['9'] = nines.light()                         # the old 9 (the 6 turned over) had a bowl too large for its neighbours
    f['6'] = [turn(c, 300, 350) for c in f['9']]   # and the 6 is the new 9 turned over again (owner, 2026-12-11)
    return f


LIGHT = _light()
# The Regulars' other figures are the base fonts' drawings, whose hairlines are 54-61 thick; the italics' own figures
# are 45-48. The 9 (and its turned 6) takes the Regulars' weight there, or it looks faint at 12-18 px (owner, 2026-12-11).
REGULAR = {**LIGHT, '9': nines.light(thin=nines.THIN_REGULAR)}
REGULAR['6'] = [turn(c, 300, 350) for c in REGULAR['9']]
BOLD = {**xfigures.FIG, '9': nines.bold()}
BOLD['6'] = [turn(c, 300, 350) for c in BOLD['9']]


# Width of the bar, drawn upright, in the proportional slashed zero (owner: "a bit narrower"). The
# Mono zero keeps its own. The proportional Regular's is narrowed in regular.py.
SLASH = {'B': 56.0, 'I': 41.0, 'BI': 54.0}


def slashed(p):
    """The zero with its slash confined inside the counter."""
    if p.bold:
        return xfigures.slashed_zero() if p.mono else xfigures.slashed_zero(width=SLASH[p.style])
    outer, counter = LIGHT['0']
    a, w = math.radians(62), 46.0 if p.mono else SLASH['I']
    nx, ny = -math.sin(a), math.cos(a)
    dist = lambda q: (q[0] - 300) * nx + (q[1] - 350) * ny
    return [outer, xfigures._keep(counter, lambda q: dist(q) - w / 2),
            xfigures._keep(counter, lambda q: -dist(q) - w / 2)]


def figure(p, ch, slash=False):
    src = BOLD if p.bold else LIGHT if p.italic else REGULAR
    outer, *counters = slashed(p) if ch == '0' and (slash or p.mono) else src[ch]
    s = Shape(outer)
    for c in counters:
        s.cut(c)
    # centre the cell in the tabular advance; the italic shear (pivot at mid x-height) leans the
    # figure 16 units right of centre at half cap height
    d = -16 if p.italic else 0
    return s, -20 + d, 600, -20 - d


for _ch in '0123456789':
    NUM[_ch] = (lambda c: lambda p: figure(p, c))(_ch)
