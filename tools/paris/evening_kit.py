#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] What goes on beside the boulevards on the way back (7.5, 8.5 and 8.9 km): a little terminus with its lit train, a merry-go-round, the firemen's ball; and the garden wall under the basilica.
Helpers: tools/paris/street_kit.py. A thing's front is −z, +x is on the left of who looks at it.
  python3 tools/paris/evening_kit.py [-v] && python3 tools/paris/pack.py      → models/paris/evening.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import AMBER, DEEP, GILT, GREEN, IRON, P, STONE, WARM, dome, face, lantern, tbox, tint, turned, write
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
CREAM, RED, NIGHT = '#efe3c6', '#b3282a', '#1d2430'
def add(n, f, reach, glow=None, foot=0): EXTRA[n] = f; REACH[n] = reach; FOOT[n] = foot; glow and GLOW.__setitem__(n, glow)
def floor(m, x0, x1, z0, z1, y, col): m.quad((x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0), col)
def clock(m, x, y, z, r, s): m.lathe(x, y, z, [(r * 1.18, 0), (r * 1.18, .06), (r, .08)], s, IRON, axis=(0, 0, -1)); m.lathe(x, y, z - .085, [(r, 0), (.001, .004)], s, '#fff3d2', 1, axis=(0, 0, -1)); m.box(x, y, z - .10, r * .10, r * .72, .02, NIGHT); m.box(x - r * .22, y - r * .05, z - .10, r * .5, r * .10, .02, NIGHT)


# ---------------------------------------------------------------------------------------------------------------- the station: 48 m along the boulevard, 86 m deep; its ground 0.84 m under the road
def gare(far):
    m = M(1); s = 8 if not far else 4; floor(m, -23.5, 22.5, -.2, 88, 0, '#5f584e'); H = .84
    for z, h in ((-.25, H + .05),): m.quad((-23.5, 0, z), (22.5, 0, z), (22.5, h, z), (-23.5, h, z), STONE, both=True)
    for x in (-23.6, 22.4): m.box(x, 0, 44, .5, H + 1.1, 88.6, '#a89c86'); m.box(x, H + 1.1, 44, .7, .14, 88.8, STONE)
    for t in (4.5, 9.5):      # tracks: x of each
        floor(m, t - 1.7, t + 1.7, 1.5, 88, .03, '#6f675b'); n = 44 if not far else 0
        for i in range(n): m.box(t, .03, 3 + i * 1.95, 2.3, .06, .26, '#4a3a2c')
        for q in (-.72, .72): m.box(t + q, .09, 45, .09, .10, 86, '#a9a6a0', gloss=.5)
        m.box(t, .1, 2.2, 2.4, .9, .5, RED); m.box(t, .45, 1.93, 2.4, .2, .05, '#f3ead6'); [m.ball(t + q, .65, 1.8, .16, '#2b2b2b', 6) for q in (-.8, .8)]; m.ball(t, 1.22, 2.0, .11, '#ff4a3a', 6, 1)
    # the platform, its iron canopy, its lamps
    m.box(-.6, 0, 34, 5.6, .55, 62, '#b5aa96'); m.box(2.0, .55, 34, .3, .02, 62, '#e9d9a0'); K = range(0, 9) if not far else range(0, 9, 2)
    for i in K:
        z = 7 + i * 5.2; m.lathe(-.6, .55, z, [(.17, 0), (.17, .3), (.08, .42), (.07, 3.0), (.13, 3.1)], s, GREEN)
        if not far: [m.rod((-.6, 2.7, z), (-.6 + q * 1.5, 3.55, z), .035, .03, 4, GREEN) for q in (-1, 1)]
        m.ball(-.6, 3.28, z + 2.4, .15, '#fff0cc', 6 if not far else 4, 1)
    for q in (-1, 1): m.quad((-.6, 3.95, 4), (-.6, 3.95, 52), (-.6 + q * 2.9, 3.5, 52), (-.6 + q * 2.9, 3.5, 4), '#4d6a5e', both=True, glow=.03)
    if not far:
        for q in (-2.9, 2.9): [m.quad((-.6 + q, 3.5, 4 + i), (-.6 + q, 3.5, 5 + i), (-.6 + q, 3.18, 4.5 + i), (-.6 + q, 3.5, 4 + i), '#e6dcc0', both=True, glow=.06) for i in range(48)]
        for z in (12, 25, 38): m.box(-.6, .95, z, .5, .08, 1.9, GREEN); m.box(-.6, .55, z, .3, .4, 1.6, IRON); m.box(-.6, 1.05, z, .06, .5, 1.9, GREEN)
    m.box(-.6, 2.62, 4.2, 3.4, .5, .1, '#22436a'); face(m, -2.2, 1.0, 2.66, 3.08, 4.14, '#22436a'); write(m, 'BATIGNOLLES', -.6, 2.75, 4.12, .26, '#f4ecd8', .75, 3.0, px=12 if not far else 7); clock(m, -.6, 4.5, 4.1, .42, 14 if not far else 8)
    # the house of the station: three bays of stone and brick, arched windows alight, a slate roof
    X, Z0, W, D, h = -14, 11, 13, 8, 5.6; m.box(X, 0, Z0 + D / 2, W, h, D, '#c98f68'); m.box(X, 0, Z0 + D / 2, W + .3, .8, D + .3, STONE); m.box(X, h, Z0 + D / 2, W + .7, .35, D + .7, STONE)
    for q in (-1, 1): m.quad((X - W / 2 - .4, h + .35, Z0 + (D if q > 0 else 0) + q * .4), (X + W / 2 + .4, h + .35, Z0 + (D if q > 0 else 0) + q * .4), (X + W / 2 - 1.8, h + 2.7, Z0 + D / 2), (X - W / 2 + 1.8, h + 2.7, Z0 + D / 2), '#586069', both=True)
    for q in (-1, 1): k = len(m.V); m.add([(X + q * (W / 2 + .4), h + .35, Z0 - .4), (X + q * (W / 2 + .4), h + .35, Z0 + D + .4), (X + q * (W / 2 - 1.8), h + 2.7, Z0 + D / 2)], [(q, .5, 0)] * 3, rgb('#4f575f'), [0, 1, 2, 0, 2, 1])
    for i in range(5):
        x = X + (i - 2) * 2.5; dr = i == 2; y0 = .8 if not dr else 0; n = 8 if not far else 3; T = np.linspace(0, math.pi, n + 1); w = .72
        for r, z, c, g in ((w + .2, Z0 - .04, STONE, 0), (w, Z0 - .07, '#ffcf80', .85)): m.add([(x, 3.4, z)] + [(x + math.cos(t) * r, 3.4 + math.sin(t) * r, z) for t in T], [(0, 0, -1)] * (n + 2), rgb(c), [v for j in range(n) for v in (0, j + 2, j + 1)], g); face(m, x - r, x + r, y0, 3.4, z, c, g)
        tbox(m, x, y0, Z0 - .1, .07, 3.35 - y0 + .7, .05, GREEN); tbox(m, x, 2.2, Z0 - .1, 1.44, .07, .05, GREEN)
        if dr: face(m, x - .7, x + .7, 0, 2.1, Z0 - .09, GREEN)
    face(m, X - 2.6, X + 2.6, 4.72, 5.36, Z0 - .05, '#22436a'); write(m, 'GARE DES BATIGNOLLES', X, 4.86, Z0 - .07, .36, '#f4ecd8', .7, 4.9, px=12 if not far else 7); m.box(X, h + .3, Z0 - .1, 1.7, 1.7, .5, STONE); clock(m, X, h + 1.2, Z0 - .36, .55, 16 if not far else 8)
    # a hedge and lamps in the yard, the mouth the train comes from
    for x in (-21, -7.5): m.box(x, 0, 5.2, 4.4, .75, .9, '#44683a')
    for x, z in ((-20, 3), (-8, 3), (15.5, 5), (15.5, 26), (15.5, 48)): m.lathe(x, 0, z, [(.17, 0), (.1, .5), (.06, .7), (.055, 3.7)], s, IRON); lantern(m, x, 3.7, z, 1.2, s)
    m.box(7, 0, 88.6, 15, 9.5, 1.2, '#b0a48e'); m.box(7, 9.5, 88.5, 15.6, .5, 1.8, STONE); n = 14 if not far else 6; T = np.linspace(0, math.pi, n + 1)
    for r, z, c in ((5.9, 87.96, STONE), (5.2, 87.9, '#0d0e12')): m.add([(7, 3, z)] + [(7 + math.cos(t) * r, 3 + math.sin(t) * r, z) for t in T], [(0, 0, -1)] * (n + 2), rgb(c), [v for j in range(n) for v in (0, j + 2, j + 1)]); face(m, 7 - r, 7 + r, 0, 3, z, c)
    for x, c in ((2.4, '#52ffb8'), (12.2, '#ff4a3a')): m.rod((x, 0, 56), (x, 4.2, 56), .06, .05, 5, IRON); m.box(x, 3.5, 55.9, .34, .8, .2, '#17191c'); m.ball(x, 4.05, 55.78, .11, c, 6, 1)
    return m
add('gare', gare, 420, [26, '#ffcf8a', .7])
def rame(far):      # two coaches, green below and cream above, every window alight
    m = M(2); L = 13.4; s = 8 if not far else 5
    for q in (-1, 1):
        z = q * 6.85; m.box(0, .75, z, 2.7, 1.05, L, '#2c5a48', gloss=.45); m.box(0, 1.8, z, 2.7, 1.25, L, CREAM, gloss=.4); m.box(0, 3.05, z, 2.5, .22, L - .2, '#8f959a'); m.box(0, 3.27, z, 1.8, .16, L - .6, '#7a8086'); m.box(0, .3, z, 2.2, .45, L - 1.2, '#26282b')
        for x in (-1.36, 1.36):
            n = 8
            for i in range(n):
                a = z - L / 2 + .7 + i * (L - 1.4) / n; b = a + (L - 1.4) / n - .28; P_ = [(x, 1.92, a), (x, 1.92, b), (x, 2.82, b), (x, 2.82, a)]; m.add(P_, [(np.sign(x), 0, 0)] * 4, rgb('#ffd890'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], 1)
                if not far and (i * 3 + (q > 0)) % 4: c = (a + b) / 2; k = x + np.sign(x) * .012; m.add([(k, 1.92, c - .22), (k, 1.92, c + .22), (k, 2.28, c + .16), (k, 2.28, c - .16)], [(np.sign(x), 0, 0)] * 4, rgb('#5a3a2c'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .4); m.ball(k, 2.42, c, .13, '#6b4636', 5, .4)
            m.box(x, 1.72, z, .03, .09, L, GILT)
        for e in (-4.6, -3.2, 3.2, 4.6): [m.lathe(x, .48, z + e, [(.46, 0), (.46, .1), (.001, .12)], s + 2, '#3a3c40', axis=(np.sign(x), 0, 0)) for x in (-.8, .8)]
    for z in (-13.58, 13.58):      # both ends: three windows, two lamps
        sg = np.sign(z); [m.add([(x - .36, 1.95, z), (x + .36, 1.95, z), (x + .36, 2.8, z), (x - .36, 2.8, z)], [(0, 0, sg)] * 4, rgb('#ffe6b0'), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], .85) for x in (-.86, 0, .86)]; [m.ball(x, 1.25, z, .16, '#fff6dc', 7, 1) for x in (-.9, .9)]; m.box(0, .5, z, 2.4, .22, .3, RED)
    return m
add('rame', rame, 380)


# ---------------------------------------------------------------------------------------------------------------- the merry-go-round
def manege(far):      # what stands still: the step, the painted hub, the great striped roof with its bulbs
    m = M(3); s = 24 if not far else 12; m.lathe(0, 0, 0, [(4.7, 0), (4.7, .16), (4.4, .17)], s, '#7a4a30'); m.lathe(0, .3, 0, [(1.05, 0), (1.05, 3.6), (1.5, 3.9)], 12 if not far else 8, '#e9c98a', .4)
    for i in range(12 if not far else 6): a = i / (12 if not far else 6) * 6.283; m.box(math.cos(a) * 1.07, .7, math.sin(a) * 1.07, .36, 2.4, .04, ['#a8323a', '#2f5c7a', '#2e6b56'][i % 3], yaw=-a + 1.5708, glow=.3)
    n = 24 if not far else 12; R = 5.0
    for i in range(n):
        a, b = i / n * 6.283, (i + 1) / n * 6.283; p = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r); c = RED if i % 2 else CREAM; m.quad(p(a, R, 3.95), p(b, R, 3.95), p(b, .35, 6.1), p(a, .35, 6.1), c, both=True, glow=.12); m.quad(p(a, R, 3.35), p(b, R, 3.35), p(b, R, 3.95), p(a, R, 3.95), '#2a4a6e' if i % 2 else GILT, both=True, glow=.2)
        m.ball(*p(a, R + .05, 3.32), .10 if not far else .15, '#fff0c8', 6 if not far else 4, 1)
        if not far: m.ball(*p((a + b) / 2, R + .04, 3.98), .06, '#fff0c8', 5, 1); [m.ball(*p(a, R - R * .93 * k, 3.95 + 2.15 * k + .05), .05, '#ffdf9a', 4, 1) for k in (.25, .5, .75)]
    m.lathe(0, 6.0, 0, [(.45, 0), (.5, .2), (.2, .5), (.28, .8), (.04, 1.2), (.03, 1.9)], s // 2, GILT); m.quad((0, 7.4, 0), (0, 7.9, 0), (.9, 7.75, 0), (.9, 7.5, 0), RED, both=True); return m
def horse(m, x, y, z, yaw, col, saddle, far):
    k = len(m.V); s = 7 if not far else 4; m.lathe(0, .92, -.52, [(.10, 0), (.21, .12), (.20, .5), (.24, .86), (.12, 1.04)], s, col, .1, axis=(0, 0, 1)); m.rod((0, 1.02, -.42), (0, 1.56, -.74), .15, .09, s, col); m.rod((0, 1.6, -.66), (0, 1.36, -1.08), .105, .06, s, col)
    for a, b, c in ((-.10, -.36, -.75), (.10, -.36, -.52), (-.10, .40, .70), (.10, .40, .55)): m.rod((a, .9, b), (a, .52, (b + c) / 2 + (.1 if b > 0 else -.12)), .07, .05, 4, col); not far and m.rod((a, .52, (b + c) / 2 + (.1 if b > 0 else -.12)), (a, .2, c), .045, .035, 4, col)
    m.box(0, 1.10, 0, .44, .10, .42, saddle, glow=.2); m.rod((0, .1, 0), (0, 3.55, 0), .03, .03, 5, GILT); m.rod((0, 1.05, .5), (0, .62, .82), .07, .02, 4, '#e9d3a0')
    if not far: [m.box(0, 1.2 + i * .11, -.50 - i * .06, .06, .13, .14, '#e9d3a0') for i in range(4)]
    c, sn = math.cos(yaw), math.sin(yaw)
    for L, o in ((m.V, (x, y, z)), (m.N, (0, 0, 0))):
        for i in range(k, len(L)): u, v, w = L[i]; L[i] = np.array([u * c + w * sn + o[0], v + o[1], w * c - u * sn + o[2]])
def manege_tour(far):      # what turns: the boards and twelve horses, two abreast
    m = M(4); m.lathe(0, .17, 0, [(4.35, 0), (4.35, .14), (1.1, .145)], 24 if not far else 12, '#b5743f', .05); C = ['#f4efe2', '#3a3230', '#c98a52', '#8f959c', '#e9d8b8']; S_ = [RED, '#2f5c7a', '#2e6b56', GILT]
    for i in range(12): a = (i // 2) / 6 * 6.283 + (i % 2) * .5; r = 3.55 if i % 2 == 0 else 2.15; horse(m, math.cos(a) * r, .26 + (.28 if i % 3 == 0 else .05), math.sin(a) * r, -a + math.pi, C[i % 5], S_[i % 4], far)
    return m
add('manege', manege, 420, [21, '#ffd08a', 1.1]); add('manege_tour', manege_tour, 260)
def glace(far):      # the ice-cream cart
    m = M(5); m.box(0, .45, 0, 1.7, .8, .85, '#f6e6dc'); m.box(0, 1.22, 0, 1.8, .06, .95, '#ef9fb0'); [m.lathe(x, .42, .30, [(.42, 0), (.42, .06), (.05, .07)], 12 if not far else 6, '#3a3c40', axis=(1 if x > 0 else -1, 0, 0)) for x in (-.88, .88)]; [m.rod((x, 1.25, z), (x, 2.35, z), .02, .02, 4, GILT) for x in (-.8, .8) for z in (-.4, .4)]
    for i in range(6): m.quad((-.95 + i * .317, 2.3, -.7), (-.95 + i * .317, 2.62, 0), (-.633 + i * .317, 2.62, 0), (-.633 + i * .317, 2.3, -.7), '#ef9fb0' if i % 2 else '#fff6ee', both=True, glow=.1); m.quad((-.95 + i * .317, 2.62, 0), (-.95 + i * .317, 2.3, .7), (-.633 + i * .317, 2.3, .7), (-.633 + i * .317, 2.62, 0), '#ef9fb0' if i % 2 else '#fff6ee', both=True, glow=.1)
    [m.ball(-.6 + i * .24, 1.34, -.2, .11, c, 6, .2) for i, c in enumerate(('#f3c6d0', '#7a4a34', '#f6ecc8', '#b8d6a4', '#e9828e', '#f0b24a'))]; m.lathe(.62, 1.28, -.46, [(.001, 0), (.10, .3)], 7, '#d9a05a', .1); m.ball(.62, 1.64, -.46, .13, '#f3c6d0', 7, .2); write(m, 'GLACES', 0, .74, -.435, .24, '#a33a56', .1, 1.3, px=11 if not far else 7); m.ball(0, 2.2, 0, .08, WARM, 5, 1); return m
add('glace', glace, 150, [6, '#ffd9a0', .6], .8)


# ---------------------------------------------------------------------------------------------------------------- the firemen's ball
def piste(far):      # boards laid for dancing, a rim of bulbs
    m = M(6); m.lathe(0, 0, 0, [(4.7, 0), (4.7, .09)], 24 if not far else 12, '#6b4630'); n = 16 if not far else 1
    for i in range(n): x0, x1 = -4.7 + 9.4 * i / n, -4.7 + 9.4 * (i + 1) / n; c = max(abs(x0), abs(x1)) * .995; h = math.sqrt(max(.01, 4.7 ** 2 - c * c)); floor(m, x0, x1, -h, h, .092, tint('#b98250', m.R.uniform(.86, 1.1)))
    if far: m.lathe(0, .09, 0, [(4.7, 0), (.01, .001)], 12, '#b98250')
    for i in range(28 if not far else 10): a = i / (28 if not far else 10) * 6.283; m.ball(math.cos(a) * 4.72, .13, math.sin(a) * 4.72, .06 if not far else .1, WARM, 4, 1)
    return m
def lampions(far):      # paper lanterns over the floor: six poles, lines from a tall one in the middle of the back
    m = M(7); C = ['#e0493c', '#f1c24a', '#3a78c0', '#f7eedb', '#4a9a68', '#e98a3a']; R = 5.6; s = 6 if not far else 4; top = (0, 7.6, 0); PO = [(math.cos(a) * R, math.sin(a) * R) for a in np.arange(6) * math.pi / 3 + .52]
    for x, z in PO: m.lathe(x, 0, z, [(.13, 0), (.07, .3), (.055, 4.6), (.10, 4.66), (.001, 4.8)], s, IRON); m.quad((x, 4.8, z), (x, 5.5, z), (x + .8, 5.4, z), (x + .8, 4.9, z), ['#22408c', '#f4f5f0', '#c8283a'][int(abs(x * 7)) % 3], both=True, glow=.1)
    def line(a, b, n, sag, k0):
        a, b = np.array(a, float), np.array(b, float); Q = [a + (b - a) * t - [0, sag * 4 * t * (1 - t), 0] for t in np.linspace(0, 1, n + 1)]
        for p, q in zip(Q, Q[1:]): m.rod(p, q, .012, .012, 3, '#2b2b2b')
        for i, p in enumerate(Q[1:-1]): big = (i + k0) % 2 == 0; m.lathe(p[0], p[1] - (.46 if big else .14), p[2], [(.05, 0), (.19, .1), (.21, .22), (.19, .34), (.05, .44)] if big else [(.001, 0), (.055, .06), (.001, .12)], (8 if not far else 5) if big else 4, C[(i * 2 + k0) % 6] if big else WARM, .8 if big else 1)
    for i, (x, z) in enumerate(PO): nx, nz = PO[(i + 1) % 6]; line((x, 4.6, z), (nx, 4.6, nz), 9 if not far else 5, .45, i); ox, oz = PO[(i + 3) % 6]; i < 3 and line((x, 4.6, z), (ox, 4.6, oz), 17 if not far else 7, .35, i)
    return m
def estrade(far):      # the bandstand: a stage with a striped shell, red, white and blue swags, a drum, two music stands and a lit name
    m = M(8); W, D = 7.4, 3.4; m.box(0, 0, 0, W, .8, D, '#6b3a2a'); m.box(0, .8, 0, W, .06, D, '#b98250')
    for i in range(8): x = -W / 2 + (i + .5) * W / 8; c = ['#22408c', '#f4f5f0', '#c8283a'][i % 3]; n = 6 if not far else 3; T = np.linspace(0, math.pi, n + 1); m.add([(x, .78, -D / 2 - .03)] + [(x + math.cos(t) * .46, .78 - math.sin(t) * .5, -D / 2 - .03) for t in T], [(0, 0, -1)] * (n + 2), rgb(c), [v for j in range(n) for v in (0, j + 1, j + 2)] + [v for j in range(n) for v in (0, j + 2, j + 1)], .12)
    for x in (-W / 2 + .1, W / 2 - .1):
        for z in (-D / 2 + .1, D / 2 - .1): m.rod((x, .8, z), (x, 4.0, z), .05, .05, 5, '#f4efe2')
    for i in range(12): x0, x1 = -W / 2 - .2 + (W + .4) * i / 12, -W / 2 - .2 + (W + .4) * (i + 1) / 12; c = '#c8283a' if i % 2 else '#f4efe2'; m.quad((x0, 3.8, -D / 2 - .5), (x0, 4.7, D / 2), (x1, 4.7, D / 2), (x1, 3.8, -D / 2 - .5), c, both=True, glow=.14); m.quad((x0, 3.4, -D / 2 - .5), (x0, 3.8, -D / 2 - .5), (x1, 3.8, -D / 2 - .5), (x1, 3.4, -D / 2 - .5), c, both=True, glow=.14)
    m.quad((-W / 2, .8, D / 2 - .05), (-W / 2, 4.6, D / 2 - .05), (W / 2, 4.6, D / 2 - .05), (W / 2, .8, D / 2 - .05), '#2a3a5e', both=True, glow=.18); m.box(0, 4.45, -D / 2 - .3, 5.6, .85, .12, '#22408c'); write(m, 'LE BAL DES POMPIERS', 0, 4.66, -D / 2 - .38, .42, '#ffe9a8', 1, 5.2, px=12 if not far else 7)
    for i in range(15 if not far else 6): m.ball(-W / 2 + W * i / (14 if not far else 5), 3.36, -D / 2 - .5, .07 if not far else .1, WARM, 5, 1)
    m.lathe(-.9, 1.35, .5, [(.42, -.2), (.42, .2)], 12, '#c8283a', .1, axis=(0, 0, 1)); m.lathe(-.9, 1.35, .29, [(.42, 0), (.001, .01)], 12, '#f4efe2', .2, axis=(0, 0, -1)); [m.lathe(x, .86, z, [(.2, .4), (.2, .66), (.001, .665)], 10, '#c8283a', .1) for x, z in ((-1.5, .1), (-.35, .1))]; m.lathe(-1.6, 1.9, .5, [(.3, 0), (.02, .05)], 10, GILT)
    MEN = ((1.0, '#24324f'), (2.2, '#24324f'), (-2.5, '#24324f'), (-.9, '#24324f'))      # (the band: four in dark blue with bright buttons)
    for i, (x, c) in enumerate(MEN):
        z = -.35 if i != 3 else .95; y = .86; m.lathe(x, y, z, [(.17, 0), (.15, .45), (.19, .8), (.24, 1.05), (.22, 1.3), (.08, 1.42)], 8 if not far else 5, c); m.ball(x, y + 1.58, z, .135, '#d9a884', 8 if not far else 5); m.lathe(x, y + 1.62, z, [(.15, 0), (.15, .07), (.10, .13)], 8, '#1b2234')
        for q in (-1, 1): m.rod((x + q * .22, y + 1.24, z), (x + q * .16, y + 1.0, z - .32), .06, .045, 4, c)
        if i == 0: m.box(x, y + .82, z - .36, .44, .34, .2, RED, glow=.1); m.box(x, y + .82, z - .48, .3, .34, .05, '#f4efe2')      # an accordion
        elif i < 3: m.rod((x, y + 1.44, z - .16), (x + .04, y + 1.2, z - .72), .02, .03, 5, GILT); m.lathe(x + .04, y + 1.2, z - .72, [(.03, 0), (.12, .2)], 8, GILT, axis=(.05, -.35, -.9))
    return m
def pompier(far):      # an old round-nosed fire engine with its ladder, asleep beside the dancing, a garland along it
    m = M(9); s = 12 if not far else 6; m.box(0, .55, 1.0, 2.3, 1.15, 4.6, RED, gloss=.5); m.box(0, .55, -1.9, 2.3, 1.0, 1.6, RED, gloss=.5); m.box(0, 1.55, -1.75, 2.16, .95, 1.5, RED, gloss=.5); m.box(0, .5, -3.1, 1.5, .85, 1.3, RED, gloss=.5); m.box(0, 2.5, -1.75, 2.0, .10, 1.4, '#e9e4d6'); m.box(0, .42, .3, 2.36, .14, 7.6, '#2b2b2b')
    m.quad((-.98, 1.65, -2.52), (.98, 1.65, -2.52), (.98, 2.4, -2.52), (-.98, 2.4, -2.52), '#9fc0cc', both=True, gloss=.9); [m.quad((x, 1.65, -2.4), (x, 1.65, -1.15), (x, 2.4, -1.15), (x, 2.4, -2.4), '#9fc0cc', both=True, gloss=.9) for x in (-1.1, 1.1)]
    for z in (-2.7, 2.2):
        for x in (-1.0, 1.0): m.lathe(x, .5, z, [(.5, 0), (.5, .22), (.3, .24), (.001, .25)], s, '#1f2022', axis=(np.sign(x), 0, 0)); m.lathe(x * 1.24, .5, z, [(.26, 0), (.001, .02)], s, '#e9c46a', axis=(np.sign(x), 0, 0))
    m.box(0, .62, -3.77, 1.1, .62, .06, '#d9d6cc', gloss=.7); [m.ball(x, 1.0, -3.7, .17, '#fff4d6', 8, .8) for x in (-.62, .62)]; m.box(0, .36, -3.95, 2.1, .2, .2, '#d9d6cc', gloss=.6)
    for q in (-.36, .36): m.rod((q, 2.02, 3.6), (q, 2.72, -3.1), .05, .05, 4, '#d9b27a'); m.rod((q * .8, 2.14, 3.4), (q * .8, 2.84, -2.4), .045, .045, 4, '#c99c62')
    for i in range(14 if not far else 5): t = (i + .5) / (14 if not far else 5); m.rod((-.36, 2.02 + .7 * t, 3.6 - 6.7 * t), (.36, 2.02 + .7 * t, 3.6 - 6.7 * t), .028, .028, 3, '#d9b27a')
    m.ball(.7, 2.68, -1.7, .15, '#5aa0ff', 7, 1); m.lathe(-.5, 1.72, 2.6, [(.42, -.15), (.42, .15)], 10, '#cdbb97', axis=(1, 0, 0))
    for x in (-1.17, 1.17):
        for i in range(12 if not far else 5): m.ball(x, 1.52 - .16 * abs(math.sin(i * .9)), -1.0 + i * (4.2 / (12 if not far else 5)), .07 if not far else .1, ['#e0493c', '#f1c24a', '#f7eedb', '#3a78c0'][i % 4], 5, .9)
    k = len(m.V); write(m, 'POMPIERS', 0, 0, 0, .42, '#f4d99a', .1, 3.4, px=11 if not far else 7); V, N = m.V[k:], m.N[k:]; I = [i - k for i in m.I if i >= k]; C, K = m.C[k:], m.K[k:]
    for i in range(k, len(m.V)): x, y, z = m.V[i]; m.V[i] = np.array([-1.17, .86 + y, 1.1 - x]); m.N[i] = np.array([-1., 0, 0])
    j = len(m.V); m.V += [np.array([1.17, .86 + v[1], 1.1 + v[0]]) for v in V]; m.N += [np.array([1., 0, 0])] * len(V); m.C += C; m.K += K; m.I += [j + i for i in I]
    return m
add('piste', piste, 200, [8, '#ffce8a', .7]); add('lampions', lampions, 330, [15, '#ffb870', 1.0]); add('estrade', estrade, 300, [11, '#ffd08a', .9]); add('pompier', pompier, 240, None, .7)


# ---------------------------------------------------------------------------------------------------------------- the garden wall
def mur(kind):      # 4 m of coursed stone, 2.6 m over the pavement: bare, under ivy, under roses, with the gardener's door
    def f(far):
        m = M(20 + kind); L, H = 4.0, 2.55; m.box(0, -.7, .24, L, H + .7, .4, '#a99c84'); m.box(0, H, .22, L, .17, .62, '#cdc3ae'); R = m.R
        if not far:
            for r in range(7):
                y = r * .365; n = 5 if r % 2 else 6; e = np.linspace(-L / 2, L / 2, n + 1); e[1:-1] += R.uniform(-.1, .1, n - 1)
                for a, b in zip(e, e[1:]): d = R.uniform(.02, .06); c = tint(['#b7aa90', '#a89b82', '#c2b69d', '#9f937c'][R.integers(4)], R.uniform(.93, 1.05)); face(m, a + .02, b - .02, y + .02, y + .35, .04 - d, c); m.add([(a + .02, y + .35, .04 - d), (a + .02, y + .35, .05), (b - .02, y + .35, .05), (b - .02, y + .35, .04 - d)], [(0, 1, 0)] * 4, rgb(tint(c, 1.06)), [0, 1, 2, 0, 2, 3])
        m.box(-L / 2, -.5, .12, .5, H + .5, .5, '#c2b69d') if kind in (0, 3) else None
        if kind in (1, 2):
            for i in range(46 if not far else 12):
                x = R.uniform(-L / 2, L / 2); t = R.random() ** 1.6; y = H + .12 - t * (1.9 if kind == 1 else 1.3) * (.55 + .45 * math.sin(x * 1.7 + kind)); r = R.uniform(.16, .30) * (1.7 if far else 1); m.ball(x, y, .02 - R.uniform(0, .1), r, tint(['#3d6233', '#4a7038', '#35572d'][R.integers(3)], R.uniform(.85, 1.15)), 6 if not far else 4, sy=.8)
            if kind == 2:
                for i in range(40 if not far else 8): x = R.uniform(-L / 2, L / 2); y = H + .2 - R.random() ** 1.4 * 1.2; m.ball(x, y, -.2, .075 if not far else .17, tint(['#e8808e', '#f4c3c6', '#d9485a', '#fbeee4'][R.integers(4)], R.uniform(.95, 1.05)), 5 if not far else 4, .04)
        if kind == 3: s = 8 if not far else 4; T = np.linspace(0, math.pi, s + 1); face(m, -.62, .62, 0, 1.7, -.05, '#2f5a48'); m.add([(0, 1.7, -.05)] + [(math.cos(t) * .62, 1.7 + math.sin(t) * .5, -.05) for t in T], [(0, 0, -1)] * (s + 2), rgb('#2f5a48'), [v for j in range(s) for v in (0, j + 2, j + 1)]); [tbox(m, x, .1, -.07, .05, 1.9, .03, '#24473a') for x in (-.3, 0, .3)]; m.ball(.42, 1.0, -.1, .045, GILT, 6)
        return m
    return f
for i, n in enumerate(('mur', 'mur_lierre', 'mur_rose', 'mur_porte')): add(n, mur(i), 240)
def nez(far):      # the round end of a strip between two carriageways: granite, a white-ringed post
    m = M(31); n = 14 if not far else 7; T = np.linspace(0, math.pi, n + 1); w = 1.36; ring = [(math.cos(t) * w, -math.sin(t) * w) for t in T]
    m.add([(0, .30, 0)] + [(x, .30, z) for x, z in ring], [(0, 1, 0)] * (n + 2), rgb('#b7ae9d'), [v for j in range(n) for v in (0, j + 1, j + 2)]); m.quad((-w, .30, 0), (-w, .30, 1.5), (w, .30, 1.5), (w, .30, 0), '#b7ae9d')
    for (x, z), (u, v) in zip(ring, ring[1:]): m.quad((x, -.05, z), (x, .30, z), (u, .30, v), (u, -.05, v), '#cbc4b6', both=True)
    m.lathe(0, .3, -.55, [(.11, 0), (.09, .06), (.08, .75), (.001, .86)], 8 if not far else 5, IRON); m.lathe(0, .82, -.55, [(.088, 0), (.088, .16)], 8 if not far else 5, '#f4efe2', .1); return m
add('nez', nez, 200)
def fresque(kind):      # a painted advertisement on a house's bare side, paled by the sun; 7.6 m wide, 6.4 high
    def f(far):
        m = M(40 + kind); A, B, C, t1, t2 = (('#2f5870', '#e3b862', '#efe4c8', 'CHOCOLAT', 'HORTENSE'), ('#a8483a', '#ecd9ae', '#2d3c4e', 'CYCLES', 'GASTON'))[kind]; W, H = 7.6, 6.4; face(m, -W / 2, W / 2, 0, H, 0, C); face(m, -W / 2 + .16, W / 2 - .16, .16, H - .16, -.012, A); n = 18 if not far else 9
        if kind == 0:      # a rising sun behind a cup
            for i in range(9): a, b = math.pi * (i + .25) / 9, math.pi * (i + .75) / 9; m.add([(0, 2.0, -.02), (math.cos(a) * 3.1, 2.0 + math.sin(a) * 2.5, -.02), (math.cos(b) * 3.1, 2.0 + math.sin(b) * 2.5, -.02)], [(0, 0, -1)] * 3, rgb(tint(B, .86)), [0, 2, 1])
            m.lathe(0, 2.0, -.03, [(1.2, 0), (.001, .002)], n, B, axis=(0, 0, -1)); face(m, -.75, .75, 1.75, 2.75, -.045, C); face(m, -1.1, 1.1, 1.6, 1.76, -.045, C); face(m, .75, 1.05, 2.05, 2.5, -.045, C); face(m, .75, .92, 2.17, 2.38, -.05, B)
        else:      # a bicycle, its wheels as large as the wall allows
            for x in (-1.45, 1.45):
                for r, c in ((1.18, B), (1.02, A)): m.lathe(x, 2.75, -.02 - (.004 if c == A else 0), [(r, 0), (.001, .001)], n, c, axis=(0, 0, -1))
                if not far:
                    for k in range(6): a = k * math.pi / 6; m.rod((x - math.cos(a) * 1.02, 2.75 - math.sin(a) * 1.02, -.03), (x + math.cos(a) * 1.02, 2.75 + math.sin(a) * 1.02, -.03), .014, .014, 3, tint(B, .9))
            for a, b in (((-1.45, 2.75), (-.55, 4.05)), ((-.55, 4.05), (.85, 4.05)), ((.85, 4.05), (-.05, 2.75)), ((-.05, 2.75), (-1.45, 2.75)), ((-.05, 2.75), (-.62, 4.3)), ((1.45, 2.75), (.78, 4.45)), ((.78, 4.45), (1.2, 4.5)), ((-.9, 4.3), (-.35, 4.3))): m.rod((*a, -.04), (*b, -.04), .055, .055, 4, C if C != '#2d3c4e' else '#f4e6c4')
        ink = '#f4e6c4'; write(m, t1, 0, 5.05, -.03, .82, ink, 0, 6.6, px=12 if not far else 7); write(m, t2, 0, .5, -.03, .82, ink, 0, 6.6, px=12 if not far else 7); return m
    return f
add('fresque1', fresque(0), 320); add('fresque2', fresque(1), 320)
def seuil(far): m = M(30); m.box(0, -.04, 0, .62, .075, 3.4, '#c3bcae'); return m
add('seuil', seuil, 90)


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    json.dump({'format': T['format'], 'note': 'Paris, the evening beside the boulevards: tools/paris/evening_kit.py', 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(P('models/paris/evening.json'), 'w'), separators=(',', ':'))
    print(len(A), 'things'); '-v' in sys.argv and print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
