import sys
from PIL import Image, ImageDraw, ImageFont
def sheet(font, out, size=58):
    caps = "BCDEFKLPRQJA"
    figs = "4579"
    lows = "bdpqlajfknhecrtu"
    F = ImageFont.truetype(font, size)
    cw = size * 0.6
    lines = ["".join(f"H{c}H " for c in caps[:6]), "".join(f"H{c}H " for c in caps[6:]),
             "".join(f"H{c}H " for c in figs) + " HOH H0H",
             "".join(f"n{c}n " for c in lows[:8]), "".join(f"n{c}n " for c in lows[8:]),
             "PQR PQRS BPRD EFL bdpq rnm clad"]
    W = int(cw * max(len(l) for l in lines) + 40); H = int(len(lines) * size * 1.35 + 30)
    im = Image.new('RGB', (W, H), (250, 247, 240)); d = ImageDraw.Draw(im)
    y = 15
    for ln in lines:
        d.text((20, y), ln, font=F, fill=(20, 20, 20)); y += int(size * 1.35)
    im.save(out)
sheet(sys.argv[1], sys.argv[2])
