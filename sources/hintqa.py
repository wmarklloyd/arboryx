"""Hinting QA through FreeType (freetype-py). Run from sources/.

    python hintqa.py pedantic [FONT...]     every glyph at 7-72 ppem, v35/v40 gray and mono, in
                                            FreeType's pedantic mode: prints bytecode errors (none
                                            expected)
    python hintqa.py align                  hinted x-height / cap height / ascender / baseline in px,
                                            Regular vs Bold, 6-48 ppem: prints sizes that differ
    python hintqa.py proof OUT.png [TEXT]   terminal-style text at 9-18 px, hinted (v40 gray) and
                                            unhinted, Regular and Bold
"""
import ctypes
import os
import sys

import numpy as np
import freetype
import freetype.raw as raw
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = [os.path.join(ROOT, 'fonts', 'ttf', f'ArboryxMono-{s}.ttf') for s in ('Regular', 'Bold')]
UNHINTED = [os.path.join(ROOT, 'build', 'unhinted', os.path.basename(f)) for f in FONTS]


def interpreter(iv):
    v = ctypes.c_uint(iv)
    raw.FT_Property_Set(freetype.get_handle(), b'truetype', b'interpreter-version', ctypes.byref(v))


def pedantic(paths):
    total = 0
    for path in paths:
        n = len(TTFont(path).getGlyphOrder())
        errs = {}
        for iv in (35, 40):
            interpreter(iv)
            face = freetype.Face(path)
            for mono in (False, True):
                fl = freetype.FT_LOAD_NO_AUTOHINT | freetype.FT_LOAD_NO_BITMAP | freetype.FT_LOAD_PEDANTIC
                if mono:
                    fl |= freetype.FT_LOAD_TARGET_MONO
                for ppem in range(7, 73):
                    face.set_char_size(0, ppem * 64, 72, 72)
                    for gid in range(n):
                        try:
                            face.load_glyph(gid, fl)
                        except freetype.FT_Exception as e:
                            errs.setdefault(face.get_glyph_name(gid).decode(), set()).add(
                                (iv, 'mono' if mono else 'gray', ppem, getattr(e, 'errcode', -1)))
        total += len(errs)
        print(f'{os.path.basename(path)}: {n} glyphs x 66 sizes x 4 modes; glyphs with errors: {len(errs)}')
        for g, e in sorted(errs.items())[:30]:
            print('   ', g, sorted(e)[:4], '...' if len(e) > 4 else '')
    return total


def _top_bottom(face, ch):
    """Rendered (v40 gray) top and bottom pixel rows with at least 25% ink, relative to the baseline."""
    face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT)
    g = face.glyph
    bm = g.bitmap
    a = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
    rows = np.where((a >= 64).any(1))[0]
    return g.bitmap_top - rows[0], g.bitmap_top - rows[-1] - 1


def align():
    interpreter(40)
    faces = [freetype.Face(f) for f in FONTS]
    probes = {'x-height': 'x', 'cap': 'H', 'ascender': 'l', 'figure': '8'}
    bad = 0
    for ppem in range(6, 49):
        row = {}
        for face in faces:
            face.set_char_size(0, ppem * 64, 72, 72)
        for k, ch in probes.items():
            if k == 'ascender':      # slanted head serifs: compare the first inked row
                vals = []
                for face in faces:
                    face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT)
                    vals.append(face.glyph.bitmap_top)
            else:
                vals = [_top_bottom(face, ch)[0] for face in faces]
            if vals[0] != vals[1]:
                row[k] = vals
        base = [_top_bottom(face, 'H')[1] for face in faces]
        if any(b != 0 for b in base):
            row['baseline'] = base
        if row:
            bad += 1
            print(f'{ppem:2d} ppem:', row)
    print('sizes with a Regular/Bold mismatch:', bad)
    return bad


def render_line(face, text, px, hinted, pad=2):
    face.set_pixel_sizes(0, px)
    fl = freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_AUTOHINT
    if not hinted:
        fl |= freetype.FT_LOAD_NO_HINTING
    asc = int(round(face.size.ascender / 64))
    h = int(round(face.size.height / 64)) + pad
    adv = None
    img = np.full((h, 8 + px * len(text)), 255, np.uint8)
    x = 4
    for ch in text:
        face.load_char(ch, fl)
        g = face.glyph
        bm = g.bitmap
        if bm.width:
            a = np.array(bm.buffer, np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
            y0 = asc - g.bitmap_top
            x0 = x + g.bitmap_left
            ys, xs = max(0, -y0), max(0, -x0)
            a = a[ys:, xs:]
            y0, x0 = max(0, y0), max(0, x0)
            hh, ww = min(a.shape[0], h - y0), min(a.shape[1], img.shape[1] - x0)
            if hh > 0 and ww > 0:
                img[y0:y0 + hh, x0:x0 + ww] = np.minimum(img[y0:y0 + hh, x0:x0 + ww], 255 - a[:hh, :ww])
        x += int(round(g.advance.x / 64)) if hinted else g.advance.x / 64
        x = int(round(x))
    return img[:, :x + 4]


def proof(out, text):
    from PIL import Image
    interpreter(40)
    rows = []
    for px in (9, 10, 11, 12, 13, 14, 16, 18):
        for fonts in (FONTS,):
            for path in fonts:
                face = freetype.Face(path)
                rows.append((render_line(face, text, px, True), render_line(freetype.Face(path), text, px, False)))
    w = max(a.shape[1] + b.shape[1] for a, b in rows) + 30
    hgt = sum(max(a.shape[0], b.shape[0]) + 3 for a, b in rows)
    sheet = np.full((hgt, w), 255, np.uint8)
    y = 0
    for a, b in rows:
        sheet[y:y + a.shape[0], :a.shape[1]] = a
        sheet[y:y + b.shape[0], a.shape[1] + 30:a.shape[1] + 30 + b.shape[1]] = b
        y += max(a.shape[0], b.shape[0]) + 3
    im = Image.fromarray(sheet)
    im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    im.save(out)
    print('saved', out, '(left: hinted, right: unhinted; Regular then Bold per size)')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'pedantic':
        sys.exit(1 if pedantic(sys.argv[2:] or FONTS) else 0)
    elif cmd == 'align':
        sys.exit(1 if align() else 0)
    elif cmd == 'proof':
        proof(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else
              'if (x0 != 1l) { return O[i]; }  // Ðåß ŞŢ ñ Hamburgefonstiv 0123456789')
