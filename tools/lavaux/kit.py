#!/usr/bin/env python3
"""[lavaux treatment, 24 Dec 2026] What stands along Lake Geneva, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py): the quays' flowered balustrade and lamps, tall palms, flower
beds, a bandstand, Montreux's iron market hall, a little harbour, swans; the winegrowers' rack train, a table with glasses, barrels and crates; the castle on the shore below the vines and the striped tower at Ouchy.
  python3 tools/lavaux/kit.py [-v]      → models/lavaux/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import face, tbox, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
STONE, STONE2, IRON, WHITE, TILE, WOOD, DKWOOD, WARM, LEAF, SOIL = '#c9c2ae', '#aca48f', '#2c3a38', '#f3f0e6', '#a4573d', '#9a6b42', '#5b3f28', '#ffdca2', '#4f7434', '#5d4a38'
FLOWERS = ['#d8263a', '#ee6f94', '#f7f2ea', '#f0b52c', '#c2336e', '#8a5fc0']
def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
def blooms(m, x0, x1, z0, z1, y, n, cols, far, r=.13):      # a bed of flowers: leaves below, heads above, each a small ball
    n = n if not far else max(3, n // 5); k = 1 if not far else 2.0; m.box((x0 + x1) / 2, y - .1, (z0 + z1) / 2, x1 - x0, .22, z1 - z0, LEAF)
    for i in range(n): a, b = m.R.random(), m.R.random(); m.ball(x0 + (x1 - x0) * a, y + .16 + .12 * m.R.random(), z0 + (z1 - z0) * b, r * k * (.8 + .5 * m.R.random()), cols[int(m.R.random() * len(cols))] if m.R.random() < .74 else tint(LEAF, 1.2), 5 if not far else 4)


# ---------------------------------------------------------------------------------------------------------------- the quays
@thing('balustre', 280, 0)
def balustre(far):      # 6 m of the quay's rail: a stone kerb, two posts with an urn, iron between, a box of flowers on the water's side
    m = M(1); m.box(0, -1.6, 0, 6.04, 1.85, .5, STONE); m.box(-3 + .22, .25, 0, .44, .95, .44, STONE); m.box(-3 + .22, 1.2, 0, .56, .12, .56, tint(STONE, 1.06))
    for y in (.42, 1.08): m.box(.2, y, 0, 5.56, .05, .06, IRON)
    if not far:
        for i in range(27): m.box(-2.4 + i * .2, .42, 0, .028, .66, .028, IRON)
    else: m.quad((2.9, .44, 0), (-2.5, .44, 0), (-2.5, 1.06, 0), (2.9, 1.06, 0), '#7d8a86', both=True) if False else [m.box(-2.2 + i * .75, .42, 0, .06, .66, .03, IRON) for i in range(8)]
    m.box(.2, 1.02, .22, 5.1, .2, .26, '#7a5a40'); blooms(m, -2.35, 2.75, .10, .36, 1.24, 44, FLOWERS[:3], far); return m
@thing('quailampe', 300, .4, [17, '#ffd9a2', 1, 4.3])
def quailampe(far):      # a cast post with three frosted globes
    m = M(2); s = 9 if not far else 5; m.lathe(0, 0, 0, [(.26, 0), (.26, .16), (.17, .26), (.13, .9), (.085, 1.05), (.06, 3.7), (.11, 3.8), (.05, 4.5)], s, IRON); m.ball(0, 4.75, 0, .25, '#fff0d2', s, .95)
    for q in (-1, 1): m.rod((0, 3.55, 0), (q * .62, 3.85, 0), .035, .03, 4, IRON); m.ball(q * .62, 4.08, 0, .21, '#fff0d2', s, .95)
    m.lathe(0, 2.62, 0, [(.08, 0), (.30, .2)], 8 if not far else 5, '#5d4a38'); leafy(m, 0, 2.92, 0, .40, .26, 120 if not far else 12, far, FLOWERS[:3])
    return m
def leafy(m, x, y, z, r, h, n, far, heads=(), base='#4f7436'):      # a rounded bush of small leaves, flowers among them
    k = 1 if not far else 2.6; m.lathe(x, y - h, z, [(.02, 0), (r * .72, h * .5), (r * .78, h), (r * .5, h * 1.6), (.02, h * 1.9)], 7 if not far else 5, tint(base, .7))
    for i in range(n):
        v = m.R.normal(size=3); v /= np.linalg.norm(v); c = np.array([x, y, z]) + v * [r, h, r] * (.86 + .2 * m.R.random()); u = np.cross(v, m.R.normal(size=3)); u /= np.linalg.norm(u); w = np.cross(v, u); f = heads and i % 3 == 0; s = (.055 if f else .075) * k * (r / .4) ** .5; col = rgb(heads[i // 3 % len(heads)]) if f else rgb(base) * (.75 + .6 * m.R.random())
        m.add([c - u * s, c - w * s, c + u * s, c + w * s], [v] * 4, col, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
def palm(m, x, z, h, far, seed=0):
    s = 7 if not far else 5; m.lathe(x, 0, z, [(.24, 0), (.17, h * .3), (.15, h * .9), (.22, h * .97), (.05, h)], s, '#8a7256'); n = 17 if not far else 9
    for i in range(n):
        a = i * 2.39996 + seed; up = .75 - 1.35 * (i / n); L = 2.0 + .35 * math.sin(i * 3.1); d = np.array([math.cos(a), 0, math.sin(a)]); q = np.array([-d[2], 0, d[0]]); p = np.array([x, h, z]); prev = None; k = 4 if not far else 2
        for j in range(k + 1):
            t = j / k; c = p + d * L * t * (1 - .12 * t) + np.array([0, up * t * 1.2 - 1.7 * t * t, 0]); w = .40 * math.sin(math.pi * min(1, .12 + t * .9)) + .02; row = (c - q * w, c + np.array([0, .13, 0]), c + q * w)
            if prev: g = tint('#55762f', .82 + .4 * t); m.quad(prev[0], row[0], row[1], prev[1], g, both=True); m.quad(prev[1], row[1], row[2], prev[2], tint(g, .9), both=True)
            prev = row
@thing('palmier', 330, .35)
def palmier(far): m = M(3); palm(m, 0, 0, 5.4, far); blooms(m, -.85, .85, -.85, .85, .14, 34, FLOWERS[1:4], far); m.lathe(0, -.05, 0, [(1.15, 0), (1.15, .22), (1.0, .24)], 12 if not far else 7, STONE); return m
@thing('palmier2', 330, .35)
def palmier2(far): m = M(4); palm(m, -.3, 0, 6.6, far, 1); palm(m, .7, .4, 4.4, far, 2.2); return m
@thing('massif', 160, 0)
def massif(far):      # a long flower bed in a stone rim, in bands of one colour
    m = M(5); m.box(0, -.3, 0, 5.2, .52, 1.7, STONE); [blooms(m, -2.45, 2.45, -.7 + i * .47, -.27 + i * .47, .3, 34, [FLOWERS[k]], far, .12) for i, k in enumerate((0, 2, 3))]; return m
@thing('massif2', 160, 0)
def massif2(far): m = M(6); m.lathe(0, -.3, 0, [(1.9, 0), (1.9, .5), (1.7, .52)], 16 if not far else 8, STONE); blooms(m, -1.25, 1.25, -1.25, 1.25, .3, 90, [FLOWERS[5], FLOWERS[1], FLOWERS[2]], far, .13); [leafy(m, 0, y, 0, r, h, 90 if not far else 9, far, (), '#44692f') for y, r, h in ((.9, .62, .55), (1.75, .48, .5), (2.45, .30, .42))]; return m
@thing('bancquai', 130, .7)
def bancquai(far):      # a green slatted bench looking at the water (its front −z)
    m = M(7); [m.box(0, .42, -.18 + i * .13, 1.9, .035, .1, '#2f6b4a') for i in range(4)]; [m.box(0, .62 + i * .14, .30 + i * .03, 1.9, .1, .035, '#2f6b4a') for i in range(3)]; [m.box(q * .8, 0, .05, .06, .44, .5, IRON) or m.box(q * .8, .42, .3, .05, .55, .05, IRON) for q in (-1, 1)]; return m
@thing('kiosque', 420, .8, [15, '#ffdca8', .8, 3.4])
def kiosque(far):      # a bandstand: eight thin columns, a domed zinc roof, bulbs under its edge
    m = M(8); s = 8; m.lathe(0, 0, 0, [(3.7, 0), (3.7, .75), (3.6, .8), (.01, .8)], s * 2 if not far else 8, STONE)
    for i in range(8):
        a = (i + .5) * math.pi / 4; x, z = 3.3 * math.cos(a), 3.3 * math.sin(a); m.rod((x, .8, z), (x, 4.0, z), .07, .06, 6 if not far else 4, WHITE); b = (i + 1.5) * math.pi / 4; u, v = 3.3 * math.cos(b), 3.3 * math.sin(b)
        if i != 5: [m.rod((x, h, z), (u, h, v), .03, .03, 4, IRON) for h in (1.0, 1.75)]
        if not far: [m.ball(x + (u - x) * t, 3.86, z + (v - z) * t, .06, '#ffe2ae', 5, 1) for t in (.2, .4, .6, .8)]
    m.lathe(0, 3.95, 0, [(3.9, 0), (3.95, .22), (3.1, .75), (1.7, 1.25), (1.1, 1.4), (1.0, 2.0), (.6, 2.5), (.06, 2.8), (.03, 3.7)], 16 if not far else 8, '#6f8f88'); m.lathe(0, 3.93, 0, [(3.9, 0), (.01, .05)], 8, WHITE); return m
@thing('halle', 700, 0, [30, '#ffd7a0', .8, 5])
def halle(far):      # the market hall: iron and glass, 30 × 14 m, open all round
    m = M(9); G = '#3f5f56'; W, D, H = 30, 14, 5.4
    for i in range(7):
        x = -W / 2 + W * i / 6
        for z in (-D / 2, D / 2): m.lathe(x, 0, z, [(.26, 0), (.26, .5), (.14, .6), (.12, H - .5), (.26, H)], 8 if not far else 4, G)
        if not far and i < 6:
            for z in (-D / 2, D / 2): p = [(x + 5 * t, H - .1 - 1.0 * (1 - math.sqrt(max(0, 1 - (2 * t - 1) ** 2))), z) for t in np.linspace(0, 1, 9)]; [m.rod(a, b, .05, .05, 4, G) for a, b in zip(p, p[1:])]
    for z in (-D / 2, D / 2): m.box(0, H, z, W + .6, .5, .35, G)
    for x in (-W / 2, W / 2): m.box(x, H, 0, .35, .5, D, G)
    for y0, y1, a, b, col in ((H + .5, H + 2.4, D / 2 + .9, 3.0, '#8f9f9c'), (H + 3.5, H + 5.0, 3.4, 0, '#8f9f9c')):
        for q in (-1, 1): m.quad((-W / 2 - .6, y0, q * a), (-W / 2 - .6, y1, q * b), (W / 2 + .6, y1, q * b), (W / 2 + .6, y0, q * a), col, both=True)
    for q in (-1, 1): m.box(0, H + 2.3, q * 3.0, W, 1.3, .12, '#dfeae6', glow=.25, gloss=.6); [m.box(-W / 2 + W * i / 20, H + 2.3, q * 3.07, .08, 1.3, .06, G) for i in range(21)] if not far else None
    for x, s in ((-W / 2, -1), (W / 2, 1)): m.add([(x, H + .5, -D / 2 - .5), (x, H + .5, D / 2 + .5), (x, H + 2.4, 3), (x, H + 3.6, 3), (x, H + 5, 0), (x, H + 3.6, -3), (x, H + 2.4, -3)], [(s, 0, 0)] * 7, rgb('#cfdcd6'), [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6] + [0, 2, 1, 0, 3, 2, 0, 4, 3, 0, 5, 4, 0, 6, 5], .15, .4)
    R = m.R
    for i in range(10):      # the stalls under it
        x, z = -12 + (i % 5) * 6, (-3.6, 3.6)[i // 5]; m.box(x, 0, z, 3.4, .85, 1.3, WOOD); m.quad((x - 1.9, 2.7, z - 1.2), (x - 1.9, 3.0, z + 1.1), (x + 1.9, 3.0, z + 1.1), (x + 1.9, 2.7, z - 1.2), ('#d8263a', '#f3efe4', '#2f7a55', '#e9b23a')[i % 4], both=True); [m.rod((x + a * 1.8, 0, z + b), (x + a * 1.8, 2.85, z + b), .03, .03, 4, WHITE) for a in (-1, 1) for b in (-1.1, 1.0)]
        if not far: [m.ball(x - 1.5 + k * .34, .95, z - .3 + .4 * (k % 2), .15, ('#d8432a', '#e9a92c', '#6f9a3a', '#7a2f4a', '#f0e0b0')[int(R.random() * 5)], 6) for k in range(10)]
    return m
@thing('etal', 150, .9)
def etal(far):      # a market stall in the open: cheese, fruit, flowers
    m = M(10); m.box(0, 0, 0, 2.8, .85, 1.1, WOOD); [m.rod((a * 1.5, 0, b), (a * 1.5, 2.5 - .3 * (b < 0), b), .03, .03, 4, WHITE) for a in (-1, 1) for b in (-.95, .8)]
    for i in range(6): x0, x1 = -1.65 + i * .55, -1.65 + (i + 1) * .55; m.quad((x0, 2.2, -1.25), (x0, 2.62, .95), (x1, 2.62, .95), (x1, 2.2, -1.25), '#d8263a' if i % 2 else WHITE, both=True)
    if not far: [m.ball(-1.2 + (k % 8) * .34, .95, -.3 + .32 * (k // 8), .14, FLOWERS[k % 6] if k > 11 else ('#d8432a', '#e9a92c', '#e8d28a', '#7a2f4a')[k % 4], 6) for k in range(20)]
    return m
@thing('parasols', 170, .8, [9, '#ffd6a0', .5, 2.2])
def parasols(far):      # three café tables under cream parasols
    m = M(11)
    for x, z in ((-2.2, .2), (0, -.3), (2.2, .2)):
        m.lathe(x, 0, z, [(.26, 0), (.03, .06), (.03, .72), (.36, .73), (.36, .76), (.01, .76)], 8 if not far else 5, '#d8d4c8'); m.rod((x, .7, z), (x, 2.5, z), .025, .025, 4, WOOD); m.lathe(x, 2.15, z, [(1.35, 0), (.05, .5), (.02, .6)], 8, '#f1e7cf'); m.lathe(x, 2.13, z, [(1.35, 0), (.05, .46)], 8, '#cfc3a6')
        for a in (.4, 2.5, 4.6): u, v = x + .75 * math.cos(a), z + .75 * math.sin(a); m.box(u, .42, v, .38, .05, .38, '#7d3a2c', yaw=-a); [m.rod((u + i * .15, 0, v + j * .15), (u + i * .15, .42, v + j * .15), .014, .014, 3, IRON) for i in (-1, 1) for j in (-1, 1)] if not far else None; m.box(u + .17 * math.cos(a), .45, v + .17 * math.sin(a), .05, .42, .36, '#7d3a2c', yaw=-a)
    return m
def boat(m, x, z, L, col, far, yaw=0, mast=0):
    c, s = math.cos(yaw), math.sin(yaw); T = lambda a, b, h: (x + a * c + b * s, h, z - a * s + b * c); W = L * .17; n = 6 if not far else 3; prev = None
    for i in range(n + 1):
        t = i / n; w = W * math.sin(math.pi * min(1, .28 + t * .72)) if t < 1 else .02; a = -L / 2 + L * t; row = [T(a, -w, .55 + .25 * t * t), T(a, -w * .6, -.15), T(a, w * .6, -.15), T(a, w, .55 + .25 * t * t)]
        if prev: m.quad(prev[1], row[1], row[0], prev[0], col, gloss=.4, both=True); m.quad(prev[3], row[3], row[2], prev[2], col, gloss=.4, both=True); m.quad(prev[0], row[0], row[3], prev[3], '#c79a63', both=True)
        prev = row
    m.quad(T(-L / 2, W * .77, .55), T(-L / 2, -W * .77, .55), T(-L / 2, -W * .5, -.15), T(-L / 2, W * .5, -.15), tint(col, .85), both=True); m.box(*T(L * .05, 0, .6), L * .3, .45, W * 1.1, WHITE, yaw=yaw, gloss=.3)
    if mast: p = T(L * .08, 0, .6); m.rod(p, (p[0], mast, p[2]), .05, .03, 4, '#d8d4c8'); q = T(-L * .4, 0, 1.4); m.rod((p[0], 1.45, p[2]), q, .09, .07, 5, '#f0ebdc')
@thing('port', 600, 0)
def port(far):      # a small harbour, its water at y 0: two jetties, boats at their moorings, a stone mole with a green light
    m = M(12); H = ['#f3f0e6', '#2b4f7a', '#f3f0e6', '#7a2f2c', '#f3f0e6', '#2f6a55']
    for x in (-13, 13): m.box(x, .5, 2, 2.0, .18, 26, '#a08a6c'); [m.rod((x + q, -2, z), (x + q, 1.4, z), .12, .12, 5, DKWOOD) for q in (-1, 1) for z in range(-10, 15, 6)]
    k = 0
    for x, sd in ((-13, -1), (-13, 1), (13, -1), (13, 1)):
        for z in (-8, -3.6, .8, 5.2, 9.6): boat(m, x + sd * 4.6, z, 6 + (k % 3), H[k % 6], far, 0 if sd > 0 else math.pi, 0 if k % 3 == 2 else 8 + (k % 4)); k += 1
    m.box(0, -2, 20, 52, 3.4, 3.4, '#a39b88'); m.box(0, 1.4, 21.2, 52, .7, .7, '#bdb5a2'); m.lathe(25, 1.4, 20, [(.7, 0), (.5, 3.2), (.75, 3.3), (.75, 3.5), (.35, 3.6)], 10 if not far else 6, WHITE); m.ball(25, 5.4, 20, .35, '#7af0a0', 7, 1); return m
@thing('cygnes', 190, 0)
def cygnes(far):      # swans, their water at y 0
    m = M(13)
    for x, z, a, k in ((0, 0, .3, 1), (2.4, 1.1, .9, .95), (-1.9, 1.7, -.2, 1.05), (4.2, -1.0, .5, .9), (1.2, 3.2, 1.4, 1)):
        c, s = math.cos(a), math.sin(a); s6 = 8 if not far else 5; m.ball(x, .22 * k, z, .42 * k, WHITE, s6, sy=.62); m.ball(x - .3 * c * k, .34 * k, z + .3 * s * k, .30 * k, WHITE, s6, sy=.7); p = [(x + (.3 + .16 * math.sin(t * 2.6)) * c * k, (.25 + .85 * t) * k, z - (.3 + .16 * math.sin(t * 2.6)) * s * k) for t in np.linspace(0, 1, 6 if not far else 3)]; [m.rod(u, v, .065 * k, .055 * k, 5, WHITE) for u, v in zip(p, p[1:])]; h = p[-1]; m.ball(h[0] + .05 * c, h[1] + .02, h[2] - .05 * s, .095 * k, WHITE, 6); m.rod((h[0] + .1 * c, h[1], h[2] - .1 * s), (h[0] + .27 * c, h[1] - .06, h[2] - .27 * s), .035, .012, 4, '#e8742a')
    return m
@thing('mat', 330, .2)
def mat(far):      # a white flagpole with a long banner: the canton's white and green, or the federal cross
    m = M(14); m.lathe(0, 0, 0, [(.12, 0), (.06, 9.4), (.1, 9.45), (.02, 9.7)], 6, WHITE); n = 6 if not far else 3
    for i in range(n):
        a, b = 9.1 - 4.8 * i / n, 9.1 - 4.8 * (i + 1) / n; w = lambda y: .10 * math.sin(y * 2.1)
        m.quad((-1.45, b, w(b)), (-1.45, a, w(a)), (-.77, a, w(a) * .5), (-.77, b, w(b) * .5), WHITE, both=True); m.quad((-.77, b, w(b) * .5), (-.77, a, w(a) * .5), (-.09, a, 0), (-.09, b, 0), '#2f8a4a', both=True)
    return m
@thing('match', 330, .2)
def match(far):
    m = M(15); m.lathe(0, 0, 0, [(.12, 0), (.06, 9.4), (.1, 9.45), (.02, 9.7)], 6, WHITE); m.quad((-2.5, 6.8, .1), (-2.5, 9.2, .1), (-.09, 9.2, 0), (-.09, 6.8, 0), '#d8232a', both=True)
    for q in (-.05, .12): z = .05 + q; m.quad((-1.52, 7.3, z), (-1.52, 8.7, z), (-1.08, 8.7, z), (-1.08, 7.3, z), WHITE, both=True); m.quad((-2.0, 7.78, z), (-2.0, 8.22, z), (-.6, 8.22, z), (-.6, 7.78, z), WHITE, both=True)
    return m


@thing('haie', 170, 0)
def haie(far):      # 5 m of a clipped hedge behind a low wall
    m = M(16); m.box(0, -.8, 0, 5.02, 1.45, .4, STONE); m.box(0, .65, 0, 5.02, .1, .5, tint(STONE, 1.06)); m.box(0, .2, .55, 5.04, 1.42, .74, '#40602a'); R = m.R
    for i in range(330 if not far else 26):      # its leaves: small quads all over the front and the top
        k = 1 if not far else 3.2; x = -2.5 + 5 * R.random(); top = R.random() < .36; y, z = (1.63 + .05 * R.random(), .18 + .74 * R.random()) if top else (.72 + .93 * R.random(), .17 - .05 * R.random()); n = np.array([R.random() - .5, 1.2 if top else .35, -.3 if top else -1.2]); n /= np.linalg.norm(n); u = np.cross(n, [R.random() - .5, .3, R.random() - .5]); u /= np.linalg.norm(u); v = np.cross(n, u); c = np.array([x, y, z]); s = .10 * k * (.7 + .6 * R.random())
        m.add([c - u * s, c - v * s * .7, c + u * s, c + v * s * .7], [n] * 4, rgb('#55773a') * (.72 + .55 * R.random()), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('haiefleurie', 170, 0)
def haiefleurie(far): m = haie(far); [m.ball(-2.4 + 4.8 * m.R.random(), .85 + .85 * m.R.random(), .13, .06 if not far else .10, FLOWERS[1 + i % 2], 4) for i in range(70 if not far else 10)]; return m
@thing('grille', 170, 0)
def grille(far):      # 5 m of iron railing on a low wall, box balls behind it
    m = M(18); m.box(0, -.8, 0, 5.02, 1.45, .4, STONE); m.box(0, .65, 0, 5.02, .1, .5, tint(STONE, 1.06)); [m.box(0, y, 0, 5.0, .045, .045, IRON) for y in (.92, 1.62)]; [m.box(-2.4 + i * .2, .75, 0, .026, 1.05, .026, IRON) for i in range(25)] if not far else [m.box(-2.2 + i * .75, .75, 0, .05, 1.0, .03, IRON) for i in range(7)]
    leafy(m, -1.3, 1.0, .95, .62, .6, 110 if not far else 9, far, (), '#44692f'); leafy(m, 1.2, .95, 1.0, .5, .5, 90 if not far else 8, far, FLOWERS[1:3]); return m
@thing('portail', 170, .3)
def portail(far):      # two gate piers with a ball, an iron gate
    m = M(17); [m.box(q * 1.6, -.6, 0, .5, 2.5, .5, STONE) or m.box(q * 1.6, 1.9, 0, .64, .12, .64, tint(STONE, 1.06)) or m.ball(q * 1.6, 2.24, 0, .22, STONE, 8 if not far else 5) for q in (-1, 1)]; [m.box(-1.25 + i * .22, .1, 0, .03, 1.5 - .25 * abs(math.sin(i * .285)), .03, IRON) for i in range(12 if not far else 0)]; [m.box(0, y, 0, 2.7, .05, .05, IRON) for y in (.2, 1.3)]; return m


# ---------------------------------------------------------------------------------------------------------------- the vines
def cremaillere(far, t):      # the winegrowers' rack train climbing its rail (t up for one along, towards +z): an engine with a rider, two trucks of crates
    m = M(20); up = lambda z: z * t
    m.rod((0, up(-4) + .5, -4), (0, up(22) + .5, 22), .055, .055, 4, '#8c9296'); [m.rod((0, up(z) - .8, z), (0, up(z) + .5, z), .035, .035, 4, '#7d8286') for z in np.arange(-4, 22.1, 2.0 if not far else 4.0)]
    def truck(z, col, load): y = up(z) + .62; L = 1.8; p = lambda a, b, h: (a, up(z + b) + .62 + h, z + b); [m.quad(p(q * .5, -L / 2, 0), p(q * .5, -L / 2, .5), p(q * .5, L / 2, .5), p(q * .5, L / 2, 0), col, both=True) for q in (-1, 1)]; m.quad(p(-.5, -L / 2, 0), p(-.5, L / 2, 0), p(.5, L / 2, 0), p(.5, -L / 2, 0), tint(col, .7), both=True); [m.quad(p(-.5, b, 0), p(-.5, b, .5), p(.5, b, .5), p(.5, b, 0), col, both=True) for b in (-L / 2, L / 2)]; [m.box(a, up(z + b) + .66, z + b, .44, .42, .62, '#e9c23a' if (i + int(z)) % 2 else '#d8432a') for i, (a, b) in enumerate(((-.24, -.45), (.24, -.45), (-.24, .35), (.24, .35)))] if load else None
    truck(1.0, '#c8ccce', 1); truck(3.4, '#c8ccce', 1); y = up(-1.3) + .6; m.box(0, y, -1.3, .75, .7, 1.4, '#c0322c', gloss=.3); m.box(0, y + .7, -1.0, .5, .1, .5, '#23282b'); m.box(0, y + .8, -.95, .42, .62, .28, '#3a5f8a'); m.ball(0, y + 1.6, -.95, .14, '#e6b98c', 7); m.lathe(0, y + 1.66, -.95, [(.26, 0), (.15, .03), (.13, .14), (.01, .16)], 8, '#e2cf9a'); [m.rod((q * .2, y + 1.3, -.95), (q * .26, y + .95, -1.45), .05, .045, 4, '#3a5f8a') for q in (-1, 1)]; return m
thing('cremaillere', 420, 0)(lambda far: cremaillere(far, .30)); thing('cremaillere2', 420, 0)(lambda far: cremaillere(far, .54))      # (gentle and steep: the slopes at km 12.3 and 18.3)
def person(m, x, z, shirt, yaw, hat=1, up=0):
    c, s = math.cos(yaw), math.sin(yaw); [m.rod((x + q * .1 * c, up, z - q * .1 * s), (x + q * .09 * c, up + .85, z - q * .09 * s), .07, .085, 5, '#3f4a5a') for q in (-1, 1)]; m.lathe(x, up + .8, z, [(.15, 0), (.17, .3), (.2, .55), (.08, .66)], 7, shirt); m.ball(x, up + 1.6, z, .125, '#e6b98c', 7)
    if hat: m.lathe(x, up + 1.65, z, [(.27, 0), (.14, .03), (.12, .13), (.01, .15)], 8, '#e2cf9a')
    [m.rod((x + q * .2 * c, up + 1.32, z - q * .2 * s), (x + q * .2 * c - .32 * s, up + 1.05, z - q * .2 * s - .32 * c), .045, .04, 4, shirt) for q in (-1, 1)]
@thing('tablevin', 190, .8)
def tablevin(far):      # a winegrower's table at the roadside: a white cloth, bottles and glasses, two barrels, a parasol, two people pouring
    m = M(21); m.box(0, .02, 0, 2.6, .76, .9, '#f4f0e4'); m.rod((1.6, 0, .5), (1.6, 2.7, .5), .035, .03, 5, WOOD); m.lathe(1.6, 2.25, .5, [(1.7, 0), (.06, .65), (.02, .75)], 10 if not far else 6, '#e9d9a8'); m.lathe(1.6, 2.23, .5, [(1.7, 0), (.06, .6)], 10 if not far else 6, '#c9b888')
    for x in (-2.0, -2.8): m.lathe(x, 0, .3, [(.27, 0), (.35, .3), (.35, .62), (.27, .92), (.01, .92)], 12 if not far else 7, WOOD); [m.lathe(x, h, .3, [(r, 0), (r, .06)], 12 if not far else 7, IRON) for h, r in ((.14, .325), (.68, .345))]
    if not far:
        for i in range(5): m.lathe(-1.0 + i * .22, .78, .1, [(.04, 0), (.04, .2), (.014, .27), (.014, .33)], 6, ('#4a6a2c', '#6a7a3a')[i % 2], gloss=.6)
        for i in range(7): m.lathe(.2 + (i % 4) * .26, .78, -.22 + .3 * (i // 4), [(.045, 0), (.008, .01), (.008, .09), (.04, .12), (.045, .2)], 6, '#f0dc8a', gloss=.6)
    return m
@thing('vendange', 170, .7)
def vendange(far):      # crates of grapes by the wall, a back-basket, a picker
    m = M(22); [m.box(-1.2 + (i % 3) * .72, .38 * (i // 3), .2, .62, .34, .42, ('#e9c23a', '#d8432a', '#e9c23a', '#2f7a9a', '#e9c23a')[i]) for i in range(5)]
    if not far: [m.ball(-1.2 + (i % 3) * .72 + .1 * math.sin(i * 7), .40 + .38 * (i // 14), .2 + .14 * math.cos(i * 5), .09, '#c9d06a' if i % 4 else '#5a3560', 5) for i in range(26)]
    m.lathe(1.2, 0, .3, [(.2, 0), (.34, .85)], 9, WOOD); return m
@thing('murette', 260, 0)
def murette(far):      # 6 m of a dry-stone terrace wall with its coping
    m = M(23); R = m.R; rows, n = (7, 13) if not far else (2, 4)
    for j in range(rows):
        x = -3.0
        for i in range(n): w = 6.0 / n; w *= 1; g = tint('#8d8370', .90 + .18 * R.random()); m.box(x + w / 2 + (.12 if j % 2 and 0 < i < n - 1 else 0), -.6 + 2.5 * j / rows, .05 * R.random(), w - .015, 2.5 / rows - .012, .5, g); x += w
    m.box(0, 1.9, 0, 6.02, .13, .62, '#a89d88'); return m
@thing('cabane', 420, .9)
def cabane(far):      # a vineyard hut: whitewash, one green door, a tiled roof
    m = M(24); m.box(0, -1, 0, 4.2, 3.6, 3.4, '#efe8d6'); [m.quad((-2.5, 2.45, q * 2.1), (-2.5, 4.0, 0), (2.5, 4.0, 0), (2.5, 2.45, q * 2.1), TILE, both=True) for q in (-1, 1)]; [m.add([(x, 2.6, -1.7), (x, 2.6, 1.7), (x, 3.85, 0)], [(s, 0, 0)] * 3, rgb('#efe8d6'), [0, 1, 2, 0, 2, 1]) for x, s in ((-2.1, -1), (2.1, 1))]; face(m, -.45, .45, 0, 2.0, -1.72, '#3f6a4a'); face(m, 1.0, 1.6, 1.0, 1.7, -1.72, '#33424a', gloss=.6); return m


# ---------------------------------------------------------------------------------------------------------------- castles on the shore
def tower(m, x, z, r, h, roof, rh, far, col=STONE, sq=False):
    s = 4 if sq else 14 if not far else 8
    if sq: m.box(x, -6, z, r * 2, h + 6, r * 2, col); m.box(x, h, z, r * 2 + .7, 1.1, r * 2 + .7, tint(col, 1.05)); q = r + .75; [m.add([(x + a * q, h + 1.1, z + b * q), (x + c * q, h + 1.1, z + d * q), (x, h + 1.1 + rh, z)], [((a + c) / 2, .6, (b + d) / 2)] * 3, rgb(roof) * k, [0, 1, 2, 0, 2, 1]) for a, b, c, d, k in ((-1, -1, 1, -1, 1), (1, -1, 1, 1, .85), (1, 1, -1, 1, .8), (-1, 1, -1, -1, .92))]
    else: m.lathe(x, -6, z, [(r * 1.08, 0), (r, 7), (r, h + 5.2), (r + .4, h + 5.4), (r + .4, h + 6.2)], s, col); m.lathe(x, h + .1, z, [(r + .8, 0), (r * .55, rh * .5), (.05, rh)], s, roof)
def slits(m, x, z, r, h, n=3, sq=True, glow=0):
    for i in range(n): y = h * (.35 + .5 * i / n); [face(m, x + a - .32, x + a + .32, y, y + 1.35, z - r - .03, WARM if glow and (i + k) % 2 else '#2b3238', glow if (i + k) % 2 else 0, .4) for k, a in enumerate((-r * .45, r * .45))]
@thing('glerolles', 1100, 0, [40, '#ffd19a', .5])
def glerolles(far):      # the castle under the terraces, on its rock in the lake
    m = M(30); m.lathe(0, -8, 0, [(23, 0), (21, 6.5), (18, 8.2), (.01, 8.4)], 13, '#8f8a7a'); m.box(-4, -2, 1, 20, 11, 11, '#e6dcc4'); [m.quad((-14.8, 8.8, 1 + q * 6.3), (-14.8, 13.6, 1), (6.8, 13.6, 1), (6.8, 8.8, 1 + q * 6.3), TILE, both=True) for q in (-1, 1)]; [m.add([(x, 9, -4.5), (x, 9, 6.5), (x, 13.4, 1)], [(s, 0, 0)] * 3, rgb('#e6dcc4'), [0, 1, 2, 0, 2, 1]) for x, s in ((-14, -1), (6, 1))]
    tower(m, 9.5, 1, 4.2, 17, TILE, 5.5, far, '#d6ccb4', True); slits(m, 9.5, 1, 4.2, 17, 4, glow=.7); tower(m, -14, -5, 2.6, 11, TILE, 6, far); tower(m, 14.5, 9, 2.4, 9, TILE, 5, far); [m.box(x, -2, z, w, 6.5, d, STONE2) for x, z, w, d in ((2, -11, 26, .8), (16, -3, .8, 16), (-12, -8, .8, 6))]
    for i in range(6): face(m, -12.6 + i * 3, -11.6 + i * 3, 4.6, 6.4, -4.54, WARM if i % 2 else '#2b3238', .7 if i % 2 else 0, .4); face(m, -12.6 + i * 3, -11.6 + i * 3, 1.2, 2.8, -4.54, '#2b3238', 0, .4); m.box(-12.9 + i * 3, 4.5, -4.6, .5, 2.0, .08, '#3f6a4a')
    return m
def isle(m, far):      # the island it stands on: a battered quay wall with round bastions, rocks at its foot, a garden, and a stone bridge to the shore (−z)
    n = 30 if not far else 14; q = lambda i, k: (lambda t: (2 + 34 * k * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), 1 + 22 * k * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))))(2 * math.pi * i / n)
    for y0, y1, k0, k1, c in ((-9, -.4, 1.06, 1.0, '#a59d88'), (-.4, .1, 1.025, 1.025, '#cfc7b2'), (.1, 1.0, 1.0, 1.0, '#bdb39c'), (1.0, 1.2, 1.02, 1.02, '#d8d0bb')):
        for i in range(n): a, b, u, v = q(i, k0), q(i + 1, k0), q(i + 1, k1), q(i, k1); m.quad((a[0], y0, a[1]), (b[0], y0, b[1]), (u[0], y1, u[1]), (v[0], y1, v[1]), tint(c, .94 + .12 * ((i * 5) % 4) / 4), both=True)
    m.add([(2, 0, 1)] + [(q(i, 1)[0], 0, q(i, 1)[1]) for i in range(n)], [(0, 1, 0)] * (n + 1), rgb('#6f8f48'), [w for i in range(n) for w in (0, (i + 1) % n + 1, i + 1)]); m.box(2, .02, -11.5, 40, .06, 6, '#cfc3a6')
    for i in range(26 if not far else 9): t = 2 * math.pi * (i + .4 * m.R.random()) / (26 if not far else 9); a = q(t * n / 2 / math.pi, 1.08); m.ball(a[0], -2.9 + .5 * m.R.random(), a[1], .9 + 1.1 * m.R.random(), tint('#8b8676', .85 + .3 * m.R.random()), 5)
    for x, z in ((-28, -14), (30, -14), (32, 6), (-30, 8), (20, 17), (-14, 18)): m.rod((x, 0, z), (x, 3.4, z), .28, .2, 6, '#6d5a44'); leafy(m, x, 6.4, z, 3.1, 3.5, 260 if not far else 26, far, (), '#4d7236')
    for x in range(-22, 28, 8): leafy(m, x, .7, -16.5, 1.0, .8, 90 if not far else 9, far, FLOWERS[:3])
    k = 8; m.box(16, -.7, -21 - 34, 4.4, .9, 68, '#bdb39c'); [m.box(16 + s * 2.1, .2, -55, .4, .95, 68, '#cfc7b2') for s in (-1, 1)]; [m.box(16, -9, -25 - i * 8.5, 3.6, 8.4, 1.8, '#a59d88') for i in range(k)]; [m.rod((16 + s * 2.1, 1.1, -25 - i * 17), (16 + s * 2.1, 3.9, -25 - i * 17), .07, .05, 5, IRON) or m.ball(16 + s * 2.1, 4.1, -25 - i * 17, .26, '#fff0d2', 7, .95) for i in range(4) for s in (-1, 1)]
@thing('ouchy', 1300, 0, [50, '#ffd19a', .9])
def ouchy(far):      # the castle-hotel at the harbour: red and cream stone, a great square tower with a steep striped roof
    m = M(31); C, R_ = '#e9dfc8', '#b2604a'; isle(m, far); m.box(4, -3, 0, 26, 14, 14, C); [m.quad((-9.6, 10.8, q * 7.7), (-9.6, 17.5, 0), (17.6, 17.5, 0), (17.6, 10.8, q * 7.7), R_, both=True) for q in (-1, 1)]; [m.add([(x, 11, -7), (x, 11, 7), (x, 17.3, 0)], [(s, 0, 0)] * 3, rgb(C), [0, 1, 2, 0, 2, 1]) for x, s in ((-9, -1), (17, 1))]
    m.box(-12, -3, 0, 9, 27, 9, C); m.box(-12, 24, 0, 10.2, 1.6, 10.2, tint(C, .95)); n = 9 if not far else 5
    for i in range(n): a, b = 5.4 * (1 - i / n) + .1, 5.4 * (1 - (i + 1) / n) + .1; y0, y1 = 25.6 + 12 * i / n, 25.6 + 12 * (i + 1) / n; g = R_ if i % 2 else '#e8d49a'; [m.quad((-12 + p * a, y0, q * a), (-12 + p * b, y1, q * b), (-12 + u * b, y1, v * b), (-12 + u * a, y0, v * a), tint(g, k), both=True) for p, q, u, v, k in ((-1, -1, 1, -1, 1), (1, -1, 1, 1, .88), (1, 1, -1, 1, .8), (-1, 1, -1, -1, .93))]
    m.rod((-12, 37.4, 0), (-12, 41, 0), .08, .04, 4, IRON); [tower(m, -12 + a * 4.6, b * 4.6, 1.0, 26, R_, 4.2, far, C) for a in (-1, 1) for b in (-1, 1)]; tower(m, 17, -7, 2.4, 13, R_, 7, far, C)
    for z, s in ((-7.04, 1),):
        for i in range(7):
            for y in (1.0, 5.2): x = -5.6 + i * 3.4; face(m, x - .75, x + .75, y - .15, y + 2.7, z + .01, R_); face(m, x - .55, x + .55, y, y + 2.5, z - .02, WARM if (i * 3 + int(y)) % 4 else '#2b3238', .85 if (i * 3 + int(y)) % 4 else 0, .4)
    for y in (3, 8, 13, 18.5): [face(m, -12 + a - .7, -12 + a + .7, y - .15, y + 2.6, -4.53, R_) or face(m, -12 + a - .5, -12 + a + .5, y, y + 2.4, -4.56, WARM, .85, .4) for a in (-1.8, 1.8)]
    return m

@thing('chillon', 1500, 0, [45, '#ffd19a', .5])
def chillon(far):      # the castle on its rock in the lake, larger than life: three half-round towers and a curtain wall to the road (−z), halls with steep roofs behind, the square keep over all; y 0 is the top of the rock
    m = M(33); C, D, E = '#e4d8bd', '#d3c5a6', '#c9b994'; n = 26 if not far else 12; R = m.R; RF = '#9c5237'
    for y0, y1, k0, k1, c in ((-14, -5, 1.10, 1.05, '#7d7868'), (-5, -1.2, 1.05, 1.0, '#8f8a78'), (-1.2, 0, 1.0, .93, '#9a9582')):      # the rock, faceted
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; w = lambda t, k, j: (54 * k * math.cos(t) * (1 + .05 * math.sin(j * 2.7)), 27 * k * math.sin(t) * (1 + .07 * math.sin(j * 1.9)))
            p, q, u, v = w(a, k0, i), w(b, k0, (i + 1) % n), w(b, k1, (i + 1) % n), w(a, k1, i); m.quad((p[0], y0, p[1]), (q[0], y0, q[1]), (u[0], y1, u[1]), (v[0], y1, v[1]), tint(c, .92 + .16 * ((i * 7) % 5) / 5), both=True)
    m.add([(0, 0, 0)] + [(54 * .93 * math.cos(2 * math.pi * i / n) * (1 + .05 * math.sin(i * 2.7)), 0, 27 * .93 * math.sin(2 * math.pi * i / n) * (1 + .07 * math.sin(i * 1.9))) for i in range(n)], [(0, 1, 0)] * (n + 1), rgb('#7c8a55'), [q for i in range(n) for q in (0, (i + 1) % n + 1, i + 1)])
    def hall(x, z, L, W, h, rh, col, ax=0):      # a hall with a steep roof, its ridge along x (0) or along z (1)
        m.box(x, -3, z, *((L, h + 3, W) if not ax else (W, h + 3, L)), col); o = .7; P3 = (lambda a, y, b: (x + a, y, z + b)) if not ax else (lambda a, y, b: (x + b, y, z + a)); [m.quad(P3(-L / 2 - o, h - .4, q * (W / 2 + o)), P3(-L / 2 - o, h + rh, 0), P3(L / 2 + o, h + rh, 0), P3(L / 2 + o, h - .4, q * (W / 2 + o)), tint(RF, 1 if q < 0 else .9), both=True) for q in (-1, 1)]
        for q in (-1, 1): nn = (q, 0, 0) if not ax else (0, 0, q); m.add([P3(q * L / 2, h - .1, -W / 2), P3(q * L / 2, h - .1, W / 2), P3(q * L / 2, h + rh - .3, 0)], [nn] * 3, rgb(col), [0, 1, 2, 0, 2, 1])
    def window(x, y, z, lit=0, w=.8, h=2.6): face(m, x - w - .3, x + w + .3, y - .3, y + h + .3, z - .04, '#f1e8d2'); face(m, x - w, x + w, y, y + h, z - .08, WARM if lit else '#2b3238', .75 if lit else 0, .4); not far and m.box(x, y, z - .1, .12, h, .1, '#f1e8d2')
    def band(x0, x1, y, z, c=E): m.box((x0 + x1) / 2, y, z - .12, x1 - x0, .45, .5, c)
    # the wall to the road, between the towers, with its roofed walk
    for x0, x1, h, c in ((-42, -25, 13, C), (-25, -2, 15, D), (-2, 21, 14, C), (21, 43, 12.5, D)):
        m.box((x0 + x1) / 2, -3, -16.5, x1 - x0, h + 3, 3.4, c); band(x0, x1, 1.0, -18.2); band(x0, x1, h - 3.4, -18.2); m.box((x0 + x1) / 2, h - .1, -16.6, x1 - x0, .3, 4.6, tint(RF, .8)); m.quad((x0, h, -19.2), (x0, h + 2.6, -14.8), (x1, h + 2.6, -14.8), (x1, h, -19.2), RF, both=True); k = int((x1 - x0) / 3.6)
        for i in range(k): a = x0 + (i + .5) * (x1 - x0) / k; face(m, a - .55, a + .55, h - 2.2, h - .9, -18.26, '#2f2a26'); i % 2 and face(m, a - .22, a + .22, h - 7.2, h - 5.4, -18.26, '#2b3238')
    for x, r, h, rh in ((-25, 5.6, 19, 10), (-2, 6.2, 21, 11), (21, 5.6, 18.5, 10)):      # the three towers: pale stone, a ring of openings under the eaves
        s = 18 if not far else 9; m.lathe(x, -6, -18, [(r * 1.14, 0), (r * 1.02, 6.5), (r, h + 2.6), (r + .55, h + 3.1), (r + .55, h + 6)], s, C); m.lathe(x, h - .1, -18, [(r + 1.3, 0), (r * .62, rh * .48), (.06, rh)], s, RF); m.lathe(x, 6.2, -18, [(r + .12, 0), (r + .12, .4)], s, E); m.rod((x, h + rh - .3, -18), (x, h + rh + 2.2, -18), .07, .04, 4, IRON)
        for i in range(9 if not far else 5):
            a = math.pi * (1.08 + .84 * i / (8 if not far else 4)); cx, cz = math.cos(a), math.sin(a); q = r + .60; t = np.array([-cz, 0, cx]) * .42; c = np.array([x + cx * q, 0, -18 + cz * q]); m.quad(*(tuple(c + t * u + np.array([0, y, 0])) for u, y in ((-1, h - 2.3), (1, h - 2.3), (1, h - .9), (-1, h - .9))), '#2f2a26', both=True)
        for y in (3.4, 9.2, 13.6): c = r * (1.02 if y < 5 else 1.0); face(m, x - .34, x + .34, y, y + 1.9, -18 - c - .05, WARM if y > 9 else '#2b3238', .8 if y > 9 else 0, .4)
    # the halls: a stepped roofline behind the wall
    hall(-33, -3, 22, 15, 15, 9, C); hall(33, -4, 20, 14, 14.5, 8.5, C, 0); hall(10, 6, 26, 13, 17.5, 8, D); hall(-15, 9, 15, 12, 16.5, 8.5, C, 1)
    for x in (-40, -36, -32, -28): window(x, 13.4 - 2.6, -10.5, x % 8 == 0)
    for x in (27, 31, 35, 39): window(x, 10.6, -11, x % 3 == 0)
    for x in (4, 8, 12, 16): window(x, 13.6, .5, x % 8 == 0)
    # the keep, square, its top storey jutting out, a four-sided roof with a flag; the gate tower at the far end with the bridge to the shore
    tower(m, -5, 1, 6.4, 30, RF, 10, far, '#ded0b2', True); band(-11.4, 1.4, 20, -5.4); band(-11.4, 1.4, 27.2, -5.4)
    for x in (-8.2, -5, -1.8): window(x, 22.4, -5.4, x == -5, .6, 2.4); face(m, x - .7, x + .7, 28.2, 29.6, -5.46, '#2f2a26')
    m.rod((-5, 40.5, 1), (-5, 47, 1), .12, .07, 5, IRON); m.quad((-5, 46.6, 1), (-5, 43.8, 1), (-.6, 43.5, 1.5), (-.6, 46.3, 1.5), '#d8232a', both=True); m.quad((-3.5, 45.5, 1.12), (-3.5, 44.8, 1.12), (-2.0, 44.7, 1.3), (-2.0, 45.4, 1.3), '#ffffff', both=True)
    tower(m, 43, -12, 4.0, 17, RF, 7, far, C, True); window(43, 11.5, -16, 1, .6, 2); face(m, 41.4, 44.6, 0, 4.6, -16.1, '#4a3626'); tower(m, -45, 6, 3.4, 14, RF, 7.5, far, C); tower(m, 44, 11, 3.2, 13, RF, 7, far, D)
    for x, z in ((-50, -9), (-47, -14), (48, -3), (50, 5), (-52, 1), (12, -21.5), (-13, -22)): leafy(m, x, 1.0, z, 2.0, 1.6 + 1.4 * R.random(), 150 if not far else 12, far, (), '#4c7034')
    m.box(43, 0, -36, 3.4, .6, 40, WOOD); [m.box(43 + q * 1.6, .6, -36, .14, 1.1, 40, DKWOOD) for q in (-1, 1)]; [m.box(43, -14, -22 - i * 9, 1.6, 14, 1.6, '#8f8a78') for i in range(4)]
    return m
@thing('rang', 270, 0)
def rang(far):      # 6 m of vines on their wires along the slope, a low dry-stone step under them (short, so that the rows bend with the hill)
    m = M(35); R = m.R; L = 6.1; rows, nb = (3, 9) if not far else (1, 4)
    for j in range(rows):
        for i in range(nb): w = L / nb; m.box(-L / 2 + (i + .5) * w + (w * .3 if j % 2 and i < nb - 1 else 0), -1.75 + j * 1.55 / rows, .12 + .04 * R.random(), w - .015, 1.55 / rows - .012, .46, tint('#6e6a58', .80 + .36 * R.random()))
    [m.rod((x, 0, 0), (x, 1.62, 0), .035, .028, 4, '#7a6750') for x in (-2.6, -.85, .9, 2.65)]; n = 230 if not far else 84
    for i in range(n):      # leaves only, in clumps: no box behind them
        k = 1 if not far else 1.6; x = -L / 2 + L * R.random(); top = 1.42 + .16 * math.sin(x * 3.1) + .1 * math.sin(x * 7.3); y = -.02 + top * R.random() ** .8; z = (-1 if R.random() < .7 else 1) * (.05 + .20 * R.random()); q = np.array([R.random() - .5, .75, np.sign(z) * .8]); q /= np.linalg.norm(q); u = np.cross(q, [R.random() - .5, .4, R.random() - .5]); u /= np.linalg.norm(u); v = np.cross(q, u); c = np.array([x, y, z]); s = .235 * k * (.65 + .6 * R.random())
        m.add([c - u * s, c - v * s * .8, c + u * s, c + v * s * .8], [q] * 4, rgb(('#566f2a', '#4a6426', '#6f7c30', '#5e762d', '#3f5a22')[i % 5]) * (.72 + .45 * R.random() + .12 * y), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('vapeur', 900, 0, [26, '#ffdca8', .8, 5])
def vapeur(far):      # a paddle steamer at the landing, its water at y 0: white hull, a red line, two decks under awnings, the funnel, the paddle box with its sun (bow to +x)
    m = M(36); n = 14 if not far else 7; H = lambda t: 3.9 * (1 - abs(2 * t - 1) ** 3.2) + .12; X = lambda t: -27 + 54 * t
    for y0, y1, k0, k1, c in ((-1.2, .35, .82, .92, '#a8322c'), (.35, .6, .92, .94, '#d9b45a'), (.6, 2.3, .94, 1.0, WHITE), (2.3, 2.5, 1.02, 1.02, '#d9b45a')):
        for i in range(n): a, b = i / n, (i + 1) / n; [m.quad((X(a), y0, q * H(a) * k0), (X(b), y0, q * H(b) * k0), (X(b), y1, q * H(b) * k1), (X(a), y1, q * H(a) * k1), c, both=True) for q in (-1, 1)]
    for i in range(n): a, b = i / n, (i + 1) / n; m.quad((X(a), 2.5, -H(a)), (X(a), 2.5, H(a)), (X(b), 2.5, H(b)), (X(b), 2.5, -H(b)), '#c49a66', both=True)
    m.box(-1, 2.5, 0, 34, 2.5, 5.4, WHITE); m.box(-1, 5.0, 0, 42, .18, 7.4, '#c49a66'); m.box(-2, 5.18, 0, 17, 2.3, 4.2, WHITE); m.box(-2, 7.48, 0, 30, .16, 6.4, '#f7efdc'); m.box(8.8, 7.6, 0, 3.4, 2.1, 3.4, '#b9854f'); m.box(8.8, 9.7, 0, 4.2, .16, 4.4, WHITE)
    for q in (-1, 1):
        for i in range(14): face(m, -16.6 + i * 2.4, -15.2 + i * 2.4, 3.2, 4.4, -2.72, WARM, .85, .4) if q < 0 else None
        for i in range(6): face(m, -9.6 + i * 2.7, -7.9 + i * 2.7, 5.8, 6.9, -2.12, WARM, .85, .4) if q < 0 else None
        for y, z, a, b, k in ((3.5, 3.7, -21, 19, 22), (6.1, 3.6, -21.5, 19.5, 22)): m.box((a + b) / 2, y, q * z, b - a, .06, .06, WHITE); [m.rod((a + (b - a) * i / k, y - 1, q * z), (a + (b - a) * i / k, y + (1.4 if i % 3 == 0 else 0), q * z), .035, .035, 4, WHITE) for i in range(k + 1)] if not far else None
        s = 16 if not far else 8; P0 = [(5.0 * math.cos(math.pi * i / s), 1.0 + 4.3 * math.sin(math.pi * i / s)) for i in range(s + 1)]
        for i in range(s): (x0, y0), (x1, y1) = P0[i], P0[i + 1]; m.quad((x0, y0, q * 3.6), (x1, y1, q * 3.6), (x1, y1, q * 5.4), (x0, y0, q * 5.4), '#d9b45a', both=True); m.add([(0, 1.0, q * 5.42), (x0, y0, q * 5.42), (x1, y1, q * 5.42)], [(0, 0, q)] * 3, rgb(WHITE if i % 2 else '#c0322c'), [0, 1, 2, 0, 2, 1])
    m.lathe(1.6, 7.6, 0, [(.95, 0), (.88, 5.2), (.98, 5.3), (.98, 6.6), (.8, 6.6)], 12 if not far else 7, '#e8c04a'); m.lathe(1.6, 12.9, 0, [(1.0, 0), (1.0, 1.4)], 12 if not far else 7, '#23282b'); [m.rod((x, 2.5, 0), (x + .6, h, 0), .12, .06, 5, '#c49a66') for x, h in ((19, 14), (-20, 13))]; m.quad((-26.5, 6.2, 0), (-26.5, 4.0, 0), (-30, 3.8, .4), (-30, 6.0, .4), '#d8232a', both=True); m.rod((-26.4, 2.5, 0), (-26.6, 6.6, 0), .05, .04, 4, WOOD)
    if not far: [m.quad((a[0], a[1], 0), (a[0], a[1] - .55, 0), (a[0] + .7, a[1] - .1, .1), (a[0] + .7, a[1] - .1, .1), FLOWERS[i % 4], both=True) for i in range(24) for a in [(-20 + 39 * i / 24, 13 + math.sin(math.pi * i / 24) * -2.2 + i / 24)]]
    m.box(-9, .9, -6.6, 1.6, .15, 7.5, '#a8763f'); return m
@thing('manege', 420, .9, [18, '#ffdca8', 1, 3.6])
def manege(far):      # a merry-go-round: a striped top with bulbs, horses on brass poles
    m = M(37); s = 16 if not far else 8; m.lathe(0, 0, 0, [(4.5, 0), (4.5, .45), (.01, .45)], s, '#b2453a'); m.lathe(0, .45, 0, [(1.1, 0), (1.1, 3.6)], 10, '#f3e6c4')
    for i in range(s):
        a, b = 2 * math.pi * i / s, 2 * math.pi * (i + 1) / s; c = ('#c8342e', '#f7efdc')[i % 2]; p = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t)); m.quad(p(a, 4.8, 4.1), p(b, 4.8, 4.1), p(b, .15, 6.3), p(a, .15, 6.3), c, both=True); m.quad(p(a, 4.82, 3.5), p(b, 4.82, 3.5), p(b, 4.82, 4.1), p(a, 4.82, 4.1), ('#e8c04a', '#2f6b4a')[i % 2], both=True); m.ball(*p(a, 4.9, 3.55), .09, '#ffe9b8', 5, 1)
    m.ball(0, 6.45, 0, .22, '#e8c04a', 7); k = 8 if not far else 6
    for i in range(k):
        t = 2 * math.pi * (i + .3) / k; x, z = 3.4 * math.cos(t), 3.4 * math.sin(t); y = 1.35 + .28 * math.sin(i * 2.4); dx, dz = -math.sin(t), math.cos(t); c = ('#f7f2ea', '#5b3f28', '#c9a26a', '#e9e3d6')[i % 4]; m.rod((x, .45, z), (x, 3.7, z), .035, .035, 5, '#e8c04a')
        m.rod((x - dx * .5, y, z - dz * .5), (x + dx * .45, y + .06, z + dz * .45), .21, .23, 8 if not far else 5, c); m.rod((x + dx * .42, y + .05, z + dz * .42), (x + dx * .72, y + .62, z + dz * .72), .15, .09, 6, c); m.rod((x + dx * .70, y + .62, z + dz * .70), (x + dx * 1.0, y + .46, z + dz * 1.0), .10, .06, 6, c); m.rod((x - dx * .5, y + .1, z - dz * .5), (x - dx * .72, y - .35, z - dz * .72), .05, .03, 4, '#3a2a1e'); m.rod((x - dx * .12, y + .2, z - dz * .12), (x + dx * .14, y + .2, z + dz * .14), .16, .16, 6, FLOWERS[(0, 5, 3, 4)[i % 4]])
        [m.rod((x + dx * u, y - .1, z + dz * u), (x + dx * (u + v), y - .68, z + dz * (u + v)), .055, .035, 4, c) for u, v in ((.38, .28), (.34, .06), (-.4, -.28), (-.36, -.1))]
    return m
@thing('tonneau', 420, 1)
def tonneau(far):      # the winegrowers' great barrel, lying on its cradle beside the road, its painted end to it
    m = M(38); s = 22 if not far else 10; r = lambda t: 1.75 + .32 * math.sin(math.pi * t); L = 4.4; cy = 2.35; k = 8 if not far else 4; pt = lambda a, t: (r(t) * math.cos(a), cy + r(t) * math.sin(a), -L / 2 + L * t)
    for i in range(s):
        a, b = 2 * math.pi * i / s, 2 * math.pi * (i + 1) / s; [m.quad(pt(a, j / k), pt(b, j / k), pt(b, (j + 1) / k), pt(a, (j + 1) / k), tint('#a9743f', .9 + .2 * ((i * 5) % 7) / 7), both=True) for j in range(k)]; [m.quad(*(tuple(np.array(pt(q, u)) + np.array([math.cos(q), math.sin(q), 0]) * .035) for q, u in ((a, t), (b, t), (b, t + .05), (a, t + .05))), IRON, both=True) for t in (.03, .2, .75, .92)]
        q = 1.6; m.add([(0, cy, -L / 2 + .12), (q * math.cos(a), cy + q * math.sin(a), -L / 2 + .12), (q * math.cos(b), cy + q * math.sin(b), -L / 2 + .12)], [(0, 0, -1)] * 3, rgb('#c08a4e') * (.95 + .1 * (i % 2)), [0, 1, 2, 0, 2, 1])
    for i in range(16 if not far else 8):      # a bunch of grapes and two leaves, painted large on the end
        x, y = ((i % 5) - 2) * .26 + (.13 if i // 5 % 2 else 0), cy + .45 - (i // 5) * .26; m.ball(x * (1 - .22 * (i // 5)), y, -L / 2 + .06, .15, '#6b3a72', 6)
    [m.quad((q * .1, cy + .62, -L / 2 + .05), (q * .5, cy + 1.05, -L / 2 + .05), (q * .95, cy + .8, -L / 2 + .05), (q * .55, cy + .5, -L / 2 + .05), '#5f8230', both=True) for q in (-1, 1)]; [m.box(0, -.3, z, 3.0, .85, .5, DKWOOD) for z in (-1.3, 1.3)]; m.box(0, .8, -L / 2 - .12, .12, .5, .2, IRON); return m

@thing('mur', 170, 0)
def mur(far):      # 5 m of a garden wall washed cream, a tiled coping, roses falling over it
    m = M(40); R = m.R; m.box(0, -.8, .1, 5.02, 2.5, .34, '#efe4cc'); m.box(0, -.8, .1, 5.03, 1.15, .40, STONE2); [m.quad((-2.52, 1.68, .1 + q * .34), (-2.52, 1.9, .1), (2.52, 1.9, .1), (2.52, 1.68, .1 + q * .34), TILE, both=True) for q in (-1, 1)]
    for c, w, dp in ((-1.35, .85, 1.35), (1.25, .62, .8)):      # each rose one thick mass hanging from the top, ragged at its foot
        for i in range(330 if not far else 34):
            k = 1 if not far else 2.6; u0 = 2 * R.random() - 1; x = c + w * u0; y = 2.0 - dp * (1 - u0 * u0) * R.random() ** 1.2 * (.8 + .3 * math.sin(x * 9)); z = -.14 - .10 * R.random() if y < 1.62 else .1 + .4 * (R.random() - .5); q = np.array([R.random() - .5, .6, -1.]); q /= np.linalg.norm(q); u = np.cross(q, [R.random() - .5, .4, R.random() - .5]); u /= np.linalg.norm(u); v = np.cross(q, u); p = np.array([x, y, z]); fl = i % 4 == 0; s = (.062 if fl else .088) * k; z -= .05 if fl else 0; p = np.array([x, y, z])
            m.add([p - u * s, p - v * s, p + u * s, p + v * s], [q] * 4, rgb((('#e58aa0', '#f0b9c4') if c < 0 else ('#f3e9e2', '#f7f2ea'))[i // 4 % 2] if fl else ('#4a6c2e', '#3e5d28')[i % 2]) * (.85 + .3 * R.random()), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('blanche', 200, 0)
def blanche(far):      # 5 m of a white balustrade, an urn of geraniums at its post: the lake stays in view over it
    m = M(41); m.box(0, -.8, 0, 5.02, 1.05, .5, STONE); m.box(0, .98, 0, 5.02, .16, .42, WHITE); m.box(-2.25, .25, 0, .5, .95, .5, WHITE); m.box(-2.25, 1.2, 0, .62, .1, .62, WHITE); m.lathe(-2.25, 1.3, 0, [(.12, 0), (.1, .12), (.3, .42), (.33, .5), (.26, .5)], 10 if not far else 6, WHITE); leafy(m, -2.25, 1.95, 0, .36, .24, 90 if not far else 8, far, FLOWERS[:2])
    for i in range(15 if not far else 5): m.lathe(-1.75 + i * (.29 if not far else .97), .25, 0, [(.075, 0), (.05, .1), (.10, .3), (.045, .58), (.075, .73)], 6 if not far else 4, WHITE)
    return m
@thing('gloriette', 460, .9, [15, '#ffdca8', .7, 3.2])
def gloriette(far):      # a round white temple in the garden, eight columns under a shallow copper dome, steps, flowers round it
    m = M(42); s = 24 if not far else 10; m.lathe(0, -.8, 0, [(4.3, 0), (4.3, 1.0), (3.9, 1.0), (3.9, 1.25), (3.5, 1.25), (3.5, 1.5), (.01, 1.5)], s, STONE)
    for i in range(8): a = (i + .5) * math.pi / 4; x, z = 2.9 * math.cos(a), 2.9 * math.sin(a); m.lathe(x, .7, z, [(.30, 0), (.30, .14), (.22, .22), (.18, 3.1), (.30, 3.25), (.30, 3.4)], 10 if not far else 5, WHITE)
    m.lathe(0, 4.1, 0, [(2.5, 0), (3.35, .02), (3.35, .45), (3.6, .5), (3.6, .7)], s, WHITE); m.lathe(0, 4.8, 0, [(3.5, 0), (3.1, .75), (2.2, 1.45), (1.0, 1.85), (.1, 1.95), (.08, 2.7), (.02, 2.75)], s, '#7fa394'); m.lathe(0, .7, 0, [(.5, 0), (.32, .15), (.28, .8), (.62, 1.0), (.62, 1.1), (.01, 1.1)], 12 if not far else 6, WHITE); leafy(m, 0, 2.0, 0, .55, .35, 150 if not far else 12, far, FLOWERS[:3])
    for i in range(8): a = i * math.pi / 4; i != 6 and leafy(m, 4.9 * math.cos(a), .35, 4.9 * math.sin(a), .75, .5, 110 if not far else 9, far, FLOWERS[i % 3:i % 3 + 2])
    return m
@thing('orangerie', 460, .95, [22, '#ffe0b0', .8, 3.2])
def orangerie(far):      # a glasshouse: a tall middle with an arched roof, a wing each side, white iron, palms and orange trees inside, tubs in front
    m = M(43); G = '#a9c6c4'; W = '#f2f0e8'
    def bay(x0, x1, h, r, d):
        n = int((x1 - x0) / 1.3); k = 8 if not far else 4; P = [(-d / 2 * math.cos(math.pi * j / k), h + r * math.sin(math.pi * j / k)) for j in range(k + 1)]; m.box((x0 + x1) / 2, -.8, 0, x1 - x0, 1.4, d, STONE)
        for q in (-1, 1): m.quad((x0, .6, q * d / 2), (x1, .6, q * d / 2), (x1, h, q * d / 2), (x0, h, q * d / 2), G, both=True)
        for (a, b), (c, e) in zip(P, P[1:]): m.quad((x0, b, a), (x1, b, a), (x1, e, c), (x0, e, c), tint(G, 1.08), both=True); [m.add([(x, h, 0), (x, b, a), (x, e, c)], [(s, 0, 0)] * 3, rgb(G), [0, 1, 2, 0, 2, 1]) for x, s in ((x0, -1), (x1, 1))]
        [m.quad((x, .6, -d / 2), (x, .6, d / 2), (x, h, d / 2), (x, h, -d / 2), G, both=True) for x in (x0, x1)]
        for x in (x0, x1):      # the ends: upright bars to the arch, a rail at its spring, a white rim
            for j in range(1, 6): z = -d / 2 + d * j / 6; m.box(x, .6, z, .12, h - .6 + r * math.sqrt(max(0, 1 - (2 * z / d) ** 2)), .09, W)
            m.box(x, h - .05, 0, .16, .14, d, W); m.box(x, .55, 0, .16, .12, d, W); [m.rod((x, b, a), (x, e, c), .08, .08, 5 if not far else 4, W) for (a, b), (c, e) in zip(P, P[1:])]
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; m.box(x, .6, -d / 2, .10, h - .6, .12, W); m.box(x, .6, d / 2, .10, h - .6, .12, W); not far and [m.rod((x, b, a), (x, e, c), .045, .045, 4, W) for (a, b), (c, e) in zip(P, P[1:])]
        for y in (.6, h * .55, h): m.box((x0 + x1) / 2, y - .05, -d / 2, x1 - x0, .12, .16, W); m.box((x0 + x1) / 2, y - .05, d / 2, x1 - x0, .12, .16, W)
        m.box((x0 + x1) / 2, h + r - .03, 0, x1 - x0 + .1, .16, .3, W)
    bay(-9.5, -3, 3.2, 1.9, 5.2); bay(3, 9.5, 3.2, 1.9, 5.2); bay(-3, 3, 4.9, 2.9, 6.6); face(m, -.9, .9, .2, 3.0, -3.38, '#dfe9e6'); [m.box(x, .2, -3.42, .1, 2.8, .1, W) for x in (-.95, 0, .95)]; m.box(0, .0, -4.2, 3.4, .25, 1.6, STONE)
    for x in (-7.8, -5.6, -2.0, 2.0, 5.6, 7.8): m.box(x, 0, -5.0, .8, .75, .8, '#f2f0e8'); m.rod((x, .7, -5.0), (x, 1.5, -5.0), .05, .05, 5, '#6d5a44'); leafy(m, x, 2.0, -5.0, .62, .62, 130 if not far else 10, far, ('#f08a24', '#f5a83a'), '#3f6a2e')
    return m
@thing('pergola', 300, .9)
def pergola(far):      # 12 m of a pergola: white columns, timber over them, wisteria hanging, a bench inside
    m = M(44); R = m.R; m.box(0, -.8, 0, 12.4, .95, 3.6, STONE); H = 3.0
    for i in range(5): [m.lathe(-5.6 + i * 2.8, .15, z, [(.24, 0), (.24, .14), (.17, .2), (.15, H - .35), (.24, H - .22), (.24, H - .15)], 9 if not far else 5, WHITE) for z in (-1.45, 1.45)]
    [m.box(0, H, z, 12.6, .2, .18, '#8a6a4a') for z in (-1.45, 1.45)]; [m.box(-6 + i * 1.0, H + .2, 0, .12, .14, 4.0, '#8a6a4a') for i in range(13)]
    for i in range(420 if not far else 46):
        k = 1 if not far else 2.5; x = -6.1 + 12.2 * R.random(); z = 3.8 * (R.random() - .5); hang = i % 3 == 0; y = H + .3 + .28 * R.random() if not hang else H + .1 - .75 * R.random() * (abs(z) > 1.1); q = R.normal(size=3); q[1] = abs(q[1]) + .3; q /= np.linalg.norm(q); u = np.cross(q, [.3, .4, .9]); u /= np.linalg.norm(u); v = np.cross(q, u); p = np.array([x, y, math.copysign(1.5 + .2 * R.random(), z) if hang else z]); s = .14 * k
        m.add([p - u * s, p - v * s, p + u * s, p + v * s], [q] * 4, rgb(('#a78bd0', '#bda6de', '#8f73bf')[i // 3 % 3] if hang else ('#5f8038', '#4d6d2e')[i % 2]) * (.85 + .3 * R.random()), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    [m.box(0, .6 + i * .16, 1.1, 3.0, .11, .05, '#2f6b4a') for i in range(3)]; m.box(0, .55, .85, 3.0, .06, .5, '#2f6b4a'); return m


def main():
    A = {n: two(f) for n, f in EXTRA.items()}; T = json.load(open(P('models/nippon/tokyo-street.json'))); A['bikes'] = T['assets']['bikes']
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Lavaux: tools/lavaux/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/lavaux'), exist_ok=True); open(P('models/lavaux/street.json'), 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(P('models/lavaux/street.json'))
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
