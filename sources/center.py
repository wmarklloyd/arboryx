"""Optical-centering analysis for a monospace cell (0..600)."""
import sys, numpy as np
from scipy.ndimage import gaussian_filter
import engine as E, glyphs as G

def zone_weights(ch, p, ys):
    w = np.zeros_like(ys, dtype=float)
    if ch.islower():
        w[(ys >= 0) & (ys <= p.xh)] = 1.0
        w[(ys > p.xh) & (ys <= p.asc)] = 0.5
        w[(ys < 0) & (ys >= p.desc)] = 0.5
    elif ch.isupper() or ch.isdigit():
        w[(ys >= 0) & (ys <= p.cap)] = 1.0
        w[(ys < 0) & (ys >= p.desc)] = 0.3
    else:
        w[(ys >= p.desc) & (ys <= p.asc + 60)] = 1.0
    return w

def analyse(ch, p, D=100):
    f = G.draw(ch, p)
    ink = f < 0
    cols = np.where(ink.any(0))[0]; rows = np.where(ink.any(1))[0]
    if len(cols) == 0:
        return None
    xs = E.X0 + np.arange(f.shape[1]) * E.STEP
    ys = E.Y0 + np.arange(f.shape[0]) * E.STEP
    xmin, xmax = xs[cols[0]], xs[cols[-1]]
    bbox = (xmin + xmax) / 2 - 300
    # centroid of blurred ink (blur ~ counters & serifs integrate like the eye)
    b = gaussian_filter(ink.astype(float), 18)
    wz = zone_weights(ch, p, ys)[:, None]
    m = b * wz
    cen = (m.sum(0) * xs).sum() / m.sum() - 300
    # depth-limited side areas, per row with ink
    L = R = N = 0.0
    for r in rows:
        wr = zone_weights(ch, p, ys[r:r+1])[0]
        if wr == 0: continue
        c = np.where(ink[r])[0]
        xl, xr = xs[c[0]], xs[c[-1]]
        L += wr * min(xl, xmin + D)
        R += wr * min(600 - xr, (600 - xmax) + D)
        N += wr
    area = (R - L) / (2 * N)   # shift that would balance the side areas
    return dict(bbox=bbox, cen=cen, area=area, xmin=xmin, xmax=xmax)

if __name__ == '__main__':
    bold = len(sys.argv) > 2 and sys.argv[2] == 'b'
    p = G.P(bold)
    rows = []
    for ch in sys.argv[1]:
        a = analyse(ch, p)
        if a is None: continue
        rows.append((ch, a))
    print(f"{'ch':>3} {'xmin':>5} {'xmax':>5} {'bbox':>6} {'mass':>6} {'area':>6}   (suggested shift = -offset; area = shift to balance)")
    for ch, a in rows:
        print(f"{ch!r:>3} {a['xmin']:5.0f} {a['xmax']:5.0f} {a['bbox']:6.1f} {a['cen']:6.1f} {a['area']:6.1f}")
