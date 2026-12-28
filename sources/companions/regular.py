"""The redrawn glyphs of the two pinned Regulars.

usage: python sources/companions/regular.py OUTDIR          (build.py runs this, after hintit.py)

Both Regulars come from the pinned base fonts. Some glyphs are redrawn here:
  both          J, J circumflex, IJ and the ampersand (amp.py; J and J circumflex then redrawn by handuc.py)
  both          A, r, b, y, x and every glyph carrying their outlines (headline.py; the proportional
                r is 8 units wider, and the kerning after it is reset)
  proportional  also the slashed zero (feature `zero`), rebuilt from the plain zero with a narrower bar
  both          the Greek letters with stacked accents, put together again from their parts (greek.py)
  both          the Cyrillic, which the base fonts do not have (cyrtables.py, cyrillic.py)
  both          Q, the Bold's drawing at Regular weight (the traced tail was lumpy)
  both          a c B C the same way, with every glyph carrying them (letters.py)
  both          the R and N drawn by hand (handr.py, handn.py), the lowercase a-z on the original n's serif
                (handlc.py), and the capitals C D E F G H I L M N O Q T U W on the curved capital serif (handuc.py,
                approved 2026-12-15; its N replaces handn's), each with every glyph carrying it
  both          small notches and steps where traced parts were joined: circumflex, caron, hook above, horn,
                ogonek and hook joins, ff/fl, angle brackets, double-struck N and Q (repair.py)
  both          serif humps where a serif meets its stem on the cap line, baseline, x-height ... (humps.py)
Each font is hinted with the project settings, which reproduce the base Regular's instructions exactly,
and only the redrawn and new glyphs (outline and instructions) are carried into a copy of the base font. The
proportional J is 17 units wider than the base one: its mark anchors and the accent of J circumflex
follow, and in IJ the J stands clear of the I. Writes OUTDIR/hinted/<family>-Regular.ttf; every other
glyph stays that of the base. U+0248 and U+A7B2 keep the base drawing.
"""
import copy
import json
import math
import os
import shutil
import sys
import tempfile

VDIR = os.path.abspath(sys.argv[1])
os.environ['ARBORYX_HINT_DIR'] = os.path.join(VDIR, 'hinting')
sys.dont_write_bytecode = True
import kit  # noqa: E402,F401      (puts skia-pathops on the path)
import pathops  # noqa: E402
from fontTools.pens.recordingPen import RecordingPen  # noqa: E402
from fontTools.pens.reverseContourPen import ReverseContourPen  # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates  # noqa: E402

from paths import BASE  # noqa: E402
import hint  # noqa: E402
import hintedges  # noqa: E402
import hintit  # noqa: E402
import amp  # noqa: E402
import repair  # noqa: E402
import humps  # noqa: E402
import cyrtables  # noqa: E402
import smallr  # noqa: E402   (IPA small capital R and B from the font's small capitals)
import dq  # noqa: E402   (the approved double-struck Q, 2026-12-14)
import fit  # noqa: E402   (clean points for every outline, shapes kept)
import greek  # noqa: E402
import headline  # noqa: E402
import letters  # noqa: E402
import handr  # noqa: E402   (the approved R, 2026-12-13)
import handn  # noqa: E402   (the hand-drawn N, 2026-12-14)
import handlc  # noqa: E402   (the hand-drawn lowercase a-z, classic n serif, approved 2026-12-15)
import handuc  # noqa: E402   (hand-drawn capitals with the curved serif, approved 2026-12-15)
import sevens  # noqa: E402
import nines  # noqa: E402
import widths as letterlike  # noqa: E402   (regular.py has a variable named widths)
from headline import shifted, tt_contours  # noqa: E402
from lc import LC  # noqa: E402
from uc import UC  # noqa: E402
from num import NUM  # noqa: E402
from punct import PUNCT  # noqa: E402
from latin import LATIN  # noqa: E402
from mono import Mono  # noqa: E402

assert os.path.abspath(hint.CONTROL_DIR).startswith(VDIR), 'control files would leave the draft folder'
HAND = {**LC, **UC, **NUM, **PUNCT, **LATIN}
SMALLCAPS = os.environ.get('ARBORYX_SMALLCAPS', '1') == '1'      # small capitals in the proportional Regular
MOVE = 17                       # the proportional J: stem 231 -> 248, same ink edge and right side
IJ_AT = 317                     # proportional IJ: its J, 46 clear of the I as in the other styles
IJ_WAS = 227                    # where the J stood in the base IJ
CENTRE, ANGLE = (280.0, 350.0), 62.0          # as in the base slashed zero, whose bar is 75 wide
Q_AT, Q_ADV = 58, 722                         # the proportional Q: ink edge and advance of the base Q
ZERO_MONO = 7                                 # the 0 sits this much further right in the Mono cell
WIDTH = 54.0                                  # the Regular's thin of curves


def contours(font, name):
    pen = RecordingPen()
    font.getGlyphSet()[name].draw(pen)
    out, cur = [], []
    for op, args in pen.value:
        cur.append((op, args))
        if op in ('closePath', 'endPath'):
            out.append(cur)
            cur = []
    return out


def filled(contour):
    path = pathops.Path()
    pen = path.getPen()
    for op, args in contour:
        getattr(pen, op)(*args)
    return path


def plain_zero(font, dx=0):
    """The base 0, the same shape to within 4 units, with points at its top, bottom and sides and its ends on the
    figures' -12 / 712 (zero.json). The traced 0 ran from -15 to 715 and had no point at the ends, so ttfautohint
    found no edge there and its bottom was all but invisible from 11 to 24 px (2026-12-11)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zero.json'), encoding='utf-8') as f:
        e = json.load(f)
    g = Glyph()
    g.numberOfContours = len(e['ends'])
    g.coordinates = GlyphCoordinates([(x + dx, y) for x, y in e['points']])
    g.flags, g.endPtsOfContours = bytearray(e['flags']), e['ends']
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(font['glyf'])
    return g


def band(width, dx=0):
    a = math.radians(ANGLE)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    cx, cy = CENTRE[0] + dx, CENTRE[1]
    pts = [(cx + s * 600 * ux + t * width / 2 * nx, cy + s * 600 * uy + t * width / 2 * ny)
           for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [('moveTo', (pts[0],))] + [('lineTo', (p,)) for p in pts[1:]] + [('closePath', ())]


def slashed_zero(font, width=WIDTH, dx=0):
    outer, counter = contours(font, 'zero')
    holes = pathops.op(filled(counter), filled(band(width, dx)), pathops.PathOp.DIFFERENCE)
    shape = pathops.op(filled(outer), holes, pathops.PathOp.DIFFERENCE)

    def draw(reverse):
        pen = TTGlyphPen(None)
        shape.draw(ReverseContourPen(pen) if reverse else pen)
        g = pen.glyph()
        g.recalcBounds(font['glyf'])
        return g

    def first_area(g):
        c, ends, _ = g.getCoordinates(font['glyf'])
        pts = max((list(c[(ends[i - 1] + 1 if i else 0):e + 1]) for i, e in enumerate(ends)),
                  key=lambda q: max(p[0] for p in q) - min(p[0] for p in q))
        return sum(pts[i - 1][0] * pts[i][1] - pts[i][0] * pts[i - 1][1] for i in range(len(pts)))

    g = draw(False)
    if first_area(g) > 0:                      # TrueType outer contours run clockwise
        g = draw(True)
    assert g.numberOfContours == 3, g.numberOfContours
    return g


def moved(shape, dx):
    return shape.mapped(lambda x, y: x + dx, lambda x, y: y)


def outlines(shape):
    return kit.finish(kit.P('R'), shape, 0)


def new_shapes(mono):
    """name -> (cubic contours, advance)."""
    if not mono:
        p = kit.P('R')
        j = amp.jay(p, 94, 84, 60, -204)
        j_at = 231 + MOVE
        s, lsb, ref, rsb = amp.ampersand(p)
        q = UC['Q'](p)[0]                           # the Bold's drawing at Regular weight: smooth tail and bowl
        a, alsb, aref, arsb = PUNCT['@'](p)         # the serif @ (2026-12-16): its own sidebearings
        return {'Q': (outlines(moved(q, Q_AT)), Q_ADV),
                'at': (outlines(moved(a, alsb)), int(round(alsb + aref + arsb))),
                'J': (outlines(moved(j, j_at)), 426 + MOVE),
                'IJ': (outlines(moved(j, j_at + IJ_AT)), IJ_AT + 426 + MOVE),
                'ampersand': (outlines(moved(s, lsb)), int(round(ref + lsb + rsb)))}
    p = kit.P('R', mono=True)
    p.ext = 86.0                                    # reaches the ink edge of the earlier J (53)
    j = amp.jay(p, 94, 170, 63, -188 - .7 * p.ext)
    small = amp.narrow_jay(kit.P('R'), 73, 88, 33, 174)      # IJ: stem 427..500, ink 253..533
    s, lsb, ref, rsb = Mono(HAND).fit(kit.P('R', mono=True), '&')
    q, qlsb, _, _ = Mono(HAND).fit(kit.P('R', mono=True), 'Q')
    a, alsb, _, _ = Mono(HAND).fit(kit.P('R', mono=True), '@')
    return {'Q': (outlines(moved(q, qlsb)), 573),
            'at': (outlines(moved(a, alsb)), 573),
            'J': (outlines(moved(j, 353)), 573),
            'IJ': (outlines(moved(small, 427)), 573),
            'ampersand': (outlines(moved(s, lsb)), 573)}


def assemble(font, contours):
    """A simple glyph from (points, flags) contours."""
    g = Glyph()
    g.numberOfContours = len(contours)
    pts, flags, ends = [], bytearray(), []
    for p, f in contours:
        pts += p
        flags += bytes(v & 1 for v in f)
        ends.append(len(pts) - 1)
    g.coordinates, g.flags, g.endPtsOfContours = GlyphCoordinates(pts), flags, ends
    g.program = ttProgram.Program()
    g.program.fromBytecode(b'')
    g.recalcBounds(font['glyf'])
    return g


def redraw(font, mono):
    """Replace J, J circumflex, IJ and the ampersand in a dehinted Regular; returns names and advances."""
    old = {n: tt_contours(font, font['glyf'][n]) for n in ('J', 'Jcircumflex', 'IJ')}
    assert [len(old[n]) for n in ('J', 'Jcircumflex', 'IJ')] == [1, 2, 2]
    shapes = new_shapes(mono)

    def drawn(name):
        g = kit.ttglyph(shapes[name][0])
        g.recalcBounds(font['glyf'])
        return tt_contours(font, g)

    new = {n: drawn(n) for n in shapes}
    dx = 0 if mono else MOVE
    accent = max(old['Jcircumflex'], key=lambda c: min(y for _, y in c[0]))
    letter_i = min(old['IJ'], key=lambda c: max(x for x, _ in c[0]))
    glyphs = {'J': new['J'],
              'Jcircumflex': new['J'] + [shifted(accent, dx)],
              'IJ': new['IJ'] + [letter_i],
              'ampersand': new['ampersand'], 'Q': new['Q'], 'at': new['at']}
    adv = {'Q': shapes['Q'][1], 'J': shapes['J'][1], 'Jcircumflex': shapes['J'][1], 'IJ': shapes['IJ'][1],
           'ampersand': shapes['ampersand'][1], 'at': shapes['at'][1]}
    for name, contours in glyphs.items():
        g = assemble(font, contours)
        font['glyf'][name] = g
        font['hmtx'][name] = (adv[name], g.xMin)
    return list(glyphs), adv


def move_anchors(font):
    shifts = {'J': lambda x: MOVE, 'Jcircumflex': lambda x: MOVE,
              'IJ': lambda x: IJ_AT - IJ_WAS + MOVE if x > 400 else (IJ_AT - IJ_WAS + MOVE) // 2}
    seen = 0
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if not hasattr(sub, 'BaseCoverage'):
                continue
            for name, f in shifts.items():
                if name not in sub.BaseCoverage.glyphs:
                    continue
                record = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(name)]
                anchors = []
                for a in record.BaseAnchor:
                    if a is not None:
                        a = copy.copy(a)
                        a.XCoordinate += f(a.XCoordinate)
                    anchors.append(a)
                record.BaseAnchor = anchors
                seen += 1
    assert seen == 3, seen


def draft_glyphs(family, plain, lowercase=True):
    """The redrawn glyphs of a dehinted base Regular, up to the Cyrillic copies. With lowercase=False the hand-drawn
    lowercase (handlc.py) and capitals (handuc.py) are left out: ttfautohint's reference reads its zones from those
    outlines (see build)."""
    mono = family == 'ArboryxMono'
    name = f'{family}-Regular.ttf'
    base = TTFont(os.path.join(BASE, name), recalcTimestamp=False)
    draft = TTFont(plain)
    names, advances = redraw(draft, mono)
    more, widths = headline.redraw(draft, mono, assemble)
    names += more
    advances.update(widths)
    more, widths, centre = letters.redraw(draft, mono, assemble)    # a c B C (before the Cyrillic copies them)
    names += more
    advances.update(widths)
    more, widths, shifts = handr.redraw(draft, mono, assemble)      # the approved R and the glyphs that carry it
    names += more
    advances.update(widths)
    centre.update(shifts)
    more, widths, shifts = handn.redraw(draft, mono, assemble)      # the hand-drawn N and the glyphs that carry it
    names += more
    advances.update(widths)
    centre.update(shifts)
    if lowercase:
        more, widths, shifts = handlc.redraw(draft, mono, assemble)  # the hand-drawn lowercase (replaces a c b r x y above)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        more, widths, shifts = handuc.redraw(draft, mono, assemble)  # the hand-drawn capitals (replace C above, and N)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        import derived                                              # letters derived from them (2026-12-16)
        more, widths, shifts = derived.redraw(draft, mono, assemble)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        more, widths, shifts = derived.horns(draft, mono, assemble)     # Ơ ơ Ư ư on the new letters
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        import kin                                                  # IPA and African letters made from them
        more, widths, shifts, report = kin.apply(draft, plain, mono, False)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        print(f'remade from the new letters in {family}: {len(more)};',
              ' '.join(f'{c}: {why}' for c, why in report.items() if why != 'remade') or 'none skipped', flush=True)
        import superiors                                            # the superior and inferior letters, ª º
        more, widths, shifts = superiors.apply(draft, 'R', mono)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        import phonetic                                             # the full-size epsilon, gamma, glottal stops
        more, widths, shifts = phonetic.apply(draft, 'R', mono, assemble)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        import redrawn as redrawn_letters                           # ezh, hooked v, ... and the Mono's joined letters (2026-12-27)
        more, widths, shifts = redrawn_letters.early(draft, 'Regular', mono, assemble)
        names += [n for n in more if n not in names]
        advances.update(widths)
        centre.update(shifts)
        import hooks                                                # hooks, tails, ogoneks, cedillas (2026-12-26)
        more, shifts = hooks.moved(draft, f'{family}-Regular')
        names += [n for n in more if n not in names]
        advances.update({n: draft['hmtx'][n][0] for n in more})
        centre.update(shifts)
    pinned = sevens.apply(draft, name[:-4])            # the 7 and its four dependents, as agreed 2026-12-03
    names += pinned
    advances.update({n: draft['hmtx'][n][0] for n in pinned})
    pinned = nines.apply(draft, name[:-4])             # the redrawn 9, its small forms and 1/9 (owner, 2026-12-11)
    names += pinned
    advances.update({n: draft['hmtx'][n][0] for n in pinned})
    if lowercase:                                       # the hinting reference keeps the old Greek capitals
        import twins
        more, shifts = twins.redraw(draft)
        names += [n for n in more if n not in names]
        advances.update({n: draft['hmtx'][n][0] for n in more})
        centre.update(shifts)
    stacked, capitals = greek.redraw(draft, mono, kit.P('R', mono=mono))     # after the new Mono A
    names += stacked
    advances.update({n: draft['hmtx'][n][0] for n in stacked})
    if not mono:
        fitted, widths_of = letterlike.redraw(draft, kit.P('R'))
        names += fitted
        advances.update(widths_of)
    draft['glyf']['zero'] = plain_zero(draft, ZERO_MONO if mono else 0)
    if mono:                                     # the Mono 0 is the slashed one
        draft['glyf']['zero'] = slashed_zero(draft, 75.0, ZERO_MONO)
    names.append('zero')
    advances['zero'] = base['hmtx']['zero'][0]
    if not mono:
        draft['glyf']['zero.slash'] = slashed_zero(draft)
        names.append('zero.slash')
        advances['zero.slash'] = base['hmtx']['zero.slash'][0]
    cyrillic = cyrtables.draft_regular(draft, mono, plain, os.path.join(BASE, name), HAND,
                                       lambda f, n: tt_contours(f, f['glyf'][n]), assemble)
    return draft, names, advances, centre, capitals, cyrillic


def build(family):
    mono = family == 'ArboryxMono'
    name = f'{family}-Regular.ttf'
    base = TTFont(os.path.join(BASE, name), recalcTimestamp=False)
    work = os.path.join(VDIR, 'regular')
    os.makedirs(work, exist_ok=True)
    os.makedirs(hint.CONTROL_DIR, exist_ok=True)
    plain = os.path.join(work, 'dehinted-' + name)
    hintit.dehint(os.path.join(BASE, name), plain)
    draft, names, advances, centre, capitals, cyrillic = draft_glyphs(family, plain)
    moved_ink = {}                               # how far copies.py moved the middle of a letter's ink
    redrawn = set(names)                         # drawn here: lsb = xMin, as for every new outline
    fixed = repair.repair(draft)                 # notches and steps at the joins of traced parts
    fixed = {n: r for n, r in fixed.items() if r[0]}
    names += [n for n in fixed if n not in names]
    advances.update({n: draft['hmtx'][n][0] for n in fixed})
    print(f'repaired in {name}: {len(fixed)} glyphs, {sum(r[0] for r in fixed.values())} joins', flush=True)
    names += [n for n in dq.apply(draft) if n not in names]
    advances['uni211A'] = draft['hmtx']['uni211A'][0]
    flat = humps.flatten(draft)                  # serif humps on the cap line, baseline, x-height ... (humps.py)
    print(f'flattened in {name}: {len(flat)} glyphs, {sum(map(len, flat.values()))} humps', flush=True)
    src = os.path.join(work, name)
    small = SMALLCAPS
    reference = plain
    if small:
        # ttfautohint hints the small capitals as a style of their own only if the smcp feature is there
        # while it runs, and a new style adds a blue zone: so the Regular is hinted whole. Its reference must
        # have the same scripts as the face (Latin, Cyrillic, small capitals): with a reference that lacks
        # Cyrillic the Cyrillic zones are lost. The redrawn letters (headline.py, letters.py) keep their base outlines in it, as
        # they always did, since ttfautohint reads its alignment zones from them.
        import copies
        import scfont
        copies.early(draft, 'Regular', mono, moved_ink)     # capitals made from the present letters, before their small capitals
        if mono:
            print('small capitals', scfont.install_mono(draft, 'Regular'), flush=True)
        else:
            print('small capitals', scfont.install(draft, 'Regular', src + '.tmp'), flush=True)
            os.unlink(src + '.tmp')
        flat.update(humps.flatten(draft))        # small capitals made from the capitals: check them too
        draft.save(src)
        reference = os.path.join(work, 'reference-' + name)
        reference_font, unchanged = TTFont(src), TTFont(plain)
        for ch in '0Arbxy' + letters.LETTERS:
            g = reference_font.getBestCmap()[ord(ch)]
            reference_font['glyf'][g] = unchanged['glyf'][g]
            reference_font['hmtx'][g] = unchanged['hmtx'][g]
        # the hand-drawn lowercase and capitals and every glyph that carries them (accented, Cyrillic copies) keep
        # the outlines they had before them, so the zones of all eight faces stay those of the release (2026-12-15)
        before = draft_glyphs(family, plain, lowercase=False)[0]
        repair.repair(before)                    # the same steps as the draft above, in the same order
        dq.apply(before)
        humps.flatten(before)
        # the small capitals too: the Mono ones, and the Greek and Cyrillic ones of both, are made from the capitals'
        # outlines, and theirs set the small-cap and baseline zones of every face (2026-12-15)
        if mono:
            scfont.install_mono(before, 'Regular')
        else:
            scfont.install(before, 'Regular', src + '.before.tmp')
            os.unlink(src + '.before.tmp')
        humps.flatten(before)
        moved = [g for g in before.getGlyphOrder() if g in draft['glyf'].glyphs
                 and before['glyf'][g].getCoordinates(before['glyf'])[0]
                 != draft['glyf'][g].getCoordinates(draft['glyf'])[0]]
        keep = set(reference_font.getBestCmap()[ord(ch)] for ch in '0Arbxy' + letters.LETTERS)
        for g in moved:
            if g not in keep:
                reference_font['glyf'][g] = before['glyf'][g]
                reference_font['hmtx'][g] = before['hmtx'][g]
        print(f'reference for {name}: {len(moved)} glyphs with their outlines before the hand-drawn letters',
              flush=True)
        reference_font.save(reference)
        shutil.copyfile(reference, os.path.join(VDIR, 'reference-' + name))
    if small:
        for g in smallr.apply(draft):
            names += [g] if g not in names else []
            advances[g] = draft['hmtx'][g][0]
    import agreed
    import copies
    import geometry
    import redrawn as redrawn_letters
    refitted = fit.redraw(draft, name, [draft.getBestCmap()[ord(ch)] for ch in [*handlc.DRAWN, *handuc.APPROVED, *handuc.DRAFT]],   # drawn clean
                          drawn=[*agreed.glyphs(draft, name[:-4]), *redrawn_letters.glyphs(draft, mono)])
    import symbols
    late = symbols.apply(draft, name[:-4]) + agreed.settle(draft, name[:-4])      # symbols; the drawings agreed 2026-12-26
    late += geometry.apply(draft, 'Regular', mono) + redrawn_letters.late(draft, 'Regular', mono)      # signs drawn anew (2026-12-27)
    late += copies.late(draft, 'Regular', mono, shifts=moved_ink)      # characters made again from the present letters (2026-12-28)
    import clearance
    import twins
    late += twins.lower(draft, 'Mono' in name)
    late += clearance.apply(draft)
    names += [n for n in dict.fromkeys(late) if n not in names]
    advances.update({n: draft['hmtx'][n][0] for n in late})
    redrawn.update(late)
    draft.save(src)
    hint.make_controls(src, src, hintedges.lines(src), hintedges.finish(src))
    tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
    # r, x, b and y are among the letters ttfautohint reads its alignment zones from; the zones and the
    # shared programs must stay the base font's, so they are read from the unchanged outlines
    hint.autohint(src, tmp, reference=reference, control_file=hint.control_path(src))
    hinted = TTFont(tmp)
    if small:
        # the shared programs and zones are the new ones, so every glyph takes its program from this run
        # (outlines are the same; only the encoded glyphs and the 13 reachable through GSUB are checked)
        for tag in ('fpgm', 'prep', 'cvt ', 'gasp'):
            base[tag] = hinted[tag]
        for field in ('maxFunctionDefs', 'maxStorage', 'maxTwilightPoints', 'maxZones', 'maxStackElements'):
            setattr(base['maxp'], field, getattr(hinted['maxp'], field))
        for g in base.getGlyphOrder():
            if g in hinted['glyf'].glyphs:
                glyph = hinted['glyf'][g]
                glyph.expand(hinted['glyf'])
                base['glyf'][g] = glyph
    else:
        for tag in ('fpgm', 'prep', 'cvt '):       # the new glyph programs must fit the base font's own
            assert hinted.reader[tag] == base.reader[tag], tag
    flat = {g: v for g, v in flat.items() if g in base['hmtx'].metrics}
    names += [g for g in flat if g not in names]
    refitted = [g for g in refitted if g in base['hmtx'].metrics]
    names += [g for g in refitted if g not in names]
    advances.update({g: base['hmtx'][g][0] for g in refitted if g not in advances})
    advances.update({g: base['hmtx'][g][0] for g in flat if g not in advances})
    # a repaired or flattened base glyph keeps the base's own gap between lsb and xMin (a few base glyphs have one,
    # and renderers place the outline by lsb); a redrawn one has none
    unchanged = TTFont(plain)                    # base['glyf'] already holds the hinted outlines
    lsb_gap = {g: unchanged['hmtx'][g][1] - unchanged['glyf'][g].xMin for g in list(fixed) + list(flat) + refitted
               if g not in redrawn and g in unchanged['glyf'].glyphs and unchanged['glyf'][g].numberOfContours > 0}
    for g in names:
        glyph = hinted['glyf'][g]
        glyph.expand(hinted['glyf'])
        base['glyf'][g] = glyph
        base['hmtx'][g] = (advances[g], glyph.xMin + lsb_gap.get(g, 0))
    for field in ('maxSizeOfInstructions', 'maxStackElements', 'maxPoints', 'maxContours'):
        setattr(base['maxp'], field, max(getattr(base['maxp'], field), getattr(hinted['maxp'], field)))
    for g, dx in moved_ink.items():
        centre[g] = centre.get(g, 0) + dx
    letters.move_anchors(base, centre)
    if not mono:
        move_anchors(base)
        headline.kern(base)
    import twins
    twins.anchors(base)
    greek.move_anchors(base, capitals, 0.0)
    added = cyrtables.finish_regular(base, hinted, cyrillic)
    if not mono:
        print(cyrtables.kern(base, 'Regular'), flush=True)
        base['OS/2'].recalcAvgCharWidth(base)
    print(f'Cyrillic in {name}: {len(added)} glyphs', flush=True)
    if small:
        for g in hinted.getGlyphOrder():
            if g.endswith('.sc'):                  # carried with their hinting; scfont adds their tables
                glyph = hinted['glyf'][g]
                glyph.expand(hinted['glyf'])
                base['glyf'][g] = glyph
                base['hmtx'][g] = hinted['hmtx'][g]
        if mono:
            print('small capitals', scfont.install_mono(base, 'Regular'), flush=True)
        else:
            print('small capitals', scfont.install(base, 'Regular', os.path.join(work, 'sc-scratch.ttf')), flush=True)
        print('small capitals, finished', scfont.finish(base, 'Regular', mono), flush=True)
    done = os.path.join(VDIR, 'hinted', name)
    os.makedirs(os.path.dirname(done), exist_ok=True)
    base.save(done)
    hinted.close()
    os.unlink(tmp)
    print('redrawn in', name + ':', ', '.join(names), flush=True)


if __name__ == '__main__':
    for fam in ('Arboryx', 'ArboryxMono'):
        build(fam)
