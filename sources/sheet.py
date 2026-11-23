"""Design-review sheet: glyphs large in their cells, with metric guides, from one or more TTFs.

    python sheet.py OUT.png "TEXT" FONT [FONT...]      (env SIZE=160, COLS=12)

Each glyph is drawn in a box the width of its 600-unit cell, with baseline, x-height, cap
height, ascender and descender lines, so proportion, weight and placement can be compared.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

out, text, fonts = sys.argv[1], sys.argv[2], sys.argv[3:]
size = int(os.environ.get('SIZE', 160))
cols = int(os.environ.get('COLS', 12))
upm = 1000
s = size / upm
cw = int(600 * s)
asc, desc = 960, 280
chh = int((asc + desc) * s) + 8
rows_per_font = (len(text) + cols - 1) // cols
W = cols * (cw + 6) + 20
H = len(fonts) * rows_per_font * (chh + 6) + 20
im = Image.new('RGB', (W, H), (252, 251, 248))
d = ImageDraw.Draw(im)
y = 10
for fp in fonts:
    F = ImageFont.truetype(fp, size)
    for i, ch in enumerate(text):
        r, c = divmod(i, cols)
        x0 = 10 + c * (cw + 6)
        y0 = y + r * (chh + 6)
        base = y0 + int(asc * s)
        d.rectangle([x0, y0, x0 + cw, y0 + chh - 8], outline=(222, 218, 210))
        for v, col in ((0, (230, 120, 120)), (520, (150, 190, 240)), (700, (140, 210, 140)),
                       (750, (215, 215, 215)), (-230, (215, 215, 215))):
            yy = base - int(v * s)
            d.line([x0, yy, x0 + cw, yy], fill=col)
        d.line([x0 + cw // 2, y0, x0 + cw // 2, y0 + chh - 8], fill=(245, 215, 215))
        d.text((x0, base), ch, font=F, fill=(10, 10, 10), anchor='ls')
    y += rows_per_font * (chh + 6)
im.save(out)
print(im.size)
