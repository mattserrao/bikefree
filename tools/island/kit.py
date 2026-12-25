#!/usr/bin/env python3
"""Iceland's own things, in numpy, for Jökulsárlón, Vík, Dynjandi and whatever else comes there: turf farm, turf church, turf barn, fold, the suspension bridge over a lagoon's mouth, a concrete river bridge, boats that go out among the ice, floes with seals, a signpost, rocks of basalt.
Three levels each, in the placed models' format.   python3 tools/island/kit.py      → models/island/land.json [jokulsarlon treatment, 25 Dec 2026]
Front −z, y up, metres. Names matter to the engine (js/engine/adopt.js): _drangar wears the ground's own rock, _auto, _bobil, _bilb and _hjolabatur are painted metal. Turf is olive, not leaf green, or it is taken for leaves."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from pittsburgh_kit import M
from kit import lump, pack, SCALE      # Falls Creek's helpers (tools/falls/kit.py)
TURF, TURF2, SOD, STONE, STONE2, TAR, WHITE, RED, GLASS, STEEL, CONC = '#7f7a3e', '#8f8648', '#6b5a40', '#6c6863', '#57534f', '#2b2623', '#ece8de', '#9c3226', '#27343c', '#8b949a', '#b4b0a7'
mix = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k)) for i in (1, 3, 5))


def turfwall(m, x0, x1, z0, z1, h, far, seed=1, batter=.22):
    """A wall of stone and sod in slanting courses between x0–x1, z0–z1, leaning in, its top rounded with grass."""
    r = np.random.default_rng(seed); n = (7, 4, 2)[far]
    for k in range(n):
        a, b = k / n, (k + 1) / n; g = batter * h; ia, ib = g * a, g * b; col = [STONE, STONE2, SOD, SOD, SOD, TURF, TURF][min(6, int(a * 7))] if far < 2 else SOD
        for (p, q) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
            cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; L = math.hypot(q[0] - p[0], q[1] - p[1]); s = max(1, int(L / (.55 if far == 0 else 1.4))) if far < 2 else 1
            inn = lambda P, d: (P[0] + np.sign(cx - P[0]) * d, P[1] + np.sign(cz - P[1]) * d)
            for i in range(s):
                u0, u1 = i / s, (i + 1) / s; A, B, C, D = inn(p, ia), inn(q, ia), inn(q, ib), inn(p, ib); l = lambda P, Q, t: (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t); a0, a1, b0, b1 = l(A, B, u0), l(A, B, u1), l(D, C, u0), l(D, C, u1); c = mix(col, '#3c352c', r.uniform(0, .38)); m.quad((a1[0], h * a, a1[1]), (a0[0], h * a, a0[1]), (b0[0], h * b, b0[1]), (b1[0], h * b, b1[1]), c)
    g = batter * h; m.quad((x0 + g, h, z0 + g), (x0 + g, h, z1 - g), (x1 - g, h, z1 - g), (x1 - g, h, z0 + g), TURF)


def turfroof(m, x, w, z0, z1, eave, ridge, far, seed=2, thick=.42):
    """A gabled roof of living turf: rounded ridge, shaggy edge, straw and green in patches."""
    r = np.random.default_rng(seed); nz, nx = ((9, 6), (5, 4), (2, 2))[far]; P = []
    for i in range(nz + 1):
        z = z0 + (z1 - z0) * i / nz; row = []
        for j in range(-nx, nx + 1): t = j / nx; y = eave + (ridge - eave) * (1 - abs(t) ** 1.12) - .10 * math.exp(-(t / .16) ** 2) + (.05 * r.uniform(-1, 1) if far < 2 else 0); row.append((x + w / 2 * t, y + thick, z))
        P.append(row)
    for i in range(nz):
        for j in range(2 * nx): a, b, c, d = P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]; m.quad(a, d, c, b, mix(TURF, (TURF2, '#a79a5c', '#66703a')[int(r.integers(0, 3))], r.uniform(.1, .7)))
    for s in (0, nz):      # the cut edge at each gable
        for j in range(2 * nx): a, b = P[s][j], P[s][j + 1]; m.quad((a[0], a[1] - thick, a[2]), (b[0], b[1] - thick, b[2]), b, a, SOD, both=True)
    for j, e in ((0, -1), (2 * nx, 1)):
        for i in range(nz): a, b = P[i][j], P[i + 1][j]; m.quad((a[0], a[1] - thick - .12, a[2]), (b[0], b[1] - thick - .12, b[2]), b, a, TURF, both=True)


def gable(m, x, w, z, eave, ridge, far, wall=TAR, trim=WHITE, door='#33513f', base=.35, windows=1, loft=True):
    """A boarded wooden front under the turf: door, small white-framed panes, bargeboards."""
    W = w / 2; n = max(1, int(w / .24)) if far == 0 else 1
    for i in range(n):
        a, b = -W + w * i / n, -W + w * (i + 1) / n; top = lambda q: eave + (ridge - eave) * (1 - abs(q) / W); c = mix(wall, '#000000', .16 * (i % 2)); ya, yb = top(a), top(b); mid = (a < 0 < b)
        if mid: m.quad((x + a, base, z), (x + a, ya, z), (x, ridge, z), (x, base, z), c, both=True); m.quad((x, base, z), (x, ridge, z), (x + b, yb, z), (x + b, base, z), c, both=True)
        else: m.quad((x + a, base, z), (x + a, ya, z), (x + b, yb, z), (x + b, base, z), c, both=True)
    m.box(x, 0, z + .1, w + .1, base, .3, STONE2)
    for s in (-1, 1): L = math.hypot(W + .1, ridge - eave + .06); m.quad((x + s * (W + .12), eave - .14, z - .10), (x + s * (W + .12), eave + .10, z - .10), (x, ridge + .24, z - .10), (x, ridge - .02, z - .10), trim, both=True)
    if door: m.box(x, base - .05, z - .06, .92, 1.86, .08, trim); m.box(x, base - .02, z - .10, .76, 1.76, .06, door)
    if windows and w > 2.8:
        for s in (-1, 1): X = x + s * w * .30; m.box(X, base + .62, z - .05, .78, .92, .07, trim); m.box(X, base + .69, z - .08, .62, .78, .06, GLASS, gloss=.8); m.box(X, base + .69, z - .11, .05, .78, .03, trim); m.box(X, base + 1.05, z - .11, .62, .05, .03, trim)
    if loft: m.box(x, eave + (ridge - eave) * .22, z - .05, .60, .62, .07, trim); m.box(x, eave + (ridge - eave) * .22 + .07, z - .08, .46, .48, .06, GLASS, gloss=.8)


def torfbaer(far):      # a turf farm: four fronts in a row, sod walls between them, a barn end behind
    m = M(3); X = [(-7.4, 3.5, 2.15, 4.15, TAR), (-2.6, 4.1, 2.35, 4.75, '#6e2a22'), (2.7, 4.1, 2.35, 4.75, TAR), (7.6, 3.3, 2.05, 3.95, '#3f4a4a')]
    for i, (x, w, e, r, c) in enumerate(X): gable(m, x, w, -4.0, e, r, far, wall=c, door='#33513f' if i in (1,) else ('#8a3a2a' if i == 2 else None)); turfroof(m, x, w + .5, -4.25, 5.2 - (i % 2) * .8, e, r, far, seed=10 + i)
    for i, (a, b) in enumerate(((-11.3, -9.15), (-5.65, -4.65), (-.55, .65), (4.75, 5.95), (9.25, 11.4))): turfwall(m, a, b, -4.35, 5.4, 2.35, far, seed=20 + i, batter=.05 if 0 < i < 4 else .13)
    turfwall(m, -11.0, 11.1, 4.5, 6.2, 2.4, far, seed=31); m.box(2.7, 4.7, 2.2, .7, 1.1, .7, STONE2); m.box(2.7, 5.8, 2.2, .5, .28, .5, TAR)
    if far < 2: [m.box(x, 0, -4.9, .9, .16, .6, STONE) for x in (-2.6, 2.7)]; m.box(-9.9, 0, -5.0, 1.8, .5, .45, '#7a6a55'); m.box(-9.9, .5, -4.86, 1.8, .55, .08, '#7a6a55')
    return m.shade(1.4, .72)


def torfkirkja(far):      # a small turf church, white front, black door frame, a bell in its gable, a stone wall about the yard
    m = M(5); gable(m, 0, 5.0, -5.6, 1.9, 5.2, far, wall=WHITE, trim='#d8d3c6', door=RED, windows=1, loft=True); turfroof(m, 0, 5.7, -5.9, 5.6, 1.75, 5.2, far, seed=5); gable(m, 0, 5.0, 5.3, 1.9, 5.2, far, wall=WHITE, trim='#d8d3c6', door=None, windows=0, loft=True)
    for s in (-1, 1): turfwall(m, *sorted((s * 2.45, s * 4.2)), -5.6, 5.4, 2.1, far, seed=6 + s, batter=.12)
    m.box(0, 0, -5.15, 6.9, 1.7, .3, SOD); m.box(0, 0, 5.0, 6.9, 1.7, .25, SOD); m.box(0, 5.0, -5.75, .9, .9, .5, WHITE); m.box(0, 5.12, -5.98, .5, .6, .06, TAR); m.lathe(0, 5.22, -5.86, [(.17, 0), (.13, .12), (.09, .24), (.02, .30)], 8 if far < 2 else 5, '#b08a3a', gloss=.5); m.quad((-.62, 5.9, -6.05), (0, 6.45, -6.05), (0, 6.45, -5.45), (-.62, 5.9, -5.45), TAR, both=True); m.quad((.62, 5.9, -6.05), (.62, 5.9, -5.45), (0, 6.45, -5.45), (0, 6.45, -6.05), TAR, both=True)
    return m.shade(1.3, .74)


def hlada(far):      # a turf barn, half in the ground
    m = M(7); gable(m, 0, 4.4, -4.6, 1.7, 3.7, far, wall='#6a5b49', trim='#6a5b49', door='#4a3e32', windows=0, loft=False); turfroof(m, 0, 5.2, -4.8, 5.0, 1.55, 3.7, far, seed=8)
    for s in (-1, 1): turfwall(m, *sorted((s * 2.15, s * 3.9)), -4.7, 5.0, 1.9, far, seed=9 + s)
    m.box(0, 0, -4.2, 6.2, 1.5, .3, SOD); turfwall(m, -3.6, 3.6, 4.4, 5.9, 2.6, far, seed=12); return m.shade(1.2, .72)


def hengibru(far):      # the lagoon's bridge along z, 118 m: two concrete gates, steel cables, a trussed deck under the road (the road itself is its floor, y 0)
    m = M(4); L, SP, H, W = 118, 78, 15.0, 4.75; n = (26, 13, 7)[far]; sg = (8, 6, 4)[far]
    for z in (-SP / 2, SP / 2):
        for s in (-1, 1): m.box(s * (W + .35), -7.5, z, 1.15, H + 7.5, 1.5, CONC); m.box(s * (W + .35), H, z, 1.5, .45, 1.9, '#a5a198')
        m.box(0, H - 2.0, z, 2 * W + 1.0, 1.35, 1.1, CONC); m.box(0, -8.2, z, 2 * W + 3.4, 5.6, 4.0, '#a5a198')
    cab = lambda z: 1.7 + (H - 1.6) * (2 * z / SP) ** 2 if abs(z) <= SP / 2 else H + .1 - (H + .1 - .2) * (abs(z) - SP / 2) / (L / 2 - SP / 2)
    zs = np.linspace(-L / 2, L / 2, 2 * n + 1)
    for s in (-1, 1):
        x = s * (W + .15)
        for a, b in zip(zs, zs[1:]): m.rod((x, cab(a), a), (x, cab(b), b), .13, .13, sg, '#5a6266')
        for z in zs:
            if abs(z) < SP / 2 - 1 and far < 2: m.rod((x, .2, z), (x, cab(z), z), .035, .035, 4, '#737c81')
            m.box(x, -.3, z, .12, 1.42, .12, STEEL)
        for y in (.42, .78, 1.08): m.box(x - s * .02, y, 0, .06, .07, L, '#c9cdca', gloss=.4)
        m.box(x, -.42, 0, .30, .34, L, STEEL); m.box(x, -2.1, 0, .26, .24, L, STEEL)
        if far < 2: [m.rod((x, -.4 if i % 2 else -2.0, a), (x, -2.0 if i % 2 else -.4, b), .06, .06, 4, STEEL) for i, (a, b) in enumerate(zip(zs, zs[1:]))]
        m.box(s * (W + .3), -5.5, -L / 2 + 1.2, 2.2, 6.3, 3.2, '#a5a198'); m.box(s * (W + .3), -5.5, L / 2 - 1.2, 2.2, 6.3, 3.2, '#a5a198')
    rr = np.random.default_rng(77)      # (broken stone heaped round the foot of each pier)
    for z in (-SP / 2, SP / 2):
        for i in range((46, 22, 8)[far]): a = 6.283 * i / (46, 22, 8)[far] + rr.uniform(-.1, .1); q = rr.uniform(.92, 1.25); lump(m, (math.cos(a) * 7.6 * q, -4.95 - 1.1 * (q - .9) * 3, z + math.sin(a) * 3.6 * q), (rr.uniform(.6, 1.2), rr.uniform(.5, .9), rr.uniform(.6, 1.1)), 80 + i, (7, 5, 4)[far], ('#3f3e40', '#4a4846', '#38373a')[i % 3], rough=.25)
    m.box(0, -.52, 0, 2 * W + .2, .36, L, '#8d8f8c'); [m.box(0, -.95, z, 2 * W, .42, .24, STEEL) for z in zs[::2]]; return m


def bru(far, L=4.45):      # four metres of a concrete river bridge along x, laid end over end; low steel rails, yellow marks
    m = M(6); m.box(0, -.52, 0, L, .40, 9.2, CONC); [m.box(0, -1.55, z, L, 1.05, .5, '#a39f96') for z in (-2.8, 2.8)]
    for z in (-4.35, 4.35):
        m.box(0, -.12, z, L, .30, .5, CONC)
        for x in (-1.1, 1.1): m.box(x, .18, z, .10, .86, .10, STEEL)
        for y in (.52, .92): m.box(0, y, z, L, .08, .07, '#c9cdca', gloss=.4)
    return m


def stolpi(far): m = M(5); m.box(0, -9, 0, .9, 7.5, 7.4, '#a39f96'); m.box(0, -1.85, 0, 1.3, .32, 8.2, CONC); return m      # its pier


def sel(m, x, y, z, yaw, k, far, col='#5d5a58'):
    """A seal lying: a long drop, its head and tail lifted."""
    P = [(-1.0, .20, .05), (-.86, .22, .16), (-.55, .24, .27), (-.1, .27, .33), (.32, .27, .30), (.62, .34, .20), (.80, .44, .155), (.95, .48, .13), (1.06, .46, .05)]; s = (10, 7, 5)[far]; ca, sa = math.cos(yaw), math.sin(yaw)
    T = lambda a, b, c: (x + (a * ca + c * sa) * k, y + b * k, z + (-a * sa + c * ca) * k); V, N, C, I = [], [], [], []; c0 = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], float)
    for j, (a, h, r) in enumerate(P):
        for i in range(s): q = i / s * 6.28318; n = (0, math.sin(q), math.cos(q)); V.append(T(a, h * .9 + r * .82 * math.sin(q), r * math.cos(q))); N.append((n[2] * sa, n[1], n[2] * ca)); C.append(c0 * (1.35 if math.sin(q) < -.2 else 1.) * (.86 + .22 * math.sin(a * 13 + q * 2)))
    for j in range(len(P) - 1):
        for i in range(s): a, b, c, d = j * s + i, j * s + (i + 1) % s, (j + 1) * s + i, (j + 1) * s + (i + 1) % s; I += [a, b, c, b, d, c, a, c, b, b, c, d]
    m.add(V, N, np.array(C), I)
    for q in (-1, 1): m.quad(T(-1.0, .22, 0), T(-1.32, .40, q * .20), T(-1.36, .46, q * .05), T(-1.05, .30, 0), col, both=True); m.quad(T(.28, .14, q * .26), T(.05, .02, q * .52), T(.18, .02, q * .56), T(.42, .14, q * .28), '#454240', both=True)
    if far < 2: [m.ball(*T(1.0, .53, q * .07), .022 * k, '#0c0c0d', 5) for q in (-1, 1)]; m.ball(*T(1.07, .47, 0), .028 * k, '#141313', 5)


def jaki(far, seed=3, seals=((-.6, .5, .5, 1.25), (1.7, -.7, 2.6, 1.05), (-2.3, -1.0, -.4, 1.1))):      # a flat floe, y 0 the water, seals asleep on it
    m = M(seed); r = np.random.default_rng(seed); n = (22, 14, 9)[far]; R = [1 + .22 * math.sin(2 * a + seed) + .10 * math.sin(5 * a + seed * 2) + r.uniform(-.05, .05) for a in np.linspace(0, 6.28318, n, endpoint=False)]; ring = lambda k, y: [(4.6 * k * q * math.cos(i / n * 6.28318), y, 3.3 * k * q * math.sin(i / n * 6.28318)) for i, q in enumerate(R)]
    A = [ring(.97, -.55), ring(1.06, -.02), ring(1.0, .10), ring(.97, .62), ring(.86, .74)]; cols = ['#3f8aa6', '#8fc6d6', '#a9d6e2', '#eef4f7']
    for (p, q), c in zip(zip(A, A[1:]), cols):
        for i in range(n): m.quad(p[(i + 1) % n], p[i], q[i], q[(i + 1) % n], c, gloss=.4)
    for i in range(n): a, b = A[-1][i], A[-1][(i + 1) % n]; m.quad(a, (0, .80, 0), (0, .80, 0), b, '#eef4f7', both=True)
    for x, z, yaw, k in seals: sel(m, x, .76, z, yaw, k, far, ('#5d5a58', '#77726c', '#4a4746')[int(k * 100) % 3])
    return m


def jakib(far): return jaki(far, 8, ((.4, -.3, 1.2, 1.3), (-1.9, .9, -2.4, 1.1)))
def selhaus(far): m = M(3); s = (10, 7, 5)[far]; m.lathe(0, -.35, 0, [(.24, 0), (.23, .3), (.19, .5), (.13, .62), (.02, .68)], s, '#5c5856', axis=(0, 1, -.35)); m.ball(0, .24, -.24, .13, '#6b6662', 8); [m.ball(q * .055, .27, -.33, .02, '#0a0a0b', 5) for q in (-1, 1)]; return m      # a seal's head looking out of the water, front −z


def gummibatur(far):      # an orange boat for the ice, front −z, y 0 the water; six people in red suits
    m = M(4); s = (10, 7, 5)[far]; O = '#d2602a'
    for q in (-1, 1): m.rod((q * .98, .34, 2.6), (q * .98, .34, -1.5), .27, .27, s, O); m.rod((q * .98, .34, -1.5), (q * .30, .52, -2.9), .27, .20, s, O); m.ball(q * .98, .34, 2.6, .27, '#2a2a2c', s)
    m.rod((-.34, .53, -2.88), (.34, .53, -2.88), .2, .2, s, O); m.box(0, .10, .4, 1.6, .10, 4.4, '#34373a'); m.box(0, .3, 2.45, .5, .9, .36, '#1d1f22', gloss=.4); m.box(0, .2, 1.2, .6, .85, .5, '#e6e2d8')
    for i, (x, z) in enumerate(((-.55, -1.2), (.55, -1.1), (-.55, -.1), (.55, 0), (-.55, .95), (.2, 1.75))): c = ('#b5281f', '#b5281f', '#1f3f6e')[i % 3]; m.lathe(x, .30, z, [(.20, 0), (.25, .3), (.22, .62), (.10, .74)], s, c); m.ball(x, 1.20, z, .15, '#d9a98a', s); m.ball(x, 1.26, z + .02, .155, ('#22262b', '#c9482a', '#e6e2d8')[i % 3], s, sy=.75)
    return m


def jeppi(far, col='#d9dcdc'):      # a high four-wheel drive, front −z
    m = M(3); s = (16, 10, 7)[far]; m.box(0, .62, 0, 1.92, .52, 4.7, col, gloss=.4); m.box(0, 1.12, -1.45, 1.80, .10, 1.7, col, gloss=.4); P = lambda y, w, a, b: [(-w, y, a), (w, y, a), (w, y, b), (-w, y, b)]; A, B = P(1.14, .90, -.72, 2.28), P(1.78, .76, -.28, 2.14)
    for i in range(4): j = (i + 1) % 4; m.quad(A[j], A[i], B[i], B[j], GLASS, gloss=.9, both=True); m.rod(A[i], B[i], .045, .045, 4, col)
    m.box(0, 1.76, .94, 1.60, .08, 2.52, col, gloss=.4); [m.rod((q * .83, 1.14, .75), (q * .76, 1.80, .75), .045, .045, 4, col) for q in (-1, 1)]; m.box(0, .60, 0, 1.98, .16, 4.75, '#2b2d2f'); m.box(0, .82, -2.37, 1.1, .20, .04, '#22282a'); m.box(0, 1.92, 1.0, 1.25, .16, 1.5, '#33383b')
    for q in (-1, 1):
        m.box(q * .72, .84, -2.36, .30, .16, .05, '#f2eedc', gloss=.8); m.box(q * .84, .86, 2.36, .16, .30, .04, '#a82a22')
        for z in (-1.48, 1.46): m.rod((q * .72, .42, z), (q * 1.0, .42, z), .42, .42, s, '#1a1a1b'); m.lathe(q * .72, .42, z, [(.42, 0), (.001, .02)], s, '#141415', axis=(-q, 0, 0)); m.lathe(q * 1.0, .42, z, [(.42, 0), (.40, .012), (.26, .014), (.25, .02)], s, '#1f1f20', axis=(q, 0, 0)); m.lathe(q * 1.0, .42, z, [(.25, .015), (.21, .03), (.08, .035), (.001, .045)], s, '#8d9290', axis=(q, 0, 0)); m.box(q * .955, .84, z, .05, .16, 1.12, '#26282a')
    return m.shade(.8, .8)


def jeppib(far): return jeppi(far, '#8e2f2a')
def jeppic(far): return jeppi(far, '#3b5566')


def drang(far, seed=5):      # a tower of the old sea cliffs: bundles of basalt columns, high in the middle, broken off lower and lower round it
    m = M(seed); r = np.random.default_rng(seed); q = (.62, .85, 1.5)[far]; BAS = ('#232326', '#2b2a2d', '#1f1f22', '#2f2d2b')
    S = [(0, 0, 11.5, 2.9), (2.9, .9, 7.2, 2.2), (-2.7, -.7, 5.6, 2.3), (.5, -2.7, 3.4, 2.0)] if seed == 5 else [(0, 0, 9.0, 2.6), (-2.4, .6, 11.0, 2.1), (2.5, -.5, 4.6, 2.4)]
    n = int(5.5 / q)
    for i in range(-n, n + 1):
        for k in range(-n, n + 1):
            x = (i + .5 * (k % 2)) * q * 1.72 + r.uniform(-.05, .05); z = k * q * 1.5; h = max([H * (1 - (math.hypot(x - a, z - b) / w) ** 2.2 * .72) if math.hypot(x - a, z - b) < w else 0 for a, b, H, w in S])
            if h < .5: continue
            h *= r.uniform(.86, 1.05); c = mix(BAS[int(r.integers(0, 4))], '#5a5a3a', .4 * (r.random() < .1)); column(m, x, z, q * 1.02, -1.5, h, c, turn=math.pi / 6 + r.uniform(-.08, .08), tip=0, segs=(3, 2, 1)[far], rnd=r, whole=True)
    return m


def drangb(far): return drang(far, 12)


# ---- basalt columns
def column(m, x, z, r, y0, y1, col, turn=0., foot=None, tip=0., segs=3, rnd=None, whole=False):      # one six-sided column, its front sides jointed across, its broken top (tip: how far it leans over); foot: its colour at the bottom
    a = [turn + math.pi / 3 * k for k in range(6)]; foot = foot or mix(col, '#0b0b0c', .5); Y = [y0] + sorted((rnd.uniform(.12, .92) if rnd is not None else k / segs) for k in range(1, segs)) + [1.]; Y[1:] = [y0 + (y1 - y0) * q for q in Y[1:]]
    ring = lambda y, d, g=1.: [(x + r * g * math.cos(q), y, z + r * g * math.sin(q) + d) for q in a]; T = [mix(col, '#8f8c86' if rnd is not None and rnd.random() < .5 else '#000000', .0 if rnd is None else rnd.uniform(0, .13)) for _ in Y]
    for k in range(6):
        n = (k + 1) % 6
        if not whole and math.sin((a[k] + a[k] + math.pi / 3) / 2) > .55: continue      # (its back is never seen)
        for s in range(len(Y) - 1):
            lo, hi = ring(Y[s], tip * s / (len(Y) - 1)), ring(Y[s + 1], tip * (s + 1) / (len(Y) - 1)); c = mix(T[s], '#000000' if k % 2 else '#8a8782', .10); v0, v1 = (s / (len(Y) - 1), (s + 1) / (len(Y) - 1)); m.quad(lo[n], lo[k], hi[k], hi[n], mix(foot, c, min(1, .25 + (v0 + v1) * .75)))
    hi = ring(y1, tip); cap = mix(col, '#7f7b70', .35); m.quad(hi[3], hi[2], hi[1], hi[0], cap); m.quad(hi[0], hi[5], hi[4], hi[3], cap)


def basalt(far, half, front, high, hang, seed, step=1.15, rows=2, turf=16., wet=0.):
    """A wall of basalt columns between x −half and half: front(x) → z of its face, high(x) → its height, hang(x) → 0–1 how much of it hangs free over a hollow. Grass laps over its edge and runs back `turf` metres."""
    m = M(seed); r = np.random.default_rng(seed); q = step * ((1, 1.6, 3.6) if turf else (1, 1.35, 2.2))[far]; n = int(2 * half / q); BAS = ('#242528', '#2c2c30', '#1f1f23', '#312f2d', '#282728'); low = 0.; run = 0
    for row in range(rows if far == 0 or not turf else 1):
        for i in range(n + 1):
            x = -half + (i + .5 * (row % 2)) * q + r.uniform(-.06, .06) * q; H = high(x) * (1 if turf else 1.08 - .16 * abs(row - 1)); z = front(x) + row * q * .84 + r.uniform(-.18, .18) * q; k = hang(x)
            if run <= 0: run, low = int(r.integers(3, 11)), (0. if r.random() < .55 or k > .05 else r.uniform(.08, .5))      # (they break off in stands, not one by one)
            run -= 1; h = H * (1 - (low if row == 0 else 0) - r.uniform(0, .035)); lo = -1.5 if k < .05 else H * k * r.uniform(.72, 1.18); c = BAS[int(r.integers(0, 5))]; c = mix(c, '#45452f', (.4 if turf else .15) * (r.random() < .10)); w = math.exp(-(x / 8.) ** 2) * wet; c = mix(c, '#101113', w * .6)
            column(m, x, z, q * .59, lo, h, c, turn=r.uniform(-.10, .10), tip=r.uniform(-.02, .03) * (h - max(lo, 0)) * .3, segs=(4 if h > 14 else 3, 2, 1)[far], rnd=r, whole=not turf)
    N = (44, 22, 9)[far] if turf else 0; X = [-half - 1 + (2 * half + 2) * i / max(N, 1) for i in range(N + 1)]; back = lambda x: front(x) + q * .84 + 1.1 + 2.2 * (hang(x) > .05); J = r.uniform(-.25, .35, N + 1) * (1 if wet else .4); lip = lambda i: high(X[i]) + J[i]
    for i in range(N):      # the hollow behind and under them; the grass that hangs over the edge and runs back
        a, b = X[i], X[i + 1]; ya, yb = lip(i), lip(i + 1); m.quad((b, -1.5, back(b) - .8), (a, -1.5, back(a) - .8), (a, ya * .95, back(a) + .2), (b, yb * .95, back(b) + .2), '#1d1c1d')
        za, zb = front(a) + (.35 if rows > 1 else .1) * q, front(b) + (.35 if rows > 1 else .1) * q; g = mix(TURF, '#5f6430', r.uniform(0, .8)); d = mix(g, '#2a2718', .45)
        if abs(a + b) / 2 * wet > 3.4 or not wet: m.quad((b, yb - .5, zb - .25), (a, ya - .5, za - .25), (a, ya + .2, za), (b, yb + .2, zb), d)
        m.quad((b, yb + .2, zb), (a, ya + .2, za), (a, ya + .9, za + 3), (b, yb + .9, zb + 3), g); m.quad((b, yb + .9, zb + 3), (a, ya + .9, za + 3), (a, ya + 1.6, za + turf), (b, yb + 1.6, zb + turf), mix(g, SOD, .2)); m.quad((b, yb + 1.6, zb + turf), (a, ya + 1.6, za + turf), (a, -3, za + turf + 9), (b, -3, zb + turf + 9), SOD)
    for i in range((int(half * 3.2), int(half), 0)[far]):      # what has fallen: pieces of column
        x = r.uniform(-half, half); s = r.uniform(.4, 1.25); z = front(x) - .5 - abs(r.normal(0, 3.0)); a = r.uniform(0, 3.14)
        if wet and abs(x) < 4.5 and z < front(x) - 2: continue
        m.box(x, -.35 * s, z, s * r.uniform(1.1, 2.6), s * .85, s, mix(BAS[int(r.integers(0, 5))], '#5a564f', .25), yaw=a)
    return m


SVARTI = dict(front=lambda x: 8.5 * (1 - (x / 14.) ** 2) ** .5 if abs(x) < 14 else -.0022 * (abs(x) - 14) ** 2 + .05 * (abs(x) - 14), high=lambda x: 27. - 11.5 * min(1, abs(x) / 56.) ** 1.6 + .5 * math.sin(x * .7), hang=lambda x: .46 * max(0, 1 - (abs(x) / 17.) ** 3))      # the black fall's bowl: hanging columns like organ pipes; its water is js/world/toolbox/effects/veil-falls.js
def svartifoss(far): return basalt(far, 56., SVARTI['front'], SVARTI['high'], SVARTI['hang'], 17, wet=1.)
def studlar(far): return basalt(far, 13., lambda x: .02 * x * x, lambda x: 8.6 * (1 - .62 * (abs(x + 2) / 15.) ** 2), lambda x: 0., 23, step=1.25, rows=4, turf=0)      # a stand of columns beside a road


def lupina(far):      # a drift of blue lupins, 14 m along x (the engine draws its own flowers in its place: js/engine/prop-models.js)
    m = M(9); r = np.random.default_rng(9)
    for i in range((90, 46, 16)[far]):
        x, z, h, w = r.uniform(-7, 7), r.normal(0, 1.1), r.uniform(.5, .9), (.10, .15, .34)[far]; c = ('#5a4c9c', '#6e63b0', '#7a5aa6', '#8d7ac0')[int(r.integers(0, 4))]; a = r.uniform(0, 3.14)
        for q in (a, a + 1.57): dx, dz = math.cos(q) * w, math.sin(q) * w; m.quad((x - dx, h * .35, z - dz), (x + dx, h * .35, z + dz), (x + dx * .3, h, z + dz * .3), (x - dx * .3, h, z - dz * .3), c, both=True); m.quad((x - dx * 2.2, 0, z - dz * 2.2), (x + dx * 2.2, 0, z + dz * 2.2), (x + dx * 1.6, h * .42, z + dz * 1.6), (x - dx * 1.6, h * .42, z - dz * 1.6), '#4f7038', both=True)
    return m


def steinmann(far, seed=41):      # a cairn, 1.5 m: flat field stones laid one on another by hand
    m = M(seed); r = np.random.default_rng(seed); y = -.12; ST = ('#4b4b4d', '#5f5f61', '#3d3d40', '#6e6d6b', '#52524e')
    for w, n in ((.62, 6), (.55, 5), (.47, 4), (.40, 4), (.34, 3), (.28, 2), (.24, 2), (.19, 1), (.14, 1), (.09, 1)):
        h = r.uniform(.17, .25)
        for k in range(n):
            a = 6.283 * k / n + r.uniform(-.3, .3); d = w * .62 if n > 1 else 0; s = (w * (.62 if n > 2 else .75) if n > 1 else w * 1.3) * r.uniform(.85, 1.15); x, z = d * math.cos(a), d * math.sin(a); K = (8, 6, 4)[far]; q = r.uniform(0, 6.28); g = [r.uniform(.8, 1.18) for _ in range(K)]; c = mix(ST[int(r.integers(0, 5))], '#8a8458', .3 * (r.random() < .25))
            ring = lambda yy, f: [(x + s * f * g[i] * math.cos(q + 6.283 * i / K), yy, z + s * f * g[i] * math.sin(q + 6.283 * i / K)) for i in range(K)]; R = [ring(y, .72), ring(y + h * .45, 1.), ring(y + h * 1.05, .66)] if far < 2 else [ring(y, 1.), ring(y + h, .8)]
            for A, B in zip(R, R[1:]):
                for i in range(K): j = (i + 1) % K; m.quad(A[j], A[i], B[i], B[j], c)
            T = R[-1]; mid = (x, y + h * 1.12, z)
            for i in range(0, K, 2): m.quad(T[(i + 2) % K], T[(i + 1) % K], T[i], mid, mix(c, '#8d897f', .2))
        y += h
    return m.shade(.5, .72)


def flak(far):      # a steel trawler the sea put on the sands long ago: 30 m along x, lying over on its side, ribs bare amidships
    m = M(51); r = np.random.default_rng(51); RUST, RUST2, OLD = '#6b3a24', '#8a5030', '#3d3634'; N = (26, 14, 7)[far]; K = (8, 5, 3)[far]; L = 15.
    def P(u, v):      # u −1 stern … 1 bow, v 0 keel … 1 rail
        b = (1 - max(0, u) ** 2.6) * (1 - .35 * max(0, -u) ** 3); w = 3.5 * b * v ** (.45 + .5 * max(0, u)); y = 4.6 * v + 1.9 * v * max(0, u) ** 2 + .7 * v * max(0, -u) ** 2; return np.array([u * L + 1.6 * v * max(0, u) ** 3, y - .2, w])
    H = {}
    for s in (-1, 1):
        for i in range(N):
            for j in range(K):
                u0, u1, v0, v1 = -1 + 2 * i / N, -1 + 2 * (i + 1) / N, .04 + .96 * j / K, .04 + .96 * (j + 1) / K; gone = (-.45 < (u0 + u1) / 2 < .12) and v0 > .42 + .22 * math.sin(i * 1.9) or r.random() < .035
                if gone: continue
                q = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]; q = [(a[0], a[1], a[2] * s) for a in q]; c = mix(mix(RUST, RUST2, .25 + .5 * (.5 + .5 * math.sin(i * .9 + j * 1.7)) * r.uniform(.6, 1)), OLD, max(0, .85 - 1.5 * v0) * r.uniform(.5, 1)); c = mix(c, '#c9c2b4', .30 * (v0 > .80) * (.5 + .5 * math.sin(i * 1.3))); m.quad(*(q if s < 0 else q[::-1]), c, both=True)
    if far < 2:
        for u in np.arange(-.46, .14, .055 if far == 0 else .11):      # the bare ribs
            for s in (-1, 1):
                for a, b in zip((.35, .55, .75), (.55, .75, .97)): p, q = P(u, a), P(u, b); m.quad((p[0] - .09, p[1], p[2] * s), (p[0] + .09, p[1], p[2] * s), (q[0] + .09, q[1], q[2] * s), (q[0] - .09, q[1], q[2] * s), RUST, both=True)
        for u in (-.95, -.6, .3, .6, .85): p = P(u, 1.); m.box(p[0], p[1], 0, .12, 1.0, .12, OLD)
    a, b = P(.16, .86), P(.94, .86); m.quad((a[0], a[1], -a[2]), (b[0], b[1], -b[2]), (b[0], b[1], b[2]), (a[0], a[1], a[2]), '#5a4a3c', both=True); a, b = P(-.97, .84), P(-.5, .84); m.quad((a[0], a[1], -a[2]), (b[0], b[1], -b[2]), (b[0], b[1], b[2]), (a[0], a[1], a[2]), '#5a4a3c', both=True)
    m.box(-10.6, 3.9, 0, 4.6, 2.5, 3.6, '#8c7a66'); m.box(-10.2, 6.4, 0, 3.2, 1.9, 3.0, '#9c8c78'); m.box(-8.55, 7.0, 0, .08, .8, 2.4, '#14181a'); [m.box(-10.2 + k, 7.0, s * 1.52, .8, .75, .06, '#14181a') for s in (-1, 1) for k in (-.9, .3)]; m.lathe(-11.6, 8.3, 0, [(.55, 0), (.5, 1.7)], (10, 7, 5)[far], RUST); m.box(3.2, 4.2, 0, .32, 8.6, .32, RUST); m.box(3.2, 9.6, 0, .18, .18, 3.4, RUST)
    c, s = math.cos(-.30), math.sin(-.30)      # it lies over to one side, half sunk in the sand
    for i, v in enumerate(m.V): y, z = v[1] - .9, v[2]; m.V[i] = np.array([v[0], y * c - z * s - .25, y * s + z * c]); n = m.N[i]; m.N[i] = np.array([n[0], n[1] * c - n[2] * s, n[1] * s + n[2] * c])
    return m


def bekkur(far):      # a picnic table with two benches, and a man's coffee on it
    m = M(3); W = '#8a7358'; m.box(0, .72, 0, 1.9, .06, .78, W); [m.box(0, .44, s * .72, 1.9, .05, .28, W) for s in (-1, 1)]; [m.box(x, 0, 0, .09, .72, .09, '#5d4c3a') for x in (-.7, .7)]; [m.box(x, .36, 0, .08, .07, 1.62, '#5d4c3a') for x in (-.7, .7)]
    if far < 2: [m.box(x, .78, z, .09, .11, .09, c) for x, z, c in ((-.4, .1, '#f2efe6'), (.3, -.15, '#b7392e'), (.62, .2, '#f2efe6'))]
    return m


def fani(far):      # three flagpoles in a row along x, Iceland's cross between two plain pennants, blowing toward +x
    m = M(4)
    for x, kind in ((-3.2, '#2f6f9f'), (0, None), (3.2, '#d8762c')):
        m.rod((x, 0, 0), (x, 7.4, 0), .05, .035, (8, 6, 4)[far], '#e6e6e2'); n = (9, 5, 2)[far]; w, h, y = 2.0, 1.35, 5.9; f = lambda u: .16 * math.sin(u * 6.2 + x) * u
        for i in range(n):
            a, b = i / n, (i + 1) / n; strip = lambda y0, y1, c: m.quad((x + .05 + a * w, y0 - .18 * a, f(a)), (x + .05 + b * w, y0 - .18 * b, f(b)), (x + .05 + b * w, y1 - .18 * b, f(b)), (x + .05 + a * w, y1 - .18 * a, f(a)), c, both=True)
            if kind: strip(y, y + h, kind); continue
            red = .28 <= (a + b) / 2 < .40; strip(y, y + h * .36, '#d72f32' if red else '#1f4f9a'); strip(y + h * .36, y + h * .43, '#d72f32' if red else '#f2f2ee'); strip(y + h * .43, y + h * .57, '#d72f32'); strip(y + h * .57, y + h * .64, '#d72f32' if red else '#f2f2ee'); strip(y + h * .64, y + h, '#d72f32' if red else '#1f4f9a')
    return m


def steinar(far, seed=61):      # a great stone the ice carried here and let go, two smaller by it
    m = M(seed); s = (18, 12, 7)[far]
    for at, size, k in (((0, 1.9, 0), (3.3, 2.7, 2.6), 1), ((4.1, .7, -1.2), (1.4, 1.1, 1.2), 2), ((-3.6, .5, -1.6), (1.1, .8, 1.0), 3)): lump(m, at, size, seed + k, s, '#4a4846', top='#6d6a45', rough=.30, topfrom=.72)
    return m


KIT = {'is_torfbaer': torfbaer, 'is_torfkirkja': torfkirkja, 'is_hlada': hlada, 'is_hengibru': hengibru, 'is_bru': bru, 'is_stolpi': stolpi, 'is_jaki': jaki, 'is_jakib': jakib, 'is_selhaus': selhaus, 'is_gummibatur': gummibatur, 'is_auto': jeppi, 'is_ute': jeppib, 'is_bilb': jeppic, 'is_klettur': drang, 'is_kletturb': drangb, 'is_svartifoss': svartifoss, 'is_studlar': studlar, 'is_lupina': lupina, 'is_steinmann': steinmann, 'is_flak': flak, 'is_bekkur': bekkur, 'is_fani': fani, 'is_grettistak_rock': steinar}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'island', 'land.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/nextregions/denali.json')))['format'], 'positionScale': SCALE, 'note': 'Iceland: turf houses, bridges, boats, seals — tools/island/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: A[k]['triangles'] for k in KIT})
