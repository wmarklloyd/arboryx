"""The full-size epsilon, gamma and glottal-stop letters (ɛ ɜ ε, γ ɣ Ɣ ɤ Ɤ, ʔ ʕ Ɂ ɂ), drawn in place of the base fonts'
traced ones (2026-12-19, owner: "fix the flaws you found"). Each is as wide as the old one and takes its place with its
optical sidebearings (handr.replace_letter), so every glyph carrying its outline (έ ἐ ὲ ...) gets the new drawing."""
import kit
import lc
from kit import Shape, drop, flipx, meet, on


def epsilon(p, w, tall=1.0):
    """The c's ball above, the e's tail below, a level arm between two bowls, the upper one smaller."""
    lo, up = p.O - 6, p.O - 14
    br, t = p.ball * .86, p.tt
    x1 = w * .045
    Y = lambda v: (v + 12) * tall - 12                   # heights of the small letter, stretched for the capital
    it, ib = Y(532) - t, t - 12
    bx, by = w - br - 12, it - br * .574 - 5
    cr = on(bx, by, br, 145)
    ya, yb = Y(278) + t * .47, Y(278) - t * .47
    xa = w * .68
    return Shape([(bx + br, by),
                  *drop(bx, by, br, 0, -215 / 90),
                  meet(cr, (-.75, .66), (w * .545, it), (-1, 0)),
                  (w * .40, it, x1 + up, Y(456), x1 + up, Y(396)),
                  (x1 + up, Y(346), w * .46, ya, w * .60, ya),
                  (xa, ya), (xa, yb), (w * .60, yb),
                  (w * .42, yb, lo, Y(210), lo, Y(148)),
                  (lo, Y(92), w * .40, ib, w * .555, ib),
                  (w * .68, ib, w - 96, ib + 22, w - t * .72, 80 + t * .74),
                  (w, 80),
                  (w * .895, 28, w * .75, -12, w * .54, -12),
                  (w * .22, -12, 0, Y(42), 0, Y(140)),
                  (0, Y(208), w * .10, Y(260), w * .25, Y(284)),
                  (w * .12, Y(306), x1, Y(346), x1, Y(398)),
                  (x1, Y(478), w * .24, Y(532), w * .535, Y(532)),
                  (w * .755, Y(532), bx + br, by + br * 1.35, bx + br, by)])


def capital_epsilon(p, w):
    """The small letter stretched to the capital's height, the strokes left as heavy as they were."""
    return epsilon(p, w, 712 / 544)


def gamma(p, w, top, bot, cross):
    """A heavy and a light stroke that cross and close in a loop; top of the arms, bottom of the loop, height of the
    crossing."""
    hl, hr = lc._hw(p)
    H = cross - bot                                     # the loop's height
    k = min(1.0, H / 300)
    cx = w * .50
    sl, sr = (cx - hl / 2) / (top - cross), (w - hr / 2 - cx) / (top - cross)
    ll, lr = lambda y: cx - hl / 2 + sl * (cross - y), lambda y: cx + hl / 2 + sl * (cross - y)
    rl, rr = lambda y: cx - hr / 2 - sr * (cross - y), lambda y: cx + hr / 2 - sr * (cross - y)

    def x_of(f, g):
        a, b = f(0) - g(0), f(100) - g(100)
        y = -a * 100 / (b - a)
        return f(y), y
    tip, right, left = x_of(lr, rl), x_of(lr, rr), x_of(ll, rl)
    half = max(hl * .5 + 40 * k,                        # the loop is wider than the crossing, so that the
               cx - left[0] + 18 * k, right[0] - cx + 18 * k)   # strokes swell into it without turning back (no knob)
    xl, xr = cx - half, cx + half
    ym = bot + .36 * H
    rise_l, rise_r = left[1] - ym, right[1] - ym        # from the loop's widest point up to the strokes
    bel = min(.26 * H, .45 * rise_l)                    # the handles never pass each other (that made a knob)
    ber = min(.26 * H, .45 * rise_r)
    s = Shape([(0, top - 14), (20, top), (hl, top), tip, (w - hr, top), (w, top), right,
               (min(right[0] + sl * rise_r * .35, xr - 8), right[1] - rise_r * .35, xr, ym + ber, xr, ym),
               (xr, ym - H * .21, cx + half * .62, bot, cx, bot),
               (cx - half * .62, bot, xl, ym - H * .21, xl, ym),
               (xl, ym + bel, max(left[0] - sr * rise_l * .35, xl + 8), left[1] - rise_l * .35, *left)])   # the handles stay inside the loop
    side = hl * (.62 if H > 200 else .5)                # the loop's walls and floor
    floor = p.tt * (.86 if H > 200 else .7)
    a, b = xl + side, xr - side * .82
    m = (a + b) / 2 - 3
    crown = right[1] - H * (.20 if H > 200 else .16)
    cy = min(ym + H * .14, crown - 30)
    low = bot + floor
    s.cut([(m, crown),
           (m + (b - m) * .4, crown - (crown - cy) * .3, b, cy + (crown - cy) * .2, b, ym),
           (b, ym - (ym - low) * .62, m + (b - m) * .62, low, m, low),
           (m - (m - a) * .62, low, a, ym - (ym - low) * .62, a, ym),
           (a, cy + (crown - cy) * .2, m - (m - a) * .4, crown - (crown - cy) * .3, m, crown)])
    return s


def glottal(p, w, top=712):
    """The question mark's hook (punct.question) on a stem that stands on the line."""
    br, th, sw = p.ball, p.O, p.S
    k = 1.0 if top >= 700 else .84
    br *= k
    y = lambda v: top - (712 - v) * k                   # the hook's heights, hung from the top
    mx = w * .50
    it = top - p.tt
    b = br + 4, y(550), br
    xi = w - th                                         # the hook's inner side
    cr = on(*b, 50)                                     # where the counter meets the ball
    apex = max(min(w * .54, xi - w * .17),              # the counter's crown: clear of the side, so it rounds,
               cr[0] + 1.05 * (it - cr[1]) + 14)        # and clear of the ball
    return Shape([(4, y(550)), (4, y(646), w * .22, top, w * .52, top),
                  (w * .82, top, w, y(634), w, y(536)),
                  (w, y(462), w * .90, y(420), w * .78, y(384)),
                  (w * .68, y(354), mx + sw / 2, y(330), mx + sw / 2, y(284)),
                  (mx + sw / 2, 0), (mx - sw / 2, 0), (mx - sw / 2, y(290)),
                  (mx - sw / 2, y(366), w - th, y(430), w - th, y(534)),
                  (xi, y(612), apex + (xi - apex) * .62, it, apex, it),
                  meet((apex, it), (-1, 0), cr, (-.72, -.69)),
                  *drop(*b, 50, -230 / 90)])


def mirrored(shape, w):
    return Shape(*(flipx(c, w / 2) for c in shape.contours()))


DRAW = {
    'ε': epsilon, 'ɛ': epsilon, 'ɜ': lambda p, w: mirrored(epsilon(p, w), w),
    'γ': lambda p, w: gamma(p, w, 520, -252, 66), 'ɣ': lambda p, w: gamma(p, w, 520, -252, 66),
    'Ɣ': lambda p, w: gamma(p, w, 700, -12, 232), 'Ɤ': lambda p, w: gamma(p, w, 700, -12, 232),
    'ɤ': lambda p, w: gamma(p, w, 520, -12, 186),
    'Ɛ': lambda p, w: capital_epsilon(p, w),
    'ʔ': glottal, 'ʕ': lambda p, w: mirrored(glottal(p, w), w), 'Ɂ': glottal,
    'ɂ': lambda p, w: glottal(p, w, 546),
}


def draw(font, ch, style, mono):
    """The glyph of ch, upright or italic as the face is, as wide as the one it replaces."""
    name = font.getBestCmap()[ord(ch)]
    g = font['glyf'][name]
    p = kit.P(style, mono=mono)
    lean = kit.TAN if p.italic else 0.0
    xs = [x - (y - kit.SHEAR_Y) * lean for x, y in g.getCoordinates(font['glyf'])[0]]
    w = round(max(xs) - min(xs))
    return kit.ttglyph(kit.finish(p, DRAW[ch](p, w), 0))


def apply(font, style, mono, assemble):
    """Every letter the font has. Returns (names, advances, centre shifts)."""
    import handr
    names, advances, centre = [], {}, {}
    cmap = font.getBestCmap()
    glyphs = {ch: draw(font, ch, style, mono) for ch in DRAW if ord(ch) in cmap}      # widths read before any change
    import greeklc                                       # the rest of the Greek lowercase (2026-12-26)
    glyphs.update({ch: greeklc.draw(font, ch, style, mono) for ch in greeklc.DRAW if ord(ch) in cmap})
    for ch, g in glyphs.items():
        got, adv, shift = handr.replace_letter(font, ch, g, mono, assemble, follow=True)
        names += [n for n in got if n not in names]
        advances.update(adv)
        centre.update(shift)
    return names, advances, centre
