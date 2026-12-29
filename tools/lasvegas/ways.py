"""What is laid along the ridden line, as models of their own in squares of 120 m: kerbs in the bends, barriers with painted panels and a neon rail, lane paint, tyre marks, forecourts. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. [lasvegas, 28 Dec 2026, after monaco's]"""
import math
import numpy as np
from .forms import *
from . import rd
from .rd import END, at, height, off, right, turn, way
PIECES, pieces, NEON = {}, {}, []
ST = END / round(END / 3)      # (one length of barrier: the lap divides evenly, so that it closes)
SPAN = (0, round(END / 3))
HALF, BAR, WALK = 5.0, 5.75, 9.4      # the carriageway's half width, the barrier's face, the promenade's outer edge
UP = (0, 1, 0); E3 = lambda v: (v[0], 0, -v[1]); side = lambda sd: (lambda m: E3(right(m) * sd))
# from, to, the barrier's ground, its second colour, its neon, the words
CH = [(0, 550, '#f2ece0', '#c83c34', AMBER, 'DESERT LIGHTS'), (550, 1415, '#3c4450', '#d8a040', AMBER, 'BACKSTAGE'), (1415, 2120, '#2c2450', '#8c6cf0', VIOLET, 'THE LANTERN'), (2120, 3040, '#d8b890', '#a8503c', RED, 'DESERT SUNSET'),
      (3040, 3520, '#5c1f48', '#ff8cb8', HOT, 'THE STRIP'), (3520, 4060, '#1c4a50', '#6ce0d0', AQUA, 'THE STRIP'), (4060, 4680, '#1c3066', '#7ca8ff', BLUE, 'THE STRIP'), (4680, 5160, '#5a2a18', '#ffb050', GOLD, 'THE STRIP'), (5160, 5930, '#3a4a48', '#c8b890', '#ffcf9a', 'HARMON AVENUE'), (5930, 6201, '#f2ece0', '#c83c34', AMBER, 'DESERT LIGHTS')]
chapter = lambda m: next(c for c in CH if c[0] <= m % END < c[1] + 1)


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: M(1), True: M(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
def cell(kind, p, size=120):
    k = (kind, int(p[0] // size), int(p[1] // size))
    if k not in pieces: pieces[k] = Piece(f'{kind}{k[1]}_{k[2]}'.replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]
def band(kind, a, b, d0, d1, h0, h1, col, step=3.0, want=UP, **k):
    n = max(1, round((b - a) / step)); M_ = np.linspace(a, b, n + 1); H = lambda h, m: h(m) if callable(h) else height(m) + h
    for m0, m1 in zip(M_, M_[1:]):
        c = cell(kind, at(m0)); w = want(m0) if callable(want) else want
        c.look(w, c.P(off(m0, d0), H(h0, m0)), c.P(off(m1, d0), H(h0, m1)), c.P(off(m1, d1), H(h1, m1)), c.P(off(m0, d1), H(h1, m0)), col(m0) if callable(col) else col, **k)


def words(m0, m1, sd, text, col, y=.30, high=.52):
    """painted letters on the barrier's straight pieces, read from the road; near by only"""
    g, w = art.words(text, high, 'black', .07); L = m1 - m0; u0 = (L - w) / 2; d = sd * (BAR - .03); f = side(-sd)(m0)
    n = int(round(L / 3)); q3 = L / n
    for i in range(n):
        from shapely.geometry import box
        for q in art.parts(g.simplify(.012).intersection(box(i * q3 - u0, -1, i * q3 + q3 - u0, 2))):
            A, B = (m0 + q3 * i, m0 + q3 * i + q3) if sd < 0 else (m1 - q3 * i, m1 - q3 * i - q3); a, b = off(A, d), off(B, d); c = cell('ba', at(m0))
            for t in cdt(q).geoms:
                P = [c.P(a + (b - a) * ((x + u0) / q3 - i), height(A) + (height(B) - height(A)) * ((x + u0) / q3 - i) + y + v) for x, v in t.exterior.coords[:3]]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); P = P if np.dot(n, f) > 0 else P[::-1]; c.m[False].add(P, [f] * 3, rgb(col), [0, 1, 2])


def barriers(a, b):
    """a smooth low wall with painted panels and one unbroken line of neon along the top; a..b count its lengths"""
    for sd in (-1, 1):
        f = side(-sd)
        for i in range(a, b):
            m, e = i * ST, (i + 1) * ST; c = chapter(m); k = (i + (5 if sd > 0 else 0)) % 14; col = c[3] if k in (12, 13) else c[2]
            band('ba', m, e, sd * BAR, sd * BAR, .06, 1.02, col, want=f, gloss=.35); band('ba', m, e, sd * (BAR - .012), sd * (BAR - .012), .10, .17, c[3], want=f, far=False); band('ba', m, e, sd * (BAR + .32), sd * (BAR + .32), 0, 1.02, tint(c[2], .8), want=side(sd), far=False); band('ba', m, e, sd * BAR, sd * (BAR + .32), 1.02, 1.02, tint(c[2], 1.25))
            NEON.append((0, c[4], WAVE, m * .008, .008, .045, 0, .9, [(*off(m, sd * (BAR + .16)), height(m) + 1.13), (*off(e, sd * (BAR + .16)), height(e) + 1.13)], m))
        for i in range(a, b - 14, 14):      # a name on every other panel, on one side and then the other
            if (i // 14 + (sd > 0)) % 2 == 0: j = i + (4 if sd < 0 else 9 - 5); c = chapter(j * ST); words(j * ST, (j + 4) * ST, sd, c[5], c[3] if c[2] != '#f2ece0' else '#b0302c')


def kerbs(a, b):
    """striped kerbs at the inside of every bend, in the chapter's two colours"""
    for i in range(a, b):
        m = i * ST; c = chapter(m)
        for sd in (-1, 1):
            if turn(m) * sd > .010: band('kb', m, m + ST, sd * (HALF - .55 * min(1, (turn(m) * sd - .008) / .006)), sd * (HALF + .02), .105, .125, [c[3], '#f6ecdc'][i % 2] if c[2] == '#f2ece0' or c[3] != '#f2ece0' else c[3])


def paint(a, b):
    """edge lines, a broken lane line, the grid, the finish, crossings (the tyre marks lie in the asphalt itself: scene.py "rubber")"""
    up = lambda d: .142 - .012 * min(3.6, abs(d))      # (the drawn road is crowned: 13 cm over its line in the middle, less at the edges)
    w = lambda m0, m1, d0, d1, col='#d8d2c6', e=0, **k: band('rd', m0, m1, d0, d1, up(d0) + e, up(d1) + e, col, **k)
    for sd in (-1, 1): w(a, b, sd * (HALF - .40), sd * (HALF - .27), step=ST)
    for m in np.arange(60, b - 110, 12.0): w(m, m + 3, -.07, .07); w(m + 6, m + 7.4, -2.6, -2.5); w(m + 6, m + 7.4, 2.5, 2.6)
    for i, m in enumerate(np.arange(END - 8, END - 100, -8.0)): s = -1 if i % 2 else 1; p, q = (.8, 3.3) if s > 0 else (-3.3, -.8); w(m - .18, m, p, q, step=.18); [w(m - 1.8, m - .18, z, z + .14, step=1.6) for z in (p, q - .14)]
    for k in range(3):
        for j in range(16): w(END - 1.7 + .5 * k, END - 1.2 + .5 * k, -4.0 + .5 * j, -3.5 + .5 * j, '#e8e2d6' if (j + k) % 2 else '#1f2022', step=.5)
    for m in (404, 1100, 1560, 2300, 3300, 3480, 3660, 3860, 4060, 4420, 4660, 4900, 5640): [w(m + q, m + q + e, -4.75, 4.75, chapter(m)[3], step=e) for q, e in ((0, .5), (.9, .22), (1.4, .10))]      # (bands of the chapter's own colour across the lanes)


FLOOR = [(0, 550, 34, '#b89c84'), (550, 1424, 58, '#9a8474'), (1424, 2110, 46, '#8a6c94'), (2110, 3056, 13, '#c09878'), (3056, 5150, 64, '#94786c'), (5150, 5930, 40, '#a87c5c'), (5930, 6201, 34, '#b89c84')]      # from, to, how far out, its paving
def ground():
    """what lies between the promenade and the houses, in broad bands; where the road bends towards it, only as far as the bend's middle"""
    N = 2 * round(END / 12)
    for i in range(N):
        m, e = END * i / N, END * (i + 1) / N
        if BENDY[0] <= m < BENDY[1]: continue
        _, _, d1, col = next(q for q in FLOOR if q[0] <= m < q[1] + 1)
        for sd in (-1, 1):
            k = max(0, *(turn(m + x) * sd for x in (-20, 0, 20))); D = min(d1, .82 / k if k > 1e-4 else 1e9)
            if D < WALK + 1 or (sd < 0 and (m < IN[1] or m > END + IN[0])): continue
            X = np.linspace(WALK, D, 5 if d1 > 20 else 2)
            for j, (p, q) in enumerate(zip(X, X[1:])): band('fl', m, e, sd * p, sd * q, .10, .10, tint(col, (.985, 1.015, .99, 1.02)[(j + i // 2) % 4]), step=e - m)


BENDY = (1424, 2110)      # the bends round the lantern: one even floor on both sides, cut from the road's own outline (bands along so sharp a bend end in steps)
def round_the_lantern():
    from shapely.geometry import LineString, box
    a, b = (END * round(q / END * 2 * round(END / 12)) / (2 * round(END / 12)) for q in BENDY); P = LineString([tuple(at(m)) for m in np.arange(a, b + 1, 3)]).buffer(46, cap_style='flat').buffer(30).buffer(-30).difference(rd.ROAD.buffer(WALK - .02)); x0, y0, x1, y1 = P.bounds; T = 12
    for i in range(int((x1 - x0) / T) + 1):
        for j in range(int((y1 - y0) / T) + 1):
            for g in art.parts(P.intersection(box(x0 + i * T, y0 + j * T, x0 + (i + 1) * T, y0 + (j + 1) * T))):
                if g.area < .02: continue
                c = cell('fl', (g.centroid.x, g.centroid.y)); h = height(rd.find(g.centroid.x, g.centroid.y, a, b)) + .10
                for t in cdt(g).geoms:
                    Q = [c.P((x, y), h) for x, y in t.exterior.coords[:3]]; n = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])); Q = Q if n[1] > 0 else Q[::-1]; [m.add(Q, [UP] * 3, rgb(tint('#8a6c94', (.99, 1.02)[(i + j) % 2])), [0, 1, 2]) for m in c.m.values()]


IN = (-60, 410)      # the first bend's inner side, all of it a square: from, to
def square():
    """the square inside the first bend, by the finish: paving in rings round the line, with spokes of light laid into it"""
    from shapely.geometry import Polygon
    from . import ground as G
    F = off(60, 0); P = Polygon([tuple(off(m, -WALK)) for m in np.arange(IN[0], IN[1] + 1, 4)]).buffer(0); r = [0, 12, 20, 28, 36, 44, 52, 60, 70, 80, 90, 102, 114, 128, 144, 164, 190, 220, 260]; K = 36
    H = lambda x, y: G.ground(x, y) + .15; z = lambda a, q: (F[0] + q * math.sin(a), F[1] + q * math.cos(a)); C = ['#b0907c', '#a48370', '#ac8a76', '#9a7867']
    for j, (p, q) in enumerate(zip(r, r[1:])):
        for i in range(K):
            a, b = 2 * math.pi * i / K, 2 * math.pi * (i + 1) / K
            for g in art.parts(Polygon([z(a, p), z(b, p), z(b, q), z(a, q)]).buffer(0).intersection(P)):
                c = cell('fl', (g.centroid.x, g.centroid.y))
                for t in cdt(g).geoms:
                    T = [c.P((x, y), H(x, y)) for x, y in t.exterior.coords[:3]]; n = np.cross(np.subtract(T[1], T[0]), np.subtract(T[2], T[0])); T = T if n[1] > 0 else T[::-1]; [m.add(T, [UP] * 3, rgb(tint(C[(j + i % 2) % 4], (.98, 1.03)[i % 2])), [0, 1, 2]) for m in c.m.values()]
    for i in range(0, K, 2):
        a = 2 * math.pi * i / K; X = [q for q in np.arange(16, 200, 6) if P.buffer(-1).contains(__import__('shapely').Point(*z(a, q)))]
        if len(X) > 2: NEON.append((0, (AMBER, HOT, AQUA)[i // 2 % 3], RUN, i / K, -.02, .06, 0, .8, [(*z(a, q), H(*z(a, q)) + .03) for q in X], 0))


GATE = (4236, 4504, -10.4, -13.0)      # the narrow basin on the left, where the arches of water come down (from, to, its edges)
def basin():
    a, b, d0, d1 = GATE
    for m in np.arange(a, b - 1, 4.0): band('fl', m, m + 4, d0, d1, .42, .42, '#2c98a8', step=4, glow=.34, gloss=.9); [(band('fl', m, m + 4, d, d - .4, .55, .55, '#e0ccb8', step=4), band('fl', m, m + 4, d, d, .1, .55, '#b89c88', want=side(1), step=4)) for d in (d0 + .4, d1)]; NEON.append((0, AQUA, WAVE, m * .01, .01, .05, 0, .9, [(*off(m, d0 + .44), height(m) + .44), (*off(m + 4, d0 + .44), height(m + 4) + .44)], m))


def shore():
    """the lake's two edges: a low coping of pale stone with a line of light under it"""
    from .city import LAKE
    a, b, d0, d1 = LAKE
    for m in np.arange(a, b, 6.0):
        for d, s in ((d0, 1), (d1, -1)):
            band('fl', m, m + 6, d - s * .9, d, .62, .62, '#e0ccb8', step=3); band('fl', m, m + 6, d - s * .9, d - s * .9, .05, .62, '#b89c88', want=side(-s), step=3); band('fl', m, m + 6, d, d, .2, .62, '#a88c7c', want=side(s), step=3); NEON.append((0, AQUA, WAVE, m * .01, .01, .05, 0, .9, [(*off(m, d - s * .93), height(m) + .5), (*off(m + 6, d - s * .93), height(m + 6) + .5)], m))


def build(a, b): pieces.clear(); PIECES.clear(); NEON.clear(); barriers(a, b); kerbs(a, b); paint(0, END); ground(); round_the_lantern(); square(); shore(); basin(); return {f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'): (p.m[False], p.m[True]) for k, p in pieces.items()}
