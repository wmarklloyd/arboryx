"""Hooks, tails, ogoneks and cedillas drawn on the face's own letters (owner, 2026-12-26), in place of the traced ones:
ɽ Ɽ ʈ ɖ Ƒ ɡ ǥ ɠ ɑ ƈ Ƈ Ɠ ƴ Ƴ ⱳ Ⱳ Ɲ ɲ Ŋ Ʈ λ. `apply` runs before the small capitals are made (they follow), `late` after fit.py: the
iota below Greek letters and the arch of the Regular's fi. face: 'Arboryx-Bold', 'ArboryxMono-Italic' ..."""
import unicodedata as ud
import pathops,kin,kit,marks
from fontTools.pens.cu2quPen import Cu2QuPen
from kin import _op,_rect,_moved,Runs,INF
FLIP=(1,0,0,-1,0,0); BOT=-236
def draw(pts,sx=1,dx=0,dy=0):
    p=pathops.Path(); pen=Cu2QuPen(p.getPen(),max_err=.5); m=lambda q:(sx*q[0]+dx,q[1]+dy)
    for op,*q in pts:
        q=[m(a) for a in q]; {'M':pen.moveTo,'L':pen.lineTo,'C':pen.curveTo}[op](*q)
    pen.closePath(); return pathops.simplify(p,clockwise=False)
def quad(path):
    q=pathops.Path(); path.draw(Cu2QuPen(q.getPen(),max_err=.5)); return q
def foot_hook(body,i,side,W,k,cut,y=190):
    """the J's hook hung from stroke i of a letter; cut = the part taken away first (the old foot)"""
    c=kin._curl(Runs(_moved(body,FLIP)),dict(y=(-300,-200),i=i,side=side,top=-BOT,k=k),W,False)
    c=_op(pathops.simplify(_moved(c,FLIP)),_rect(-INF,-INF,INF,y),'INTERSECTION')
    return _op(_op(body,cut,'DIFFERENCE'),c,'UNION')
def up_hook(body,W,ball,rise,reach):
    """the thin top of a round letter carried on to the right and up into a ball"""
    r=Runs(body); tx=r.top_mid; top=body.bounds[3]
    col=_op(body,_rect(tx-1,top-200,tx+1,top+9),'INTERSECTION'); w=top-col.bounds[1]    # thickness of the top
    bx,by=tx+reach,top+rise; q=.552*ball
    p=[('M',(tx-2,top-w)),('L',(tx,top-w)),('C',(tx+.62*(reach+ball),top-w),(bx+ball,by-.62*(rise+w)),(bx+ball,by)),
       ('C',(bx+ball,by+q),(bx+q,by+ball),(bx,by+ball)),('C',(bx-q,by+ball),(bx-ball,by+q),(bx-ball,by)),
       ('C',(bx-ball,by-.75*q),(bx-.62*ball,by-.78*ball),(bx-.42*ball,by-ball)),
       ('C',(bx-.1*ball,by-1.25*ball),(tx+.42*reach,top),(tx,top)),('L',(tx-2,top))]
    return _op(_op(body,_rect(tx,top-w-(230 if top<600 else 270),INF,INF),'DIFFERENCE'),draw(p),'UNION')
def squeezed(path,k,e):
    """narrowed by k about its middle; every edge then moved out by its own facing, so upright strokes keep their
    weight without the steps that a union of shifted copies leaves"""
    c=(path.bounds[0]+path.bounds[2])/2; out=pathops.Path(); pen=out.getPen()
    for con in path.contours:
        segs=list(con.segments); pts=[]
        for op,a in segs: pts+=[p for p in a if p is not None]
        n=len(pts); area=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)); sg=1 if con.clockwise is False else -1
        def nx(a,b):
            dx,dy=b[0]-a[0],b[1]-a[1]; d=(dx*dx+dy*dy)**.5; return sg*dy/d if d else None
        def move(i):
            j=i-1
            while pts[j%n]==pts[i] and i-j<n: j-=1
            l=i+1
            while pts[l%n]==pts[i] and l-i<n: l+=1
            a,b=nx(pts[j%n],pts[i]) or 0,nx(pts[i],pts[l%n]) or 0
            t=(a if abs(a)>abs(b) else b) if a*b>=0 else a+b
            x,y=pts[i]; return (c+(x-c)*k+e/2*t,y)
        new=[move(i) for i in range(n)]; it=iter(new)
        for op,a in segs: getattr(pen,op)(*[next(it) if p is not None else None for p in a])
    return pathops.simplify(out,clockwise=False)
def hooked(new,ch,J,mono,italic):
    rn=kin.Runs(new); s=rn(300)[0]; stem=s[1]-s[0]
    W=(stem*J)**.5 if ch=='Ɲ' else stem*(1 if stem<100 else .78)   # N's thin stem: hook weight between stem and J
    r=rn(10); cut=(r[0][1]+r[1][0])/2                          # between the left foot and the rest
    k=dict(KM[ch] if mono else dict(gap=.42,r=.42,drop=1.12) if J>120 and ch=='Ɲ' else K[ch])   # Bold: the smaller hook, clear of g and ŋ
    flip=kin.Runs(kin._moved(new,FLIP))
    if mono and italic: k.update(gap=.44,r=.41,drop=1.1)
    c=kin._curl(flip,dict(y=(-300,-200),i=0,side='L',top=-BOT,k=k),W,False)
    c=pathops.simplify(kin._moved(c,FLIP))
    c=kin._op(c,kin._rect(-4000,-4000,4000,190),'INTERSECTION')
    out=kin._op(kin._op(new,kin._rect(-4000,-4000,cut,150),'DIFFERENCE'),c,'UNION')
    return out
K={'Ɲ':{}, 'ɲ':dict(gap=.52,r=.47,drop=1.2)}
KM={'Ɲ':dict(gap=.48,r=.44,drop=1.15),'ɲ':dict(gap=.48,r=.44,drop=1.15)}
def enye_fitted(new,ch,J,it):
    """Mono: the body narrowed a little (never under .93, no stem touched up), the hook drawn after that."""
    S=(1,0,kit.TAN,1,-kit.SHEAR_Y*kit.TAN,0) if it else (1,0,0,1,0,0)
    RIGHT=max(557,kin._moved(new,S).bounds[2]) if it else 557
    for k in (1,.99,.98,.97,.96,.95,.94,.93):
        p=hooked(kin._moved(new,(k,0,0,1,0,0)),ch,J,True,it)
        v=kin._moved(p,S).bounds; dx=RIGHT-v[2]
        if v[0]+dx>=10: break
    return p,dx,k
def enye(font,face):
    """Ɲ ɲ with the J's hook; the body stays where it is, the advance unchanged"""
    it,mono='Italic' in face,'Mono' in face; cm=font.getBestCmap(); gl=font['glyf']; done=[]
    j=kin.Runs(kin.upright(font,cm[ord('J')],it))(400)[0]
    for ch,b in (('Ɲ','N'),('ɲ','n')):
        name=cm[ord(ch)]; here=kin.upright(font,name,it); adv=font['hmtx'][name][0]; body=kin.upright(font,cm[ord(b)],it)
        if mono: p,dx,_=enye_fitted(body,ch,j[1]-j[0],it)
        else: p=hooked(body,ch,j[1]-j[0],mono,it); dx=kin.Runs(here)(300)[-1][1]-kin.Runs(p)(300)[-1][1]
        g=kin._glyph(kin._moved(p,(1,0,0,1,round(dx),0)),it); g.recalcBounds(gl); gl[name]=g; font['hmtx'][name]=(adv,g.xMin); done.append(name)
    return done
def tails(font,face):
    """Ŋ with the hook of Ɲ, Ʈ with the tail of ʈ, the Regulars' ŋ with their j's hook"""
    it,mono,bold='Italic' in face,'Mono' in face,'Bold' in face; cm=font.getBestCmap(); gl=font['glyf']; done=[]
    S=(1,0,kit.TAN,1,-kit.SHEAR_Y*kit.TAN,0) if it else (1,0,0,1,0,0); up=lambda c:kin.upright(font,cm[ord(c)],it)
    j=Runs(up('J'))(400)[0]; J=j[1]-j[0]
    def put(c,p,y,i,s):
        name=cm[ord(c)]; dx=Runs(up(c))(y)[i][s]-Runs(p)(y)[i][s]; v=_moved(p,S).bounds
        if mono and v[2]-v[0]<=541: dx=min(max(dx,16-v[0]),557-v[2])
        elif mono: dx=286.5-(v[0]+v[2])/2
        g=kin._glyph(_moved(p,(1,0,0,1,round(dx),0)),it); g.recalcBounds(gl); gl[name]=g; font['hmtx'][name]=(font['hmtx'][name][0],g.xMin); done.append(name)
    T=up('T'); s=Runs(T)(300)[0]; put('Ʈ',foot_hook(T,0,'R',(s[1]-s[0])*(.78 if bold else 1),dict(gap=.52,r=.47,drop=1.2),_rect(-INF,-INF,INF,190)),400,0,0)
    N=up('N'); s=Runs(N)(400)[-1]; w=s[1]-s[0]; W=(w*J)**.5
    k=dict(gap=.48,r=.44,drop=1.15) if mono else dict(gap=.42,r=.42,drop=1.12) if J>120 else {}
    if mono and it: k=dict(gap=.44,r=.41,drop=1.1)
    hook=foot_hook(_rect(s[0],-20,s[1],690),-1,'L',W,k,_rect(-INF,-INF,INF,INF)); q=_op(N,hook,'UNION')      # hung from the right stem alone
    if mono: put('Ŋ',q,400,-1,1)
    else:
        name=cm[ord('Ŋ')]; g=kin._glyph(q,it); g.recalcBounds(gl); gl[name]=g; font['hmtx'][name]=(font['hmtx'][cm[ord('N')]][0],g.xMin); done.append(name)
    if face.endswith('Regular'):
        n=up('ŋ'); jj=up('j'); r=Runs(n)(200)[-1]; q=Runs(jj)(200)[0]; lo=_op(_moved(jj,(1,0,0,1,r[1]-q[1],0)),_rect(-INF,-INF,INF,60),'INTERSECTION')
        r0=Runs(n)(60); m=(r0[-2][1]+r0[-1][0])/2; put('ŋ',_op(_op(_op(n,_rect(-INF,-INF,INF,-1),'DIFFERENCE'),_rect(m,-INF,INF,60),'DIFFERENCE'),lo,'UNION'),200,-1,1)
    return done
def apply(font,face):
    it,mono='Italic' in face,'Mono' in face; code={'Regular':'R','Bold':'B','Italic':'I','BoldItalic':'BI'}[face.split('-')[1]]
    cm=font.getBestCmap(); gl=font['glyf']; done=[]; P=kit.P(code,mono=mono)
    up=lambda c:kin.upright(font,cm[ord(c)] if len(c)==1 else c,it)
    old={c:up(c) for c in 'ɽⱤʈɖƑɡɠǥƈƇƓλ'}; bold='B' in code; bald=len(code)
    S=(1,0,kit.TAN,1,-kit.SHEAR_Y*kit.TAN,0) if it else (1,0,0,1,0,0)
    def put(c,path,keep=None,fit=True):
        """keep = (y, run, side): that edge stays where the old glyph has it; in the Mono the letter stays in its cell"""
        name=cm[ord(c)] if len(c)==1 else c; o=up(c); adv,lsb=font['hmtx'][name]; dx=0
        if keep:
            y,i,s=keep; dx=Runs(o)(y)[i][s]-Runs(path)(y)[i][s]
        if mono and fit:
            a,b=_moved(o,S).bounds,_moved(path,S).bounds; lo,hi=min(18,a[0]),max(555,a[2])
            if b[0]+dx<lo: dx=lo-b[0]
            if b[2]+dx>hi: dx=hi-b[2]
            if b[0]+dx<lo-1: dx=(lo+hi)/2-(b[0]+b[2])/2
        new=_moved(path,(1,0,0,1,round(dx),0)); g=kin._glyph(new,it); g.recalcBounds(gl)
        if not mono: # the ink's right side space stays
            pass
        gl[name]=g; font['hmtx'][name]=(adv,g.xMin); done.append(name); return round(dx)
    stem=lambda p,y=300,i=0:Runs(p)(y)[i]
    small=dict(gap=.52,r=.47,drop=1.2)
    def fitted(body,make):
        """Mono: the plain letter narrowed a little, never under .88, until it and a smaller hook fit the cell"""
        for k in (1,.98,.96,.94,.92,.9,.88):
            path=make(_moved(body,(k,0,0,1,0,0)),dict(gap=.46,r=.42,drop=1.12)); v=_moved(path,S).bounds
            if v[2]-v[0]<=541: break
        return _moved(path,(1,0,0,1,286.5-(v[0]+v[2])/2,0))
    for c,b,i,side in (('ɽ','r',0,'R'),('ʈ','t',0,'R'),('Ƒ','F',0,'L'),('ɖ','d',-1,'R'),('Ɽ','R',0,'R')):
        n=up(b); s=stem(n,300,i); W=(s[1]-s[0])*(1 if not bold else .78)
        if c in 'ɽʈ': cut=_rect(-INF,-INF,INF,190)
        elif c=='Ƒ': cut=_rect(-INF,-INF,INF,190)
        elif c=='ɖ': cut=_rect(s[0]+(0 if not it else 4),-INF,INF,150)
        else:
            r=Runs(n)(10); cut=_rect(-INF,-INF,(r[0][1]+r[1][0])/2,150)
        path=foot_hook(n,i,side,W,small if c.islower() or bold else {},cut); v=_moved(path,S).bounds
        if mono and v[2]-v[0]>541:
            def make(n,k):
                s=stem(n,300,i); W=(s[1]-s[0])*(1 if not bold else .78); r=Runs(n)(10)
                cut=_rect(-INF,-INF,INF,190) if c in 'ɽʈƑ' else _rect(s[0]+(0 if not it else 4),-INF,INF,150) if c=='ɖ' else _rect(-INF,-INF,(r[0][1]+r[1][0])/2,150)
                return foot_hook(n,i,side,W,k,cut)
            put(c,fitted(n,make),None,False)
        else: put(c,path,(300,i,0))
    # the single-storey g: the q's bowl on the j's tail
    q=up('q'); s=stem(q,300,-1); w=s[1]-s[0]; s_q=s
    g=foot_hook(q,-1,'L',w*(1 if not bold else .8),dict(gap=1.75 if not bold else 1.3,r=.5 if not bold else .47,drop=1.08,apex=.5),_rect(-INF,-INF,INF,-13))
    g=_op(g,_rect(s[0]-1,-13,s[1]+1,-14),'UNION') if False else g
    dx=put('ɡ',g,(300,-1,1)); G=up('ɡ')
    o=Runs(old['ǥ']); ob=Runs(old['ɡ']); rows=[y for y in range(-150,40) if o(y) and ob(y) and o(y)[-1][1]>ob(y)[-1][1]+20]
    a,b=rows[0],rows[-1]+1; m=(a+b)/2; r=Runs(G)(m)
    t=o(m)[-1]; over=t[1]-ob(m)[-1][1]; left=t[0] if t[1]-t[0]>w+30 else t[0]
    put('ǥ',_op(G,_rect(r[-1][0]-min(over,(.5 if not bold else .28)*w),a-34-b,r[-1][1]+over,-34),'UNION'))
    s=stem(G,300,-1); W=w*(1 if not bold else .8)
    h=kin._curl(Runs(G),dict(y=(200,300),i=-1,side='R',top=old['ɠ'].bounds[3],k=small),W,False)
    path=_op(_op(G,_rect(s[0]+w*.5,320,INF,INF),'DIFFERENCE'),h,'UNION'); v=_moved(path,S).bounds
    if mono and v[2]-v[0]>541:
        def make(n,k):
            s=stem(n,300,-1); w=s[1]-s[0]; h=kin._curl(Runs(n),dict(y=(200,300),i=-1,side='R',top=old['ɠ'].bounds[3],k=k),w*(1 if not bold else .8),False)
            return _op(_op(n,_rect(s[0]+w*.5,320,INF,INF),'DIFFERENCE'),h,'UNION')
        put('ɠ',fitted(G,make),None,False)
    else: put('ɠ',path,(200,0,0))
    # the single-storey a: in the italics the a itself; upright the q's bowl and head on the d's foot
    if it: a_=up('a')
    else:
        d=up('d'); sd=stem(d,250,-1); d=_moved(d,(1,0,0,1,s_q[1]-sd[1],0)); a_=_op(_op(q,_rect(-INF,250,INF,INF),'INTERSECTION'),_op(d,_rect(-INF,-INF,INF,250),'INTERSECTION'),'UNION')
    put('ɑ',a_,(250,-1,1))
    if not mono: # wider bodies than the old ones: spaced like the letters they are made of
        Q=cm[ord('q')]; A0=cm[ord('a' if it else 'd')]; q0,qa=gl[Q].xMin,font['hmtx'][Q][0]; bl=Runs(q)(250)[0][0]; qr=qa-s_q[1]
        for c in 'ɡǥɠɑ':
            name=cm[ord(c)]; g=gl[name]; p=up(c); ref=(up('a') if it else up('d')) if c=='ɑ' else q; dx=Runs(ref)(250)[0][0]-Runs(p)(250)[0][0]
            adv=font['hmtx'][A0 if c=='ɑ' else Q][0]
            if c in 'ǥɠ': adv=max(adv,round(p.bounds[2]+dx+(.2 if c=='ɠ' else .1)*w))
            g.coordinates.translate((round(dx),0)); g.recalcBounds(gl); font['hmtx'][name]=(adv,g.xMin)
    # the hook on top of a round letter
    for c,b in (('ƈ','c'),('Ƈ','C'),('Ɠ','G')):
        n=up(b); o=old[c]; W=100; tx=Runs(n).top_mid
        ball=P.v(46,62,44,60); ball*=1 if b!='c' else .94
        reach=o.bounds[2]-Runs(o).top_mid-ball if False else n.bounds[2]-tx-ball*(1.0 if b=='c' else 1.15)
        rise=P.v(92,104,92,104)*(1 if b!='c' else .95)
        put(c,up_hook(n,W,ball,rise,reach),(260 if b=='c' else 350,0,0))
    # the hooked y and Y: straight arm measured above the crotch; in the Mono narrowed without steps
    for c,b,ys,i,side,top,wy in (('ƴ','y',(330,400),-1,'R',532,300),('Ƴ','Y',(480,560),-1,'R',712,150),('ⱳ','w',(330,380),0,'L',532,330),('Ⱳ','W',(480,560),0,'L',712,480)):
        n=up(b); r=Runs(n); W=r(wy)[0]; W=W[1]-W[0]
        if bold and c=='ƴ': W*=.8
        K=kin.CURL_MONO if mono else kin.CURL; lo=top-max(K['out'],K['inn'])*W-1
        while len(r(lo))<2: lo+=4
        lo+=2; q=r(lo); m=(q[i][0]+q[i-1][1])/2 if i<0 else (q[0][1]+q[1][0])/2
        h=kin._curl(r,dict(y=ys,i=i,side=side,top=top),W,mono)
        # the stroke is taken away from where the hook starts to bend: cutting it higher left a step
        n=_op(_op(n,_rect(m,lo,INF,INF) if i<0 else _rect(-INF,lo,m,INF),'DIFFERENCE'),_op(h,_rect(m,-INF,INF,INF) if i<0 else _rect(-INF,-INF,m,INF),'INTERSECTION') if False else h,'UNION')
        if mono:
            v=_moved(n,S).bounds; w0=v[2]-v[0]
            if w0>537:
                k=(537-W)/(w0-W); t=squeezed(n,k,W*(1-k)); v=_moved(t,S).bounds
                n=_moved(t,(537/(v[2]-v[0]),0,0,1,0,0)) if v[2]-v[0]>538 else t
        put(c,n,None if mono else (200 if b=='Y' else 300,0 if i<0 else -1,0))
        if mono: # centred in the cell
            name=cm[ord(c)]; g=gl[name]; dx=round(286.5-(g.xMin+g.xMax)/2); g.coordinates.translate((dx,0)); g.recalcBounds(gl); font['hmtx'][name]=(573,g.xMin)
    # lambda: the head runs out of the diagonal in one curve
    n=old['λ']; r=Runs(n); (a0,b0),(a1,b1)=r(560)[0],r(660)[0]; L=lambda y:a0+(y-560)*(a1-a0)/100; R=lambda y:b0+(y-560)*(b1-b0)/100; w=b0-a0
    T=n.bounds[3]; ol=P.v(58,66,56,62); ll=P.v(30,34,28,32); yo,yl=P.v(733,736,733,736),P.v(690,668,690,668); y0=T-.95*w; yi=yl-.42*w; xt=L(T)+.5*w; h=(T-y0)
    p=[('M',(R(560),560)),('L',(R(y0),y0)),('C',(R(y0+.62*h),y0+.62*h),(xt+.45*w,T),(xt,T)),('C',(xt-.3*w,T),(L(700)-ol+.16*w,yo+.26*w),(L(700)-ol,yo)),
       ('L',(L(700)-ll,yl)),('C',(L(700)-ll+.22*w,yl+.13*w),(L(yi+.55*(yl-yi)),yi+.6*(yl-yi)),(L(yi),yi)),('L',(L(560),560))]
    put('λ',_op(_op(n,_rect(-INF,561,INF,INF),'DIFFERENCE'),draw(p),'UNION'),(300,-1,1),False)
    if True: # the ogonek and cedilla of the other faces, at this weight
        import compose
        from fontTools.ttLib.tables import _g_l_y_f as G_
        for cp in sorted(cm):
            d=ud.normalize('NFD',chr(cp)); mk=[m for m in d[1:] if m in '\u0327\u0328']
            if len(d)<2 or not mk or cp in compose.LATVIAN or cp==0x123 or d[0] not in ('CcSsTtEeAaIiUuOoRrDdHh' if code=='R' else 'UOo'): continue
            b=up(d[0]); o=up(chr(cp)); st=Runs(o)(300)[0][0]-Runs(b)(300)[0][0] if d[0] not in 'Aa' else Runs(o)(300)[-1][1]-Runs(b)(300)[-1][1]
            b=_moved(b,(1,0,0,1,round(st),0)); lim=b.bounds[3]+4; x0,_,x1,_=b.bounds; wd=x1-x0; r=Runs(b)
            sh=type('X',(),{'p':b})(); ref=r(250)[-1][1]; A=compose.anchors(P,d[0],sh,ref)['ogonek' if mk[0]=='\u0328' else 'cedilla'][0]
            if d[0] in 'iIrRdDhHtT' and mk[0]=='\u0327': A=(r(250)[0][0]+r(250)[0][1])/2+(44 if d[0]=='t' else 0) if d[0]!='d' else (x0+x1)/2
            if d[0] in 'iI': A=(r(250)[0][0]+r(250)[0][1])/2-24
            if d[0] in 'UOo': A-=P.v(24,20,26,22)+(34 if d[0]=='U' else 0)     # its corner stays inside the curve
            for c in (marks.ogonek if mk[0]=='\u0328' else marks.cedilla)(P):
                m=kit.Shape(); m.add(kit.move(c,A,0)); b=_op(b,quad(m.p),'UNION')
            hi=_op(o,_rect(-INF,lim,INF,INF),'INTERSECTION')
            if hi.bounds and len(d)>2: b=_op(b,hi,'UNION')
            elif d[0]=='i': pass
            put(chr(cp),b,None,False)
        for cp,f in () if code!='R' else ((0xb8,marks.cedilla),(0x2db,marks.ogonek),(0x327,marks.cedilla),(0x328,marks.ogonek)):
            o=up(chr(cp)); m=kit.Shape()
            for c in f(P): m.add(kit.move(c,0,0))
            m=quad(m.p); m=_op(m,_rect(-INF,-INF,INF,-0),'INTERSECTION') if cp in (0xb8,0x2db) else m
            put(chr(cp),_moved(m,(1,0,0,1,round((o.bounds[0]+o.bounds[2]-m.bounds[0]-m.bounds[2])/2),0)),None,False)
    done+=enye(font,face)+tails(font,face)
    return list(dict.fromkeys(done))
def late(font,face):
    it='Italic' in face; code={'Regular':'R','Bold':'B','Italic':'I','BoldItalic':'BI'}[face.split('-')[1]]
    gl=font['glyf']; done=[]; P=kit.P(code,mono='Mono' in face)
    # the iota below Greek letters: a stem turning into a short foot, without the notch inside
    tan=kit.TAN if it else 0; z=0
    def iota(x,top,w,D=-233):
        return [(x,top,1),(x,-158,1),(x,-206,0),(x+.34*w+18,D,0)] 
    w=P.v(38,56,40,58); X=lambda x,y:round(x+tan*y)
    for name in font.getGlyphOrder():
        g=gl[name]
        if g.numberOfContours<=0: continue
        co,ends,fl=g.getCoordinates(gl); con=[]; o=0; hit=False
        for e in ends: con.append((list(co[o:e+1]),list(fl[o:e+1]))); o=e+1
        for i,(pts,f) in enumerate(con):
            ys=[y for _,y in pts]; u=[x-tan*y for x,y in pts]
            if not(-250<=min(ys)<=-225 and -60<=max(ys)<=60 and 70<max(u)-min(u)<115 and 10<=len(pts)<=22): continue
            t=max(ys); x=min(u); D=min(ys); ww=max(a for a,(p,y) in zip(u,pts) if y>t-3)-min(a for a,(p,y) in zip(u,pts) if y>t-3)
            if abs(ww-w)>9: continue
            r=x+ww+P.v(56,50,56,50); T=ww*.78
            c=[(x,t,1),(x+ww,t,1),(x+ww,D+75,1),(x+ww,D+T,0),(x+ww+.30*ww+14,D+T,1),(r-14,D+T,0),(r-10,D+T+20,1),(r+8,D+T+4,1),(r-10,D,0),(x+ww+4,D,1),(x,D,0),(x,D+75,1)]
            p,f=[(X(a,b),round(b)) for a,b,_ in c],[k for *_,k in c]
            if p[3][0]<p[2][0]-2:                                    # slanted, the turn runs past its first point: a point at the extreme
                (u0,v0),(_,v1)=p[2],p[3]; p[3:4]=[(u0-1,v0-4),(u0-1,v0-8),(u0-1,v1)]; f[3:4]=[0,1,0]
            a,q,b=p[-3:]; t=(a[0]-q[0])/((a[0]-2*q[0]+b[0]) or 1)
            if q[0]<b[0]-2 and 0<t<1:                                # and the same at the outside of the turn
                m=round((1-t)**2*a[0]+2*t*(1-t)*q[0]+t*t*b[0]); p[-2:-1]=[(m,a[1]),(m,round((1-t*t)*a[1]+t*t*b[1])),(m,round(q[1]+(b[1]-q[1])*t))]; f[-2:-1]=[0,1,0]
            con[i]=(p,f); hit=True
        if hit:
            pen=kin.TTGlyphPen(None); from_=[]
            import array
            from fontTools.ttLib.tables._g_l_y_f import Glyph,GlyphCoordinates
            G2=Glyph(); G2.numberOfContours=len(con); G2.coordinates=GlyphCoordinates([p for c,_ in con for p in c]); G2.flags=array.array('B',[k&1 for _,f in con for k in f]); G2.endPtsOfContours=[]; n=-1
            for c,_ in con: n+=len(c); G2.endPtsOfContours.append(n)
            G2.program=type(g.program)() if hasattr(g,'program') else None
            if G2.program is None: from fontTools.ttLib.tables import ttProgram; G2.program=ttProgram.Program()
            G2.program.fromBytecode(b''); G2.recalcBounds(gl); gl[name]=G2; font['hmtx'][name]=(font['hmtx'][name][0],G2.xMin); done.append(name)
    # fi ffi of the Regular: a nick on top of the arch
    if face=='Arboryx-Regular':
        import array
        from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
        for name in ('f_i','f_f_i'):
            g=gl[name]; co,ends,fl=g.getCoordinates(gl); co,fl=list(co),list(fl); hit=[k for k in range(len(co)) if co[k][1]==724 and co[k-1][1]==743 and co[k-1][0]==co[k][0]]
            for k in hit[:1]:
                e=[q for q in ends if q>=k][0]; b=([-1]+[q for q in ends if q<k])[-1]+1; c=list(zip(co[b:e+1],fl[b:e+1])); x=co[k][0]-192
                c=[(p,f) for p,f in c if p[0]<x+40 or not(p[1]>610 and p[0]<x+230 and not(p[0]>x+195 and p[1]<705))and (p[0]<x+230 or p[1]<=705)]
                m=max(range(len(c)),key=lambda q:-abs(c[q][0][0]-(x+103))-abs(c[q][0][1]-591)); 
                c=c[:m]+[((x+103,596),1),((x+103,643),0),((x+144,718),0),((x+217,762),0),((x+265,762),1),((x+397,762),1),((x+450,762),0),((x+500,740),0),((x+523,712),0)]+c[m+1:]
                co[b:e+1]=[p for p,_ in c]; fl[b:e+1]=[f for _,f in c]; d=len(c)-(e+1-b); g.endPtsOfContours=[q+(d if q>=e else 0) for q in ends]
                g.coordinates=GlyphCoordinates(co); g.flags=array.array('B',[f&1 for f in fl]); g.recalcBounds(gl); done.append(name)
    return done


def moved(font, face):
    """apply(), and for its glyphs (names, how far the middle of each moved: for the mark anchors)."""
    gl, cm = font['glyf'], font.getBestCmap()
    mid = lambda n: (gl[n].xMin + gl[n].xMax) / 2
    was = {cm[ord(c)]: mid(cm[ord(c)]) for c in 'ɡǥɠɑŊ'}            # the others stay where they were
    names = apply(font, face)
    return names, {n: mid(n) - x for n, x in was.items()}
