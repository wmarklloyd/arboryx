"""README specimen (specimens/arboryx.png): all eight released faces, shaped with HarfBuzz and rendered with FreeType.
Run from the repository root: python sources/readme_specimen.py (needs freetype-py and uharfbuzz)."""
import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image

W = 1600


def line(path, text, px, features=None):
    face = freetype.Face(path)
    face.set_pixel_sizes(0, px)
    font = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    H = int(px * 1.5)
    c = np.zeros((H, W))
    x = 48.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gx = x + pos.x_offset * px / font.face.upem
        face.set_transform(freetype.Matrix(0x10000, 0, 0, 0x10000), freetype.Vector(int((gx % 1) * 64), 0))
        face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        g, b = face.glyph, face.glyph.bitmap
        if b.rows:
            a = np.array(b.buffer, float).reshape(b.rows, b.pitch)[:, :b.width] / 255
            x0, y0 = int(gx // 1) + g.bitmap_left, int(px * 1.08) - g.bitmap_top - int(pos.y_offset * px / font.face.upem)
            ys, ye = max(0, y0), min(H, y0 + b.rows)
            xs, xe = max(0, x0), min(W, x0 + b.width)
            c[ys:ye, xs:xe] = np.maximum(c[ys:ye, xs:xe], a[ys - y0:ye - y0, xs - x0:xe - x0])
        x += pos.x_advance * px / font.face.upem
    assert x < W - 30, (text, x)
    return Image.fromarray((255 - 235 * c).astype(np.uint8))


R = 'fonts/ttf/Arboryx-%s.ttf'
M = 'fonts/ttf/ArboryxMono-%s.ttf'
STYLES = ('Regular', 'Italic', 'Bold', 'BoldItalic')
rows = [(R % 'Regular', 'Arboryx', 120), (R % 'Italic', 'A serifed family for reading, coding and terminals', 54), None]
for s in STYLES:
    rows.append((R % s, 'The quick brown fox jumps over the lazy dog. 0123456789', 46))
rows += [(R % 'Regular', 'Typography is the art of arranging type to make language legible,', 36),
         (R % 'Italic', 'readable and appealing: façade, naïve, Zoë, Łódź, Straße.', 36), None,
         (M % 'Regular', 'Arboryx Mono', 80)]
for s in STYLES:
    rows.append((M % s, 'if (a[i] != b && n <= 10) { return f(x_1); } // il1I| O0', 38))
parts = [Image.new('L', (W, 40), 255)]
for r in rows:
    parts.append(Image.new('L', (W, 40), 255) if r is None else line(*r))
parts.append(Image.new('L', (W, 40), 255))
sheet = Image.new('L', (W, sum(p.height for p in parts)), 255)
y = 0
for p in parts:
    sheet.paste(p, (0, y))
    y += p.height
sheet.save('specimens/arboryx.png', optimize=True)
print(sheet.size)
