#!/usr/bin/env python3
"""[tourmalet treatment, 26 Dec 2026] What stands along the Tourmalet as one street kit (scene "roadKit"): the tall grey houses of Luz and Barèges under steep slates with their dormers, the walled church of the Templars, the baths of Barèges, stepped-gable barns, a watermill, the ruined castle; avalanche walls and racks, the lift's house, a shepherd's hut; the inn on the pass, the forge with its broken fork, stalls and fans' flags. Fronts look along −z. Two levels each.
  python3 tools/tourmalet/kit.py [-v]      → models/tourmalet/street.json
  python3 tools/tourmalet/kit.py pic       → models/tourmalet/summit.json (the Pic du Midi and its observatory; after ground.py)"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from roubaix.forms import K
from linncove.kit import person, hue
import stelvio.street_kit as SV
import transfagarasan.kit as TF
KIT, REACH, FOOT = {}, {}, {}
SLATE, SLATE2, SLATE3, STONE, STONED, STONEL, QUOIN, WOOD, WOODD, WOODL, WHITE, IRON, GLASS, GREEN = '#565b63', '#4d525a', '#626770', '#8b8577', '#676258', '#aca695', '#a9a28f', '#7a5638', '#4d3626', '#a68057', '#f1ede2', '#2b2f33', '#2f3a40', '#4d6a30'


def rubble(m, x0, x1, y0, y1, z, col, to=-1, top=None, ax=0, k=1.):
    """a wall of laid stones: courses of uneven height, every stone a tone of its own, dark joints between; top(x) → the wall's upper edge there; ax 1: a side wall, in the plane x = z"""
    R = m.R; y = y0
    while y < y1 - .1:
        h = R.uniform(.34, .56) * k; h = y1 - y if y1 - y - h < .24 else h; x = x0
        while x < x1 - .05:
            w = R.uniform(.45, 1.15) * k; w = x1 - x if x1 - x - w < .3 else w; e = min(y + h, *(top(q) for q in (x + .03, x + w - .03))) if top else y + h
            if e > y + .1:
                c = hue(hue(col, ('#5f5a50', '#b9b2a2', '#8a7a62', '#77787a')[int(R.integers(4))], R.uniform(.05, .42)), '#000000', 0); a, b, g = x + .025, x + w - .025, y + .025; P = [(a, g), (b, g), (b, e - .02), (a, e - .02)]; m.face(*[((u, v, z + .02 * to) if not ax else (z + .02 * to, v, u)) for u, v in P], c, (0, 0, to) if not ax else (to, 0, 0))
            x += w
        y += h


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def roof(m, w, d, y, rise, col, over=.45, hip=0., z0=0.):
    """steep slates, the ridge along x, the eaves kicked out a little; hip: how much of each end is cut back to a hip (0–1)"""
    h = d / 2; x0, x1 = -w / 2 - (.12 if hip else .02), w / 2 + (.12 if hip else .02); zm = z0 + h; k = rise / h; r = hip * w * .30; kick = 1.1
    for s in (-1, 1):
        ze, zk = zm + s * (h + over), zm + s * (h - kick); yk = y + k * kick; ye = y - over * k * .45
        m.face((x0, ye, ze), (x1, ye, ze), (x1, yk, zk), (x0, yk, zk), hue(col, SLATE3, .25), (0, 1, s)); m.face((x0, yk, zk), (x1, yk, zk), (x1 - r, y + rise, zm), (x0 + r, y + rise, zm), col, (0, 1, s)); m.face((x0, ye - .16, ze), (x1, ye - .16, ze), (x1, ye, ze), (x0, ye, ze), WOODD, (0, 0, s)); m.face((x0, ye - .15, ze), (x1, ye - .15, ze), (x1, y - .15, zm + s * h), (x0, y - .15, zm + s * h), WOODD, (0, -1, 0))
        for x, t in ((x0, -1), (x1, 1)):
            if hip: m.tri((x, y + k * kick, zm - s * 0), (x, yk, zk), (x - t * r, y + rise, zm), hue(col, '#000000', .06), (t, .6, 0))
    if hip: [m.face((x, y - .1, z0 - over * .3), (x, y - .1, z0 + d + over * .3), (x, y + k * kick, z0 + d - kick), (x, y + k * kick, z0 + kick), hue(col, SLATE3, .2), (t, .3, 0)) for x, t in ((x0, -1), (x1, 1))]
    m.box(0, y + rise - .06, zm, x1 - x0 - 2 * r, .16, .3, STONED)


def ends(m, w, d, y0, y, rise, col, hip):      # the two side walls, up to the slates
    for t in (-1, 1): x = t * w / 2; m.face((x, y0, 0), (x, y0, d), (x, y, d), (x, y, 0), col, (t, 0, 0)); hip or m.tri((x, y, 0), (x, y, d), (x, y + rise, d / 2), col, (t, 0, 0)); d > 8.5 and [(m.box(x + t * .02, h, z, .08, 1.55, 1.15, QUOIN), m.box(x + t * .04, h + .1, z, .10, 1.3, .9, GLASS)) for z in (d * .28, d * .72) for h in ((1.3, 4.1, 7.1) if y > 8.8 else (1.3, 4.1) if y > 5.5 else (1.3,))]; d > 8.5 and not hip and (m.box(x + t * .02, y + rise * .22, d / 2, .08, 1.15, .95, QUOIN), m.box(x + t * .04, y + rise * .22 + .1, d / 2, .10, .92, .7, GLASS))


def window(m, x, y, w, h, far, sh, lit=0, z=0.):
    m.F(x - w / 2 - .17, x + w / 2 + .17, y - .16, y + h + .20, z - .03, QUOIN); m.win(x, y, w, h, z - .03, far, lit, sill=False, lintel=QUOIN)
    if sh:
        for s in (-1, 1):
            if far: m.F(x + s * (w / 2 + .40) - .24, x + s * (w / 2 + .40) + .24, y, y + h, z - .05, sh)
            else: m.box(x + s * (w / 2 + .42), y - .02, z - .07, .48, h + .04, .06, sh); [m.box(x + s * (w / 2 + .42), y + .2 + i * (h - .5), z - .105, .42, .07, .02, hue(sh, '#000000', .25)) for i in (0, 1)]
    if not far: m.box(x, y - .26, z - .10, w + .46, .10, .24, STONEL)


def dormer(m, x, y, z, far, col, wall=WHITE):
    m.box(x, y, z + .9, 1.3, 1.5, 1.8, wall); m.win(x, y + .25, .8, 1.05, z, far, 0, sill=False, lintel=WOODD)
    for s in (-1, 1): m.face((x + s * .95, y + 1.35, z - .3), (x + s * .95, y + 1.35, z + 2.6), (x, y + 2.35, z + 2.6), (x, y + 2.35, z - .3), col, (s, 1, 0))
    m.tri((x - .7, y + 1.48, z - .02), (x + .7, y + 1.48, z - .02), (x, y + 2.25, z - .02), wall, (0, 0, -1))


stones = rubble


def maison(seed, wall, sh, w=8.4, floors=3, d=10.5, rise=5.4, col=SLATE, shop=None, hip=0., rubble=False):
    def f(far):
        m = K(seed); fh = 2.95; g = 3.3; top = g + fh * (floors - 1) + .35; body = STONE if rubble else wall; m.box(0, -1.2, d / 2, w - .02, 1.75, d, STONED); m.face((-w / 2, .5, 0), (w / 2, .5, 0), (w / 2, top, 0), (-w / 2, top, 0), hue(body, '#000000', .3) if rubble and not far else body, (0, 0, -1)); rubble and not far and stones(m, -w / 2, w / 2, .5, top, 0, STONE); m.face((-w / 2, .5, d), (w / 2, .5, d), (w / 2, top, d), (-w / 2, top, d), body, (0, 0, 1)); ends(m, w, d, .5, top, rise, body, hip); roof(m, w, d, top, rise, col, hip=hip)
        n = 3 if w > 8 else 2; X = [(i - (n - 1) / 2) * w / n * .94 for i in range(n)]
        for s in (-1, 1):      # corner stones, long and short by turns
            m.F(s * w / 2 - (.46 if s > 0 else 0), s * w / 2 + (.46 if s < 0 else 0), .5, top, -.03, QUOIN) if far else [m.F(s * w / 2 - ((.62, .40)[i % 2] if s > 0 else 0), s * w / 2 + ((.62, .40)[i % 2] if s < 0 else 0), .5 + i * .42, .5 + i * .42 + .39, -.03, QUOIN) for i in range(int((top - .5) / .42))]
        for x in (-w * .24, w * .24):      # the back, over the gardens
            for q in range(floors): m.box(x, 1.2 + fh * q, d, 1.15, 1.5, .08, QUOIN); m.box(x, 1.3 + fh * q, d + .02, .9, 1.25, .10, GLASS)
        for fl in range(1, floors):
            for i, x in enumerate(X): window(m, x, g + fh * (fl - 1) + .75, 1.0, 1.62 if fl == 1 else 1.4, far, sh, lit=0)
        m.box(0, g + .12, -.05, w, .16, .14, QUOIN)
        if shop:
            m.F(-w / 2 + .6, w / 2 - .6, .45, 2.95, -.05, shop); [m.F(x - .95, x + .95, .95, 2.35, -.07, GLASS, 0, .5) for x in (X[0], X[-1])]; m.F(-.5 if n == 3 else -.45, .5 if n == 3 else .45, .45, 2.5, -.07, hue(shop, '#000000', .4))
            c = hue(shop, WHITE, .1); [m.quad((x1, 2.62, -1.35), (x0, 2.62, -1.35), (x0, 3.1, -.05), (x1, 3.1, -.05), WHITE if i % 2 else c, both=True) for i, (x0, x1) in enumerate(zip(np.linspace(-w / 2 + .5, w / 2 - .5, 11)[:-1], np.linspace(-w / 2 + .5, w / 2 - .5, 11)[1:]))]
        else:
            for x in X[1:] if n > 2 else X[1:]: window(m, x, 1.15, 1.0, 1.4, far, sh)
            m.F(X[0] - .75, X[0] + .75, .3, 2.75, -.03, QUOIN); m.F(X[0] - .55, X[0] + .55, .3, 2.55, -.05, sh or WOODD); m.box(X[0], -.3, -.45, 1.5, .45, .9, STONEL)
        for x in ((-w * .24, w * .24) if w > 8 else (0,)): dormer(m, x, top + rise * .22, .9, far, col, wall)
        for s in (-1, 1): m.box(s * (w / 2 - .7), top + rise - 1.6, d * .5, .8, 2.9, 1.1, STONE); m.box(s * (w / 2 - .7), top + rise + 1.3, d * .5, .95, .14, 1.25, STONED)
        if not far:
            for i, x in enumerate(X):
                if (seed + i) % 2: y = g + .48; m.box(x, y, -.27, 1.2, .2, .26, WOODD); [m.ball(x - .5 + .125 * j, y + .27, -.30, .13, ('#c3322c', '#d9567f', GREEN)[j % 3], 5) for j in range(9)]
        return m
    return f


HOUSES = [dict(wall='#bab3a4', sh='#6d3730', floors=3, w=8.6, shop='#3f5a4a', rise=6.0), dict(wall='#a39c8e', sh='#4f6673', floors=2, w=7.4, rubble=True, rise=6.0), dict(wall='#aaa08c', sh='#4a5f4a', floors=2, w=9.4, col=SLATE2, hip=1., rise=6.6), dict(wall='#cbc6ba', sh='#66757f', floors=2, w=7.6, shop='#7a2f2a', rise=6.2),
          dict(wall='#98907f', sh='#6b4a34', floors=2, w=8.8, col=SLATE3, rise=6.4, rubble=True), dict(wall='#b8a68b', sh='#46647a', floors=3, w=8.2, hip=1., rise=5.6), dict(wall='#a59c8a', sh='#7a4a40', floors=3, w=8.0, rubble=True, col=SLATE2, rise=6.0), dict(wall='#c6bfb0', sh='#50694f', floors=2, w=9.0, shop='#35506b', rise=6.4)]
HOUSES += [dict(wall='#d9d2c4', sh='#3f6a72', floors=2, w=8.0, rise=6.8, col=SLATE3), dict(wall='#b59a86', sh='#e4ddcd', floors=3, w=7.8, rise=5.8, hip=1.), dict(wall='#8f8a80', sh='#8a3a34', floors=2, w=9.6, rise=6.2, rubble=True, shop='#8a5a2a')]
for i, q in enumerate(HOUSES): thing(f'tm_maison{i}', 460)(maison(40 + i, **q))


@thing('tm_auberge', 1400)
def inn(far): return maison(61, '#d8d2c4', '#7d3a30', w=22, floors=3, d=12, rise=6.4, rubble=True)(far)


def steps(m, w, d, y, rise, z, far):      # a gable that goes up in steps, each under a flat stone
    n = 7 if not far else 5; h = w / 2
    for i in range(n):
        a = h * (1 - i / n); t = y + rise * (i + 1) / n + .25; m.box(0, y - .1 if i == 0 else y + rise * i / n + .1, z, 2 * a, t - (y - .1 if i == 0 else y + rise * i / n + .1), .55, STONE)
        for s in (-1, 1): m.box(s * (a - h / n / 2), t, z, h / n + .14, .14, .74, STONEL)


@thing('tm_grange', 520)
def barn(far):      # a hay barn of the high meadows: dry stone, slates between two stepped gables, its hay door in the front one; the ridge runs away from the road
    m = K(70); w, d, y, r = 7.4, 10., 4.2, 4.6; m.box(0, -1.4, d / 2, w, 1.4 + y, d, hue(STONE, '#000000', .3) if not far else STONE); [steps(m, w + .1, d, y, r, z, far) for z in (.2, d - .2)]
    if not far: rubble(m, -w / 2, w / 2, -.4, y + .1, 0, STONE); [rubble(m, 0, d, -.4, y - .1, s * w / 2, STONE, s, None, 1) for s in (-1, 1)]; rubble(m, -w / 2, w / 2, y + .1, y + r, -.09, STONE, top=lambda x: y + r * (1 - abs(x) / (w / 2)) + .1)
    for s in (-1, 1): m.face((s * (w / 2 + .45), y - .5, .5), (s * (w / 2 + .45), y - .5, d - .5), (0, y + r - .25, d - .5), (0, y + r - .25, .5), SLATE, (s, 1, 0)); m.face((s * (w / 2 + .45), y - .66, .5), (s * (w / 2 + .45), y - .66, d - .5), (s * (w / 2 + .45), y - .5, d - .5), (s * (w / 2 + .45), y - .5, .5), WOODD, (s, 0, 0))
    m.F(-1.25, 1.25, 0, 2.7, -.10, WOODD); m.F(-.9, .9, y + .4, y + 2.1, -.12, '#2a211a'); m.F(-.85, .85, y + .4, y + 1.3, -.14, '#b79a55'); m.box(0, 2.7, -.14, 3.1, .3, .2, STONEL)
    if not far: [m.box(x, .1, -.13, .04, 2.5, .03, WOOD) for x in (-.8, -.4, 0, .4, .8)]; [m.box(s * w / 2, 2.0, 2 + 3 * i, .08, .7, .35, '#2a211a') for s in (-1, 1) for i in range(3)]
    return m


@thing('tm_ferme', 520)
def farm(far):      # a farmhouse: the dwelling and the byre under one long roof
    m = K(71); w, d, y = 15., 9., 5.6; m.box(0, -1.3, d / 2, w, 1.3 + .5, d, STONED); m.face((-w / 2, .5, 0), (w / 2, .5, 0), (w / 2, y, 0), (-w / 2, y, 0), '#ddd6c8', (0, 0, -1)); m.face((-w / 2, .5, d), (w / 2, .5, d), (w / 2, y, d), (-w / 2, y, d), STONE, (0, 0, 1)); ends(m, w, d, .5, y, 5., STONE if far else hue(STONE, '#000000', .3), 0); roof(m, w, d, y, 5., SLATE2); far or [(rubble(m, 0, d, .4, y, s * w / 2, STONE, s, None, 1), rubble(m, 0, d, y, y + 5, s * w / 2, STONE, s, lambda z: y + 5 * (1 - abs(z - d / 2) / (d / 2)) - .1, 1)) for s in (-1, 1)]
    [window(m, x, h, .95, 1.3, far, '#5f7a60') for x in (-5.8, -3.4, -1.0) for h in ((.95, 3.6) if x != -3.4 else (3.6,))]; m.F(-3.95, -2.85, .1, 2.3, -.05, WOODD); m.F(2.2, 5.0, .1, 3.2, -.05, WOODD); m.F(2.6, 4.6, 3.9, 5.2, -.05, '#2a211a'); m.F(2.65, 4.55, 3.9, 4.7, -.07, '#b79a55'); [dormer(m, x, y + .9, .8, far, SLATE2, '#ddd6c8') for x in (-4.6, -2.0)]; m.box(-6.6, y + 3.6, d / 2, .9, 2.8, 1.2, STONE); return m


@thing('tm_eglise', 1500)
def church(far):      # Saint-André of Luz: a fortified church, its square tower and its ring wall both with battlements
    m = K(72); W2 = '#a39d90'; teeth = lambda x0, x1, z, y, n, ax=0: [m.box(x if not ax else z, y, z if not ax else x, (x1 - x0) / n * .55 if not ax else .7, .95, .7 if not ax else (x1 - x0) / n * .55, W2) for x in np.linspace(x0, x1, n)]
    D = hue(W2, '#000000', .3) if not far else W2; far or (rubble(m, -10, -2, 0, 18, 5, W2, k=1.35), rubble(m, 5, 13, 0, 18, -10, W2, -1, None, 1, 1.35), rubble(m, -22, -3.5, 0, 4.2, -.4, W2, k=1.2), rubble(m, 3.5, 22, 0, 4.2, -.4, W2, k=1.2), [rubble(m, 0, 18, 0, 4.2, s * 22, W2, s, None, 1, 1.4) for s in (-1, 1)], rubble(m, -2, 16, 2, 8.5, 5, W2, k=1.35))
    m.box(-6, -1, 9, 8, 19, 8, D); [teeth(-9.6, -2.4, z, 18, 5) for z in (5.3, 12.7)]; [teeth(5.4, 12.6, x, 18, 5, 1) for x in (-9.65, -2.35)]; roof_y = 18.2; P = [(-9.2, roof_y, 5.8), (-2.8, roof_y, 5.8), (-2.8, roof_y, 12.2), (-9.2, roof_y, 12.2)]; [m.tri(P[i], P[(i + 1) % 4], (-6, 25.5, 9), SLATE, ((P[i][0] + P[(i + 1) % 4][0]) / 2 + 6, 1, (P[i][2] + P[(i + 1) % 4][2]) / 2 - 9)) for i in range(4)]
    for x in (-7.3, -4.7): m.box(x, 13.4, 4.96, 1.1, 2.6, .12, '#2a2622'); m.lathe(x, 16, 5.0, [(.55, 0), (.55, .08), (.02, .09)], 10, '#2a2622', axis=(0, 0, -1))
    m.box(7, -1, 9.5, 18, 9.5, 9, D); m.saddle(-2, 16, 5, 14, 8.5, 6.2, SLATE2, over=.4, gable=W2); m.lathe(16, -1, 9.5, [(4.6, 0), (4.6, 8.4), (4.9, 8.5), (.1, 12.4)], 14 if not far else 8, W2); [m.box(x, 3.2, 4.98, .8, 3.2, .12, GLASS) for x in (2, 6, 10)]
    L = 22; [m.box(x, -1, 0, w, 5.2, .8, D) for x, w in ((-12.7, 18.6), (12.7, 18.6))]; teeth(-L + .5, -4, 0, 4.2, 12); teeth(4, L - .5, 0, 4.2, 12); m.box(0, 3.4, 0, 6.8, 2.6, .8, D); far or rubble(m, -3.3, 3.3, 3.4, 6.0, -.4, W2); teeth(-3, 3, 0, 6.0, 5); m.lathe(0, 3.4, -.43, [(3.0, 0), (3.0, .03), (.02, .04)], 16 if not far else 8, '#3a332b', axis=(0, 0, -1)) if False else None; [m.box(s * 1.45, 0, .5, 2.7, 3.4, .14, WOODD) for s in (-1, 1)]; [m.box(s * .4, 1.5, .4, .12, .4, .1, IRON) for s in (-1, 1)]; [m.box(s * 3.4, -1, 0, .9, 7, 1.0, QUOIN) for s in (-1, 1)]; [m.box(s * (L - .4), -1, 9, .8, 5.2, 18, W2) for s in (-1, 1)]; [teeth(1, 17, s * (L - .4), 4.2, 10, 1) for s in (-1, 1)]; return m


@thing('tm_chateau', 3200)
def castle(far):      # Sainte-Marie's castle on its hill between Luz and Esterre: a round tower and a square one, a broken wall between them
    m = K(73); W2 = '#a8a191'; m.lathe(-13, -5, 0, [(5.2, 0), (4.8, 5), (4.7, 19), (4.7, 19.01), (4.1, 19)], 18 if not far else 11, W2); n = 9; [m.box(-13 + math.cos(a) * 4.4, 14, math.sin(a) * 4.4, 1.6, 1.5, 1.1, W2, yaw=-a + math.pi / 2) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    m.box(13, -5, 0, 8.5, 25, 8.5, W2); [m.box(13 + sx * 3.6, 20, sz * 3.6, 1.5, 1.6, 1.5, W2) for sx in (-1, 1) for sz in (-1, 1)]; [m.box(13 + s * 0, 20, z * 3.9, 1.6, 1.4, .8, W2) for s in (0,) for z in (-1, 1)]
    for i, h in enumerate((8.5, 7.2, 7.8, 5.4, 4.2, 5.8, 7.4)): m.box(-7.2 + i * 2.6, -5, -.4, 2.66, 5 + h, 1.4, hue(W2, STONED, .1 * (i % 3)))
    [m.box(x, y, z, .7, 1.8, .14, '#2a2622') for x, y, z in ((12, 9, -4.28), (14.4, 14, -4.28), (-13, 9, -4.78))]; return m


@thing('tm_thermes', 700)
def baths(far):      # the baths of Barèges: a long front of pale stone, seven arches, a slate roof with a lantern
    m = K(74); w, d, y = 34., 13., 8.4; W2 = '#ddd5c4'; m.box(0, -1, d / 2, w, 1 + y, d, W2); roof(m, w, d, y, 5.2, SLATE, hip=.4)
    for i in range(7):
        x = (i - 3) * 4.5; m.box(x, .3, -.02, 2.6, 3.0, .08, GLASS, gloss=.4); far or ([m.box(x + q, .3, -.08, .09, 3.9 if q == 0 else 3.4, .05, WHITE) for q in (-.65, 0, .65)], [m.box(x, q, -.08, 2.5, .09, .05, WHITE) for q in (1.3, 3.2)]); m.lathe(x, 3.3, .02, [(1.3, 0), (1.3, .07), (.02, .08)], 14 if not far else 8, GLASS, axis=(0, 0, -1)); [m.box(x + s * 2.0, 0, -.18, .7, 6.0, .4, STONEL) for s in (-1, 1)]; window(m, x, 5.6, 1.2, 1.9, far, None, z=-.02)
    m.box(0, 5.0, -.2, w, .3, .5, STONEL); m.box(0, y - .15, -.2, w + .3, .4, .6, STONEL); m.box(0, 5.05, -.1, 0, 0, 0, STONEL) if False else None; m.box(0, y, .9, 7.5, 2.8, 1.8, W2); m.tri((-4.1, y + 2.8, -.05), (4.1, y + 2.8, -.05), (0, y + 5.1, -.05), W2, (0, 0, -1)); [m.face((s * 4.3, y + 2.7, -.3), (s * 4.3, y + 2.7, 5), (0, y + 5.2, 5), (0, y + 5.2, -.3), SLATE2, (s, 1, 0)) for s in (-1, 1)]; far or m.word('THERMES', 0, y + 1.0, -.08, 1.0, '#4d525a')
    m.lathe(0, y + 5, d / 2, [(1.7, 0), (1.7, 2.6), (2.0, 2.7), (.9, 4.0), (.05, 5.4)], 8, SLATE3); return m


@thing('tm_moulin', 460)
def mill(far):      # a small watermill: rubble, slates, a wooden sluice (its wheel is a thing of its own)
    m = K(75); w, d, y = 8.6, 7., 5.4; m.box(0, -2.6, d / 2, w, 2.6 + y, d, hue(STONE, '#000000', .3) if not far else STONE); far or (rubble(m, -w / 2, w / 2, -1, y, 0, STONE), [rubble(m, 0, d, -1, y, s * w / 2, STONE, s, None, 1) for s in (-1, 1)]); ends(m, w, d, 0, y, 4.4, STONE, 0); roof(m, w, d, y, 4.4, SLATE3); [window(m, x, h, .85, 1.1, far, '#5a7488') for x, h in ((2.4, 1.0), (2.4, 3.4), (-2.4, 3.4))]; m.F(-1.0, .1, 0, 2.1, -.05, WOODD); m.box(w / 2 + 2.2, 2.6, 2.6, 5.6, .16, .9, WOODD); [m.box(w / 2 + 2.2, 2.7, 2.6 + s * .42, 5.6, .42, .08, WOOD) for s in (-1, 1)]; m.box(w / 2 + 2.2, 2.82, 2.6, 5.5, .06, .74, '#7fa6a8', gloss=.8); return m


@thing('tm_trottoir', 220, 0)
def walk(far): m = K(76); m.box(0, -.5, 0, 3.56, .60, 4.7, '#8d877a'); m.box(0, -.5, -2.32, 3.56, .625, .2, '#a39d8f'); far or [m.box(-1.75 + 1.17 * i, .10, .1, .03, .012, 4.4, '#746e63') for i in range(4)]; far or [m.box(0, .10, z, 3.5, .012, .03, '#746e63') for z in (-.8, .8)]; return m


@thing('tm_dalle', 460, 0)
def roundslab(far): m = K(95); m.lathe(0, -.5, 0, [(2.34, 0), (2.34, .59), (.01, .592)], 24 if not far else 12, '#8d877a'); return m      # (under the joints of the pavement, where the street bends)


@thing('tm_muret', 260, 0)
def drywall(far):      # 4 m of a field wall, laid dry
    m = K(77); R = m.R
    if far: m.box(0, -1.3, 0, 4.1, 2.15, .6, STONE); return m
    m.box(0, -1.3, 0, 4.06, 2.0, .5, STONED)
    for j in range(3):
        x = -2.03
        while x < 2.0: w = min(R.uniform(.45, 1.0), 2.05 - x); m.box(x + w / 2, -.12 + j * .30, 0, w - .04, .27, .60 - .03 * j + R.uniform(-.03, .05), hue(STONE, ('#7f7a6f', '#aaa497', '#8b8574')[R.randrange(3)] if hasattr(R, 'randrange') else '#7f7a6f', .6)); x += w
    x = -2.03
    while x < 2.0: w = min(R.uniform(.5, .9), 2.05 - x); m.box(x + w / 2, .78, 0, w - .05, R.uniform(.12, .2), .66, STONEL); x += w
    return m


@thing('tm_paravalanche', 2600, 0)
def avalanchewall(far):      # one of the old avalanche walls above Barèges: 22 m of laid stone along the slope, a pale top
    m = K(78); m.box(0, -7, 0, 22, 10.4, 1.8, '#a39d8f' if far else '#746e63'); m.box(0, 3.4, 0, 22.3, .4, 2.2, '#b9b3a4'); far or rubble(m, -11, 11, -4, 3.4, -.9, '#a39d8f', k=1.7); return m


@thing('tm_ratelier', 2200, 0)
def rack(far):      # steel racks that hold the snow back, 16 m
    m = K(79); C = '#8d8a82'; [m.rod((-7.2 + 3.6 * i, -.6, 0), (-7.2 + 3.6 * i, 4.4, -1.5), .16, .12, 4, C) for i in range(5)]; [m.rod((-7.2 + 3.6 * i, -.6, -3.2), (-7.2 + 3.6 * i, 2.8, -1.0), .11, .11, 4, C) for i in range(5)]; [m.box(0, .3 + .72 * j, -.32 - .22 * j, 16, .20, .12, C) for j in range(6)]; return m


@thing('tm_telesiege', 1200)
def lift(far):      # the chairlift's house: a stone foot, larch boards, a wide roof; the great wheel under its canopy
    m = K(80); w, d = 13., 8.; m.box(0, -6, d / 2, w, 7.6, d, STONE); m.box(0, 1.6, d / 2, w + .1, 3.0, d + .1, WOODL); m.saddle(-w / 2, w / 2, 0, d, 4.6, 2.6, SLATE2, over=1.2, gable=WOODL); [m.win(x, 2.2, 1.9, 1.5, -.05, far, frame=WHITE, lintel=WOODD, sill=False) for x in (-4.4, -1.6, 4.4)]; m.F(.6, 2.2, 0, 2.6, -.08, '#a8342c'); far or m.word('BAREGES', -3.0, 4.0, -.1, .5, '#a8342c', w=.6)
    m.box(12, 0, d / 2, 1.0, 5.2, 1.0, STONEL); m.box(12, 5.2, d / 2, 9, .7, 3.0, '#a8342c'); m.lathe(14.6, 4.75, d / 2, [(1.9, 0), (2.2, .12), (2.2, .3), (1.9, .42)], 18 if not far else 9, IRON); [m.rod((14.6 + s * 2.1, 4.9, d / 2 + s * 0), (14.6 + s * 2.1, 2.2, d / 2), .05, .05, 4, IRON) for s in (-1, 1)]; [m.box(14.6 + s * 2.1, 1.9, d / 2, .5, .12, 2.0, IRON) for s in (-1, 1)]; [m.box(14.6 + s * 2.35, 2.0, d / 2, .08, .7, 2.0, WOOD) for s in (-1, 1)]; return m


@thing('tm_cabane', 620)
def hut(far):      # a shepherd's hut on the summer grass: dry stone, slates weighed down with stones
    m = K(81); w, d, y = 6., 4.6, 2.3; m.box(0, -1.2, d / 2, w, 1.2 + y, d, hue(STONE, '#000000', .3) if not far else STONE); far or (rubble(m, -w / 2, w / 2, -.5, y, 0, STONE), [rubble(m, 0, d, -.5, y, s * w / 2, STONE, s, None, 1) for s in (-1, 1)]); ends(m, w, d, 0, y, 2.5, STONE, 0); roof(m, w, d, y, 2.5, SLATE3, over=.3); m.F(-.5, .5, 0, 1.95, -.05, WOODD); m.box(1.8, 1.0, -.04, .55, .55, .08, GLASS); m.box(-2.0, .35, -.6, 1.6, .12, .4, WOODL); [m.box(-2.0 + s * .6, 0, -.6, .15, .35, .35, STONED) for s in (-1, 1)]; m.box(2.2, y + 1.2, d * .62, .6, 1.7, .6, STONED); return m


@thing('tm_chapelle', 700)
def chapel(far):      # a chapel of the high valleys: laid stone, steep slates, two bells in an open gable over the door
    m = K(96); w, d, y, r = 6.6, 12., 5.0, 4.6; W2 = '#b3aa98'; D = hue(W2, '#000000', .3) if not far else W2; m.box(0, -2, d / 2, w, 2 + y, d, D); m.box(0, -2, .0, w + .5, 2 + y + .3, .9, D); far or (rubble(m, -w / 2 - .25, w / 2 + .25, -.6, y + .3, -.45, W2, k=1.2), [rubble(m, .4, d, -.6, y, s * w / 2, W2, s, None, 1, 1.2) for s in (-1, 1)])
    roof_ = [(-w / 2 - .5, y - .3, 0), (0, y + r, 0)]; [m.face((s * (w / 2 + .5), y - .35, .4), (s * (w / 2 + .5), y - .35, d + .5), (0, y + r, d + .5), (0, y + r, .4), SLATE2, (s, 1, 0)) for s in (-1, 1)]; m.tri((-w / 2, y, d), (w / 2, y, d), (0, y + r, d), W2, (0, 0, 1))
    m.box(0, y + .3, 0, w + .5, 2.2, .9, D); far or rubble(m, -w / 2 - .25, w / 2 + .25, y + .3, y + 2.5, -.45, W2, k=1.2)
    for x in (-1.9, 0, 1.9): m.box(x, y + 2.5, 0, .75 if x else .6, 2.6, .9, W2)
    m.box(0, y + 5.1, 0, 4.7, .4, 1.1, STONEL); m.tri((-2.35, y + 5.5, -.5), (2.35, y + 5.5, -.5), (0, y + 7.4, -.5), W2, (0, 0, -1)); m.tri((-2.35, y + 5.5, .5), (2.35, y + 5.5, .5), (0, y + 7.4, .5), W2, (0, 0, 1)); [m.face((s * 2.5, y + 5.45, -.6), (s * 2.5, y + 5.45, .6), (0, y + 7.55, .6), (0, y + 7.55, -.6), SLATE, (s, 1, 0)) for s in (-1, 1)]
    [(m.lathe(x, y + 2.95, 0, [(.52, 0), (.44, .12), (.34, .6), (.22, .95), (.02, 1.05)], 12 if not far else 7, '#b98a3a'), m.rod((x - .6, y + 4.1, 0), (x + .6, y + 4.1, 0), .06, .06, 5, WOODD)) for x in (-.95, .95)]
    m.rod((0, y + 7.4, 0), (0, y + 8.7, 0), .05, .05, 5, IRON); m.rod((-.35, y + 8.25, 0), (.35, y + 8.25, 0), .045, .045, 5, IRON)
    m.box(0, 0, -.5, 1.9, 2.9, .14, STONEL); m.box(0, 0, -.55, 1.45, 2.6, .14, '#6b2f2a'); m.box(0, 3.6, -.5, .9, 1.1, .1, GLASS); [[(m.box(s * w / 2, 1.8, z, .1, 1.9, .95, STONEL), m.box(s * (w / 2 + .03), 1.95, z, .1, 1.6, .65, GLASS)) for z in (3.2, 6.2, 9.2)] for s in (-1, 1)]; m.box(0, -.4, -1.4, 2.6, .55, 1.6, STONEL); return m


@thing('tm_scierie', 700)
def sawmill(far):      # an open sawmill: slates on posts, the great saw, trunks stacked before it, pale boards behind
    m = K(97); w, d, y = 15., 7., 4.2; [m.box(x, -1, z, .36, 1 + y, .36, WOOD) for x in (-7, -2.4, 2.4, 7) for z in (.4, d - .4)]; m.box(0, y, .4, w, .3, .3, WOODD); m.box(0, y, d - .4, w, .3, .3, WOODD); roof(m, w, d, y + .3, 3.2, SLATE2); [m.tri((s * w / 2, y + .3, 0), (s * w / 2, y + .3, d), (s * w / 2, y + 3.4, d / 2), WOODL, (s, 0, 0)) for s in (-1, 1)]
    m.box(4.6, -1, d - .6, 5., 1 + y, .2, WOODL); m.box(-.5, .7, 3.2, 8, .16, .9, WOODD); [m.box(x, -.4, 3.2, .2, 1.2, .8, WOODD) for x in (-4, -1.5, 1, 3.2)]; m.rod((-3.6, 1.15, 3.2), (1.0, 1.15, 3.2), .34, .30, 9 if not far else 5, '#a9753f'); m.lathe(1.5, 1.1, 3.1, [(.01, 0), (1.05, .0), (1.05, .06), (.01, .06)], 26 if not far else 10, '#c4c8cc', axis=(0, 0, 1))
    n = 9 if not far else 5
    for x0, rows in ((-11.8, 4), (11.6, 3)):      # trunks, their pale ends to the road
        m.box(x0 + (.0), -2, 2.8, rows + 1.6, 2.02, 6.4, STONED)      # (on a stone footing)
        for j in range(rows):
            for i in range(rows + 1 - j): X = x0 - (rows - j) * .5 + i * 1.0; Y = .45 + j * .84; m.rod((X, Y, -.6), (X, Y, 6.2), .48, .44, n, '#6e4c31'); m.lathe(X, Y, -.62, [(.01, -.01), (.43, 0)], n, '#dcb77c', axis=(0, 0, 1)); m.lathe(X, Y, -.66, [(.01, 0), (.2, 0)], n, '#b98a50', axis=(0, 0, 1))
    [m.box(4.4 + .1 * (j % 2), .1 + .3 * j, 1.6, 4.2, .22, 1.7, ('#dcb77c', '#cfa565')[j % 2]) for j in range(6)]; m.lathe(-1.2, 0, 1.0, [(1.5, 0), (.9, .5), (.05, .9)], 9, '#e0c48e'); person(m, -4.6, 1.9, .4, far, '#a8443a', '#3f5472', '#d9c48e', arms=((-.3, 1.1, -.4), (.3, 1.1, -.4))); return m


@thing('tm_pont', 1100, 0)
def oldbridge(far):      # an old hump-backed bridge over the Bastan, one tall round arch: along x, its zero at the water
    m = K(98); W2 = '#aaa292'; L, w, R0, rise = 36., 4.2, 8.6, 7.6; n = 20 if not far else 10; D = hue(W2, '#000000', .24) if not far else W2; deck = lambda x: 2.6 + 6.6 * math.cos(min(1, abs(x) / (L / 2)) * math.pi / 2) ** 1.15; prof = lambda x: rise * math.sqrt(max(0, 1 - (x / R0) ** 2)); A = np.linspace(0, math.pi, n + 1); X = sorted({*[round(-R0 * math.cos(a), 3) for a in A], *np.linspace(-L / 2, -R0, 7).round(3), *np.linspace(R0, L / 2, 7).round(3)})
    for x0, x1 in zip(X, X[1:]):
        lo = lambda x: prof(x) if abs((x0 + x1) / 2) < R0 else -6
        for s in (-1, 1):
            z = s * w / 2; m.face((x0, lo(x0), z), (x1, lo(x1), z), (x1, deck(x1), z), (x0, deck(x0), z), D, (0, 0, s)); far or rubble(m, x0, x1, max(lo(x0), lo(x1)) + (.75 if abs(x0 + x1) < 2 * R0 else 0), min(deck(x0), deck(x1)) + .1, z, W2, s, k=1.35)
            for a, b, za, zb, c in ((0, .95, w / 2 - .32, w / 2 + .04, W2), (.95, 1.12, w / 2 - .4, w / 2 + .12, STONEL)): m.face((x0, deck(x0) + a, s * zb), (x1, deck(x1) + a, s * zb), (x1, deck(x1) + b, s * zb), (x0, deck(x0) + b, s * zb), c, (0, 0, s)); m.face((x0, deck(x0) + a, s * za), (x1, deck(x1) + a, s * za), (x1, deck(x1) + b, s * za), (x0, deck(x0) + b, s * za), c, (0, 0, -s)); m.face((x0, deck(x0) + b, s * za), (x1, deck(x1) + b, s * za), (x1, deck(x1) + b, s * zb), (x0, deck(x0) + b, s * zb), c, (0, 1, 0))
        m.face((x0, deck(x0), -w / 2), (x1, deck(x1), -w / 2), (x1, deck(x1), w / 2), (x0, deck(x0), w / 2), '#8a8371', (0, 1, 0)); abs(x0 + x1) < 2 * R0 and m.face((x0, prof(x0), -w / 2), (x1, prof(x1), -w / 2), (x1, prof(x1), w / 2), (x0, prof(x0), w / 2), hue(W2, '#000000', .22), (-(x0 + x1), -prof((x0 + x1) / 2) - .1, 0))
    for s in (-1, 1):      # the ring of cut stones
        z = s * (w / 2 + .1)
        for a, b in zip(A, A[1:]): g = .014 if not far else 0; q = lambda t, k: (-(R0 + k) * math.cos(t), (rise + k) * math.sin(t), z); m.face(q(a + g, 0), q(b - g, 0), q(b - g, .8), q(a + g, .8), '#c0b8a6', (0, 0, s))
    [m.face((s * L / 2, -6, -w / 2), (s * L / 2, -6, w / 2), (s * L / 2, deck(L / 2) + .95, w / 2), (s * L / 2, deck(L / 2) + .95, -w / 2), W2, (s, 0, 0)) for s in (-1, 1)]; return m


@thing('tm_forge', 260)
def forge(far):      # an open forge: under a slate lean-to the glowing hearth, the anvil with a broken fork on it, a smith, and the bicycle waiting without its front wheel
    m = K(82); m.box(0, -.8, 4.2, 7.6, 4.6, .6, STONE); [m.box(s * 3.6, -.8, 2.2, .5, 4.2, 4.4, STONE) for s in (-1, 1)]; far or (rubble(m, -3.35, 3.35, 0, 4.0, 3.9, STONE), [(rubble(m, .02, 4.35, 0, 3.0, s * 3.85, STONE, s, None, 1), rubble(m, 0, 3.9, 0, 3.0, s * 3.35, STONE, -s, None, 1), rubble(m, s * 3.6 - .25, s * 3.6 + .25, 0, 2.9, 0, STONE)) for s in (-1, 1)]); m.face((-4.2, 2.9, -.6), (4.2, 2.9, -.6), (4.2, 4.6, 4.9), (-4.2, 4.6, 4.9), SLATE, (0, 1, -1)); m.face((-4.2, 2.75, -.6), (4.2, 2.75, -.6), (4.2, 4.45, 4.9), (-4.2, 4.45, 4.9), WOODD, (0, -1, 0)); m.box(0, 2.6, -.4, 8.0, .28, .28, WOODD)
    m.box(1.7, 0, 2.6, 2.2, 1.05, 1.5, STONED); m.box(1.7, 1.05, 2.4, 1.6, .16, 1.1, '#ff7a2a', glow=1.0); [m.lathe(1.7 + x, 1.15, 2.4 + z, [(.16, 0), (.12, .22), (.01, .55)], 6, c, glow=1.0) for x, z, c in ((-.35, 0, '#ff9a2e'), (.1, .15, '#ffc04a'), (.42, -.1, '#ff8a2a'))]; m.box(1.7, 2.2, 3.0, 2.0, 2.6, 1.2, STONED)
    m.lathe(.2, 0, -1.5, [(.46, 0), (.46, .62), (.02, .63)], 9, WOODD); m.box(.2, .62, -1.5, .42, .20, .30, IRON); m.box(.2, .82, -1.5, 1.05, .17, .32, IRON)
    fork = lambda x, y, z, k, lie: [m.rod(*[(x + (b if lie else a) * k, y + (0 if lie else b * k), z + (a * k if lie else 0)) for a, b in (p, q)], r * k, r * k, 7, c) for p, q, r, c in (((0, .52), (0, .95), .035, '#d8d4c8'), ((-.13, .50), (.13, .50), .05, '#c9332b'), ((-.12, 0), (-.12, .50), .032, '#c9332b'), ((.12, 0), (.12, .50), .032, '#c9332b'))]
    fork(-.25, 1.05, -1.5, .9, True)      # (the broken one, on the anvil)
    m.rod((-3.6, 0, -1.0), (-3.6, 4.3, -1.0), .09, .07, 6, WOODD); m.rod((-3.6, 4.15, -1.0), (-2.2, 4.15, -1.0), .05, .05, 5, IRON); fork(-2.55, 2.1, -1.0, 2.0, False)      # (its sign: a red fork, two metres tall)
    person(m, .2, -.75, 0, far, '#d9d2c2', '#3c3f45', '#6b4a2f', arms=((-.35, 1.10, -.55), (.42, 1.85, -.2)))
    m.rod((.42, 1.8, -.95), (.42, 2.25, -1.05), .025, .025, 5, WOODL); m.box(.42, 2.2, -1.05, .16, .14, .34, IRON)
    Y = '#e2b21c'; r = .46; dz = -1.5; dx = -.9; q = lambda x, y, z: (x + dx, y, z + dz); m.ring(-2.6 + dx, .52, -.2 + dz, r, .035, 18 if not far else 9, IRON, (0, 0, 1), 4); [m.rod(q(*a), q(*b), .035, .035, 5, Y) for a, b in (((-2.6, .52, -.2), (-2.15, .5, -.2)), ((-2.15, .5, -.2), (-2.3, 1.18, -.2)), ((-2.6, .52, -.2), (-2.28, 1.08, -.2)), ((-2.28, 1.08, -.2), (-1.55, 1.14, -.2)), ((-2.15, .5, -.2), (-1.55, 1.0, -.2)))]; m.box(-2.32 + dx, 1.2, -.2 + dz, .3, .07, .14, IRON); m.rod(q(-1.55, 1.0, -.2), q(-1.52, 1.3, -.2), .03, .03, 4, IRON); m.box(-1.5 + dx, 0, -.2 + dz, .35, 1.0, .3, WOODL); m.box(-1.4 + dx, 1.3, -.2 + dz, .32, .05, .42, IRON); return m


def marmot(watch):
    def f(far):      # a marmot: upright on the watch, or down at the grass
        m = K(94 + watch); n = 12 if not far else 6; F, B, L, D = '#7d6446', '#a88a5c', '#c2a878', '#3a2c22'
        if watch:
            m.lathe(0, 0, 0, [(.01, 0), (.13, .02), (.165, .12), (.15, .28), (.115, .42), (.085, .50), (.02, .53)], n, F); m.ball(0, .24, -.055, .125, L, n, sy=1.45); hy, hz = .58, -.035; [m.ball(s * .075, .03, -.13, .045, D, 6, sy=.6) for s in (-1, 1)]; [(m.rod((s * .10, .40, -.05), (s * .055, .30, -.17), .028, .02, 6, F), m.ball(s * .05, .295, -.175, .024, D, 5)) for s in (-1, 1)]; m.rod((0, .05, .13), (.05, .03, .36), .05, .03, 6, D)
        else:
            m.lathe(0, .17, -.24, [(.02, 0), (.10, .05), (.15, .18), (.165, .32), (.12, .46), (.02, .52)], n, F, axis=(0, 0, 1)); m.ball(0, .21, .02, .135, B, n, sy=.9); hy, hz = .20, -.33; [m.rod((x, .10, z), (x, 0, z - .02), .035, .03, 5, D) for x in (-.09, .09) for z in (-.14, .16)]; m.rod((0, .16, .27), (.03, .08, .47), .05, .03, 6, D)
        m.ball(0, hy, hz, .088, F, n, sy=.95); m.ball(0, hy - .022, hz - .072, .05, L, max(6, n - 3), sy=.8); m.ball(0, hy - .008, hz - .118, .017, D, 5)
        if not far: [(m.ball(s * .052, hy + .028, hz - .066, .013, '#14100d', 5), m.ball(s * .072, hy + .068, hz + .012, .022, B, 5)) for s in (-1, 1)]; [m.box(s * .009, hy - .058, hz - .112, .014, .024, .008, '#e8dfc4') for s in (-1, 1)]
        return m
    return f


thing('tm_marmotte', 120, 0)(marmot(True)); thing('tm_marmotte1', 120, 0)(marmot(False))


@thing('tm_buvette', 300)
def stall(far):      # cheese, ham and cider under blue and white canvas
    m = K(83); W = 4.2; m.box(0, 0, 0, W, .95, .9, WOODL); [m.box(s * W / 2, 0, z, .10, 2.7, .10, WOODD) for s in (-1, 1) for z in (-.6, 1.9)]
    for i in range(10): x0, x1 = -W / 2 - .3 + i * .48, -W / 2 + .18 + i * .48; c = WHITE if i % 2 else '#2f5f94'; m.quad((x1, 2.45, -1.3), (x0, 2.45, -1.3), (x0, 3.1, 2.1), (x1, 3.1, 2.1), c, both=True); m.quad((x0, 2.45, -1.3), (x1, 2.45, -1.3), (x1, 2.12, -1.32), (x0, 2.12, -1.32), c, both=True)
    [m.lathe(-1.8 + .46 * i, .95 + .19 * j, -.1, [(.21, 0), (.23, .03), (.23, .15), (.21, .18), (.01, .18)], 11 if not far else 6, ('#3a3530', '#d9a94a', '#e9d9a8')[(i + j) % 3]) for i in range(5) for j in range(2 if i % 2 else 3)]; [m.lathe(.7 + .2 * (i % 6), .95, -.25 + .24 * (i // 6), [(.05, 0), (.05, .24), (.02, .34), (.02, .42), (.005, .42)], 6, ('#3f5a34', '#6a4a24')[i % 2], gloss=.6) for i in range(12 if not far else 6)]; person(m, .5, 1.1, .1, far, '#2f5f94', '#3a4048', '#b8322a', arms=((-.4, 1.1, -.35), (.35, 1.2, -.3))); return m


@thing('tm_parapet', 420, 0)
def parapet(far): m = K(84); m.box(0, -.7, 0, 4.06, 1.45, .46, STONE); m.box(0, .75, 0, 4.08, .16, .62, STONEL); return m


def flag(seed, cols, hor=False):
    def f(far):      # a fan's great flag on a pole, 3.4 m long, in the wind
        m = K(seed); m.rod((0, -.4, 0), (0, 6.4, 0), .05, .035, 5, WHITE); n = 8 if not far else 4; W, H, y = 3.4, 2.1, 4.2; g = lambda u: (u * W + .05, .34 * math.sin(u * 5.2) * u)
        for i in range(n):
            a, b = g(i / n), g((i + 1) / n)
            for j, c in enumerate(cols if hor else (cols[min(2, int((i + .5) / n * 3))],)):
                k = len(cols) if hor else 1; y0, y1 = y + H * (1 - (j + 1) / k), y + H * (1 - j / k); m.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), c, both=True)
        return m
    return f
thing('tm_drapeau0', 460, 0)(flag(85, ('#22408c', '#f4f5f0', '#c8283a'))); thing('tm_drapeau1', 460, 0)(flag(86, ('#2f7a4a', '#f2cf1c'), True)); thing('tm_drapeau2', 460, 0)(flag(87, ('#f2cf1c', '#f2cf1c', '#f2cf1c')))


@thing('tm_tente', 420)
def tent(far):      # a fan's ridge tent
    def one(m, c, x=0, r=0):
        for s in (-1, 1): m.face((x + s * 1.2, 0, -1.4), (x + s * 1.2, 0, 1.4), (x, 1.5, 1.2), (x, 1.5, -1.2), hue(c, WHITE, .12 if s > 0 else 0), (s, .7, 0))
        [m.tri((x - 1.2, 0, z), (x + 1.2, 0, z), (x, 1.5, z * .86), hue(c, '#000000', .15), (0, 0, z)) for z in (-1.4, 1.4)]; m.tri((x - .35, .02, -1.43), (x + .35, .02, -1.43), (x, 1.0, -1.32), '#2a2622', (0, 0, -1))
    m = K(88); m.marks = False; one(m, '#d9762a'); one(m, '#2f6fa8', 3.4); m.box(1.7, 0, -2.2, .7, .4, .45, '#3f6a9a'); m.box(1.7, .4, -2.2, .74, .08, .5, WHITE); return m


@thing('tm_borne', 260)
def stone(far):      # the stone of the pass, larger than life: a rounded milestone with a yellow head
    m = K(89); m.box(0, -.4, 0, 2.3, .7, 1.3, STONED); m.box(0, .3, 0, 1.7, 2.0, .8, WHITE); m.lathe(0, 2.3, -.4, [(.85, 0), (.85, .8), (.01, .8)], 18 if not far else 10, '#eec21c', axis=(0, 0, 1)); m.lathe(0, 2.3, -.4, [(.84, 0), (.01, -.01)], 18 if not far else 10, '#eec21c', axis=(0, 0, 1)); far or (m.word('COL', 0, 1.62, -.44, .30, IRON), m.word('2115 M'.replace('5', 'S').replace('M', 'M'), 0, 1.0, -.44, .32, IRON) if False else m.word('TOURMALET', 0, 1.1, -.44, .20, IRON)); return m


for n in ('sv_tisch', 'sv_wasserrad', 'sv_fernrohr', 'sv_kuebel', 'sv_trog', 'sv_wimpel', 'sv_brunnen', 'sv_geier', 'sv_bachfels0', 'sv_bachfels1', 'sv_bachfels2'): KIT[n], REACH[n], FOOT[n] = SV.KIT[n], SV.REACH[n], SV.FOOT[n]
for n in ('tf_arc', 'tf_stalp', 'tf_banca', 'tf_busteni'): KIT[n], REACH[n], FOOT[n] = TF.KIT[n], TF.REACH[n], TF.FOOT[n]


def boulder(m, size, seed, level, at=(0, 0, 0)):      # a fallen block, its edges worn round: planes that run into each other softly, thin beds, lichen above, earth below
    g = (1 + 5 ** .5) / 2; V = [np.array(q, float) for q in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(level):
        mid, G = {}, []
        def half(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: mid[k] = len(V); V.append((V[a] + V[b]) / 2)
            return mid[k]
        for a, b, c in F: p, q, r = half(a, b), half(b, c), half(c, a); G += [(a, p, r), (b, q, p), (c, r, q), (p, q, r)]
        F = G
    R = np.random.default_rng(seed); D = np.array(V); D /= np.linalg.norm(D, axis=1)[:, None]; n = R.normal(size=(13, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; n = np.r_[n, np.eye(3), -np.eye(3)]; d = np.r_[R.uniform(.74, .98, 13), np.full(6, .92)]
    k = np.maximum(D @ n.T, 1e-3) / d; r = 1 / (k ** 44).sum(1) ** (1 / 44); wob = sum(np.sin(D @ R.normal(size=3) * f + R.uniform(0, 6)) / f for f in (5, 8, 13)); P = D * (r * (1 + .10 * wob))[:, None]; bed = np.sin((P[:, 1] + .25 * P[:, 0]) * 17); P[:, [0, 2]] *= (1 + .018 * bed)[:, None]; P = P * np.array(size) + [0, size[1] * .3, 0]
    F = np.array(F); f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s = np.sign((f * P[F].mean(1)).sum()) or 1; N = np.zeros_like(P); [np.add.at(N, F[:, j], f * s) for j in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    base = np.array(SV.rgb('#8d8a80')); c = base * (.90 + .07 * bed + .10 * wob)[:, None]; up = np.clip((N[:, 1] - .35) / .65, 0, 1); c += (np.array(SV.rgb('#94935f')) - c) * (up * np.clip(.35 + .5 * wob, 0, .6))[:, None]; c *= (.62 + .38 * np.clip((P[:, 1] + .1) / (.5 * size[1]), 0, 1))[:, None]
    i = len(m.C); m.add(list(P + np.array(at)), list(N), base, [int(v) for t in (F if s > 0 else F[:, ::-1]) for v in t])
    for j, q in enumerate(c): m.C[i + j] = q


for i, sz in enumerate(((1.15, .85, .95), (1.75, 1.2, 1.35), (2.6, 1.8, 2.0))):
    def rock(far, i=i, sz=sz):
        m = K(20 + i); m.marks = False; boulder(m, sz, 330 + i, 1 if far else 3); far or [boulder(m, np.array(sz) * k, 350 + i * 5 + j, 2, at=(math.cos(a) * sz[0] * 1.2, 0, math.sin(a) * sz[2] * 1.2)) for j, (a, k) in enumerate(((.6, .30), (2.7, .24), (4.4, .36)))]; return m
    thing(f'tm_roche{i}', 260)(rock)


@thing('tm_passerelle', 260, 0)
def footbridge(far):      # Stelvio's plank bridge in old grey wood
    m = SV.KIT['sv_steg'](far); m.C = [np.array(c) * (.62, .72, .86) for c in m.C]; return m


def observatory():
    """the observatory on the Pic, about three times life size: a long terrace, white domes, the tall mast like a rocket; it looks south (−z here is south)"""
    from linncove.kit import M, pack
    out = []
    for far in (0, 1, 2):
        m = M(5); W2, G = '#f3f1ea', '#c9c4b8'; s = 20 - 6 * far
        m.box(0, -14, 0, 236, 22, 30, G); m.box(0, 8, 0, 238, 1.6, 32, W2)
        for x, w, h, z in ((-92, 40, 17, 0), (-48, 34, 12, 2), (-6, 44, 20, 0), (44, 40, 13, 3), (90, 34, 16, 0)):
            m.box(x, 8, z, w, h, 20, W2); m.box(x, 8 + h, z, w + 2, 1.4, 22, G)
            for f in range(int(h // 6)): m.box(x, 10.5 + 6 * f, z - 10.1, w - 5, 2.8, .4, '#3d4a55')
        for x, r, y, z in ((-104, 13, 25, 0), (-70, 9, 9, -3), (-22, 10, 28, 0), (26, 15, 14, 0), (66, 9, 21, 2), (104, 12, 24, 0)):
            m.lathe(x, y - 4, z, [(float(r), 0.), (float(r), 6.)], s, W2); m.lathe(x, y + 2, z, [(r * 1.04, 0), (r * 1.04, 1)] + [(r * math.cos(a), 1 + r * math.sin(a)) for a in np.linspace(0, 1.5, 8 - 2 * far)], s, '#fbfaf6'); far < 2 and m.box(x, y + 3, z - r * .97, r * .34, r * .8, 1.2, '#59636b')
        m.box(2, 20, 3, 14, 22, 14, W2); m.lathe(2, 42, 3, [(5.5, 0.), (5.5, 34.), (3.6, 36.), (3.6, 70.), (2.0, 72.), (1.6, 104.), (.4, 122.)], 10 - 2 * far, W2); [m.lathe(2, 42 + y, 3, [(5.8 if y < 34 else 4.0, 0.), (5.8 if y < 34 else 4.0, 5.)], 10 - 2 * far, '#d23a2c') for y in (12, 40, 58)]
        out.append(m)
    return out, pack


def pic():
    from linncove.kit import SCALE
    from tourmalet import peak, way, plan
    from scipy.ndimage import map_coordinates
    import base64, gzip
    b = lambda a: base64.b64encode(a.tobytes()).decode(); G = way.land(); H = G.H; A = G.coarse; px, py = plan.PIC; assert 'tools/tourmalet/ground.py' in H['provenance'].get('edits', []), 'shape the ground first'
    land = lambda x, y: map_coordinates(A, [(H['north'] - (way.LA0 + (y + py) / way.K)) / (H['north'] - H['south']) * (H['fine']['ny'] - 1) / H['coarse']['step'], (way.LO0 + (x + px) / way.KX - H['west']) / (H['east'] - H['west']) * (H['fine']['nx'] - 1) / H['coarse']['step']], order=1, mode='nearest')
    eyes = np.array([((r[1] - way.LO0) * way.KX - px, (r[0] - way.LA0) * way.K - py, r[2] + 25) for r in (way.row(m) for m in [*range(7000, 14000, 700), *range(14000, 18740, 200)])]); V, N, C = peak.model(land, eyes); assert np.abs(V).max() * SCALE < 32767, np.abs(V).max() * SCALE
    A = {'tm_pic_wornrock': {'position': b(np.round(V * SCALE).astype('<i2')), 'normal': b(np.round(N * 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}}; ms, pack = observatory()
    for m, tail in zip(ms, ('', '-lod1', '-lod2')): m.V = [np.array(v) / 4 for v in m.V]; A['tm_observatoire' + tail] = pack(m)
    out = os.path.join(ROOT, 'models/tourmalet/summit.json'); os.makedirs(os.path.dirname(out), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'The Pic du Midi and its observatory — tools/tourmalet/kit.py pic', 'assets': A}, open(out, 'w'), ensure_ascii=False, separators=(',', ':')); print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


def main():
    if 'pic' in sys.argv: return pic()
    from pack_kit import pack
    from pittsburgh_kit import two
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/tourmalet/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Col du Tourmalet: tools/tourmalet/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
