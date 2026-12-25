#!/usr/bin/env python3
"""[meteora treatment, 25 Dec 2026] What stands beside the road round Meteora, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): Thessalian houses of stone with timber bays,
the square with its fountain, plane tree, kiosk, clock tower, market stalls and café tables, a bakery with its lamp on, stone walls, a goat fold, a threshing floor, vine and cotton rows, hermits' caves with ladders, climbers, a monk at the wooden beam.
Lettering is a plain word or invented; no real firm's.      python3 tools/meteora/street_kit.py [-v]      → models/meteora/street.json      front −z; y up; metres; a house's front wall stands on its own origin and it runs back from there"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M as Base, two, rgb
from paris.street_kit import write, face, tint
from hunza.small import person as figure
from meteora import monastery as mo
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}; N = lambda far, a, b: b if far else a
STONE, STONE2, PLASTER, CREAM, OCHRE, WOOD, WOOD2, TILE, IRON, PANE, LEAF = '#b3a084', '#9a886e', '#ddcfb4', '#eadfc8', '#d8b277', '#6a4329', '#7f5535', '#ad5432', '#2c2b2a', '#2f373c', '#4d5a2c'


def M(far, seed=1): m = Base(seed); m.l = 1 if far else 0; m.lit = []; return m
def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f
def person(m, far, *a, **k): m.l = 2 if far else 1; figure(m, *a, **k); m.l = 1 if far else 0
def glowing(m):
    for q in m.lit: q = [np.array(v, float) for v in q]; n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n) + 1e-9; m.quad(*[v + n * .03 for v in q], (255, 190, 104), glow=.42)
    return m


# ------------------------------------------------------------------------------------------------ houses
def shutter(m, x, y, w, h, col, z=-.07): [m.box(x + q * (w / 2 + w * .27), y, z, w * .5, h, .05, col) for q in (-1, 1)]
def window(m, x, y, w, h, col, far, lit=False, z=0.):
    face(m, x - w / 2 - .12, x + w / 2 + .12, y - .12, y + h + .12, z - .03, STONE2); face(m, x - w / 2, x + w / 2, y, y + h, z - .05, (255, 196, 112) if lit else PANE, glow=.42 if lit else 0, gloss=.4)
    if not far: m.box(x, y, z - .06, .05, h, .04, CREAM); m.box(x, y + h * .5, z - .06, w, .05, .04, CREAM); m.box(x, y - .2, z - .1, w + .4, .1, .24, STONE2); shutter(m, x, y, w, h, col, z - .07)


def spiti(m, far, w, d, h1, h2, seed, col, shut, bay=0, door=0, shop=None, lit=()):
    """a stone ground floor, plaster above; bay: a timber room hung out over the lane; shop: a word over an open front"""
    R = np.random.default_rng(seed); T = mo.At(0, d / 2); mo.box(m, T, w, d, -2.5, h1, STONE); mo.box(m, T, w + .02, d + .02, h1, h1 + h2, col); mo.hip(m, T, w, d, h1 + h2, w * .17, TILE, .55)
    if not far:      # the stones of the ground floor, a few, each its own tone; corner stones
        for i in range(26): a, y = R.uniform(-w / 2 + .3, w / 2 - .9), R.uniform(.1, h1 - .4); face(m, a, a + R.uniform(.35, .8), y, y + R.uniform(.18, .32), -.012, tint(STONE, R.uniform(.82, 1.12)))
        for i in range(int((h1 + h2) / .5)): q = .55 if i % 2 else .36; [face(m, s * w / 2 - (q if s > 0 else 0), s * w / 2 + (0 if s > 0 else q), i * .5, i * .5 + .47, -.022, tint(STONE2, 1.08)) for s in (-1, 1)]
    m.box(((min(door, max(2, round(w / 2.7)) - 1) + .5) / max(2, round(w / 2.7)) - .5) * w, -.6, -.45, 1.9, .78, .9, STONE2)      # (a doorstep)
    for sd in (-1, 1):      # (its end walls: the same stones, the same beam and corner stones)
        m.box(sd * w / 2, h1 - .1, d / 2, .1, .22, d, WOOD); m.box(sd * w / 2, h1 + h2 - .25, d / 2, .1, .2, d, WOOD)
        if not far: [m.box(sd * w / 2, y, z, .05, hh, ll, tint(STONE, k)) for y, z, hh, ll, k in zip(R.uniform(.1, h1 - .5, 30), R.uniform(.7, d - .7, 30), R.uniform(.18, .32, 30), R.uniform(.35, .85, 30), R.uniform(.80, 1.12, 30))]; [m.box(sd * w / 2, i * .5, q, .07, .47, .6 if i % 2 else .4, tint(STONE2, 1.08)) for i in range(int((h1 + h2) / .5)) for q in (.2, d - .2)]
    face(m, -w / 2, w / 2, h1 - .1, h1 + .12, -.04, WOOD); n = max(2, round(w / 2.7)); XS = [(i + .5) / n * w - w / 2 for i in range(n)]
    if shop:
        face(m, -w * .36, w * .36, .25, h1 - .55, -.03, (255, 188, 104), glow=.40); [m.box(x, .25, -.06, .12, h1 - .8, .1, WOOD) for x in (-w * .36, -w * .12, w * .12, w * .36)]; m.box(0, .02, -.1, w * .74, .26, .16, WOOD); m.box(0, h1 - .55, -.10, w * .78, .46, .10, '#2f4a3c'); write(m, shop, 0, h1 - .42, -.17, .26, '#f0e2c0', most=w * .7)
        if not far:
            for r in range(3): [m.box(x, .75 + r * .55, -.05, .3, .2, .06, ('#b8743a', '#d9a55a', '#8a4a2c', '#e8cf9a')[(i + r) % 4]) for i, x in enumerate(np.arange(-w * .32, w * .33, .42))]
    else:
        for i, x in enumerate(XS):
            if i == door: face(m, x - .75, x + .75, 0, 2.6, -.03, STONE2); face(m, x - .55, x + .55, 0, 2.35, -.06, shut); not far and [m.box(x + q * .27, .2 + v, -.07, .4, .85, .03, tint(shut, .8)) for q in (-1, 1) for v in (0, 1.05)]
            else: window(m, x, 1.1, .85, 1.15, shut, far, i in lit)
    if bay:
        b = min(w * .62, 5.4); mo.box(m, mo.At(0, -.55), b, 1.1, h1 + .1, h1 + h2 - .15, tint(col, 1.04)); mo.hip(m, mo.At(0, -.5), b, 1.2, h1 + h2 - .15, .55, TILE, .3); k = 4 if b > 4.4 else 3
        for i in range(k): x = (i + .5) / k * b - b / 2; window(m, x, h1 + .95, .72, 1.45, shut, True, (i + seed) % 3 == 0, -1.1)
        m.box(0, h1 - .06, -.55, b + .1, .18, 1.2, WOOD)
        if not far: [m.rod((x, h1 - 1.15, -.02), (x, h1 - .04, -1.0), .08, .08, 5, WOOD2) for x in np.linspace(-b / 2 + .2, b / 2 - .2, 4)]; [m.box(x, h1 + .1, -1.13, .1, h2 - .3, .06, WOOD) for x in np.linspace(-b / 2, b / 2, k + 1)]
    else: [window(m, x, h1 + .75, .85, 1.35, shut, far, (i + seed) % 4 == 1) for i, x in enumerate(XS)]
    for sd, x in (('l', -w / 2), ('r', w / 2)): mo.windows(m, T, w, h1 + h2, 0, d, sd, 2, 2, seed + ord(sd))      # (no blind end wall)
    mo.windows(m, T, w, h1 + h2, 0, d, 'b', 2, 2, seed + 9); m.box(w * .28, h1 + h2 + w * .05, d * .55, .7, 1.7, .7, STONE2)
    if not far: [m.lathe(x, 0, -.38, [(.16, 0), (.22, .34)], 8, '#a85a36') or m.ball(x, .55, -.38, .28, ('#b0382c', LEAF, '#c8772f')[i % 3], 7) for i, x in enumerate((-w * .44, w * .45))]; m.box(w * .47, h1 + .4, -.35, .05, .05, .7, IRON); m.box(w * .47, h1 - .1, -.66, .26, .42, .26, (255, 206, 128), glow=.95)


for _i, _q in enumerate((dict(w=9.2, d=9, h1=3.2, h2=3.1, col=PLASTER, shut='#5a3a26', bay=1, door=1), dict(w=8.2, d=8.5, h1=3.1, h2=2.9, col=CREAM, shut='#3d5a68', door=2, lit=(0,)), dict(w=10.4, d=9.5, h1=3.4, h2=3.2, col=OCHRE, shut='#6b2f22', bay=1, door=0), dict(w=7.4, d=8, h1=3.0, h2=2.8, col='#e2d2b8', shut='#4a5a3a', door=0, lit=(1,)), dict(w=9.6, d=9, h1=3.2, h2=5.6, col=CREAM, shut='#5a3a26', bay=1, door=2), dict(w=8.8, d=9, h1=3.3, h2=3.0, col='#d9c3a2', shut='#3f5f58', shop='ΚΑΦΕΝΕΙΟ'), dict(w=8.4, d=9, h1=3.3, h2=3.0, col=CREAM, shut='#6b3a26', shop='ΦΟΥΡΝΟΣ'), dict(w=8.6, d=9, h1=3.2, h2=3.1, col=PLASTER, shut='#3d5a68', bay=1, shop='ΜΑΝΑΒΙΚΟ'))):
    def _f(far, q=_q, i=_i): m = M(far, i + 3); spiti(m, far, seed=i * 7 + 2, **q); return glowing(m)
    thing(f'spiti{_i}', 260, .8)(_f)
WIDE = [q['w'] for q in (dict(w=9.2), dict(w=8.2), dict(w=10.4), dict(w=7.4), dict(w=9.6), dict(w=8.8), dict(w=8.4), dict(w=8.6))]


# ------------------------------------------------------------------------------------------------ the square
@thing('syntrivani', 200, 2.8)
def fountain(far):
    m = M(far); s = N(far, 16, 8); m.lathe(0, 0, 0, [(3.7, -.4), (3.7, .18), (3.2, .18), (3.2, .85), (2.85, .92), (2.85, .55)], s, STONE); m.lathe(0, .62, 0, [(2.86, 0), (.01, .02)], s, '#4f7f86', gloss=.9); m.lathe(0, .3, 0, [(.5, 0), (.34, .9), (.34, 1.5), (1.5, 1.95), (1.55, 2.1), (1.2, 2.0), (.24, 1.95), (.2, 2.9), (.7, 3.15), (.72, 3.25), (.08, 3.3), (.06, 3.7)], s, CREAM); m.lathe(0, 2.34, 0, [(1.35, 0), (.01, .02)], s, '#7fa8ac', gloss=.9)
    if not far:
        for i in range(12): a = i / 12 * math.tau; m.rod((math.sin(a) * 1.5, 2.36, math.cos(a) * 1.5), (math.sin(a) * 2.0, 1.55, math.cos(a) * 2.0), .025, .04, 4, '#dfeaec'); m.rod((math.sin(a) * 2.0, 1.55, math.cos(a) * 2.0), (math.sin(a) * 2.15, .66, math.cos(a) * 2.15), .04, .05, 4, '#dfeaec')
    return m


@thing('gata', 90, .3)
def cat(far):      # a ginger cat sitting up, its tail round its feet; a good deal larger than life so that it can be found
    m = M(far); s = N(far, 9, 6); c = '#c8752e'; m.lathe(0, 0, .05, [(.24, 0), (.27, .12), (.20, .42), (.13, .58), (.05, .64)], s, c); m.ball(0, .74, -.06, .17, c, s); [m.lathe(q * .10, .84, -.05, [(.055, 0), (.004, .15)], 5, c) for q in (-1, 1)]; m.box(0, .10, -.17, .16, .34, .06, '#f0e0c8'); m.ball(0, .70, -.20, .06, '#f0e0c8', 6); m.rod((.16, .05, .2), (.26, .06, -.12), .05, .045, 5, c); m.rod((.26, .06, -.12), (.04, .06, -.24), .045, .03, 5, '#f0e0c8'); return m


@thing('roloi', 420, 1.6)
def clock(far):      # the town's clock tower: courses of stone, a white face, an open belfry
    m = M(far); T = mo.At(0, 0); mo.box(m, T, 4.4, 4.4, -1, 1.0, STONE2); mo.box(m, T, 3.8, 3.8, 1.0, 11.6, STONE)
    if not far: [mo.box(m, T, 3.86, 3.86, y, y + .5, tint(STONE, k)) for y, k in ((2.4, 1.1), (4.8, .92), (7.2, 1.08), (9.6, .94))]
    for y in (1.0, 8.2, 11.6): mo.box(m, T, 4.3, 4.3, y, y + .28, CREAM)
    for a in (0, 90, 180, 270): D = mo.At(math.sin(math.radians(a)) * 1.92, -math.cos(math.radians(a)) * 1.92, a); mo.face(m, D, -1.15, 1.15, 8.9, 11.2, -.05, CREAM); mo.face(m, D, -.06, .06, 10.0, 10.95, -.10, IRON); mo.face(m, D, -.7, .05, 9.97, 10.08, -.10, IRON); mo.face(m, D, -.45, .45, 3.0, 5.4, -.05, '#4a3626') if a == 0 else None
    for x in (-1.45, 1.45): [m.box(x, 11.88, z, .75, 3.0, .75, STONE) for z in (-1.45, 1.45)]
    mo.box(m, T, 4.1, 4.1, 14.88, 15.3, CREAM); mo.hip(m, T, 4.1, 4.1, 15.3, 2.5, TILE, .3); m.lathe(0, 13.0, 0, [(.62, 0), (.5, .35), (.36, .95), (.1, 1.2)], N(far, 10, 6), '#8a6a34'); m.box(0, 17.8, 0, .1, 1.1, .1, IRON); return m


@thing('periptero', 150, 1.3)
def kiosk(far):
    m = M(far); m.box(0, 0, 0, 2.3, 1.05, 1.9, '#c89a3c'); m.box(0, 1.05, 0, 2.2, 1.2, 1.8, (255, 214, 150), glow=.45); [m.box(x, 1.05, z, .1, 1.25, .1, '#c89a3c') for x in (-1.1, 1.1) for z in (-.9, .9)]; m.box(0, 2.3, 0, 3.6, .16, 3.2, '#c89a3c'); m.box(0, 2.46, 0, 2.4, .3, 2, CREAM)
    if not far:
        R = np.random.default_rng(4); K = ('#b83a2c', '#e8c24a', '#3d6a8a', '#f0e6d0', '#5a7a4a', '#d8772f')
        for r in range(3): [m.box(x, .15 + r * .32, -1.0, .24, .27, .05, K[R.integers(6)]) for x in np.arange(-1.0, 1.05, .28)]
        [m.box(x, 1.55 + (i % 2) * .3, -.98, .2, .26, .04, K[R.integers(6)]) for i, x in enumerate(np.arange(-.95, 1, .24))]
    write(m, 'ΕΦΗΜΕΡΙΔΕΣ', 0, 2.5, -1.02, .2, '#2f4a3c', most=2); return m


@thing('kafe', 110, 1.6)
def cafe(far):      # two round tables, chairs, a parasol of plain cream
    m = M(far); m.rod((0, 0, 0), (0, 2.7, 0), .04, .035, 6, WOOD); m.lathe(0, 2.15, 0, [(1.9, 0), (1.0, .42), (.02, .72)], 8, CREAM); m.lathe(0, 2.13, 0, [(.02, .70), (1.88, 0)], 8, '#cfc2a6')
    for x, z in ((-1.0, .1), (1.05, -.1)):
        m.lathe(x, 0, z, [(.22, 0), (.04, .06), (.04, .70), (.42, .72), (.42, .76), (.01, .77)], N(far, 10, 6), '#d8d2c4')
        for a in (.4, 2.4, 4.6): cx, cz = x + math.sin(a) * .78, z + math.cos(a) * .78; m.box(cx, .42, cz, .42, .05, .42, '#3d6a8a', a); m.box(cx + math.sin(a) * .2, .45, cz + math.cos(a) * .2, .42, .5, .05, '#3d6a8a', a); not far and [m.box(cx + u, 0, cz + v, .04, .42, .04, WOOD2) for u in (-.16, .16) for v in (-.16, .16)]
    return m


def _stall(far, k):
    m = M(far, k + 20); c = (('#b23a2c', CREAM), ('#3d6a4a', CREAM), ('#c8872f', CREAM), ('#3d5f86', CREAM))[k]; w = 3.6; n = N(far, 8, 2); [m.box(x, 0, z, .07, 2.3 if z > 0 else 2.05, .07, WOOD2) for x in (-w / 2, w / 2) for z in (-1.0, 1.0)]
    for i in range(n): a, b = -w / 2 - .15 + (w + .3) * i / n, -w / 2 - .15 + (w + .3) * (i + 1) / n; m.quad((a, 2.4, 1.1), (a, 2.02, -1.45), (b, 2.02, -1.45), (b, 2.4, 1.1), c[i % 2], both=True); m.quad((a, 2.02, -1.45), (a, 1.78, -1.47), (b, 1.78, -1.47), (b, 2.02, -1.45), c[i % 2], both=True)
    m.box(0, 0, -.2, w, .72, 1.5, '#8a6a44'); R = np.random.default_rng(k + 2); K = (('#c8402a', '#d9a03a', '#7a9a3a', '#6a2a3a'), ('#5a7a34', '#8a3a4a', '#d8c060', '#4a5a2a'), ('#d9a55a', '#b8743a', '#e0b870', '#8a5a2c'), ('#e0a02a', '#c8772f', '#f0e0b0', '#a85a2a'))[k]
    for i in range(4):
        x = -w / 2 + .45 + i * .9; m.box(x, .72, -.35, .82, .16, 1.05, '#a98455')
        if not far: [m.ball(x + R.uniform(-.3, .3), .95 + R.uniform(0, .10), -.35 + R.uniform(-.42, .42), R.uniform(.075, .12), tint(K[i], R.uniform(.88, 1.12)), 6) for _ in range(16)]
        else: m.box(x, .86, -.35, .74, .16, .95, K[i])
    person(m, far, -.5, 0, .75, 0, ('#4a5a6a', '#7a3a34', '#5a5a3a', '#6a4a5a')[k], arm=.4); return m
for _k in range(4): thing(f'pagkos{_k}', 150, 1.9)(lambda far, k=_k: _stall(far, k))


@thing('platanos', 420, 1.6)
def ring(far):      # a round stone seat about a great plane's foot, leaves lying on it
    m = M(far); s = N(far, 18, 9); m.lathe(0, -.2, 0, [(2.5, 0), (2.5, .62), (2.6, .64), (2.6, .74), (1.9, .74), (1.9, .60), (.3, .62)], s, STONE)
    if not far: R = np.random.default_rng(8); [m.box(math.sin(a) * r, .55 if r > 1.9 else .42, math.cos(a) * r, .22, .015, .16, ('#c8902f', '#b8702a', '#d8b04a')[i % 3], a) for i, (a, r) in enumerate(zip(R.uniform(0, 6.28, 34), R.uniform(.6, 2.5, 34)))]
    return m


@thing('fanari', 200, .4)
def lamp(far):
    m = M(far); s = N(far, 8, 5); m.lathe(0, 0, 0, [(.2, 0), (.2, .14), (.1, .3), (.065, .9), (.05, 3.4), (.09, 3.5)], s, IRON); m.lathe(0, 3.5, 0, [(.12, 0), (.24, .5)], 6, '#ffd68c', .95); m.lathe(0, 4.0, 0, [(.3, 0), (.05, .28), (.01, .4)], 6, IRON); return m


@thing('pagkaki', 90, .9)
def bench(far): m = M(far); [m.box(x, 0, 0, .12, .45, .45, STONE2) for x in (-.75, .75)]; m.box(0, .45, 0, 1.9, .08, .5, WOOD2); m.box(0, .72, .24, 1.9, .34, .06, WOOD2); return m


# ------------------------------------------------------------------------------------------------ the country
def _wall(far, k):
    m = M(far, k + 40); R = np.random.default_rng(k + 60); L = 4.0
    if far: [m.box(-L / 2 + (i + .5) * L / 4, -.4, 0, L / 4 + .01, 1.33 + .06 * ((i + k) % 2), .6, tint(STONE, (.94, 1.06, .98, 1.02)[(i + k) % 4])) for i in range(4)]; return m
    m.box(0, -.4, 0, L, 1.12, .5, tint(STONE2, .8))
    for r in range(4):
        x = -L / 2 - R.uniform(0, .2)
        while x < L / 2 - .05: b = min(L / 2, x + R.uniform(.32, .72)); m.box((x + b) / 2, -.12 + r * .27, R.uniform(-.02, .02), b - x - .025, .26, .62 - r * .03, tint((STONE, STONE2, '#a5957c')[R.integers(3)], R.uniform(.85, 1.1))); x = b
    return m
for _k in range(2): thing(f'xerolithia{_k}', 150, 0)(lambda far, k=_k: _wall(far, k))


@thing('mantri', 260, 0)
def fold(far):      # a shepherd's fold: a ring of dry stone, a hut of poles and straw, a gate of sticks
    m = M(far); s = N(far, 26, 12); R = np.random.default_rng(3)
    for i in range(s):
        a = i / s * math.tau
        if abs((a + math.pi) % math.tau - math.pi) < .28: continue
        w = math.tau * 7 / s * 1.06; x, z = math.sin(a) * 7, -math.cos(a) * 7; [m.box(x, -.8 + r * (1.95 / N(far, 4, 1)), z, w * R.uniform(.96, 1.04), 1.95 / N(far, 4, 1) + .02, .7 - .04 * r, tint((STONE, STONE2)[R.integers(2)], R.uniform(.86, 1.1)), -a) for r in range(N(far, 4, 1))]
    m.lathe(-2.6, -.3, 2.6, [(2.5, 0), (2.4, 1.2), (1.3, 2.7), (.05, 3.6)], N(far, 14, 8), '#a88a52'); m.box(-1.4, 0, .75, .9, 1.6, .2, '#3a2c20', .6); [m.rod((x, 0, -7), (x, 1.2, -7), .04, .04, 4, WOOD2) for x in np.linspace(-1.6, 1.6, 7)]; m.rod((-1.7, .9, -7), (1.7, .7, -7), .04, .04, 4, WOOD2); return m


@thing('aloni', 260, 0)
def floor(far):      # an old threshing floor: a round of slabs with a kerb, a heap of straw, a wooden fork
    m = M(far); s = N(far, 28, 14); m.lathe(0, -.6, 0, [(6.6, 0), (6.6, .95), (6.2, .97), (6.2, .72), (.01, .76)], s, STONE)
    if not far: R = np.random.default_rng(5); [m.box(math.sin(a) * r, .13, math.cos(a) * r, R.uniform(.8, 1.4), .03, R.uniform(.6, 1.0), tint(STONE, R.uniform(.84, 1.1)), a) for a, r in ((i * 2.4, .7 + 5 * (i / 46) ** .5) for i in range(46))]
    m.lathe(2.2, .1, 1.6, [(2.0, 0), (1.9, .7), (1.1, 1.7), (.1, 2.3)], N(far, 12, 7), '#cbaa58'); m.rod((.4, .1, .4), (1.0, 2.1, 1.2), .03, .03, 4, WOOD2); return m


def gem(m, x, y, z, r, h, col):
    """eight faces: the smallest round thing"""
    P = [(x + r, y, z), (x, y, z + r), (x - r, y, z), (x, y, z - r)]; c = rgb(col)
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; [m.add([a, b, (x, y + q * h, z)], [((p[0] - x) / r * .8, q * .35, (p[2] - z) / r * .8) for p in (a, b)] + [(0, q, 0)], c * (1 if q > 0 else .7), [0, 2, 1] if q > 0 else [0, 1, 2]) for q in (1, -1)]


def leaf(m, R, x, y, z, r, col):
    """one ragged leaf, seen from both sides, lit as part of the row it hangs in"""
    a, b = R.uniform(0, math.tau), R.uniform(-.7, .7); u = np.array([math.cos(a), b * .5, math.sin(a)]) * r; v = np.array([-math.sin(a) * b, 1, math.cos(a) * b]) * r; o = np.array([x, y, z]); P = [o - u - v * .2, o - v, o + u - v * .1, o + u * .6 + v * .8, o - u * .55 + v * .9]; n = [(math.copysign(.35, z), .75, 0)] * 5
    m.add(P, n, rgb(col), [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 2, 1, 0, 3, 2, 0, 4, 3])


def _vine(far, k):
    """eight metres of vines on their wires, thinning: rust, ochre and the last olive green, a gnarled foot every metre"""
    m = M(far, k); R = np.random.default_rng(k + 11); K = ('#8f4a2a', '#a8622e', '#b9853a', '#7d5a2c', '#7c7436'); [m.box(x, 0, 0, .08, 1.55, .08, WOOD2) for x in (-4, 0, 4)]
    for i in range(N(far, 150, 26)):
        n = N(far, 150, 26); x = -4 + 8 * (i + .5) / n + R.uniform(-.1, .1); r = R.uniform(.13, .25) * N(far, 1, 2.3); c = K[int(np.clip(2 + 1.6 * math.sin(x * .9 + k * 2) + R.uniform(-.9, .9), 0, 4))]; leaf(m, R, x, R.uniform(.62, 1.5) if not far else R.uniform(.85, 1.25), R.uniform(-.2, .2), r * 1.15, tint(c, R.uniform(.75, 1.18)))
    if not far: [m.rod((x, 0, 0), (x + .1, .85, 0), .05, .035, 4, '#4a3524') for x in np.arange(-3.6, 4, 1.2)]
    return m
for _k in range(2): thing(f'ampeli{_k}', 200, 0)(lambda far, k=_k: _vine(far, k))


@thing('vamvaki', 220, 0)
def cotton(far):      # a row of cotton ready to pick: low brown plants, their bolls open
    m = M(far); R = np.random.default_rng(6); n = N(far, 15, 5)
    for i in range(n):
        x = -4 + 8 * (i + .5) / n; gem(m, x, .36, R.uniform(-.06, .06), N(far, .40, .75), .40, tint('#6e5f34', R.uniform(.85, 1.1)))
        for _ in range(N(far, 5, 3)): gem(m, x + R.uniform(-.3, .3), .42 + R.uniform(.0, .36), R.uniform(-.34, .34), N(far, .10, .19), N(far, .10, .16), '#f2ede0')
    return m


@thing('karotsa', 170, 1.8)
def cart(far):      # a trailer heaped with cotton
    m = M(far); m.box(0, .8, 0, 2.3, .14, 4.6, WOOD); [m.box(x, .9, 0, .08, 1.3, 4.6, '#7a5a3a') for x in (-1.12, 1.12)]; [m.box(0, .9, z, 2.3, 1.3, .08, '#7a5a3a') for z in (-2.27, 2.27)]; R = np.random.default_rng(1); [m.ball(R.uniform(-.7, .7), 2.15 + R.uniform(-.1, .3), z, R.uniform(.6, .85), '#efe9da', N(far, 8, 5), sy=.7) for z in np.linspace(-1.7, 1.7, N(far, 7, 3))]
    for x in (-1.0, 1.0): m.lathe(x, .55, 0, [(.02, -.1), (.55, -.1), (.55, .1), (.02, .1)], N(far, 14, 8), IRON, axis=np.array([1., 0, 0]))
    m.rod((0, .8, -2.3), (0, .55, -4), .05, .05, 5, IRON); return m


@thing('melissia', 170, 0)
def hives(far):      # beehives in a row, each its own colour, stones on their lids, a keeper in white
    m = M(far); K = ('#4f86b0', '#e8c24a', '#e9e4d6', '#6a9a6a', '#d0763a')
    for r in range(2):
        for i in range(7): x, z = -5.4 + i * 1.8 + r * .8, r * 2.6; c = K[(i * 2 + r) % 5]; m.box(x, 0, z, .7, .14, .7, WOOD2); m.box(x, .14, z, .78, .52, .74, c); (i + r) % 3 == 0 and m.box(x, .68, z, .78, .42, .74, tint(c, .92)); y = 1.1 if (i + r) % 3 == 0 else .66; m.box(x, y, z, .88, .09, .84, '#c9c6bd'); far or m.box(x + .1, y + .09, z, .3, .16, .24, STONE)
    person(m, far, 2.4, 0, 1.3, .4, '#f0ede2', '#e4dfd0', '#e8d9a0', 1.05, .5); return m


@thing('xyla', 200, 0)
def logs(far):      # split oak stacked for the winter, a saw-horse, a donkey under its load
    m = M(far); R = np.random.default_rng(12)
    for r in range(N(far, 6, 1)):
        for i in range(N(far, 15, 1)): m.box(-2.6 + i * .34 + .1 * (r % 2), r * .25, 0, .31, .23, 1.1, tint(('#b58a56', '#a37848', '#8a6238')[R.integers(3)], R.uniform(.85, 1.1))) if not far else m.box(-.2, 0, 0, 5.2, 1.5, 1.1, '#a37848')
    [m.rod((x, 0, -2 + q), (x, 1.0, -2 - q), .05, .05, 4, WOOD) for x in (3.4, 4.6) for q in (-.35, .35)]; m.rod((3.0, .85, -2), (5.2, .85, -2), .13, .12, 6, '#8a6238')
    c = '#6f675e'; x, z = 6.6, .4; m.lathe(x - .62, 1.02, z, [(.05, 0), (.30, .12), (.34, .6), (.30, 1.12), (.05, 1.25)], N(far, 9, 6), c, axis=np.array([1., 0, 0])); [m.rod((x + a, 0, z + b), (x + a, .95, z + b), .055, .08, 5, c) for a in (-.42, .42) for b in (-.16, .16)]; m.rod((x + .55, 1.15, z), (x + 1.0, 1.62, z), .15, .11, 6, c); m.ball(x + 1.16, 1.62, z, .17, c, 7, sy=.8); m.ball(x + 1.34, 1.52, z, .11, '#c9c2b4', 6); [m.rod((x + 1.0, 1.72, z + q), (x + .94, 2.06, z + q * 1.5), .05, .015, 4, c) for q in (-.08, .08)]
    [m.rod((x - .5, 1.25 + .16 * i, z + q * (.42 - .05 * i)), (x + .5, 1.25 + .16 * i, z + q * (.42 - .05 * i)), .08, .08, 5, '#9a7046') for q in (-1, 1) for i in range(3)]; person(m, far, 4.0, 0, -.9, 2.6, '#7a3a34', arm=.5); return m


# ------------------------------------------------------------------------------------------------ on the rock
@thing('spilia', 520, 0)
def cave(far):      # a hermit's cave: a mouth in the cliff walled with a few stones, a floor of poles, a ladder hanging from it (it stands on the rock's face: −z looks out)
    m = M(far); s = N(far, 14, 8); A = np.linspace(0, math.tau, s, endpoint=False); rim = [(math.sin(a) * 2.5, 1.6 + math.cos(a) * (2.0 if math.cos(a) > 0 else 1.5), -.35) for a in A]; m.add([(0, 1.6, .3), *rim], [(0, 0, -1)] * (s + 1), rgb('#4a4038'), [t for i in range(s) for t in (0, 1 + i, 1 + (i + 1) % s)] + [t for i in range(s) for t in (0, 1 + (i + 1) % s, 1 + i)])
    m.box(-1.2, .2, -.5, 1.7, 1.9, .3, STONE); m.box(-1.2, .5, -.68, .55, 1.0, .06, '#3a2a1c'); m.box(0, .0, -1.1, 5.4, .16, 1.9, WOOD); [m.rod((x, .02, -1.9), (x * .9, -1.5, .1), .08, .08, 5, WOOD2) for x in (-2.3, 0, 2.3)]
    [m.box(x, .16, -1.95, .07, .9, .07, WOOD2) for x in (-2.6, -1.3, 0)]; m.box(-1.3, 1.0, -1.95, 2.7, .07, .07, WOOD2); [m.box(x, -13, -1.75, .10, 14.2, .10, WOOD2) for x in (1.5, 2.2)]
    if not far: [m.box(1.85, -12.8 + i * .42, -1.75, .7, .06, .07, WOOD) for i in range(33)]
    m.box(-.2, 1.2, -1.95, .9, .6, .03, '#b23a2c'); return m


@thing('anavatis', 420, 0)
def climber(far):      # someone on the rock, arms up, a rope from the belt
    m = M(far); person(m, far, 0, 0, -.35, math.pi, '#d8472a', '#2f4a6a', '#e8c24a', 1.5, 1.); m.rod((0, 1.4, -.5), (.3, -16, -.45), .035, .035, 4, '#e8c24a'); m.rod((0, 1.4, -.5), (-.2, 12, -.2), .035, .035, 4, '#e8c24a'); return m


@thing('simantro', 170, 1.2)
def monk(far):      # a monk in black strikes the wooden beam that calls to prayer; a third over life size
    m = M(far); k = 1.35; [m.box(x, 0, -.1, .16, 3.0, .16, WOOD) for x in (-1.5, 1.5)]; m.box(0, 2.95, -.1, 3.5, .18, .2, WOOD); mo.hip(m, mo.At(0, -.1), 3.7, .9, 3.13, .5, TILE, .15); [m.rod((x, 2.95, -.1), (x, 1.95, -.1), .02, .02, 4, '#c9b48a') for x in (-.9, .9)]; m.box(0, 1.75, -.1, 2.7, .28, .12, '#b8834a')
    m.lathe(0, 0, .75, [(.42 * k, 0), (.36 * k, .5 * k), (.25 * k, 1.1 * k), (.22 * k, 1.4 * k), (.07 * k, 1.52 * k)], N(far, 10, 6), '#23211f'); m.ball(0, 1.63 * k, .75, .125 * k, '#c49a78', 8); m.lathe(0, 1.68 * k, .75, [(.135 * k, 0), (.135 * k, .24 * k), (.15 * k, .25 * k), (.01, .27 * k)], 8, '#1a1918'); m.lathe(0, 1.36 * k, .67, [(.02, 0), (.10 * k, .12 * k), (.10 * k, .22 * k)], 6, '#8a8378')
    for q in (-1, 1): m.rod((q * .24, 1.38 * k, .72), (q * .44, 1.5 * k, .3), .09, .07, 6, '#23211f'); m.rod((q * .44, 1.5 * k, .3), (q * .4, 1.50 * k, -.02), .025, .05, 5, '#b8834a')
    return m


@thing('vrysi', 170, 1.6)
def spring(far):      # a roadside spring: an arch of stone, a spout, a trough
    m = M(far); m.box(0, -.5, .5, 4.2, 3.2, 1.2, STONE); mo.hip(m, mo.At(0, .5), 4.2, 1.2, 2.7, .7, TILE, .25); s = 9; [m.add([(0, 1.0, -.13), (math.sin(a) * 1.15, 1.0 + math.cos(a) * 1.15, -.13), (math.sin(b) * 1.15, 1.0 + math.cos(b) * 1.15, -.13)], [(0, 0, -1)] * 3, rgb('#7a6a54'), [0, 1, 2, 0, 2, 1]) for a, b in zip(np.linspace(-1.57, 1.57, s)[:-1], np.linspace(-1.57, 1.57, s)[1:])]; face(m, -1.15, 1.15, 0, 1.0, -.13, '#7a6a54'); m.box(0, 0, -.7, 2.6, .55, .95, STONE2); face(m, 0, 0, 0, 0, 0, STONE); m.quad((-1.15, .5, -.3), (1.15, .5, -.3), (1.15, .5, -1.05), (-1.15, .5, -1.05), '#4f7f86', gloss=.9, both=True); m.rod((0, 1.15, -.1), (0, 1.1, -.5), .06, .05, 6, '#8a6a34'); m.rod((0, 1.08, -.5), (0, .5, -.62), .03, .045, 5, '#dfeaec'); return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Meteora: tools/meteora/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/meteora'), exist_ok=True); f = P('models/meteora/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
