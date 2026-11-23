import sys
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
font = sys.argv[1]; out = sys.argv[2]; lo = int(sys.argv[3], 16); hi = int(sys.argv[4], 16)
size = int(sys.argv[5]) if len(sys.argv) > 5 else 46
cmap = TTFont(font).getBestCmap()
cps = [c for c in sorted(cmap) if lo <= c < hi and cmap[c] != 'space']
F = ImageFont.truetype(font, size)
S = ImageFont.truetype(font, 11)
cols = 32
cw, ch = int(size * 0.6) + 16, int(size * 1.55)
rows = (len(cps) + cols - 1) // cols
im = Image.new('RGB', (cols * cw + 20, rows * ch + 20), (252, 250, 246)); d = ImageDraw.Draw(im)
for i, cp in enumerate(cps):
    x = 10 + (i % cols) * cw; y = 10 + (i // cols) * ch
    d.rectangle([x, y, x + cw - 4, y + ch - 4], outline=(225, 220, 212))
    d.text((x + 6, y + 2), chr(cp), font=F, fill=(15, 15, 15))
im.save(out)
print(len(cps))
