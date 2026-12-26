"""Greek lowercase drawn with one pen (owner, 2026-12-26: "Approve and build"): α β δ ζ θ ι ν ξ π ρ σ ς τ υ φ ψ ω, each as wide
as the traced letter it replaces. phonetic.py puts them in, with every letter that carries their outline (ά ἀ ᾳ ...)."""
import math
import kit
from kit import Shape, oval, rect, flipx, poly

def _edge(n):
    out=[]
    for (x0,y0,a0),(x3,y3,a1) in zip(n,n[1:]):
        d0=(math.cos(math.radians(a0)),math.sin(math.radians(a0))); d1=(math.cos(math.radians(a1)),math.sin(math.radians(a1)))
        L=math.hypot(x3-x0,y3-y0); det=d0[0]*d1[1]-d0[1]*d1[0]; h0=h1=L*.36
        if abs(det)>.05:
            t=((x3-x0)*d1[1]-(y3-y0)*d1[0])/det; u=((x3-x0)*d0[1]-(y3-y0)*d0[0])/det; u=-u
            if t>0 and u>0: h0,h1=min(t*.58,L*.9),min(u*.58,L*.9)
        out.append((x0+d0[0]*h0,y0+d0[1]*h0,x3-d1[0]*h1,y3-d1[1]*h1,x3,y3))
    return out
def pen(*nodes):
    """(x, y, direction in degrees, width): the outline of the stroke, its ends cut square, a point at each node only."""
    L=[];R=[]
    for x,y,a,w in nodes:
        nx,ny=-math.sin(math.radians(a))*w/2,math.cos(math.radians(a))*w/2
        L.append((x+nx,y+ny,a)); R.append((x-nx,y-ny,a+180))
    R.reverse()
    return [L[0][:2],*_edge(L),R[0][:2],*_edge(R)]
def balled(bx,by,r): return kit.ball(bx,by,r)
def from_ball(bx,by,r,t,deg):
    """First node of a stroke that leaves a ball along its rim, so rim and stroke are one curve."""
    a=math.radians(deg); return (bx+(r-t/2)*math.cos(a),by+(r-t/2)*math.sin(a),deg+90,t)

def tail(p,x,top,end):
    """Stem whose foot turns out to the right and stops in a slanted cut at x = end."""
    S=p.S; t=p.tt; xb=max(x+S*1.02,x+S*.5+(end-x-S*.5)*.56)
    return pen((x+S/2,top,270,S),(x+S/2,150,270,S),(xb,-12+t*.55,2,t*1.1),(end-t*.2,30+t*.3,32,t*.92))

def alpha(p,w):
    S=p.S*.94; xs=w-p.v(58,64,56,62)-S
    s=Shape(oval(0,-12,xs+S*.62,532,tx=xs*.53,bx=xs*.51)).cut(oval(p.O*.97,-12+p.tb,xs,532-p.tt,tx=xs*.62,bx=xs*.63,ly=270,ry=250))
    t=p.tt
    return s.add(pen((xs+S/2+10,520,267,S*.98),(xs+S/2,300,270,S),(xs+S/2,140,270,S),(xs+S*1.05,-12+t*.55,2,t*1.1),(w-t*.2,22+t*.3,32,t*.9)))
def omega(p,w):
    O=p.v(92,116,90,112); t=p.tb; m=w/2; h=p.v(74,98,72,96); xb=(O+m-h/2)/2+2
    a=pen((w*.09+h*.45,524,250,h),(O/2,225,270,O),(xb,-12+t/2,0,t),(m,170,90,h),(m,300,90,h))
    return Shape(a).add(flipx(a,m))
def psi(p,w):
    O=p.v(88,122,86,118); t=p.tb; m=w/2; h=p.v(76,106,74,102)
    a=pen((h*.5+w*.012,522,268.5,h),(O/2,262,270,O),(m-4,-12+t*.55,354,t*1.1),(m+4,-12+t*.55,6,t*1.1))
    return Shape(a).add(flipx(a,m)).add(rect(m-p.S*.47,-230,m+p.S*.47,750))
def theta(p,w):
    O=p.O*.98; b=p.v(56,64,52,60); s=Shape(oval(0,-12,w,762)).cut(oval(O,-12+p.tb,w-O,762-p.tt))
    return s.add(rect(O*.6,375-b/2,w-O*.6,375+b/2))
def iota(p,w): return Shape(tail(p,0,520,w))
def bar(p,w):
    """The bar of pi and tau: level to the right, its left end dropping in a short curve to an upright cut."""
    b=p.v(66,88,62,84)
    return [(w,520),(w,520-b),(w*.24,520-b),(w*.17,520-b,w*.12,520-b-6,w*.085,520-b-24),(0,520-b+14),(w*.04,520-14,w*.12,520,w*.21,520)]
def tau(p,w): return Shape(bar(p,w)).add(tail(p,w*.5-p.S*.5,480,w*.86))
def pi(p,w):
    S=p.S*.92; q=kit.P(p.style,mono=p.mono); q.S=S; q.O=p.O
    return Shape(bar(p,w)).add(rect(w*.15,0,w*.15+S,480)).add(tail(q,w*.81-S,480,w))
def nu(p,w):
    S=p.S*.96; O=p.v(78,112,76,108); v=w*.47
    left=poly((0,520),(S*1.04,520),(v+p.v(18,26,18,26),70),(v+8,0),(v-S*.42,0))
    right=[(w*.40,0),(v+p.v(34,46,34,46),0),(w*.80,150,w*.985,345,w,520),(w-O*.95,520),(w-O*1.02,390,w*.66,220,v+4,96)]
    return Shape(left).add(right)
def upsilon(p,w):
    t=p.tb; S=p.S*.94; h=p.v(74,102,72,98); xs=w*p.v(.17,.19,.17,.19)
    return Shape(pen((t*.30,440,62,t*.9),(xs-S*.16,536-t/2,0,t),(xs+S/2,372,270,S),(xs+S/2,200,270,S),(xs+S+(w-h-xs-S)*.46,-12+t/2,0,t),(w-h/2,290,88,h*1.04),(w-h/2-12,524,100,h*.9)))
def sigma(p,w):
    b=p.v(66,88,62,84); r=w*.87; O=p.O*.97
    s=Shape(oval(0,-12,r,520,tx=r*.60)).cut(oval(O,-12+p.tb,r-O,520-b,tx=r*.50,bx=r*.52,ly=265,ry=225))
    return s.add(poly((r*.58,520),(w,520),(w,520-b),(r*.5,520-b)))
def low(p,w,y,x):
    """The end shared by zeta, xi and final sigma: the bowl's foot runs right, turns under and stops in a cut."""
    d=p.v(68,92,66,88); return (w-d*.5,y,270,d),(x,y-122,222,p.tt*1.02)
def final(p,w):
    O=p.O; t=p.tt; r=p.ball*.92; bx,by=w-r-4,532-t*.25-r
    a=pen(from_ball(bx,by,r,t,68),(w*.52,532-t/2,180,t),(O/2,275,270,O),(w*.47,14,338,p.v(72,100,70,96)),*low(p,w*.98,-90,w*.66))
    return Shape(a).add(balled(bx,by,r))
def zeta(p,w):
    O=p.O; b=p.v(62,80,58,76); d=p.v(70,100,68,96)
    a=pen((w*.84,750-b*.5,228,d*.8),(O/2,200,270,O),(w*.52,8,342,p.v(70,98,68,94)),*low(p,w,-96,w*.70))
    return Shape(a).add(rect(w*.12,750-b,w*.95,750)).cut(rect(-50,750,w+80,900))
def xi(p,w):
    O=p.O; b=p.v(62,80,58,76); t=p.v(58,70,54,66)
    a=pen((w*.80,750-b*.6,205,t*.8),(w*.15+O*.42,575,270,O*.86),(w*.70,412,0,t))
    c=pen((w*.70,412,180,t),(O/2,195,270,O),(w*.53,8,342,p.v(70,98,68,94)),*low(p,w,-96,w*.71))
    return Shape(a).add(c).add(rect(w*.16,750-b,w*.92,750))
def phi(p,w):
    O=p.v(84,104,82,100); t=p.tt; m=w*.47; S=p.v(76,112,74,108); b=p.tb
    s=Shape(pen((w*.25,500,226,t*1.05),(O/2,235,270,O),(m,-12+b/2,0,b),(w-O/2,265,90,O),(m+S*.95,532-t/2,180,t),(m,395,270,S),(m,250,270,S)))
    return s.add(rect(m-S/2,-230,m+S/2,395))
def beta(p,w):
    S=p.S; O=p.O*.95; t=p.tt; up=w*.91
    s=Shape([(0,-230),(S,-230),(S,560),(0,560)])
    s.add(oval(0,330,up,762,tx=w*.47,bx=w*.47,ly=575,ry=580)); s.add(oval(w*.10,-12,w,455,tx=w*.45,bx=w*.52,ry=215))
    s.add(rect(0,20,S,575)); s.cut(oval(S,404,up-O*.92,762-t,ly=590,ry=590)); s.cut(oval(S,-12+p.tb,w-O,404-t,tx=S+(w-O-S)*.5,ly=190,ry=200))
    return s.cut(rect(-60,-240,0,800))
def delta(p,w):
    O=p.O*.97; r=w*.985; t=p.tt; br=p.ball*.92; bx,by=w-br-2,760-t*.25-br; u=O*.80
    s=Shape(oval(0,-12,r,500,tx=r*.50))
    s.add(pen(from_ball(bx,by,br,t,68),(w*.54,760-t/2,180,t),(w*.07+u/2,628,270,u),(w*.50,452,322,p.v(76,106,74,102)),(r-O/2,235,270,O)))
    s.cut(oval(O,-12+p.tb,r-O,452-t*.72,ly=235,ry=215,tx=r*.46,bx=r*.52))
    return s.add(balled(bx,by,br))
def rho(p,w):
    S=p.S; O=p.O*.97; s=Shape(oval(0,-12,w,532)); s.add(poly((0,-230),(S,-230),(S,200),(0,260)))
    return s.cut(oval(S,-12+p.tb,w-O,532-p.tt,ly=265,ry=255))
DRAW=dict(zip('αωψθιτπνυσςζξφβδρ',(alpha,omega,psi,theta,iota,tau,pi,nu,upsilon,sigma,final,zeta,xi,phi,beta,delta,rho)))

def draw(font, ch, style, mono):
    """The glyph of ch as wide as the one it replaces, its left side where that one had it."""
    p = kit.P(style, mono=mono)
    p.S, p.O = p.v(88, 134, 86, 132), p.v(94, 136, 94, 132)          # the Greek weights
    lean = kit.TAN if p.italic else 0
    q = font['glyf'][font.getBestCmap()[ord(ch)]].getCoordinates(font['glyf'])[0]
    xs = [x - (y - kit.SHEAR_Y) * lean for x, y in q]
    w = round(max(xs) - min(xs))
    s = DRAW[ch](p, w)
    b = s.p.bounds
    s = s.mapped(lambda x, y: (x - b[0]) * w / (b[2] - b[0]) + min(xs), lambda x, y: y)
    return kit.ttglyph(kit.finish(p, s, 0))
