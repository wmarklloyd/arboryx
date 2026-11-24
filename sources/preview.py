"""Quick raster proofs straight from the distance fields (no font build)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
import engine as E


def render_fields(fields, path, scale=0.25, cols=12, labels=None, guides=None):
    # crop window: x -60..660, y -300..960
    import os
    xa, xb = int(os.environ.get('XA', -40)), int(os.environ.get('XB', 640))
    ya, yb = int(os.environ.get('YA', -280)), int(os.environ.get('YB', 940))
    c0, c1 = int((xa - E.X0) / E.STEP), int((xb - E.X0) / E.STEP)
    r0, r1 = int((ya - E.Y0) / E.STEP), int((yb - E.Y0) / E.STEP)
    tiles = []
    for f in fields:
        sub = f[r0:r1, c0:c1]
        a = np.clip(0.5 - sub / 1.0, 0, 1)  # 1-unit AA
        img = Image.fromarray((255 * (1 - a)).astype(np.uint8)[::-1], 'L')
        w, h = img.size
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS).convert('RGB')
        d = ImageDraw.Draw(img)
        for y, col in (guides or []):
            yy = int((yb - y) * scale)
            d.line([(0, yy), (img.width, yy)], fill=col)
        x0 = int((0 - xa) * scale)
        x1 = int((600 - xa) * scale)
        d.line([(x0, 0), (x0, img.height)], fill=(220, 220, 255))
        d.line([(x1, 0), (x1, img.height)], fill=(220, 220, 255))
        xc = int((300 - xa) * scale)
        d.line([(xc, 0), (xc, img.height)], fill=(255, 205, 205))
        tiles.append(img)
    tw, th = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (tw * min(cols, len(tiles)), th * rows), 'white')
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * tw, (i // cols) * th))
    sheet.save(path)
