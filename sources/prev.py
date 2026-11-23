import sys, time
import glyphs as G, preview
from glyphs import P
chars = sys.argv[1]; bold = len(sys.argv)>2 and sys.argv[2]=='b'
p = P(bold); t=time.time()
fs = [G.draw(c, p) for c in chars]
guides=[(0,(255,150,150)),(p.xh,(150,200,255)),(p.cap,(150,255,150)),(p.asc,(200,200,200)),(p.desc,(200,200,200))]
preview.render_fields(fs, sys.argv[3] if len(sys.argv)>3 else '/tmp/prev.png', scale=float(__import__('os').environ.get('SC','0.25')), guides=guides, cols=int(sys.argv[4]) if len(sys.argv)>4 else 12)
print('ok', time.time()-t)
