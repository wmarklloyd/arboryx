"""Hint Arboryx Mono with ttfautohint at its strongest settings.

    python hint.py                 # hint build/fields-ttf/*.ttf (buildx.py runs this after building)
    python hint.py --controls-only # just regenerate sources/hinting/*.ttfa.txt

The unhinted fonts are kept in build/unhinted/ (hinting always starts from them, so this can be
re-run). Settings (TTFA):

* hinting at every size (no hinting limit), hinting range 6-96 ppem;
* strong stem widths in all three renderers (grayscale, GDI ClearType, DirectWrite ClearType):
  stems snap to whole pixels, the crispest result, as a terminal font wants;
* x-height rounded up at 14 ppem and below; Windows compatibility (clip at usWin metrics);
* symbols and other glyphs outside a script are hinted with the Latin zones (fallback latn);
* Bold takes its blue zones from Regular (`reference_file`), so both weights snap to the same
  x-height, cap height and ascender at every size and bold text lines up with regular text;
* no ttfautohint info in the version string (its bundled dev-build number, e.g. 1.8.4.16-eb64,
  fails fontspector's old_ttfautohint parser; the sister project does the same) and no TTFA table.

Per-style control files in sources/hinting/ (generated here, re-made on every run because they
address points by index):

1. Box drawing, block elements and the dotted circle have selected points marked `nodir` (`n`).
   In ttfautohint this removes those points from horizontal segments and makes them weak; it does
   not disable all grid fitting or guarantee unhinted scaling. Seam continuity must be verified
   in the resulting native-hinted font at actual text sizes and renderers.
2. Delta hints keep accents clear of their letters where hinting closed the gap (method from the
   sister project, Noto Serif Mono): for every precomposed letter, the hinted and unhinted
   gaps between body and accent are compared at 8-36 ppem in FreeType's v40 and v35
   interpreters, and the accent is moved 1 px away where hinting closed a gap of at least
   0.75 px, unless that would take it past usWinAscent/usWinDescent.
3. The dot and macron of U+0230 receive a separate size-specific adjustment where their
   unhinted gap is large enough and moving the macron still fits within usWinAscent.
"""
import collections
import ctypes
import math
import os
import shutil
import sys
import tempfile
import unicodedata as ud

from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# fonts/ttf holds released fonts that buildx.py does not reproduce (the companions come from
# sources/companions/). This builder's output and its unhinted copies live under build/.
LIVE_DIR = os.path.join(ROOT, 'fonts', 'ttf')
FONT_DIR = os.environ.get('ARBORYX_FONT_DIR') or os.path.join(ROOT, 'build', 'fields-ttf')
UNHINTED_DIR = os.path.join(ROOT, 'build', 'fields-unhinted')
CONTROL_DIR = os.environ.get('ARBORYX_HINT_DIR') or os.path.join(ROOT, 'sources', 'hinting')

TTFA = dict(hinting_range_min=6, hinting_range_max=96, hinting_limit=0, increase_x_height=14,
            windows_compatibility=True, default_script='latn', fallback_script='latn',
            no_info=True, TTFA_info=False)
NODIR_RANGES = [(0x2500, 0x25A0), (0x25CC, 0x25CD)]   # nodir/weak-point controls, not no-hinting
PPEMS = range(8, 37)
INTERPRETERS = (40, 35)
GAP_MIN = 0.75
CLOSED = 0.5
TEXT_PPEM = 24                   # up to here an accent needs a whole clear pixel row above its letter: grey
TEXT_CLOSED = 1.0                # rendering blurs a half-pixel gap shut (2026-12-15). Above, 0.5 as before (a
                                 # lift at every large size made ttfautohint's ä too long for FreeType v35).


def closed_at(ppem):
    return TEXT_CLOSED if ppem <= TEXT_PPEM else CLOSED
SOFT_DOTTED = set('ijɨʝɉįịḭ')


# ------------------------------------------------------------------ ttfautohint
def autohint(src, out, control='', reference=None, control_file=None):
    """control: control text (for trial runs); control_file: a file in sources/hinting/, passed by
    its bare name so the version string ttfautohint writes stays the same from build to build."""
    from ttfautohint import ttfautohint
    from ttfautohint.options import StemWidthMode
    extra = {'control_buffer': control.encode()} if control.strip() else {}
    if reference:
        extra['reference_file'] = reference
    tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
    cwd = os.getcwd()
    if control_file:
        os.chdir(os.path.dirname(control_file))
        extra = dict(extra, control_file=os.path.basename(control_file))
        extra.pop('control_buffer', None)
    try:
        ttfautohint(in_file=src, out_file=tmp,
                    gray_stem_width_mode=StemWidthMode.STRONG,
                    gdi_cleartype_stem_width_mode=StemWidthMode.STRONG,
                    dw_cleartype_stem_width_mode=StemWidthMode.STRONG, **TTFA, **extra)
    finally:
        os.chdir(cwd)
    shutil.move(tmp, out)


def is_hinted(path):
    font = TTFont(path)
    try:
        if 'ttfautohint' in (font['name'].getDebugName(5) or '').lower():
            return True
        # This project sets no_info=True, so the version string intentionally omits the
        # ttfautohint marker. Detect real TrueType glyph programs instead of trusting the name.
        glyf = font.get('glyf')
        if glyf is None:
            return False
        for name in font.getGlyphOrder():
            program = getattr(glyf[name], 'program', None)
            if program and program.getBytecode():
                return True
        return False
    finally:
        font.close()


def unhinted_copy(path):
    """Keep an actual unhinted source copy; fail if either input is already instructed."""
    os.makedirs(UNHINTED_DIR, exist_ok=True)
    keep = os.path.join(UNHINTED_DIR, os.path.basename(path))
    if not is_hinted(path):
        shutil.copyfile(path, keep)
    if not os.path.exists(keep):
        raise SystemExit(f'{path} is hinted and no unhinted copy exists: rebuild with buildx.py')
    if is_hinted(keep):
        raise SystemExit(f'{keep} contains TrueType glyph instructions; refusing to use it as an unhinted source')
    return keep


# ------------------------------------------------------------------ control files
def nodir_lines(font):
    cmap = font.getBestCmap()
    glyf = font['glyf']
    lines = []
    for a, b in NODIR_RANGES:
        for cp in range(a, b):
            n = cmap.get(cp)
            if n and glyf[n].numberOfContours > 0:
                lines.append(f'{n} n 0-{len(glyf[n].coordinates) - 1}')
    return sorted(set(lines))


def candidates(font):
    """(glyph, side, accent contour indices, starts, ends) for letters with marks above/below."""
    cmap = font.getBestCmap()
    glyf = font['glyf']
    out = []
    for cp, name in sorted(cmap.items()):
        nfd = ud.normalize('NFD', chr(cp))
        if len(nfd) < 2 or not ud.category(nfd[0]).startswith('L') or ord(nfd[0]) not in cmap:
            continue
        g = glyf[name]
        if g.isComposite() or g.numberOfContours < 2:
            continue
        base = glyf[cmap[ord(nfd[0])]]
        ccc = {ud.combining(c) for c in nfd[1:]}
        coords = g.getCoordinates(glyf)[0]
        ends = list(g.endPtsOfContours)
        starts = [0] + [e + 1 for e in ends[:-1]]
        ys = [[coords[i][1] for i in range(s, e + 1)] for s, e in zip(starts, ends)]
        if ccc & {230, 232, 234}:
            top = 560 if nfd[0] in SOFT_DOTTED else base.yMax
            acc = [k for k, y in enumerate(ys) if min(y) > top + 5]
            if acc and len(acc) < len(ys):
                out.append((name, 'top', acc, starts, ends))
        if ccc & {220, 202, 233}:
            acc = [k for k, y in enumerate(ys) if max(y) < base.yMin - 5]
            if acc and len(acc) < len(ys):
                out.append((name, 'bottom', acc, starts, ends))
    return out


def _set_interpreter(iv):
    import freetype
    import freetype.raw as raw
    v = ctypes.c_uint(iv)
    raw.FT_Property_Set(freetype.get_handle(), b'truetype', b'interpreter-version', ctypes.byref(v))


def _gap(face, name, side, acc, starts, ends, ppem, hinted):
    import freetype
    face.set_char_size(0, ppem * 64, 72, 72)
    fl = freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_NO_AUTOHINT
    if not hinted:
        fl |= freetype.FT_LOAD_NO_HINTING
    face.load_glyph(face.get_name_index(name.encode()), fl)
    pts = face.glyph.outline.points
    accset = set(acc)
    a, b = [], []
    for k, (s, e) in enumerate(zip(starts, ends)):
        (a if k in accset else b).extend(pts[i][1] / 64 for i in range(s, e + 1))
    g = (min(a) - max(b)) if side == 'top' else (min(b) - max(a))
    return g, (max(a) if side == 'top' else -min(a))


def measure(path, cands, room=False):
    import freetype
    t = TTFont(path)
    os2, upm = t['OS/2'], t['head'].unitsPerEm
    res = collections.defaultdict(dict)
    for iv in INTERPRETERS:
        _set_interpreter(iv)
        face = freetype.Face(path)
        for name, side, acc, starts, ends in cands:
            for p in PPEMS:
                u, _ = _gap(face, name, side, acc, starts, ends, p, False)
                h, ext = _gap(face, name, side, acc, starts, ends, p, True)
                limit = math.ceil((os2.usWinAscent if side == 'top' else os2.usWinDescent) * p / upm)
                if u >= GAP_MIN and h < closed_at(p) and not (room and math.ceil(ext - 1e-6) + 1 > limit):
                    res[(name, side)][p] = (round(u, 2), round(h, 2))
    return res


def _ranges(idx):
    idx = sorted(idx)
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i != p + 1:
            out.append(f'{s}-{p}' if p > s else str(s))
            s = i
        p = i
    out.append(f'{s}-{p}' if p > s else str(s))
    return ', '.join(out)


def odotmacron_control(font, hinted_path, excluded_sizes=()):
    """Keep the two marks of O-dot-macron apart where one pixel fits above them."""
    import freetype

    cmap = font.getBestCmap()
    name, base = cmap.get(0x0230), cmap.get(ord('O'))
    if not name or not base:
        return None
    glyf = font['glyf']
    glyph = glyf[name]
    if glyph.isComposite() or glyph.numberOfContours < 3:
        return None
    coords = glyph.getCoordinates(glyf)[0]
    ends = list(glyph.endPtsOfContours)
    starts = [0] + [e + 1 for e in ends[:-1]]
    ys = [[coords[i][1] for i in range(s, e + 1)] for s, e in zip(starts, ends)]
    marks = sorted((k for k, y in enumerate(ys) if min(y) > glyf[base].yMax + 5),
                   key=lambda k: min(ys[k]))
    if len(marks) != 2:
        return None
    lower, upper = marks
    upm = font['head'].unitsPerEm
    ascent = font['OS/2'].usWinAscent
    sizes = set()
    for iv in INTERPRETERS:
        _set_interpreter(iv)
        face = freetype.Face(hinted_path)
        index = face.get_name_index(name.encode())
        for ppem in PPEMS:
            if ppem in excluded_sizes:
                continue
            face.set_char_size(0, ppem * 64, 72, 72)
            gaps = []
            for unhinted in (True, False):
                flags = freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_NO_AUTOHINT
                if unhinted:
                    flags |= freetype.FT_LOAD_NO_HINTING
                face.load_glyph(index, flags)
                points = face.glyph.outline.points
                lo = [points[i][1] / 64 for i in range(starts[lower], ends[lower] + 1)]
                hi = [points[i][1] / 64 for i in range(starts[upper], ends[upper] + 1)]
                gaps.append((min(hi) - max(lo), max(hi)))
            limit = math.ceil(ascent * ppem / upm)
            # This two-mark stack can preserve a half-pixel source gap by moving only the upper bar.
            if (gaps[0][0] >= 0.5 and gaps[1][0] < closed_at(ppem) and
                    math.ceil(gaps[1][1] - 1e-6) + 1 <= limit):
                sizes.add(ppem)
    if not sizes:
        return None
    points = range(starts[upper], ends[upper] + 1)
    return f'{name} touch {_ranges(points)} yshift 1 @ ' + ', '.join(str(p) for p in sorted(sizes))


def control_path(path):
    return os.path.join(CONTROL_DIR, os.path.splitext(os.path.basename(path))[0] + '.ttfa.txt')


def make_controls(src, reference=None, edges=(), finish=None):
    """Write the control file for unhinted font `src`; returns its text. edges: control lines for edges that
    ttfautohint misses (companions/hintedges.py); the accent corrections are measured with them in place.
    finish: takes the accent lines and returns them merged with nudges of single edges (same module)."""
    font = TTFont(src)
    lines = ['# Generated by sources/hint.py; do not edit by hand.',
             '# nodir makes selected points weak; it does not disable all grid fitting: box/block symbols']
    lines += nodir_lines(font)
    if edges:
        lines.append('# Edges of small parts, pinned in companions/hintedges.json')
        lines += edges
    cands = candidates(font)
    tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
    autohint(src, tmp, '\n'.join(lines) + '\n', reference)
    closed = measure(tmp, cands, room=True)
    first = len(lines)
    lines.append('# Accents kept 1 px clear of the letter where hinting closed the gap')
    by = {(c[0], c[1]): c for c in cands}
    for (name, side), sizes in sorted(closed.items()):
        _, _, acc, starts, ends = by[(name, side)]
        pts = [i for k in acc for i in range(starts[k], ends[k] + 1)]
        lines.append(f'{name} touch {_ranges(pts)} yshift {1 if side == "top" else -1} @ '
                     + ', '.join(str(p) for p in sorted(sizes)))
    odot_name = font.getBestCmap().get(0x0230)
    intermark = odotmacron_control(font, tmp, closed.get((odot_name, 'top'), {}))
    if intermark:
        lines.append('# Keep the dot and macron of O-dot-macron separate')
        lines.append(intermark)
    if finish:
        lines[first:] = finish(lines[first:])
    ctrl = '\n'.join(lines) + '\n'
    autohint(src, tmp, ctrl, reference)
    still = measure(tmp, [c for c in cands if (c[0], c[1]) in closed])
    os.unlink(tmp)
    os.makedirs(CONTROL_DIR, exist_ok=True)
    with open(control_path(src), 'w', encoding='utf-8', newline='\n') as f:
        f.write(ctrl)
    n = sum(len(v) for v in closed.values())
    print(f'{os.path.basename(src)}: {len(cands)} accented letters; hinting closed {len(closed)} '
          f'at {n} sizes; after deltas still closed: {len(still)}')
    return ctrl


# ------------------------------------------------------------------ main
def guard_live(paths):
    """Refuse to write released fonts unless ARBORYX_ALLOW_LIVE=1 says it is meant."""
    live = os.path.normcase(os.path.abspath(LIVE_DIR))
    inside = [p for p in paths if os.path.normcase(os.path.dirname(os.path.abspath(p))) == live]
    if inside and os.environ.get('ARBORYX_ALLOW_LIVE') != '1':
        raise SystemExit('refusing to write fonts/ttf: this builder does not reproduce the released fonts '
                         '(set ARBORYX_ALLOW_LIVE=1 only to replace them on purpose)')


def hint_family(paths, controls_only=False):
    """Hint `paths` in place. Every style but Regular takes Regular's blue zones as reference, read
    from build/unhinted/ArboryxMono-Regular.ttf, so any subset of the family can be re-hinted."""
    if not controls_only:
        guard_live(paths)
    paths = sorted(paths, key=lambda p: not p.endswith('-Regular.ttf'))   # Regular first
    srcs = {p: unhinted_copy(p) for p in paths}
    regular = next((srcs[p] for p in paths if p.endswith('-Regular.ttf')), None)
    if regular is None:
        stem = os.path.basename(paths[0]).split('-')[0]     # same family's Regular (ArboryxMono, Arboryx)
        cand = os.path.join(UNHINTED_DIR, stem + '-Regular.ttf')
        regular = cand if os.path.exists(cand) else None
    for p in paths:
        ref = regular if regular and srcs[p] != regular else None
        make_controls(srcs[p], ref)
        if controls_only:
            continue
        tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
        autohint(srcs[p], tmp, reference=ref, control_file=control_path(srcs[p]))
        t = TTFont(tmp)
        t['head'].flags |= 1 << 3          # integer ppem, as the spec asks of hinted fonts
        from buildx import save_if_changed
        changed = save_if_changed(t, p)
        version = t['name'].getDebugName(5)
        t.close()
        os.unlink(tmp)
        print('hinted', os.path.basename(p), '-', version, '' if changed else '(unchanged)')


if __name__ == '__main__':
    args = sys.argv[1:]
    only = '--controls-only' in args
    files = [a for a in args if a.endswith('.ttf')]
    if not files and os.path.isdir(FONT_DIR):
        files = [os.path.join(FONT_DIR, f) for f in sorted(os.listdir(FONT_DIR)) if f.endswith('.ttf')]
    if not files:
        raise SystemExit(f'nothing to hint in {FONT_DIR}: build with buildx.py first')
    hint_family(files, controls_only=only)
