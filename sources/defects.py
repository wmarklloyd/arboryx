"""Find small outline defects in built fonts: notches, slits, spurs, pinholes, steps.

    python defects.py FONT.ttf [OUT.png] [N]

Each glyph is rendered large (1 px = 2 font units). A disc closing of the ink marks white features
narrower than the disc (notches, slits, pinholes); a disc opening marks ink narrower than the disc
(spurs, prongs). Legitimate sharp features (acute crotches of v w k x y, vertex points, serif tips)
also show up, so every finding is a *small, compact* blob and glyphs are ranked by the size of their
largest blob. OUT.png shows the N worst glyphs with the findings in red (white features) and blue
(ink spurs), to be judged by eye.
"""
import sys
import numpy as np
import freetype
from PIL import Image, ImageDraw
from scipy.ndimage import binary_closing, binary_opening, label

UNITS_PER_PX = 2
MODE = 'white'             # 'white': notches, slits, pinholes; 'spur': ink spurs
R = 3                      # disc radius in px (6 units): smaller than any stroke, serif or counter


def disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return xx * xx + yy * yy <= r * r


def render(face, gid):
    face.load_glyph(gid, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP)
    face.glyph.render(freetype.FT_RENDER_MODE_NORMAL)
    bm = face.glyph.bitmap
    if bm.width == 0 or bm.rows == 0:
        return None
    a = np.array(bm.buffer, dtype=np.uint8).reshape(bm.rows, bm.pitch)[:, :bm.width]
    return a >= 128


def blobs(mask):
    lab, n = label(mask)
    if n == 0:
        return []
    sizes = np.bincount(lab.ravel())[1:]
    out = []
    for k, s in enumerate(sizes, 1):
        if s < 3:
            continue
        ys, xs = np.nonzero(lab == k)
        h, w = np.ptp(ys) + 1, np.ptp(xs) + 1
        # compact (not a long sliver along an edge, which is just anti-aliasing of a curve)
        if max(h, w) <= 6 * R and s >= 0.25 * h * w:
            out.append(s)
    return out


def scan(path):
    face = freetype.Face(path)
    upm = face.units_per_EM
    face.set_pixel_sizes(0, upm // UNITS_PER_PX)
    cmap = {gid: cp for cp, gid in face.get_chars()}
    res = []
    D = disc(R)
    for gid in range(face.num_glyphs):
        ink = render(face, gid)
        if ink is None:
            continue
        pad = 2 * R + 2
        big = np.pad(ink, pad)
        # close each connected piece on its own: the gap between a letter and its accent or dot is
        # not a defect
        lab, n = label(big)
        white = np.zeros_like(big)
        for k in range(1, n + 1):
            part = lab == k
            ys, xs = np.nonzero(part)
            y0, y1 = max(ys.min() - pad, 0), ys.max() + pad + 1
            x0, x1 = max(xs.min() - pad, 0), xs.max() + pad + 1
            sub = part[y0:y1, x0:x1]
            white[y0:y1, x0:x1] |= binary_closing(sub, D) & ~sub
        white &= ~big
        spur = big & ~binary_opening(big, D)
        wb, sb = blobs(white), blobs(spur)
        score = max(wb + [0]) if MODE == 'white' else max(sb + [0])
        if score:
            res.append((score, gid, cmap.get(gid), big, white, spur))
    res.sort(key=lambda r: -r[0])
    return face, res


def sheet(face, res, out, n):
    tiles = []
    for score, gid, cp, big, white, spur in res[:n]:
        h, w = big.shape
        im = np.full((h, w, 3), 255, np.uint8)
        im[big] = (0, 0, 0)
        im[white] = (230, 30, 30)
        im[spur] = (40, 90, 255)
        t = Image.fromarray(im[::1]).resize((max(1, w // 2), max(1, h // 2)))
        name = face.get_glyph_name(gid).decode()
        tiles.append((t, f"{name} {score}"))
    cols, cw, ch = 10, 300, 330
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (cols * cw, rows * ch), 'white')
    d = ImageDraw.Draw(S)
    for i, (t, lbl) in enumerate(tiles):
        x, y = (i % cols) * cw, (i // cols) * ch
        t.thumbnail((cw - 10, ch - 30))
        S.paste(t, (x + 5, y + 22))
        d.text((x + 5, y + 4), lbl, fill=(0, 0, 0))
    S.save(out)


if __name__ == '__main__':
    import os
    MODE = os.environ.get('MODE', 'white')
    path = sys.argv[1]
    face, res = scan(path)
    print(f"{path}: {len(res)} glyphs with compact findings")
    for score, gid, cp, *_ in res[:80]:
        print(f"  {score:5d}  {face.get_glyph_name(gid).decode():24s} {chr(cp) if cp else ''}")
    if len(sys.argv) > 2:
        sheet(face, res, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 60)


def zoom_sheet(res, out, n, box=40, scale=4):
    """Crops around each glyph's largest finding, enlarged (ink black, finding red/blue)."""
    cols = 8
    cw = 2 * box * scale
    rows = (min(n, len(res)) + cols - 1) // cols
    S = Image.new('RGB', (cols * cw, rows * (cw + 18)), 'white')
    d = ImageDraw.Draw(S)
    for i, (score, gid, cp, big, white, spur) in enumerate(res[:n]):
        m = white if MODE == 'white' else spur
        lab, k = label(m)
        sizes = np.bincount(lab.ravel())[1:]
        ys, xs = np.nonzero(lab == (int(np.argmax(sizes)) + 1))
        cy, cx = int(ys.mean()), int(xs.mean())
        y0, x0 = max(cy - box, 0), max(cx - box, 0)
        sl = (slice(y0, y0 + 2 * box), slice(x0, x0 + 2 * box))
        im = np.full(big[sl].shape + (3,), 255, np.uint8)
        im[big[sl]] = (0, 0, 0)
        im[white[sl]] = (230, 30, 30)
        im[spur[sl]] = (40, 90, 255)
        t = Image.fromarray(im).resize((im.shape[1] * scale, im.shape[0] * scale), Image.NEAREST)
        x, y = (i % cols) * cw, (i // cols) * (cw + 18)
        S.paste(t, (x, y + 18))
        d.rectangle([x, y + 18, x + cw - 1, y + 18 + cw - 1], outline=(200, 200, 200))
        d.text((x + 4, y + 3), f"{chr(cp) if cp else ''} U+{cp or 0:04X} {score}", fill=(0, 0, 0))
    S.save(out)
