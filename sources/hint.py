"""Hint Jaspera Mono with ttfautohint at its strongest settings.

    python hint.py                 # hint fonts/ttf/*.ttf (buildx.py runs this after building)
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

1. Box drawing, block elements and the dotted circle get no-direction segments: they are scaled,
   not grid-fitted, so lines still meet from cell to cell and ◌ keeps its ring.
2. Delta hints keep accents clear of their letters where hinting closed the gap (method from the
   sister project, Noto Serif Mono): for every precomposed letter, the hinted and unhinted
   gaps between body and accent are compared at 8-36 ppem in FreeType's v40 and v35
   interpreters, and the accent is moved 1 px away where hinting closed a gap of at least
   0.75 px, unless that would take it past usWinAscent/usWinDescent.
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
FONT_DIR = os.path.join(ROOT, 'fonts', 'ttf')
UNHINTED_DIR = os.path.join(ROOT, 'build', 'unhinted')
CONTROL_DIR = os.path.join(ROOT, 'sources', 'hinting')

TTFA = dict(hinting_range_min=6, hinting_range_max=96, hinting_limit=0, increase_x_height=14,
            windows_compatibility=True, default_script='latn', fallback_script='latn',
            no_info=True, TTFA_info=False)
NODIR_RANGES = [(0x2500, 0x25A0), (0x25CC, 0x25CD)]   # box drawing, blocks, dotted circle
PPEMS = range(8, 37)
INTERPRETERS = (40, 35)
GAP_MIN = 0.75
CLOSED = 0.5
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
    return 'ttfautohint' in (TTFont(path)['name'].getDebugName(5) or '')


def unhinted_copy(path):
    """build/unhinted/<name>: refreshed from fonts/ttf whenever that file is a fresh (unhinted) build."""
    os.makedirs(UNHINTED_DIR, exist_ok=True)
    keep = os.path.join(UNHINTED_DIR, os.path.basename(path))
    if not is_hinted(path):
        shutil.copyfile(path, keep)
    if not os.path.exists(keep):
        raise SystemExit(f'{path} is hinted and no unhinted copy exists: rebuild with buildx.py')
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
                if u >= GAP_MIN and h < CLOSED and not (room and math.ceil(ext - 1e-6) + 1 > limit):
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


def control_path(path):
    return os.path.join(CONTROL_DIR, os.path.splitext(os.path.basename(path))[0] + '.ttfa.txt')


def make_controls(src, reference=None):
    """Write the control file for unhinted font `src`; returns its text."""
    font = TTFont(src)
    lines = ['# Generated by sources/hint.py; do not edit by hand.',
             '# Scaled without grid-fitting: box drawing, block elements, dotted circle']
    lines += nodir_lines(font)
    cands = candidates(font)
    tmp = tempfile.NamedTemporaryFile(suffix='.ttf', delete=False).name
    autohint(src, tmp, '\n'.join(lines) + '\n', reference)
    closed = measure(tmp, cands, room=True)
    lines.append('# Accents kept 1 px clear of the letter where hinting closed the gap')
    by = {(c[0], c[1]): c for c in cands}
    for (name, side), sizes in sorted(closed.items()):
        _, _, acc, starts, ends = by[(name, side)]
        pts = [i for k in acc for i in range(starts[k], ends[k] + 1)]
        lines.append(f'{name} touch {_ranges(pts)} yshift {1 if side == "top" else -1} @ '
                     + ', '.join(str(p) for p in sorted(sizes)))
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
def hint_family(paths, controls_only=False):
    """Hint `paths` in place. Every style but Regular takes Regular's blue zones as reference, read
    from build/unhinted/JasperaMono-Regular.ttf, so any subset of the family can be re-hinted."""
    paths = sorted(paths, key=lambda p: not p.endswith('-Regular.ttf'))   # Regular first
    srcs = {p: unhinted_copy(p) for p in paths}
    regular = next((srcs[p] for p in paths if p.endswith('-Regular.ttf')), None)
    if regular is None:
        stem = os.path.basename(paths[0]).split('-')[0]     # same family's Regular (JasperaMono, Jaspera)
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
    files = [a for a in args if a.endswith('.ttf')] or \
        [os.path.join(FONT_DIR, f) for f in sorted(os.listdir(FONT_DIR)) if f.endswith('.ttf')]
    hint_family(files, controls_only=only)
