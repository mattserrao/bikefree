"""What is laid along the ridden line and the shore, as models of their own in pieces of about 90 m: quay walls, the stone walls between the legs, pavements, kerbs, steel barriers, the tunnel. A piece keeps the compass: x east, z south, y the height over the sea; PIECES says where each stands. [monaco, 27 Dec 2026]"""
import math
import numpy as np
from shapely.geometry import LineString, Point
from shapely.prepared import prep
from .forms import *
from .forms import tint
from . import land, rd
from .rd import CHICANE, DEVOTE, END, HAIRPIN, MIRABEAU, PORTIER, POOL, RASCASSE, ROAD, S, SQUARE, TABAC, TUN0, TUN1, at, height, off, way
PIECES, pieces = {}, {}
HALF, WALK, BAR = 4.0, 7.0, 5.0      # the carriageway's half width, the pavement's outer edge, the barrier's face, m from the middle
QTOP = .16


class Piece:
    def __init__(s, name, x, y): s.o = np.array((x, y)); s.m = {False: V(1), True: V(1)}; PIECES[name] = (x, y); s.stone = .05 if name[:2] in ('wl', 'qu') else 0      # (upright faces of these are cut stone: js/world/toolbox/materials/kit-stone.js)
    def P(s, p, h): return (p[0] - s.o[0], h, -(p[1] - s.o[1]))
    def look(s, want, a, b, c, d, col, glow=0, gloss=0, near=True, far=True):      # a face that looks the way it should, however its corners were named
        n = np.cross(np.subtract(b, a), np.subtract(d, a)); q = (a, b, c, d) if float(np.dot(n, want)) >= 0 else (b, a, d, c)
        gloss = gloss or (0 if glow else s.stone if abs(want[1]) < .5 else 0)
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


def arches(kind, a, b, d, sd, top, foot, gap=7.0, rich=False):
    """blind arches along a tall wall: deep shade behind a ring of dressed stones, bougainvillea over the coping; rich: laid stone between them, pilasters, lamps and potted trees in the niches"""
    m, i = a + 3, 0; R = np.random.default_rng(int(a)); out = lambda m0: rd.right(m0) * sd
    while m < b - 3:
        h = top(m) - foot(m) - 1.0; i += 1; r = 1.9; u = way(m); m0 = m; m += gap
        if h < 4.6: continue
        y0 = foot(m0) + (.05 if rich else 1.05); ys = y0 + min(h - 2.9 + (1 if rich else 0), 5.2); c = cell(kind, at(m0)); q = off(m0, d); rt = out(m0); w = (rt[0], 0, -rt[1]); P = lambda x, y, o: c.P(q + u * x + rt * o, y)
        T = np.linspace(0, math.pi, 13); ring = [(-r, y0)] + [(-r * math.cos(t), ys + r * math.sin(t)) for t in T] + [(r, y0)]
        for (x0, v0), (x1, v1) in zip(ring, ring[1:]):      # shade in the arch, darker towards its head
            for o, col, k in ((.045, '#6d6049', 1), (.055, '#4c4334', .82)): c.look(w, P(x0 * k, max(y0, v0 - (1 - k) * r), o), P(x1 * k, max(y0, v1 - (1 - k) * r), o), P(0, max(y0, min(v1, ys)), o), P(0, max(y0, min(v0, ys)), o), col, far=False)
        for j in range(13):      # the ring, stone by stone
            t0, t1 = j / 13 * math.pi + .012, (j + 1) / 13 * math.pi - .012; o = .16 if j == 6 else .10; r1 = r * (1.30 if j == 6 else 1.20); F = [(-r * math.cos(t0), ys + r * math.sin(t0)), (-r * math.cos(t1), ys + r * math.sin(t1)), (-r1 * math.cos(t1), ys + r1 * math.sin(t1)), (-r1 * math.cos(t0), ys + r1 * math.sin(t0))]; c.look(w, *[P(x, y, o) for x, y in F], tint('#eadfc8', .92 + .12 * R.random()))
        for s in (-1, 1): [c.look(w, P(s * r, y, .10), P(s * (r * 1.20), y, .10), P(s * (r * 1.20), min(ys, y + .56), .10), P(s * r, min(ys, y + .56), .10), tint('#eadfc8', .9 + .12 * R.random())) for y in np.arange(y0, ys - .05, .6)]
        if rich:
            X, Y, Z = P(0, y0, .75); M_ = c.m[False]
            if i % 2: M_.lathe(X, Y, Z, [(.34, 0), (.48, .62), (.52, .66)], 9, '#b8623a'); M_.lathe(X, Y + .6, Z, [(.06, 0), (.05, 1.2)], 5, '#7a5a40'); mound(M_, X, Y + 2.2, Z, .72, 24)
            else: M_.box(X, Y + 2.9, Z, .10, .5, .10, '#2f4a42'); M_.lathe(X, Y + 3.0, Z, [(.12, 0), (.22, .14), (.22, .5), (.05, .62)], 7, '#ffe0a8', .95); M_.box(X, Y, Z, 1.9, .10, .55, '#8a6a48'); M_.box(X, Y + .1, Z, 1.8, .34, .45, '#a5825a')
            for s in (-1, 1):
                x = s * gap / 2; F = lambda y1, y2, ww, o, col: c.look(w, P(x - ww, y1, o), P(x + ww, y1, o), P(x + ww, y2, o), P(x - ww, y2, o), col); F(foot(m0), top(m0) - .1, .42, .14, '#dccba6'); F(foot(m0), foot(m0) + .7, .55, .18, '#c4b088'); F(top(m0) - .9, top(m0) - .1, .55, .18, '#eadfc8')
        if i % 3 == 0 or rich: from .dress import plant; plant(f'gd_fall{i % 3}', q + u * (gap / 2 if rich else 0) + rt * .12, rt, top(m0) + .30)      # a fall of bougainvillea over the coping
def _p(c, p, h): return c.P(p, h)


def walls():
    low = lambda m: 2.6
    wall('wl', DEVOTE + 24, 662, land.WALL, height, low, 1); arches('wl', DEVOTE + 24, 662, land.WALL, 1, height, lambda m: 3.4, 9)      # the climb over the harbour street
    # beside the hairpin the upper leg stands on a planted terrace, held up by a wall along the lower leg's own pavement
    a, b = HAIRPIN + 14, HAIRPIN + 112; sd = _side((a + b) / 2, 1180); up = lambda m: _near(m, MIRABEAU + 24, HAIRPIN - 12); top = lambda m: max(height(m) + .3, height(up(m)) - .15); wall('wl', a, b, sd * 6.1, top, lambda m: height(m) - 1.0, -sd, step=2.0); arches('wl', a, b, sd * 6.1, -sd, top, height, 7.6, True)
    for m in np.arange(a, b - 1.9, 2.0):
        c = cell('wl', at(m)); P = [off(m, sd * 6.1), off(m + 2, sd * 6.1)]; Q = [at(up(q)) + (p - at(up(q))) / np.hypot(*(p - at(up(q)))) * 5.4 for q, p in zip((m, m + 2), P)]
        if np.hypot(*(P[0] - at(up(m)))) > 5.6: c.look(UP, c.P(P[0], top(m)), c.P(P[1], top(m + 2)), c.P(Q[1], height(up(m + 2)) + .1), c.P(Q[0], height(up(m)) + .1), '#7d8a4e')


def ramparts():
    """the old wall along the Rock's rim: cut stone with a coping and battlements, a round watch turret at every corner, lamps behind it"""
    from . import rock
    P, N, u = rock.rim(); B = rock.back(u); top = rock.crest(u); n = len(P); q = lambda i, e: P[i] + N[i] * (B[i] + e)
    for i in range(0, n - 1):
        c = cell('wl', P[i]); w = E3(-N[i]); h0, h1 = top[i], top[i + 1]; a, b, a2, b2 = q(i, .9), q(i + 1, .9), q(i, 2.0), q(i + 1, 2.0); F = lambda p0, p1, y0, y1, z0, z1, col, want: c.look(want, c.P(p0, y0), c.P(p1, y1), c.P(p1, z1), c.P(p0, z0), col)
        F(a, b, h0 - 5, h1 - 5, h0 + 3.4, h1 + 3.4, '#d9c6a0', w); F(a2, b2, h0 - 1, h1 - 1, h0 + 3.4, h1 + 3.4, '#cbb891', tuple(-np.array(w))); c.look(UP, c.P(a, h0 + 3.4), c.P(b, h1 + 3.4), c.P(b2, h1 + 3.4), c.P(a2, h0 + 3.4), '#eadfc6'); e, e1 = q(i, .78), q(i + 1, .78); F(e, e1, h0 + 2.2, h1 + 2.2, h0 + 2.7, h1 + 2.7, '#eadfc6', w)
        t = b - a; yaw = math.atan2(t[1], t[0])
        for k in (.25, .75): X, Y, Z = c.P(q(i, 1.45) + t * k, h0 + (h1 - h0) * k + 3.4); [M_.box(X, Y, Z, 1.35, 1.25, 1.1, '#e0cfa8', yaw=yaw) for M_ in c.m.values()]
    for i in range(6, n - 4, 21):
        c = cell('wl', P[i]); X, Y, Z = c.P(q(i, .4), top[i])
        for f, M_ in c.m.items(): M_.lathe(X, Y - 2.2, Z, [(.2, -2.2), (1.9, 0), (1.9, 6.6), (2.3, 6.9), (2.3, 7.5), (.1, 10.4)], 7 if f else 12, '#e0cfa8'); M_.lathe(X, Y + 2.9, Z, [(1.95, 0), (1.95, 1.1)], 7 if f else 12, '#f0c070', .8)


def floors():
    """pale paving over every quay and mole a rider looks at"""
    from shapely import constrained_delaunay_triangles as cdt
    from shapely.geometry import box
    from shapely.ops import unary_union
    A = unary_union([box(-330, -480, 250, 75), box(-330, 40, 420, 150), box(95, -110, 215, 95), box(160, -470, 640, 75)]).intersection(box(-330, -480, 640, 150)); A = A.difference(unary_union([land.SEA.buffer(.6), ROAD.buffer(6.9), land.ROCK.buffer(4), rd.strip(DEVOTE - 24, 720, -200, 9), rd.strip(TUN0, TUN1, -7, 40)])); k = 0
    for i in range(-4, 8):
        for j in range(-6, 2):
            q = A.intersection(box(i * 90, j * 90, i * 90 + 90, j * 90 + 90))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type != 'Polygon' or g.area < 12: continue
                g = g.simplify(.3); c = cell('fl', g.representative_point().coords[0])
                for t in cdt(g).geoms:
                    p = [np.array(v) for v in t.exterior.coords[:3]]; h = [3.41 if v[0] > -262 else max(3.41, land.ground(*v) + .12) for v in p]; cr = (p[1] - p[0])[0] * (p[2] - p[0])[1] - (p[1] - p[0])[1] * (p[2] - p[0])[0]; o = (0, 1, 2) if cr > 0 else (0, 2, 1); k += 1
                    for m in c.m.values(): m.add([c.P(p[n], h[n]) for n in o], [(0, 1, 0)] * 3, rgb('#cdbfa4'), [0, 1, 2], 0, .16)      # (.16: laid in slabs, kit-stone.js)
    print('  floor pieces', k)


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
    band('tu', a, b, R, R, 0, 1.1, '#5f6468', want=side(-1)); band('tu', a, b, R, R, 1.1, 3.4, '#d9d3c4', want=side(-1), glow=.07); band('tu', a, b, R, R, 3.4, H, '#b5aa94', want=side(-1), glow=.06); band('tu', a, b, R - .03, R - .03, 1.05, 1.25, RED_, want=side(-1))
    band('tu', a, b, Lf - .9, R, H, H, '#a0957f', want=(0, -1, 0), glow=.05); band('tu', a, b, Lf, Lf, 0, .5, '#cfc7b6', want=side(1)); band('tu', a, b, Lf - .4, Lf - .4, -1.8, .5, '#c4b698', want=side(-1)); band('tu', a, b, Lf - .4, Lf, .5, .5, '#e6dcc6'); [band('tu', a, b, Lf - .2, Lf - .2, y, y + .06, '#c9d2d6', want=side(1), gloss=.4) for y in (.72, .98)]      # (a low wall under two rails: the sea shows over it)
    band('tu', a, b, Lf - .9, Lf - .9, H, H + 1.3, '#efe9dc', want=side(-1)); band('tu', a, b, Lf - .9, R + DEEP, H + 1.0, H + 1.0, '#c9bba0')
    for m in np.arange(a + 3, b - 1, 6.0):
        c = cell('tu', at(m)); u = way(m); yaw = math.atan2(u[1], u[0])
        for M_ in c.m.values(): x, y, z = c.P(off(m, Lf - .2), height(m) + .5); M_.box(x, y, z, .75, H - .5, .6, '#e2dac8', yaw=yaw)
        for d in (-2.4, 2.4): x, y, z = c.P(off(m, d), height(m) + H - .16); c.m[False].box(x, y, z, 2.4, .14, .34, '#ffe2b0', yaw=yaw, glow=1); c.m[True].box(x, y, z, 2.4, .14, .34, '#ffe2b0', yaw=yaw, glow=1)
    for m, sg in ((a, -1), (b, 1)):      # the mouths: a stone face over and beside the road
        c = cell('tu', at(m)); u = way(m) * sg; w = E3(u); h = height(m); Q = lambda d0, d1, y0, y1, col, g=0: c.look(w, c.P(off(m, d0), h + y0), c.P(off(m, d1), h + y0), c.P(off(m, d1), h + y1), c.P(off(m, d0), h + y1), col, 0, g)
        Q(Lf - .9, R + DEEP, H, H + 1.9, '#e9dfca'); Q(R, R + DEEP, -.5, H, '#d3c6aa', .05); Q(Lf - .9, Lf, 0, H, '#d3c6aa', .05); Q(Lf - .9, R + .6, H - .02, H + .35, RED_)
    from . import art; from .forms import weld      # over the way in, on the land side: a painted wall, the sun going down behind the sails
    u = way(a); w = E3(-u); c = cell('tu', at(a)); k = 4.2; L = 3.2; B_ = {}
    for f, ms in ((.02, [c.m[False]]), (.05, [c.m[True]])):
        B_ = {}
        for _, col, _, t in art.cells(art.flatten(L, art.H, art.sunset(L), f / 3), L, 20):
            P = [c.P(off(a, R + .8 + u_ * k) - u * .06, height(a) + .55 + v * k) for u_, v in t]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); B_.setdefault(col, []).append(P if float(np.dot(n, w)) >= 0 else [P[0], P[2], P[1]])
        for col, T in B_.items(): [weld(m_, T, w, col, .10) for m_ in ms]
    top = lambda m: height(m) + 13.5; wall('wl', b - 9, b + 40, 22.5, top, lambda m: height(m) - .6, -1); arches('wl', b - 5, b + 40, 22.5, -1, top, lambda m: height(m), 7.6, True)      # before the rock at the way out: cut stone with niches, bougainvillea over it
    band('tu', a, b, R + DEEP, R + DEEP, H - 4, H + 1.0, '#c4b698', want=side(1), near=False)


def build():
    kerbs(); barriers(); walls(); ramparts(); floors(); n = quays(); tunnel(); from . import dress; dress.dress(__import__('sys').modules[__name__]); A = {}
    for k, p in pieces.items(): name = f'{k[0]}{k[1]}_{k[2]}'.replace('-', 'n'); A[name] = (p.m[False], p.m[True])
    print('  pieces', len(A), 'quay walls', n, 'corners', sum(len(a.V) for a, _ in A.values()), 'far', sum(len(b.V) for _, b in A.values())); return A
