#!/usr/bin/env python3
"""[hardknott, second round, 28 Dec 2026] What the second round stands beside the road, as placed models (front −z, y 0 the ground): the Roman fort as it once was, a legionary's gear, three old open cars and their wheels, a round sheepfold, a slate quarry's
shed, crane and heaps, a charcoal burner's hut and his smoking mound, the little station of Boot with its water tower, the narrow-gauge train in green and cream. No real makes, no real badges.
  python3 tools/hardknott/kit2.py [name …]      → models/hardknott/second.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack, lump, hue, rgb, person, R01
OUT = os.path.join(ROOT, 'models/hardknott/second.json')
STONE, STONED, STONEL, LIMEW, TILE, TILED, OAK, OAKD, IRON, SLATE, SLATED, SLATEL = '#75726a', '#53514b', '#8c887c', '#aea795', '#a4553a', '#84402c', '#6a4c33', '#4a3626', '#3c4043', '#5a6063', '#3f4548', '#757b7b'


# ---------------------------------------------------------------------------------------------------------------- the fort
def face(m, a, b, y0, y1, far, seed, base=STONE, course=.62, long_=1.5, openings=()):
    """a wall's outer face from a to b (x, z), seen with a on the left: courses of dressed stone, each block a tone of its own; openings: [(from, to, foot, head)] metres along it, round-headed"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; R = np.random.default_rng(seed); P = lambda s, y: (a[0] + u[0] * s, y, a[1] + u[1] * s)
    rows = max(1, round((y1 - y0) / (course if far == 0 else 1.3 if far == 1 else 9))); w0 = long_ if far == 0 else 4. if far == 1 else 60.
    for j in range(rows):
        ya, yb = y0 + (y1 - y0) * j / rows, y0 + (y1 - y0) * (j + 1) / rows; x = -w0 * R.random() * .6
        while x < L:
            w = w0 * R.uniform(.7, 1.35); x0, x1 = max(0, x), min(L, x + w); x += w; parts = [(x0, x1)]
            for o0, o1, f, h in openings:
                c, r = (o0 + o1) / 2, (o1 - o0) / 2; mid = (ya + yb) / 2; half = 0 if mid < f or mid > h else r if mid < h - r else math.sqrt(max(0, r * r - (mid - h + r) ** 2)); parts = [q for p, e in parts for q in (((p, min(e, c - half)), (max(p, c + half), e)) if half and e > c - half and p < c + half else ((p, e),)) if q[1] - q[0] > .02]
            for p, e in parts: col = hue(hue(base, STONED, R.random() * .8), STONEL, R.random() * .5); m.quad(P(e, ya), P(p, ya), P(p, yb), P(e, yb), col)


def wallrun(m, a, b, h, far, seed, thick=1.6, crown=True):
    """a stretch of rampart wall, both faces, a walk on top, merlons on the outer side (the left hand of a → b looks in)"""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; n = np.array([u[1], -u[0]]); inn = lambda q: q - n * thick
    face(m, a, b, -2.4, h, far, seed); face(m, inn(b), inn(a), -2.4, h, max(1, far), seed + 1); A, B, C, D = a + n * .10, b + n * .10, inn(b), inn(a); m.quad((A[0], h + .16, A[1]), (B[0], h + .16, B[1]), (C[0], h + .16, C[1]), (D[0], h + .16, D[1]), STONEL, both=True)
    if far < 2: m.quad((B[0], h - .10, B[1]), (A[0], h - .10, A[1]), (A[0], h + .16, A[1]), (B[0], h + .16, B[1]), LIMEW)
    if crown:
        k = max(1, round(L / (2.3 if far < 2 else 5))); yaw = math.atan2(-u[1], u[0])
        for i in range(k): s = (i + .5) * L / k; p = a + u * s - n * .26; m.box(p[0], h + .1, p[1], L / k * .52, 1.02, .5, hue(STONE, STONEL, R01(seed + i)), yaw); far == 0 and m.box(p[0], h + 1.12, p[1], L / k * .52 + .16, .14, .66, LIMEW, yaw)


def roof(m, x, z, w, d, y, h, far, yaw=0., hip=0., over=.45):
    """a low tiled roof, ridge along x: rows of red tiles"""
    ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, yy, c: (x + a * ca + c * sa, yy, z - a * sa + c * ca); W, D = w / 2 + over, d / 2 + over; rows = (7, 3, 1)[far]; R = np.random.default_rng(int(abs(x * 7 + z * 3)) + 5); cols = max(1, int(w / (1.1 if far == 0 else 4)))
    for sd in (-1, 1):
        for j in range(rows):
            t0, t1 = j / rows, (j + 1) / rows; f = lambda t: (W - hip * t, y + h * t, sd * D * (1 - t))
            (A, y0, z0), (B, y1, z1) = f(t0), f(t1)
            for i in range(cols if far < 2 else 1):
                n = cols if far < 2 else 1; p, q = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; Q = [T(p * A, y0, z0), T(q * A, y0, z0), T(q * B, y1 - (.05 if far == 0 else 0), z1), T(p * B, y1 - (.05 if far == 0 else 0), z1)]; m.quad(*(Q if sd > 0 else Q[::-1]), hue(hue(TILE, TILED, R.random()), '#c07a54', R.random() * .5))
        if hip: e = [T(sd * W, y, -D), T(sd * W, y, D), T(sd * (W - hip), y + h, .01), T(sd * (W - hip), y + h, -.01)]; m.quad(*(e if sd < 0 else e[::-1]), TILED)
        else: e = [T(sd * w / 2, y, -d / 2), T(sd * w / 2, y, d / 2), T(sd * w / 2, y + h, .01), T(sd * w / 2, y + h, -.01)]; m.quad(*e, LIMEW, both=True)
    m.quad(T(-W, y - .02, -D), T(W, y - .02, -D), T(W, y - .02, D), T(-W, y - .02, D), OAKD, both=True); far < 2 and m.rod(T(-(W - hip), y + h + .02, 0), T(W - hip, y + h + .02, 0), .13, .13, 5, TILED)


def tower(m, x, z, w, d, h, far, seed, door=False):
    c = [(x - w / 2, z - d / 2), (x + w / 2, z - d / 2), (x + w / 2, z + d / 2), (x - w / 2, z + d / 2)]
    for i in range(4):
        L = (w, d, w, d)[i]; o = [(L * .28, L * .28 + .95, h - 2.6, h - .7), (L * .72 - .95, L * .72, h - 2.6, h - .7)] if far < 2 else []; face(m, c[i], c[(i + 1) % 4], -2.4, h, far, seed + i, openings=o)
        if far < 2:      # (dark behind its windows, a string course under them)
            a, b = np.array(c[i], float), np.array(c[(i + 1) % 4], float); u = (b - a) / L; n = np.array([u[1], -u[0]]); P = lambda s, y, k: tuple(np.r_[a + u * s + n * k, 0][[0, 2, 1]] + [0, y, 0])
            m.quad(P(L * .9, h - 2.7, -.32), P(L * .1, h - 2.7, -.32), P(L * .1, h - .6, -.32), P(L * .9, h - .6, -.32), '#171412'); m.quad(P(L + .1, h - 3.05, .10), P(-.1, h - 3.05, .10), P(-.1, h - 2.82, .10), P(L + .1, h - 2.82, .10), LIMEW)
    roof(m, x, z, w, d, h, 1.9, far, hip=w * .5 - .1)


def fort(far):
    """The fort of the Hardknott as the cohort knew it: 100 m each way, a wall with battlements, a tower on each corner and beside each gate, red roofs inside. Its gate looks at the road; it stands on a shelf that rises away from it."""
    m = M(12); H, G, h, tip = 50., 5.4, 4.7, .075; flat = lambda z: tip * (z + H + 16)      # (half its side, half a gatehouse, the wall's height)
    def lifted(z, f):      # everything is built level and let up to the shelf where it stands
        q = M(1); f(q); q.V = [np.array(v) + [0, flat(z), 0] for v in q.V]; k = len(m.V); m.V += q.V; m.N += q.N; m.C += q.C; m.K += q.K; m.I += [k + i for i in q.I]
    step = 10.
    for k in range(4):
        c, s = round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2)); T = lambda x, z: (x * c - z * s, x * s + z * c)
        for a, b in ((-H + 3, -G - 3.4), (G + 3.4, H - 3)):
            n = max(1, round((b - a) / step))
            for i in range(n): p, q = T(a + (b - a) * i / n, -H), T(a + (b - a) * (i + 1) / n, -H); lifted((p[1] + q[1]) / 2, lambda o: wallrun(o, p, q, h, far, 100 * k + i + (50 if a > 0 else 0)))
        p = T(-H + 1.2, -H + 1.2); lifted(p[1], lambda o: tower(o, *p, 6.4, 6.4, 7.6, far, 300 + 9 * k))
        for sd in (-1, 1): p = T(sd * (G + .9), -H + .6); lifted(p[1], lambda o: tower(o, *p, 5.2, 6.2, 9.4, far, 340 + 9 * k + sd))
        if k in (0, 2):      # the double gate between the towers: two arches, a gallery over them
            z = -H if k == 0 else H; g = 1 if k == 0 else -1
            def gate(o):
                w = G - 1.6; A, B = ((-w, z), (w, z)) if g > 0 else ((w, z), (-w, z)); L = 2 * w; face(o, A, B, 0, 7.0, far, 380 + k, base=STONEL, openings=[(.45, L / 2 - .4, 0, 4.0), (L / 2 + .4, L - .45, 0, 4.0)] + ([(L * (i + .5) / 5 - .42, L * (i + .5) / 5 + .42, 4.9, 6.5) for i in range(5)] if far < 2 else []))
                o.quad((-w, 0, z + g * 1.2), (w, 0, z + g * 1.2), (w, 7, z + g * 1.2), (-w, 7, z + g * 1.2), '#1b1714', both=True); roof(o, 0, z + g * 1.4, 2 * w, 4.4, 7.0, 1.5, far, over=.3)
                if far == 0:      # an inscription over the arches, red letters cut in pale stone (nothing one could read)
                    o.box(0, 4.18, z - g * .10, 3.0, .62, .12, LIMEW); [o.box(-1.25 + .28 * i, 4.34, z - g * .17, .05 + .09 * (i % 3 == 0), .3, .03, '#8a3b2c') for i in range(10)]
            lifted(z, gate)
        else:
            x = H if k == 1 else -H; lifted(0, lambda o: (o.box(x, 0, 0, 1.6, 5.4, 9, STONE), o.box(x * 1.012, 0, 0, 1.0, 3.6, 4.2, OAKD)))
    # inside: the headquarters with its yard, the commander's house, two granaries on buttresses, long barracks
    def hall(x, z, w, d, hh, rise, yaw=0., wall=LIMEW, foot='#8f4a34'):
        def f(o):
            o.box(x, -2, z, w, hh + 2, d, wall, yaw); far < 2 and o.box(x, -2, z, w + .1, 3.0, d + .1, foot, yaw); roof(o, x, z, w, d, hh, rise, far, yaw)
            if far == 0:
                for i in range(int(w / 3.4)):
                    a = -w / 2 + (i + .5) * w / int(w / 3.4); [o.box(x + a * math.cos(yaw) + sd * (d / 2) * math.sin(yaw), 1.5, z - a * math.sin(yaw) + sd * (d / 2) * math.cos(yaw), .8 if yaw == 0 else .12, 1.0, .12 if yaw == 0 else .8, '#2a2320') for sd in (-1, 1)]
        lifted(z, f)
    hall(0, 14, 26, 9, 6.4, 3.0); hall(-10.5, 1, 18, 5, 4.2, 1.7, math.pi / 2); hall(10.5, 1, 18, 5, 4.2, 1.7, math.pi / 2); hall(22, 4, 26, 9, 4.6, 2.9, math.pi / 2, STONE, STONED); hall(34, 4, 26, 9, 4.6, 2.9, math.pi / 2, STONE, STONED); hall(-28, 4, 22, 16, 4.6, 3.2)
    for z in (-32, -22, 31, 40): hall(-25, z, 34, 6.4, 3.6, 1.9); hall(25, z, 34, 6.4, 3.6, 1.9)
    def standard(o):      # a tall mast with a red cloth in the middle of the yard
        o.rod((0, 0, -2), (0, 15, -2), .12, .07, 6, OAK); o.rod((-1.3, 13.8, -2), (1.3, 13.8, -2), .05, .05, 5, OAK); o.quad((-1.2, 10.4, -2.02), (1.2, 10.4, -2.02), (1.2, 13.7, -2.02), (-1.2, 13.7, -2.02), '#a8261e', both=True); o.lathe(0, 14.9, -2, [(.02, 0), (.34, .12), (.34, .3), (.02, .42)], 8, '#c9a03a')
    lifted(-2, standard); return m


def gear(far):
    """a legionary's things, worn by a figure of the game's own: helmet with cheek pieces, a cuirass of iron hoops, a tall curved red shield on the left arm, a javelin over the right shoulder. y 0 the ground, facing +z; one body, two levels"""
    m = M(4); n = (12, 8, 5)[far]; IR, IRD, RED, GOLD = '#a9acab', '#6f7476', '#a3231b', '#c79a35'
    m.lathe(0, 1.605, -.005, [(.155, 0), (.158, .07), (.135, .16), (.075, .222), (.012, .24)], n, IR); m.lathe(0, 1.595, -.01, [(.158, 0), (.205, .008), (.158, .035)], n, GOLD)
    if far < 2: m.quad((-.12, 1.60, -.13), (.12, 1.60, -.13), (.16, 1.53, -.23), (-.16, 1.53, -.23), IRD, both=True); [m.quad((sd * .145, 1.60, .07), (sd * .145, 1.60, -.03), (sd * .125, 1.46, .01), (sd * .125, 1.46, .09), IR, both=True) for sd in (-1, 1)]
    for i in range((5, 3, 1)[far]): k = (5, 3, 1)[far]; y = .98 + .44 * i / k; m.lathe(0, y, 0, [(.215 + .012 * i * 5 / k, 0), (.228 + .012 * i * 5 / k, .44 / k * .55), (.212 + .012 * i * 5 / k, .44 / k)], n, IR if i % 2 == 0 or far else IRD)
    m.lathe(0, 1.40, 0, [(.30, 0), (.27, .07), (.13, .13)], n, IR)
    for i in range((8, 5, 0)[far]): a = 6.283 * i / (8, 5, 1)[far]; m.quad((.20 * math.sin(a - .16), .96, .20 * math.cos(a - .16)), (.20 * math.sin(a + .16), .96, .20 * math.cos(a + .16)), (.225 * math.sin(a + .15), .74, .225 * math.cos(a + .15)), (.225 * math.sin(a - .15), .74, .225 * math.cos(a - .15)), '#7a2a20', both=True)
    # the shield: curved, a boss, golden wings and bolts; it hangs before the left arm (+x is his left, facing +z)
    N = (6, 4, 2)[far]; at = lambda t: (.40 + .13 * math.cos(t * .95), .06 + .40 * math.sin(t * .95))
    for i in range(N): t0, t1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N; (x0, z0), (x1, z1) = at(t0), at(t1); m.quad((x0, .50, z0), (x1, .50, z1), (x1, 1.42, z1), (x0, 1.42, z0), RED, both=True); far < 2 and [m.quad((x0 + .006, y, z0), (x1 + .006, y, z1), (x1 + .006, y + .045, z1), (x0 + .006, y + .045, z0), GOLD, both=True) for y in (.50, 1.375)]
    m.ball(.545, .96, .06, .085, IR, n); far < 2 and [m.box(.54, .96 + s * .24, .06 + q * .12, .02, .20, .045, GOLD) for s in (-1, 1) for q in (-1, 0, 1)]
    m.rod((-.27, .95, .16), (-.30, 2.02, -.16), .018, .016, 5 if far < 2 else 3, OAK); m.rod((-.30, 2.02, -.16), (-.318, 2.62, -.34), .010, .006, 4 if far < 2 else 3, IRD); return m


def crest(far):      # a centurion's: a red comb set across the helmet
    m = M(4)
    for i in range(7): a = -1.25 + 2.5 * i / 6; b = a + .42; r0, r1 = .17, .33; c = lambda q, r: (math.sin(q) * r, 1.66 + math.cos(q) * r, -.01); m.quad(c(a, r0), c(b, r0), c(b, r1), c(a, r1), '#b3241c' if i % 2 else '#99201a', both=True)
    return m


def eagle(far):      # the standard: a pole with discs, a cross-piece and a golden eagle
    m = M(4); m.rod((-.27, .75, .24), (-.27, 3.35, .24), .022, .02, 6, OAK); m.box(-.27, 2.75, .24, .62, .05, .05, OAKD); [m.lathe(-.27, y, .27, [(.001, 0), (.13, .01), (.13, .03), (.001, .05)], 10, '#c79a35', axis=(0, 0, 1)) for y in (1.9, 2.22, 2.54)]; [m.quad((-.27 + s * .28 - .05, 2.35, .24), (-.27 + s * .28 + .05, 2.35, .24), (-.27 + s * .28 + .05, 2.74, .24), (-.27 + s * .28 - .05, 2.74, .24), '#a3231b', both=True) for s in (-1, 1)]
    m.ball(-.27, 3.45, .24, .10, '#d3a63c', 8, sy=1.3); m.ball(-.27, 3.62, .28, .055, '#d3a63c', 6)
    for s in (-1, 1): m.quad((-.27 + s * .05, 3.40, .24), (-.27 + s * .40, 3.62, .20), (-.27 + s * .34, 3.86, .20), (-.27 + s * .04, 3.55, .24), '#d3a63c', both=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- the old cars
def wheel(far):      # hub at 0, turning about x: a cream wire wheel with a black tyre
    m = M(2); n = (22, 12, 8)[far]; m.ring(0, 0, 0, .345, .055, n, '#1d1d1e', axis=(1, 0, 0), sides=6 if far < 2 else 4); far < 2 and m.ring(0, 0, 0, .285, .018, n, '#d9d3bd', axis=(1, 0, 0), sides=4); m.lathe(-.07, 0, 0, [(.02, 0), (.055, .01), (.055, .13), (.02, .14)], 8, '#d9d3bd', axis=(1, 0, 0))
    for i in range((16, 8, 5)[far]): a = 6.283 * i / (16, 8, 5)[far]; m.rod((.045 * (-1) ** i, .05 * math.sin(a), .05 * math.cos(a)), (0, .28 * math.sin(a + .2), .28 * math.cos(a + .2)), .006 if far < 2 else .012, .006 if far < 2 else .012, 3, '#d9d3bd')
    return m


def car(far, paint='#22402f', dark='#142a1f', hood='#c7b48c', crew=((.36, .22, '#6e5238', '#8a7a5a'), (-.36, .22, '#a33a30', '#efe6d2')), back=True):
    """An open tourer of the nineteen-twenties, its nose to −z, 3.9 m long: a tall bright radiator, long strapped bonnet, flowing mudguards, running boards with a trunk, a folded hood, people in caps and scarves. Its wheels are separate: at z ∓1.28, x ±.68, radius .40"""
    m = M(8); n = (12, 7, 5)[far]; CHROME, LEATH = '#c9b36a', '#6b3a26'
    def shell(P, col, top=None):      # sections [(z, half width, foot, height)] front to back, rounded shoulders
        for (z0, w0, f0, h0), (z1, w1, f1, h1) in zip(P, P[1:]):
            S = lambda z, w, f, h: [(-w, f, z), (-w, h - .10, z), (-w * .80, h, z), (w * .80, h, z), (w, h - .10, z), (w, f, z)]; A, B = S(z0, w0, f0, h0), S(z1, w1, f1, h1)
            for i in range(5): m.quad(A[i], B[i], B[i + 1], A[i + 1], col if i not in (2,) else top or col)
    shell([(-1.72, .34, .50, 1.10), (-.42, .43, .48, 1.19)], paint, hue(paint, '#ffffff', .10)); m.box(0, .46, -1.76, .70, .68, .10, CHROME); m.box(0, .52, -1.815, .56, .54, .02, '#23282a'); m.lathe(0, 1.14, -1.76, [(.05, 0), (.045, .05), (.02, .08), (.035, .11), (.002, .14)], 8, CHROME)
    if far == 0: [m.box(0, .53, -1.83, .015, .52, .012, CHROME) for _ in (0,)]; [m.box(-.24 + .08 * i, .53, -1.828, .012, .52, .01, '#8a7c4a') for i in range(7)]; [m.box(sd * .395, .72, -1.45 + .075 * i, .02, .24, .03, dark) for sd in (-1, 1) for i in range(12)]; [m.box(0, 1.145, z, .80, .012, .05, LEATH) for z in (-1.35, -.75)]
    # the tub: scuttle, sides, a rounded tail; open on top
    for sd in (-1, 1):
        Q = [(-.42, .44, 1.17), (-.15, .56, 1.13), (.35, .61, 1.02), (.95, .62, 1.04), (1.45, .58, 1.06), (1.72, .42, 1.0)]
        for (z0, w0, h0), (z1, w1, h1) in zip(Q, Q[1:]): m.quad((sd * w0, .46, z0), (sd * w1, .46, z1), (sd * w1, h1, z1), (sd * w0, h0, z0), paint, both=True); m.quad((sd * (w0 - .07), .5, z0), (sd * (w1 - .07), .5, z1), (sd * (w1 - .07), h1, z1), (sd * (w0 - .07), h0, z0), LEATH, both=True); m.quad((sd * w0, h0, z0), (sd * w1, h1, z1), (sd * (w1 - .08), h1 + .02, z1), (sd * (w0 - .08), h0 + .02, z0), LEATH, both=True)
        far == 0 and (m.box(sd * .625, .52, .36, .012, .50, .014, dark), m.box(sd * .635, .86, .55, .02, .025, .12, CHROME))
    m.quad((-.42, .46, 1.72), (.42, .46, 1.72), (.42, 1.0, 1.72), (-.42, 1.0, 1.72), paint, both=True); m.quad((-.44, 1.17, -.42), (.44, 1.17, -.42), (.56, 1.13, -.15), (-.56, 1.13, -.15), paint, both=True); m.box(0, .44, .6, 1.12, .06, 2.2, dark)
    for z, y in ((.30, .62), (1.12, .64)): m.box(0, y, z, 1.02, .18, .46, LEATH); m.box(0, y + .14, z + .24, 1.04, .42, .12, hue(LEATH, '#000000', .15))
    m.box(0, 1.13, -.17, 1.12, .03, .05, dark)      # the windscreen: a frame, glass that catches the sky
    for sd in (-1, 1): m.rod((sd * .54, 1.1, -.17), (sd * .54, 1.62, -.10), .018, .018, 5, CHROME)
    m.rod((-.54, 1.62, -.10), (.54, 1.62, -.10), .016, .016, 5, CHROME); m.quad((-.52, 1.15, -.165), (.52, 1.15, -.165), (.52, 1.60, -.105), (-.52, 1.60, -.105), '#a9bcc4', both=True)
    m.ring(.30, 1.12, .06, .19, .016, n, '#1f1a16', axis=(0, .55, .84), sides=4); m.lathe(0, .98, 1.50, [(.10, 0), (.15, .03), (.15, .10), (.08, .14)], 6, hood); m.box(0, 1.03, 1.52, 1.18, .20, .30, hood); m.box(0, 1.20, 1.50, 1.08, .07, .22, hue(hood, '#ffffff', .2))
    for sd in (-1, 1):      # mudguards: a strip bent over each wheel, joined by the running board
        for zc, a0, a1 in ((-1.28, -.35, 2.75), (1.28, .45, 3.45)):
            k = (9, 5, 3)[far]; C = [(zc + .50 * -math.cos(a0 + (a1 - a0) * i / k), .40 + .50 * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]
            for (z0, y0), (z1, y1) in zip(C, C[1:]): m.quad((sd * .55, y0, z0), (sd * .85, y0 - .02, z0), (sd * .85, y1 - .02, z1), (sd * .55, y1, z1), dark, both=True)
        m.box(sd * .72, .34, 0, .28, .05, 1.70, dark); m.lathe(sd * .40, .92, -1.72, [(.02, 0), (.10, .02), (.13, .10), (.13, .14), (.001, .15)], n, CHROME, axis=(0, 0, -1)); m.rod((sd * .40, .60, -1.66), (sd * .40, .92, -1.66), .02, .02, 5, dark)
    m.box(-.72, .39, .1, .22, .22, .55, '#7a5230'); m.rod((-.66, .40, -1.28), (.66, .40, -1.28), .03, .03, 5, dark); m.rod((-.66, .40, 1.28), (.66, .40, 1.28), .035, .035, 5, dark); m.box(0, .36, 0, .5, .08, 3.0, '#191a1a')
    m.ring(0, .82, 1.82, .30, .055, n + 4, '#1d1d1e', axis=(0, 0, 1), sides=5); m.lathe(0, .82, 1.80, [(.24, 0), (.24, .05), (.001, .06)], n, paint, axis=(0, 0, 1))
    for x, z, coat, hat in (*crew, *(((.30, 1.05, '#4a5a6a', '#6b5a44'), (-.30, 1.05, '#c49a3a', '#7a2a30')) if back else ())):
        m.lathe(x, .78, z, [(.17, 0), (.21, .28), (.15, .46), (.06, .54)], n, coat); m.ball(x, 1.44, z, .115, '#d9a683', n); m.lathe(x, 1.47, z, [(.125, 0), (.135, .05), (.09, .115), (.01, .13)], n, hat); m.lathe(x, 1.29, z, [(.075, 0), (.095, .04), (.07, .08)], 8, '#efe6d2' if coat != '#a33a30' else '#2f5f7a')
        if z < .5: [m.rod((x + s * .18, 1.18, z), ((.30 if x > 0 else x) + s * .13, 1.08, z - .24), .045, .035, 5, coat) for s in (-1, 1)]
        elif far < 2: m.quad((x + .06, 1.36, z + .10), (x + .02, 1.30, z + .12), (x + .10, 1.36, z + .52), (x + .14, 1.44, z + .50), '#c8433a' if x > 0 else '#e8d9a8', both=True)      # (a scarf in the wind)
    return m


# ---------------------------------------------------------------------------------------------------------------- the dales
def fold(far):
    """a round sheepfold of dry stone, 13 m across, a gap with a hurdle on the road's side: rough courses, a row of stones on edge along the top, a tumbled place at its back"""
    m = M(6); R = np.random.default_rng(6); n = (54, 26, 14)[far]; RAD = 6.4; rows = (6, 3, 1)[far]; gap = .20
    [m.quad(*[(RAD * math.cos(a) + d * math.cos(a), y, RAD * math.sin(a) + d * math.sin(a)) for a, y in ((A0, -1), (A1, -1), (A1, 1.42 - .10 - .62 * math.exp(-((i / n - .55) / .06) ** 2)), (A0, 1.32 - .62 * math.exp(-((i / n - .55) / .06) ** 2)))], '#23292b', both=True) for i in range(n) for d in (.26, -.22) for A0, A1 in ((-math.pi / 2 + gap + (2 * math.pi - 2 * gap) * i / n, -math.pi / 2 + gap + (2 * math.pi - 2 * gap) * (i + 1) / n),)]      # (dark behind its joints)
    for i in range(n):
        a0, a1 = -math.pi / 2 + gap + (2 * math.pi - 2 * gap) * i / n, -math.pi / 2 + gap + (2 * math.pi - 2 * gap) * (i + 1) / n; low = 1 - .42 * math.exp(-((i / n - .55) / .05) ** 2); h = 1.42 * low
        for r, s in ((RAD + .34, 1), (RAD - .30, -1)):
            for j in range(rows): y0, y1 = (-1.0 if j == 0 else h * j / rows), h * (j + 1) / rows; b = .02 * j * -s; o = r + b + R.uniform(-.045, .045); Q = [(o * math.cos(a), y, o * math.sin(a)) for a, y in ((a0, y0), (a1, y0), (a1, y1 - .02), (a0, y1 - .02))]; m.quad(*(Q[::-1] if s > 0 else Q), hue(hue(SLATE, SLATED, R.random()), '#8f927f', max(0, R.random() - .55)))
        am = (a0 + a1) / 2; Q = [(r * math.cos(a), h, r * math.sin(a)) for r, a in ((RAD - .30, a0), (RAD + .34, a0), (RAD + .34, a1), (RAD - .30, a1))]; m.quad(*Q, SLATED, both=True)
        if far < 2: m.box(RAD * math.cos(am), h - .06, RAD * math.sin(am), .74, .24 + .12 * R.random(), (.30, .62)[far], hue(SLATE, SLATEL, R.random()), -am)
    for sd in (-1, 1): a = -math.pi / 2 + sd * gap; m.box(RAD * math.cos(a), -1, RAD * math.sin(a), .8, 2.75, .7, SLATEL, -a)
    if far == 0:
        for i in range(16): a = math.pi * .60 + R.normal() * .12; r = RAD + R.uniform(.5, 2.4); lump(m, (r * math.cos(a), .05, r * math.sin(a)), (R.uniform(.16, .36), R.uniform(.10, .2), R.uniform(.14, .3)), int(R.integers(999)), 6, hue(SLATE, SLATED, R.random()), None, .15)
    return m


def quarry(far):      # a slate quarry's own: a splitting shed of slate with an open front, a timber crane with a hanging block, a tub on rails, stacks of finished slates; front −z
    m = M(9); R = np.random.default_rng(9)
    for x, w in ((-4.4, .5), (4.4, .5)): m.box(x, -.6, 1.5, w, 3.6, 5, SLATE)
    m.box(0, -.6, 3.9, 9, 3.6, .5, SLATED); m.quad((-4.7, 2.9, -1.2), (4.7, 2.9, -1.2), (4.7, 3.9, 1.5), (-4.7, 3.9, 1.5), SLATEL, both=True); m.quad((-4.7, 2.9, 4.3), (4.7, 2.9, 4.3), (4.7, 3.9, 1.5), (-4.7, 3.9, 1.5), SLATED, both=True); [m.box(x, 0, -1, .22, 2.9, .22, OAK) for x in (-1.5, 1.5)]
    if far == 0:
        for j in range(5): y, z = 2.92 + .2 * j, -1.2 + .54 * j; [m.box(-4.4 + 1.1 * i + .5 * (j % 2), y, z + .2, 1.04, .05, .62, hue(SLATE, SLATEL, R.random())) for i in range(8)]
    for i in range(7): m.box(-3 + i * 1.0, 0, .4 + .5 * R.random(), .7, .4 + .5 * R.random(), .42, hue(SLATE, SLATEL, R.random()), .1 * R.normal())
    person(m, -.6, -.7, .4, far, '#6b5a44', '#3b3a38', '#5a4a38'); person(m, 6.6, -1.8, -1.2, far, '#8a7a5a', '#33383c', '#4a3a2a')
    m.rod((8.2, -.5, 1), (8.2, 7.2, 1), .22, .16, 7, OAK); m.rod((8.2, 1.6, 1), (12.6, 7.6, -1.4), .13, .10, 6, OAK); m.rod((8.2, 7.1, 1), (12.6, 7.55, -1.4), .025, .025, 4, IRON); m.rod((12.6, 7.5, -1.4), (12.6, 3.7, -1.4), .02, .02, 4, IRON); m.box(12.6, 2.6, -1.4, 1.9, 1.1, 1.0, SLATE, .3); [m.rod((8.2, 7.0, 1), q, .02, .02, 4, IRON) for q in ((4.4, 3.8, 3.8), (9.6, -.4, 7))]
    [m.box(3, .04, -4.0 + dz, 22, .08, .07, IRON) for dz in (-.35, .35)]; [m.box(-7.6 + i * 1.0, -.04, -4.0, .16, .09, 1.2, OAKD) for i in range(22 if far < 2 else 0)]; m.box(-3.4, .5, -4.0, 1.7, .75, 1.0, IRON); [m.ring(-3.4 + sx * .5, .24, -4.0 + sz * .42, .17, .05, 8, '#26282a', axis=(0, 0, 1)) for sx in (-1, 1) for sz in (-1, 1)]; [lump(m, (-3.4 + .4 * i, 1.3, -4.0), (.42, .26, .4), i + 3, 6, SLATEL, None, .2) for i in (-1, 0, 1)]; return m


def heap(far):      # a tip of broken slate, 26 m wide: a fan let down from a level top, thin plates lying all ways
    m = M(5); R = np.random.default_rng(5); n, k = (22, 12, 7)[far], (9, 5, 3)[far]; P = []
    for j in range(k + 1):
        t = j / k; P.append([(math.cos(math.pi * (1 + i / n)) * (3.5 + 10 * t) * (1 + .05 * R.normal()), 8.0 * (1 - t) - .8 * (t == 1) + .25 * R.normal() * (0 < t < 1), math.sin(math.pi * (1 + i / n)) * (2.0 + 9.5 * t) + 2) for i in range(n + 1)])
    for j in range(k):
        for i in range(n): m.quad(P[j][i + 1], P[j][i], P[j + 1][i], P[j + 1][i + 1], hue(hue(SLATE, SLATED, R.random()), SLATEL, R.random() * .7), both=True)
    m.quad((-3.5, 8, 2), (3.5, 8, 2), (3.5, 8, 9), (-3.5, 8, 9), SLATE, both=True); [m.quad((sd * 3.5, 8, 2), (sd * 3.5, 8, 9), (sd * 12, -.8, 9), (sd * 13.5, -.8, 2), SLATED, both=True) for sd in (-1, 1)]
    if far == 0:
        for _ in range(170): t, i = R.uniform(.08, .97), R.uniform(0, 1); r0 = 3.6 + 10 * t; a = math.pi * (1 + i); m.box(math.cos(a) * r0, 8 * (1 - t) - .1, math.sin(a) * (2.1 + 9.5 * t) + 2, R.uniform(.4, 1.3), .10, R.uniform(.3, .8), hue(SLATE, SLATEL, R.random()), R.uniform(0, 3))
    return m


def burner(far):      # a charcoal burner's camp in the oakwood: a hut of poles and turf, his mound under earth with a ladder, stacked cordwood, he himself with a rake; front −z
    m = M(7); R = np.random.default_rng(7); n = (14, 9, 6)[far]
    for i in range(n): a0, a1 = 6.283 * i / n, 6.283 * (i + 1) / n; (abs(math.sin(a0 + .2) + 1) > .18) and m.quad((-4 + 2.1 * math.cos(a1), -.3, 1 + 2.1 * math.sin(a1)), (-4 + 2.1 * math.cos(a0), -.3, 1 + 2.1 * math.sin(a0)), (-4 + .1 * math.cos(a0), 3.1, 1 + .1 * math.sin(a0)), (-4 + .1 * math.cos(a1), 3.1, 1 + .1 * math.sin(a1)), hue('#5b5a2c', '#6a5434', R.random()), both=True); far < 2 and m.rod((-4 + 2.2 * math.cos(a0), -.2, 1 + 2.2 * math.sin(a0)), (-4 - .2 * math.cos(a0), 3.6, 1 - .2 * math.sin(a0)), .05, .035, 5, OAK)
    m.quad((-4.45, 0, -.95), (-3.55, 0, -.95), (-3.8, 1.55, -.05), (-4.2, 1.55, -.05), '#17120e', both=True); m.lathe(2.2, -.2, 1.4, [(2.7, 0, '#4a4032'), (2.5, .7, '#3f372c'), (1.7, 1.55, '#51452f'), (.7, 1.95, '#2f2a24'), (.02, 2.0, '#1f1b18')], n + 4, '#4a4032'); [m.rod((1.1 + s, 0, -1.4), (1.5 + s, 1.6, .2), .035, .03, 5, OAK) for s in (0, .5)]
    if far < 2: [m.rod((5.6, .14 + .24 * j, .2 + .25 * i + .12 * (j % 2)), (6.9, .14 + .24 * j, .2 + .25 * i + .12 * (j % 2)), .115, .115, 6, hue(OAK, '#9a7a54', R.random())) for i in range(7) for j in range(5)]
    person(m, .2, -1.6, .5, far, '#4d5a4a', '#3a332c', '#2e2822'); m.rod((.75, 0, -1.9), (.6, 1.9, -1.4), .02, .02, 4, OAK); return m


def station(far):
    """The end of the little railway at Boot: a low platform along x, a small station house of slate and white boards with a canopy, a lamp, benches and trunks, a sign, a stone water tower; the line runs along −z"""
    m = M(10); R = np.random.default_rng(10); GREEN, CREAM = '#27503a', '#efe6cc'; m.box(0, -1.4, 0, 34, 1.75, 5.2, '#8b867a'); m.box(0, .33, -2.45, 34, .06, .35, CREAM)
    m.box(0, .35, 1.4, 12, 1.0, 3.6, SLATE); m.box(0, 1.35, 1.4, 11.8, 1.9, 3.4, CREAM)
    if far == 0: [m.box(-5.85 + .3 * i, 1.35, -.32, .03, 1.9, .03, '#d8cfb4') for i in range(40)]
    for x in (-4.2, -1.9, 1.9, 4.2): m.box(x, 1.30, -.33, 1.0, 1.25, .08, GREEN); m.box(x, 1.38, -.38, .82, 1.08, .05, '#5d7680')
    m.box(0, .35, -.33, 1.2, 2.3, .08, GREEN)
    for sd in (-1, 1): m.quad((-6.6, 3.2, 1.4 + sd * 2.2), (6.6, 3.2, 1.4 + sd * 2.2), (6.6, 4.9, 1.4), (-6.6, 4.9, 1.4), SLATED if sd > 0 else SLATEL, both=True); m.quad((sd * 6.0, 3.2, -.3), (sd * 6.0, 3.2, 3.1), (sd * 6.0, 4.8, 1.41), (sd * 6.0, 4.8, 1.39), CREAM, both=True)
    m.quad((-6.8, 2.95, -2.3), (6.8, 2.95, -2.3), (6.8, 3.4, -.4), (-6.8, 3.4, -.4), GREEN, both=True); [m.box(-6.7 + .42 * i, 2.62, -2.32, .22, .36, .04, CREAM) for i in range(33 if far < 2 else 0)]; [m.rod((x, .35, -2.05), (x, 3.0, -2.05), .06, .05, 6, GREEN) for x in (-5.6, 0, 5.6)]; m.box(4.6, 4.2, 1.6, .7, 1.7, .7, '#8a4a36')
    for x in (-10.5, 10.5): m.box(x, .35, .4, 2.0, .45, .5, OAK); m.box(x, .8, .62, 2.0, .5, .07, OAK); m.rod((x + 2.4, .35, -.6), (x + 2.4, 3.4, -.6), .05, .04, 6, GREEN); m.box(x + 2.4, 3.4, -.6, .34, .44, .34, '#ffe9b0', glow=.8)
    for i in range(5): m.box(7.8 + .7 * (i % 3), .35 + .42 * (i // 3), -.2, .62, .4, .42, (OAK, '#7a3a2c', '#8a7a4c')[i % 3])
    m.box(-14.2, .35, .2, .12, 1.9, .12, GREEN); m.box(-11.8, .35, .2, .12, 1.9, .12, GREEN); m.box(-13, 1.6, .2, 3.0, .75, .08, CREAM); far == 0 and _word(m, 'BOOT', -13, 1.74, .15, .46, GREEN)
    m.box(21.5, -1.4, .6, 3.0, 5.2, 3.0, SLATE); m.box(21.5, 3.8, .6, 3.8, 1.7, 3.8, '#5a3328'); m.box(21.5, 5.5, .6, 4.0, .12, 4.0, IRON); m.rod((21.5, 4.0, -1.3), (21.5, 3.7, -3.4), .09, .09, 6, IRON); m.rod((21.5, 3.7, -3.4), (21.5, 2.3, -3.4), .11, .13, 6, '#2a2320')
    for x, z, c, t in ((-8.4, -1.4, '#a33a30', .4), (-6.9, -1.2, '#2f5f7a', -.5), (6.4, -1.5, '#4d5a4a', .1), (9.2, -1.4, '#c49a3a', .8), (3.0, -1.5, '#27303a', 0)): person(m, x, z, t, far, c, '#3b3a38', '#4a3a2a', y=.35)
    return m


def hay(far):      # a haycock of the dale: round, combed, a net of rope with stones over it
    m = M(6); n = (16, 9, 6)[far]; R = np.random.default_rng(16); P = [(1.25, -.3), (1.5, .5), (1.42, 1.1), (1.12, 1.8), (.70, 2.5), (.28, 3.05), (.05, 3.25)] if far < 2 else [(1.3, -.3), (1.4, .9), (.7, 2.5), (.05, 3.2)]; n = (30, 14, 6)[far]; rr = R.uniform(.93, 1.05, (len(P), n))
    for j in range(len(P) - 1):      # (combed down in strands, each a tone of its own)
        for i in range(n): a0, a1 = 6.283 * i / n, 6.283 * (i + 1) / n; g = lambda k, a, w: (P[k][0] * rr[k][w % n] * math.cos(a), P[k][1] - .06 * (w % 2) * (far == 0), P[k][0] * rr[k][w % n] * math.sin(a)); m.quad(g(j, a1, i + 1), g(j, a0, i), g(j + 1, a0, i), g(j + 1, a1, i + 1), hue(hue('#8a7848', '#6a5c36', R.random()), '#a39058', R.random() * .5), both=True)
    m.rod((0, 2.9, 0), (.05, 3.9, .03), .035, .03, 5, OAK)
    if far == 0: [m.rod((1.5 * math.cos(a), 1.75, 1.5 * math.sin(a)), (0, 2.8, 0), .02, .02, 3, OAKD) for a in (0, 1.57, 3.14, 4.71)]; [lump(m, (1.72 * math.cos(a), .95, 1.72 * math.sin(a)), (.13, .11, .13), i, 5, SLATEL) for i, a in enumerate((0, 1.57, 3.14, 4.71))]
    return m


def buffer(far):      # the end of the line: two rails bent up, a red beam, a heap of ballast; the line comes from −z
    m = M(3); m.box(0, .62, .9, 2.3, .34, .30, '#a5241d'); [m.rod((s * .55, .05, -1.2), (s * .55, .75, .8), .06, .06, 5, IRON) for s in (-1, 1)]; [m.rod((s * .55, .75, .9), (s * .55, 0, 2.2), .06, .06, 5, IRON) for s in (-1, 1)]; lump(m, (0, -.2, 3.0), (2.6, 1.1, 2.4), 5, 10 if far < 2 else 6, '#6a675c', '#5b6230', .14); return m


def marquee(far, cloth='#e9e4d6', stripe='#b8b09c'):      # a show tent 14 m long: canvas walls with an open side (−z), a long ridge, guy ropes, bunting, a trestle table inside
    m = M(4); W, D, H, T = 7., 3.6, 2.3, 4.3; n = (14, 7, 3)[far]
    for i in range(n):
        x0, x1 = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; c = cloth if i % 2 else hue(cloth, stripe, .45); [m.quad((x0, H, s * D), (x1, H, s * D), (x1 * .86, T, 0), (x0 * .86, T, 0), c, both=True) for s in (-1, 1)]; m.quad((x0, -.2, D), (x1, -.2, D), (x1, H, D), (x0, H, D), c, both=True); far < 2 and m.quad((x0, H - .34, -D - .04), (x1, H - .34, -D - .04), (x1, H, -D), (x0, H, -D), stripe, both=True)
    for s in (-1, 1): m.quad((s * W, -.2, -D), (s * W, -.2, D), (s * W, H, D), (s * W, H, -D), cloth, both=True); m.quad((s * W, H, -D), (s * W, H, D), (s * W * .86, T, .02), (s * W * .86, T, -.02), cloth, both=True); m.rod((s * W * .86, T, 0), (s * W * .86, T + 1.0, 0), .035, .03, 5, OAK); m.quad((s * W * .86, T + .55, 0), (s * W * .86 + .75, T + .72, .05), (s * W * .86 + .75, T + .74, .05), (s * W * .86, T + 1.0, 0), '#b3241c', both=True)
    for i in range(5): x = -W + i * W / 2; m.rod((x, -.2, -D), (x, H, -D), .05, .05, 5, OAK); far < 2 and [m.rod((x, H, s * D), (x, 0, s * (D + 1.7)), .012, .012, 3, '#d8d0ba') for s in (-1, 1)]
    m.box(0, .72, 1.2, 9, .07, .9, OAK); [m.box(-4 + 1.6 * i, .79, 1.2, .5, .22 + .12 * (i % 3), .5, ('#b3462a', '#d8a83a', '#5a7a3a')[i % 3]) for i in range(6)]
    if far == 0: [m.quad((-W + .7 * i, H - .42, -D - .1), (-W + .7 * i + .42, H - .42, -D - .1), (-W + .7 * i + .22, H - .86, -D - .1), (-W + .7 * i + .20, H - .86, -D - .1), ('#b3241c', '#f0e6c8', '#27503a', '#d8a83a')[i % 4], both=True) for i in range(20)]
    return m


def vista(far):
    """The Hardknott as one remembers it from the finish: a dark fell with a notch in its crest and a pale road thrown up it in seven legs. It is seen from one place alone, two kilometres off (things.py); a quarter of its size here. Front −z."""
    from hardknott.scafell import noise, S
    m = M(3); Q = 4.; c = (14., 22., 34.)[far]; U, W = np.arange(-1050, 1051, c), np.arange(-60, 961, c); u, v = np.meshgrid(U, W); s = u.shape; f = 220 / c
    crest = 250 + 200 * S(70, 420, u) + 150 * S(-60, -360, u) - 330 * S(560, 1040, u) - 300 * S(-520, -1030, u) + 26 * noise(s, f * .8, 3) + 12 * noise(s, f * .3, 4); up = np.clip((v + 30 * noise(s, f * .7, 5)) / 640, 0, 1.4); y = crest * (up ** 1.12) * (1 - .10 * S(1, 1.4, up)); rib = noise(s, f * .35, 6); y += S(.12, .5, up) * (14 * rib + 7 * noise(s, f * .14, 7)) * S(90, 230, np.abs(u - 20)); step = 46; q = (y + 16 * noise(s, f * .5, 8)) / step; y += (S(.55, .95, q % 1) - q % 1) * step * .34 * S(150, 270, np.abs(u - 20)) * S(.1, .3, up); y -= 40 * S(80, 0, v)
    # the road: seven legs up to the notch
    legs = [(150, 40), (-150, 105), (140, 175), (-125, 245), (118, 315), (-100, 385), (88, 455), (30, 560), (20, 700)]; P = np.array(legs, float); d = np.full(s, 1e9)
    for a, b in zip(P, P[1:]): t = np.clip(((u - a[0]) * (b - a)[0] + (v - a[1]) * (b - a)[1]) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.hypot(u - a[0] - t * (b - a)[0], v - a[1] - t * (b - a)[1]))
    gy, gx = np.gradient(y, c); sl = np.hypot(gx, gy); n1, n2, n3 = noise(s, f * .5, 11), noise(s, f * .2, 12), noise(s, 2.2, 13); T = lambda h: np.array(rgb(h), float); mix_ = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
    C = mix_(np.ones((*s, 3)) * T('#5a4a2c'), T('#7c5a30'), .5 + .8 * n1 + .3 * n3); C = mix_(C, T('#5c6433'), S(.0, .4, n2 - .2 * up)); C = mix_(C, T('#8a7d50'), S(.65, 1, up) * .7); C = mix_(C, T('#565c5e'), S(.62, .95, sl + .25 * n3)); C = mix_(C, T('#74797a'), S(.75, 1.1, sl + .3 * n2) * .6); C = C * (1 - .22 * np.clip(-rib, 0, 1))[..., None]
    V = np.stack([u, y, v], -1) / Q
    for j in range(s[0] - 1):
        for i in range(s[1] - 1): m.add([V[j, i], V[j, i + 1], V[j + 1, i + 1], V[j + 1, i]], [(-gx[j, i], 1, -gy[j, i])] * 4, np.array([C[j, i], C[j, i + 1], C[j + 1, i + 1], C[j + 1, i]]), [0, 2, 1, 0, 3, 2])
    from scipy.ndimage import map_coordinates
    H = lambda a, b: float(map_coordinates(y, [[(b - W[0]) / c], [(a - U[0]) / c]], order=1)[0])
    for a, b in zip(P, P[1:]):
        n = 14 if far < 2 else 6
        for i in range(n):
            p, q_ = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g = lambda r, dv, dy: (r[0] / Q, (H(*r) + dy) / Q, (r[1] + dv) / Q)
            m.quad(g(p, -7, 1.0), g(q_, -7, 1.0), g(q_, -6, 8.5), g(p, -6, 8.5), '#b9b9ae', both=True); m.quad(g(p, -6, 8.5), g(q_, -6, 8.5), g(q_, 9, 9.5), g(p, 9, 9.5), '#8d8e8a', both=True)
    return m


def meadow(far):
    """the walls round the meadows of Boot, as the finish looks over them: each laid on the land where it stands, courses of slate, a pale row of stones on edge along the top. Places: metres east and south of the finish; heights over the sea less sixty"""
    from hardknott import things, way
    m = M(8); R = np.random.default_rng(8); h = things.land(); X, Z = way.plan(way.END); step = (1.3, 3.2, 8.)[far]; rows = (4, 2, 1)[far]
    for L in things.meadows():
        for a, b in zip(L, L[1:]):
            a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.hypot(*(b - a)) / step)); d = (b - a) / np.hypot(*(b - a)); s = np.array([-d[1], d[0]]) * .30
            for i in range(n):
                p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; g0, g1 = h(*p) - 60, h(*q) - 60; hi = 1.25 + .12 * R.normal(); at = lambda w, k, y: (w[0] + s[0] * k - X, y, w[1] + s[1] * k - Z)
                for k in (-1, 1):
                    for j in range(rows): y0, y1 = (-.7 if j == 0 else hi * j / rows), hi * (j + 1) / rows; F = [at(p, k, g0 + y0), at(q, k, g1 + y0), at(q, k, g1 + y1), at(p, k, g0 + y1)]; m.quad(*(F if k > 0 else F[::-1]), hue(hue('#6d7371', SLATED, R.random() * .7), '#8e9284', R.random() * .5), both=far == 2)
                m.quad(at(p, -1.3, g0 + hi), at(q, -1.3, g1 + hi), at(q, 1.3, g1 + hi), at(p, 1.3, g0 + hi), hue('#9a9e94', '#7a807c', R.random()), both=True)
    # the lanes of the village, and a garden wall round every house
    for L, wide in things.lanes():
        L = [np.array(q, float) for q in L]
        for a, b in zip(L, L[1:]):
            n = max(1, round(np.hypot(*(b - a)) / (3 if far == 0 else 6))); d = (b - a) / np.hypot(*(b - a)); s = np.array([-d[1], d[0]]) * wide / 2
            for i in range(n):
                p, q = a + (b - a) * (i / n - .01), a + (b - a) * ((i + 1) / n + .01); F = [(w[0] + s[0] * k - X, max(h(w[0] + s[0] * k, w[1] + s[1] * k), h(*w)) - 60 + .16, w[1] + s[1] * k - Z) for w, k in ((p, 1), (q, 1), (q, -1), (p, -1))]; m.quad(*F, hue('#7c786c', '#8f8a7a', R.random()), both=True)
    return m


def _word(m, t, x, y, z, h, col):
    from paris.street_kit import runs
    R, w = runs(t); x0 = x + w * h / 2
    for a, b, c, d in R: m.quad((x0 - a * h, y + c * h, z), (x0 - b * h, y + c * h, z), (x0 - b * h, y + d * h, z), (x0 - a * h, y + d * h, z), col, both=True)


CARS = {'hk_caroscuro': {}, 'hk_carred': dict(paint='#7d2320', dark='#2b1616', hood='#3a332c', crew=((.36, .22, '#33404c', '#4a3a2a'), (-.36, .22, '#d8c9a4', '#a33a30')), back=False), 'hk_carcream': dict(paint='#d9cda6', dark='#26352f', hood='#6a5a42', crew=((.36, .22, '#5a5248', '#6b5a44'), (-.36, .22, '#3f6a58', '#efe6d2')))}
KIT = {'hk_castra': fort, 'hk_gear': gear, 'hk_crest': crest, 'hk_eagle': eagle, 'hk_autowheel': wheel, **{k: (lambda o: lambda far: car(far, **o))(o) for k, o in CARS.items()}, 'hk_fold': fold, 'hk_quarry': quarry, 'hk_heap': heap, 'hk_burner': burner, 'hk_station': station, 'hk_hay': hay, 'hk_buffer': buffer, 'hk_marquee': marquee, 'hk_vista': vista, 'hk_meadow': meadow}
TRAIN = {'sv_loco': 'hk_loco', 'sv_tender': 'hk_tender', 'sv_coach': 'hk_coach', 'sv_rods': 'hk_rods'}      # Silverton's engine and carriages, in green and cream


def train(A):
    import base64
    B = json.load(open(os.path.join(ROOT, 'models/silverton/outback.json')))['assets']; swap = [((0x7c, 0x3a, 0x2a), (0x24, 0x50, 0x38)), ((0xd9, 0xb4, 0x5c), (0xec, 0xdf, 0xb8)), ((0xb9, 0xb2, 0xa0), (0xe6, 0xdd, 0xc2)), ((0x7a, 0x26, 0x20), (0x1f, 0x48, 0x34))]
    for old, new in TRAIN.items():
        for tail in ('', '-lod1', '-lod2', '-glow', '-glow-lod1', '-glow-lod2'):
            if old + tail not in B: continue
            q = dict(B[old + tail]); c = np.frombuffer(base64.b64decode(q['color']), np.uint8).reshape(-1, 3).astype(int).copy()
            for a, b in swap: c[np.abs(c - a).max(1) < 9] = b
            if old == 'sv_loco' and not tail.startswith('-glow'):      # (no cowcatcher in Eskdale: a red beam with two buffers)
                p, v = (np.frombuffer(base64.b64decode(q[k_]), y_).reshape(-1, 3) for k_, y_ in (('position', '<i2'), ('normal', 'i1'))); z = p.reshape(-1, 3, 3)[:, :, 2].mean(1) / SCALE; keep = np.repeat(~((z < -4.75) & (c.reshape(-1, 3, 3)[:, 0, 0] > 130) & (c.reshape(-1, 3, 3)[:, 0, 1] < 70)), 3); b_ = M(1); b_.box(0, .72, -4.95, 2.1, .42, .22, '#a5241d'); [b_.lathe(s_ * .72, .93, -5.02, [(.07, 0), (.07, .22), (.20, .24), (.20, .29), (.001, .30)], 10, '#2c2f31', axis=(0, 0, -1)) for s_ in (-1, 1)]; e_ = pack(b_); d_ = lambda k_, y_: np.frombuffer(base64.b64decode(e_[k_]), y_).reshape(-1, 3)
                q['position'], q['normal'] = (base64.b64encode(np.r_[a_[keep], d_(k_, y_)].tobytes()).decode() for a_, k_, y_ in ((p, 'position', '<i2'), (v, 'normal', 'i1'))); c = np.r_[c[keep], d_('color', 'u1')]; q['triangles'] = len(c) // 3
            q['color'] = base64.b64encode(c.astype(np.uint8).tobytes()).decode(); A[new + tail] = q


def main():
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    train(A); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Hardknott, second round: the fort, the cohort, old cars, a sheepfold, a quarry, a charcoal burner, Boot’s station — tools/hardknott/kit2.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items() if '-lod' not in k}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
