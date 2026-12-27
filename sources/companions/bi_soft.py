"""s j y f of the Bold and the Italic, both families (owner, 2026-12-26: "Approve and build"): the Bold Italic set's round
hooks and its s with upright cuts, at these weights. `install` wraps the registries as bi_set.install does; .old is the
earlier drawing, which space.py and superiors.py keep using. The pinned outlines are in agreed.json."""
import bi_set
import kit
import lc
import ytail

SP={'B':dict(W=430,a=128,b=136,upper=338,lower=194,cut=90,foot=50,it=474,ib=44),'I':dict(W=372,a=82,b=86,upper=318,lower=228,cut=76,foot=38,it=486,ib=35)}
def s(p): return bi_set._s(**SP[p.style]),p.v(36,30,32,28),SP[p.style]['W'],p.v(36,30,30,26)
def j(p,dot=True):
    S,br,e,sx=p.S,p.ball,p.ext,p.bsx
    bx,by,low=-p.v(112,112,112,110)-br*.45-e,-236+br+p.v(10,14,10,13),S-p.v(0,182,154,176)-e*.55
    h=kit.Shape([(S,440),(S,-34),(S,-146,S-76-e*.15,-236,low,-236),*bi_set._sole(low,bx,by,br),*lc._hook_inner(p,kit.on(bx,by,br,25),(0,-80),(0,1)),(0,440)],kit.flag(p,0,S,532,reach=p.v(62,56,52,50)))
    if dot: h.add(lc._dot(p,S/2-p.v(2,2,0,0)))
    return h,p.v(122,132,122,134)+e,S,p.sb_st-p.v(2,2,2,2)
def y(p):
    """The y with the swept tail (ytail.py, 2026-12-26). p.gauge: with the earlier tail, which mono.py places the letter by."""
    if getattr(p,'gauge',False): return _y_hooked(p)
    W=p.v(440,490,426,464); hl,hr=lc._hw(p); flat=p.v(40,64,38,60); return _swept(p,W,hl,hr,flat),p.v(48,38,48,36),W,p.v(46,36,28,22)
def _swept(p,W,hl,hr,flat):
    mx=W*.53; yb=-128; slope=(W-(mx+flat/2))/530; ax=W-slope*(520-yb); inner=ax-hr-p.v(14,18,14,18); u=(W-hr-hl)/(W-flat); vx=mx-flat/2
    q=kit.Shape(kit.poly((0,520),(hl,520),(hl+vx*u,520-u*530),(W-slope*494-4,26),(vx,-10)),
                [(W-hr,520),(W,520),*ytail.segments(((W,520),(ax,yb)),((W-hr,520),(inner,yb)),p.style,p.mono)])
    lc._tops(p,q,lc._varms(W,hl,hr,flat,mx=mx)); return q
def _y_hooked(p):
    W=p.v(440,490,426,464); hl,hr=lc._hw(p); flat=p.v(40,64,38,60); mx=W*.53; yb=-128; slope=(W-(mx+flat/2))/530; ax=W-slope*(520-yb); inner=ax-hr-p.v(14,18,14,18); hook=getattr(p,'hook',0)
    q=kit.Shape(lc._vee(W,hl,hr,flat,mx=mx),kit.poly((W-hr,520),(W,520),(ax,yb),(inner,yb))); br=p.ball*.92
    bx,by=ax-p.v(0,204,180,196)-hook,-236+br+p.v(10,14,10,13); low=ax-p.v(0,142,126,136)-hook*.5
    q.add([(ax,yb),(ax-34,-200,ax-76,-236,low,-236),*bi_set._sole(low,bx,by,br),*lc._hook_inner(p,kit.on(bx,by,br,25),(inner,yb),(slope,1))])
    lc._tops(p,q,lc._varms(W,hl,hr,flat,mx=mx)); return q,p.v(48,38,48,36),W,p.v(46,36,28,22)
def f(p):
    hr,by,shape=p.v(281,340,276,328)+p.ext*.7,p.v(668,674,668,674),lc.Shape
    def arched(*c):
        c=list(c); h=list(c[1]); assert h[2][5]==762; h[2:4]=[(0,690,hr*.21,762,hr*.60,762),(hr*.80,762,hr,742,hr,by)]; c[1]=h; return shape(*c)
    lc.Shape=arched
    try: return lc.f(p)
    finally: lc.Shape=shape


def dotless(p):
    return j(p, dot=False)


def c(p):
    """The upright Bold's c, its turns halfway between the o's and those of b and d (bi_set._c)."""
    return bi_set._c(464, (.355, 386, 134), p.O - 2, p.ball, 406, 6, 532 - p.tt, -12 + p.tb, (104, 128, 82), .36, 1.35), p.sb_rd, 464, 18


NEW = {'s': s, 'j': j, 'ȷ': dotless, 'y': y, 'f': f, 'c': c}
STYLES = {'c': 'B'}                     # the Italic's c stays


def install(*registries):
    for table in registries:
        for ch, new in NEW.items():
            if ch in table and not hasattr(table[ch], 'soft'):
                now = table[ch]

                def draw(p, now=now, new=new, styles=STYLES.get(ch, ('B', 'I'))):
                    return new(p) if p.style in styles else now(p)
                draw.old, draw.soft = getattr(now, 'old', now), True
                table[ch] = draw
