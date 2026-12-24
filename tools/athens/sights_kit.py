#!/usr/bin/env python3
"""[athens treatment, 24 Dec 2026] What one rides towards, as a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/paris/street_kit.py): the Acropolis's rock and its temples, the chapel hill, the soldiers' mound,
and what the avenue passes: a white footbridge, the ring road's bridge, a dark glass tower, a concert hall, a hospital's gate house, a statue of our own (a runner with a torch, no real artist's), a triumphal gate for the stadium's street.
Metres, x east and z south for the Acropolis and the hill (they stand as the map has them: yaw 0), front −z for the rest. Glow: the floodlights, which follow the evening (cityBlocks.live).
  python3 tools/athens/sights_kit.py [-v]      → models/athens/sights.json"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tbox, face, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT, GLOW = {}, {}, {}, {}
MARBLE, OLD, HONEY, SHADE, ROCK, STEEL, IRON, WHITE, WARM = '#f0dcb0', '#e0c792', '#d8b577', '#a58f6c', '#b3a488', '#c9ccc9', '#2c3234', '#f2efe7', '#ffd99a'


def thing(name, reach=400, glow=None, foot=0):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


def mesh(m, G, C, K, close=True):
    """a net of points G[j][i] (rings, points round), smooth: its colours C (0-255) and glows K alike"""
    G = np.asarray(G, float); J, I, _ = G.shape; N = np.zeros_like(G); idx = []
    for j in range(J - 1):
        for i in range(I if close else I - 1):
            a, b, c, d = (j, i), (j, (i + 1) % I), (j + 1, (i + 1) % I), (j + 1, i)
            for t in ((a, d, b), (b, d, c)):
                n = np.cross(G[t[1]] - G[t[0]], G[t[2]] - G[t[0]]); [N.__setitem__(q, N[q] + n) for q in t]; idx.append(t)
    k = len(m.V); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    if N[:, :, 1].mean() < 0 and False: N = -N
    m.V += list(G.reshape(-1, 3)); m.N += list(N.reshape(-1, 3)); m.C += list(np.clip(np.asarray(C, float).reshape(-1, 3), 0, 255)); m.K += [(int(255 * g), 0, 0, 0) for g in np.asarray(K, float).reshape(-1)]
    m.I += [k + q[0] * I + q[1] for t in idx for q in t]


def wob(a, y, seed, n=5):
    R = np.random.default_rng(seed); s = 0
    for k in range(n): f = R.integers(2, 5) * (k + 1); s = s + np.sin(a * f + R.uniform(0, 6.28) + y * R.uniform(-.05, .05) * (k + 1)) / (k + 1.2)
    return s / 1.7


# ---------------------------------------------------------------------------------------------------------------- the Acropolis
def outline(a):      # the rock seen from above: 272 m long, 118 wide, a little like a ship, its bow to the east
    x, z = np.cos(a), np.sin(a); r = 1 / (np.abs(x / 136) ** 2.6 + np.abs(z / np.where(x > 0, 58, 50)) ** 2.6) ** (1 / 2.6); return r * (1 + .035 * wob(a, 0, 5))


@thing('vrachos', 14000)
def vrachos(far):      # the rock: wooded talus, cliffs with their ribs and clefts, the straight walls of dressed stone round its top
    m = M(1); n = 168 if not far else 60; A = np.arange(n) / n * 2 * math.pi; r0 = outline(A); rng = np.random.default_rng(3)
    rows = [(-14, 1.95, 0), (-2, 1.62, 0), (6, 1.40, 0), (12, 1.24, 0), (16, 1.13, .2), (19, 1.075, 1), (23, 1.05, 1), (27, 1.03, 1), (31, 1.02, 1), (34, 1.005, 1), (36, 1.0, .5)]
    if far: rows = [rows[i] for i in (0, 2, 4, 6, 8, 10)]
    G, C, K = [], [], []; base = rgb('#b9a888'); och = rgb('#c99f6a'); grey = rgb('#8f8878'); green = rgb('#66703c'); dry = rgb('#a89a62')
    for y, f, c in rows:
        rib = .030 * np.sin(A * 47 + 1.7 * np.sin(A * 9) + y * .10) + .020 * np.sin(A * 83 + y * .25) + .035 * wob(A, y, 11); r = r0 * f * (1 + c * rib + (1 - c) * .03 * wob(A, y * .2, 7)); dy = c * 1.3 * np.sin(A * 31 + y)
        G.append(np.stack([np.cos(A) * r, y + dy * (0 if y > 34 else 1), np.sin(A) * r], 1)); v = .5 + .5 * np.sin(A * 47 + 1.7 * np.sin(A * 9) + y * .10); w = .5 + .5 * wob(A, y, 21)
        rock = (base[None] * (1 - .30 * w[:, None]) + och[None] * .30 * w[:, None]) * (.70 + .36 * v[:, None]) ; rock = rock + (grey - rock) * (.35 * (.5 + .5 * np.sin(A * 19 + y * .4)))[:, None]; soil = green[None] * (.75 + .35 * w[:, None]) + (dry - green)[None] * (.45 * v[:, None])
        C.append(rock * c + soil * (1 - c) if c else soil); K.append(np.full(n, .15 * c * (.25 + .75 * v ** 1.6) * (1 - max(0, y - 16) / 26) + .01) if y > 12 else np.zeros(n))
    mesh(m, G, C, K)
    # the walls: twelve metres of coursed stone, buttressed, straight between their corners
    R1 = r0 * .985; cor = np.round(A / (2 * math.pi) * 14) if False else None; W, WC, WK = [], [], []
    for y, k in ((34.5, 1.012), (40, 1.0), (45.6, .99), (46.4, .99), (46.4, .965)): W.append(np.stack([np.cos(A) * R1 * k, np.full(n, y), np.sin(A) * R1 * k], 1)); s = .90 + .10 * np.sin(A * 61) + .05 * np.sin(A * 23 + y); WC.append(rgb('#dcc79c')[None] * s[:, None] * (1 if y < 46 else 1.06)); WK.append(np.full(n, .22 - .012 * (y - 34)) * (.55 + .45 * np.clip(np.sin(A * 14) * 1.6, 0, 1)))
    mesh(m, W, WC, WK)
    top = np.stack([np.cos(A) * R1 * .965, np.full(n, 45.2), np.sin(A) * R1 * .965], 1); m.add([(0, 47.2, 0), *top], [(0, 1, 0)] * (n + 1), rgb('#cdbd98'), [v for i in range(n) for v in (0, 1 + (i + 1) % n, 1 + i)], .06)
    if not far:
        for i in range(0, n, 9): a = A[i]; m.box(math.cos(a) * R1[i] * 1.0, 33, math.sin(a) * R1[i] * 1.0, 3.6, 12.2, 3.2, '#d3bd90', yaw=-a, glow=.20)
        for _ in range(420):      # pines and olives on the talus
            a = rng.uniform(0, 6.283); f = rng.uniform(1.20, 1.80); r = outline(np.array([a]))[0] * f; y = np.interp(f, [1.075, 1.13, 1.24, 1.40, 1.62, 1.95], [19, 16, 12, 6, -2, -14]); h = rng.uniform(2.2, 4.2); m.ball(math.cos(a) * r, y + h * .5, math.sin(a) * r, h * .55, tint(('#4c6134', '#5c6e3e', '#6f7a4e', '#3f5630')[rng.integers(4)], rng.uniform(.8, 1.1)), 6, sy=rng.uniform(.8, 1.3))
    return m


def column(m, x, y, z, r, h, s, col, glow, flat=False):
    prof = [(r * 1.0, 0), (r * .93, h * .45), (r * .80, h * .93), (r * 1.10, h * .965), (r * 1.18, h * .975)] if not flat else [(r, 0), (r * .8, h * .97)]
    m.lathe(x, y, z, prof, s, col, glow); m.box(x, y + h * .975, z, r * 2.5, h * .025, r * 2.5, col, glow=glow)


def temple(far, W, L, h, nx, nz, r, cella=True, broken=False, steps=3, seed=4, glow=.29):
    """a Doric temple, its long side along z: W by L on the step, columns h high, nx across and nz along; entablature, gables (one with its crown fallen), the hall inside lit"""
    m = M(seed); s = 14 if not far else 7; y = 0
    for i in range(steps): m.box(0, y, 0, W + (steps - i) * 1.5, .55, L + (steps - i) * 1.5, tint(OLD, .96 + .03 * i), glow=glow * .45); y += .55
    X = np.linspace(-W / 2 + r * 1.3, W / 2 - r * 1.3, nx); Z = np.linspace(-L / 2 + r * 1.3, L / 2 - r * 1.3, nz); rng = np.random.default_rng(seed)
    pts = [(x, z) for x in X for z in (Z[0], Z[-1])] + [(x, z) for z in Z[1:-1] for x in (X[0], X[-1])]
    for x, z in pts: column(m, x, y, z, r, h, s, tint(MARBLE, rng.uniform(.88, 1.05)), glow * rng.uniform(.88, 1.0), far)
    Y = y + h; e = r * 2.3
    for x in (X[0], X[-1]): m.box(x, Y, 0, e, 1.35, L - .4, MARBLE, glow=glow * .62); m.box(x, Y + 1.35, 0, e * .96, 1.4, L - .4, tint(OLD, .93), glow=glow * .42); m.box(x, Y + 2.75, 0, e * 1.35, .6, L + .5, MARBLE, glow=glow * .75)
    for z in (Z[0], Z[-1]): m.box(0, Y, z, W - .4, 1.35, e, MARBLE, glow=glow * .62); m.box(0, Y + 1.35, z, W - .4, 1.4, e * .96, tint(OLD, .93), glow=glow * .42); m.box(0, Y + 2.75, z, W + .5, .6, e * 1.35, MARBLE, glow=glow * .8)
    if not far:      # triglyphs
        for z in (Z[0] - e * .5, Z[-1] + e * .5): [m.box(-W / 2 + 1.1 + i * (W - 2.2) / (nx * 2 - 2), Y + 1.40, z, .85, 1.28, .16, HONEY, glow=glow * .55) for i in range(nx * 2 - 1)]
        for x in (X[0] - e * .5, X[-1] + e * .5): [m.box(x, Y + 1.40, -L / 2 + 1.1 + i * (L - 2.2) / (nz * 2 - 2), .16, 1.28, .85, HONEY, glow=glow * .5) for i in range(nz * 2 - 1)]
    G = Y + 3.35; H = W * .125
    for z, q in ((-L / 2 + .4, -1), (L / 2 - .4, 1)):
        a, b, c = (-W / 2, G, z), (W / 2, G, z), (0, G + H, z)
        if broken and q > 0: tri = [[(-W / 2, G, z), (-W * .16, G, z), (-W * .16, G + H * .68, z)], [(W / 2, G, z), (W * .20, G, z), (W * .20, G + H * .60, z)]]
        else: tri = [[a, b, c]]
        for t in tri:
            for d, nn in ((0, q), (-q * 1.6, -q)): m.add([(p[0], p[1], p[2] + d) for p in t], [(0, 0, nn)] * 3, rgb(tint(OLD, .95)), [0, 1, 2, 0, 2, 1], glow * .75)
        edges = [((-W / 2 - .3, G), (0, G + H + .2)), ((W / 2 + .3, G), (0, G + H + .2))] if not (broken and q > 0) else [((-W / 2 - .3, G), (-W * .16, G + H * .70)), ((W / 2 + .3, G), (W * .20, G + H * .62))]
        for (x0, y0), (x1, y1) in edges:
            for zz in (z + q * .7,): m.quad((x0, y0, zz), (x1, y1, zz), (x1, y1 + .75, zz), (x0, y0 + .75, zz), MARBLE, glow * .85, both=True); m.quad((x0, y0 + .75, zz), (x1, y1 + .75, zz), (x1, y1 + .75, zz - q * 2.4), (x0, y0 + .75, zz - q * 2.4), MARBLE, glow * .6, both=True)
    if cella:
        w, l = W * .62, L * .74
        for x in (-w / 2, w / 2): m.box(x, y, 0, 1.1, h * .92, l, tint(HONEY, .80), glow=glow * .55)
        for z in (-l / 2, l / 2): [m.box(q * w * .34, y, z, w * .32, h * .92, 1.1, tint(HONEY, .80), glow=glow * .55) for q in (-1, 1)]; m.box(0, y + h * .78, z, w, h * .14, 1.1, HONEY, glow=glow * .5)
        for z in (-l / 2 - 3.2, l / 2 + 3.2): [column(m, x, y, z, r * .82, h * .92, 8 if not far else 5, tint(MARBLE, .85), glow * .5, True) for x in np.linspace(-w / 2 + 1, w / 2 - 1, 6)]
    return m


@thing('parthenon', 14000)
def parthenon(far): return temple(far, 30.9, 69.5, 10.4, 8, 17, .97, broken=True)
@thing('nike', 9000)
def nike(far): return temple(far, 7.2, 9.6, 5.2, 4, 4, .36, cella=False, steps=2, seed=8)
@thing('erechtheion', 9000)
def erechtheion(far):      # the house with the porch of the maidens
    m = M(6); s = 10 if not far else 5; m.box(0, 0, 0, 24.5, 1.0, 13.4, OLD, glow=0.18); m.box(0, 1, 0, 22.6, 7.4, 11.2, tint(MARBLE, .97), glow=0.30); m.box(0, 8.4, 0, 23.6, 1.3, 12.2, OLD, glow=0.27)
    for q in (-1, 1): m.quad((-12, 9.7, q * 6.3), (12, 9.7, q * 6.3), (12, 12.0, 0), (-12, 12.0, 0), tint('#b88a62', .95), .2, both=True)
    for x in (-11.8, 11.8): m.add([(x, 9.7, -6.2), (x, 9.7, 6.2), (x, 12, 0)], [(np.sign(x), 0, 0)] * 3, rgb(OLD), [0, 1, 2, 0, 2, 1], .3)
    for z in np.linspace(-5.2, 5.2, 6): column(m, 13.4, 1, z, .40, 6.9, s, MARBLE, .37)
    m.box(13.4, 7.9, 0, 1.3, 1.6, 12.2, OLD, glow=0.30); m.box(-6.5, 0, 8.6, 6.4, 2.6, 5.0, OLD, glow=0.24); m.box(-6.5, 5.3, 8.6, 6.8, .8, 5.4, MARBLE, glow=0.30)
    for x in np.linspace(-9.0, -4.0, 4): m.lathe(x, 2.6, 10.6, [(.36, 0), (.42, .5), (.30, 1.3), (.36, 1.8), (.16, 2.1), (.24, 2.35), (.30, 2.7)], s, '#e9dcbc', .42)
    return m
@thing('propylaia', 9000)
def propylaia(far):      # the gate at the west
    m = M(7); s = 10 if not far else 5; m.box(0, 0, 0, 26, 1.4, 24, OLD, glow=0.18)
    for z in (-11, 11): [column(m, x, 1.4, z, .78, 8.6, s, MARBLE, .36) for x in np.linspace(-10, 10, 6)]; m.box(0, 10, z, 23, 2.3, 2.2, OLD, glow=0.33); m.add([(-11.5, 12.3, z), (11.5, 12.3, z), (0, 15.0, z)], [(0, 0, np.sign(z))] * 3, rgb(MARBLE), [0, 1, 2, 0, 2, 1], .33)
    for x in (-11.2, 11.2): m.box(x, 1.4, 0, 1.2, 8.6, 20, HONEY, glow=0.30)
    for q in (-1, 1): m.box(q * 18, 0, 5, 9, 9.5, 11, tint(OLD, .95), glow=0.25)
    return m
@thing('simaia_vrachou', 9000)
def simaia_vrachou(far):      # the flag on the east bastion
    m = M(9); m.lathe(0, 0, 0, [(.22, 0), (.12, 15)], 6, WHITE, .35); w, h = 8.4, 5.6; u = h / 9
    for i in range(9): y0 = 14.8 - (i + 1) * u; m.quad((0.2, y0, 0), (w, y0 - .5, .5), (w, y0 + u - .5, .5), (.2, y0 + u, 0), '#1f58a8' if i % 2 == 0 else '#f6f6f2', .45, both=True)
    m.quad((.2, 14.8 - 5 * u, -.04), (5 * u, 14.8 - 5 * u - .18, .15), (5 * u, 14.62, .15), (.2, 14.8, -.04), '#1f58a8', .45, both=True); m.box(2.5 * u, 14.6 - 5 * u, .02, u, 5 * u, .2, '#f6f6f2', glow=.45); m.box(2.5 * u, 14.6 - 3 * u, .02, 5 * u, u, .2, '#f6f6f2', glow=.45); return m


# ---------------------------------------------------------------------------------------------------------------- the chapel hill
def hill(a, y):      # longer east to west, steeper to the south, a shoulder to the north-east
    return (1 + .10 * np.cos(a * 2) + .13 * np.cos(a + .8) * (1 - np.clip(y, 0, 160) / 190) + .06 * np.sin(a * 3 + 1.2)) * np.where(np.sin(a) > 0, 1 - .10 * np.sin(a), 1)
@thing('lofos', 12000)
def lofos(far):      # Lycabettus: pines to two thirds of its height, bare pale rock above, a road's lamps winding up, the white chapel with its bell tower on the point
    m = M(12); n = 120 if not far else 44; A = np.arange(n) / n * 2 * math.pi; rng = np.random.default_rng(12); G, C, K = [], [], []; pine, gr, rk, pale = rgb('#4a5f33'), rgb('#77743f'), rgb('#b3a184'), rgb('#cdbf9f')
    PR = [(-40, 300), (0, 232), (22, 196), (44, 166), (64, 141), (82, 120), (98, 102), (112, 87), (124, 74), (136, 60), (147, 46), (155, 33), (160, 22)]; FULL = PR; PR = PR if not far else PR[::2]
    for y, r in PR:      # (its rock breaks through the pines in patches, more of it the higher, never in a ring)
        n1, n2 = wob(A, y * .35, 31), wob(A * 1.0, y * .8, 77, 7); c = np.clip((y - 88) / 60 + .85 * n2 + .25 * n1, 0, 1) if y < 156 else np.ones(n); q = r * hill(A, y) * (1 + .055 * n1 + .045 * c * n2 + .016 * c * np.sin(A * 29 + 3 * n1)); G.append(np.stack([np.cos(A) * q, y + 3.2 * n2 * (y > 30) * (y < 150), np.sin(A) * q], 1)); w = (.5 + .5 * n2)[:, None]; g = (.5 + .5 * wob(A, y, 41))[:, None]; cc = c[:, None]
        C.append((rk * (.80 + .24 * w) + (pale - rk) * .45 * g) * cc + (pine * (.8 + .3 * w) + (gr - pine) * .5 * g) * (1 - cc)); K.append(.24 * c)
    mesh(m, G, C, K); m.lathe(0, 157.5, 0, [(23, 0), (22, 3.2), (.01, 3.6)], 20 if not far else 10, '#e3d8c0', .35)
    for _ in range(1300 if not far else 210):
        a = rng.uniform(0, 6.283); y = 134 * rng.random() ** 1.15 - 14; r = np.interp(y, [q[0] for q in FULL], [q[1] for q in FULL]) * float(hill(np.array(a), y)) * 1.005; h = rng.uniform(4.5, 8.5) * (1 if not far else 1.9); m.ball(math.cos(a) * r, y + h * .5, math.sin(a) * r, h * .55, tint(('#40562e', '#4c6236', '#566b3c', '#36492a')[rng.integers(4)], rng.uniform(.82, 1.12)), 6 if not far else 5, sy=rng.uniform(.8, 1.25))
    for i in range(46):      # lamps along the winding road
        t = i / 45; a = 1.1 + t * 7.4; y = 6 + t * 146; r = np.interp(y, [q[0] for q in FULL], [q[1] for q in FULL]) * float(hill(np.array(a), y)) + 4; m.ball(math.cos(a) * r, y + 3, math.sin(a) * r, .85, '#ffe0a0', 5, 1)
    y = 161; m.box(0, y, 0, 13, 7.5, 8, '#f6f3ea', glow=.62); [m.quad((-6.9, y + 7.5, q * 4.4), (6.9, y + 7.5, q * 4.4), (6.9, y + 10.2, 0), (-6.9, y + 10.2, 0), '#c98a66', .3, both=True) for q in (-1, 1)]; m.lathe(0, y + 8.6, 0, [(2.9, 0), (2.9, 2.6), (3.2, 2.8), (2.8, 4.0), (1.7, 5.2), (.01, 5.8)], 12, '#f3efe4', .6)
    for d, h in ((3.4, 11), (2.6, 4), (1.7, 3)): m.box(9.5, y, 0, d, h, d, '#f8f5ec', glow=.68); y += h
    m.lathe(9.5, y, 0, [(1.2, 0), (.01, 2.4)], 8, '#c98a66', .4); return m


# ---------------------------------------------------------------------------------------------------------------- beside the road
@thing('tymvos', 700)
def tymvos(far):      # the soldiers' mound: a grassy cone nine metres high, a path round it, a stele at its foot, low cypresses in a ring
    m = M(14); n = 48 if not far else 20; A = np.arange(n) / n * 2 * math.pi; G, C, K = [], [], []; g1, g2 = rgb('#6f7440'), rgb('#8f8350')
    for y, r in ((-.6, 27.5), (.5, 25.5), (2.6, 21.5), (5.0, 16.4), (7.4, 11), (9.2, 6.2), (10.3, 2.6), (10.6, .05)): q = r * (1 + .03 * wob(A, y, 51)); G.append(np.stack([np.cos(A) * q, np.full(n, y) + .22 * np.sin(A * 7 + y), np.sin(A) * q], 1)); w = (.5 + .5 * wob(A, y * 2, 61))[:, None]; C.append((g1 + (g2 - g1) * w) * (.82 + .02 * y)); K.append(np.zeros(n))
    mesh(m, G, C, K); m.lathe(0, 0, 0, [(29.4, .05), (31.8, .08), (31.8, -.4)], n, '#d2c4a2'); m.box(0, .05, -30.4, 1.6, .5, 1.0, MARBLE); m.box(0, .55, -30.4, 1.0, 2.3, .34, MARBLE); m.lathe(0, 2.85, -30.4, [(.5, 0), (.36, .25), (.01, .5)], 8, MARBLE)
    if not far: [m.box(-.36 + .24 * (i % 4) + (.0), 1.3 + .34 * (i // 4), -30.59, .15, .10, .03, '#8a7a5c') for i in range(12)]; [m.box(q * 3.2, .05, -31.2, 2.2, .42, .55, '#d9ccae') for q in (-1, 1)]
    return m
@thing('kyparissi', 420, foot=.5)
def kyparissi(far):      # one slim cypress
    m = M(15); s = 9 if not far else 5; m.lathe(0, 0, 0, [(.18, 0), (.14, 1.0)], 5, '#5a4636'); H = 9.5; prof = [(.35, .5), (.85, 1.6), (1.02, 3.4), (.92, 5.6), (.62, 7.8), (.26, 9.1), (.01, H)]; m.lathe(0, 0, 0, prof, s, '#2f4526')
    if not far:
        for i in range(170): t = m.R.random() ** .8; y = .7 + t * 8.4; r = np.interp(y, [p[1] for p in prof], [p[0] for p in prof]); a = i * 2.39996; u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]); c = u * r * 1.02 + [0, y, 0]; m.add([c - v * .16, c + v * .16, c + u * .10 + [0, .62, 0]], [u * .8 + [0, .5, 0]] * 3, rgb(('#35502b', '#3f5c33', '#2b4023', '#4a6838')[i % 4]), [0, 1, 2, 0, 2, 1])
    return m
@thing('pezogefyra', 1500, [26, '#e6f0ff', .5])
def pezogefyra(far):      # a white footbridge over both carriageways: a slim deck hung by its cables from two leaning masts, stairs at its ends (our own design)
    m = M(16); s = 8 if not far else 5; a, b, y = -27.5, 17.0, 6.9; L = b - a
    m.box((a + b) / 2, y, 0, L, .42, 3.2, WHITE, glow=.30); m.box((a + b) / 2, y - .32, 0, L, .32, 1.5, '#d9dcd9', glow=.24)
    for z in (-1.55, 1.55): m.box((a + b) / 2, y + 1.42, z, L, .06, .06, STEEL, glow=.3); m.box((a + b) / 2, y + .46, z, L, .05, .05, '#fff2d0', glow=1); [m.box(x, y + .42, z, .05, 1.0, .05, STEEL) for x in np.arange(a + .5, b, 1.5 if not far else 6)]
    for x0, lean, ends in ((-22.5, 7.5, np.linspace(-19, -3.5, 7)), (13.4, -7.5, np.linspace(10.5, -2.2, 6))):
        top = (x0 - lean * .55, 27.5); foot = (x0, 0)
        for z in (-1.0, 1.0): m.rod((foot[0], 0, z * 1.9), (top[0], top[1], 0), .52, .16, s, WHITE); m.K[-2 * s:] = [(int(255 * .42), 0, 40, 0)] * (2 * s)
        for i, x in enumerate(ends): [m.rod((top[0] + (foot[0] - top[0]) * (.03 + i * .045), top[1] * (.97 - i * .045), 0), (x, y + .3, z), .035, .035, 3, '#f5f5f0') for z in (-1.5, 1.5)]
        for z in (-1.4, 1.4): m.rod((top[0], top[1] - .6, 0), (x0 - lean * 1.15, .1, z), .05, .05, 3, '#f5f5f0')
    for x, d in ((a, -1), (b, 1)):
        for i in range(24 if not far else 6): k = 24 if not far else 6; m.box(x + d * (.9), y * (1 - (i + 1) / k), 1.6 + (i + .5) * 11.5 / k, 1.8, y / k + .06, 11.6 / k, '#d6d2c6'); 
        m.box(x + d * .9, 0, 1.0, 2.2, y, .5, '#cfcabd')
    return m
@thing('gefyra', 1200, [22, '#ffdca8', .5])
def gefyra(far):      # the ring road goes over: two flat decks on round piers, a rail, lamps, cars held on it for the race
    m = M(17)
    for z in (-9.5, 9.5):
        m.box(0, 6.6, z, 92, 1.5, 13.5, '#c4bdae'); m.box(0, 8.1, z, 92, .5, 14.4, '#d0c9ba'); [m.box(0, 8.6, z + q * 7.0, 92, .75, .22, '#bfb9ab') for q in (-1, 1)]; [m.box(0, 9.55, z + q * 7.0, 92, .08, .08, STEEL) for q in (-1, 1)]
        for x in (-30, -12.5, 12.5, 30): [m.lathe(x, -1, z + q * 3.6, [(.72, 0), (.72, 7.7)], 12 if not far else 6, '#b9b2a2') for q in (-1, 1)]; m.box(x, 5.9, z, 2.0, .8, 11, '#b3ac9c')
        for i in range(9): x = -38 + i * 9.1 + (z > 0) * 3; c = ('#e9e7e0', '#23272b', '#a8322c', '#f0b41e', '#8d9aa3', '#2f4f78')[(i * 5 + (z > 0)) % 6]; m.box(x, 8.9, z + 1.9, 4.3, .75, 1.8, c, gloss=.4); m.box(x - .15, 9.6, z + 1.9, 2.4, .62, 1.6, '#22292f', gloss=.6); m.box(x + 2.17, 9.15, z + 1.9, .04, .16, 1.5, '#ff4a3a', glow=.9)
    for x in (-40, -14, 14, 40): m.rod((x, 8.6, 0), (x, 17, 0), .12, .08, 5, '#7c8486'); [m.box(x, 16.9, q * 1.3, .3, .1, 1.6, '#fff0d0', glow=1) for q in (-1, 1)]
    if not far: [m.box(q * 21, 6.75, -16.33, 9, 1.05, .05, '#1f5f9a', glow=.3) for q in (-1, 1)]; write(m, 'ΑΘΗΝΑ', 21, 7.0, -16.38, .56, '#ffffff', .6, 8); write(m, 'ΜΑΡΑΘΩΝΑΣ', -21, 7.0, -16.38, .56, '#ffffff', .6, 8)
    return m
@thing('pyrgos', 5000)
def pyrgos(far):      # the tower: twenty-six floors of dark glass between pale ribs
    m = M(18); W, D, n = 24, 15, 26; h = 3.55; m.box(0, 0, 0, W + 8, 5.4, D + 8, '#c9c2b2', glow=.1); m.box(0, 5.4, 0, W, n * h, D, '#2c3a46', gloss=.8); R = np.random.default_rng(18)
    for f in range(n):
        y = 5.4 + f * h; m.box(0, y + h - .55, 0, W + .3, .55, D + .3, '#4a5760', gloss=.3)
        for z, sg in ((-D / 2 - .08, 1), (D / 2 + .08, -1)):
            for i in range(12):
                if R.random() < (.36 if not far else .36): x = -W / 2 + (i + .5) * W / 12; P_ = [(x + .85, y + .5, z), (x - .85, y + .5, z), (x - .85, y + h - .65, z), (x + .85, y + h - .65, z)]; m.add(P_ if sg > 0 else P_[::-1], [(0, 0, -sg)] * 4, rgb(('#ffe2ac', '#ffd690', '#e9f0ff')[R.integers(3)]), [0, 1, 2, 0, 2, 3], R.uniform(.35, .75))
        for x, sg in ((-W / 2 - .08, -1), (W / 2 + .08, 1)):
            for i in range(7):
                if R.random() < .36: z = -D / 2 + (i + .5) * D / 7; P_ = [(x, y + .5, z - .85), (x, y + .5, z + .85), (x, y + h - .65, z + .85), (x, y + h - .65, z - .85)]; m.add(P_ if sg < 0 else P_[::-1], [(sg, 0, 0)] * 4, rgb('#ffdca0'), [0, 1, 2, 0, 2, 3], R.uniform(.35, .7))
    for i in range(13): x = -W / 2 + i * W / 12; [m.box(x, 5.4, q * (D / 2 + .2), .34, n * h, .4, '#d9d4c6', glow=.05) for q in (-1, 1)]
    m.box(0, 5.4 + n * h, 0, 13, 4.5, 8, '#8a8f8f'); m.rod((0, 5.4 + n * h + 4, 0), (0, 5.4 + n * h + 15, 0), .22, .06, 5, '#d8d8d4'); m.ball(0, 5.4 + n * h + 15, 0, .5, '#ff3a2a', 6, 1); return m
@thing('megaron', 900, [30, '#ffe2b0', .7])
def megaron(far):      # the concert hall: a long marble front, tall glazed foyer between slim piers, a wide stair, banners
    m = M(19); W, D = 62, 34; [m.box(0, i * .16, -D / 2 - 5.4 + i * .5, W * .7, .17, 2.4 + (9 - i), '#e6dfce') for i in range(9)]; m.box(0, 0, 0, W, 17, D, MARBLE, glow=.12); face(m, -W * .33, W * .33, 1.5, 13.4, -D / 2 - .05, '#ffcf84', .62); m.box(0, 13.4, -D / 2 - 2.6, W * .72, 1.3, 5.6, '#f3eddd', glow=.35); m.box(0, 17, 0, W + 1, .9, D + 1, '#d8d0bd', glow=.1)
    for i in range(17): m.box(-W * .33 + i * W * .66 / 16, 1.5, -D / 2 - 4.6, .55, 11.9, .8, '#f6f0e2', glow=.42)
    if not far:
        for i in range(16): m.box(-W * .33 + (i + .5) * W * .66 / 16, 1.5, -D / 2 - .1, .08, 11.9, .06, '#5a5048'); 
        [m.box(0, y, -D / 2 - .1, W * .66, .12, .06, '#5a5048') for y in (4.6, 8.8)]; [m.ball(-W * .28 + i * W * .56 / 7, 10.9, -D / 2 - .4, .42, '#fff3cf', 8, 1) for i in range(8)]
    for q, c in ((-1, '#7c2333'), (1, '#1f4a6a')): m.box(q * W * .42, 4, -D / 2 - .2, 5, 11, .2, c, glow=.25); write(m, 'ΜΟΥΣΙΚΗ', q * W * .42, 11.5, -D / 2 - .34, .95, '#f6ead0', .5, 4.4)
    return m
@thing('thyrorio', 500)
def thyrorio(far):      # a ministry's gate: two marble piers, a flag each, a low guard house, iron gates
    m = M(20); [m.box(q * 5.2, 0, 0, 1.7, 5.4, 1.7, MARBLE, glow=.08) or m.box(q * 5.2, 5.4, 0, 2.1, .4, 2.1, '#d9d0bc') for q in (-1, 1)]
    for q in (-1, 1): [m.box(q * (.35 + i * .42), .15, 0, .06, 3.2, .06, IRON) for i in range(10 if not far else 4)]; m.box(q * 2.3, .4, 0, 4.2, .09, .08, IRON); m.box(q * 2.3, 2.9, 0, 4.2, .09, .08, IRON); m.rod((q * 8.5, 0, .6), (q * 8.5, 9.6, .6), .07, .05, 6, WHITE); [m.quad((q * 8.5 + .06, 9.4 - (i + 1) * .19, .6), (q * 8.5 + 2.6, 9.25 - (i + 1) * .19, .75), (q * 8.5 + 2.6, 9.44 - (i + 1) * .19, .75), (q * 8.5 + .06, 9.59 - (i + 1) * .19, .6), '#1f58a8' if i % 2 == 0 else WHITE, .1, both=True) for i in range(9)]
    m.box(-9.4 + 1.2, 0, 3.4, 4.2, 3.2, 3.4, '#ece4d4'); m.box(-8.2, 3.2, 3.4, 4.8, .25, 4.0, '#c9c0ae'); face(m, -9.4, -7.0, 1.1, 2.4, 1.66, '#ffdf9e', .5); return m
@thing('dromeas', 900, [16, '#ffe0a8', .8])
def dromeas(far):      # our own statue: a bronze runner in mid stride, a torch held up, on a drum of marble with a ring of light
    m = M(21); s = 12 if not far else 6; BZ = '#6f7f63'; hi = '#8e9a74'; m.lathe(0, 0, 0, [(5.4, 0), (5.4, .3), (4.6, .34), (4.6, .62), (3.1, .66), (3.1, 3.1), (3.35, 3.2), (3.35, 3.6), (.01, 3.62)], 24 if not far else 12, MARBLE, .10); m.ring(0, .72, 0, 3.9, .08, 24 if not far else 12, '#fff0c8', axis=(0, 1, 0), sides=3)
    for i in range(len(m.K) - (24 if not far else 12) * 3, len(m.K)): m.K[i] = (255, 0, 0, 0)
    o = np.array([0, 3.6, 0]); k = 1.55; J = lambda x, y, z: tuple(o + np.array([x, y, z]) * k); limb = lambda a, b, r0, r1, c=BZ: m.rod(J(*a), J(*b), r0 * k, r1 * k, s, c)      # (he runs towards −x)
    hip, chest, head = (0, 2.75, 0), (-.42, 4.25, 0), (-.72, 5.02, 0); limb(hip, chest, .40, .52); m.ball(*J(*chest), .52 * k, BZ, s); m.ball(*J(*hip), .42 * k, BZ, s); limb(chest, head, .18, .16); m.ball(*J(-.78, 5.25, 0), .33 * k, hi, s, sy=1.18)
    limb((-.05, 2.7, -.25), (-1.15, 2.35, -.28), .27, .20); limb((-1.15, 2.35, -.28), (-1.05, 1.15, -.28), .20, .11); limb((-1.05, 1.15, -.28), (-1.50, 1.02, -.28), .11, .08); limb((0, 2.7, .25), (.52, 1.45, .28), .27, .19); limb((.52, 1.45, .28), (1.72, 1.55, .28), .18, .10); limb((1.72, 1.55, .28), (1.92, 1.15, .28), .10, .08); limb((.52, 1.45, .28), (.30, 0, .28), .10, .22)
    limb((-.42, 4.45, -.46), (-1.25, 4.95, -.62), .17, .13, hi); limb((-1.25, 4.95, -.62), (-1.55, 6.05, -.55), .13, .08, hi); limb((-1.55, 5.95, -.55), (-1.62, 6.75, -.55), .07, .13, '#b08a4a'); limb((-.42, 4.4, .46), (.28, 3.62, .72), .16, .12); limb((.28, 3.62, .72), (-.35, 3.12, .82), .12, .08)
    m.lathe(*J(-1.64, 6.75, -.55), [(.12 * k, 0), (.26 * k, .30 * k), (.17 * k, .72 * k), (.01, 1.25 * k)], s, '#ffb84a', 1); return m



@thing('stadio', 9000)
def stadio(far):      # the marble stadium: the shape is the older model's (tools/blender/ellada/ellada.py), but its crowd are people, from the sixth tier up; the first tiers' stand by themselves (kit.py kerkida).  Origin the mouth's middle, open to −z
    m = M(30); L, r0, n, K_ = 196, 16.7, 30 if not far else 14, 24; tw, rs = .95 * 1.45, .42 * 1.45; A = [math.pi * i / n for i in range(n + 1)]
    line = lambda R: [(-R, 0)] + [(-math.cos(a) * R, L + math.sin(a) * R) for a in A] + [(R, 0)]
    def strip(Ra, ya, Rb, yb, c, glow=0):
        P, Q = line(Ra), line(Rb)
        for (a, b), (d, e) in zip(zip(P, P[1:]), zip(Q, Q[1:])): m.quad((a[0], ya, a[1]), (b[0], ya, b[1]), (e[0], yb, e[1]), (d[0], yb, d[1]), c, glow, both=True)
    MA, MS, MD = '#f0e6d2', '#ddd0b6', '#c2b496'
    strip(.01, .02, r0 - 3.2, .02, '#4a4d52'); strip(r0 - 3.2, .03, r0, .03, '#d9c8a8'); strip(r0, 0, r0, 1.1, MS); strip(r0, 1.1, r0 + 1.4, 1.1, MA)
    q = 1 if not far else 2
    for k in range(0, K_, q): Ra, za, Rb, zb = r0 + 1.4 + k * tw, 1.1 + k * rs, r0 + 1.4 + (k + q) * tw, 1.1 + (k + q) * rs; strip(Ra, za, Ra, zb, MD if k // q % 2 else MS); strip(Ra, zb, Rb, zb, MA if k % 12 > 1 else MS)
    Re, ze = r0 + 1.4 + K_ * tw, 1.1 + K_ * rs; strip(Re, ze, Re, ze + 1.2, MS); strip(Re, ze + 1.2, Re + 3, ze + 1.2, MA); strip(Re + 3, ze + 1.2, Re + 3, -8, '#7d8a56')
    for s in (1, -1):
        p = [(s * r0, -3, 0), (s * (Re + 3), -3, 0), (s * (Re + 3), ze + 1.2, 0), (s * Re, ze + 1.2, 0), (s * r0, 1.1, 0)]; m.add(p, [(0, 0, -1)] * 5, rgb(MS), [0, 1, 2, 0, 2, 1, 0, 2, 3, 0, 3, 2, 0, 3, 4, 0, 4, 3])
        for j in range(1, 8): z = L * j / 8; m.quad((s * (r0 + 1.5), 1.55, z - .55), (s * (r0 + 1.5), 1.55, z + .55), (s * Re, ze + .4, z + .55), (s * Re, ze + .4, z - .55), MD, both=True)
        m.box(s * 21, -2, 3, 4, 7.2, 4, MA); m.box(s * 21, 5.2, 3, 4.8, .5, 4.8, MS); [m.box(s * 21 + d, 5.7, 3, .5, 2.7, .6, MS) for d in (-1, 1)]
    R = np.random.default_rng(6); COL = ['#c8382c', '#2f66b0', '#f0ead8', '#e2a032', '#3f8a4a', '#7fb0de', '#d8467e', '#f6f6f2', '#2b3a4c']; SK = ['#d9a883', '#c08a62', '#8a5a3e']
    for j in range(980 if not far else 420):
        k = int(R.integers(5, K_ - 1)); Ra = r0 + 1.4 + (k + 1) * tw + .3; y = 1.1 + (k + 2) * rs; w = 1 if not far else 1.7; u = R.random()
        if u < .72: x, z, ux, uz = (Ra, R.uniform(4, L), -1, 0) if R.random() < .5 else (-Ra, R.uniform(4, L), 1, 0)
        else: a = R.uniform(0, math.pi); x, z, ux, uz = -math.cos(a) * Ra, L + math.sin(a) * Ra, math.cos(a), -math.sin(a)
        c = COL[R.integers(9)]; s = 5 if not far else 4
        m.lathe(x, y, z, [(.17 * w, 0), (.21 * w, .42), (.06 * w, .60)], s, c); m.ball(x, y + .74, z, .12 * w, SK[R.integers(3)], s)
        if not far: m.rod((x - uz * .1, y + .08, z + ux * .1), (x - uz * .12 + ux * .42, y + .05, z + ux * .12 + uz * .42), .09, .07, 3, '#3a3f4a'); m.rod((x + uz * .1, y + .08, z - ux * .1), (x + uz * .12 + ux * .42, y + .05, z - ux * .12 + uz * .42), .09, .07, 3, '#3a3f4a')
    return m


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}; d = {'format': T['format'], 'note': 'Athens: tools/athens/sights_kit.py', 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}
    f = P('models/athens/sights.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f)
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
