"""What tells the chapters of the lap apart at arm's length: painted panels on the barriers with the names of the bends, flower boxes on the rail, lines, grid boxes, crossings and tyre marks on the road, a hanging garden beside the Casino. Every name is the place's own or the invented race's. [monaco, 27 Dec 2026, after the review]"""
import math
import numpy as np
from shapely.geometry import Point, Polygon
from . import land, rd
from .rd import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, POOL, PORTIER, RASCASSE, ROAD, SQUARE, TABAC, TUN0, TUN1, at, height, off, way
from .forms import *
from .forms import tint, rgb
PLANTS = []      # what grows is a model of its own, set down many times: [asset, east, north, the way it looks (east, north), height]
def plant(a, p, f, y): PLANTS.append([a, *(round(float(v), 2) for v in (*p, *f)), round(float(y), 2)])

RED_, WHITE_ = '#c8202c', '#f7f5f0'
# from, to, name on the panels, its ground, its letters, two colours between the names
PARTS = [(0, DEVOTE + 30, 'CRITERIUM DU ROCHER', RED_, WHITE_, (WHITE_, RED_)), (DEVOTE + 30, 690, 'BEAU RIVAGE', '#f3e6c8', '#a8202a', ('#f3e6c8', '#c98f3c')), (690, 1000, 'CASINO', '#1f4a3c', '#e6c36a', ('#1f4a3c', '#e6c36a')), (1000, HAIRPIN - 40, 'MIRABEAU', '#f7f5f0', '#24508a', ('#24508a', WHITE_)), (HAIRPIN - 40, 1345, 'CRITERIUM DU ROCHER', RED_, WHITE_, (RED_, WHITE_)),
         (1345, TUN0, 'PORTIER', '#2f7f9c', WHITE_, ('#2f7f9c', '#f3e6c8')), (TUN1, 2310, 'LE PORT', '#1e3354', WHITE_, ('#1e3354', '#e8e2d2')), (2310, 2450, 'TABAC', '#e2a63c', '#3a2418', ('#e2a63c', '#f3e6c8')), (2450, 2850, 'PISCINE', '#2fa6b8', WHITE_, ('#2fa6b8', WHITE_)), (2850, 3020, 'LA RASCASSE', '#e8c33c', '#a8202a', ('#e8c33c', RED_)), (3020, END, 'CRITERIUM DU ROCHER', RED_, WHITE_, (WHITE_, RED_))]


def poster(W, m0, L, sd, shapes, y=.24, d=None):
    """painted shapes on the barrier over L metres from m0, read from the road, all in one plane; far off its large shapes only"""
    from . import art
    d = sd * (W.BAR - .025) if d is None else d; f = W.side(-sd)(m0 + L / 2); keep = [(g, c) for i, (g, c) in enumerate(shapes) if i == 0 or g.area > 1.1]
    def on(u, v):      # (on the panel's own straight pieces, or a bend swallows letters)
        e = m0 + (L - u if sd > 0 else u); k0 = m0 + 3 * min(round(L / 3) - 1, max(0, int((e - m0) / 3))); t = (e - k0) / 3; A, B = off(k0, d), off(k0 + 3, d); return A + (B - A) * t, height(k0) * (1 - t) + height(k0 + 3) * t + y + v
    for far, S in ((False, shapes), (True, keep)):
        B_ = {}
        for i, col, _, t in art.cells(art.flatten(L, art.H, S, .011 if not far else .04), L):
            um = i * 3 + 1.5; c = W.cell('ba', at(m0 + (L - um if sd > 0 else um))); P = [c.P(*on(min(max(u, i * 3 + 1e-4), i * 3 + 2.9999), v)) for u, v in t]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); B_.setdefault((id(c), col), (c, []))[1].append(P if float(np.dot(n, f)) >= 0 else [P[0], P[2], P[1]])
        for (_, col), (c, T) in B_.items(): weld(c.m[far], T, f, col)


def panels(W):
    """24 m by 24 m along both rails: the bend's name or a sponsor, then an old poster or bikefree's own board, then bare steel with a flower box"""
    from . import art
    n = 0; used = {-1: set(), 1: set()}; hang = lambda m, L, sd, S: (poster(W, m, L, sd, S), used[sd].update(range(round(m / 3), round((m + L) / 3))))
    for part, (a, b, words, ground, ink, (c0, c1)) in enumerate(PARTS):
        G = int((b - a) // 24); step = (b - a) / max(1, G)
        for i in range(G):
            for sd in (-1, 1):
                m = 3 * round((a + i * step + (0 if sd > 0 else 9)) / 3); w = 12 if len(words) > 12 else 9; q = i * 2 + (sd > 0) + part
                if m + 24 > b: continue
                hang(m, w, sd, art.name(words, w, ground, ink) if (i + (sd > 0)) % 2 == 0 else art.sponsor(q // 2 + part, w)); n += 1
                e = m + w; kind = q % 4
                if kind == 3: hang(e, 6, sd, art.bikefree(6)); e += 6
                elif w == 9: hang(e, 6, sd, art.POSTERS[(q + part) % len(art.POSTERS)](6)); e += 6
                else: hang(e, 3, sd, art.POSTERS[(q + part) % len(art.POSTERS)](3)); e += 3
                box(W, e + 1.5, sd, n); used[sd].add(round(e / 3))
                if e + 6 <= m + 24: hang(e + 3, 3, sd, [art.chequer(3), art.speed(3, ground, ink, c1), art.speed(3, c0, c1, ink)][q % 3])
    for sd in (-1, 1):      # long bare stretches between the parts: another poster or a sponsor, steel to both sides
        k, K = 1, int((END - 4) // 3)
        while k < K:
            r = k
            while r < K and r not in used[sd] and not W.in_tunnel(r * 3 - 3) and not W.in_tunnel(r * 3 + 6): r += 1
            if r - k >= 5: L = 9 if r - k >= 7 else 6; hang((k + 1) * 3, L, sd, art.sponsor(k, 9) if L == 9 else art.POSTERS[k % len(art.POSTERS)](6)); n += 1; k += 1 + L // 3
            else: k = max(r, k) + 1
    print('  named panels', n)


def box(W, m, sd, seed): plant(f'gd_trough{seed % 3}', off(m, sd * (W.BAR + .16)), -rd.right(m) * sd, height(m) + 1.22)      # a trough of flowers hung on the rail


def paint(W):
    """lines at both edges, the grid, crossings, black marks where the wheels brake"""
    H = W.HALF; white = '#dcd8cc'; y = .022; w = lambda a, b, d0, d1, col, **k: W.band('rd', a, b, d0, d1, k.pop('h', y), k.pop('h1', y), col, **k)
    for sd in (-1, 1): w(2, END - 2, sd * (H - .42), sd * (H - .30), white, step=3.0)
    for i, m in enumerate(np.arange(END - 8, END - 96, -8.0)):      # the grid, two by two
        s = -1 if i % 2 else 1; a, b = (.7, 2.9) if s > 0 else (-2.9, -.7); w(m - .18, m, a, b, white, step=.18); [w(m - 1.7, m - .18, q, q + .14, white, step=1.52) for q in (a, b - .14)]
    for k in range(3):
        for j in range(12): w(END - 1.6 + .5 * k, END - 1.1 + .5 * k, -3.6 + .6 * j, -3.0 + .6 * j, white if (j + k) % 2 else '#1f2022', step=.5)
    for m in (DEVOTE + 42, MASSENET + 34, SQUARE + 84, TUN1 + 62, 2290, LAST + 46): [w(m, m + 2.6, -3.2 + 1.05 * j, -2.7 + 1.05 * j, white, step=2.6) for j in range(7)]


def garden(W):
    """the slope between the Casino and the first houses: lawns in steps, clipped hedges along the contours"""
    A = rd.strip(SQUARE - 16, SQUARE + 200, -96, -7.6).difference(land.SQ.buffer(1)).union(rd.strip(SQUARE + 24, SQUARE + 70, -64, -9.6)).difference(land.foot(*land.CASINO, 66, 74, 3)).union(rd.strip(700, SQUARE - 20, -150, -67).difference(land.SQ.buffer(2))).union(rd.strip(MIRABEAU - 50, HAIRPIN - 14, 7.6, 60)).difference(ROAD.buffer(7.6)); x0, y0, x1, y1 = A.bounds; s = 3.0; n = 0
    for x in np.arange(x0, x1, s):
        for y in np.arange(y0, y1, s):
            if not A.contains(Point(x + s / 2, y + s / 2)): continue
            P = [np.array(p) for p in ((x, y), (x + s, y), (x + s, y + s), (x, y + s))]; h = [land.ground(*p) + .16 for p in P]; k = (sum(h) / 4 / 2.6) % 1; c = W.cell('gn', (x, y)); n += 1
            col = ['#6d8f45', '#6f9246', '#6b8c44'][int(x // s + y // s) % 3]; q = [c.P(p, v) for p, v in zip(P, h)]; c.look(W.UP, *q, col)
            if k < .20 and max(h) - min(h) > .12: X, Y, Z = c.P((x + s / 2, y + s / 2), min(h)); [M_.box(X, Y, Z, s * 1.04, .75 + max(h) - min(h), .9, '#466a30', yaw=0 if abs(h[3] - h[0]) > abs(h[1] - h[0]) else math.pi / 2) for M_ in c.m.values()]
    print('  garden', n)


def slopes(W):
    """lawns and flowering ground on what lay bare: outside the Hairpin, down to Portier, between the pool and the last bends"""
    n = 0; A = rd.strip(HAIRPIN - 12, TUN0 - 8, 7.7, 46).union(rd.strip(HAIRPIN - 60, HAIRPIN + 24, 7.7, 120)).difference(ROAD.buffer(7.7)).difference(land.SEA.buffer(2)); x0, y0, x1, y1 = A.bounds; s = 2.5
    for x in np.arange(x0, x1, s):
        for y in np.arange(y0, y1, s):
            if not A.contains(Point(x + s / 2, y + s / 2)): continue
            P = [np.array(p) for p in ((x, y), (x + s, y), (x + s, y + s), (x, y + s))]; h = [land.ground(*p) + .15 for p in P]; c = W.cell('gn', (x, y)); n += 1; k = (sum(h) / 4 / 1.9) % 1; c.look(W.UP, *[c.P(p, v) for p, v in zip(P, h)], LAWN[int(x // 7 + y // 7) % 2])
            if k < .16 and max(h) - min(h) > .10 and int(x * 1.3 + y * 2.1) % 3: plant(f'gd_ribbon{int(sum(h) // 7.6) % 4}', P[0] + s / 2, (h[0] - h[1], h[0] - h[3]) if abs(h[0] - h[1]) + abs(h[0] - h[3]) > .05 else (0, 1), sum(h) / 4 - .05)
    for (m, d, r) in ((2560, -17, 5.5), (2592, -16, 5), (2722, -14, 4.4), (2775, -17, 5.6), (2806, -20, 6), (2832, -15, 4.6), (3012, 18, 5), (3052, 17, 4.6), (2958, 17, 4.6), (28, 15.5, 4.4), (72, 16, 4.8), (112, 16, 4.8)):      # round lawns with a clipped edge and a star of flowers on the pale paving
        o = off(m, d); y = max(land.stand(*o), 3.41) + .02; T = np.linspace(0, 2 * math.pi, 21); q = lambda t, r_, h: c.P(o + r_ * np.array((math.cos(t), math.sin(t))), h)
        if land.SEA.buffer(1).intersects(Point(*o).buffer(r)) or ROAD.distance(Point(*o)) < r + 6.6: continue
        c = W.cell('gn', o)
        for a, b in zip(T, T[1:]): c.look(W.UP, q(a, 0, y + .16), q(b, 0, y + .16), q(b, r - .4, y + .12), q(a, r - .4, y + .12), LAWN[int(a * 3) % 2]); c.look(W.UP, q(a, r - .5, y + .42), q(b, r - .5, y + .42), q(b, r, y + .42), q(a, r, y + .42), '#3f6a34'); w = (math.cos((a + b) / 2), 0, -math.sin((a + b) / 2)); c.look(w, q(a, r, y - .3), q(b, r, y - .3), q(b, r, y + .42), q(a, r, y + .42), '#355a2c')
        for i in range(6): t = i / 6 * 2 * math.pi; plant(f'gd_ribbon{(i + int(m)) % 4}', o + (r * .55) * np.array((math.cos(t), math.sin(t))), (math.cos(t + math.pi / 2), math.sin(t + math.pi / 2)), y + .12)
        n += 40
    print('  slopes and rounds', n)


def courts(W):
    """pale slabs over the dark ground before the chapel and under the Rock"""
    n = 0; s = 2.5
    for A in (rd.strip(DEVOTE - 40, DEVOTE + 34, -46, -6.9), rd.strip(2868, 3030, -48, -6.9).difference(land.ROCK.buffer(-2)), rd.strip(TUN1 + 2, 2086, -26, -6.9), rd.strip(1372, 1426, -26, -6.9)):
        A = A.difference(ROAD.buffer(6.9)).difference(land.SEA.buffer(1)); x0, y0, x1, y1 = A.bounds
        for x in np.arange(x0, x1, s):
            for y in np.arange(y0, y1, s):
                if not A.contains(Point(x + s / 2, y + s / 2)): continue
                P = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]; h = [max(land.ground(*p) + .16, 3.43 if land.ground(*p) < 3.3 else 0) for p in P]; c = W.cell('gn', (x, y)); n += 1; c.look(W.UP, *[c.P(p, v) for p, v in zip(P, h)], '#cdbfa4', 0, .16)
    print('  courts', n)


def casino_gardens(W):
    """the long bed of lawns, gravel walks, clipped hedges and flower ribbons on the climb's last bend, laid out along the road, so that the first look at the Casino runs over gardens; lawns round the fountain on the square"""
    keep = land.SQ.buffer(1.2).union(land.foot(*land.CASINO, 66, 74, 4)); n = 0; hd = {}
    walk = lambda e, d: any(abs(d - k) < 1.3 for k in (13.0, 31.0, 49.0)) or (e % 27) < 2.4
    ds = [8.2, 10.0, 11.7, 14.3, 17, 20, 23, 26, 29.7, 32.3, 35, 38, 41, 44, 47.7, 50.3, 54, 58, 62, 66]; C_ = [LAWN[0], LAWN[1]]
    for e in np.arange(690, SQUARE - 6, 2.4):
        for a, b in zip(ds, ds[1:]):
            P = [off(e, -a), off(e + 2.4, -a), off(e + 2.4, -b), off(e, -b)]; mid = sum(P) / 4
            if keep.contains(Point(*mid)) or ROAD.distance(Point(*mid)) < 7.8 or np.hypot(*(P[2] - P[3])) < .7: continue
            h = [land.ground(*p) + .17 for p in P]; g = walk(e, (a + b) / 2); c = W.cell('gn', mid); q = [c.P(p, v) for p, v in zip(P, h)]; n += 1
            c.look(W.UP, *q, '#d9c9a6' if g else C_[int(e // 7.2) % 2])
            if not g and (a in (14.3, 32.3) or b in (11.7,)):      # a clipped hedge along each walk, a ribbon of flowers before it
                u = way(e + 1.2); yaw = math.atan2(u[1], u[0]); X, Y, Z = c.P(off(e + 1.2, -(a + .5) if a > 12 else -(b - .5)), min(h) - .05); [M_.box(X, Y, Z, 2.42, .75, .7, '#3f6a34', yaw=yaw) for M_ in c.m.values()]
                if a > 12: plant(f'gd_ribbon{int(e // 27) % 4}', off(e + 1.2, -(a + 1.45)), rd.right(e + 1.2), min(h) - .02)
    o = np.array((150., 356.)); k = 30      # the square: a ring of lawn round the fountain, parted by four walks
    for i in range(k):
        a0, a1 = i / k * 2 * math.pi, (i + 1) / k * 2 * math.pi
        if min((((a0 + a1) / 2 - math.pi / 4) % (math.pi / 2)), math.pi / 2 - (((a0 + a1) / 2 - math.pi / 4) % (math.pi / 2))) < .13: continue
        for r0, r1, up, col in ((12.6, 13.3, .55, '#3f6a34'), (13.3, 20.5, .14, LAWN[i % 2]), (20.5, 21.2, .55, '#3f6a34')):
            P = [o + r * np.array((math.cos(a), math.sin(a))) for r, a in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))]; mid = sum(P) / 4
            if not land.SQ.buffer(-1.5).contains(Point(*mid)) or ROAD.distance(Point(*mid)) < 9.4: continue
            c = W.cell('gn', mid); q = [c.P(p, 43.62 + up) for p in P]; g = [c.P(p, 43.5) for p in P]; c.look(W.UP, *q, col); n += 1
            if up > .3: [c.look(tuple(np.sign(j - .5) * np.array(((P[0] - o)[0], 0, -(P[0] - o)[1]))), g[x], g[y], q[y], q[x], tint(col, .85)) for j, (x, y) in enumerate(((0, 1), (3, 2)))]
    z = land.SQ.buffer(-3).difference(ROAD.buffer(15.2)).difference(Point(*o).buffer(24.5)).difference(land.foot(*land.CASINO, 66, 74, 13)).difference(land.foot(*land.HOTEL, 46, 24, 15)).difference(land.foot(*land.CAFE, 34, 16, 13)); s = 2.0; x0, y0, x1, y1 = z.bounds      # what is left of it: lawns behind a low hedge, gravel between
    for x in np.arange(x0, x1, s):
        for y in np.arange(y0, y1, s):
            q = Point(x + s / 2, y + s / 2)
            if not z.contains(q): continue
            e = z.exterior.distance(q) if z.geom_type == 'Polygon' else min(g.exterior.distance(q) for g in z.geoms); c = W.cell('gn', (x, y)); P = [np.array(p) for p in ((x, y), (x + s, y), (x + s, y + s), (x, y + s))]; n += 1
            c.look(W.UP, *[c.P(p, 43.76) for p in P], LAWN[int(x // 6 + y // 6) % 2])
            if e < 1.5: X, Y, Z = c.P((x + s / 2, y + s / 2), 43.6); [M_.box(X, Y, Z, s, .62, s * .5, '#3f6a34') for M_ in c.m.values()]
    print('  casino gardens', n)
LAWN = ('#6d9446', '#77a04e')


def frieze(W):
    """the tunnel's long wall: the sea by day, a race along the coast, the town, the sun going down; a line of light over it that turns from blue to coral to gold"""
    from . import art
    a = 3 * math.ceil(TUN0 / 3) + 6; n = int((TUN1 - 4 - a) // 12); L = 6.0; k = 2.0; d = 5.96; G = lambda t: art.box(0, 0, L, 1.15); m = a
    sea = lambda i: [(G(0), '#17405e'), *[(art.wave(L, .9 - .24 * j, .05, 5), c) for j, c in enumerate(('#1f5878', '#2a7492', '#3a93a8'))], *[s for q in range(3) for s in fish(.9 + 2 * q + .4 * (i % 2), .30 + .22 * ((q + i) % 3), .42, ('#f0b83a', '#f7f5f0', '#e0705a')[(q + i) % 3])], *(art.boat(4.6, .80, .30, '#f3e6c8', '#c8202c') if i % 3 == 1 else [])]
    race = lambda i: [(G(0), '#8fc4cf'), (art.disc(L * .5, .74, .26, 8), '#f7f5f0'), (art.Polygon([(0, 0), (0, .60), (1.1, .84), (2.2, .52), (3.4, .70), (4.7, .44), (6, .60), (6, 0)]), '#5f8f86'), (art.wave(L, .26, .02, 6), '#2f8fa8'), (art.box(0, 0, L, .12), '#24282c'), *[s for q in range(3) for s in art.rider(1.0 + 2 * q, .12, .58, ('#c8202c', '#f0b83a', '#f07a24', '#1e3354')[(q + i) % 4], '#24282c')]]
    town = lambda i: [(G(0), '#f2c9a0'), *[(art.box(.14 + .48 * j, .10, .14 + .48 * j + .40, .46 + .13 * ((j * 5 + i) % 4)), ('#e0705a', '#f3e6c8', '#e2a63c', '#d98a70', '#8fb8a8')[(j + i) % 5]) for j in range(12)], *[(art.Polygon([(.10 + .48 * j, y1), (.58 + .48 * j, y1), (.34 + .48 * j, y1 + .10)]), '#b85a3c') for j in range(12) for y1 in (.46 + .13 * ((j * 5 + i) % 4),) if (j + i) % 3], *[(art.box(.20 + .48 * j + .12 * q, y1, .20 + .48 * j + .12 * q + .055, y1 + .075), '#5a4a44' if (j + q) % 4 else '#f7e08a') for j in range(12) for q in range(3) for y1 in np.arange(.21, .40 + .13 * ((j * 5 + i) % 4), .13)], (art.wave(L, .13, .02, 6), '#2f8fa8'), *art.palm(1.5, .06, .70, '#7a4a30', '#1f4a3c'), *art.palm(4.6, .06, .62, '#7a4a30', '#1f4a3c')]
    dusk = lambda i: [(G(0), '#e2843c'), *art.rays(3.0, .30, 7, 30, '#f0a850'), (art.disc(3.0, .30, .42, 9), '#c8202c'), (art.wave(L, .34, .03, 6), '#8a3a5a'), (art.wave(L, .18, .03, 6), '#4a2a50'), *art.boat(1.2, .34, .55, '#f3e6c8', '#24282c'), *art.boat(4.9, .33, .40, '#f3e6c8', '#24282c')]
    for i in range(n):
        S_ = (sea, race, town, dusk)[min(3, i * 4 // n)](i); f = W.side(-1)(m + 6)
        for far, sh in ((False, S_), (True, [(g, c) for j, (g, c) in enumerate(S_) if j == 0 or g.area > .30])):
            B_ = {}
            for j, col, _, t in art.cells(art.flatten(L, 1.15, sh, .010 if not far else .03), L, 1.5):
                k0 = m + 12 - 3 * (j + 1); A, B = off(k0, d), off(k0 + 3, d); hA, hB = height(k0), height(k0 + 3); c = W.cell('tu', at(k0 + 1.5)); P = []
                for u, v in t: q = 1 - (min(max(u, j * 1.5), j * 1.5 + 1.5) - j * 1.5) / 1.5; P.append(c.P(A + (B - A) * q, hA + (hB - hA) * q + 1.27 + v * k * .96))
                nn = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); B_.setdefault((id(c), col), (c, []))[1].append(P if float(np.dot(nn, f)) >= 0 else [P[0], P[2], P[1]])
            for (_, col), (c, T) in B_.items(): weld(c.m[far], T, f, col, .10)
        m += 12
    e = lambda q: _mix(((0, '#1488d8'), (.34, '#18b89c'), (.62, '#f0482c'), (1, '#f09018')), (q - TUN0) / (TUN1 - TUN0))
    W.band('tu', TUN0 + 2, TUN1 - 1, 5.9, 5.9, 3.52, 3.66, e, want=W.side(-1), glow=.55); W.band('tu', TUN0 + 2, TUN1 - 1, 5.9, 5.98, 3.52, 3.52, e, want=(0, -1, 0), glow=.55)
def fish(x, y, k, col):
    from . import art
    return [(art.affinity.scale(art.disc(x, y, .20 * k, 6), 1.7, 1), col), (art.Polygon([(x - .28 * k, y), (x - .56 * k, y + .19 * k), (x - .50 * k, y), (x - .56 * k, y - .19 * k)]), col), (art.disc(x + .20 * k, y + .04 * k, .035 * k, 3), '#24282c')]
def _mix(K, t):
    for (a, p), (b, q) in zip(K, K[1:]):
        if t <= b: k = max(0, (t - a) / (b - a)); A, B = np.array(rgb(p), float), np.array(rgb(q), float); return '#%02x%02x%02x' % tuple(int(round(v)) for v in A + (B - A) * k)
    return K[-1][1]


def dress(W): panels(W); paint(W); garden(W); casino_gardens(W); slopes(W); courts(W); frieze(W)
