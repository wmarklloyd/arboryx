"""Cross-section stroke measurements from the distance fields."""
import sys, numpy as np
import engine as E, glyphs as G

def runs_h(f, y):
    r = int(round((y - E.Y0) / E.STEP)); row = f[r] < 0
    out=[]; i=0; n=len(row)
    while i<n:
        if row[i]:
            j=i
            while j<n and row[j]: j+=1
            out.append((round(E.X0+i*E.STEP), j-i)); i=j
        else: i+=1
    return out

def runs_v(f, x):
    c = int(round((x - E.X0) / E.STEP)); col = f[:, c] < 0
    out=[]; i=0; n=len(col)
    while i<n:
        if col[i]:
            j=i
            while j<n and col[j]: j+=1
            out.append((round(E.Y0+i*E.STEP), j-i)); i=j
        else: i+=1
    return out

def ink(f, p):
    # ink area inside the cell, as % of the 600 x (asc-desc) box
    a = (f < 0).sum() * E.STEP**2
    return 100 * a / (600 * (p.asc - p.desc))

if __name__ == '__main__':
    bold = len(sys.argv) > 2 and sys.argv[2] == 'b'
    p = G.P(bold)
    for ch in sys.argv[1]:
        f = G.draw(ch, p)
        ymid = p.xh * 0.5 if ch.islower() else p.cap * 0.5
        print(f"{ch!r}: ink {ink(f,p):5.1f}%  h@{ymid:.0f}: {[w for _,w in runs_h(f, ymid)]}"
              f"  v@300: {[w for _,w in runs_v(f, 300)]}")
