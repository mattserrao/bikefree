"""What is laid along the ridden line and the shore, as models of their own in pieces of about 90 m: quay walls, the stone walls between the legs, pavements, kerbs, steel barriers, the tunnel. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. [monaco, 27 Dec 2026]"""
import math
import numpy as np
from shapely.geometry import LineString, Point
from shapely.prepared import prep
from .forms import *
from . import land, rd
from .rd import CHICANE, DEVOTE, END, HAIRPIN, MIRABEAU, PORTIER, POOL, RASCASSE, ROAD, S, SQUARE, TABAC, TUN0, TUN1, at, height, off, way
PIECES, pieces = {}, {}
HALF, WALK, BAR = 4.0, 7.0, 5.0      # the carriageway's half width, the pavement's outer edge, the barrier's face, m from the middle
QTOP = .16


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        for f, m in s.m.items():
            if (far if f else near): m.quad(*q, col, glow, gloss)
def cell(kind, p, size=90):
    k = (kind, int(p[0] // size), int(p[1] // size))
    if k not in pieces: pieces[k] = Piece(f'{kind}{k[1]}_{k[2]}'.replace('-', 'n'), (k[1] + .5) * size, (k[2] + .5) * size)
    return pieces[k]
UP = (0, 1, 0)
E3 = lambda v: (v[0], 0, -v[1])


def band(kind, a, b, d0, d1, h0, h1, col, step=3.0, want=UP, **k):
    """a strip along the road from d0 to d1 m right of it, h0 and h1 over the road there (numbers, or functions of the metre giving a height over the sea)"""
    M = np.arange(a, b + .01, step); H = lambda h, m: h(m) if callable(h) else height(m) + h
    for m0, m1 in zip(M, M[1:]):
        c = cell(kind, at(m0)); w = want(m0) if callable(want) else want; col_ = col(m0) if callable(col) else col
        c.look(w, c.P(off(m0, d0), H(h0, m0)), c.P(off(m1, d0), H(h0, m1)), c.P(off(m1, d1), H(h1, m1)), c.P(off(m0, d1), H(h1, m0)), col_, **k)
side = lambda sd: (lambda m: E3(rd.right(m) * sd))
in_tunnel = lambda m: TUN0 <= m <= TUN1


def kerbs():
    """red and white at the inside of every bend, a plain stone kerb elsewhere, a pavement behind"""
    h = np.unwrap(np.arctan2(rd._r[:, 0], rd._r[:, 1])); c = np.gradient(h); c = np.convolve(np.r_[c[-12:], c, c[:12]], np.ones(25) / 25, 'same')[12:-12]
    for m in np.arange(0, END - 3, 3.0):
        i = int(m) % len(c)
        for sd in (-1, 1):
            turn = c[i] * sd > .012; col = (RED_ if int(m / 3) % 2 else WHITE_) if turn else '#cfc8ba'
            if turn: band('kb', m, m + 3, sd * (HALF - .02), sd * (HALF + .46), .05, QTOP + .03, col)      # (the pavements are the avenue's: road.py)


def barriers():
    """three rails of steel on posts on both sides, fencing over them where the stands are"""
    for m in np.arange(0, END - 3, 3.0):
        if in_tunnel(m): continue
        for sd in (-1, 1):
            f = side(-sd)
            for y0, y1 in ((.32, .60), (.68, .96), (1.04, 1.30)):
                band('ba', m, m + 3, sd * BAR, sd * BAR, y0, y1, '#aab3b8', want=f, gloss=.45, far=y0 > .9); band('ba', m, m + 3, sd * (BAR + .1), sd * (BAR + .1), y0, y1, '#aab2b6', want=side(sd), far=False)
            band('ba', m, m + 3, sd * BAR, sd * (BAR + .1), 1.30, 1.30, '#c4ccd0', far=False); band('ba', m, m + 3, sd * BAR, sd * BAR, .32, 1.30, '#a4adb2', want=f, near=False)
            c = cell('ba', at(m)); p = off(m, sd * (BAR + .18)); x, y, z = c.P(p, height(m)); c.m[False].box(x, y, z, .14, 1.32, .14, '#7f888c')


def wall(kind, a, b, d, top, foot, sd, col='#c9b796', cope=.55, step=3.0, parapet=.95):
    """a wall that holds the ground up: courses of pale stone, a parapet with a coping. sd: the way its face looks (1 right). top, foot: heights over the sea by the metre"""
    T = lambda e: (lambda m: top(m) + e); f = side(sd)
    lv = [0, .34, .67, 1]; F = lambda k: (lambda m: foot(m) + (top(m) - foot(m)) * k)
    for i, (k0, k1) in enumerate(zip(lv, lv[1:])): band(kind, a, b, d, d, F(k0), F(k1), tint(col, .84 + .08 * i), want=f, step=step)
    band(kind, a, b, d + sd * .12, d + sd * .12, T(-.05), T(.16), '#e2d6bd', want=f, step=step); band(kind, a, b, d, d + sd * .12, T(.16), T(.16), '#e2d6bd', step=step, far=False)
    band(kind, a, b, d - sd * .06, d - sd * .06, T(.1), T(parapet), tint(col, 1.06), want=f, step=step); band(kind, a, b, d - sd * .36, d - sd * .36, T(0), T(parapet), tint(col, 1.0), want=side(-sd), step=step); band(kind, a, b, d - sd * cope, d + sd * .1, T(parapet), T(parapet), '#e9dfca', step=step)


def walls():
    low = lambda m: 2.6
    wall('wl', DEVOTE + 24, 662, land.WALL, height, low, 1)      # the climb over the harbour street
    # beside the hairpin the upper leg stands on a wall whose foot is the lower leg's own ground
    lower = lambda m: min(height(m) - .2, height(_near(m, 1262, 1345)) - .5)
    wall('wl', MIRABEAU + 52, HAIRPIN - 30, -5.6 if _side(MIRABEAU + 90, 1300) < 0 else 5.6, height, lower, _side(MIRABEAU + 90, 1300), step=2.0)
def _near(m, a, b): p = at(m); k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.hypot(*(rd.L[k] - p).T))]])
def _side(m, other): return 1 if float((at(_near(m, other - 40, other + 40)) - at(m)) @ rd.right(m)) > 0 else -1


def quays():
    """the wall at every shore a rider can see: pale stone, a dark line of the tide, a coping"""
    near = prep(ROAD.buffer(620)); keep = ROAD.buffer(5.8); n = 0
    for g in getattr(land.SEA, 'geoms', [land.SEA]):
        for ring in [g.exterior, *g.interiors]:
            q = list(ring.simplify(.3).coords); P = []
            for a, b in zip(q, q[1:]): k = max(1, math.ceil(math.dist(a, b) / 12)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P.append(P[0])
            for a, b in zip(P, P[1:]):
                mid = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if not near.contains(mid) or keep.contains(mid) or mid.y > 640 or mid.x > 640: continue
                a, b = np.array(a), np.array(b); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); o = np.array((u[1], -u[0])); o = o if g.contains(Point(*((a + b) / 2 + o * .4))) else -o; c = cell('qu', (a + b) / 2); w = E3(o); t = 3.42; W = lambda p, d, h: c.P(p + o * d, h); n += 1
                c.look(w, W(a, 0, -1.4), W(b, 0, -1.4), W(b, 0, .5), W(a, 0, .5), '#5d6a58'); c.look(w, W(a, 0, .5), W(b, 0, .5), W(b, 0, t - .3), W(a, 0, t - .3), '#c4b698'); c.look(w, W(a, .14, t - .32), W(b, .14, t - .32), W(b, .14, t), W(a, .14, t), '#e6dcc6'); c.look(UP, W(a, .14, t), W(b, .14, t), W(b, -.9, t), W(a, -.9, t), '#ddd2bb'); c.look(tuple(-np.array(w)), W(a, -.9, t - .5), W(b, -.9, t - .5), W(b, -.9, t), W(a, -.9, t), '#cdbfa2', far=False)
    return n


def tunnel():
    """the road under the hotel: a lined wall on the land side, columns and a parapet to the sea, two rows of lamps"""
    a, b, H = TUN0, TUN1, 5.6; R, Lf = 6.0, -6.0; roof = lambda m: height(m) + H; DEEP = 15
    band('tu', a, b, R, R, 0, 1.1, '#5f6468', want=side(-1)); band('tu', a, b, R, R, 1.1, 3.4, '#d9d3c4', want=side(-1), gloss=.12); band('tu', a, b, R, R, 3.4, H, '#a59c8a', want=side(-1)); band('tu', a, b, R - .03, R - .03, 1.05, 1.25, RED_, want=side(-1))
    band('tu', a, b, Lf - .9, R, H, H, '#8f887b', want=(0, -1, 0)); band('tu', a, b, Lf, Lf, 0, 1.0, '#cfc7b6', want=side(1)); band('tu', a, b, Lf - .4, Lf - .4, -1.8, 1.0, '#c4b698', want=side(-1)); band('tu', a, b, Lf - .4, Lf, 1.0, 1.0, '#e6dcc6')
    band('tu', a, b, Lf - .9, Lf - .9, H, H + 1.3, '#efe9dc', want=side(-1)); band('tu', a, b, Lf - .9, R + DEEP, H + 1.0, H + 1.0, '#c9bba0')
    for m in np.arange(a + 3, b - 1, 6.0):
        c = cell('tu', at(m)); u = way(m); yaw = math.atan2(u[1], u[0])
        for M_ in c.m.values(): x, y, z = c.P(off(m, Lf - .2), height(m) + 1.0); M_.box(x, y, z, .75, H - 1.0, .6, '#e2dac8', yaw=yaw)
        for d in (-2.4, 2.4): x, y, z = c.P(off(m, d), height(m) + H - .16); c.m[False].box(x, y, z, 2.4, .14, .34, '#ffe2b0', yaw=yaw, glow=1); c.m[True].box(x, y, z, 2.4, .14, .34, '#ffe2b0', yaw=yaw, glow=1)
    for m, sg in ((a, -1), (b, 1)):      # the mouths: a stone face over and beside the road
        c = cell('tu', at(m)); u = way(m) * sg; w = E3(u); h = height(m); Q = lambda d0, d1, y0, y1, col: c.look(w, c.P(off(m, d0), h + y0), c.P(off(m, d1), h + y0), c.P(off(m, d1), h + y1), c.P(off(m, d0), h + y1), col)
        Q(Lf - .9, R + DEEP, H, H + 1.9, '#e9dfca'); Q(R, R + DEEP, -.5, H, '#d3c6aa'); Q(Lf - .9, Lf, 0, H, '#d3c6aa'); Q(Lf - .9, R + .6, H - .02, H + .35, RED_)
    band('tu', a, b, R + DEEP, R + DEEP, H - 4, H + 1.0, '#c4b698', want=side(1), near=False)


def build():
    kerbs(); barriers(); walls(); n = quays(); tunnel(); A = {}
    for k, p in pieces.items(): name = f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'); A[name] = (p.m[False], p.m[True])
    print('  pieces', len(A), 'quay walls', n, 'corners', sum(len(a.V) for a, _ in A.values()), 'far', sum(len(b.V) for _, b in A.values())); return A
