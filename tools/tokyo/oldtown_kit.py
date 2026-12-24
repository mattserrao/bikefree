#!/usr/bin/env python3
"""[tokyo, round 2, 24 Dec 2026] The old town on festival night and the bamboo grove, as one street kit (format and helpers: tools/pittsburgh_kit.py): eight wooden town houses with tiled roofs, their shops open and lit;
a five-storeyed pagoda in its floodlights; stalls, the dancers' tower, lantern posts and strings, a wall of paper lanterns; timber bamboo. Invented; no writing on any of it, only crests.
  python3 tools/tokyo/oldtown_kit.py [-v]      → models/tokyo/oldtown.json      a model's front is −z (the houses' fronts stand at z 0, their depth behind); y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
WOOD, WOOD2, PLASTER, WHITE, TILE, PAPER, LAMP, RED, STONE = '#4b3424', '#6a4a31', '#c8b48e', '#ece5d4', '#46525d', '#ffd08a', '#ffe2ae', '#ff5a3c', '#9a948a'


def cloth(m, fn):      # what is painted by the scene (each house its own colour)
    k = len(m.K); fn(); m.K[k:] = [(a, 255, c, d) for a, b, c, d in m.K[k:]]
def lantern(m, x, y, z, r=.17, col=LAMP, far=False, h=1.25):
    n = 6 if far else 12; m.lathe(x, y, z, [(r * .5, -r * h), (r * .92, -r * .7), (r, 0), (r * .92, r * .7), (r * .5, r * h)] if far else [(r * math.cos(t) ** .55, r * h * math.sin(t) / .97) for t in np.linspace(-1.32, 1.32, 9)], n, col, .95)
    if not far: [m.lathe(x, y + s * r * h, z, [(r * .55, -.02), (r * .55, .035)], 7, '#231c18') for s in (-1, 1)]
def tiles(m, w, z0, y0, z1, y1, far, col=TILE, both=False):
    """a slope of tiles from the eaves (z0, y0) up to (z1, y1), its round ribs running down it"""
    L = math.hypot(z1 - z0, y1 - y0); s = 1 if z1 > z0 else -1; ny, nz = abs(z1 - z0) / L, -s * (y1 - y0) / L; A, B, C_, D = (s * w / 2, y0, z0), (-s * w / 2, y0, z0), (-s * w / 2, y1, z1), (s * w / 2, y1, z1)
    m.quad(A, B, C_, D, tint(col, .82), .025, .25)
    m.quad((A[0], y0 - .02, z0), (A[0], y1 - .02, z1), (B[0], y1 - .02, z1), (B[0], y0 - .02, z0), WOOD, .05)      # (its underside, warm from the lamps)
    e = -s; m.quad((A[0], y0 - .13, z0 + e * .02), (B[0], y0 - .13, z0 + e * .02), (B[0], y0 + .05, z0 + e * .02), (A[0], y0 + .05, z0 + e * .02), tint(col, 1.25), .06)
    if far: return
    n = max(3, round(w / .31))
    for i in range(n + 1):
        x = -w / 2 + w * i / n; h, r = .075, .062
        for a, b, na in ((-r, 0, -1), (0, r, 1)):
            p = lambda dx, up, t: (x + dx, y0 + (y1 - y0) * t + ny * up, z0 + (z1 - z0) * t + nz * up); q = [p(a, h if a == 0 else 0, 0), p(b, h if b == 0 else 0, 0), p(b, h if b == 0 else 0, 1), p(a, h if a == 0 else 0, 1)]; q = q if s < 0 else q[::-1]
            q = [np.array(v) for v in q]; nn = np.array([na * .7, ny * .7, nz * .7]); m.add(q, [nn] * 4, rgb(tint(col, 1.12)), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .03, .3)
        m.lathe(x, y0 + .02, z0 - s * .03, [(.075, 0), (.001, .012)], 6, tint(col, 1.3), .07, axis=(0, 0, -s))
def ridge(m, w, y, z, far, col=TILE):
    m.box(0, y - .08, z, w + .1, .34, .3, tint(col, .9), glow=.03); m.box(0, y + .26, z, w, .09, .38, tint(col, 1.15), glow=.03)
    if not far: [(m.box(s * (w / 2 + .06), y - .1, z, .16, .62, .5, tint(col, 1.1), glow=.04), m.box(s * (w / 2 + .06), y + .5, z, .13, .2, .24, tint(col, 1.2), glow=.04)) for s in (-1, 1)]
def slats(m, x0, x1, y0, y1, z, far, step=.15, col=WOOD, glow=.8, paper=PAPER, rails=2):
    """a lattice before a lit paper screen"""
    m.quad((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), tint(paper, .9 + .2 * m.R.random()), glow * (.7 + .3 * m.R.random()))
    if far: return
    n = max(2, round((x1 - x0) / step))
    for i in range(n + 1): x = x0 + (x1 - x0) * i / n; m.quad((x + .028, y0, z - .05), (x - .028, y0, z - .05), (x - .028, y1, z - .05), (x + .028, y1, z - .05), col, .05)
    for i in range(rails + 2): y = y0 + (y1 - y0) * i / (rails + 1); m.box((x0 + x1) / 2, y - .03, z - .05, x1 - x0, .06, .07, col, glow=.05)
def crest(m, x, y, z, r, k, col='#f6f1e4', glow=.35):      # a round mark: ring and petals, waves, or a fan of bars
    n = 14
    for i in range(n): t, u = i / n * 6.2832, (i + 1) / n * 6.2832; f = lambda a, q: (x + math.cos(a) * q, y + math.sin(a) * q, z); m.quad(f(t, r), f(u, r), f(u, r * .82), f(t, r * .82), col, glow, both=True)
    if k % 3 == 0:
        for i in range(5): a = i * 1.2566 + 1.57; c = (x + math.cos(a) * r * .42, y + math.sin(a) * r * .42); m.add([(c[0] + math.cos(b) * r * .22, c[1] + math.sin(b) * r * .22, z) for b in np.linspace(0, 6.2832, 7)[:-1]], [(0, 0, -1)] * 6, rgb(col), [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 5, 4], glow)
    elif k % 3 == 1:
        for j in (-.35, 0, .35): m.quad((x + r * .55, y + j * r - r * .09, z), (x - r * .55, y + j * r - r * .09, z), (x - r * .55, y + j * r + r * .09, z), (x + r * .55, y + j * r + r * .09, z), col, glow, both=True)
    else:
        for a in (0, 1.047, 2.094): c, q = math.cos(a) * r * .62, math.sin(a) * r * .62; u, v = -math.sin(a) * r * .1, math.cos(a) * r * .1; m.quad((x + c + u, y + q + v, z), (x - c + u, y - q + v, z), (x - c - u, y - q - v, z), (x + c - u, y + q - v, z), col, glow, both=True)
def noren(m, x0, x1, y1, drop, z, k):
    n = max(2, round((x1 - x0) / .55)); w = (x1 - x0) / n
    def f():
        for i in range(n):
            a, b = x0 + i * w + .02, x0 + (i + 1) * w - .02; o = .03 * math.sin(i * 2.1); m.quad((b, y1 - drop, z - .05 + o), (a, y1 - drop, z - .05 - o), (a, y1, z), (b, y1, z), '#ffffff', .22, both=True)
    cloth(m, f); m.rod((x0 - .08, y1 + .01, z), (x1 + .08, y1 + .01, z), .025, .025, 5, WOOD2); crest(m, (x0 + x1) / 2, y1 - drop * .5, z - .1, drop * .34, k)
def goods(m, x0, x1, z, k):
    """what the open shop shows: a lit back wall, shelves of wares, a sloping counter to the street"""
    m.quad((x1, .3, z), (x0, .3, z), (x0, 2.7, z), (x1, 2.7, z), '#ffcf90', .72); cols = (['#c8402e', '#e8b84a', '#3f6f8a', '#e9dcc0', '#5a7a4a'], ['#e9a8b8', '#f2e2b0', '#a8cfae', '#d8584a', '#f6f1e4'], ['#7a4a2a', '#b98a4a', '#3a2a20', '#d8c49a', '#8a3a2a'])[k % 3]
    for y in (1.15, 1.7, 2.2):
        m.box((x0 + x1) / 2, y, z - .2, x1 - x0, .045, .34, WOOD2, glow=.2); x = x0 + .12
        while x < x1 - .12: w = m.R.uniform(.1, .24); h = m.R.uniform(.12, .36); m.box(x + w / 2, y + .045, z - .2, w, h, .2, cols[m.R.integers(5)], glow=.42); x += w + .05
    m.quad((x1, .78, -.15), (x0, .78, -.15), (x0, 1.02, .75), (x1, 1.02, .75), WOOD2, .25); m.box((x0 + x1) / 2, .12, .1, x1 - x0, .66, .4, WOOD, glow=.08)
    n = max(3, round((x1 - x0) / .3))
    for i in range(n):
        for j in range(3): m.box(x0 + (i + .5) * (x1 - x0) / n, .80 + .085 * j, 0 + .25 * j, .21, .1, .19, cols[(i * 2 + j + k) % 5], glow=.4)
def gables(m, W, D, y, rise, col, ov=.0):
    for s in (-1, 1):
        for z in np.linspace(.08, D - .08, 5)[1:-1]: m.box(s * (W / 2 + .015), y, z, .07, rise * (1 - abs(z - D / 2) / (D / 2)) - .05, .15, WOOD, glow=.04)
        x = s * W / 2; m.add([(x, y, 0), (x, y, D), (x, y + rise, D / 2)], [(s, 0, 0)] * 3, rgb(col), [0, 1, 2, 0, 2, 1], .05)
        for z0, z1 in ((-.8, D / 2), (D + .8, D / 2)): f = lambda z: y + rise * (1 - abs(z - D / 2) / (D / 2)); xx = s * (W / 2 + .26); m.quad((xx, f(z0) - .2, z0), (xx, f(z1) - .2, z1), (xx, f(z1) + .04, z1), (xx, f(z0) + .04, z0), WOOD2, .06, both=True)
def shell(m, W, D, y1, col, base=WOOD):
    for s in (-1, 1): x = s * W / 2; m.quad((x, 0, D if s < 0 else 0), (x, 0, 0 if s < 0 else D), (x, y1, 0 if s < 0 else D), (x, y1, D if s < 0 else 0), tint(col, .82), .05, both=True); m.quad((x * 1.004, 0, D if s < 0 else 0), (x * 1.004, 0, 0 if s < 0 else D), (x * 1.004, 1.3, 0 if s < 0 else D), (x * 1.004, 1.3, D if s < 0 else 0), base, .03, both=True)
    m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, y1, D), (-W / 2, y1, D), col, .03)
    for s in (-1, 1):      # its timbers
        x = s * (W / 2 + .015)
        for z in np.linspace(.08, D - .08, 5): m.box(x, 0, z, .07, y1, .15, WOOD, glow=.04)
        for y in np.arange(1.3, y1, 1.35): m.box(x, y, D / 2, .07, .13, D, WOOD, glow=.04)


def house(W, D, bays, up2, seed, wall=PLASTER, h1=2.95, h2=2.35, floors=2, lamps='two', roofcol=TILE, extra=None, rise=1.75):
    def f(far):
        m = M(seed); H = h1 + .35 + h2 * (floors - 1); shell(m, W, D, H, wall); n = len(bays); bw = W / n; m.box(0, 0, -.12, W, .16, .5, STONE)
        m.quad((W / 2, 2.5, .13), (-W / 2, 2.5, .13), (-W / 2, H, .13), (W / 2, H, .13), wall, .07)      # the front over the shop
        open_ = [i for i, b in enumerate(bays) if b == 'o']
        for i, b in enumerate(bays):
            x0, x1 = -W / 2 + i * bw + .09, -W / 2 + (i + 1) * bw - .09
            if far: m.quad((x1, .3, -.02), (x0, .3, -.02), (x0, 2.5, -.02), (x1, 2.5, -.02), '#ffc67e' if b != 'w' else wall, .7 if b != 'w' else .06); continue
            if b == 'o': goods(m, x0, x1, 1.7, seed + i); m.quad((x0, .16, 1.7), (x0, .16, 0), (x0, 2.7, 0), (x0, 2.7, 1.7), '#a87a4a', .35, both=True); m.quad((x1, .16, 0), (x1, .16, 1.7), (x1, 2.7, 1.7), (x1, 2.7, 0), '#a87a4a', .35, both=True); m.quad((x0, 2.66, 0), (x1, 2.66, 0), (x1, 2.66, 1.7), (x0, 2.66, 1.7), '#c89a5a', .45, both=True)
            elif b == 'l': m.box((x0 + x1) / 2, .16, .02, x1 - x0, .6, .1, WOOD2, glow=.05); slats(m, x0, x1, .76, 2.5, 0, far, .13)
            elif b == 'd':
                for j in (0, 1): a, c = x0 + (x1 - x0) * j / 2, x0 + (x1 - x0) * (j + 1) / 2; z = .1 - .06 * j; m.box((a + c) / 2, .16, z, c - a, .5, .05, WOOD2, glow=.06); slats(m, a + .04, c - .04, .66, 2.45, z - .02, far, .3, WOOD2, .95, '#ffe0a8', 4)
            elif b == 'w': m.box((x0 + x1) / 2, .16, .03, x1 - x0, 1.0, .06, WOOD2, glow=.05); m.quad((x1, 1.16, 0), (x0, 1.16, 0), (x0, 2.5, 0), (x1, 2.5, 0), wall, .1)
        for i in range(n + 1): m.box(-W / 2 + i * bw, .12, -.03, .17, 2.55, .19, WOOD, glow=.05)
        m.box(0, 2.5, -.03, W + .1, .22, .2, WOOD, glow=.06)
        if open_ and not far:      # curtains over the open bays, run together
            a, b = -W / 2 + open_[0] * bw + .1, -W / 2 + (open_[-1] + 1) * bw - .1; noren(m, a, b, 2.46, .78, -.2, seed)
        elif open_: cloth(m, lambda: m.quad((-W / 2 + (open_[-1] + 1) * bw, 1.7, -.2), (-W / 2 + open_[0] * bw, 1.7, -.2), (-W / 2 + open_[0] * bw, 2.46, -.2), (-W / 2 + (open_[-1] + 1) * bw, 2.46, -.2), '#ffffff', .22))
        tiles(m, W + .24, -1.15, h1 - .28, .12, h1 + .32, far, roofcol)
        if not far: [m.box(x, h1 - .36, -.5, .07, .1, 1.1, WOOD, glow=.06) for x in np.linspace(-W / 2 + .2, W / 2 - .2, round(W / .8))]
        for q in range(1, floors):      # upstairs
            y = h1 + .42 + (q - 1) * h2; top = y + h2 - .35; up2(m, W, y, top, far, q)
            m.box(0, top, -.02, W + .06, .2, .16, WOOD, glow=.06)
            if q < floors - 1: tiles(m, W + .2, -.95, y + h2 - .42, .1, y + h2 + .02, far, roofcol)
        tiles(m, W + .55, -.95, H - .22, D / 2, H + rise, far, roofcol); tiles(m, W + .55, D + .95, H - .22, D / 2, H + rise, True, roofcol); gables(m, W, D, H, rise, wall); ridge(m, W + .5, H + rise, D / 2, far, roofcol)
        if lamps == 'two': [lantern(m, s * (W / 2 - .32), 2.12, -.62, .19, LAMP, far) for s in (-1, 1)]
        elif lamps == 'row': [lantern(m, x, 2.2, -.95, .16, RED if i % 2 == 0 else LAMP, far) for i, x in enumerate(np.linspace(-W / 2 + .4, W / 2 - .4, max(3, round(W / .75))))]
        elif lamps == 'one': lantern(m, W / 2 - .5, 1.95, -.7, .30, RED, far, 1.5)
        if extra and not far: extra(m, W)
        return m
    return f
def pots(m, W):
    for s, h in ((-1, .55), (1, .4)): x = s * (W / 2 - .3); m.lathe(x, 0, -.5, [(.13, 0), (.2, .3), (.17, .33)], 8, '#6a7f8c', .06); m.ball(x, .33 + h * .5, -.5, h * .42, '#4a6b3c', 7, glow=.06); m.ball(x + .06, .33 + h * .72, -.5, h * .26, '#5b7f45', 6, glow=.07)
def bench(m, W): x = -W / 4; m.box(x, .38, -.62, 1.5, .06, .42, '#a8322c', glow=.1); [m.box(x + s * .6, 0, -.62, .07, .38, .36, WOOD2) for s in (-1, 1)]; pots(m, W)
def barrels(m, W):
    for j in range(3):
        for i in range(4 - j): x = -W / 2 + .55 + i * .56 + j * .28; m.lathe(x, j * .52, -.48, [(.26, 0), (.28, .25), (.26, .5)], 10, '#e4d3a4', .16); m.lathe(x, j * .52 + .5, -.48, [(.26, 0), (.001, .005)], 10, '#cdb98a', .12); crest(m, x, j * .52 + .26, -.775, .15, i + j, '#b3302a', .2)
    m.ball(W / 2 - 1.3, 2.05, -.75, .27, '#5a6b3a', 10, glow=.08)
def board(m, W): m.box(0, 3.42, -.72, 2.3, .62, .1, '#6b4a2c', glow=.12); [crest(m, x, 3.73, -.79, .2, i, '#f0cf7a', .55) for i, x in enumerate((-.65, 0, .65))]; pots(m, W)
def wheels(m, W):      # pinwheels and balloons of a toy shop
    for i in range(9):
        x = -W / 2 + .4 + i * (W - .8) / 8; y = 1.55 + .22 * (i % 3); m.rod((x, .9, -.42), (x, y, -.42), .01, .01, 3, '#d8c49a')
        for a in range(4): t = a * 1.5708 + i; c, q = math.cos(t), math.sin(t); m.add([(x, y, -.45), (x + c * .15, y + q * .15, -.45), (x + (c - q) * .09, y + (q + c) * .09, -.47)], [(0, 0, -1)] * 3, rgb(['#e2574a', '#f2c14a', '#4a9ab8', '#f6f1e4'][(a + i) % 4]), [0, 1, 2, 0, 2, 1], .4)

def up_slats(m, W, y, t, far, q):
    n = max(2, round(W / 2.2)); w = W / n
    for i in range(n): slats(m, -W / 2 + i * w + .14, -W / 2 + (i + 1) * w - .14, y + .35, t - .1, -.01, far, .17, glow=.62 if (i + q) % 3 else .34); m.box(-W / 2 + i * w, y, -.02, .13, t - y, .13, WOOD, glow=.05)
    m.box(0, y + .22, -.05, W, .12, .16, WOOD, glow=.05)
def up_rail(m, W, y, t, far, q):      # paper screens behind a balcony
    n = max(3, round(W / 1.5)); w = W / n
    for i in range(n): slats(m, -W / 2 + i * w + .07, -W / 2 + (i + 1) * w - .07, y + .1, t - .06, -.04, far, .36, WOOD2, .85 if (i * 7 + q) % 4 else .4, '#ffdca2', 3)
    m.box(0, y - .02, -.38, W + .1, .09, .78, WOOD, glow=.06); m.box(0, y + .82, -.72, W + .1, .07, .07, WOOD2, glow=.08); m.box(0, y + .45, -.72, W + .1, .05, .05, WOOD2, glow=.08)
    for i in range(round(W / (.4 if not far else 1.6)) + 1): m.box(-W / 2 + i * W / round(W / (.4 if not far else 1.6)), y, -.72, .05, .84, .05, WOOD2, glow=.08)
    [lantern(m, x, t - .18, -.62, .15, RED if i % 2 else LAMP, far) for i, x in enumerate(np.linspace(-W / 2 + .5, W / 2 - .5, round(W / 1.1)))]
def up_round(m, W, y, t, far, q):      # a round window between two lattices
    r = min(.82, (t - y) / 2 - .1); c = (y + t) / 2; k = 20 if not far else 8; w = W / 2
    for i in range(k): a, b = i / k * 6.2832, (i + 1) / k * 6.2832; m.add([(0, c, -.02), (math.cos(a) * r, c + math.sin(a) * r, -.02), (math.cos(b) * r, c + math.sin(b) * r, -.02)], [(0, 0, -1)] * 3, rgb('#ffd894'), [0, 1, 2, 0, 2, 1], .85); g = lambda t_, e: (math.cos(t_) * e, c + math.sin(t_) * e, -.05); m.quad(g(a, r + .09), g(b, r + .09), g(b, r - .02), g(a, r - .02), WOOD, .08, both=True)
    if not far: m.rod((-.6, c - .5, -.05), (.1, c + .1, -.05), .03, .02, 4, '#3a2a20'); m.rod((.1, c + .1, -.05), (.55, c + .3, -.05), .02, .012, 4, '#3a2a20'); [m.ball(x, c + v, -.07, .07, '#e87f9a', 5, glow=.5) for x, v in ((.1, .16), (.35, .3), (.55, .32), (-.15, -.02), (.3, .1))]
    for s in (-1, 1): a = s * (W / 4 + .35); slats(m, a - W / 8, a + W / 8, y + .4, t - .15, -.01, far, .16, glow=.5)
def up_small(m, W, y, t, far, q):      # a storehouse: one small window in thick shutters
    m.box(0, y + .5, -.06, 1.15, 1.2, .14, WHITE, glow=.12); slats(m, -.4, .4, y + .62, y + 1.55, -.14, far, .13, glow=.8)
    if not far: [m.box(s * 1.0, y + .5, -.1, .62, 1.2, .16, '#f4efe2', yaw=s * .35, glow=.12) for s in (-1, 1)]
def namako(m, W):      # black tiles set in white joints at a storehouse's foot
    n = round(W / .5)
    for i in range(n):
        for j in range(2): x = -W / 2 + (i + .5) * W / n; m.box(x, .18 + j * .5, -.02, W / n - .07, .43, .05, '#2f343a', glow=.03, gloss=.2)
    pots(m, W)
G = [8, '#ffc684', .62, 1.6]
thing('ot_h0', 398, 0, G)(house(6.6, 6, 'loow', up_slats, 101, lamps='two', extra=board))
thing('ot_h1', 398, 0, [8, '#ff9a62', .66, 1.9])(house(5.4, 6, 'dol', up_slats, 102, '#a8875c', lamps='row', extra=bench))
thing('ot_h2', 398, 0, G)(house(7.4, 6, 'ldll', up_round, 103, '#d8c6a0', lamps='one', extra=pots))
thing('ot_h3', 398, 0, [10, '#ffbe7a', .7, 2.4])(house(9.4, 6, 'ldoll', up_rail, 104, '#b99c70', floors=3, lamps='two', extra=pots))
thing('ot_h4', 398, 0, G)(house(5.2, 6, 'wdw', up_small, 105, WHITE, h2=2.5, lamps='two', extra=namako, rise=1.9))
thing('ot_h5', 398, 0, G)(house(7.0, 6, 'wool', up_slats, 106, '#caa878', lamps='one', extra=barrels, roofcol='#3f4a50'))
thing('ot_h6', 398, 0, [8, '#ff9a62', .66, 1.9])(house(4.4, 6, 'do', up_rail, 107, '#94744c', floors=3, h2=2.2, lamps='row', extra=pots))
thing('ot_h7', 398, 0, G)(house(5.8, 6, 'ooo', up_slats, 108, '#d0b98e', lamps='row', extra=wheels))
def gwall_(W):
  def gwall(far):      # a garden wall: boards and plaster under a cap of tiles
    m = M(120); m.box(0, 0, .12, W, .35, .3, STONE); m.box(0, .35, .12, W, .95, .14, WOOD, glow=.05); m.box(0, 1.3, .12, W, .7, .14, WHITE, glow=.14); [m.box(x, .3, .12, .14, 1.75, .2, WOOD2, glow=.06) for x in (-W / 2, 0, W / 2)]
    tiles(m, W, -.35, 2.0, .12, 2.3, far); tiles(m, W, .6, 2.0, .12, 2.3, True); m.box(0, 2.27, .12, W, .14, .2, tint(TILE, 1.1), glow=.04); lantern(m, 0, 1.6, -.2, .16, LAMP, far); return m
  return gwall
for n_, w_ in (('ot_wall', 5), ('ot_wall2', 1.8)): thing(n_, 220, 0, [6, '#ffc684', .4, 1.4])(gwall_(w_))


# ---------------------------------------------------------------------------------------------------------------- the pagoda: five red storeys, each a little narrower, golden light under every roof, a bronze spire
VERM, GOLD, DARK = '#c23a26', '#ffcf7a', '#3a2620'
def hip(m, w, y, out, rise, top, far, col='#43545a'):
    W = w / 2 + out; n = 12 if not far else 4; k_ = 4 if not far else 1; lift = lambda f, t: 1.0 * abs(f) ** 5 * (1 - t) ** 2 * (out / 3)
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca); q = lambda f, t: T(f * (W + (top - W) * t), y + rise * t ** 1.45 + lift(f, t), -(W + (top - W) * t))
        for j in range(k_):
            for i in range(n):
                f0, f1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; m.quad(q(f1, j / k_), q(f0, j / k_), q(f0, (j + 1) / k_), q(f1, (j + 1) / k_), tint(col, .92 if i % 2 else 1.1), .05, .25)
        for i in range(n):
            f0, f1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; g = lambda f, d, z=0: T(f * (W - z), y + lift(f, 0) - d, -(W - z)); m.quad(g(f1, .34), g(f0, .34), g(f0, 0), g(f1, 0), GOLD, .42)
            b = lambda f: T(f * w / 2, y - .1, -w / 2); m.quad(g(f0, .34), g(f1, .34), b(f1), b(f0), '#d8662e', .50, both=True)      # (the rafters in the lamps' light)
        if not far:
            for i in range(17): f = -1 + 2 * (i + .5) / 17; p = lambda r, d: T(f * (w / 2 + (W - w / 2) * r), y - .12 - .24 * r - d + lift(f, 0) * r, -(w / 2 + (W - w / 2) * r)); m.quad(p(1, .1), p(0, .1), p(0, .0), p(1, .0), '#7a2a1a', .3, both=True)
            c = T(-W + .1, y + lift(1, 0) - .5, -W + .1); m.lathe(c[0], c[1] - .35, c[2], [(.05, 0), (.16, .05), (.12, .35), (.03, .45)], 6, '#d8a84a', .5)
@thing('ot_pagoda', 2400, 0, [40, '#ffb878', 1.1])
def pagoda(far):
    m = M(130); half = 7.2
    for i, (r, h) in enumerate(((8.6, .5), (8.0, 1.0), (7.4, 1.5))): m.box(0, 0, 0, r * 2, h, r * 2, tint('#b9b0a0', .9 + .06 * i), glow=.14)
    y = 1.5; S = [9.6, 8.7, 7.9, 7.1, 6.4]
    for i, w in enumerate(S):
        h = 4.6 if i == 0 else 3.4; n = 3; H = w / 2
        for k in range(4):
            a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h_, z: (x * ca + z * sa, h_, -x * sa + z * ca); Q = lambda x0, x1, y0, y1, z, col, g, b=False: m.quad(T(x1, y0, -z), T(x0, y0, -z), T(x0, y1, -z), T(x1, y1, -z), col, g, both=b)
            Q(-H, H, y, y + h, H, '#e9dcc4', .30)
            for j in range(n):
                x0, x1 = -H + w * j / n + .2, -H + w * (j + 1) / n - .2
                if j == 1: Q(x0, x1, y + .2, y + h * .72, H + .03, '#ffcf86', .85); [Q(x - .05, x + .05, y + .2, y + h * .72, H + .06, VERM, .35) for x in ((x0, (x0 + x1) / 2, x1) if not far else (x0, x1))]; Q(x0, x1, y + h * .40, y + h * .44, H + .06, VERM, .35)
                else:
                    Q(x0 + .25, x1 - .25, y + h * .3, y + h * .68, H + .03, '#3f6a4a', .4)
                    if not far: [Q(x - .035, x + .035, y + h * .3, y + h * .68, H + .06, '#8fb87a', .4) for x in np.linspace(x0 + .35, x1 - .35, 6)]
            for j in range(n + 1): x = -H + w * j / n; c = T(x, y, -H); m.box(c[0], y, c[2], .34, h, .34, VERM, glow=.36)
            for d, t, g in ((0, .24, .34), (h * .74, .22, .36), (h - .5, .5, .42)): c = T(0, 0, -H - .06); m.box(c[0], y + d, c[2], w + .3 if k % 2 == 0 else .16, t, .16 if k % 2 == 0 else w + .3, VERM, glow=g)
            if not far:
                for j in range(9): x = -H + w * (j + .5) / 9; c = T(x, 0, -H - .3); m.box(c[0], y + h - .34, c[2], .3, .34, .3, GOLD if j % 2 else VERM, glow=.45)      # (the brackets)
            if i: # a balcony's red rail
                R = H + 1.0; Q(-R, R, y - .02, y + .1, R, VERM, .4, True); Q(-R, R, y + .62, y + .74, R, VERM, .42, True); [Q(x - .05, x + .05, y, y + .7, R, VERM, .42, True) for x in np.linspace(-R, R, 13 if not far else 4)]
        if i: m.box(0, y - .12, 0, w + 2.0, .14, w + 2.0, '#6a2a1c', glow=.2)
        y += h; nw = S[i + 1] if i < 4 else .8; hip(m, w, y, 3.3 - .22 * i, 2.0 if i < 4 else 3.4, nw / 2 + (.7 if i < 4 else 0), far); y += 2.0 if i < 4 else 3.4
    B = '#c89a4a'; m.box(0, y - .1, 0, 1.5, .7, 1.5, B, glow=.35); m.lathe(0, y + .6, 0, [(.75, 0), (.6, .45), (.15, .6)], 10, B, .4); m.rod((0, y + .6, 0), (0, y + 10.5, 0), .1, .06, 6, B)
    for i in range(9): m.lathe(0, y + 1.8 + i * .72, 0, [(.78 - .045 * i, 0), (.82 - .045 * i, .1), (.78 - .045 * i, .2)], 12 if not far else 6, B, .42)
    m.ball(0, y + 9.2, 0, .3, '#ffe6a8', 8, glow=.9); m.ball(0, y + 10.4, 0, .22, '#ffe6a8', 8, glow=.9); return m


# ---------------------------------------------------------------------------------------------------------------- the festival
def stall(k, a, b, wares):
    """a stall 2.8 m wide: a striped canopy with a scalloped edge, bulbs on a wire, a griddle or a tray of wares under its light"""
    def f(far):
        m = M(140 + k); W, D = 2.8, 2.0
        for i in (-1, 1):
            for j in (-1, 1): m.box(i * W / 2, 0, j * D / 2, .07, 2.35 + (.35 if j > 0 else 0), .07, '#d8c8a0', glow=.12)
        n = 8
        for i in range(n):
            x0, x1 = -W / 2 - .15 + (W + .3) * i / n, -W / 2 - .15 + (W + .3) * (i + 1) / n; c = a if i % 2 else b; m.quad((x1, 2.3, -D / 2 - .35), (x0, 2.3, -D / 2 - .35), (x0, 2.85, D / 2 + .1), (x1, 2.85, D / 2 + .1), c, .34, both=True); m.quad((x1, 1.98, -D / 2 - .36), (x0, 1.98, -D / 2 - .36), (x0, 2.3, -D / 2 - .35), (x1, 2.3, -D / 2 - .35), c, .46, both=True)
            if not far: m.add([(x0, 1.98, -D / 2 - .36), (x1, 1.98, -D / 2 - .36), ((x0 + x1) / 2, 1.84, -D / 2 - .36)], [(0, 0, -1)] * 3, rgb(c), [0, 1, 2, 0, 2, 1], .46)
        crest(m, 0, 2.15, -D / 2 - .38, .13, k, '#ffffff' if a != '#f4eee0' else '#b3302a', .6); m.quad((W / 2, .85, D / 2), (-W / 2, .85, D / 2), (-W / 2, 2.6, D / 2), (W / 2, 2.6, D / 2), tint(a, .8), .30, both=True)
        m.box(0, 0, -D / 2 + .3, W, .86, .62, a, glow=.24); m.box(0, .86, -D / 2 + .25, W + .06, .07, .82, '#c9a878', glow=.45)
        for s in (-1, 1): m.box(s * W / 2, 0, 0, .05, .86, D, tint(a, .9), glow=.2)
        if not far:
            R = m.R
            for i in range(11):
                for j in range(3):
                    x, z = -W / 2 + .2 + i * (W - .4) / 10, -D / 2 + .02 + j * .22
                    if wares == 'mask': m.ball(x, 1.35 + j * .32, D / 2 - .08, .12, ['#f6f1e4', '#e8574a', '#f2c14a', '#8fc0d0'][(i + j) % 4], 7, glow=.5)
                    elif wares == 'fruit': m.ball(x, 1.02, z, .075, '#e0322a' if (i + j) % 4 else '#f2a83a', 6, glow=.45, gloss=.9); m.rod((x, 1.05, z), (x, 1.24, z), .008, .008, 3, '#e8d8b0')
                    elif wares == 'grill': m.box(x, .95, z, .16, .05, .13, ['#a8602a', '#c8823a', '#7a4422'][R.integers(3)], glow=.32)
                    else: m.lathe(x, .93, z, [(.05, 0), (.075, .16)], 6, ['#9fd8e8', '#ffd0dc', '#d8f0b0'][(i + j) % 3], .6)
            for i in range(5): x = -W / 2 + .3 + i * (W - .6) / 4; m.ball(x, 2.12, -.35, .07, '#fff0c8', 6, glow=1)
        else: m.box(0, .95, -D / 2 + .25, W - .3, .12, .5, '#e8a04a', glow=.6)
        for s in (-1, 1): lantern(m, s * (W / 2 + .02), 2.0, -D / 2 - .5, .17, RED, far)
        return m
    return f
for k, (a, b, w) in enumerate((('#c8342a', '#f4eee0', 'grill'), ('#2f5f9a', '#f4eee0', 'mask'), ('#e09a2a', '#f4eee0', 'fruit'), ('#2f7a5f', '#f4eee0', 'cups'))): thing(f'ot_stall{k}', 210, .6, [8, '#ffc27a', .9, 1.7])(stall(k, a, b, w))
@thing('ot_tower', 390, .5, [16, '#ffae74', 1.0, 3.2])
def tower(far):      # the dancers' tower: two decks in red and white cloth, lanterns all round, a tiled hat, strings of lanterns out to its posts
    m = M(150)
    for i in (-1, 1):
        for j in (-1, 1): m.rod((i * 1.9, 0, j * 1.9), (i * 1.5, 6.2, j * 1.5), .11, .09, 7, '#a83426')
    for y, r in ((1.6, 2.1), (3.4, 1.9)):
        m.box(0, y, 0, r * 2, .16, r * 2, WOOD2, glow=.2)
        for k in range(4):
            a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca); n = 8
            for i in range(n): x0, x1 = -r + 2 * r * i / n, -r + 2 * r * (i + 1) / n; m.quad(T(x1, y - .75, -r), T(x0, y - .75, -r), T(x0, y, -r), T(x1, y, -r), '#d8342a' if i % 2 else '#f8f2e6', .5, both=True)
            m.quad(T(r, y + .72, -r), T(-r, y + .72, -r), T(-r, y + .82, -r), T(r, y + .82, -r), '#b83a2a', .4, both=True)
            for i in range(5): c = T(-r + 2 * r * (i + .5) / 5, y - .98, -r - .12); lantern(m, *c, .19, RED if i % 2 else LAMP, far)
    m2 = 2.5
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca); m.add([T(m2, 6.1, -m2), T(-m2, 6.1, -m2), T(0, 7.9, 0)], [np.array(T(0, .75, -.6))] * 3, rgb(TILE), [0, 1, 2], .06, .3); m.add([T(m2, 6.08, -m2), T(-m2, 6.08, -m2), T(0, 6.3, 0)], [np.array(T(0, -1, 0))] * 3, rgb('#d8662e'), [0, 2, 1], .45)
        [lantern(m, *T(-m2 + 5 * (i + .5) / 6, 5.82, -m2 + .1), .2, LAMP if i % 2 else RED, far) for i in range(6)]
    m.ball(0, 8.1, 0, .22, '#ffe2a0', 7, glow=.9)
    for k in range(8):      # out to eight posts, 9 m off
        a = k * math.pi / 4 + .3927; c, q = math.cos(a), math.sin(a); R = 9.5; m.rod((c * R, 0, q * R), (c * R, 4.4, q * R), .06, .045, 5, '#d8c8a0'); n = 6 if not far else 3; w = lambda t: 7.4 + (4.3 - 7.4) * t - 1.5 * t * (1 - t)
        for i in range(n): t0, t1 = i / n, (i + 1) / n; m.rod((c * R * t0, w(t0), q * R * t0), (c * R * t1, w(t1), q * R * t1), .012, .012, 3, '#2a2624')
        for i in range(8): t = (i + .7) / 8.4; lantern(m, c * R * t, w(t) - .26, q * R * t, .19, (LAMP, RED, '#ffc8d8')[(i + k) % 3], True if far or i % 2 else False)
    return m
@thing('ot_post', 390, .4, [13, '#ffcb8c', .92, 3.0])
def post(far):      # the old town's lamp: a dark post, a little tiled hat, a paper box of light and a red lantern on its arm
    m = M(160); m.box(0, 0, 0, .34, .4, .34, STONE); m.box(0, .4, 0, .14, 2.5, .14, WOOD, glow=.04); m.box(0, 2.75, 0, .46, .62, .46, '#ffdc9c', glow=.95)
    if not far:
        for i in (-1, 1):
            for j in (-1, 1): m.box(i * .23, 2.72, j * .23, .05, .68, .05, WOOD)
        m.box(0, 3.04, 0, .49, .035, .49, WOOD)
    for k in range(4): a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, h, z: (x * ca + z * sa, h, -x * sa + z * ca); m.add([T(.45, 3.38, -.45), T(-.45, 3.38, -.45), T(0, 3.78, 0)], [np.array(T(0, .7, -.7))] * 3, rgb(TILE), [0, 1, 2], .05, .3); m.add([T(.45, 3.38, -.45), T(-.45, 3.38, -.45), T(0, 3.4, 0)], [(0, -1, 0)] * 3, rgb(WOOD), [0, 2, 1], .2)
    m.box(0, 2.45, -.3, .06, .06, .6, WOOD); lantern(m, 0, 2.12, -.55, .2, RED, far, 1.5); return m
def string(k):      # over the lane from eave to eave: lanterns, and small cloth pennants between them
    def f(far):
        m = M(170 + k); W = 6.0; w = lambda t: 7.3 - 4 * t * (1 - t) * .8; N_ = 10 if not far else 4
        for s in range(N_): a, b = s / N_, (s + 1) / N_; m.rod((-W + 2 * W * a, w(a), 0), (-W + 2 * W * b, w(b), 0), .012, .012, 3, '#2a2624')
        for i in range(9): t = (i + .5) / 9; lantern(m, -W + 2 * W * t, w(t) - .34, 0, .25, (LAMP, RED, '#ffd2dc')[(i + k) % 3], far)
        if not far:
            for i in range(10): t = max(.02, i / 9.0 * .96 + .02); x = -W + 2 * W * t; m.add([(x - .14, w(t) - .02, 0), (x + .14, w(t) - .02, 0), (x, w(t) - .42, 0)], [(0, 0, -1)] * 3, rgb(['#e8574a', '#f6f1e4', '#4a8ab0', '#f2c14a'][(i + k) % 4]), [0, 1, 2, 0, 2, 1], .3)
        return m
    return f
for k in range(3): thing(f'ot_string{k}', 330, 0, [11, '#ffb988', .5, 5.6])(string(k))
@thing('ot_lanterns', 380, .5, [13, '#ffc890', 1.0, 2.6])
def rack(far):      # a wall of paper lanterns in a red frame, at the way in
    m = M(180); W, H = 4.4, 5.0; [m.box(s * W / 2, 0, 0, .2, H + .3, .24, '#a83426', glow=.2) for s in (-1, 1)]; [m.box(0, y, 0, W, .1, .16, '#a83426', glow=.25) for y in np.linspace(1.0, H, 5)]
    for j in range(4):
        for i in range(7): lantern(m, -W / 2 + W * (i + .5) / 7, 1.55 + j * 1.0, 0, .27, RED if j == 1 and 1 < i < 5 else LAMP, far, 1.45)
    tiles(m, W + 1.0, -.75, H + .3, 0, H + .75, far); tiles(m, W + 1.0, .75, H + .3, 0, H + .75, far); m.box(0, H + .72, 0, W + 1.0, .2, .26, tint(TILE, 1.1), glow=.05); m.box(0, 0, 0, W + .4, .35, .7, STONE, glow=.1); return m


# ---------------------------------------------------------------------------------------------------------------- timber bamboo: a clump of stems, leaning to −z (over the road) at their tops
def bamboo(k, n, H, lean_=(2.2, 5.4)):
    def f(far):
        m = M(200 + k); R = m.R; G1, G2 = '#7d8a4c', '#5d6e3a'
        for i in range(n):
            a = R.uniform(0, 6.28); r = R.uniform(.15, 1.0); p = np.array([math.cos(a) * r, 0, math.sin(a) * r]); h = H * R.uniform(.82, 1.1); lean = np.array([R.uniform(-.5, .5), 0, -R.uniform(*lean_)]); rad = R.uniform(.05, .085); at = lambda t: p + np.array([0, h * t, 0]) * (1 - .13 * t ** 4) + lean * t ** 2.4
            col = G1 if R.random() < .6 else G2
            T_ = np.array([0, .05, .11, .18, .27, .38, .52, .7, 1]) if not far else np.array([0, .16, .5, 1]); lamp = lambda t: max(0, 1 - t / .34) ** 1.5; tone = lambda t: rgb(tint(col, 1.05 - .2 * t)) * (1 - .62 * lamp(t)) + rgb('#c4a865') * .62 * lamp(t)
            for t0, t1 in zip(T_, T_[1:]):      # (the ground lamps' light runs out evenly up the stem)
                q, N_ = len(m.K), 5 if not far else 3; m.rod(at(t0), at(t1), rad * (1 - .75 * t0), rad * (1 - .75 * t1), N_, col)
                for e in range(N_ * 2): t = t0 if e < N_ else t1; m.C[q + e] = tone(t); m.K[q + e] = (round(255 * (.035 + .27 * lamp(t))), 0, 0, 0)
            if not far:
                for y in np.arange(.7, 4.2, .8): t = y / h; c = at(t); m.lathe(*c, [(rad * 1.0, -.03), (rad * 1.18, 0), (rad * 1.0, .03)], 5, '#aeb184', .12)
            nl = 22 if not far else 10
            for j in range(nl):      # sprays of narrow leaves
                t = .42 + .58 * R.random() ** .8; c = at(t); a = R.uniform(0, 6.28); L = (1.35 if not far else 2.3) * (1.25 - .5 * t) * R.uniform(.7, 1.2); d = np.array([math.cos(a), -.18 - .3 * R.random(), math.sin(a)]); d /= np.linalg.norm(d); w = np.cross(d, [0, 1, 0]); w /= np.linalg.norm(w); base = c + d * .12; cc = tint(['#587a38', '#718f47', '#436431'][R.integers(3)], .8 + .35 * R.random()); gl = .05 + .10 * (1 - t)
                for q in range(3 if not far else 1):
                    o = base + d * L * .27 * q; wd = w * (.5 if q % 2 else -.5) * (.55 if not far else .0); e = o + d * L * .62 + wd * L + np.array([0, -.12 * L, 0]); b = w * (.075 if not far else .24) * L + np.array([0, .03, 0]); mid = (o + e) / 2; nn = np.cross(e - o, b); nn /= np.linalg.norm(nn) + 1e-9; nn = nn if nn[1] > 0 else -nn; m.add([o, mid + b, e, mid - b], [nn] * 4, rgb(cc), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], gl)
        return m
    return f
for k, (n, H) in enumerate(((4, 14.0), (4, 12.4), (5, 15.2))): thing(f'ot_take{k}', 300, 0)(bamboo(k, n, H))
for k, (n, H) in enumerate(((3, 14.6), (3, 13.4)), 3): thing(f'ot_take{k}', 300, 0)(bamboo(k, n, H, (6.2, 8.8)))      # (at the road's edge: bent right over it)
@thing('ot_moss', 150, 0)
def moss(far):      # the grove's floor, 5.4 m across: moss and dry leaves over the ground, ferns and shoots
    m = M(240); R = m.R; n = 9 if not far else 4; g = np.linspace(-2.7, 2.7, n + 1); H = {(i, j): (.10 + .16 * R.random()) * (0 if i in (0, n) or j in (0, n) else 1) + .05 for i in range(n + 1) for j in range(n + 1)}
    for i in range(n):
        for j in range(n): c = tint(['#4a5a2c', '#5a5a30', '#6b5a34', '#3f5228'][R.integers(4)], .8 + .4 * R.random()); m.quad((g[i], H[i, j + 1], g[j + 1]), (g[i + 1], H[i + 1, j + 1], g[j + 1]), (g[i + 1], H[i + 1, j], g[j]), (g[i], H[i, j], g[j]), c, .05)
    if far: return m
    for _ in range(46): x, z, a = R.uniform(-2.5, 2.5), R.uniform(-2.5, 2.5), R.uniform(0, 6.28); c, s = math.cos(a) * .13, math.sin(a) * .13; y = .27; m.quad((x - c, y, z - s), (x - s * .3, y + .03, z + c * .3), (x + c, y, z + s), (x + s * .3, y + .02, z - c * .3), ['#b59a52', '#9a7a3c', '#7f8a44'][R.integers(3)], .10, both=True)
    for _ in range(5):
        x, z = R.uniform(-2.2, 2.2), R.uniform(-2.2, 2.2)
        for k in range(8): a = k * .785 + R.uniform(-.2, .2); c, s = math.cos(a), math.sin(a); m.add([(x, .15, z), (x + c * .34 - s * .07, .5, z + s * .34 + c * .07), (x + c * .66, .34, z + s * .66), (x + c * .34 + s * .07, .5, z + s * .34 - c * .07)], [(0, 1, 0)] * 4, rgb(tint('#4f7a38', .8 + .4 * R.random())), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .07)
    return m
@thing('ot_thicket', 330, 0)
def thicket(far):      # the grove's back: stems close together, leaves from the ground up, nothing to be seen through it
    m = M(241); R = m.R
    for i in range(15 if not far else 7): x, z = R.uniform(-3, 3), R.uniform(-.9, .9); h = R.uniform(9, 13); m.rod((x, 0, z), (x + R.uniform(-.6, .6), h, z + R.uniform(-.5, .5)), .07, .03, 4 if not far else 3, tint('#4e5e30', .8 + .5 * R.random()))
    for i in range(230 if not far else 60):
        x, y, z = R.uniform(-3.3, 3.3), 12.5 * R.random() ** 1.05, R.uniform(-1.1, 1.1); a = R.uniform(0, 6.28); L = (1.0 if not far else 1.9) * R.uniform(.8, 1.4); c, s = math.cos(a) * L, math.sin(a) * L * .5; w = L * .2; n = np.array([0, .5, -.8])
        m.add([(x - c * .5, y, z - s * .5), (x - s * .2, y + w, z), (x + c * .5, y - .3 * L, z + s * .5), (x + s * .2, y - w, z)], [n] * 4, rgb(tint(['#3c5a2a', '#4c6c32', '#2f4a24'][R.integers(3)], .75 + .5 * R.random())), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .035 + .05 * max(0, 1 - y / 5))
    return m
@thing('ot_spot', 160, 0, [9, '#ffd792', .95, .3])
def spot(far):      # a lamp in the ground, looking up the stems
    m = M(220); m.lathe(0, 0, 0, [(.2, 0), (.18, .16), (.12, .2)], 8, '#2a2c28'); m.lathe(0, .2, 0, [(.12, 0), (.001, .01)], 8, '#fff0c4', 1); return m
@thing('ot_torii', 420, .5, [12, '#ffb27a', .8, 2.5])
def torii(far):      # a small shrine's red gate, lanterns under its beam
    m = M(230); c = '#c8402a'
    for s in (-1, 1): m.rod((s * 2.2, 0, 0), (s * 1.95, 5.2, 0), .22, .18, 10, c); m.K[-20:] = [(80, 0, 0, 0)] * 20; m.lathe(s * 2.2, 0, 0, [(.34, 0), (.32, .5), (.22, .55)], 10, '#2a2624')
    m.box(0, 4.0, 0, 5.2, .36, .22, c, glow=.32); m.box(0, 5.1, 0, 6.2, .4, .4, c, glow=.32); m.box(0, 5.5, 0, 6.7, .2, .55, '#2f3338', glow=.05); m.box(0, 4.36, -.02, .7, .74, .16, '#2a2624'); crest(m, 0, 4.73, -.12, .24, 0, '#f0cf7a', .6)
    [lantern(m, x, 3.6, 0, .2, LAMP, far) for x in (-1.3, -.45, .45, 1.3)]; return m


# ---------------------------------------------------------------------------------------------------------------- the clock gate: Ginza's clock house grown into a gate over the street, 20 m past the crowd's end: two stone piers,
# a great arch lit from within, a hall of tall windows across it, the tower with a clock on every side, a copper hat
GS, GT, COP = '#dccba8', '#c4b08c', '#5f8a7c'
@thing('tk_clockgate', 2400, 0, [44, '#ffdca8', 1.2])
def clockgate(far):
    m = M(300); X0, X1, D, SP, Y1 = 9.6, 15.4, 5.0, 5.2, 21.0; n = 18 if not far else 8      # the opening's half width, the piers' outer face, half the depth, where the arch springs, the cornice
    arc = [(-X0 * math.cos(t), SP + 7.6 * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)]
    for z in (-D, D):
        s = -1 if z < 0 else 1; F = lambda a, b, c, d, col, g: m.quad(*((b, a, d, c) if s < 0 else (a, b, c, d)), col, g)
        for q in (-1, 1): a, b = sorted((q * X0, q * X1)); F((a, 0, z), (b, 0, z), (b, Y1, z), (a, Y1, z), GS, .24)
        for (x0, y0), (x1, y1) in zip(arc, arc[1:]):
            F((x0, y0, z), (x1, y1, z), (x1, Y1, z), (x0, Y1, z), GS, .24); r = 1.13; p = lambda x, y, k: (x * k, SP + (y - SP) * k, z + s * .22); F(p(x0, y0, 1), p(x1, y1, 1), p(x1, y1, r), p(x0, y0, r), GT, .42)
        if not far:      # the arch's edge in small lamps
            for x, y in [arc[i] for i in range(0, n + 1)]: m.ball(x * 1.06, SP + (y - SP) * 1.06, z + s * .32, .2, '#ffeec4', 6, glow=1)
        for y0, y1, w, cols in ((14.0, 18.6, 1.5, 9),):      # the hall's windows over the arch
            for i in range(cols):
                x = -13.2 + 26.4 * i / (cols - 1); g = .7 + .25 * m.R.random(); F((x - w / 2, y0, z + s * .05), (x + w / 2, y0, z + s * .05), (x + w / 2, y1, z + s * .05), (x - w / 2, y1, z + s * .05), '#ffd79c', g)
                if not far: [m.box(x + e, y0, z + s * .08, .1, y1 - y0, .1, '#2b2a28') for e in (-w / 2, 0, w / 2)]; m.box(x, y0 + 3.0, z + s * .08, w, .1, .1, '#2b2a28'); m.box(x, y1, z + s * .14, w + .6, .4, .3, GT, glow=.3); m.box(x, y0 - .3, z + s * .14, w + .4, .3, .4, GT, glow=.3)
        for q in (-1, 1):
            x = q * 12.5
            for y0, y1 in ((1.4, 5.0), (6.6, 9.4), (10.4, 12.6)): F((x - 1.5, y0, z + s * .05), (x + 1.5, y0, z + s * .05), (x + 1.5, y1, z + s * .05), (x - 1.5, y1, z + s * .05), '#ffe3b4', .9 if y0 < 2 else .7); [m.box(x + e, y0, z + s * .08, .12, y1 - y0, .1, '#2b2a28') for e in ((-1.5, -.5, .5, 1.5) if not far else (-1.5, 1.5))]
            for e in (-2.7, 2.7): m.box(x + e, 0, z + s * .1, .5, Y1, .4, GT, glow=.3)
    for q in (-1, 1):
        for x, o in ((q * X0, -q), (q * X1, q)): m.quad((x, 0, -D), (x, 0, D), (x, SP if o == -q else Y1, D), (x, SP if o == -q else Y1, -D), GS, .30 if o == -q else .2, both=True)
        if not far: [m.quad((q * (X0 - .05), 1.4, z - .8), (q * (X0 - .05), 1.4, z + .8), (q * (X0 - .05), 4.4, z + .8), (q * (X0 - .05), 4.4, z - .8), '#ffe3b4', .8, both=True) for z in (-2.6, 0, 2.6)]
    for (x0, y0), (x1, y1) in zip(arc, arc[1:]): m.quad((x0, y0, -D), (x0, y0, D), (x1, y1, D), (x1, y1, -D), '#e8d3a8', .46, both=True)      # (the vault)
    if not far:
        for z in (-3, 0, 3): lantern(m, 0, SP + 6.2, z, .5, '#ffe6b8')
    for y, h, d, g in ((13.0, .5, .3, .3), (19.6, .5, .3, .3), (20.1, 1.1, 1.0, .34), (21.2, 1.0, .3, .3)): m.box(0, y, 0, 2 * (X1 + d), h, 2 * (D + d), GT, glow=g)
    if not far:
        for i in range(27): m.box(-15.6 + 31.2 * i / 26, 19.7, -D - .75, .35, .4, .5, '#fff0d0', glow=1)
    sq = lambda r, y, h, col, g: m.box(0, y, 0, 2 * r, h, 2 * r, col, glow=g); Y = 22.2; sq(6.6, Y, 2.0, GS, .3); sq(7.0, Y + 2.0, .7, GT, .34); sq(5.7, Y + 2.7, 13.0, GS, .36); sq(6.5, Y + 15.7, .9, GT, .36)
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.box(i * 5.7, Y + 2.7, j * 5.7, 1.1, 13.0, 1.1, GT, glow=.34); m.lathe(i * 5.9, Y + 16.6, j * 5.9, [(.55, 0), (.4, .7), (.46, .9), (.03, 2.4)], 8, GT, .4)
    cy = Y + 9.4; s = 32 if not far else 14
    for k in range(4):
        a = k * math.pi / 2; ca, sa = round(math.cos(a)), round(math.sin(a)); T = lambda x, y, z: (x * ca + z * sa, y, -x * sa + z * ca); z = -5.76
        for R, dz, col, g in ((4.7, 0, '#9a7638', .5), (4.3, .06, '#fff6e2', 1)):
            for i in range(s): t, u = i / s * 6.28319, (i + 1) / s * 6.28319; m.add([T(0, cy, z - dz), T(math.cos(t) * R, cy + math.sin(t) * R, z - dz), T(math.cos(u) * R, cy + math.sin(u) * R, z - dz)], [T(0, 0, -1)] * 3, rgb(col), [0, 1, 2, 0, 2, 1], g)
        z -= .12
        for i in range(12): t = i / 12 * 6.28319; r0, r1, w = (3.2 if i % 3 == 0 else 3.55), 4.0, (.2 if i % 3 == 0 else .1); c, q = math.cos(t), math.sin(t); m.quad(T(c * r0 - q * w, cy + q * r0 + c * w, z), T(c * r0 + q * w, cy + q * r0 - c * w, z), T(c * r1 + q * w, cy + q * r1 - c * w, z), T(c * r1 - q * w, cy + q * r1 + c * w, z), '#2a2622', .02, both=True)
        for t, L, w in ((math.radians(90 + 22), 2.3, .24), (math.radians(90 - 60), 3.4, .16)): c, q = math.cos(t), math.sin(t); m.quad(T(-q * w, cy + c * w, z - .04), T(q * w, cy - c * w, z - .04), T(c * L + q * w * .4, cy + q * L - c * w * .4, z - .04), T(c * L - q * w * .4, cy + q * L + c * w * .4, z - .04), '#1f1c1a', .02, both=True)
    z = Y + 16.6; m.lathe(0, z, 0, [(6.6, 0), (6.0, 1.2), (4.2, 2.0), (3.9, 3.8), (4.1, 4.0), (3.2, 5.4), (1.5, 6.5), (.5, 7.2), (.4, 8.8), (.02, 11.5)], 10 if far else 20, COP, .24); m.ball(0, z + 8.9, 0, .55, '#ffe2a0', 8, glow=1)
    return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    d = {'format': T['format'], 'note': "Tokyo's old town and bamboo: tools/tokyo/oldtown_kit.py", 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; out = P('models/tokyo/oldtown.json'); json.dump(d, open(out, 'w'), separators=(',', ':'))
    from pack_kit import pack
    pack(out); b = open(out, 'rb').read(); print(len(A), 'things,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
