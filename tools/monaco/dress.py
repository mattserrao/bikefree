"""What tells the chapters of the lap apart at arm's length: painted panels on the barriers with the names of the bends, flower boxes on the rail, lines, grid boxes, crossings and tyre marks on the road, a hanging garden beside the Casino. Every name is the place's own or the invented race's. [monaco, 27 Dec 2026, after the review]"""
import math
import numpy as np
from shapely.geometry import Point, Polygon
from . import land, rd
from .rd import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, ROAD, SQUARE, TABAC, TUN0, TUN1, at, height, off, way
from .forms import *

FONT = {k: v.split('/') for k, v in {
    'A': '01110/10001/10001/11111/10001/10001/10001', 'B': '11110/10001/10001/11110/10001/10001/11110', 'C': '01111/10000/10000/10000/10000/10000/01111', 'D': '11110/10001/10001/10001/10001/10001/11110', 'E': '11111/10000/10000/11110/10000/10000/11111',
    'G': '01111/10000/10000/10111/10001/10001/01111', 'H': '10001/10001/10001/11111/10001/10001/10001', 'I': '111/010/010/010/010/010/111', 'L': '10000/10000/10000/10000/10000/10000/11111', 'M': '10001/11011/10101/10101/10001/10001/10001', 'N': '10001/11001/10101/10101/10011/10001/10001',
    'O': '01110/10001/10001/10001/10001/10001/01110', 'P': '11110/10001/10001/11110/10000/10000/10000', 'R': '11110/10001/10001/11110/10100/10010/10001', 'S': '01111/10000/10000/01110/00001/00001/11110', 'T': '11111/00100/00100/00100/00100/00100/00100', 'U': '10001/10001/10001/10001/10001/10001/01110', 'V': '10001/10001/10001/10001/10001/01010/00100', 'Z': '11111/00001/00010/00100/01000/10000/11111', ' ': '000/000/000/000/000/000/000'}.items()}
RED_, WHITE_ = '#c8202c', '#f7f5f0'
# from, to, name on the panels, its ground, its letters, two colours between the names
PARTS = [(0, DEVOTE + 30, 'CRITERIUM DU ROCHER', RED_, WHITE_, (WHITE_, RED_)), (DEVOTE + 30, 690, 'BEAU RIVAGE', '#f3e6c8', '#a8202a', ('#f3e6c8', '#c98f3c')), (690, 1000, 'CASINO', '#1f4a3c', '#e6c36a', ('#1f4a3c', '#e6c36a')), (1000, HAIRPIN - 40, 'MIRABEAU', '#f7f5f0', '#24508a', ('#24508a', WHITE_)), (HAIRPIN - 40, 1345, 'CRITERIUM DU ROCHER', RED_, WHITE_, (RED_, WHITE_)),
         (1345, TUN0, 'PORTIER', '#2f7f9c', WHITE_, ('#2f7f9c', '#f3e6c8')), (TUN1, 2310, 'LE PORT', '#1e3354', WHITE_, ('#1e3354', '#e8e2d2')), (2310, 2450, 'TABAC', '#e2a63c', '#3a2418', ('#e2a63c', '#f3e6c8')), (2450, 2850, 'PISCINE', '#2fa6b8', WHITE_, ('#2fa6b8', WHITE_)), (2850, 3020, 'LA RASCASSE', '#e8c33c', '#a8202a', ('#e8c33c', RED_)), (3020, END, 'CRITERIUM DU ROCHER', RED_, WHITE_, (WHITE_, RED_))]


def text(W, words, m0, m1, sd, col, y=.44, high=.66):
    """painted letters on a panel from m0 to m1, read from the road; only near by"""
    px = high / 7; w = sum(len(FONT[c][0]) + 1 for c in words) - 1; px_ = min(px * 1.15, (m1 - m0 - .5) / w); u = (m0 + m1) / 2 + sd * w * px_ / 2; d = sd * (W.BAR - .035); f = W.side(-sd)(m0)
    def on(e): k0 = m0 + 3 * min(int((m1 - m0) // 3) - 1, max(0, int((e - m0) // 3))); t = (e - k0) / 3; A, B = off(k0, d), off(k0 + 3, d); return A + (B - A) * t, height(k0) * (1 - t) + height(k0 + 3) * t      # (on the panel's own straight pieces, or a bend swallows letters)
    for ch in words:
        g = FONT[ch]
        for j, row in enumerate(g):
            i = 0
            while i < len(row):
                if row[i] == '0': i += 1; continue
                k = i
                while k < len(row) and row[k] == '1': k += 1
                a, b = u - sd * i * px_, u - sd * k * px_; c = W.cell('ba', at(m0)); (p, h), (q, _) = on(a), on(b); y0 = h + y + high - (j + 1) * px; c.look(f, c.P(p, y0), c.P(q, y0), c.P(q, y0 + px), c.P(p, y0 + px), col, far=False); i = k
        u -= sd * (len(g[0]) + 1) * px_


def panels(W):
    """24 m by 24 m along both rails: a name, two colours, then bare steel with a flower box"""
    n = 0
    for a, b, words, ground, ink, (c0, c1) in PARTS:
        G = int((b - a) // 24); step = (b - a) / max(1, G); K = np.arange(0, G)
        for i in K:
            for sd in (-1, 1):
                m = 3 * round((a + i * step + (0 if sd > 0 else 9)) / 3); d = sd * (W.BAR - .02); f = W.side(-sd); long = len(words) > 12; w = 12 if long else 9
                if m + 24 > b: continue
                if (i + (sd > 0)) % 2 == 0 or i % 3 == 0:
                    W.band('ba', m, m + w, d, d, .24, 1.28, ground, want=f, step=3.0); W.band('ba', m, m + w, d - sd * .01, d - sd * .01, .24, .33, ink, want=f, step=3.0, far=False); text(W, words, m, m + w, sd, ink); n += 1
                else:
                    for j in range(4 if long else 3): W.band('ba', m + 3 * j, m + 3 * j + 3, d, d, .24, 1.28, c1 if j % 2 else c0, want=f, step=3.0)
                for j in range(2): q = m + w + 3 + 3 * j; W.band('ba', q, q + 3, d, d, .24, 1.28, c1 if j else c0, want=f, step=3.0)
                box(W, m + w + (1.5 if long else 10.5), sd, n)
    print('  named panels', n)


def box(W, m, sd, seed):
    """a trough of flowers hung on the rail"""
    u = way(m); yaw = math.atan2(u[1], u[0]); c = W.cell('ba', at(m)); R = np.random.default_rng(int(m * 7) + (sd > 0)); h = height(m)
    p = off(m, sd * (W.BAR + .16)); x, y, z = c.P(p, h + 1.22); c.m[False].box(x, y, z, 2.4, .26, .30, '#a85a36', yaw=yaw); c.m[True].box(x, y, z, 2.4, .42, .34, ['#c8405a', '#d87a92', '#e0a03a'][seed % 3], yaw=yaw); C = [['#c8202c', '#f7f5f0'], ['#d8547a', '#f3b8c8'], ['#e2b04a', '#c8202c']][seed % 3]
    for i in range(15): q = off(m - 1.08 + 2.16 * i / 14, sd * (W.BAR + .16 + R.uniform(-.07, .07))); X, Y, Z = c.P(q, h + 1.52 + R.uniform(-.03, .06)); c.m[False].ball(X, Y, Z, .10, C[i % 2] if i % 3 else '#55783c', 4)


def paint(W):
    """lines at both edges, the grid, crossings, black marks where the wheels brake"""
    H = W.HALF; white = '#dcd8cc'; y = .022; w = lambda a, b, d0, d1, col, **k: W.band('rd', a, b, d0, d1, k.pop('h', y), k.pop('h1', y), col, **k)
    for sd in (-1, 1): w(2, END - 2, sd * (H - .42), sd * (H - .30), white, step=3.0)
    for i, m in enumerate(np.arange(END - 8, END - 96, -8.0)):      # the grid, two by two
        s = -1 if i % 2 else 1; a, b = (.7, 2.9) if s > 0 else (-2.9, -.7); w(m - .18, m, a, b, white, step=.18); [w(m - 1.7, m - .18, q, q + .14, white, step=1.52) for q in (a, b - .14)]
    for k in range(3):
        for j in range(12): w(END - 1.6 + .5 * k, END - 1.1 + .5 * k, -3.6 + .6 * j, -3.0 + .6 * j, white if (j + k) % 2 else '#1f2022', step=.5)
    for m in (DEVOTE + 42, MASSENET + 34, SQUARE + 84, TUN1 + 62, 2290, LAST + 46): [w(m, m + 2.6, -3.2 + 1.05 * j, -2.7 + 1.05 * j, white, step=2.6) for j in range(7)]
    Q = np.random.default_rng(29)
    for m, sd in ((DEVOTE, 1), (MASSENET, -1), (SQUARE + 6, 1), (MIRABEAU, 1), (HAIRPIN, -1), (PORTIER, 1), (CHICANE, -1), (TABAC, -1), (POOL, 1), (POOL + 190, -1), (RASCASSE, 1), (LAST, 1)):
        for _ in range(3):
            L = Q.uniform(14, 34); e = m - Q.uniform(4, 16); d0 = Q.uniform(-2.2, 2.4); d1 = d0 + sd * Q.uniform(.4, 1.4); M = np.linspace(e - L, e, 9)
            for g in (0, 1.25):
                for a, b in zip(M, M[1:]):
                    ta, tb = ((v - M[0]) / L for v in (a, b)); da, db = d0 + (d1 - d0) * ta * ta + g, d0 + (d1 - d0) * tb * tb + g; c = W.cell('rd', at(a)); ww = .055
                    c.look(W.UP, c.P(off(a, da - ww), height(a) + .017), c.P(off(b, db - ww), height(b) + .017), c.P(off(b, db + ww), height(b) + .017), c.P(off(a, da + ww), height(a) + .017), '#2a2a2c', far=False)


def garden(W):
    """the slope between the Casino and the first houses: lawns in steps, clipped hedges along the contours"""
    A = rd.strip(SQUARE - 16, SQUARE + 200, -96, -7.6).difference(land.SQ.buffer(1)).union(rd.strip(SQUARE + 24, SQUARE + 70, -64, -9.6)).difference(land.foot(*land.CASINO, 66, 74, 3)).union(rd.strip(MIRABEAU - 50, HAIRPIN - 14, 7.6, 60)).difference(ROAD.buffer(7.6)); x0, y0, x1, y1 = A.bounds; s = 3.0; n = 0
    for x in np.arange(x0, x1, s):
        for y in np.arange(y0, y1, s):
            if not A.contains(Point(x + s / 2, y + s / 2)): continue
            P = [np.array(p) for p in ((x, y), (x + s, y), (x + s, y + s), (x, y + s))]; h = [land.ground(*p) + .16 for p in P]; k = (sum(h) / 4 / 2.6) % 1; c = W.cell('gn', (x, y)); n += 1
            col = ['#6d8f45', '#6f9246', '#6b8c44'][int(x // s + y // s) % 3]; q = [c.P(p, v) for p, v in zip(P, h)]; c.look(W.UP, *q, col)
            if k < .20 and max(h) - min(h) > .12: X, Y, Z = c.P((x + s / 2, y + s / 2), min(h)); [M_.box(X, Y, Z, s * 1.04, .75 + max(h) - min(h), .9, '#466a30', yaw=0 if abs(h[3] - h[0]) > abs(h[1] - h[0]) else math.pi / 2) for M_ in c.m.values()]
    print('  garden', n)


def dress(W): panels(W); paint(W); garden(W)
