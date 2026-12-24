#!/usr/bin/env python3
"""[cartagena treatment, 23 Dec 2026] What stands in Cartagena's streets, on its beach and in its bay, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py). Lettering is invented.
  python3 tools/cartagena/kit.py [-v]      → models/cartagena/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
P = lambda *a: os.path.join(ROOT, *a); EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
IRON, WHITE, WARM, STONE, WOOD, LEAF, YEL, BLU, RED = '#23302e', '#f2efe6', '#ffdca4', '#cdbd9c', '#7a5232', '#3f7038', '#f2c21a', '#1f4f9c', '#c8232c'
GAY = ['#f2c21a', '#e2433a', '#2f7fc4', '#2f9f76', '#f08a2c', '#e0609c', '#7a57b0']
def thing(name, reach=120, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
def cone(m, x, y, z, r, h, n, cols, glow=0):      # a cloth roof in gores, seen from below too
    for i in range(n):
        a, b = i / n * 6.28318, (i + 1) / n * 6.28318; p, q, t = np.array((x + r * math.cos(a), y, z + r * math.sin(a))), np.array((x + r * math.cos(b), y, z + r * math.sin(b))), np.array((x, y + h, z)); u = np.cross(t - p, q - p); u = u / np.linalg.norm(u); u = u if u[1] > 0 else -u; c = rgb(cols[i % len(cols)])
        m.add([p, q, t], [u] * 3, c, [0, 2, 1], glow); m.add([p, q, t], [-u] * 3, c * .82, [0, 1, 2], glow)
def sheet(m, a, b, c, d, col, glow=0): m.quad(a, b, c, d, col, glow, both=True)


# ---------------------------------------------------------------------------------------------------------------- light
@thing('ct_farol', 260, .5, [16, '#ffd096', 1, 4.3])
def farol(far):      # the old town's lamp: green iron, two lanterns
    m = M(1); s = 9 if not far else 4; m.lathe(0, 0, 0, [(.26, 0), (.26, .16), (.16, .3), (.14, .9), (.09, 1.0), (.06, 1.3), (.05, 4.2), (.09, 4.3), (.02, 4.8)], s, IRON)
    for q in (-1, 1): m.rod((0, 4.1, 0), (q * .66, 4.42, 0), .028, .028, 4, IRON); m.lathe(q * .66, 3.78, 0, [(.10, 0), (.21, .46)], 6, WARM, .95); m.lathe(q * .66, 4.24, 0, [(.27, 0), (.06, .22), (.02, .3)], 6, IRON)
    return m
@thing('ct_poste', 320, .5, [24, '#ffd29a', 1, 7.6])
def poste(far):      # the sea front's: a white mast, one arm each way
    m = M(2); s = 8 if not far else 4; m.lathe(0, 0, 0, [(.24, 0), (.24, .5), (.12, .62), (.07, 8.0)], s, WHITE)
    for q in (-1, 1): m.rod((0, 7.5, 0), (q * 1.5, 8.15, 0), .045, .035, 4, WHITE); m.box(q * 1.75, 8.08, 0, .8, .09, .28, WHITE); m.box(q * 1.75, 8.03, 0, .7, .05, .22, '#fff0d0', glow=1)
    return m
def rope(m, W, y, sag, n, z=0, r=.012):
    p = [(-W + 2 * W * t, y - sag * 4 * t * (1 - t), z) for t in np.linspace(0, 1, n + 1)]
    for a, b in zip(p, p[1:]): m.rod(a, b, r, r, 3, '#2a2a28')
    return lambda t: y - sag * 4 * t * (1 - t)
def flags(k):      # little cut-paper flags from house to house over a lane, bulbs between
    def f(far):
        m = M(5 + k); W = 5.4; Y = rope(m, W, 5.9, .7, 8 if not far else 3); n = 22
        for i in range(n):
            t = (i + .5) / n; x = -W + 2 * W * t; y = Y(t); c = GAY[(i * (k + 2) + k) % 7]; z = .10 * math.sin(i * 2.1 + k); m.add([(x - .19, y, 0), (x + .19, y, 0), (x + .16, y - .46, z), (x, y - .34, z), (x - .16, y - .46, z)], [(0, 0, -1)] * 5, rgb(c), [0, 1, 3, 0, 3, 4, 1, 2, 3], .10); m.add([(x - .19, y, .004), (x + .19, y, .004), (x + .16, y - .46, z + .004), (x, y - .34, z + .004), (x - .16, y - .46, z + .004)], [(0, 0, 1)] * 5, rgb(c), [0, 3, 1, 0, 4, 3, 1, 3, 2], .10)
            if i % 3 == 0: m.ball(x + .24, y - .10, 0, .075, WARM, 6 if not far else 4, 1)
        return m
    return f
for k in range(3): thing(f'ct_banderin{k}', 230, 0, [9, '#ffcf94', .45])(flags(k))
@thing('ct_paraguas', 260, 0, [9, '#ffcf94', .4])
def paraguas(far):      # the street of umbrellas: a row of them hung over the lane, five across and three deep
    m = M(9); W = 5.4
    for j in range(3):
        z = (j - 1) * 1.7; rope(m, W, 5.7, .35, 4, z)
        for i in range(5): x = (i - 2) * 1.75 + (.4 if j % 2 else -.2); y = 5.05 + .22 * math.sin(i * 2.3 + j); c = GAY[(i * 3 + j * 2) % 7]; cone(m, x, y, z, .72, .30, 8 if not far else 5, [c, tint(c, .88)], .12); m.rod((x, y - .35, z), (x, y + .38, z), .012, .012, 3, '#4a3a2a')
    return m


# ---------------------------------------------------------------------------------------------------------------- beach
def carpa(k):      # a beach tent: four poles, a cloth roof with a valance, chairs in its shade
    def f(far):
        m = M(20 + k); c, d = [('#2f7fc4', WHITE), ('#e2433a', WHITE), (YEL, '#e2433a'), ('#2f9f76', WHITE)][k]; H, w = 2.15, 1.45
        for x in (-w, w):
            for z in (-w, w): m.rod((x, 0, z), (x, H, z), .035, .03, 4, '#e9e2d0')
        n = 6 if not far else 3
        for i in range(n):
            a, b = -w - .12 + (2 * w + .24) * i / n, -w - .12 + (2 * w + .24) * (i + 1) / n; q = c if i % 2 else d
            for s in (-1, 1): sheet(m, (a, H, s * (w + .12)), (b, H, s * (w + .12)), (b, H + .62 - abs(b) * .02, 0), (a, H + .62 - abs(a) * .02, 0), q, .06); sheet(m, (a, H - .26, s * (w + .13)), (b, H - .26, s * (w + .13)), (b, H, s * (w + .12)), (a, H, s * (w + .12)), q, .06)
        for x in (-.75, .25):
            m.box(x, .34, .1, .56, .06, .62, c); sheet(m, (x - .28, .38, .4), (x + .28, .38, .4), (x + .28, 1.05, .72), (x - .28, 1.05, .72), c)
            if not far: [m.box(x + a * .25, 0, .1 + b * .26, .05, .36, .05, WHITE) for a in (-1, 1) for b in (-1, 1)]
        m.box(1.0, 0, -.1, .52, .42, .4, '#e2433a' if k != 1 else '#2f7fc4'); m.box(1.0, .42, -.1, .54, .07, .42, WHITE); return m
    return f
for k in range(4): thing(f'ct_carpa{k}', 230, .7)(carpa(k))
def sombrilla(k):      # a parasol over two loungers
    def f(far):
        m = M(26 + k); a, b = [('#f08a2c', WHITE), ('#2f9fb4', WHITE), ('#e0609c', YEL)][k]; m.rod((0, 0, 0), (.08, 2.3, 0), .03, .025, 5, WHITE); cone(m, .08, 1.95, 0, 1.45, .55, 10 if not far else 6, [a, b], .05)
        for q in (-1, 1): m.box(q * .85, .24, -.1, .62, .07, 1.25, WHITE); sheet(m, (q * .85 - .31, .30, .5), (q * .85 + .31, .30, .5), (q * .85 + .31, .78, 1.0), (q * .85 - .31, .78, 1.0), WHITE); m.box(q * .85, .31, -.15, .5, .04, 1.1, a); [m.box(q * .85 + i * .26, 0, j, .05, .25, .05, WHITE) for i in (-1, 1) for j in (-.62, .4)] if not far else None
        return m
    return f
for k in range(3): thing(f'ct_sombrilla{k}', 200, .7)(sombrilla(k))
@thing('ct_salvavidas', 380, .7)
def salvavidas(far):      # the lifeguard's tower, red on white, its flag
    m = M(30)
    for x in (-1, 1):
        for z in (-1, 1): m.rod((x * 1.25, 0, z * 1.25), (x * .95, 2.3, z * .95), .07, .07, 4, WHITE)
    m.box(0, 2.3, 0, 2.6, .14, 2.6, WOOD); m.box(0, 2.44, .2, 1.8, 1.0, 1.7, WHITE); m.box(0, 3.44, .2, 1.8, .95, 1.7, '#27424e', gloss=.5); [m.box(x, 3.44, z, .12, .95, .12, RED) for x in (-.9, .9) for z in (-.65, 1.05)]; m.box(0, 4.39, .2, 2.7, .16, 2.6, RED); m.box(0, 4.55, .2, 2.0, .12, 1.9, WHITE); m.box(0, 2.62, -.67, 1.2, .5, .05, RED); m.box(0, 2.80, -.71, .5, .14, .04, WHITE); m.box(0, 2.62 + .07, -.71, .14, .36, .04, WHITE)
    for i in range(6 if not far else 2): m.box(0, .35 + i * .36, -2.15 + i * .18, .8, .06, .22, WOOD)
    [m.rod((q * .45, 0, -2.4), (q * .45, 2.6, -1.2), .04, .04, 4, WHITE) for q in (-1, 1)]; m.rod((1.1, 4.5, 1.1), (1.1, 7.0, 1.1), .03, .03, 4, WHITE); sheet(m, (1.1, 6.2, 1.1), (2.3, 6.1, 1.3), (2.3, 6.8, 1.3), (1.1, 6.95, 1.1), YEL); sheet(m, (1.1, 5.85, 1.1), (2.3, 5.75, 1.3), (2.3, 6.1, 1.3), (1.1, 6.2, 1.1), RED); return m
@thing('ct_kiosko', 260, .6, [11, '#ffd096', .8])
def kiosko(far):      # a beach bar under palm thatch: a round counter, stools, coconuts, one string of bulbs
    m = M(31); s = 12 if not far else 7; m.lathe(0, 0, 0, [(1.75, 0), (1.75, 1.0), (2.0, 1.02), (2.0, 1.1), (1.2, 1.1)], s, '#2f9fb4'); [m.rod((2.1 * math.cos(a), 0, 2.1 * math.sin(a)), (2.0 * math.cos(a), 2.6, 2.0 * math.sin(a)), .07, .06, 5, WOOD) for a in np.arange(0, 6.2, 1.0472)]; m.rod((0, 0, 0), (0, 4.0, 0), .09, .07, 5, WOOD)
    for r0, r1, y0, y1, c in ((3.0, 1.9, 2.35, 3.15, '#b59a62'), (2.2, .1, 2.95, 4.35, '#a58a54')):
        for i in range(s): a, b = i / s * 6.28318, (i + 1) / s * 6.28318; sheet(m, (r0 * math.cos(b), y0, r0 * math.sin(b)), (r0 * math.cos(a), y0, r0 * math.sin(a)), (r1 * math.cos(a), y1, r1 * math.sin(a)), (r1 * math.cos(b), y1, r1 * math.sin(b)), tint(c, .86 + .14 * (i % 3)))
    for i in range(5): a = -2.6 + i * .55; m.lathe(2.65 * math.cos(a), 0, 2.65 * math.sin(a), [(.16, 0), (.05, .05), (.05, .68), (.19, .7), (.19, .76), (.01, .77)], 7 if not far else 4, WOOD)
    [m.ball(1.7 * math.cos(a), 1.22, 1.7 * math.sin(a), .13, ['#4f8f3a', '#f0c040', '#e2733a'][i % 3], 6) for i, a in enumerate(np.arange(-2.7, -.4, .22))]; [m.ball(2.75 * math.cos(a), 2.28, 2.75 * math.sin(a), .07, WARM, 5, 1) for a in np.arange(0, 6.2, .52 if not far else 1.04)]
    m.box(0, 1.75, -2.12, 2.1, .5, .06, WHITE, glow=.15); write(m, 'COCO LOCO', 0, 1.86, -2.17, .28, RED, .3, 1.9); return m
@thing('ct_porteria', 200, 0)
def porteria(far):      # a goal of driftwood for a game on the sand
    m = M(32); [m.rod((x, 0, 0), (x, 1.9, 0), .06, .05, 5, '#d9cdb0') for x in (-1.6, 1.6)]; m.rod((-1.7, 1.9, 0), (1.7, 1.9, 0), .055, .05, 5, '#d9cdb0'); [m.rod((x, 1.9, 0), (x, 0, 1.0), .03, .03, 4, '#c2b490') for x in (-1.6, 1.6)]
    if not far: [m.rod((-1.6 + i * .32, 1.88, .01), (-1.6 + i * .32, 0, 1.0), .008, .008, 3, WHITE) for i in range(1, 10)]; [m.rod((-1.6, 1.9 * (1 - t), t), (1.6, 1.9 * (1 - t), t), .008, .008, 3, WHITE) for t in np.arange(.15, 1, .17)]
    return m
@thing('ct_balon', 70, .2)
def balon(far): m = M(33); m.ball(0, .13, 0, .13, WHITE, 8); return m
def hull(m, L, B, H, col, rim, y=0, deck=None, n=8):
    """a boat's body along z, its bow at −z"""
    A = []
    for i in range(n + 1): t = i / n; w = B / 2 * min(1, (max(0, t) * 2.4) ** .62) * (1 - .18 * max(0, t - .6) / .4); s = H * (1 + .32 * (1 - t) ** 2.4); A.append((-L / 2 + L * t, w, s))
    for (z0, w0, h0), (z1, w1, h1) in zip(A, A[1:]):
        for q in (-1, 1): a, b, c, d = (q * w0, y + h0, z0), (q * w1, y + h1, z1), (q * w1 * .62, y, z1), (q * w0 * .62, y, z0); sheet(m, a, b, c, d, col); sheet(m, (q * w0 * 1.02, y + h0, z0), (q * w1 * 1.02, y + h1, z1), (q * w1 * 1.02, y + h1 - .16 * H, z1), (q * w0 * 1.02, y + h0 - .16 * H, z0), rim)
        if deck: sheet(m, (-w0, y + h0 * .72, z0), (w0, y + h0 * .72, z0), (w1, y + h1 * .72, z1), (-w1, y + h1 * .72, z1), deck)
    z, w, h = A[-1]; sheet(m, (-w, y + h, z), (w, y + h, z), (w * .62, y, z), (-w * .62, y, z), col); return m
def canoa(k):      # a fisherman's boat drawn up on the sand
    def f(far): m = M(34 + k); c, r = [('#2f7fc4', YEL), ('#e2433a', WHITE), ('#2f9f76', '#f08a2c')][k]; hull(m, 6.4, 1.6, .75, c, r, .05, '#8a6a46', 7 if not far else 4); [m.box(0, .62, z, 1.4, .05, .26, WOOD) for z in (-1, .6, 2.0)]; m.box(0, .5, 3.25, .3, .8, .3, '#2a2d30'); m.rod((-.3, .7, -2), (.5, .75, 2.6), .03, .03, 4, WOOD); return m
    return f
for k in range(3): thing(f'ct_canoa{k}', 240, .6)(canoa(k))


# ---------------------------------------------------------------------------------------------------------------- the water's edge and what floats
@thing('ct_malecon', 420, 0)
def malecon(far):      # 12 m of the bay's wall: coral stone, a broad seat of a coping, its face down into the water behind it
    m = M(40); m.box(0, -.2, 0, 12.06, .82, .5, '#c9b897'); m.box(0, .62, 0, 12.06, .16, .74, '#ddd0b4'); m.quad((-6.03, -.2, .25), (-6.03, -4, .7), (6.03, -4, .7), (6.03, -.2, .25), '#a5967a', both=True)
    for x in (-4, 0, 4): m.box(x, -.2, 0, .5, 1.12, .62, '#ddd0b4') if x == 0 else None; m.box(x, .05, -.255, 2.6 if x else 0.01, .34, .02, '#b6a584')
    return m
@thing('ct_baranda', 220, 0)
def baranda(far):      # 4 m of a bridge's balustrade
    m = M(41); m.box(0, 0, 0, 4.03, .16, .34, '#e6dcc4'); m.box(0, .92, 0, 4.03, .14, .38, '#efe6d0'); m.box(-2, 0, 0, .34, 1.2, .42, '#efe6d0')
    for i in range(8 if not far else 4): m.lathe(-1.6 + i * (.46 if not far else .92), .16, 0, [(.07, 0), (.12, .2), (.06, .5), (.09, .76)], 6 if not far else 4, '#e6dcc4')
    return m
def rocks(k):      # ten metres of breakwater boulders falling to the water, away from the road
    def f(far):
        m = M(42 + k); R = m.R
        for i in range(26 if not far else 12):
            x, t = R.uniform(-5.4, 5.4), R.random(); r = R.uniform(.55, 1.15) * (1 if not far else 1.3); n = 6; q = R.uniform(.7, 1.12); c = tint(['#a39a88', '#8d8576', '#b3a992', '#77705f'][i % 4], q); a0 = R.uniform(0, 6)
            pr = [(.45, -.75), (.95, -.25), (.88, .28), (.45, .62), (.02, .68)]; V = [(x + r * p * math.cos(a0 + j / n * 6.283) * (1 + .25 * math.sin(j * 2.3 + i)), 1.0 - 2.9 * t + r * y * .85, .6 + 9.0 * t + r * p * math.sin(a0 + j / n * 6.283)) for p, y in pr for j in range(n)]
            for b in range(4):
                for j in range(n): m.quad(V[b * n + j], V[(b + 1) * n + j], V[(b + 1) * n + (j + 1) % n], V[b * n + (j + 1) % n], tint(c, .8 + .08 * b))
        return m
    return f
for k in range(3): thing(f'ct_rocas{k}', 330, 0)(rocks(k))
def yacht(k):
    def f(far):
        m = M(46 + k); L = [9.5, 12, 8][k]; hull(m, L, L * .29, 1.15, [WHITE, '#1f3a5c', WHITE][k], [BLU, YEL, RED][k], -.25, '#cbb48a', 8 if not far else 4); m.box(0, .75, .4, L * .17, .6, L * .3, WHITE); m.box(0, .95, .4, L * .175, .24, L * .24, '#22323c', gloss=.6); H = L * 1.25; m.rod((0, .7, -L * .08), (0, H, -L * .08), .07, .045, 5, '#d9dcdc'); m.rod((0, 1.75, -L * .08), (0, 1.75, L * .36), .06, .05, 5, '#d9dcdc'); m.rod((0, H * .96, -L * .08), (0, 1.2, -L * .48), .012, .012, 3, '#9aa0a2'); m.rod((0, H, -L * .08), (0, 1.0, L * .47), .012, .012, 3, '#9aa0a2'); m.lathe(0, 1.86, -L * .06, [(.14, 0), (.16, L * .4)], 6, [BLU, WHITE, RED][k], axis=(0, 0, 1)); m.ball(0, H + .1, -L * .08, .11, '#fff3d6', 5, 1); return m
    return f
for k in range(3): thing(f'ct_velero{k}', 700, 0)(yacht(k))
@thing('ct_sail', 900, 0)
def sail(far): m = yacht(0)(far); H = 11.5; sheet(m, (.05, 2.0, -.6), (.9, 2.1, 3.2), (.4, 6.5, 1.0), (.05, H, -.75), WHITE, .05); sheet(m, (.05, 1.5, -4.3), (.8, 1.8, -.9), (.4, 5.5, -.9), (.05, H * .9, -.8), '#f0e2c8', .05); return m
@thing('ct_lancha', 420, 0)
def lancha(far): m = M(50); hull(m, 8.5, 2.5, 1.0, WHITE, '#2f9fb4', -.2, '#d9d3c4', 8 if not far else 4); [m.box(0, .75, z, 2.0, .3, .4, '#2f7fc4') for z in (-1, .4, 1.8)]; [m.rod((x, .7, z), (x, 2.3, z), .03, .03, 4, WHITE) for x in (-1, 1) for z in (-1.4, 2.4)]; m.box(0, 2.3, .5, 2.5, .08, 4.4, '#2f9fb4'); m.box(0, .3, 4.3, .9, 1.0, .5, '#26292c'); return m
@thing('ct_galeon', 1100, 0, [20, '#ffc27a', .7])
def galeon(far):      # the bay's old three-master, lanterns along her rail
    m = M(51); hull(m, 30, 7.4, 3.6, '#4a2f20', '#c98f3a', -.6, '#8a6a46', 12 if not far else 6); m.box(0, 2.6, 11.4, 6.0, 3.0, 6.6, '#5a3a26'); m.box(0, 5.6, 12.6, 5.4, 1.6, 4.0, '#6b4630'); [m.box(x, 3.6, 14.74, .7, .9, .06, WARM, glow=.9) for x in (-1.8, -.6, .6, 1.8)]
    for q in (-1, 1): [m.box(q * 3.5, 1.7, z, .12, .5, .6, '#ffb860', glow=.7) for z in range(-7, 9, 3)]
    for z, H, w in ((-8.5, 19, 8), (0, 23, 10), (8.5, 17, 7)):
        m.rod((0, 1.5, z), (0, H, z), .26, .12, 6, '#5a3f2a')
        for y0, y1, k in ((.28, .60, 1), (.63, .88, .74)):
            a, b, n = H * y0, H * y1, 5 if not far else 2; m.rod((-w * k / 2 - .4, b, z), (w * k / 2 + .4, b, z), .10, .10, 4, '#5a3f2a')
            for i in range(n):
                for j in range(4 if not far else 2): J = 4 if not far else 2; f = lambda u, v: (w * k * (u - .5) * (1.06 - .06 * v), a + (b - a) * v, z - .15 - 1.3 * math.sin(math.pi * v) * (.55 + .45 * math.sin(math.pi * u))); sheet(m, f(i / n, j / J), f((i + 1) / n, j / J), f((i + 1) / n, (j + 1) / J), f(i / n, (j + 1) / J), tint('#f0e4c8', .92 + .08 * (i % 2)), .10)
        m.ball(0, H * .62, z, .16, WARM, 5, 1)
    m.rod((0, 3.6, -14.4), (0, 7.2, -20), .16, .07, 5, '#5a3f2a'); sheet(m, (0, 7, -19.6), (0, 4.6, -13.8), (0, 14, -8.8), (0, 14, -8.8), '#f0e4c8', .08); [sheet(m, (0, 23, 0), (1.8, 22.7, .5), (1.8, 23.7, .5), (0, 24, 0), YEL), sheet(m, (0, 22.4, 0), (1.8, 22.1, .5), (1.8, 22.7, .5), (0, 23, 0), BLU), sheet(m, (0, 21.8, 0), (1.8, 21.5, .5), (1.8, 22.1, .5), (0, 22.4, 0), RED)]; return m
@thing('ct_crucero', 4000, 0)
def crucero(far):      # a white ship far out against the sunset, all its cabins lit
    m = M(52); hull(m, 210, 30, 14, '#eef0f0', '#24507a', -3, '#c9c2b2', 8); [m.box(0, 9 + i * 3.4, 12 - i * 2, 27 - i * .7, 3.3, 150 - i * 11, WHITE) for i in range(7)]
    for i in range(7):
        for q in (-1, 1): m.box(q * (13.6 - i * .35), 10 + i * 3.4, 12 - i * 2, .3, 1.5, 142 - i * 11, '#ffd9a0', glow=.75)
    m.box(0, 33, 40, 10, 11, 14, '#24507a'); m.box(0, 40, 40, 10.4, 2, 14.4, RED); return m
@thing('ct_pelicano', 130, .25)
def pelicano(far):      # one asleep on a post
    m = M(53); s = 7 if not far else 4; m.lathe(0, -2, 0, [(.13, 0), (.11, 3.0)], 6, '#6a5238'); m.lathe(0, 1.0, .05, [(.05, 0), (.2, .12), (.24, .34), (.16, .56), (.07, .68), (.06, .98)], s, '#7a6a58'); m.ball(0, 2.06, -.02, .10, '#efe8d4', s); m.rod((0, 2.05, -.08), (0, 1.62, -.34), .05, .015, 4, '#c99a4a'); return m
@thing('ct_vuelo', 420, 0)
def vuelo(far):      # five pelicans low over the surf, one behind the other
    m = M(54)
    for i in range(5):
        x, y, z = (i % 2) * .9 + i * .9, .25 * math.sin(i * 1.7), i * 2.3; w = .30 * math.cos(i * 1.4); m.lathe(x, y, z - .55, [(.02, 0), (.13, .2), (.17, .55), (.10, .95), (.02, 1.2)], 6, '#6f6152', axis=(0, 0, 1)); m.rod((x, y + .06, z - .5), (x, y - .02, z - 1.05), .05, .015, 4, '#d9b060'); m.ball(x, y + .10, z - .55, .10, '#efe8d4', 5)
        for q in (-1, 1): sheet(m, (x, y + .06, z - .25), (x, y + .06, z + .22), (x + q * .75, y + .10 + w, z + .16), (x + q * .75, y + .10 + w, z - .22), '#6a5c4c'); sheet(m, (x + q * .75, y + .10 + w, z - .22), (x + q * .75, y + .10 + w, z + .16), (x + q * 1.45, y + w * .6, z + .22), (x + q * 1.45, y + w * .6, z), '#3f372f')
    return m


# ---------------------------------------------------------------------------------------------------------------- the pavements
def lump(m, x, y, z, r, col, far, sy=.8, rough=.22, seg=(6, 4)):      # a rounded clump of leaves or bracts, no two alike
    s, n = seg if not far else (5, 3); R = m.R; V, C, I = [], [], []; base = rgb(col)
    for j in range(n + 1):
        t = math.pi * j / n
        for i in range(s): a = i / s * 6.28318 + j * .4; q = r * (1 + R.uniform(-rough, rough)); V.append((math.sin(t) * math.cos(a) * q, math.cos(t) * q * sy, math.sin(t) * math.sin(a) * q)); C.append(base * (.70 + .22 * (1 + math.cos(t)) / 2 + R.uniform(-.10, .20)))
    for j in range(n):
        for i in range(s): a, b, c, d = j * s + i, j * s + (i + 1) % s, (j + 1) * s + i, (j + 1) * s + (i + 1) % s; I += [a, b, c, b, d, c]
    V = np.array(V); N = V / (np.linalg.norm(V, axis=1)[:, None] + 1e-9); m.add(V + [x, y, z], N, np.array(C), I)
def bougain(m, x, y, z, w, h, d, far, col, n=14, k=1):      # bracts in clumps along the top of a wall, hanging lower here and there, green behind
    R = m.R; n = n if not far else max(3, n // 3)
    for i in range(n):
        t = (i + .5) / n * 2 - 1; hang = R.random() ** 1.6; r = k * R.uniform(.07, .125) * (1 if not far else 2); lump(m, x + t * w / 2 + R.uniform(-.1, .1), y - r * .6 - h * hang * (1 - .5 * abs(t)), z + R.uniform(-.5, .5) * d, r, LEAF if i % 4 == 3 else tint(col, R.uniform(.85, 1.15)), far)
def verja(k):      # 4 m of a villa's garden wall: plaster and piers, iron between, a bush over it
    def f(far):
        m = M(60 + k); c = ['#f1e7d4', '#e6c48a', '#f3ecdc'][k]; m.box(0, 0, 0, 4.04, .85, .26, c); m.box(0, .85, 0, 4.04, .10, .36, tint(c, 1.08)); m.box(-2, 0, 0, .46, 2.15, .46, c); m.box(-2, 2.15, 0, .6, .12, .6, tint(c, 1.08)); m.ball(-2, 2.42, 0, .19, tint(c, 1.08), 7)
        for i in range(14 if not far else 6): x = -1.6 + i * (.26 if not far else .6); m.box(x, .95, 0, .035, 1.0, .035, IRON); 
        m.box(.1, 1.88, 0, 3.7, .05, .05, IRON); m.box(.1, 1.2, 0, 3.7, .04, .04, IRON)
        if k != 2: [lump(m, -1.2 + q * .95, 1.25 + .25 * (q % 2), .85, .74, LEAF, far, .85, .09, (11, 7)) for q in range(4)]; bougain(m, .3, 2.45, .12, 3.1, 1.1, .5, far, ['#c8307c', '#d9508c'][k % 2], 46)
        return m
    return f
for k in range(3): thing(f'ct_verja{k}', 200, 0)(verja(k))
@thing('ct_porton', 200, 0, [8, '#ffd096', .5])
def porton(far):      # its gate: two high piers with lamps, iron leaves
    m = M(64); [m.box(q * 1.9, 0, 0, .6, 2.7, .6, '#f3ecdc') or m.box(q * 1.9, 2.7, 0, .76, .14, .76, '#fff8ea') or m.lathe(q * 1.9, 2.84, 0, [(.10, 0), (.17, .36), (.04, .5)], 6, WARM, 1) for q in (-1, 1)]; [m.box(-1.5 + i * .3, .1, 0, .04, 1.7 + .5 * math.sin(math.pi * i / 10), .04, IRON) for i in range(11)]; [m.box(0, y, 0, 3.1, .06, .05, IRON) for y in (.35, 1.4)]; return m
def pot(m, x, z, k, far, col='#b4603a'): m.lathe(x, 0, z, [(.22, 0), (.34, .36), (.30, .5), (.36, .54)], 9 if not far else 5, col); R = m.R; [m.quad((x, .5, z), (x + .05, .55, z + .05), (x + math.cos(a) * r, h, z + math.sin(a) * r), (x + math.cos(a) * r * .8, h + .1, z + math.sin(a) * r * .8 + .08), tint(LEAF, R.uniform(.8, 1.25)), both=True) for a, r, h in [(i * 2.4 + k, R.uniform(.3, .62), R.uniform(.9, 1.5)) for i in range(14 if not far else 6)]]
@thing('ct_letrero', 260, 0, [9, '#ffcf94', .8])
def letrero(far):      # the board over the middle arch of the Clock Tower
    m = M(63); m.box(0, 0, 0, 3.3, .62, .12, '#23463c'); m.box(0, .62, 0, 3.4, .07, .2, '#d9b45a'); m.box(0, -.07, 0, 3.4, .07, .2, '#d9b45a'); write(m, 'TORRE DEL RELOJ', 0, .17, -.07, .30, '#ffe6b0', .9, 3.0); return m
@thing('ct_materas', 110, .5)
def materas(far): m = M(65); pot(m, -.6, 0, 0, far); pot(m, .25, .1, 2, far, '#2f6f8a'); pot(m, .95, -.05, 4, far); bougain(m, .25, 1.45, 0, .7, .35, .4, far, '#e0609c', 8); return m
def person(m, x, z, dress, skin='#5a3a28', yaw=0, far=False, h=1.68):      # a woman in a wide skirt, standing
    s = 9 if not far else 5; m.lathe(x, 0, z, [(.44, .06), (.40, .3), (.26, .78), (.17, .98), (.20, 1.22), (.21, 1.36), (.08, 1.45)], s, dress); m.lathe(x, 1.40, z, [(.055, 0), (.055, .12)], 6, skin); m.ball(x, h - .06, z, .115, skin, 8, sy=1.15); m.lathe(x, h - .02, z, [(.125, 0), (.12, .08), (.02, .12)], 7, '#e2433a')
    for q in (-1, 1): m.rod((x + q * .21, 1.32, z), (x + q * .30, 1.0, z - .10), .05, .04, 5, skin)
@thing('ct_palenquera', 130, .6)
def palenquera(far):      # the fruit seller: a full skirt in the flag's colours, a basin of fruit on her head, another on its stand
    m = M(66); person(m, -.35, 0, YEL, far=far); m.lathe(-.35, .06, 0, [(.45, 0), (.44, .16)], 9, RED); m.lathe(-.35, .24, 0, [(.42, 0), (.38, .14)], 9, BLU); [m.lathe(x, y, z, [(.18, 0), (.36, .12), (.38, .14)], 10, '#c9cdd0', 0, .5) for x, y, z in ((-.35, 1.74, 0), (.75, .72, 0))]; [m.rod((.75 + .3 * math.cos(a), 0, .3 * math.sin(a)), (.75 - .12 * math.cos(a), .74, -.12 * math.sin(a)), .02, .02, 4, WOOD) for a in (0, 2.1, 4.2)]
    for x, y in ((-.35, 1.9), (.75, .88)):
        for i in range(13 if not far else 6): a, r = i * 2.4, .26 * ((i % 5) / 4); m.ball(x + r * math.cos(a), y + .05 * (i % 3), r * math.sin(a), .085, ['#e2733a', '#f2c21a', '#4f8f3a', '#c8232c'][i % 4], 6)
        m.lathe(x, y + .1, 0, [(.09, 0), (.12, .12), (.09, .26)], 7, '#d99a2a'); [m.quad((x, y + .34, 0), (x + .03, y + .34, .02), (x + .14 * math.cos(a), y + .6, .14 * math.sin(a)), (x + .1 * math.cos(a), y + .58, .1 * math.sin(a)), LEAF, both=True) for a in np.arange(0, 6.2, 1.05)]
    return m
def cart(k):      # a pusher's cart: arepas over coals, juices, hats
    def f(far):
        m = M(67 + k); c = ['#e2433a', '#2f9f76', '#2f7fc4'][k]; m.box(0, .55, 0, 1.7, .55, .85, c); m.box(0, 1.1, 0, 1.8, .06, .95, WHITE); [m.ring(q * .55, .32, .47, .30, .035, 12 if not far else 6, '#22252a', sides=4) or m.ring(q * .55, .32, -.47, .30, .035, 12 if not far else 6, '#22252a', sides=4) for q in (-1, 1)]; [m.rod((q * .85, 1.1, z), (q * .85, 2.25, z), .025, .025, 4, WHITE) for q in (-1, 1) for z in (-.42, .42)]
        for i in range(6): x0, x1 = -1.15 + i * .3834, -1.15 + (i + 1) * .3834; q = c if i % 2 else WHITE; sheet(m, (x0, 2.2, -.85), (x1, 2.2, -.85), (x1, 2.55, 0), (x0, 2.55, 0), q, .1); sheet(m, (x0, 2.2, .85), (x1, 2.2, .85), (x1, 2.55, 0), (x0, 2.55, 0), q, .1); sheet(m, (x0, 2.0, -.86), (x1, 2.0, -.86), (x1, 2.2, -.85), (x0, 2.2, -.85), q, .1)
        write(m, ['AREPAS', 'JUGOS', 'SOMBREROS'][k], 0, .72, -.44, .24, '#fff3d6', .2, 1.45); m.ball(0, 2.08, 0, .085, WARM, 6, 1)
        if k == 0: m.box(-.3, 1.16, 0, .9, .08, .6, '#2a2624'); [m.lathe(-.6 + (i % 4) * .2, 1.24, -.18 + (i // 4) * .24, [(.08, 0), (.08, .03), (.01, .035)], 7, '#e9b34a', .15) for i in range(8)]; m.box(.5, 1.16, 0, .4, .3, .5, '#d9d3c4')
        if k == 1: [m.lathe(-.6 + i * .3, 1.16, -.1, [(.12, 0), (.12, .42), (.13, .44)], 8, ['#f08a2c', '#e2433a', '#f2c21a', '#8fbf4a', '#e0609c'][i], .12, .6) for i in range(5)]
        if k == 2: [m.lathe(-.6 + (i % 3) * .55, 1.18 + .16 * (i // 3), -.1, [(.27, 0), (.13, .03), (.12, .15), (.01, .17)], 9, ['#e9d9ac', '#d9c088', '#f0e6c8'][i % 3]) for i in range(9)]
        return m
    return f
for k in range(3): thing(f'ct_carrito{k}', 150, .6, [8, '#ffcf94', .7])(cart(k))
@thing('ct_mesas', 130, .5, [6, '#ffcb8a', .4])
def mesas(far):      # two café tables with painted chairs, a candle on each
    m = M(71)
    for x, c in ((-1.0, '#2f7fc4'), (1.0, '#e2433a')):
        m.lathe(x, 0, 0, [(.24, 0), (.04, .05), (.04, .7), (.38, .72), (.38, .76), (.01, .765)], 9 if not far else 5, '#e9dcc0'); m.lathe(x, .765, 0, [(.045, 0), (.045, .12)], 6, '#ffb860', .9)
        for q in (-1, 1): X = x + q * .62; m.box(X, .42, 0, .38, .05, .38, c); m.box(X + q * .18, .47, 0, .04, .48, .38, c); [m.box(X + a * .16, 0, b * .16, .04, .43, .04, tint(c, .8)) for a in (-1, 1) for b in (-1, 1)] if not far else m.box(X, 0, 0, .2, .42, .2, tint(c, .7))
    return m
@thing('ct_banca', 110, .5)
def banca(far): m = M(72); m.box(0, .40, 0, 1.9, .08, .5, '#8a5a36'); m.box(0, .5, .24, 1.9, .42, .06, '#8a5a36'); [m.box(q * .78, 0, 0, .12, .42, .5, IRON) for q in (-1, 1)]; return m
@thing('ct_coche', 230, .7, [8, '#ffcf94', .6])
def coche(far):      # a horse and its open carriage, lamps lit, waiting for a fare
    m = M(73); s = 12 if not far else 6
    for z, r in ((1.0, .62), (-.75, .48)):
        for q in (-1, 1): m.ring(q * .78, r, z, r - .04, .035, s * 2 if not far else 8, '#6b1f1c', axis=(1, 0, 0), sides=4); [m.rod((q * .78, r, z), (q * .78, r + (r - .05) * math.sin(a), z + (r - .05) * math.cos(a)), .014, .014, 3, '#8a2a24') for a in np.arange(0, 6.2, .785)] if not far else None
    m.box(0, .72, .5, 1.25, .5, 1.5, '#1f2a2a', gloss=.6); m.box(0, .72, -.72, 1.1, .75, .5, '#1f2a2a', gloss=.6); m.box(0, 1.22, .95, 1.15, .16, .5, '#7a2024'); m.box(0, 1.38, 1.2, 1.15, .5, .14, '#7a2024'); m.box(0, 1.47, -.72, 1.0, .10, .45, '#7a2024')
    for i in range(6): a, b = i / 6 * 1.75, (i + 1) / 6 * 1.75; f = lambda t: (1.35 + 1.05 * math.sin(t), 1.25 - 1.05 * math.cos(t) + .15); (y0, z0), (y1, z1) = f(a), f(b); sheet(m, (-.66, y0, 2.4 - z0 - .7), (.66, y0, 2.4 - z0 - .7), (.66, y1, 2.4 - z1 - .7), (-.66, y1, 2.4 - z1 - .7), '#16191a')
    [m.box(q * .72, 1.4, -.45, .16, .26, .16, WARM, glow=1) for q in (-1, 1)]; [m.rod((q * .42, .85, -.95), (q * .36, 1.0, -3.0), .03, .025, 4, WOOD) for q in (-1, 1)]
    c = '#6a4028'; m.lathe(0, 1.22, -3.15, [(.10, 0), (.30, .18), (.33, .7), (.30, 1.25), (.12, 1.5)], s, c, axis=(0, 0, 1)); m.rod((0, 1.4, -3.05), (0, 2.02, -3.62), .20, .12, 6, c); m.rod((0, 2.05, -3.55), (0, 1.82, -4.02), .13, .075, 6, c); [m.box(q * .06, 2.1, -3.56, .04, .16, .04, c) for q in (-1, 1)]; m.rod((0, 1.62, -2.95), (0, 2.18, -3.52), .06, .05, 4, '#1c1614'); m.rod((0, 1.42, -1.66), (0, .7, -1.52), .07, .03, 4, '#1c1614'); [m.rod((q * .16, 1.15, z), (q * .17, .0, z + .03), .08, .05, 5, tint(c, .8)) for q in (-1, 1) for z in (-2.95, -1.9)]; return m
@thing('ct_chiva', 330, .7, [9, '#ffb860', .5])
def chiva(far):      # the party bus of painted wood: open benches, stripes, bulbs along its roof, baskets on top
    m = M(74); L = 8.4; [m.lathe(q * 1.0 - (.13 if q > 0 else -.13) - .13, .48, z, [(.02, 0), (.48, .01), (.48, .26), (.02, .27)], 12 if not far else 6, '#1b1c1e', axis=(1, 0, 0)) for q in (-1, 1) for z in (-2.9, 2.6)]
    for i, (c, y, h) in enumerate(((RED, .55, .32), (YEL, .87, .22), (BLU, 1.09, .22), ('#2f9f76', 1.31, .14))): m.box(0, y, .4, 2.35 + .01 * i, h, L - 1.2, c, gloss=.3)
    m.box(0, .55, -3.95, 1.7, .85, 1.0, RED, gloss=.4); m.box(0, .7, -4.47, 1.2, .5, .06, '#d9dcdc', gloss=.7); [m.box(q * .7, .85, -4.48, .24, .24, .06, '#fff0cf', glow=.9) for q in (-1, 1)]; m.box(0, 1.45, -3.35, 2.1, .95, .08, '#2a3a42', gloss=.7); m.box(0, 2.42, .35, 2.5, .14, L - .9, YEL); m.box(0, 2.3, .35, 2.46, .12, L - .95, RED); n = 7
    for i in range(n + 1): z = -3.3 + i * 1.06; [m.box(q * 1.12, 1.45, z, .09, .9, .09, [BLU, YEL, RED][i % 3]) for q in (-1, 1)]; m.box(0, 1.45, z + .5, 2.1, .42, .12, WOOD) if i < n else None
    for i in range(16 if not far else 7): z = -3.6 + i * (.52 if not far else 1.15); [m.ball(q * 1.27, 2.36, z, .06, GAY[i % 5] if i % 2 else WARM, 5, 1) for q in (-1, 1)]
    for q in (-1, 1): [m.box(q * 1.19, .93, -2.6 + i * 1.0, .02, .3, .3, [WHITE, RED, YEL][i % 3], yaw=0) for i in range(7)]
    [m.lathe(x, 2.56, z, [(.3, 0), (.42, .3), (.3, .42)], 7, '#c9a264') for x, z in ((-.5, -1.5), (.5, -.3), (-.4, 1.2), (.45, 2.4))]; m.rod((-1.0, 2.75, 3.9), (1.0, 2.75, 3.9), .02, .02, 3, IRON); m.box(0, 1.5, 4.0, 2.2, .7, .08, BLU); write(m, 'RUMBA', 0, 1.62, 4.0, .4, YEL, .2, 1.8); return m
@thing('ct_bus', 300, .7)
def bus(far):
    m = M(75); m.box(0, .34, 0, 2.5, 1.11, 11, '#e9e6dc', gloss=.4); m.box(0, 1.45, 0, 2.48, 1.15, 10.95, '#22313a', gloss=.8); m.box(0, 2.6, 0, 2.5, .45, 11, '#d9542a', gloss=.4); m.box(0, 3.05, .8, 1.7, .22, 5, '#d8d5cb'); m.box(0, .8, 0, 2.53, .22, 11.02, '#d9542a'); [m.box(q * 1.25, 1.45, z, .03, 1.15, .14, '#e9e6dc') for q in (-1, 1) for z in np.arange(-4, 5, 1.6)]
    for q in (-1, 1):
        for z in (-3.4, 3.2): m.box(q * 1.255, .34, z, .02, .72, 1.25, '#15171a'); m.lathe(q * 1.13 - .15, .50, z, [(.02, 0), (.50, .01), (.50, .29), (.24, .30), (.02, .30)], 14 if not far else 7, '#24262a', axis=(1, 0, 0)); m.lathe(q * 1.285 - .01, .50, z, [(.02, 0), (.24, .01), (.02, .03)], 8, '#9da2a4', axis=(1, 0, 0))
    m.box(0, 2.66, -5.52, 1.7, .3, .04, '#1a1c1e'); write(m, 'BOCAGRANDE', 0, 2.72, -5.55, .18, '#ffb03a', .9, 1.6); [m.box(q * .9, .75, -5.52, .32, .18, .04, '#fff3da', glow=.7) for q in (-1, 1)]
    m.box(0, 1.5, 5.49, 2.0, .95, .03, '#2b3c46', gloss=.8); [m.box(q * 1.05, .86, 5.52, .22, .5, .04, '#ff3a28', glow=.5) for q in (-1, 1)]; m.box(0, .95, 5.52, .6, .22, .04, '#f2c21a'); m.box(0, .34, 5.5, 2.4, .2, .08, '#2a2d30'); return m
@thing('ct_parada', 200, .5)
def parada(far): m = M(76); [m.rod((x, 0, .7), (x, 2.5, .7), .045, .045, 5, '#8d9496') for x in (-1.8, 1.8)]; m.box(0, 2.5, .1, 4.2, .10, 1.7, '#2f7f9f'); m.box(0, .3, .74, 3.6, 1.9, .03, '#a9c4c9', gloss=.8); m.box(0, .45, .45, 2.8, .07, .42, WOOD); m.box(1.55, .3, -.2, .08, 1.9, 1.0, '#ffe9c2', glow=.35); return m


# ---------------------------------------------------------------------------------------------------------------- hotels
def hotel(k):      # a hotel's porch over the pavement's back: columns, a lit ceiling, glass doors, its name, palms in pots, three flags
    def f(far):
        m = M(80 + k); c, t, n = [('#efe6d2', '#1f5f6f', 'HOTEL LA MAREA'), ('#f4f2ea', '#7a2f2a', 'GRAN CORALITO'), ('#e9e4d6', '#22384f', 'PLAYA AZUL')][k]; W = 13
        m.box(0, 0, .2, W, .16, 5.2, '#cfc4ae'); [m.box(x, .16, -1.9, .6, 4.0, .6, c) for x in (-5.8, -2.1, 2.1, 5.8)]; m.box(0, 4.16, .2, W + .6, .9, 5.4, c); m.box(0, 5.06, .2, W + 1.0, .18, 5.8, t); m.quad((-6.2, 4.15, -2.3), (6.2, 4.15, -2.3), (6.2, 4.15, 2.7), (-6.2, 4.15, 2.7), '#ffe2b0', .75, both=True); m.box(0, .16, 2.75, W, 4, .1, '#2b3c44', gloss=.8); face(m, -5.4, 5.4, .3, 3.9, 2.66, '#ffcf8a', .55); [m.box(x, .16, 2.6, .12, 4, .14, t) for x in np.arange(-5.5, 5.6, 1.375)]
        write(m, n, 0, 4.36, -2.56, .5, t if k != 1 else '#7a2f2a', .25, 11.4); [m.box(x, .16, -2.35, .12, 4.0, .02, t) for x in (-5.8, -2.1, 2.1, 5.8)]
        for x in (-4, 4): pot(m, x, -1.9, x, far, t); pot(m, x * .85, -1.7, x + 1, far, t)
        for i, fc in enumerate(((YEL, BLU, RED), (WHITE, '#2f9f76', WHITE), (YEL, RED, '#2f9f76'))): x = -1.6 + i * 1.6; m.rod((x, 5.2, -2.4), (x, 8.2, -2.9), .035, .025, 4, WHITE); [sheet(m, (x, 7.9 - j * .32, -2.85), (x + .9, 7.75 - j * .32, -2.75), (x + .9, 7.43 - j * .32, -2.72), (x, 7.58 - j * .32, -2.80), fc[j], .05) for j in range(3)]
        return m
    return f
for k in range(3): thing(f'ct_hotel{k}', 340, 0, [15, '#ffd29a', .9])(hotel(k))


# ---------------------------------------------------------------------------------------------------------------- walls painted, and what one stops for
def disc(m, x, y, r, col, z=-.03, n=20, sx=1, a0=0, a1=6.2832, glow=.03):
    A = np.linspace(a0, a1, n + 1); m.add([(x, y, z)] + [(x + r * sx * math.cos(a), y + r * math.sin(a), z) for a in A], [(0, 0, -1)] * (n + 2), rgb(col), [k for i in range(n) for k in (0, i + 2, i + 1)], glow)
def mural(k):      # 5.4 × 7 m of paint on a bare end wall: a bird, a face of the sea, fruit, a dancer's skirt
    def f(far):
        m = M(90 + k); W, H = 2.7, 7.0; g = ['#2f9fb4', '#f2c21a', '#e0609c', '#1f4f7c'][k]; face(m, -W, W, .3, H, -.02, g, .03); n = 18 if not far else 9; D = lambda *a, **o: disc(m, *a, n=n, **o)
        if k == 0:      # a toucan-billed bird among leaves
            [D(-2 + i * .8, .9 + .5 * (i % 2), .75, ['#1f6f5a', '#2f9f76', '#5fbf6a'][i % 3], z=-.03 - .001 * i, sx=.5) for i in range(6)]; D(-.2, 3.0, 1.5, '#e2433a', z=-.05, sx=.8); D(-.5, 2.7, 1.1, BLU, z=-.06, sx=.5); D(.3, 4.7, .85, '#e2433a', z=-.07); D(1.3, 4.6, .75, YEL, z=-.065, sx=1.2, a0=-1.9, a1=1.3); D(.5, 4.85, .24, WHITE, z=-.08); D(.55, 4.85, .11, '#16181a', z=-.09); [D(-1.0 - i * .22, 1.4 - i * .25, .9, [YEL, BLU, RED][i], z=-.045 + .001 * i, sx=.28) for i in range(3)]
        if k == 1:      # the sun over waves
            D(0, 4.2, 1.9, '#e2733a', z=-.04); D(0, 4.2, 1.3, '#f7e08a', z=-.05); [m.add([(math.cos(a - .09) * 1.95, 4.2 + math.sin(a - .09) * 1.95, -.045), (math.cos(a + .09) * 1.95, 4.2 + math.sin(a + .09) * 1.95, -.045), (math.cos(a) * 2.6, 4.2 + math.sin(a) * 2.6, -.045)], [(0, 0, -1)] * 3, rgb('#c8232c'), [0, 2, 1], .03) for a in np.arange(0, 6.2, .449)]; [D(-2.1 + i * 1.05, 1.0 + .45 * j - .2, .62, ['#2f7fc4', '#7fd0d8', '#1f4f7c'][j], z=-.08 + .008 * j, a0=0, a1=3.1416) for j in range(3) for i in range(5)]; [D(q * .45, 4.4, .13, '#5a2a1a', z=-.06) for q in (-1, 1)]; D(0, 4.0, .5, '#5a2a1a', z=-.06, a0=3.5, a1=5.92)
        if k == 2:      # fruit
            for i, (x, y, r, c, s) in enumerate(((-1.3, 1.7, 1.0, '#2f9f76', 1), (-1.3, 1.7, .8, '#e2433a', 1), (1.2, 2.2, 1.1, '#f08a2c', .8), (0, 4.0, 1.25, YEL, .7), (-1.6, 4.6, .7, '#7a57b0', 1), (1.7, 5.0, .65, '#c8232c', 1), (.2, 1.1, .6, '#8fbf4a', 1))): D(x, y, r, c, z=-.04 - .003 * i, sx=s)
            [D(0 + .28 * math.cos(a), 5.5 + .3 * math.sin(a), .55, LEAF, z=-.075 - .001 * i, sx=.25) for i, a in enumerate(np.arange(.3, 3, .55))]; [D(-1.6 + .4 * math.cos(a), 1.7 + .4 * math.sin(a), .07, '#16181a', z=-.08) for a in np.arange(0, 6, 1)]
        if k == 3:      # a dancer
            for i, c in enumerate((RED, '#f08a2c', YEL, WHITE)): D(-.1, 2.6, 2.3 - i * .42, c, z=-.04 - .004 * i, a0=3.35, a1=6.1)
            D(0, 3.3, .75, RED, z=-.07, sx=.5); D(.05, 4.75, .5, '#5a3a28', z=-.075); D(.3, 5.05, .36, '#e0609c', z=-.08); [m.add([(q * .3, 3.7, -.072), (q * .3, 3.95, -.072), (q * 1.9, 4.9 + q * .5, -.072), (q * 1.9, 4.7 + q * .5, -.072)], [(0, 0, -1)] * 4, rgb('#5a3a28'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .03) for q in (-1, 1)]; [D(-2.1 + i * .7, 6.3 + .2 * (i % 2), .16, GAY[i % 7], z=-.05) for i in range(7)]
        return m
    return f
for k in range(4): thing(f'ct_mural{k}', 220, 0)(mural(k))
def arbusto(k):      # a bed of flowering shrubs, 5 m of it
    def f(far):
        m = M(100 + k); R = m.R
        for i in range(9 if not far else 5): x = -2.3 + i * (.58 if not far else 1.15); lump(m, x, .42, R.uniform(-.3, .3), R.uniform(.5, .62), LEAF if (i + k) % 3 else '#4a7a3a', far, .85, .09, (10, 6))
        for i in range(26 if not far else 8): lump(m, R.uniform(-2.5, 2.5), R.uniform(.66, .95), R.uniform(-.5, .4), .12 if not far else .2, tint([['#c8307c', '#e0609c'], ['#e2733a', '#f2c21a'], ['#f2efe6', '#e0609c']][k][i % 2], R.uniform(.9, 1.1)), far)
        return m
    return f
for k in range(3): thing(f'ct_arbusto{k}', 200, .6)(arbusto(k))
@thing('ct_canon', 190, .7)
def canon(far):      # an iron gun on its stone bed
    m = M(104); s = 10 if not far else 6; m.box(0, 0, .2, 1.1, .5, 1.9, '#c2b294'); m.lathe(0, .82, 1.15, [(.05, 0), (.30, .06), (.27, .6), (.24, 1.0), (.19, 2.4), (.24, 2.5), (.23, 2.6), (.12, 2.58)], s, '#2a2d2e', axis=(0, .06, -1)); [m.box(0, .5, z, .7, .16, .24, '#a99a7e') for z in (-.4, .8)]; return m
@thing('ct_zapatos', 330, .6)
def zapatos(far):      # the old boots, bronze, taller than a man: a pair, one lying
    m = M(96); s = 12 if not far else 7; B, D = '#6f5a3a', '#4f4029'; m.lathe(0, 0, 0, [(4.6, 0), (4.6, .3), (4.2, .45), (.01, .46)], s * 2, '#c9bfa9')
    def boot(x, z, yaw, lie=0):
        t = M(1); t.lathe(0, .5, .9, [(.80, 0), (.74, 1.2), (.86, 2.4), (.93, 2.55), (.80, 2.5), (.70, 1.5)], s, B, gloss=.35); t.ball(0, .72, -.9, .84, B, s, gloss=.35, sy=.78); t.ball(0, .85, -.1, .80, B, s, gloss=.35, sy=.95); t.box(0, 0, -.25, 1.5, .24, 3.3, D); t.box(0, .24, 1.1, 1.4, .3, .9, D); [t.rod((-.42, 1.15 + i * .28, -.35 + i * .20), (.42, 1.2 + i * .28, -.35 + i * .20), .05, .05, 4, '#c9b27a') for i in range(6)]
        ca, sa = math.cos(yaw), math.sin(yaw); V = np.array(t.V); N = np.array(t.N)
        if lie: cl, sl = math.cos(lie), math.sin(lie); R = np.array([[cl, -sl, 0], [sl, cl, 0], [0, 0, 1]]); V = V @ R.T + [0, .78, 0]; N = N @ R.T
        R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); k = len(m.V); m.V += list(V @ R.T + [x, .45, z]); m.N += list(N @ R.T); m.C += t.C; m.K += t.K; m.I += [k + i for i in t.I]
    boot(-1.3, .1, .5); boot(1.5, .3, -.5, 1.35); return m
@thing('ct_letras', 420, .5, [16, '#ffe0b0', .5])
def letras(far):      # the city's name in letters as tall as a man, each its own colour, by the water
    m = M(97); from_ = 'CARTAGENA'; m.box(0, 0, 0, 14.4, .35, 1.4, '#d9cfb8')
    for i, ch in enumerate(from_):
        x = (4 - i) * 1.55; c = GAY[i % 7]
        for z, q in ((-.28, c), (.28, tint(c, .7))): write(m, ch, x, .35, z, 2.0, q, .10, 1.5, 13)
        from paris.street_kit import runs
        B, w = runs(ch, 13); k = min(1, 1.5 / (w * 2.0)); o = x + w * 2 * k / 2; [m.box(o - (a + b) / 2 * 2 * k, .35 + lo * 2, 0, (b - a) * 2 * k, (hi - lo) * 2, .54, tint(c, .85)) for a, b, lo, hi in B]
    return m
@thing('ct_arco', 260, 0, [14, '#ffcf94', .7])
def arco(far):      # the quarter's gate of iron over its street
    m = M(98); [m.lathe(q * 5.0, 0, 0, [(.30, 0), (.30, .5), (.16, .7), (.13, 5.6), (.2, 5.7)], 8, IRON) for q in (-1, 1)]; n = 14; A = [(5.0 * math.cos(t), 5.5 + 1.5 * math.sin(t), 0) for t in np.linspace(0, math.pi, n + 1)]
    for a, b in zip(A, A[1:]): m.rod(a, b, .07, .07, 5, IRON); m.ball(a[0], a[1] + .16, 0, .09, WARM, 5, 1)
    m.rod((-5, 5.5, 0), (5, 5.5, 0), .06, .06, 5, IRON); [write(m, 'GETSEMANÍ', 0, 5.72, z, .72, YEL, .55, 6.6) for z in (-.04,)]; return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'hatch', 'suv', 'cafe', 'bikes', 'scooter', 'shitsugaiki', 'suiso')}
    for n, f in EXTRA.items(): A[n] = two(f)
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Cartagena: tools/cartagena/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; b = json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode(); os.makedirs(P('models/cartagena'), exist_ok=True); open(P('models/cartagena/street.json'), 'wb').write(b)
    pack(P('models/cartagena/street.json')); b = open(P('models/cartagena/street.json'), 'rb').read(); print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
