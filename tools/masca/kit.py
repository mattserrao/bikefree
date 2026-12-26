#!/usr/bin/env python3
"""[masca treatment, 25 Dec 2026] What stands beside the road to Masca, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/pittsburgh_kit.py, tools/athens/kit.py). Fronts look out along −z, a house's front wall at z = 0; every house has its windows on all sides and three metres of footing for a slope.
  mc_casa0–6 houses of rubble stone under old roof tiles, some with a whitewashed front, a wooden balcony or a stone stair · mc_ermita the village church, white with stone corners and one bell · mc_pajar a barn · mc_bar the bar at the look-out, its terrace under canes ·
  mc_bancal 8 m of terrace wall with its strip of maize, mc_bancalv with vines, mc_bancalp with potatoes · mc_muro 6 m of low dry-stone wall · mc_camino 6 m of cobbled path, mc_plaza 10 m of flagstones, mc_paso… the pavements (pave.py) ·
  mc_vista the look-out's balcony of stone, mc_parra a pergola with tables, mc_era a threshing floor, mc_tronco a mossy fallen laurel, mc_tocon a mossy stump with ferns, mc_colmenas beehives cut from palm trunks, mc_horno a bread oven, mc_atrapa a row of nets that comb water from the cloud ·
  mc_cortada Montaña Cortada, the volcano cut like a cake            python3 tools/masca/kit.py → models/masca/street.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import athens.kit as A
from athens.kit import leaves, tint
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
A.EXTRA.clear(); A.REACH.clear(); A.FOOT.clear(); A.GLOW.clear(); EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
STONES = ['#b09a7e', '#9d876d', '#c3ac8f', '#8c7661', '#a69078', '#b9a185', '#7d6957', '#cdb899']; MORTAR = '#6e5d4c'; WHITE, LIME, WOOD, DARKW, TILE, GLASS, GREEN, BASALT = '#efeae0', '#e4dccb', '#7a5234', '#4d3626', '#b4633f', '#2a3238', '#3f6a48', '#3d3735'
cross = lambda a, b: np.cross(np.asarray(a, float), np.asarray(b, float))


def stones(m, a, b, y0, top, far, seed=1, size=1., pal=STONES, back=MORTAR):
    """a wall of rubble from a to b (x, z), its face to the left of that way looked at from outside; top: a height, or a function of the share of the way (a gable)"""
    R = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; n = np.array([-u[1], 0, u[0]]); T = top if callable(top) else (lambda s: top); at = lambda s, y, o=0.: (a[0] + u[0] * s + n[0] * o, y, a[1] + u[1] * s + n[2] * o)
    k = 12 if callable(top) else 1
    for i in range(k): s0, s1 = L * i / k, L * (i + 1) / k; m.add([at(s0, y0), at(s1, y0), at(s1, T(s1 / L)), at(s0, T(s0 / L))], [n] * 4, rgb(back), [0, 1, 2, 0, 2, 3])
    hh = (.36 if not far else .95) * size; y = y0; hi = max(T(q) for q in (0, .25, .5, .75, 1)); row = 0
    while y < hi - .08:
        h = min(hh * R.uniform(.8, 1.2), hi - y); s = -R.uniform(0, .4) * hh
        while s < L:
            w = hh * R.uniform(1.0, 2.5); s0, s1 = max(0, s) + .02, min(L, s + w) - .02; s += w
            if s1 - s0 < .07: continue
            t0, t1 = T(s0 / L), T(s1 / L)
            if max(t0, t1) < y + .1: continue
            j = lambda: R.uniform(-.035, .035) * size; q = [at(s0 + abs(j()), y + .02, .035), at(s1 - abs(j()), y + .02, .035), at(s1 - abs(j()), max(y + .04, min(y + h - .015, t1)), .035), at(s0 + abs(j()), max(y + .04, min(y + h - .015, t0)), .035)]
            nn = n + np.array([R.uniform(-.16, .16), R.uniform(-.10, .22), R.uniform(-.16, .16)]); m.add(q, [nn / np.linalg.norm(nn)] * 4, rgb(tint(pal[R.integers(len(pal))], R.uniform(.88, 1.24))), [0, 1, 2, 0, 2, 3])
        y += h; row += 1


def tiles(m, x0, x1, z0, z1, y0, y1, far, seed=0, col=TILE):
    """one slope of old half-round tiles, from its eaves (z0, y0) up to the ridge (z1, y1)"""
    R = np.random.default_rng(seed); n = max(3, int((x1 - x0) / (.42 if not far else 1.5))); s = 1 if z1 > z0 else -1; d = np.array([0, y1 - y0, z1 - z0], float); up = np.array([0, abs(z1 - z0), -(y1 - y0) * s], float); up /= np.linalg.norm(up); lift = .13 if not far else .16
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; c = (a + b) / 2; tone = rgb(tint(col, R.uniform(.72, 1.16))); p = lambda x, t, l: tuple(np.array([x, y0, z0]) + d * t + up * l)
        for l, r, q in ((a, c, -1), (c, b, 1)):
            hl, hr = (0, lift) if q < 0 else (lift, 0); v = [p(l, 0, hl), p(r, 0, hr), p(r, 1, hr), p(l, 1, hl)]; nn = up + np.array([q * .75, 0, 0]); nn /= np.linalg.norm(nn); I = [0, 1, 2, 0, 2, 3]
            if np.dot(cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])), nn) < 0: I = [0, 2, 1, 0, 3, 2]
            m.add(v, [nn] * 4, tone, I)
        if not far and R.random() < .3: t = R.uniform(.1, .85); m.add([p(a, t, lift + .01), p(b, t, lift + .01), p(b, t + .1, lift + .01), p(a, t + .1, lift + .01)], [up] * 4, rgb(tint('#c9a56a', R.uniform(.7, 1.1))), [0, 1, 2, 0, 2, 3] if s > 0 else [0, 2, 1, 0, 3, 2])      # lichen
    v = [tuple(np.array([x, y0 - .10, z0]) + (d if t else 0)) for x, t in ((x0, 0), (x1, 0), (x1, 1), (x0, 1))]; m.add(v, [-up] * 4, rgb(DARKW), [0, 2, 1, 0, 3, 2] if s > 0 else [0, 1, 2, 0, 2, 3])
    e = [(x0, y0 - .10, z0), (x1, y0 - .10, z0), (x1, y0 + .06, z0), (x0, y0 + .06, z0)]; m.add(e, [(0, 0, -s)] * 4, rgb(tint(col, .7)), [0, 2, 1, 0, 3, 2, 0, 1, 2, 0, 2, 3])


def hole(m, side, s, y, w, h, W, D, far, kind='win', white=0, col=WOOD, seed=0):
    """a window or a door in one side of a house W by D (front, back, left, right), s along it from its middle"""
    f = {'front': ((1, 0), (0, -1), (0, 0)), 'back': ((-1, 0), (0, 1), (0, D)), 'left': ((0, -1), (-1, 0), (-W / 2, D / 2)), 'right': ((0, 1), (1, 0), (W / 2, D / 2))}[side]; (ux, uz), (nx, nz), (cx, cz) = f; yaw = math.atan2(-uz, ux); q = lambda a, o: (cx + ux * (s + a) + nx * o, cz + uz * (s + a) + nz * o)
    def b(a, yy, o, ww, hh, dd, c): x, z = q(a, o); m.box(x, yy, z, ww, hh, dd, c, yaw)
    if white: b(0, y - .16, .03, w + .5, h + .34, .06, WHITE)
    b(0, y + h, .06, w + .55, .2, .16, DARKW)      # the lintel, a beam
    if kind == 'win':
        b(0, y, .055, w, h, .05, GLASS)
        for a in (-1, 1): b(a * (w / 2 - .04), y, .10, .08, h, .06, col)
        b(0, y, .10, w, .08, .06, col); b(0, y + h - .08, .10, w, .08, .06, col); b(0, y - .1, .12, w + .3, .1, .26, tint(STONES[2], 1.05))
        if not far: b(0, y, .10, .05, h, .05, col); b(0, y + h * .5, .10, w, .05, .05, col); [b(a * (w * .75 + .06), y, .10, w * .48, h, .05, col) for a in (-1, 1)] if seed % 2 else None
        elif seed % 2: [b(a * (w * .75 + .06), y, .10, w * .48, h, .05, col) for a in (-1, 1)]
    else:
        b(0, y, .08, w, h, .08, col)
        if not far: [b(w * (i - 1.5) / 4, y + .08, .13, w / 4 - .04, h - .16, .03, tint(col, .82 + .1 * (i % 2))) for i in range(4)]
        b(0, y - .16, .35, w + .5, .16, .7, STONES[2])


SIZE = {0: (13.5, 8.2, 3.7, 2.3), 1: (16.5, 8.4, 3.8, 2.4), 2: (11, 8.6, 6.0, 2.4), 3: (14.5, 9, 6.2, 2.5), 4: (9.5, 7.8, 3.6, 2.2), 5: (18, 8, 3.7, 2.3), 6: (12, 8.8, 5.9, 2.4), 7: (13, 8.6, 6.1, 2.2), 8: (12, 7.8, 3.6, 2.2)}      # width, depth, eaves, ridge over them


def house(k, far):
    w, d, h, r = SIZE[k]; m = M(20 + k); R = np.random.default_rng(90 + k); g = lambda s: h + r * (1 - abs(2 * s - 1)); white = k in (4, 6); F = -3.2
    stones(m, (w / 2, 0), (-w / 2, 0), F, h, far, 200 + k); stones(m, (-w / 2, d), (w / 2, d), F, h, far, 210 + k); stones(m, (-w / 2, 0), (-w / 2, d), F, g, far, 220 + k); stones(m, (w / 2, d), (w / 2, 0), F, g, far, 230 + k)
    if k in (7, 8):      # plastered all round, the stone showing at the corners and the foot
        c = {7: WHITE, 8: '#dcb98c'}[k]; m.box(0, .55, d / 2, w + .10, h - .65, d - 1.3, c); m.box(0, .55, d / 2, w - 1.3, h - .65, d + .10, c)
    if white:      # a limewashed front, stone corners left bare
        m.box(0, .5, -.02, w - 1.5, h - .55, .1, LIME)
    tiles(m, -w / 2 - .35, w / 2 + .35, -.55, d / 2, h - .12, h + r + .1, far, k); tiles(m, -w / 2 - .35, w / 2 + .35, d + .55, d / 2, h - .12, h + r + .1, far, k + 9); m.rod((-w / 2 - .38, h + r + .12, d / 2), (w / 2 + .38, h + r + .12, d / 2), .17, .17, 6 if not far else 4, tint(TILE, .92))
    col = (WOOD, GREEN, WOOD, DARKW, GREEN, WOOD, WOOD, GREEN, '#2f6a8a')[k]; dx = (0, -3.6, 2.2, -2.6, 0, 4.2, -1.8, 0, -2.4)[k]; hole(m, 'front', dx, 0, 1.25, 2.25, w, d, far, 'door', not white, col)
    for i, x in enumerate(np.arange(-w / 2 + 1.7, w / 2 - 1.2, 2.9)):
        if abs(x - dx) > 1.7: hole(m, 'front', float(x), 1.05, .95, 1.15, w, d, far, 'win', not white, col, i + k)
        if h > 5: hole(m, 'front', float(x), 3.75, .95, 1.2, w, d, far, 'win', not white, col, i + k + 1) if not (k == 3 and abs(x) < 4.6) else None
        hole(m, 'back', float(x), 1.1, .85, 1.0, w, d, far, 'win', 1, col, i)
        if h > 5: hole(m, 'back', float(x), 3.8, .85, 1.0, w, d, far, 'win', 1, col, i + 1)
    for sd in ('left', 'right'):
        for i, z in enumerate((-d * .22, d * .22)): hole(m, sd, z, 1.1, .85, 1.05, w, d, far, 'win', 1, col, i)
        if h > 5: hole(m, sd, 0, 3.9, .9, 1.15, w, d, far, 'win', 1, col, 1)
        else: hole(m, sd, 0, h + .2, .6, .7, w, d, far, 'win', 1, col, 0)
    if k == 3:      # the balcony of pine
        m.box(0, 3.3, -.72, 8.4, .16, 1.4, DARKW); m.box(0, 5.95, -.78, 8.8, .12, 1.7, DARKW); n = 26 if not far else 8; [m.box(-4.1 + 8.2 * i / (n - 1), 3.46, -1.36, .07, .95, .06, WOOD) for i in range(n)]; m.box(0, 4.4, -1.36, 8.4, .1, .12, WOOD); [m.box(-4.1 + 8.2 * i / 4, 3.46, -1.36, .15, 2.5, .15, DARKW) for i in range(5)]; [hole(m, 'front', x, 3.5, 1.0, 2.0, w, d, far, 'door', 1, WOOD) for x in (-2.2, 2.2)]; [leaves(m, x, 4.55, -1.45, .26, ('#4d7a34', '#c42a58')[i % 2], far, n=3) for i, x in enumerate((-3.4, -1.1, .9, 3.2))]
    if k in (2, 6):      # a stair of stone up the side
        n = 10 if not far else 5; [m.box(w / 2 + .75, -1.5, 1.0 + (d - 2.2) * (i + .5) / n, 1.5, 1.5 + 3.4 * (i + 1) / n, (d - 2.2) / n, tint(STONES[i % 8], 1.02)) for i in range(n)]
    if k in (0, 5): m.box(w / 2 - 1.5, h + .4, d * .72, .85, 2.3, .85, STONES[1]); m.box(w / 2 - 1.5, h + 2.7, d * .72, 1.05, .16, 1.05, TILE)      # chimney
    if k in (1, 4) and not far: [(m.lathe(dx + q * 1.2, 0, -.5, [(.17, 0), (.26, .4), (.29, .45)], 8, TILE), leaves(m, dx + q * 1.2, .5, -.5, .3, ('#4d7a34', '#d23a4a')[(k + q) % 2], far, n=4)) for q in (-1, 1)]
    return m
for _k in SIZE: thing(f'mc_casa{_k}', 2600, 0)(lambda far, k=_k: house(k, far))


@thing('mc_pajar', 1600, 0)
def pajar(far):
    m = M(40); w, d, h, r = 9, 6.5, 2.7, 2.0; g = lambda s: h + r * (1 - abs(2 * s - 1)); stones(m, (w / 2, 0), (-w / 2, 0), -2.5, h, far, 41); stones(m, (-w / 2, d), (w / 2, d), -2.5, h, far, 42); stones(m, (-w / 2, 0), (-w / 2, d), -2.5, g, far, 43); stones(m, (w / 2, d), (w / 2, 0), -2.5, g, far, 44)
    tiles(m, -w / 2 - .3, w / 2 + .3, -.45, d / 2, h - .1, h + r + .1, far, 5); tiles(m, -w / 2 - .3, w / 2 + .3, d + .45, d / 2, h - .1, h + r + .1, far, 6); hole(m, 'front', -1.5, 0, 1.9, 2.1, w, d, far, 'door', 0, DARKW); hole(m, 'front', 2.4, 1.1, .7, .7, w, d, far, 'win', 0); [hole(m, s, 0, 1.1, .7, .7, w, d, far, 'win', 0) for s in ('left', 'right', 'back')]; return m


@thing('mc_ermita', 3200, 0)
def ermita(far):      # the church on the square: white, corners and gable of dressed stone, one bell in an open gable
    m = M(50); w, d, h, r = 10.5, 19, 6.2, 3.1; m.box(0, -3, d / 2, w, h + 3, d, WHITE); m.box(0, -3, d / 2, w + .16, 3.5, d + .16, STONES[1])
    for z, n in ((0, (0, 0, -1)), (d, (0, 0, 1))): m.add([(w / 2, h, z), (-w / 2, h, z), (0, h + r, z)], [n] * 3, rgb(WHITE), [0, 1, 2] if z == 0 else [0, 2, 1])
    for q in (-1, 1):
        for z in (0, d):
            for i in range(13 if not far else 0): m.box(q * (w / 2 - .02), .3 + i * .46, z, (1.05 if i % 2 else .7), .42, (.7 if i % 2 else 1.05) if False else .5, tint(STONES[i % 8], 1.05))
        for z in (4, 9.5, 15): m.box(q * (w / 2 + .03), 3.1, z, .12, 1.9, 1.0, STONES[2]); m.box(q * (w / 2 + .07), 3.25, z, .12, 1.6, .72, GLASS)
    # the roof runs back: its slopes to the sides
    def slope(q):
        n = 34 if not far else 11; e = q * (w / 2 + .45); R = np.random.default_rng(7)
        for i in range(n):
            a, b = -.25 + (d + .5) * i / n, -.25 + (d + .5) * (i + 1) / n; c = (a + b) / 2; nn = np.array([q * r, w / 2, 0]) / math.hypot(r, w / 2)
            for z0, z1, l0, l1, s in ((a, c, 0, .13, -1), (c, b, .13, 0, 1)): v = [(e, h - .2 + l0, z0), (e, h - .2 + l1, z1), (0, h + r + .08 + l1, z1), (0, h + r + .08 + l0, z0)]; k = nn + np.array([0, 0, s * .7]); m.add(v, [k / np.linalg.norm(k)] * 4, rgb(tint(TILE, R.uniform(.75, 1.15))), [0, 2, 1, 0, 3, 2] if q > 0 else [0, 1, 2, 0, 2, 3])
    slope(1); slope(-1); m.rod((0, h + r + .15, -.3), (0, h + r + .15, d + .3), .18, .18, 5, TILE)
    # the door in its arch, a round window, the bell gable
    m.box(0, 0, -.08, 3.0, 4.1, .24, STONES[2]); m.box(0, 0, -.18, 2.1, 3.0, .14, GREEN); m.lathe(0, 3.0, -.2, [(1.05, 0), (1.05, .12)], 16 if not far else 8, GREEN, axis=(0, 0, 1)); m.ring(0, 6.4, -.06, .8, .17, 16 if not far else 8, STONES[2]); m.lathe(0, 6.4, -.02, [(.75, 0), (.75, .04)], 12, GLASS, axis=(0, 0, -1))
    m.box(0, h + r - .5, .5, 3.4, 1.0, 1.0, STONES[2]); [m.box(q * 1.15, h + r + .5, .5, .85, 2.2, .9, WHITE) for q in (-1, 1)]; m.box(0, h + r + 2.7, .5, 3.4, .35, 1.1, STONES[2]); m.box(0, h + r + 3.05, .5, 2.0, .6, .9, WHITE); m.box(0, h + r + 3.65, .5, 1.1, .4, .8, STONES[2]); m.box(0, h + r + 4.05, .5, .13, 1.4, .13, BASALT); m.box(0, h + r + 4.85, .5, .75, .13, .13, BASALT); m.lathe(0, h + r + 1.0, .5, [(.5, 0), (.42, .25), (.3, .8), (.12, 1.05)], 12 if not far else 6, '#a5823e')
    return m


@thing('mc_bar', 2600, 0)
def bar(far):      # the bar at the look-out: low, stone and white, a terrace of tables under canes in front of it
    m = M(60); w, d, h = 17, 9, 3.8; stones(m, (w / 2, 0), (-w / 2, 0), -2.5, h + .5, far, 61); stones(m, (-w / 2, d), (w / 2, d), -2.5, h + .5, far, 62); stones(m, (-w / 2, 0), (-w / 2, d), -2.5, h + .5, far, 63); stones(m, (w / 2, d), (w / 2, 0), -2.5, h + .5, far, 64); m.box(0, h, d / 2, w - .1, .1, d - .1, '#b0a48f'); m.box(0, h + .45, 0, w + .2, .18, .5, WHITE)
    [hole(m, 'front', x, 0, 1.9, 2.5, w, d, far, 'door', 1, '#2f6a8a') for x in (-3, 3)]; [hole(m, 'front', x, 1.0, 1.6, 1.4, w, d, far, 'win', 1, '#2f6a8a', 0) for x in (-6.4, 0, 6.4)]; [hole(m, s, 0, 1.0, 1.5, 1.3, w, d, far, 'win', 1, '#2f6a8a', 0) for s in ('left', 'right')]
    m.box(0, -.35, -3.6, w, .4, 7.2, '#b9a88c')
    for x in np.linspace(-w / 2 + .3, w / 2 - .3, 5): m.box(float(x), 0, -6.9, .2, 2.9, .2, DARKW)
    m.box(0, 2.85, -6.9, w, .18, .2, DARKW); n = 40 if not far else 9; [m.box(-w / 2 + w * (i + .5) / n, 3.02, -3.4, .16 if not far else .9, .07, 7.6, tint('#b8985e', .85 + .3 * ((i * 7) % 5) / 5)) for i in range(n)]
    for i, x in enumerate((-6.4, -2.2, 2.2, 6.4)):
        m.lathe(x, .05, -3.8, [(.35, 0), (.07, .08), (.07, .72), (.62, .74), (.62, .8), (.01, .81)], 12 if not far else 6, ('#d8c8a8', '#c8443a')[i % 2])
        for a in (0, 2.1, 4.2): m.box(x + math.cos(a) * 1.0, .05, -3.8 + math.sin(a) * 1.0, .42, .46, .42, WOOD); m.box(x + math.cos(a) * 1.2, .5, -3.8 + math.sin(a) * 1.2, .4, .45, .07, WOOD, yaw=1.57 - a)
    return m


def crop(m, w, z0, z1, y, kind, far, seed):
    R = np.random.default_rng(seed); n = {'maize': 34, 'vine': 20, 'papa': 30}[kind]; n = n if not far else n // 3
    for i in range(n):
        x, z = R.uniform(-w / 2 + .2, w / 2 - .2), R.uniform(z0, z1); s = (1.0 if not far else 1.7)
        if kind == 'maize':
            for q in range(4 if not far else 2): a = R.uniform(0, 6.28); H = R.uniform(1.3, 2.0); v = [(x, y, z), (x + .16 * s * math.cos(a), y + H * .6, z + .16 * s * math.sin(a)), (x + .6 * s * math.cos(a), y + H * R.uniform(.6, 1), z + .6 * s * math.sin(a))]; t = np.array([-math.sin(a), 0, math.cos(a)]) * .07 * s; vv = [np.array(v[0]) - t, np.array(v[0]) + t, np.array(v[1]) + t * 1.4, np.array(v[1]) - t * 1.4, np.array(v[2])]; c = rgb(tint('#6f8a3a', R.uniform(.75, 1.25))); nn = [(-math.cos(a) * .4, .9, -math.sin(a) * .4)] * 5; m.add(vv, nn, c, [0, 1, 2, 0, 2, 3, 3, 2, 4, 0, 2, 1, 0, 3, 2, 3, 4, 2])
        elif kind == 'vine': leaves(m, x, y + .45, z, .46 * s, ('#5c7c30', '#6f8f38')[i % 2], far, n=4)
        else: leaves(m, x, y + .2, z, .32 * s, ('#4f7434', '#64883c')[i % 2], far, n=3)


def bancal(kind, far):      # 8 m of an old terrace: its wall in front, its strip of field behind
    m = M(70 + len(kind)); stones(m, (4.03, 0), (-4.03, 0), -1.6, 1.7, far, 300 + len(kind), 1.1); m.box(0, 1.62, .25, 8.06, .12, .55, STONES[4]); m.box(0, -1.4, 2.6, 8.06, 3.05, 5.0, '#6a5038'); crop(m, 7.8, .8, 4.6, 1.66, kind, far, 9 + len(kind)); [stones(m, (q * 4.03, 5.1), (q * 4.03, 0), -1.6, 1.7, True, 310) if q > 0 else stones(m, (q * 4.03, 0), (q * 4.03, 5.1), -1.6, 1.7, True, 311) for q in (-1, 1)]; return m
for _n, _k in (('', 'maize'), ('v', 'vine'), ('p', 'papa')): thing('mc_bancal' + _n, 1100, 0)(lambda far, k=_k: bancal(k, far))


@thing('mc_muro', 700, 0)
def muro(far):
    m = M(80); stones(m, (3.03, 0), (-3.03, 0), -.9, .95, far, 81, .95); stones(m, (-3.03, .5), (3.03, .5), -.9, .95, far, 82, .95); R = np.random.default_rng(5); n = 9 if not far else 4
    for i in range(n): m.box(-3 + 6 * (i + .5) / n, .86 + R.uniform(0, .05), .25, 6.1 / n, .22, .62 + R.uniform(-.05, .08), tint(STONES[R.integers(8)], 1.05), yaw=R.uniform(-.05, .05))
    return m


def slabs(m, x0, x1, z0, z1, y, n, k, far, seed, pal, under, over=0.):
    m.box((x0 + x1) / 2, y - .5, (z0 + z1) / 2, x1 - x0 + 2 * over, .48, z1 - z0, under); R = np.random.default_rng(seed); n, k = (n, k) if not far else (max(2, n // 3), max(1, k // 3))
    for j in range(k):
        off = R.uniform(.2, .8); e = [0] + sorted(np.clip((np.arange(n) + off) / n + R.uniform(-.2, .2, n) / n, .02, .98)) + [1]
        for a, b in zip(e, e[1:]): g = .02; X0, X1, Z0, Z1 = x0 + (x1 - x0) * a + g, x0 + (x1 - x0) * b - g, z0 + (z1 - z0) * j / k + g, z0 + (z1 - z0) * (j + 1) / k - g; m.quad((X0, y, Z0), (X0, y, Z1), (X1, y, Z1), (X1, y, Z0), tint(pal[R.integers(len(pal))], R.uniform(.88, 1.12)))
@thing('mc_camino', 600, 0)
def camino(far): m = M(83); slabs(m, -1.9, 1.9, -3.05, 3.05, 0, 5, 11, far, 3, ['#8f8069', '#a3927a', '#7d6f5c', '#99886f'], '#5f5243'); return m
@thing('mc_plaza', 900, 0)
def plaza(far): m = M(84); slabs(m, -5.02, 5.02, -5.02, 5.02, 0, 8, 12, far, 4, ['#a8987e', '#b5a48a', '#998a72', '#a2927a'], '#6a5c4a'); return m
from masca import pave
def cara(m, a, b, far, seed):
    """the village's own masonry in front of the retaining wall between the two legs above El Turrón, with what hangs down over it"""
    W = pave.W; mid = (a + b) / 2; x0, z0 = W.plan(mid); y0 = W.ele(mid); R = np.random.default_rng(seed); e = np.arange(a, b + .1, 3.5 if not far else 7)
    P = lambda q, l: (lambda p: (p[0] - x0, p[1] - z0))(W.plan(q, l)); top = lambda q: W.ele(q) - y0 + .64
    for i, (u, v) in enumerate(zip(e, e[1:])):
        stones(m, P(u, 5.03), P(v, 5.03), W.ele(6600) - y0 - 1.4, lambda t, u=u, v=v: top(u) + (top(v) - top(u)) * t - .12, far, seed * 9 + i, 1.25)
        A_, B_, C_, D_ = P(u, 4.22), P(v, 4.22), P(v, 5.16), P(u, 5.16); tu, tv = top(u) + .03, top(v) + .03; c = rgb(tint('#cdb899', R.uniform(.9, 1.08))); o = np.array([C_[0] - B_[0], 0, C_[1] - B_[1]]); o /= np.linalg.norm(o)
        m.add([(A_[0], tu, A_[1]), (B_[0], tv, B_[1]), (C_[0], tv, C_[1]), (D_[0], tu, D_[1])], [(0, 1, 0)] * 4, c, [0, 2, 1, 0, 3, 2]); m.add([(D_[0], tu, D_[1]), (C_[0], tv, C_[1]), (C_[0], tv - .17, C_[1]), (D_[0], tu - .17, D_[1])], [tuple(o)] * 4, c, [0, 1, 2, 0, 2, 3]); m.add([(D_[0], tu, D_[1]), (C_[0], tv, C_[1]), (C_[0], tv - .17, C_[1]), (D_[0], tu - .17, D_[1])], [tuple(o)] * 4, c, [0, 2, 1, 0, 3, 2])
    for i in range(2):
        q = a + (b - a) * (i + R.uniform(.25, .75)) / 2; k = R.uniform(.7, 1.15)
        for d in np.arange(-1.6, 1.7, .55 if not far else 1.1):      # a curtain of strands, longest in the middle
            for j in range(max(1, int((4.2 - abs(d) * 1.7) * k + R.uniform(0, 1.6)))): p = P(q + d * k + R.uniform(-.12, .12), 5.12); leaves(m, p[0], top(q + d * k) - .1 - j * .36, p[1], R.uniform(.36, .5) - j * .025, ('#5d7f3a', '#4c6e33', '#56783a')[int(R.integers(3))] if (i + j) % 3 or i else '#c23d86', far, n=2, sy=.9)
    return m
for _i in range(4): thing(f'mc_cara{_i}', 900, 0)(lambda far, i=_i: cara(M(86), 6671.5 + 10.5 * i, 6682 + 10.5 * i, far, 31 + i))
for _q in pave.sections(): thing(_q[0], 900, 0)(lambda far, q=_q: pave.model(M(85), *q[1:], far, rgb, tint))


@thing('mc_vista', 1200, 0)
def vista(far):      # the look-out's balcony: 12 m of stone parapet round a paved bay, two benches
    m = M(86); slabs(m, -6, 6, -5, 5, .05, 8, 9, far, 8, ['#a8987e', '#b5a48a', '#998a72'], '#6a5c4a'); W_ = [((6, 5), (6, -2.5)), ((6, -2.5), (3.6, -5)), ((3.6, -5), (-3.6, -5)), ((-3.6, -5), (-6, -2.5)), ((-6, -2.5), (-6, 5))]
    for i, (a, b) in enumerate(W_):
        stones(m, a, b, -3, 1.0, far, 400 + i); a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array([u[1], -u[0]]); stones(m, tuple(b - n * .5), tuple(a - n * .5), -.1, 1.0, far, 410 + i); c = (a + b) / 2 - n * .25; m.box(c[0], .98, c[1], float(np.hypot(*(b - a))) + .25, .16, .66, WHITE, yaw=math.atan2(-u[1], u[0]))
    for x in (-3, 3): m.box(x, .05, -3.6, 2.2, .45, .5, STONES[2]); m.box(x, .5, -3.6, 2.3, .09, .6, WOOD)
    return m


@thing('mc_parra', 900, 0)
def parra(far):      # a pergola under vines, two tables
    m = M(87); [m.box(x, 0, z, .2, 2.7, .2, DARKW) for x in (-3.4, 0, 3.4) for z in (-1.8, 1.8)]; [m.box(0, 2.66, z, 7.6, .16, .18, DARKW) for z in (-1.8, 1.8)]; [m.box(-3.6 + .72 * i, 2.8, 0, .1, .1, 4.4, WOOD) for i in range(11 if not far else 4)]; R = np.random.default_rng(12); [leaves(m, R.uniform(-3.5, 3.5), 2.95 + R.uniform(-.15, .2), R.uniform(-2, 2), .5 if not far else .9, ('#5c7c30', '#6f8f38', '#4c6c2a')[i % 3], far, n=4) for i in range(26 if not far else 9)]
    for x in (-1.8, 1.8): m.box(x, .7, 0, 1.7, .08, .9, WOOD); [m.box(x + a, 0, b, .1, .7, .1, DARKW) for a in (-.7, .7) for b in (-.3, .3)]; [m.box(x, .42, q, 1.6, .07, .35, WOOD) for q in (-.85, .85)]; [m.box(x + a, 0, q, .08, .42, .3, DARKW) for a in (-.6, .6) for q in (-.85, .85)]
    return m


@thing('mc_era', 900, 0)
def era(far):
    m = M(88); n = 20 if not far else 10; m.lathe(0, -.6, 0, [(6.4, 0), (6.4, .62), (0.01, .66)], n, '#a3927a')
    for i in range(n): a = 6.2832 * i / n; m.box(math.cos(a) * 6.4, -.6, math.sin(a) * 6.4, .7, 1.15 + .1 * (i % 3), 6.2832 * 6.4 / n + .06, tint(STONES[i % 8], 1), yaw=-a)
    return m


def bole(m, a, b, r0, r1, far, seed, flare=0., torn=0.):
    """a trunk from a to b: ribbed bark, burls, roots that spread at a, a torn end at b; moss on what faces up"""
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.linalg.norm(b - a); w = np.cross(u, [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0]); w /= np.linalg.norm(w); q = np.cross(u, w); nu, nv = (22, 12) if not far else (10, 5); L = np.linalg.norm(b - a); V, N, C, I = [], [], [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu):
            th = i / nu * math.tau; rib = 1 + .10 * math.sin(th * 5 + seed + 2 * t) + .06 * math.sin(th * 11 - seed + 5 * t) + .09 * math.sin(t * 9 + th * 2 + seed); f = 1 + flare * (1 - t) ** 3 * (.55 + .75 * max(0, math.sin(th * 2.5 + seed))) ; r = (r0 + (r1 - r0) * t) * rib * f; d = w * math.cos(th) + q * math.sin(th); e = torn * (.5 + .5 * math.sin(th * 3 + seed * 2)) * (.6 + .4 * math.sin(th * 7)) * (t > .99); p = a + u * (L * t + e) + d * r; V.append(p); N.append(d + u * .1); bark = rgb('#54442f') * (1 - .3 * (math.sin(th * 5 + seed + 2 * t) < 0)); g = np.clip(d[1] * 1.1 + .35 + .35 * math.sin(p[0] * 3 + p[2] * 2.3 + p[1] * 1.7), 0, 1); C.append(bark + (rgb('#46592a') - bark) * g * .85)
    for j in range(nv):
        for i in range(nu): A, B_, D_, E = j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu; I += [A, D_, B_, B_, D_, E]
    t0 = np.cross(np.subtract(V[nu], V[0]), np.subtract(V[1], V[0])); I = I if np.dot(t0, N[0]) > 0 else [I[k + o] for k in range(0, len(I), 3) for o in (0, 2, 1)]; m.add(V, N, np.array(C), I)
    c = b + u * torn * .1; k = nv * nu; m.add([c] + V[k:], [u] * (nu + 1), rgb('#8a6b48'), [z for i in range(nu) for z in (0, 1 + i, 1 + (i + 1) % nu, 0, 1 + (i + 1) % nu, 1 + i)])
def moss(m, a, b, r, far, seed):
    bole(m, a, b, r, r * .72, far, seed, .5, .35); R = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float)
    for i in range(9 if not far else 4): t = R.random(); p = a + (b - a) * t; ferns(m, p[0], p[1] + r * .7, p[2], .5, far, seed + i, 5)
def ferns(m, x, y, z, k, far, seed, n=9):
    """a fern: arching fronds cut into leaflets, dark below, a little lighter at the tips"""
    R = np.random.default_rng(seed); n = n if not far else 6
    for i in range(n):
        a = 6.2832 * i / n + R.uniform(-.2, .2); L = k * R.uniform(.7, 1.15); f = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)]); lift = R.uniform(.75, 1.1); at = lambda t: np.array([x, y, z]) + f * L * t + np.array([0, L * (lift * t - .95 * t * t), 0]); c0 = rgb(tint('#3f6324', R.uniform(.8, 1.15))); c1 = rgb(tint('#6c9038', R.uniform(.85, 1.15))); q = 9 if not far else 4
        for j in range(q):
            t = .12 + .86 * j / q; w = .30 * L * math.sin(math.pi * min(1, .16 + .84 * t)) ** .8; p, e = at(t), at(min(1, t + .62 / q)); c = c0 + (c1 - c0) * t
            for d in (-1, 1): tip = (p + e) / 2 + s * d * w + f * .10 * L + np.array([0, -.10 * w, 0]); nn = np.array([.2 * d * s[0], .95, .2 * d * s[2]]); m.add([p, e, tip], [nn] * 3, c, [0, 1, 2, 0, 2, 1])
@thing('mc_tronco', 700, 0)
def tronco(far): m = M(89); moss(m, (-4.2, .25, .3), (4.0, 1.0, -.3), .55, far, 3); moss(m, (.6, .7, -.1), (2.2, 2.6, -1.6), .22, far, 4); [ferns(m, x, .1, z, 1.1, far, i) for i, (x, z) in enumerate(((-2.8, 1.1), (1.4, 1.2), (-.4, -1.1), (3.2, .9)))]; return m
@thing('mc_tocon', 600, 0)
def tocon(far): m = M(90); bole(m, (0, -.4, 0), (.12, 1.25, .05), .72, .55, far, 6, 1.3, .7); [ferns(m, x, y, z, k, far, 20 + i) for i, (x, y, z, k) in enumerate(((0, 1.35, 0, .9), (1.2, 0, .4, 1.2), (-1.1, 0, -.5, 1.2), (.1, 0, -1.4, 1.0)))]; return m
@thing('mc_helecho', 500, 0)
def helecho(far): m = M(91); [ferns(m, x, -.05, z, k, far, 30 + i, 10) for i, (x, z, k) in enumerate(((0, 0, 1.5), (1.5, .6, 1.15), (-1.4, .5, 1.2), (.3, -1.4, 1.1)))]; return m


def platano(k, far):      # a banana plant: a stout stem of old sheaths, broad arching leaves folded along their rib, a bunch under them
    m = M(100 + k); R = np.random.default_rng(140 + k); H = (2.5, 3.0)[k]; m.rod((0, -.4, 0), (.12, H, 0), .17, .10, 8 if not far else 5, '#7f8450'); n = 9 if not far else 6
    for i in range(n):
        a = i * 2.39996 + R.uniform(-.2, .2); age = i / n; L = R.uniform(1.9, 2.5) * (1 if i < n - 2 else .75); f = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-math.sin(a), 0, math.cos(a)]); up = 1.25 - 1.0 * (1 - age); g = 6 if not far else 3; at = lambda t: np.array([.12, H - .1, 0]) + f * L * t * .92 + np.array([0, L * (up * t - (.95 + .3 * (1 - age)) * t * t), 0]); c0 = rgb(tint(('#4f7a30', '#5d8a36', '#6f9440')[i % 3], R.uniform(.85, 1.15)))
        for j in range(g):
            t0, t1 = .10 + .90 * j / g, .10 + .90 * (j + 1) / g; w = lambda t: .34 * math.sin(math.pi * min(1, .10 + .90 * t)) ** .55 + .01; p, q = at(t0), at(t1)
            for d in (-1, 1): b, c = p + s * d * w(t0) - [0, .13 * w(t0) * 2, 0], q + s * d * w(t1) - [0, .13 * w(t1) * 2, 0]; nn = np.array([.35 * d * s[0], .9, .35 * d * s[2]]); m.add([p, q, c, b], [nn] * 4, c0 * (.94 if d < 0 else 1.06), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    if k: m.rod((.15, H - .1, 0), (.55, H - .55, .1), .04, .03, 4, '#7f8450'); m.lathe(.58, H - 1.35, .1, [(.05, 0), (.20, .2), (.24, .5), (.12, .85)], 7 if not far else 5, '#8fa33c')
    return m
for _k in (0, 1): thing(f'mc_platano{_k}', 700, 0)(lambda far, k=_k: platano(k, far))


@thing('mc_colmenas', 700, 0)
def colmenas(far):      # beehives cut from palm trunks, a flat stone on each
    m = M(92); [(m.lathe(x, 0, z, [(.36, 0), (.33, .5), (.36, 1.05)], 9 if not far else 6, '#8a6f4c'), m.box(x, 1.05, z, .95, .12, .85, STONES[i % 8], yaw=i)) for i, (x, z) in enumerate(((-2.4, 0), (-1.2, .2), (0, 0), (1.2, .25), (2.4, .05), (-1.8, 1.3), (-.5, 1.4), (.8, 1.35)))]; return m
@thing('mc_horno', 700, 0)
def horno(far): m = M(93); stones(m, (1.8, 0), (-1.8, 0), -.8, 1.0, far, 94); stones(m, (-1.8, 3), (1.8, 3), -.8, 1.0, far, 95); stones(m, (-1.8, 0), (-1.8, 3), -.8, 1.0, far, 96); stones(m, (1.8, 3), (1.8, 0), -.8, 1.0, far, 97); m.lathe(0, 1.0, 1.5, [(1.7, 0), (1.62, .5), (1.2, 1.1), (.5, 1.45), (.01, 1.5)], 16 if not far else 8, LIME); m.box(0, 1.0, .02, 1.0, .8, .5, BASALT); return m
@thing('mc_atrapa', 900, 0)
def atrapa(far):      # nets that comb the water out of the cloud
    m = M(98)
    for x in (-6, -2, 2, 6): m.box(x, -.5, 0, .14, 5.3, .14, '#6a665e'); m.rod((x, 4.4, 0), (x + .1, -.2, 2.0), .025, .025, 3, '#8a857a')
    for x in (-4, 0, 4):
        n = 11 if not far else 4
        for i in range(n): a = 4 * i / n - 2; m.quad((x + a, 1.5, 0), (x + a + 4 / n * .55, 1.5, 0), (x + a + 4 / n * .55, 4.6, 0), (x + a, 4.6, 0), '#4d6a58', both=True)
        m.box(x, 1.42, 0, 4, .1, .1, '#5a5650'); m.box(x, 4.6, 0, 4, .1, .1, '#5a5650')
    m.rod((-6, 1.25, 0), (6, 1.05, 0), .11, .11, 6, '#9aa0a0'); m.box(6.8, -.4, 0, 1.6, 1.6, 1.6, STONES[2]); return m


# ------------------------------------------------------------------------------------------------ rock
def noise3(p, f, seed):
    q = np.asarray(p, float) * f; return sum(np.sin(q[..., 0] * a + q[..., 1] * b + q[..., 2] * c + seed * d) * k for a, b, c, d, k in ((1.0, .4, .7, 1.1, .5), (-.6, 1.3, .9, 2.3, .4), (1.9, .8, -1.5, 3.1, .25), (-2.3, 1.7, 2.1, .7, .18)))


def tooth(m, H, a, b, seed, far, foot=-20, lean=(0, 0), dyke=True, scrub=False):
    """a tooth of old basalt: a ribbed, broken outline, level beds that stand out, two paler dykes that run up it; normals of its own shape, so that it reads as rock and not as a cone"""
    nu, nv = ((50, 38), (28, 20), (16, 10))[int(far)]; R = np.random.default_rng(seed); th = np.arange(nu) / nu * math.tau; V = np.linspace(0, 1, nv + 1); P = np.zeros((nv + 1, nu, 3)); C = np.zeros((nv + 1, nu, 3)); beds = R.uniform(.5, 1, 40)
    for j, v in enumerate(V):
        y = foot + (H - foot) * v; t = max(0, y / H); prof = (1.32 - .62 * t ** .8) * (1 - .86 * max(0, (t - .84) / .16) ** 1.6) if t > 0 else 1.32 + .3 * -y / 20
        d = np.c_[np.sin(th), np.zeros(nu), -np.cos(th)]; g = np.abs(np.sin(th * 2.5 + seed * 1.7 + .8 * np.sin(4 * t + seed))) ** .45; rib = .80 + .24 * g + .11 * np.sin(th * 3 + seed + 1.3 * t) + .07 * np.sin(th * 7 + seed * 2 + 3 * t) + .05 * np.sign(np.sin(th * 13 + 2.2 * np.sin(th * 2 + seed))) * .7; bed = 1 + .055 * (beds[int(y / 5.5) % 40] - .75) * 4 * .6
        r = prof * rib * bed; q = np.c_[d[:, 0] * a * r + lean[0] * t * t, np.full(nu, y), d[:, 2] * b * r + lean[1] * t * t]; q += d * (noise3(q, .16, seed)[:, None] * 1.5 + noise3(q, .55, seed + 3)[:, None] * .55); q[:, 1] += noise3(q, .12, seed + 9) * 3.5 * max(0, (t - .6) / .4); P[j] = q
    c0, c1, c2 = rgb('#7a5f4e'), rgb('#94735a'), rgb('#5a4740')
    for j in range(nv + 1):
        for i in range(nu):
            y = P[j, i, 1]; k = .5 + .5 * math.sin(y / 5.5 * 1.9 + noise3(P[j, i], .05, 2)); c = c0 * (1 - k) + c1 * k; s = noise3(P[j, i], .09, seed + 5); c = c + (c2 - c) * np.clip(s * .8, 0, .7)
            if dyke and (abs((th[i] - 1.0 - .18 * math.sin(y / 17)) % math.tau) < .16 or abs((th[i] - 5.2 - .12 * math.sin(y / 13)) % math.tau) < .13): c = rgb('#b79a7c')
            C[j, i] = c * (.72 + .36 * min(1, max(0, (y + 6) / (H * .5))))
    dv = np.gradient(P, axis=0); du = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; cen = P.mean(1, keepdims=True); N *= np.where(((P - cen) * N).sum(2, keepdims=True) < 0, -1, 1)
    I = [k for j in range(nv) for i in range(nu) for k in (j * nu + i, (j + 1) * nu + i, j * nu + (i + 1) % nu, j * nu + (i + 1) % nu, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu)]
    t = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); I = I if np.dot(t, N[0, 0]) > 0 else [I[q + o] for q in range(0, len(I), 3) for o in (0, 2, 1)]
    m.add(P.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3), I); top = P[-1].mean(0); k0 = len(m.V); m.add(np.r_[P[-1], [top + [0, 1.0, 0]]], [(0, 1, 0)] * (nu + 1), rgb('#8a7a4c'), [q for i in range(nu) for q in (i, nu, (i + 1) % nu)] + [q for i in range(nu) for q in (i, (i + 1) % nu, nu)])
    # scrub on its ledges
    R = np.random.default_rng(seed + 50)
    for _ in range((70 if not far else 22) if scrub else 0): j, i = int(R.uniform(nv * .3, nv)), int(R.integers(nu)); p = P[j, i]; leaves(m, p[0], p[1] + .2, p[2], R.uniform(.6, 1.2) * (1 if not far else 1.7), ('#6f7c40', '#5d6e36', '#8a8a4e')[int(R.integers(3))], far, n=3)
@thing('mc_cortada', 9000, 0)
def cortada(far):
    """Montaña Cortada: a cone of red and black cinder that the quarrymen cut into slices like a cake; the cuts are open to the front (−z), their walls striped with the beds of the eruption"""
    m = M(120); H, Rb, Rt = 86, 168, 30; n = 72 if not far else 36; L = 14 if not far else 7
    top = lambda r, a: max(0., min(H, H * (Rb - r) / (Rb - Rt))) - (12 * max(0, 1 - r / Rt) ** 1.0 if r < Rt else 0) + 1.6 * math.sin(a * 5 + r / 23) + 1.1 * math.sin(a * 9 - r / 11)
    slices = [(-70, -46), (-37, -20), (-10, 7), (18, 34), (45, 66)]      # degrees from the front where the cone still stands; between them the cuts
    inside = lambda a: any(l <= a <= h for l, h in slices) or not -70 < a < 66; edge = sorted({q for s in slices for q in s}); D = math.radians; r0 = 44      # (the cuts end at a core)
    beds = ['#4a322c', '#85452f', '#9c5a3a', '#5e3a30', '#b0804e', '#74402f', '#3e2f2b', '#93503a', '#b88f5e', '#664036']
    def pt(r, a, y): return (math.sin(D(a)) * r, y, -math.cos(D(a)) * r)
    A_ = sorted(set([-180 + 360 * i / n for i in range(n + 1)] + edge)); rs = [0, 8, 18, Rt, r0] + list(np.linspace(r0, Rb, L)[1:])
    for a0, a1 in zip(A_, A_[1:]):
        mid = (a0 + a1) / 2; cut = not inside(mid)
        for q0, q1 in zip(rs, rs[1:]):
            if cut and q0 >= r0 - .1: continue
            v = [pt(q0, a0, top(q0, D(a0))), pt(q1, a0, top(q1, D(a0))), pt(q1, a1, top(q1, D(a1))), pt(q0, a1, top(q0, D(a1)))]; nn = np.array([math.sin(D(mid)) * .55, .83, -math.cos(D(mid)) * .55]) if q0 >= Rt else np.array([-math.sin(D(mid)) * .3, .95, math.cos(D(mid)) * .3]); g = np.clip((q0 - 60) / 90, 0, 1) if inside(mid) else 0; c = rgb('#7d4030') * (1 - g) + rgb('#7f7c42') * g; c = c * (.9 + .16 * math.sin(mid * .35 + q0 * .13)); na = lambda A: (lambda q: q / np.linalg.norm(q))(np.array([math.sin(D(A)) * .55, .83, -math.cos(D(A)) * .55]) if q0 >= Rt else np.array([-math.sin(D(A)) * .3, .95, math.cos(D(A)) * .3])); shade = [c * (.94 + .10 * math.sin(A * .35 + r * .13)) for r, A in ((q0, a0), (q1, a0), (q1, a1), (q0, a1))]; m.add(v, [na(a0), na(a0), na(a1), na(a1)], np.array(shade), [0, 1, 2, 0, 2, 3])
        if cut:      # the core's face at the back of a cut, and the cut's floor
            face(m, pt, r0, a0, r0, a1, lambda s: top(r0, D(mid)), beds, far, np.array([math.sin(D(mid)), .05, -math.cos(D(mid))]))
            m.quad(pt(r0, a0, .5), pt(Rb * .98, a0, .3), pt(Rb * .98, a1, .3), pt(r0, a1, .5), '#6a3d30')
    for a in edge:      # the walls of the cuts, bed by bed
        w = 1 if any(abs(a - s[1]) < .1 for s in slices) else -1; nn = np.array([math.cos(D(a)) * w, .05, math.sin(D(a)) * w]); [face(m, pt, p, a, q, a, lambda s, a=a, p=p, q=q: top(p, D(a)) + (top(q, D(a)) - top(p, D(a))) * s, beds, far, nn, 1) for p, q in zip(rs, rs[1:]) if p >= r0 - .1 and q > p]
    return m


def face(m, pt, ra, aa, rb, ab, top, beds, far, nn, k=0):
    """an upright cut from (ra, aa) to (rb, ab) under a slanting top, striped with beds that lean outward as the cinder fell"""
    k = k or 2; B = 17 if not far else 9; same = ra == rb
    for i in range(k):
        s0, s1 = i / k, (i + 1) / k; R0, R1 = ra + (rb - ra) * s0, ra + (rb - ra) * s1; A0, A1 = aa + (ab - aa) * s0, aa + (ab - aa) * s1; t0, t1 = top(s0), top(s1)
        for j in range(B):
            h = lambda t, s, j: t * j / B; y00, y01, y10, y11 = h(t0, s0, j), h(t0, s0, j + 1), h(t1, s1, j), h(t1, s1, j + 1); c = rgb(beds[(j * 3 + (j // 4)) % len(beds)]) * (.86 + .2 * math.sin(j * 5.1 + i * .9)); v = [pt(R0, A0, y00), pt(R1, A1, y10), pt(R1, A1, y11), pt(R0, A0, y01)]
            I = [0, 1, 2, 0, 2, 3]; g = np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])); I = I if np.dot(g, nn) > 0 else [0, 2, 1, 0, 3, 2]; m.add(v, [nn] * 4, c, I)


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); K = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': 'Masca: tools/masca/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/masca/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in K.items()})


if __name__ == '__main__': main()
