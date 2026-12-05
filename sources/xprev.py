"""Preview arbitrary codepoints (precomposed via xcore/registries).

    python xprev.py TEXT STYLE OUT.png [COLS]      STYLE: r, b, i (italic), bi (bold italic)
    UP=1 shows italics upright (before the slant), for drawing the cursive forms.
"""
import sys, os, time, unicodedata
import glyphs as G, preview
import xcore as X
import importlib
for mod in ['xlatin', 'xgreek', 'xmath', 'xbox', 'xextra', 'xafrican', 'xitalic', 'xprop', 'xpolytonic']:
    if os.path.exists(mod + '.py'):
        importlib.import_module(mod)
import xcompose
import xitalic
text = sys.argv[1]; style = sys.argv[2]; out = sys.argv[3]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 16
p = G.P('b' in style, 'i' in style, 'p' in style); t = time.time()   # style may add p: proportional (pr, pb, pi, pbi)
import xprop
fs = []
for ch in text:
    if p.prop and not os.environ.get('UP'):
        g, _, dx, _ = xprop.final(ord(ch), p)
        fs.append(X.shift(g, dx, 0))
    elif p.italic and not os.environ.get('UP'):
        fs.append(xitalic.final(ord(ch), p)[0])
    else:
        fs.append(xcompose.get(ord(ch), p))
    if not p.prop and not os.environ.get('UP') and os.environ.get('NARROW', '1') != '0':
        # the mono font's 573 cell (xnarrow.py): recentre / narrow, as the build does
        import xnarrow
        g, (a, dc, tx) = xnarrow.apply(ord(ch), p, fs[-1])
        fs[-1] = X.shift(g, tx, 0) if tx else g
guides = [(0, (255, 150, 150)), (p.xh, (150, 200, 255)), (p.cap, (150, 255, 150)), (p.asc, (200, 200, 200)), (p.desc, (200, 200, 200))]
preview.render_fields(fs, out, scale=float(os.environ.get('SC', '0.2')), guides=guides, cols=cols)
print('ok', round(time.time() - t, 1))
