"""Letters of the Regulars derived from the hand-drawn ones (2026-12-16, owner: "take all the regular glyph changes and
extend them to all the related characters"): drawn by the kit at Regular weight, which builds the capitals from the
hand constructions themselves (handkit.py) and the lowercase from the same skeleton as handlc.py. Each replaces the
base font's traced letter and every glyph carrying it (handr.replace_letter, optical sidebearings kept)."""
import kit
import handr

LETTERS = 'ÆŒÐĐĦŁŦØÞŊƗɄ©®' + 'ΓΠΘΞΛΔΣΩΨ' + 'æœðđħłŧøþŋßĸſɨʉ'
MONO_ONLY = 'Ĳĳ'          # the Mono IJ and ij (2026-12-17); the proportional ones are the Regular's own I J i j


def redraw(font, mono, assemble):
    from assemble import HAND
    from mono import Mono
    p = kit.P('R', mono=mono)
    fitter = Mono(HAND) if mono else None
    cmap = font.getBestCmap()
    names, advances, centre = [], {}, {}
    for ch in LETTERS + (MONO_ONLY if mono else ''):
        if ord(ch) not in cmap or ch not in HAND:
            continue
        if mono:
            if ord(ch) not in fitter.mono.getBestCmap():
                continue
            shape, lsb, _, _ = fitter.fit(p, ch)
        else:
            shape, lsb, _, _ = HAND[ch](p)
        g = kit.ttglyph(kit.finish(p, kit.Shape(shape), lsb))
        more, widths, shifts = handr.replace_letter(font, ch, g, mono, assemble)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
    return names, advances, centre


def horns(font, mono, assemble):
    """Ơ ơ Ư ư and their accented forms: the font's own (new) letter with the kit's horn at the kit's horn anchor,
    aligned on the letter's right edge, and the old glyph's marks (contours wholly above or below the letter)."""
    import unicodedata
    import pathops
    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.pens.reverseContourPen import ReverseContourPen
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    import compose
    import marks as M
    import letters
    from headline import tt_contours
    from assemble import HAND
    from mono import Mono
    p = kit.P('R', mono=mono)
    fitter = Mono(HAND) if mono else None
    cmap = font.getBestCmap()
    glyf = font['glyf']
    names, advances = [], {}
    for cp, name in sorted(cmap.items()):
        nfd = unicodedata.normalize('NFD', chr(cp))
        if '̛' not in nfd or nfd[0] not in 'OoUu':
            continue
        ch = nfd[0]
        letter = tt_contours(font, glyf[cmap[ord(ch)]])
        lx = [x for pts, _ in letter for x, _ in pts]
        ly = [y for pts, _ in letter for _, y in pts]
        shape, lsb, ref, rsb = fitter.fit(p, ch) if mono else HAND[ch](p)
        shape = kit.Shape(shape) if not isinstance(shape, kit.Shape) else shape
        x0, y0, x1, y1 = shape.p.bounds
        hx, hy = compose.anchors(p, ch, shape, ref)['horn']
        dx = max(lx) - x1                                   # the kit letter on the font's letter, right edges
        s, cuts = kit.Shape(), []
        _, mark = M.build(p, 0x31B, ch.isupper())
        compose._place(s, cuts, mark, hx + dx, hy)
        for c in cuts:
            s.cut(c)
        horn = kit.ttglyph(s.contours())
        old = tt_contours(font, glyf[name])
        top, bottom = max(ly) - 2, min(ly)
        keep = [c for c in old if min(y for _, y in c[0]) > top or max(y for _, y in c[0]) < bottom + 2]
        path = pathops.op(letters._path(font, assemble, letter),
                          letters._path(font, assemble, tt_contours(font, horn)), pathops.PathOp.UNION)
        rec = RecordingPen()
        path.draw(rec)
        pen = TTGlyphPen(None)
        rec.replay(ReverseContourPen(pen))
        g = pen.glyph()
        g.coordinates.toInt()
        contours = tt_contours(font, g) + keep
        adv = font['hmtx'][name][0]
        glyf[name] = assemble(font, contours)
        glyf[name].recalcBounds(glyf)
        if not mono:
            adv = max(adv, glyf[name].xMax + 20)
        font['hmtx'][name] = (adv, glyf[name].xMin)
        names.append(name)
        advances[name] = adv
    return names, advances, {}
