"""Preview arbitrary codepoints (precomposed via xcore/registries)."""
import sys, os, time, unicodedata
import glyphs as G, preview
import xcore as X
import importlib
for mod in ['xlatin', 'xgreek', 'xmath', 'xbox', 'xextra', 'xafrican']:
    if os.path.exists(mod + '.py'):
        importlib.import_module(mod)
import xcompose
text = sys.argv[1]; bold = sys.argv[2] == 'b'; out = sys.argv[3]; cols = int(sys.argv[4]) if len(sys.argv) > 4 else 16
p = G.P(bold); t = time.time()
fs = []
for ch in text:
    fs.append(xcompose.get(ord(ch), p))
guides = [(0, (255, 150, 150)), (p.xh, (150, 200, 255)), (p.cap, (150, 255, 150)), (p.asc, (200, 200, 200)), (p.desc, (200, 200, 200))]
preview.render_fields(fs, out, scale=float(os.environ.get('SC', '0.2')), guides=guides, cols=cols)
print('ok', round(time.time() - t, 1))
