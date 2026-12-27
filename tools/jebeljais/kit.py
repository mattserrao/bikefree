#!/usr/bin/env python3
"""[jebeljais treatment, 26 Dec 2026] What stands beside the road up Jebel Jais, as a street kit: sand-coloured farm houses with a wind tower, garden walls, a stone channel, beds of green fodder, a round watch tower, the old stone hamlet, the viewing decks over the bends, the zip line's launch tower and landing,
shades, coffee stalls, off-road cars in plain paint, people in white kanduras and black abayas, hikers, a falconer, a coffee fire, goats, blocks of limestone.      python3 tools/jebeljais/kit.py [-v]      → models/jebeljais/street.json
A model's front is −z (to the road); y up; metres; a thing's front stands on its own origin and it runs back from there."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tichka.street_kit as K
from tichka.street_kit import M, two, tint, person, goat, N
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}
SANDS = ('#d9c9a9', '#e4d8bf', '#cdb992'); STONE, STONE2, STEEL, WOOD, GLASS, DARK, CREAM = '#a89c8a', '#8f8474', '#8d959b', '#9a7650', '#a9c4cc', '#2b2f33', '#f1ebdd'
SKIN = '#b07f5c'


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- houses
def opening(m, side, x, y, z, w, h, col, far, frame=CREAM):
    d = .10; A = (w + .3, h + .3, d) ; f = side in 'fb'; s = -1 if side in 'fl' else 1
    m.box(x if f else x + s * .02, y - .12, z + s * .02 if f else z, *(A if f else (d, h + .3, w + .3)), frame); m.box(x if f else x + s * .07, y, z + s * .07 if f else z, *((w, h, d) if f else (d, h, w)), col, gloss=.5 if col == DARK else 0)
def cube(m, x, z, w, d, h, col, far, y=0., win='fb', rows=1, deep=2.5):
    m.box(x, y - deep, z, w, h + deep, d, col); e = .45
    if not far:
        for a, b, c, g in ((x, z - d / 2 + .12, w, .24), (x, z + d / 2 - .12, w, .24)): m.box(a, y + h, b, c, e, g, tint(col, 1.05))
        for a, b, c, g in ((x - w / 2 + .12, z, .24, d - .4), (x + w / 2 - .12, z, .24, d - .4)): m.box(a, y + h, b, c, e, g, tint(col, 1.02))
        m.box(x, y + h, z, w - .4, .04, d - .4, tint(col, .86))
    for r in range(rows):
        for s in win:
            L = w if s in 'fb' else d; n = max(1, int(L / 2.7))
            for i in range(n): u = -L / 2 + L * (i + .5) / n; opening(m, s, x + (u if s in 'fb' else (-w / 2 if s == 'l' else w / 2)), y + 1.05 + 3 * r, z + (u if s in 'lr' else (-d / 2 if s == 'f' else d / 2)), .95, 1.35, DARK, far)
def barjeel(m, x, z, h, col, far, w=2.5):
    m.box(x, -2.5, z, w, h + 2.5, w, col)
    for s, (a, b) in (('f', (0, -1)), ('b', (0, 1)), ('l', (-1, 0)), ('r', (1, 0))):
        for u in (-.62, 0, .62): m.box(x + a * w / 2 + (u if b else 0), h - 2.5, z + b * w / 2 + (u if a else 0), .34 if b else .08, 1.9, .08 if b else .34, '#4c4438')
    m.box(x, h, z, w + .3, .22, w + .3, tint(col, 1.08)); [m.rod((x - w / 2 - .5, h - q, z), (x + w / 2 + .5, h - q, z), .05, .05, 4, WOOD) for q in ((3.0,) if far else (3.0, .5))]


@thing('bayt0', 900, .3)
def bayt0(far): m = M(10); C = SANDS[0]; cube(m, 0, 4.2, 13, 8, 3.7, C, far, win='fblr'); cube(m, -3.4, 5.2, 6, 5.4, 3.0, tint(C, 1.03), far, 3.7, 'fblr', deep=0); barjeel(m, 4.6, 5.6, 7.6, tint(C, 1.05), far); opening(m, 'f', 1.35, 0, .2, 1.3, 2.3, '#3f6f6a', far); m.box(1.35, 2.75, -.9, 4.2, .16, 2.2, tint(C, .95)); [m.box(x, 0, -1.8, .26, 2.75, .26, CREAM) for x in (-.5, 3.2)]; return m
@thing('bayt1', 900, .3)
def bayt1(far): m = M(11); C = SANDS[1]; cube(m, -2, 4, 9, 7.6, 3.6, C, far, win='fblr'); cube(m, 5.4, 5, 6.4, 6, 3.1, tint(C, .97), far, win='fbr'); [m.box(x, 0, -.1 - .9, .24, 2.5, .24, CREAM) for x in (-5.4, -3.1, -.8, 1.4)]; m.box(-2, 2.5, -.4, 8, .18, 1.9, tint(WOOD, 1.1)); opening(m, 'f', -2, 0, .2, 1.3, 2.3, '#7a4a2c', far); return m
@thing('bayt2', 900, .3)
def bayt2(far): m = M(12); C = SANDS[2]; cube(m, 0, 5, 11, 9, 6.7, C, far, win='fblr', rows=2); cube(m, 7.6, 4, 5, 6, 3.3, tint(C, 1.05), far, win='fr'); opening(m, 'f', 0, 0, .5, 1.5, 2.5, '#2f5f7a', far); m.box(0, 3.35, -.3, 5, .16, 1.9, CREAM); [m.box(x, 0, -1.1, .22, 3.35, .22, CREAM) for x in (-2.2, 2.2)]; [m.box(0, 3.5 + q, -1.15, 5, .06, .05, WOOD) for q in (.3, .6, .9)]; return m
@thing('burj', 2600, .3)
def burj(far):      # a round watch tower of rough stone on its knoll, as they stand all over these hills
    m = M(13); s = N(far, 18, 9); m.lathe(0, -3, 4, [(4.6, 0), (3.9, 2.4, '#8a7e6c'), (3.55, 3.2), (3.3, 7), (3.05, 12.2), (3.35, 12.5, '#b3a58b'), (3.35, 13.6), (3.0, 13.6), (3.0, 12.7), (.01, 12.7)], s, '#a0937c')
    for i in range(8): a = i * .785; m.box(math.cos(a) * 3.2, 10.6, 4 + math.sin(a) * 3.2, .95, .75, .5, '#b3a58b', -a + 1.571)
    for a, y in ((-1.57, 2.6), (-1.1, 6.4), (-2.1, 6.4), (-1.57, 8.4)): r = 3.62 - .055 * y; m.box(math.cos(a) * r, y, 4 + math.sin(a) * r, .7 if y > 3 else 1.1, .9 if y > 3 else 1.7, .3, '#3a332b', -a + 1.571)
    if not far:
        R = m.R
        for i in range(70): a, y = R.uniform(0, 6.28), R.uniform(0, 9); r = 3.75 - .055 * y - (.0 if y > .4 else 0); m.box(math.cos(a) * (r - .12), y, 4 + math.sin(a) * (r - .12), R.uniform(.5, 1.1), R.uniform(.25, .45), .3, tint('#9b8e78', R.uniform(.88, 1.08)), -a + 1.571)
    return m


def drystone(m, x0, x1, z, h, far, seed, thick=.6, broken=0.):
    """a wall laid without mortar: long flat stones in level courses, each joint over the middle of the stone below; a dark heart behind them; `broken`: fallen in, highest at its ends"""
    R = np.random.default_rng(seed); L = x1 - x0; rows = max(1, int(round(h / N(far, .27, .8)))); hh = h / rows; topat = lambda x: h * (1 - broken * (.5 - .5 * math.cos(6.283 * (x - x0) / L)) * (.8 + .2 * math.sin(x * 2.1 + seed)))
    for j in range(rows):
        x = x0 - (R.uniform(.15, .5) if j % 2 else 0); lo = j * hh - (.6 if j == 0 else 0)
        while x < x1 - .05:
            w = R.uniform(.55, 1.05) * (3 if far else 1); a, b = max(x, x0), min(x + w, x1); x += w
            if b - a > .08 and (j + .55) * hh < topat((a + b) / 2): m.box((a + b) / 2, lo, z + R.uniform(-.018, .018), b - a - (0 if far else .025), hh - (0 if far else .022) + (.6 if j == 0 else 0), thick * R.uniform(.96, 1.04), tint('#94876f', R.uniform(.88, 1.08)))
    if not far:
        for i in range(max(1, int(L / 1.2))): u = L / max(1, int(L / 1.2)); c = x0 + u * (i + .5); m.box(c, -.6, z, u, max(.1, min(topat(c - u / 2), topat(c), topat(c + u / 2)) - .3) + .6, thick * .8, '#4d4437')
def hut(m, w, d, h, far, seed, roof=True, broken=0., x=0., z=0.):
    m2 = M(seed); drystone(m2, -w / 2, -.55, 0, h, far, seed, broken=broken); drystone(m2, .55, w / 2, 0, h, far, seed + 1, broken=broken); drystone(m2, -w / 2, w / 2, d, h, far, seed + 2, broken=broken)
    s = M(seed + 5); drystone(s, 0, d, 0, h, far, seed + 3, broken=broken)
    for a, q in ((-w / 2, 1), (w / 2, 1)): k = len(m.V); m.V += [np.array((x + a + v[2], v[1], z + v[0])) for v in s.V]; m.N += [np.array((v[2], v[1], v[0])) for v in s.N]; m.C += s.C; m.K += s.K; m.I += [k + i for t in range(0, len(s.I), 3) for i in (s.I[t], s.I[t + 2], s.I[t + 1])]
    k = len(m.V); m.V += [np.asarray(v) + [x, 0, z] for v in m2.V]; m.N += m2.N; m.C += m2.C; m.K += m2.K; m.I += [k + i for i in m2.I]
    if roof: m.box(x, h, z + d / 2, w + .5, .28, d + .5, '#8a7a60'); m.box(x, h + .28, z + d / 2, w + .1, .2, d + .1, '#a5967a'); m.box(x, 0, z + .12, 1.1, h - .3, .1, '#4a3626'); m.box(x, h - .32, z - .05, 1.7, .26, .75, '#8f8066')
    else: m.box(x, .02, z + d / 2, w - .4, .06, d - .4, '#a29374')
@thing('hajar0', 700, .3)
def hajar0(far): m = M(14); hut(m, 6.4, 4.6, 2.7, far, 30); return m
@thing('hajar1', 700, .3)
def hajar1(far): m = M(15); hut(m, 5.2, 4.2, 2.4, far, 40); hut(m, 4.2, 3.6, 2.0, far, 47, x=5.6, z=.8); return m
@thing('hajar2', 700, .3)
def hajar2(far): m = M(16); hut(m, 6.0, 4.6, 2.3, far, 55, roof=False, broken=.62); [m.ball(x, .1, z, r, tint('#a59579', c), 6, sy=.6) for x, z, r, c in ((-1.6, 1.4, .6, .9), (.9, 2.2, .7, 1.05), (3.9, -.8, .5, 1), (-3.8, -.6, .45, .85))]; return m
@thing('jidar', 420, 0)
def jidar(far): m = M(17); m.box(0, -1.2, 0, 4.04, 2.7, .34, SANDS[0]); m.box(0, 1.5, 0, 4.06, .12, .46, CREAM); return m      # 4 m of a plastered garden wall
@thing('silsila', 420, 0)
def silsila(far): m = M(18); drystone(m, -2.02, 2.02, 0, 1.05, far, 61, .55, .1); return m      # 4 m of a field's dry-stone edge
@thing('falaj', 320, 0)
def falaj(far):      # 4 m of a stone channel, quick clear water in it
    m = M(19); R = m.R; m.box(0, -.4, 0, 4.02, .60, .6, '#6fa0a0', gloss=1)
    for z in (-.46, .46):
        x = -2.
        while x < 1.98: w = min(R.uniform(.4, .9) if not far else 2., 2.0 - x); m.box(x + w / 2, -.4, z, w - .02, .76 + R.uniform(-.04, .04), .34, tint(STONE, R.uniform(.9, 1.15))); x += w
    return m
@thing('birka', 520, .2)
def birka(far):      # the channel's end: water leaps from a stone spout into a round tank under the palms
    m = M(20); s = N(far, 20, 10); m.lathe(0, -.8, 3, [(3.3, 0), (3.3, 1.9), (3.35, 2.0, '#c9bda6'), (2.85, 2.0, '#c9bda6'), (2.85, 1.4)], s, STONE); m.lathe(0, 0, 3, [(2.9, .92), (.01, .93)], s, '#4f9496', gloss=1); m.box(0, 1.25, 7.0, .9, .55, 4., STONE); m.box(0, 1.78, 6.9, .5, .06, 4.2, '#6fa0a0', gloss=1)
    for q in (-.13, 0, .13): m.rod((q, 1.8, 4.85), (q * 1.4, 1.5, 4.45), .10, .10, 5, '#d9ecec'); m.rod((q * 1.4, 1.5, 4.45), (q * 1.8, .9, 4.2), .10, .14, 5, '#e8f5f4')
    m.lathe(0, .94, 4.15, [(.55, 0), (.3, .12), (.01, .16)], N(far, 9, 6), '#eef8f7'); return m
@thing('barsim', 260, 0)
def barsim(far):      # a bed of green fodder, 4 by 5 m, between low banks
    m = M(21); R = m.R; m.box(0, -.35, 0, 4.0, .5, 5.0, '#4a5a2c')
    for i in range(N(far, 170, 24)): x, z = R.uniform(-1.85, 1.85), R.uniform(-2.35, 2.35); h, w = R.uniform(.24, .5), N(far, .16, .5); c = tint('#6f9a3a', R.uniform(.75, 1.25)); a = R.uniform(0, 3.14); dx, dz = math.cos(a) * w, math.sin(a) * w; m.quad((x - dx, .12, z - dz), (x + dx, .12, z + dz), (x + dx * 1.2, .12 + h, z + dz * 1.2), (x - dx * 1.2, .12 + h, z - dz * 1.2), c, both=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- the decks, the zip line, lay-bys
def rail(m, a, b, y, far, z=True):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); n = max(1, int(L / 2)); yaw = -math.atan2(b[1] - a[1], b[0] - a[0]); c = (a + b) / 2; m.box(c[0], y + 1.08, c[1], L, .07, .09, WOOD, yaw)
    for i in range(n + 1): q = a + (b - a) * i / n; m.box(q[0], y, q[1], .06, 1.1, .06, STEEL)
    if not far: [m.box(c[0], y + h, c[1], L, .025, .025, '#b8c0c4', yaw) for h in (.25, .5, .75)]
def sail(m, pts, col, far):      # a stretched cloth between three or four points
    p = [np.array(q, float) for q in pts]; c = sum(p) / len(p) - [0, .55, 0]
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; k = (a + b) / 2 * .86 + c * .14
        for u, v, w in ((a, k, c), (k, b, c)): n = np.cross(v - u, w - u); n = n / (np.linalg.norm(n) + 1e-9); n = n if n[1] > 0 else -n; m.add([u, v, w], [n] * 3, K.rgb(col), [0, 1, 2] if np.cross(v - u, w - u)[1] > 0 else [0, 2, 1]); m.add([u, v, w], [-n] * 3, K.rgb(tint(col, .72)) if isinstance(tint(col, .72), str) else tint(col, .72), [0, 2, 1] if np.cross(v - u, w - u)[1] > 0 else [0, 1, 2])
@thing('deck', 2600, 0)
def deck(far):      # the main terrace: 44 m of boards on steel legs, hung out over the drop; its rail lies 21 m behind its front; y 0 is the road
    m = M(30); m.box(0, -3.4, 1.35, 44, 3.2, .7, STONE); [m.box(0, -.62 - .36 * i, .96, 44, .32, .12, tint('#a98660', (.92, 1.04, .97, 1.08)[i % 4])) for i in range(9)]; [m.box(x, -3.8, .9, .16, 3.7, .12, '#5a6066') for x in np.arange(-22, 22.1, 4)]; m.box(0, -.28, 11, 44, .3, 20, '#a98660'); m.box(0, -.75, 20.6, 44, .5, .4, '#5a6066'); m.box(0, -.75, 11, 44, .5, .4, '#5a6066')
    if not far: [m.box(0, .02, 1.6 + 1.25 * i, 44, .03, 1.18, tint('#a98660', (.94, 1.05, 1.0, .9)[i % 4])) for i in range(16)]
    for x in np.arange(-20, 21, 8): m.rod((x, -.5, 20.2), (x, -12, 15.5), .22, .22, 6, STEEL); m.rod((x, -.5, 14), (x, -9, 14), .22, .22, 6, STEEL)
    for a, b in (((-22, 21), (-6, 21)), ((6, 21), (22, 21)), ((-22, 5), (-22, 21)), ((22, 5), (22, 21))): rail(m, a, b, .05, far)
    m.box(0, -.24, 25.5, 10, .22, 11, '#a98660'); [rail(m, a, b, .05, far) for a, b in (((-5, 21), (-5, 31)), ((5, 21), (5, 31)), ((-5, 31), (5, 31)))]; [m.rod((x, -.4, 30), (x, -7, 20), .2, .2, 6, STEEL) for x in (-4, 4)]      # (its tongue, out in the air)
    for x0, c in ((-15.5, '#e9dcc2'), (15.5, '#d9824a')):
        for px, pz, h in ((-5, 2.4, 4.6), (5, 2.4, 3.3), (5, 10.5, 4.6), (-5, 10.5, 3.3)): m.rod((x0 + px, 0, pz), (x0 + px, h, pz), .09, .06, 6, '#d8dcde')
        sail(m, [(x0 - 5, 4.6, 2.4), (x0 + 5, 3.3, 2.4), (x0 + 5, 4.6, 10.5), (x0 - 5, 3.3, 10.5)], c, far)
        for tx in (-2.6, 0, 2.6): m.lathe(x0 + tx, 0, 6.6, [(.34, 0), (.05, .05), (.05, .70), (.55, .72), (.01, .75)], N(far, 9, 6), '#e9e2d2'); [m.box(x0 + tx + q, 0, 6.6, .42, .44, .42, WOOD) for q in (-.95, .95)]
    for x in (-9, 9): m.rod((x, .05, 20.2), (x, 1.1, 20.2), .07, .05, 6, STEEL); m.box(x, 1.12, 20.2, .3, .3, .55, '#3b5866')      # telescopes
    return m
@thing('kushk', 700, .4)
def kushk(far):      # a coffee stall of timber, its counter open to the road
    m = M(31); m.box(0, -1, 1.7, 5, 1.12, 3.2, STONE); m.box(0, .1, 3.1, 5, 2.7, .16, WOOD); [m.box(x, .1, 1.7, .16, 2.7, 3, tint(WOOD, .92)) for x in (-2.42, 2.42)]; m.box(0, .1, .3, 4.8, 1.0, .3, tint(WOOD, 1.1)); m.box(0, 1.1, .2, 5, .07, .7, '#e9e2d2'); m.box(0, 2.8, 1.3, 5.8, .16, 4.4, '#4a5258'); K.sign(m, 'QAHWA', 0, 2.45, .02, 3.4, '#1f5f5a', '#f4efe2', far, .55)
    if not far: [m.lathe(x, 1.17, .2, [(.07, 0), (.10, .10), (.06, .2), (.03, .28), (.05, .3), (.001, .36)], 7, '#c9a24a') for x in (-1.6, -1.2, 1.3)]; [m.box(x, 1.9, 2.95, 1.3, .06, .3, CREAM) or [m.lathe(x + q, 1.96, 2.95, [(.07, 0), (.07, .2), (.001, .22)], 6, c) for q, c in ((-.4, '#b5462e'), (0, '#e9e2d2'), (.4, '#1f5f5a'))] for x in (-1.2, 1.2)]
    person(m, far, .5, .1, 1.3, 0, '#f2efe8', '#d8d2c4', '#f4f1ea', 1.05, .3, True); return m
@thing('mizalla', 900, .4)
def mizalla(far):      # a shade at a lay-by: a folded roof of rust-red steel on slanting legs, a stone bench
    m = M(32)
    for x0, x1, y0, y1 in ((-4.4, 0, 3.5, 2.8), (0, 4.4, 2.8, 3.7)): m.quad((x0, y0, -2.2), (x0, y0, 2.4), (x1, y1, 2.4), (x1, y1, -2.2), '#a8583a'); m.quad((x0, y0 - .1, -2.2), (x1, y1 - .1, -2.2), (x1, y1 - .1, 2.4), (x0, y0 - .1, 2.4), '#6f3d2a'); [m.quad((x0, y0 - .1, z), (x1, y1 - .1, z), (x1, y1, z), (x0, y0, z), '#8a4a32', both=True) for z in (-2.2, 2.4)]
    for x, z in ((-3.4, -1.6), (-3.4, 1.8), (3.4, -1.6), (3.4, 1.8)): m.rod((x * .72, 0, z), (x, 3.35, z), .09, .09, 6, '#5a5f63')
    m.box(0, -.3, 1.1, 5.2, .75, .7, STONE); m.box(0, .45, 1.1, 5.3, .1, .8, '#c9bda6'); return m
@thing('qafza', 5200, 0)
def qafza(far):      # the zip line's launch: a white steel tower beside the road, a stair up it, its platform reaches out over the drop (+z); y 0 is the road, the platform at 9.2
    m = M(33); W_ = '#eceff0'; H = 9.2
    for x in (-3, 3):
        for z in (1, 7): m.box(x, -4, z, .34, H + 4 + (4.6 if z > 2 else 0), .34, W_)
    for y in (0, 3.05, 6.1):
        for a, b in (((-3, 1), (3, 1)), ((-3, 7), (3, 7)), ((-3, 1), (-3, 7)), ((3, 1), (3, 7))): m.rod((a[0], y + .1, a[1]), (b[0], y + 3.0, b[1]), .07, .07, 4, '#c8302a' if not far else W_); m.rod((a[0], y + 3.05, a[1]), (b[0], y + 3.05, b[1]), .08, .08, 4, W_)
    m.box(0, H - .25, 6.8, 8.4, .25, 12.4, '#8d6f4c'); m.quad((-4.2, H - .26, .6), (4.2, H - .26, .6), (4.2, H - .26, 13), (-4.2, H - .26, 13), '#6a543a', both=True)      # (its boards from below: a box has no underside)
    for z in (.9, 3, 5, 7, 9, 11, 12.7): m.rod((-4.2, H - .40, z), (4.2, H - .40, z), .11, .11, 4, STEEL)
    for x in (-3, 3): m.rod((x, H - .42, .7), (x, H - .42, 13), .14, .14, 4, W_); m.rod((x, H - .4, 12.4), (x, H - 4, 7), .1, .1, 5, W_)
    [rail(m, a, b, H, far) for a, b in (((-4.2, .7), (4.2, .7)), ((-4.2, .7), (-4.2, 12.6)), ((4.2, 2.3), (4.2, 12.6)))]
    # the stair on its far side: two flights between side beams, a landing at each turn, a handrail all the way
    def flight(x, z0, y0, z1, y1):
        for q in (-.55, .55):
            m.rod((x + q, y0 - .1, z0), (x + q, y1 - .1, z1), .12, .12, 4, W_); m.rod((x + q, y0 + 1.0, z0), (x + q, y1 + 1.0, z1), .045, .045, 4, WOOD); [m.rod((x + q, y0 + (y1 - y0) * k / 4, z0 + (z1 - z0) * k / 4), (x + q, y0 + (y1 - y0) * k / 4 + 1.0, z0 + (z1 - z0) * k / 4), .035, .035, 4, STEEL) for k in range(5)]
        n = N(far, 22, 8); [m.box(x, y0 + (y1 - y0) * (i + .5) / n - .04, z0 + (z1 - z0) * (i + .5) / n, 1.1, .07, abs(z1 - z0) / n * 1.12, '#a9b0b5') for i in range(n)]
    flight(4.95, 1.8, 0, 8.4, H / 2); flight(6.2, 8.4, H / 2, 1.8, H); m.box(5.55, H / 2 - .1, 9.1, 2.6, .12, 1.5, '#a9b0b5'); m.box(5.45, H - .12, 1.2, 2.7, .12, 1.4, '#a9b0b5'); rail(m, (4.3, 9.8), (6.8, 9.8), H / 2, far); rail(m, (4.2, .5), (6.8, .5), H, far); rail(m, (6.8, .5), (6.8, 1.8), H, far)
    for x, z, y in ((4.4, 9.7, H / 2), (6.8, 9.7, H / 2), (6.8, .6, H), (6.8, 1.9, H)): m.rod((x, -4, z), (x, y, z), .1, .1, 5, W_)
    m.quad((-5, H + 4.4, -.4), (-5, H + 4.9, 9), (5, H + 4.9, 9), (5, H + 4.4, -.4), '#d9824a'); m.quad((-5, H + 4.36, -.4), (5, H + 4.36, -.4), (5, H + 4.86, 9), (-5, H + 4.86, 9), '#a55f34'); m.box(0, H + 3.6, 8.2, 7.4, .3, .3, W_)      # (the beam the ropes hang from)
    for x, z, y, c, h, a in ((-1.6, 10.4, 3.1, '#d9422e', '#e8c13a', .9), (1.6, 9.0, 2.6, '#2a2c30', '#e8c13a', .2), (2.6, 4.2, 0, '#2f6fa8', '#c8302a', .1), (-.4, 3.4, .4, '#3f8a5a', '#f0ece2', .1), (.9, 2.6, 0, '#d98a2e', '#c8302a', .2)): person(m, far, x, H, z, y, c, '#3a3f48', h, 1.1, a)
    K.sign(m, 'JAIS FLIGHT', 0, H - 1.5, .55, 7.2, '#c8302a', '#f7f4ee', far, 1.0); return m
@thing('hubut', 2600, 0)
def hubut(far):      # the landing: a broad low platform with a soft wall, a flag, people unbuckling; its open side is +x
    m = M(34); m.box(0, -3, 6, 12, 3.6, 12, STONE); m.box(0, .6, 6, 12.2, .14, 12.2, '#a98660'); [m.box(x, .7, 6, .3, 6.4, .3, '#eceff0') for x in (-5,)]; m.box(-5, 6.1, 6, .3, .3, 8, '#eceff0'); [m.box(-5, .7, z, .3, 5.6, .3, '#eceff0') for z in (2, 10)]; m.box(-5.4, .7, 6, .5, 3.2, 7, '#2f6fa8'); m.box(-5.1, 1.2, 6, .1, .5, 7, '#f2efe8'); rail(m, (-6, 0.1), (6, 0.1), .72, far)
    for x, z, y, c, h, a in ((-1, 5, 1.6, '#d9422e', '#e8c13a', 1.), (.8, 7.6, -1.6, '#2a2c30', '#e8c13a', .6), (3.4, 2.2, .3, '#2f6fa8', '#c8302a', 1.), (4.4, 2.0, .1, '#f2efe8', '#f4f1ea', .3)): person(m, far, x, .74, z, y, c, '#3a3f48', h, 1.1, a)
    return m


# ---------------------------------------------------------------------------------------------------------------- cars in plain paint, on their four wheels
def car(m, col, far, pick=False, dark=False):      # its nose to −x, 4.9 m; y 0 under the tyres
    C = col; g = .75; m.box(0, .52, 0, 4.86, .56, 1.86, C, gloss=g); m.box(-1.55, 1.06, 0, 1.6, .14, 1.78, tint(C, 1.05), gloss=g); a, b = (-.85, 2.36) if not pick else (-.85, .72); lo, hi = 1.06, 1.86
    p = lambda x, y, z: (x, y, z); X0, X1, x0, x1 = a, b, a + .62, b - (.16 if not pick else .1); zl, zh = .91, .74
    m.quad(p(X0, lo, zl), p(X0, lo, -zl), p(x0, hi, -zh), p(x0, hi, zh), DARK, gloss=1, both=True); m.quad(p(X1, lo, -zl), p(X1, lo, zl), p(x1, hi, zh), p(x1, hi, -zh), DARK, gloss=1, both=True)
    for s in (-1, 1): m.quad(p(X0, lo, s * zl), p(X1, lo, s * zl), p(x1, hi, s * zh), p(x0, hi, s * zh), DARK, gloss=1, both=True); [m.rod((x, lo, s * zl * 1.005), (x + d, hi, s * zh * 1.01), .045, .045, 4, C) for x, d in ((X0, .62), ((X0 + X1) / 2, 0), (X1, x1 - X1))]
    m.box((x0 + x1) / 2, hi, 0, x1 - x0 + .1, .08, 2 * zh + .08, C, gloss=g)
    if pick: m.box(1.6, 1.06, .88, 1.66, .36, .08, C, gloss=g); m.box(1.6, 1.06, -.88, 1.66, .36, .08, C, gloss=g); m.box(2.4, 1.06, 0, .08, .36, 1.78, C, gloss=g); m.box(1.6, 1.07, 0, 1.6, .03, 1.7, '#3a3d40')
    else: m.box(2.52, .78, 0, .16, .62, .62, '#26292c'); (not far) and [m.box((x0 + x1) / 2 + .1, hi + .16, z, x1 - x0 - .5, .05, .05, '#b8bec2') for z in (-.6, .6)]
    m.box(-2.46, .42, 0, .12, .34, 1.8, '#30343a'); m.box(2.46, .42, 0, .12, .28, 1.8, '#30343a'); [m.box(-2.45, .82, z, .06, .18, .34, '#f4f1e6', gloss=1) for z in (-.66, .66)]; [m.box(2.45, .8, z, .06, .26, .18, '#b3231e', gloss=1) for z in (-.8, .8)]; (not far) and m.box(-2.46, .82, 0, .05, .16, .8, '#2a2d30')
    for x in (-1.52, 1.5):
        for s in (-1, 1): m.rod((x, .40, s * .72), (x, .40, s * .97), .40, .40, N(far, 14, 8), '#1f2124'); m.lathe(x, .40, s * .97, [(.40, 0), (.24, .015, '#1f2124'), (.23, .02), (.06, .03), (.001, .035)], N(far, 12, 6), '#a9b0b5', axis=(0, 0, s))
for k_, (c_, p_) in enumerate((('#f2f0ea', False), ('#b9a88a', False), ('#8e2f26', False), ('#e9e6de', True), ('#46606e', True))): thing(f'car{k_}', 420, .9)((lambda c, p, k: lambda far: (lambda m: (car(m, c, far, p), m)[1])(M(40 + k)))(c_, p_, k_))


# ---------------------------------------------------------------------------------------------------------------- camels, their nose to −x
def camel(m, far, x, z, yaw, col, k=1., down=False):
    c, s = math.cos(yaw), math.sin(yaw); n = N(far, 9, 5); w = lambda a, b, d: (x + (a * c - d * s) * k, b * k, z + (a * s + d * c) * k); rod = lambda a, b, r0, r1, q=col: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, q); ball = lambda a, r, q=col, sy=1.: m.ball(*w(*a), r * k, q, n, sy=sy)
    rod((-.70, 1.36, 0), (.05, 1.33, 0), .36, .41); rod((.05, 1.33, 0), (.72, 1.40, 0), .41, .31); ball((-.70, 1.36, 0), .36); ball((.72, 1.40, 0), .31); m.lathe(*w(.05, 1.62, 0), [(.40 * k, 0), (.34 * k, .2 * k), (.19 * k, .40 * k), (.001, .50 * k)], n, tint(col, .9))
    P = ((-.95, 1.42, 0), (-1.32, 1.28, 0), (-1.60, 1.50, 0), (-1.72, 1.98, 0)) if not down else ((-.95, 1.35, 0), (-1.35, 1.0, 0), (-1.62, .62, 0), (-1.72, .36, 0)); R_ = (.25, .19, .155, .125)
    for p, q, a, b in zip(P, P[1:], R_, R_[1:]): rod(p, q, a, b); ball(q, b)
    h = P[-1]; nose = (h[0] - .46, h[1] - (.08 if not down else .20), 0); rod(h, nose, .135, .085); ball(nose, .09, tint(col, .88)); [rod((h[0] + .04, h[1] + .08, q * .08), (h[0] + .08, h[1] + .22, q * .12), .035, .01) for q in (-1, 1)]
    for a, d in ((-.66, -.2), (-.60, .2), (.70, -.19), (.78, .19)): f = .07 if d > 0 else -.05; rod((a, 1.22, d), (a + f, .66, d), .15, .075); rod((a + f, .66, d), (a, .06, d), .065, .05, tint(col, .92)); ball((a - .03, .05, d), .10, tint(col, .7), .6)
    rod((1.05, 1.45, 0), (1.16, .85, 0), .045, .03, tint(col, .8))
for k_, (c_, d_) in enumerate((('#a8875f', False), ('#8a6a48', True), ('#c4ab86', False))): thing(f'jamal{k_}', 420, .5)((lambda c, d, k: lambda far: (lambda m: (camel(m, far, 0, 1.0, 0, c, 1.12 - .1 * k, d), m)[1])(M(90 + k)))(c_, d_, k_))


# ---------------------------------------------------------------------------------------------------------------- people
W1, W2, BLK = '#f4f1ea', '#e6e0d2', '#26262b'
FOLK = (((0, 0, 0, W1, W2, '#f4f1ea', 1.06, .1, 1),), ((0, 0, 0, W1, W2, '#c8302a', 1.04, .9, 1),), ((0, 0, 0, BLK, BLK, '#1d1d22', .98, .1, 1),), ((-.35, 0, .3, W1, W2, '#f4f1ea', 1.06, .1, 1), (.35, .1, -.2, BLK, BLK, '#1d1d22', .98, .2, 1), (.05, -.45, 0, '#e2a83a', '#3f5870', '#7a4a2c', .66, .8, 0)),
        ((0, 0, 0, '#3f7a8a', '#6a5c48', '#e8dcc0', 1.04, .7, 0), (.7, .2, .5, '#c8552f', '#4a4c52', '#4a3a2c', 1., .2, 0)), ((0, 0, 0, '#d98a2e', '#3f4650', '#e8dcc0', 1.02, 1., 0),), ((-.4, 0, 0, W1, W2, '#c8302a', 1.05, 1., 1), (.4, 0, .2, '#a9c0b0', W2, '#f4f1ea', 1.05, .8, 1)))
for k_, L_ in enumerate(FOLK): thing(f'nas{k_}', 170, .6)((lambda L, k: lambda far: (lambda m: ([person(m, far, x, 0, z, y, c, l, h, s, a, bool(sk)) for x, z, y, c, l, h, s, a, sk in L], (k == 4) and m.box(0, .95, .22, .34, .5, .22, '#8a4a2c'), m)[2])(M(50 + k)))(L_, k_))
@thing('saqqar', 520, .6)
def saqqar(far):      # a falconer half over life size, a falcon on his raised glove, another on its block
    m = M(60); person(m, far, 0, 0, 0, 0, W1, W2, '#c8302a', 1.5, .8, True); m.ball(.60, 2.28, -.32, .14, '#6b4a30', 7)
    def bird(x, y, z, k, open_): n = N(far, 8, 5); m.lathe(x, y, z, [(.02, 0), (.13 * k, .14 * k, '#efe6d4'), (.15 * k, .34 * k, '#d9c8a8'), (.09 * k, .52 * k), (.10 * k, .60 * k), (.07 * k, .70 * k), (.001, .74 * k)], n, '#6e5844'); m.rod((x, y + .62 * k, z - .08 * k), (x, y + .57 * k, z - .17 * k), .03 * k, .005, 4, '#e2b23a'); m.rod((x, y + .1 * k, z + .05 * k), (x, y - .32 * k, z + .22 * k), .07 * k, .05 * k, 4, '#54402f'); [m.quad((x + s * (.06 + .13 * i) * k, y + (.50 + .115 * i - .009 * i * i) * k, z + .01 * i * k), (x + s * (.06 + .13 * (i + 1)) * k, y + (.50 + .115 * (i + 1) - .009 * (i + 1) ** 2) * k, z + .01 * (i + 1) * k), (x + s * (.10 + .15 * (i + 1)) * k, y + (.34 + .10 * i + .02 * i * (i > 4)) * k, z + (.30 - .02 * i) * k), (x + s * (.07 + .13 * i) * k, y + (.16 + .10 * i) * k, z + (.26 - .02 * i) * k), ('#7d644c', '#6b5440', '#8a6f55')[i % 3], both=True) for s in (-1, 1) if open_ for i in range(N(far, 8, 4))]
    bird(.60, 2.36, -.32, 1.35, True); m.lathe(-1.5, 0, .2, [(.05, 0), (.05, .7), (.22, .75), (.22, .9), (.001, .92)], N(far, 9, 6), '#4f7a4a'); bird(-1.5, .92, .2, 1.2, False); return m
@thing('nar', 520, .4)
def nar(far):      # a coffee fire: rugs and red cushions round it, brass pots at its edge, four men and a boy
    m = M(61); m.box(0, .01, 0, 5.4, .05, 4.4, '#8a2f2a'); m.box(0, .05, 0, 5.0, .02, 4.0, '#c9b48c'); m.box(0, .06, 0, 4.4, .02, 3.4, '#8a2f2a'); m.lathe(0, .06, 0, [(.62, 0), (.62, .16), (.46, .18), (.4, .06)], N(far, 12, 7), STONE2); [m.rod((math.cos(a) * .4, .1, math.sin(a) * .4), (-math.cos(a) * .1, .34, -math.sin(a) * .1), .05, .04, 4, '#3a2a20') for a in (0, 1.2, 2.5, 3.9, 5.1)]
    [m.lathe(math.cos(a) * .14, .14, math.sin(a) * .14, [(.12, 0), (.10, .22), (.01, .5 + .1 * math.sin(a * 3))], 5, c, glow=.9) for a, c in ((0, '#ffb545'), (2.1, '#ff8a2a'), (4.2, '#ffd070'))]; [m.lathe(x, .1, z, [(.12, 0), (.16, .14), (.07, .3), (.05, .40), (.09, .44), (.001, .54)], N(far, 9, 5), '#c9a24a') for x, z in ((.62, .3), (.7, -.1), (-.6, -.4))]
    for x, z, c, h in ((-1.8, -.5, W1, W1), (-1.6, .9, '#cfc3a8', '#c8302a'), (1.8, .6, W1, '#c8302a'), (1.7, -.8, '#b8c4c8', W1), (0, 1.5, W1, W1)): n = N(far, 9, 5); m.box(x * 1.32, .06, z * 1.32, .8, .3, .8, '#b5342c'); m.lathe(x, .08, z, [(.52, 0), (.48, .2), (.26, .34), (.25, .8), (.09, .92)], n, c); m.ball(x, 1.06, z, .135, SKIN, n, sy=1.1); m.lathe(x, 1.06, z + .03, [(.17, -.2), (.16, .04), (.14, .13), (.001, .17)], n, h); m.rod((x * .93, .74, z * .93), (x * .70, .5, z * .70), .06, .05, 4, c)
    return m
@thing('khaima', 620, .4)
def khaima(far):      # a long low tent of dark wool with one bright band, open to the road
    m = M(62); n = 6; xs = np.linspace(-4.5, 4.5, n + 1); H = [2.0 + .55 * (i % 2) for i in range(n + 1)]
    for i in range(n):
        a, b, p, q = xs[i], xs[i + 1], H[i], H[i + 1]
        for (z0, k0), (z1, k1), c in (((-.4, .86), (1.7, 1.), '#3a3230'), ((1.7, 1.), (3.4, .7), '#3a3230'), ((3.4, .7), (4.4, .0), '#4a3e38')): m.quad((a, p * k0, z0), (a, p * k1, z1), (b, q * k1, z1), (b, q * k0, z0), c, both=True)
        m.quad((a, p * .93 + .03, .5), (a, p * .965 + .03, 1.0), (b, q * .965 + .03, 1.0), (b, q * .93 + .03, .5), '#b5342c', both=True)
    [m.rod((x, 0, 1.7), (x, H[i], 1.7), .05, .05, 4, WOOD) for i, x in enumerate(xs)]; [m.rod((x, H[i] * .86, -.4), (x * 1.05, 0, -2.0), .012, .012, 3, CREAM) for i, x in enumerate(xs)]; m.box(0, .01, 1.8, 8, .06, 3.2, '#8a2f2a'); [m.box(x, .06, 3.0, 1.5, .4, .6, c) for x, c in ((-2.8, '#b5342c'), (-.9, '#d9b23a'), (1.0, '#1f5f5a'), (2.9, '#b5342c'))]; return m
for k_ in range(3): thing(f'maiz{k_}', 240, .6)((lambda k: lambda far: (lambda m: ([goat(m, x, 0, z, s, c, far, y, d) for x, z, s, c, y, d in ((0, 0, 1.05, ('#5a4636', '#e6ddcb', '#2f2a28')[k], .4 * k, (0, 1, 0)[k]), (1.1, .5, .8, ('#b99a72', '#4a3a30', '#d8c9ae')[k], 2.1 - k, (1, 0, 1)[k]))], m)[1])(M(70 + k)))(k_))


@thing('hawai', 5200, 0)
def hawai(far):      # the mast on the ridge: 46 m of red and white lattice, dishes at its head, a white hut at its foot
    m = M(75); H = 46; w = lambda y: 2.1 - 1.7 * y / H; n = N(far, 14, 7)
    for i in range(n):
        y0, y1 = H * i / n, H * (i + 1) / n; c = '#c8302a' if i % 2 == 0 else '#eceff0'
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.rod((a * w(y0), y0 - (4 if i == 0 else 0), b * w(y0)), (a * w(y1), y1, b * w(y1)), .10, .09, 4, c)
        for (a, b), (d, e) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.rod((a * w(y0), y0, b * w(y0)), (d * w(y1), y1, e * w(y1)), .055, .055, 3, c)
    m.rod((0, H, 0), (0, H + 6, 0), .06, .03, 4, '#eceff0'); [m.lathe(x, y, z, [(.05, 0), (r, .3), (r, .36), (.02, .1)], N(far, 12, 7), '#e3e6e6', axis=a) for x, y, z, r, a in ((.9, 37, -.6, 1.3, (.3, 0, -1)), (-1.0, 33, .2, 1.5, (-1, 0, .2)), (.6, 41, .5, .9, (1, 0, .4)))]; cube(m, 7, 2, 5, 4, 3, '#eceae2', far, win='f'); return m
@thing('lawha', 420, .4)
def lawha(far):      # a hikers' board with a map of the paths and a post of arrows
    m = M(76); [m.box(x, -.4, 0, .14, 2.6, .14, WOOD) for x in (-1.1, 1.1)]; m.box(0, .85, 0, 2.5, 1.35, .1, '#2f5a4e'); m.box(0, .95, -.06, 2.3, 1.15, .02, '#e9e0c6'); [m.rod((-1 + .5 * i, 1.2 + .25 * math.sin(i * 2.), -.08), (-.5 + .5 * i, 1.2 + .25 * math.sin(i * 2. + 2), -.08), .025, .025, 4, '#c8302a') for i in range(4)]; m.box(0, 2.2, 0, 2.9, .12, .7, '#7a5a3c'); m.rod((2.2, -.3, 0), (2.2, 2.7, 0), .06, .06, 6, WOOD); [m.box(2.2 + d * .45, y, 0, 1.0, .22, .06, '#e9e0c6', a) for d, y, a in ((1, 2.35, .3), (-1, 2.0, -.2), (1, 1.65, -.5))]; return m


# ---------------------------------------------------------------------------------------------------------------- stones
def block_(k, t):
    def f(far): m = M(80 + k); q = K.EXTRA[f'bloc{k}'](far); m.V, m.N, m.K, m.I = q.V, q.N, q.K, q.I; g = np.array([[c[0] * .30 + c[1] * .5 + c[2] * .2] for c in np.asarray(q.C, float)]); m.C = list(np.clip(g * np.array(t) * 1.22, 0, 255)); return m
    return f
for k_ in range(3): thing(f'hasa{k_}', 700, .8)(block_(k_, (1.02, 1.0, .94))); thing(f'ochre{k_}', 700, .8)(block_(k_, (1.06, .97, .80)))


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Jebel Jais: tools/jebeljais/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; f = P('models/jebeljais/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things', os.path.getsize(f) // 1024, 'KB')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
