"""Terminal proof: every style hinted (FreeType v40, grayscale) at terminal sizes, in code and in the
confusable groups from docs/terminal-design-research.md, dark-on-light and light-on-dark.

    python termproof.py OUT.png [SIZES]          e.g. python termproof.py /tmp/t.png 11,13,16

Lines are stacked at the font's own line height, as a terminal does, and the sheet is enlarged 2x
(nearest neighbour) so single pixels stay visible.
"""
import os
import sys

import numpy as np
import freetype
from PIL import Image

import hintqa as Q

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLES = ['Regular', 'Bold', 'Italic', 'BoldItalic']
LINES = [
    'abcdefghijklmnopqrstuvwxyz ABCDEFGHIJKLMNOPQRSTUVWXYZ',
    '0123456789 !"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~',
    'il1I| oO0Q 5S 8B 2Z rn m cl d hkb tilfr eoc aszx vw gq9 uv',
    'def run(argv): return [x for x in argv if x != "--"]  # ok',
    '$ grep -rn "error" ./src | wc -l && echo $((n + 1))',
]


def sheet(sizes):
    Q.interpreter(40)
    blocks = []
    for px in sizes:
        for st in STYLES:
            face = freetype.Face(os.path.join(ROOT, 'fonts', 'ttf', f'ArboryxMono-{st}.ttf'))
            rows = [Q.render_line(face, t, px, True, pad=0) for t in LINES]
            w = max(r.shape[1] for r in rows)
            blocks.append(np.vstack([np.pad(r, ((0, 0), (0, w - r.shape[1])), constant_values=255) for r in rows]))
        blocks.append(np.full((6, 10), 255, np.uint8))
    W = max(b.shape[1] for b in blocks)
    light = np.vstack([np.pad(b, ((0, 2), (0, W - b.shape[1])), constant_values=255) for b in blocks])
    dark = 255 - light                       # light-on-dark: inverted coverage
    sep = np.full((light.shape[0], 12), 128, np.uint8)
    out = np.hstack([light, sep, dark])
    im = Image.fromarray(out)
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


if __name__ == '__main__':
    sizes = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else [11, 13, 16]
    sheet(sizes).save(sys.argv[1])
    print('saved', sys.argv[1])
