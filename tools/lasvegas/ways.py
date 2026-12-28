"""What is laid along the ridden line, as models of their own in squares of 120 m: kerbs in the bends, barriers with painted panels and a neon rail, lane paint, tyre marks, forecourts. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. [lasvegas, 28 Dec 2026, after monaco's]"""
import math
import numpy as np
from .forms import *
from . import rd
from .rd import END, at, height, off, right, turn, way
PIECES, pieces, NEON = {}, {}, []
SPAN = (3216, 3714)      # (the test block; the whole lap once it is good)
HALF, BAR, WALK = 5.0, 5.75, 9.4      # the carriageway's half width, the barrier's face, the promenade's outer edge
UP = (0, 1, 0); E3 = lambda v: (v[0], 0, -v[1]); side = lambda sd: (lambda m: E3(right(m) * sd))
# from, to, the barrier's ground, its second colour, its neon, the words
CH = [(0, 550, '#f2ece0', '#c83c34', AMBER, 'DESERT LIGHTS'), (550, 1415, '#3c4450', '#d8a040', AMBER, 'BACKSTAGE'), (1415, 2120, '#2c2450', '#8c6cf0', VIOLET, 'THE LANTERN'), (2120, 3040, '#d8b890', '#a8503c', RED, 'SANDS AVENUE'),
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
    M_ = np.arange(a, b + .01, step); H = lambda h, m: h(m) if callable(h) else height(m) + h
    for m0, m1 in zip(M_, M_[1:]):
        c = cell(kind, at(m0)); w = want(m0) if callable(want) else want
        c.look(w, c.P(off(m0, d0), H(h0, m0)), c.P(off(m1, d0), H(h0, m1)), c.P(off(m1, d1), H(h1, m1)), c.P(off(m0, d1), H(h1, m0)), col(m0) if callable(col) else col, **k)


def words(m0, m1, sd, text, col, y=.30, high=.52):
    """painted letters on the barrier's straight pieces, read from the road; near by only"""
    g, w = art.words(text, high, 'black', .07); L = m1 - m0; u0 = (L - w) / 2; d = sd * (BAR - .03); f = side(-sd)(m0)
    for i in range(int(round(L / 3))):
        from shapely.geometry import box
        for q in art.parts(g.simplify(.012).intersection(box(i * 3 - u0, -1, i * 3 + 3 - u0, 2))):
            A, B = (m0 + 3 * i, m0 + 3 * i + 3) if sd < 0 else (m1 - 3 * i, m1 - 3 * i - 3); a, b = off(A, d), off(B, d); c = cell('ba', at(m0))
            for t in cdt(q).geoms:
                P = [c.P(a + (b - a) * ((x + u0) / 3 - i), height(A) + (height(B) - height(A)) * ((x + u0) / 3 - i) + y + v) for x, v in t.exterior.coords[:3]]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); P = P if np.dot(n, f) > 0 else P[::-1]; c.m[False].add(P, [f] * 3, rgb(col), [0, 1, 2])


def barriers(a, b):
    """a smooth low wall with painted panels, a slim fence of posts over it, and one unbroken line of neon along the top"""
    for sd in (-1, 1):
        f = side(-sd); g0, g1, n = {}, {}, 0
        for m in np.arange(a, b - 2.9, 3.0):
            c = chapter(m); k = int(m // 3) % 14; col = c[3] if k in (12, 13) else c[2]
            band('ba', m, m + 3, sd * BAR, sd * BAR, .06, 1.02, col, want=f, gloss=.35); band('ba', m, m + 3, sd * (BAR - .012), sd * (BAR - .012), .10, .17, c[3], want=f, far=False); band('ba', m, m + 3, sd * (BAR + .32), sd * (BAR + .32), 0, 1.02, tint(c[2], .8), want=side(sd), far=False); band('ba', m, m + 3, sd * BAR, sd * (BAR + .32), 1.02, 1.02, tint(c[2], 1.25))
        for m in np.arange(math.ceil(a / 42) * 42, b - 42, 42.0):      # a name every other panel, on one side and then the other
            if (int(m // 42) + (sd > 0)) % 2 == 0: c = chapter(m); words(m + 3, m + 15, sd, c[5], c[3] if c[2] != '#f2ece0' else '#b0302c')
        q = [off(m, sd * (BAR + .16)) for m in np.arange(a, b + .1, 3.0)]
        for (p0, p1), m in zip(zip(q, q[1:]), np.arange(a, b, 3.0)): NEON.append((0, chapter(m)[4], WAVE, m * .008, .008, .045, 0, .9, [(*p0, height(m) + 1.13), (*p1, height(m + 3) + 1.13)], m))


def paint(a, b):
    """edge lines, a broken lane line, tyre marks into the bends"""
    up = lambda d: .142 - .012 * min(3.6, abs(d))      # (the drawn road is crowned: 13 cm over its line in the middle, less at the edges)
    w = lambda m0, m1, d0, d1, col='#d8d2c6', **k: band('rd', m0, m1, d0, d1, up(d0), up(d1), col, **k)
    for sd in (-1, 1): w(a, b, sd * (HALF - .40), sd * (HALF - .27), step=3.0)
    for m in np.arange(math.ceil(a / 12) * 12, b - 4, 12.0): w(m, m + 3, -.07, .07); w(m + 6, m + 7.4, -2.6, -2.5); w(m + 6, m + 7.4, 2.5, 2.6)


def ground(a, b, sd, d1, col='#8c7468'):
    """the forecourt's paving from the promenade to d1 m out, in broad bands"""
    for m in np.arange(a, b - 5.9, 6.0):
        for i, (p, q) in enumerate(zip(np.linspace(WALK, d1, 5), np.linspace(WALK, d1, 5)[1:])): band('fl', m, m + 6, sd * p, sd * q, .10, .10, tint(col, (.94, 1.05, .98, 1.08)[(i + int(m // 6)) % 4]), step=6.0)


def build(a, b): pieces.clear(); PIECES.clear(); NEON.clear(); barriers(a, b); paint(a, b); [ground(a, b, sd, 64) for sd in (-1, 1)]; return {f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'): (p.m[False], p.m[True]) for k, p in pieces.items()}
