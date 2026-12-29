"""What is laid along the ridden line, as models of their own in squares of 160 m: the start straight's one broad asphalt with the pit lane, kerbs, gravel beds, steel rails, white lines. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. [monza, 28 Dec 2026, after lasvegas's]"""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from .forms import *
from . import plan, rd, way as W
from .rd import END, at, height, off, right, way
PIECES, pieces = {}, {}
UP = (0, 1, 0); E3 = lambda v: (v[0], 0, -v[1]); side = lambda sd: (lambda m: E3(right(m) * sd)); T = W.m
TAR = '#5a5752'


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: M(1), True: M(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
def cell(kind, p, size=160):
    k = (kind, int(p[0] // size), int(p[1] // size))
    if k not in pieces: pieces[k] = Piece(f'{kind}{k[1]}_{k[2]}'.replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]
def band(kind, a, b, d0, d1, h0, h1, col, step=3.0, want=UP, **k):
    n = max(1, round((b - a) / step)); X = np.linspace(a, b, n + 1); H = lambda h, m: h(m) if callable(h) else height(m) + h; D = lambda d, m: d(m) if callable(d) else d
    for m0, m1 in zip(X, X[1:]):
        c = cell(kind, at(m0)); w = want(m0) if callable(want) else want
        c.look(w, c.P(off(m0, D(d0, m0)), H(h0, m0)), c.P(off(m1, D(d0, m1)), H(h0, m1)), c.P(off(m1, D(d1, m1)), H(h1, m1)), c.P(off(m0, D(d1, m0)), H(h1, m0)), col(m0) if callable(col) else col, **k)


# ---- where the two rounds of the start straight run side by side: for each metre of the left lane, the metre of the right lane beside it and how far off it lies
_R = np.arange(T(5150), T(6260), 1.0); _RP = np.array([at(m) for m in _R])
def beside(m): p = at(m); d = np.hypot(*(_RP - p).T); i = int(np.argmin(d)); return float(_R[i]), float(d[i])
LEFT = np.arange(T(9470), END + T(330), 4.0)      # (over the line: metres past END belong to the next lap)
GAP = np.array([beside(m)[1] for m in LEFT])
def straight():
    """the broad asphalt between the two lanes, as far as they lie near each other, and the strips outside them; the pit lane to the right"""
    up = -.015
    for m0, m1, g0, g1 in zip(LEFT, LEFT[1:], GAP, GAP[1:]):
        if max(g0, g1) > 19.5: continue
        r0, r1 = beside(m0)[0], beside(m1)[0]; a, b, c, d = off(m0, 3.36), off(m1, 3.36), off(r1, -3.36), off(r0, -3.36); q = cell('fl', a)
        q.look(UP, q.P(a, height(m0) + up), q.P(b, height(m1) + up), q.P(c, height(r1) + up), q.P(d, height(r0) + up), tint(TAR, (1.0, .97, 1.02)[int(m0 // 24) % 3]))
    grow = lambda a, b, w: (lambda m: 3.36 + w * max(0, min(1, (m - a) / 40, (b - m) / 40)))
    a, b = T(9600), END + T(215); f = grow(a, b, 2.4); band('fl', a, b, lambda m: -3.36, lambda m: -f(m), up, up - .02, TAR, 4)
    a, b = T(5400), T(5990); f = grow(a, b, 9.2); band('fl', a, b, lambda m: 3.36, lambda m: f(m), up, up - .02, tint(TAR, 1.04), 4)
    for m in np.arange(T(5440), T(5950), 12.0): band('rd', m, m + 6, 5.55, 5.69, .012, .012, '#d8d4c8', 6)      # the pit lane's line
def paint():
    """edge lines out in the park, the start line and an old worn grid"""
    crown = lambda d: .02 - .012 * min(3.45, abs(d)); w = lambda a, b, d0, d1, col='#cfcabc', step=4, e=0: band('rd', a, b, d0, d1, crown(d0) + e, crown(d1) + e, col, step)
    for a, b in ((T(330), T(6012)), (T(7236), T(8232)), (T(9334), T(9480))):
        for sd in (-1, 1): w(a, b, sd * 3.18, sd * 3.06)
    for k in range(2):
        for j in range(13): w(END - 1 + .5 * k, END - .5 + .5 * k, -3.25 + .5 * j, -2.75 + .5 * j, '#dcd8cc' if (j + k) % 2 else '#26282a', .5)
    for i, m in enumerate(np.arange(END - 7, END - 90, -8.0)): p, q = (.5, 2.7) if i % 2 else (-2.7, -.5); w(m - .16, m, p, q, '#b8b4a8', .16); [w(m - 1.5, m - .16, z, z + .12, '#b8b4a8', 1.4) for z in (p, q - .12)]


_c = gaussian_filter1d(rd._c, 9, mode='wrap'); turn = lambda m: float(_c[int(m) % len(_c)])
def kerbs():
    """worn kerbs of red and white at the inside of the road circuit's bends and at their way out, green behind them"""
    for a, b, sd in ((T(985), T(1150), 1), (T(1225), T(1330), 1), (T(1360), T(1450), -1), (T(2105), T(2215), 1), (T(2235), T(2300), -1), (T(2468), T(2560), 1), (T(2565), T(2640), -1), (T(3595), T(3705), -1), (T(3715), T(3790), 1), (T(4745), T(4850), 1), (T(4930), T(5110), 1), (T(5130), T(5230), -1)):
        n = round((b - a) / 1.6); X = np.linspace(a, b, n + 1); f = lambda m: max(0, min(1, (m - a) / 9, (b - m) / 9))
        for i, (p, q) in enumerate(zip(X, X[1:])):
            col = tint(('#b8402e', '#e6dfcf')[i % 2], (.94, 1.0, .88, .97)[i % 4]); band('kb', p, q, sd * 3.35, lambda m: sd * (3.35 + 1.05 * f(m)), -.005, lambda m: height(m) + .075 * f(m) - .02, col, 1.7); band('kb', p, q, lambda m: sd * (3.35 + 1.05 * f(m)), lambda m: sd * (3.35 + 1.05 * f(m)), lambda m: height(m) + .075 * f(m) - .02, -.12, tint(col, .7), 1.7, want=side(sd), far=False)
        band('kb', a, b, lambda m: sd * (3.35 + 1.05 * f(m)), lambda m: sd * (3.35 + 2.35 * f(m)), -.03, -.075, '#55704a', 4)
def gravel():
    """the gravel beds outside the fast bends, raked in long lines, their edge soft with grass"""
    for a, b, sd, d0, d1 in ((T(2120), T(2330), -1, 8.5, 21), (T(2470), T(2680), -1, 8, 22), (T(3560), T(3760), 1, 8, 19), (T(4740), T(5060), -1, 9, 26)):
        n = round((b - a) / 7); X = np.linspace(a, b, n + 1); f = lambda m: math.sin(math.pi * max(0, min(1, (m - a) / (b - a)))) ** .42
        for r in range(5):
            u, v = r / 5, (r + 1) / 5; D = lambda t: (lambda m: sd * (d0 + (d1 - d0) * t * f(m) + .5 * math.sin(m / 6 + t * 4) * (0 < t < 1 or t == 1)))
            for p, q in zip(X, X[1:]): band('fl', p, q, D(u), D(v), lambda m: G(m, D(u)(m)), lambda m: G(m, D(v)(m)), tint('#c9b48c', (.95, 1.03, .98, 1.05, .93)[r]), 7)
def G(m, d):
    from . import ground; return max(ground.ground(*off(m, d)), height(m) - .42) + .10
RAILS = [(T(860), T(1500), -1, 9.5), (T(2090), T(2420), -1, 23.5), (T(2440), T(2760), -1, 24.5), (T(3540), T(3800), 1, 21.5), (T(4700), T(5240), -1, 28.5), (T(1500), T(1640), 1, 9.0), (T(30), T(330), -1, 8.4), (T(9560), T(9930), -1, 8.4)]
def rails():
    """steel rails in two rows on posts, where the bends throw outwards"""
    for a, b, sd, d in RAILS:
        n = round((b - a) / 4); X = np.linspace(a, b, n + 1); e = lambda m: 1.6 * max(0, 1 - min(m - a, b - m) / 16)
        for i, (p, q) in enumerate(zip(X, X[1:])):
            D = lambda m: sd * (d + e(m)); g = lambda m: G(m, D(m)) - .1; c = cell('ra', at(p)); f = side(-sd)
            for y in (.30, .74):
                tone = tint('#a9aeb0', (.94, 1.0, .97)[i % 3])
                for h0, h1, o0, o1, k in ((0, .11, 0, -.07, 1.0), (.11, .17, -.07, -.07, .84), (.17, .28, -.07, 0, 1.08)): band('ra', p, q, lambda m: D(m) + sd * o0, lambda m: D(m) + sd * o1, lambda m: g(m) + y + h0, lambda m: g(m) + y + h1, tint(tone, k), 4, want=f, far=y > .5 and k == 1.0 or k == .84)
                band('ra', p, q, D, D, lambda m: g(m) + y, lambda m: g(m) + y + .28, tint(tone, .66), 4, want=side(sd), far=False)
            x = off(p, D(p) + sd * .09); o = c.P(x, G(p, D(p)) - .5); [mm.box(o[0], o[1], o[2], .12, 1.55, .12, '#8a8f90') for k, mm in c.m.items() if not k]
def build(): pieces.clear(); PIECES.clear(); straight(); paint(); kerbs(); gravel(); rails(); return {f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'): (p.m[False], p.m[True]) for k, p in pieces.items()}
