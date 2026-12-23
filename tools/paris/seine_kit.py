#!/usr/bin/env python3
"""[paris treatment, 23 Dec 2026] The Seine, the Louvre and the Tuileries as one street kit (helpers and format: tools/pittsburgh_kit.py; placed by tools/paris/seine.py).
Every wall looks out along -z with its foot at y = 0. What stands on the right bank's edge has the river on its +z side. Glow is what the lamps do: windows, floodlit stone, lanterns.
  python3 tools/paris/seine_kit.py      → models/paris/seine.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb
import pghoakland.oakland_kit as ok
from pghoakland.oakland_kit import R, bx, slope, opening, flood
LIME, LIGHT, SHADE, JOINT = '#cdbc99', '#dacbab', '#a99978', '#94866a'
SLATE, SLATE2, ZINC, IRON, BRONZE, GILT, GREEN = '#4a5768', '#38434f', '#8d9aa5', '#23282b', '#4d6a5c', '#e3b64e', '#1f4a35'
WARM, AMBER, NIGHT = '#ffc06a', '#ff9f45', '#2a3550'
ok.SNOW = LIGHT      # (the sills of the shared arched window)
REACH, FOOT, ASSETS = {}, {}, {}
GLOW = {'sn_clamp': [17, '#ffd09a', 1.1], 'sn_blamp': [13, '#ffcf96', .8], 'sn_qlamp': [9, '#ffc98c', .9], 'sn_pylon': [8, '#ffcf96', .8], 'sn_books': [3.4, '#ffc27a', .5], 'sn_gate': [9, '#ffcf96', .8], 'sn_pyr2': [13, '#ffd9a0', .8], 'sn_basin': [15, '#ffe0b0', .8], 'sn_pond': [19, '#ffdca8', .8], 'sn_pyr': [46, '#ffd9a0', 1], 'sn_lvgate': [17, '#ffc98c', .9], 'sn_carr': [20, '#ffc98c', .9], **{f'sn_riv{k}': [8, '#ffc27a', .95] for k in range(4)}, **{f'sn_lv{k}': [7.5, '#ffbf78', .55] for k in range(3)}, 'sn_lvpav': [14, '#ffc27a', .7], **{f'sn_stat{k}': [4, '#ffd9a8', .6] for k in range(3)}}      # what each throws on the ground: [radius m, colour, strength]


def tidy(m):      # points that are the same made one, colours in steps of four: a third off the file
    P_, seen, new, keep_ = [], {}, [], []
    for i, (v, n, c, k) in enumerate(zip(m.V, m.N, m.C, m.K)):
        c = np.minimum(255, np.round(np.asarray(c) / 4) * 4); k = (round(k[0] / 6) * 6 if k[0] < 252 else 255, k[1], round(k[2] / 16) * 16 if k[2] < 250 else 255, k[3]); q = (*np.round(v, 3), *np.round(np.asarray(n) / (np.linalg.norm(n) + 1e-9), 2), *c, *k)
        if q not in seen: seen[q] = len(keep_); keep_.append((v, n, c, k))
        new.append(seen[q])
    m.V, m.N, m.C, m.K = [list(t) for t in zip(*keep_)]; m.I = [new[i] for i in m.I]; return m.pack()
def keep(name, f, reach=300, foot=0, far=None): ASSETS[name] = [tidy(f(0)), tidy((far or f)(1))]; REACH[name] = reach; FOOT[name] = foot
def wash(m, y0, y1, k=.42, low=.05, warm='#ffb562'):      # lamps at the foot of a wall: brightest just above them, fading up
    return flood(m, lambda y: .52 * max(low, k * max(0, 1 - max(0, y - y0) / (y1 - y0)) ** 1.5), warm, .85)
def pool(m, x, y, z, rx, ry, wall, k=.5, warm='#ffc47e', n=14):      # a lamp's light on a wall behind it: bright by the lamp, gone at its edge
    i0 = len(m.K); c = rgb(wall) if isinstance(wall, str) else wall; T = np.linspace(0, 2 * np.pi, n + 1)[:-1]; V = [(x, y, z)] + [(x + math.cos(t) * rx * r, y + math.sin(t) * ry * r, z) for r in (.22, .45, .7, 1) for t in T]; G = [k, k * .80, k * .42, k * .13, 0]; C = [c * (1 - g * .9) + rgb(warm) * g * .9 for g, q in zip(G, (1, n, n, n, n)) for _ in range(q)]
    I = [q for i in range(n) for q in (0, 1 + (i + 1) % n, 1 + i)] + [q for b in range(3) for i in range(n) for q in (1 + b * n + i, 1 + b * n + (i + 1) % n, 1 + (b + 1) * n + (i + 1) % n, 1 + b * n + i, 1 + (b + 1) * n + (i + 1) % n, 1 + (b + 1) * n + i)]; m.add(V, [(0, 0, -1)] * len(V), np.array(C), I); m.K[i0:] = [(round(255 * g), 0, 0, 0) for g, q in zip(G, (1, n, n, n, n)) for _ in range(q)]
def win(m, x, w, y0, y1, z, lit, far=0, bars=True, wood='#4a4740'):
    a, b, g = ((WARM, '#ffd896', .95), (AMBER, WARM, .7), (NIGHT, '#4c5d82', .10))[lit]; R(m, x - w / 2, x + w / 2, y0, y1, z, a, g, .5 if lit == 2 else 0, b)
    if bars and not far: R(m, x - .05, x + .05, y0, y1, z - .04, wood); [R(m, x - w / 2, x + w / 2, y, y + .07, z - .04, wood) for y in np.arange(y0 + 1.1, y1 - .4, 1.15)]
def lantern(m, x, y, z, s, k=1.0, glow=1.0): m.lathe(x, y, z, [(.10 * k, 0), (.17 * k, .06 * k)], s, IRON); m.lathe(x, y + .06 * k, z, [(.15 * k, 0), (.24 * k, .5 * k), (.2 * k, .52 * k)], s, '#ffe6b4', glow); m.lathe(x, y + .56 * k, z, [(.29 * k, 0), (.13 * k, .2 * k), (.03 * k, .24 * k), (.02 * k, .38 * k)], s, IRON)
def figure(m, x, y, z, h, far, col=LIGHT, turn=0, glow=0):      # a draped stone figure
    s = 4 if far else 6; g = dict(glow=glow); m.lathe(x, y, z, [(h * .15, 0), (h * .17, h * .06), (h * .12, h * .35), (h * .135, h * .5), (h * .10, h * .58), (h * .145, h * .74), (h * .12, h * .8), (h * .045, h * .83)], s, col, **g); m.ball(x, y + h * .90, z, h * .07, col, 6 if not far else 4, **g)
    if not far:
        a, b = math.cos(turn), math.sin(turn); m.rod((x + a * h * .13, y + h * .77, z + b * h * .13), (x + a * h * .24, y + h * .6, z + b * h * .24), h * .04, h * .035, 4, col); m.rod((x + a * h * .24, y + h * .6, z + b * h * .24), (x + a * h * .22, y + h * .82, z + b * h * .22), h * .035, h * .025, 4, col); m.rod((x - a * h * .13, y + h * .77, z - b * h * .13), (x - a * h * .17, y + h * .5, z - b * h * .17), h * .04, h * .03, 4, col)
def baluster_run(m, x0, x1, y, z, h, far, col=LIGHT, step=.36, both=True, t=.3):      # a stone balustrade from x0 to x1
    m.box((x0 + x1) / 2, y + h - .16, z, x1 - x0, .16, t + .08, col); m.box((x0 + x1) / 2, y, z, x1 - x0, .14, t, col)
    if far: m.box((x0 + x1) / 2, y + .14, z, x1 - x0, h - .3, t * .35, SHADE)
    else:
        n = max(1, round((x1 - x0) / step)); H = h - .3
        for i in range(n): m.lathe(x0 + (i + .5) * (x1 - x0) / n, y + .14, z, [(.07, 0), (.115, H * .3), (.05, H * .72), (.085, H)], 5, col)


# ---------------------------------------------------------------------------------------------------------------- the quays
DECK, WATER = -3.1, -5.0      # the lower quay and the water, from the street
def courses(m, x0, x1, y0, y1, z, far, face=1, h=.62, col=LIME):      # big dressed blocks, each its own shade; face 1: looks out along +z
    if far: ys = [(y0, y1)]
    else: n = max(1, round((y1 - y0) / h)); ys = [(y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n) for j in range(n)]
    for j, (a, b) in enumerate(ys):
        k = 1 if far else max(2, round((x1 - x0) / 1.5)); X = [x0] + [x0 + (x1 - x0) * (i + 1 - .5 * (j % 2)) / k for i in range(k - 1)] + [x1]
        for u, v in zip(X, X[1:]):
            q = [(u, a, z), (v, a, z), (v, b, z), (u, b, z)]; m.quad(*(q if face > 0 else [q[1], q[0], q[3], q[2]]), np.clip(rgb(col) * m.R.uniform(.86, 1.05) * (.72 if b < WATER + .9 else 1), 0, 255))
def quay(far, L=6.0):      # the right bank: flags to the parapet, the wall down to the lower quay, its deck, the wall into the water, an iron ring
    m = M(1); h = L / 2 + .02
    for i in range(1 if far else 4):
        n = 1 if far else 4
        for j in range(1 if far else 4): w = 4.7 if far else 1.175; u = -h + 2 * h * i / n; z = -4.6 + j * w; m.quad((u, .05, z), (u, .05, z + w), (u + 2 * h / n, .05, z + w), (u + 2 * h / n, .05, z), rgb('#a59a85') * m.R.uniform(.93, 1.05))
    courses(m, -h, h, DECK, .05, .42, far); m.box(0, -.12, .4, 2 * h, .2, .34, LIGHT)
    m.quad((-h, DECK, .42), (-h, DECK, 7.9), (h, DECK, 7.9), (h, DECK, .42), '#8f8672'); m.box(0, DECK, 7.7, 2 * h, .22, .5, LIGHT); courses(m, -h, h, -7.5, DECK, 7.92, far)
    if not far:
        [m.quad((x, DECK + .01, .5), (x, DECK + .01, 7.4), (x + .05, DECK + .01, 7.4), (x + .05, DECK + .01, .5), '#6f6857') for x in (-1.5, 0, 1.5)]; m.lathe(-1.7, DECK + .22, 7.7, [(.13, 0), (.13, .3), (.2, .36), (.2, .46), (.01, .5)], 8, IRON); m.ring(1.2, DECK - .7, 7.97, .2, .03, 10, IRON, sides=4)
    return m
def parapet(far, L=6.0):      # stone piers and a low kerb, slender iron between: the river is seen through it from the saddle
    m = M(2); m.box(-L / 2 + .3, 0, 0, .6, 1.02, .5, LIME); m.box(-L / 2 + .3, 1.0, 0, .74, .13, .64, LIGHT); m.box(.3, 0, 0, L - .6, .26, .42, LIGHT); g = '#2b3a36'; m.box(.3, .96, 0, L - .6, .055, .09, g); m.box(.3, .36, 0, L - .6, .035, .05, g)
    for i in range(6 if far else 17): x = -L / 2 + .75 + i * (L - .9) / (5 if far else 16); m.box(x, .26, 0, .03, .7, .03, g)
    if not far: [m.ring(-L / 2 + .75 + (i + .5) * (L - .9) / 8, .66, 0, .13, .014, 8, g, sides=3) for i in range(0, 8, 2)]
    return m
def pylon(far):      # where a bridge leaves the quay: a square pier with a great lantern
    m = M(3); m.box(0, -3.1, 0, 1.3, 5.2, 1.3, LIME); m.box(0, 0, 0, 1.5, .4, 1.5, LIGHT); m.box(0, 2.0, 0, 1.6, .28, 1.6, LIGHT); m.box(0, 2.28, 0, .8, .5, .8, LIME); lantern(m, 0, 2.78, 0, 5 if far else 8, 2.1); return wash(m, 0, 3, .3)
def bookstall(far):      # a bookseller's box, open for the evening: dark green, its lid up, books and prints, a lamp under the lid
    m = M(4); g, d = '#1d5038', '#143a29'; L = 1.92; m.box(0, .92, .12, L, .5, .85, g)
    m.quad((L / 2, 2.12, .1), (-L / 2, 2.12, .1), (-L / 2, 1.42, .54), (L / 2, 1.42, .54), g, both=True); m.box(0, 2.08, -.28, L, .05, .85, g); m.quad((-L / 2, 2.07, -.68), (L / 2, 2.07, -.68), (L / 2, 2.07, .1), (-L / 2, 2.07, .1), '#ffdf9e', .55, both=True)
    for q in (-1, 1): m.box(q * (L / 2 - .02), 1.42, .1, .04, .68, .8, d)
    cols = ['#b23a34', '#e0c36a', '#2f5f8a', '#f0e6d0', '#7b3b5e', '#3f7a5a', '#d98a3e', '#efe9dc']
    if far: m.box(0, 1.42, .0, L - .1, .3, .5, '#c98f5a', glow=.4)
    else:
        x = -L / 2 + .08
        while x < L / 2 - .14: w = m.R.uniform(.05, .11); m.box(x + w / 2, 1.42, .1, w, m.R.uniform(.22, .32), .2, cols[m.R.integers(8)], glow=.38); x += w + .008
        for i in range(5): m.box(-L / 2 + .25 + i * .36, 1.42, -.2, .3, .05, .34, cols[(i * 3 + 1) % 8], glow=.38); m.box(-.7 + i * .35, 1.5, .47, .27, .36, .02, cols[(i * 5 + 3) % 8], glow=.42)
        m.box(L / 2 + .3, .45, -.75, .4, .05, .4, d); [m.rod((L / 2 + .3 + a * .17, 0, -.75 + b * .17), (L / 2 + .3 + a * .17, .45, -.75 + b * .17), .02, .02, 4, IRON) for a in (-1, 1) for b in (-1, 1)]
    return m
def quaylamp(far):      # small standards along the water, below
    m = M(5); s = 5 if far else 8; m.lathe(0, 0, 0, [(.18, 0), (.16, .3), (.08, .5), (.055, 2.9), (.1, 3.0)], s, IRON); lantern(m, 0, 3.0, 0, s, 1.15); return m
def farquay(far, L=20.0):      # the left bank, seen across the water: a low wall, the walk under it, the high wall, its parapet and lamps, the street's flags
    m = M(6); h = L / 2 + .05; courses(m, -h, h, -7.5, -3.3, -.02, 1, -1, col=LIME); m.box(0, -3.3, .3, 2 * h, .25, .7, LIGHT); m.quad((-h, -3.3, 0), (-h, -3.3, 9), (h, -3.3, 9), (h, -3.3, 0), '#8f8672')
    for j in range(3): y = -3.3 + j * 1.13; m.quad((h, y, 9), (-h, y, 9), (-h, y + 1.13, 9), (h, y + 1.13, 9), rgb(LIME) * (.84 + .07 * j))
    m.box(0, .05, 9.1, 2 * h, .85, .42, LIGHT); m.box(0, -.12, 8.95, 2 * h, .18, .5, LIGHT); m.quad((-h, .06, 9), (-h, .06, 24), (h, .06, 24), (h, .06, 9), '#8a8272')
    for x in (-5, 5): m.box(x, 0, 9.1, .7, 1.05, .6, LIGHT); m.lathe(x, 1.05, 9.1, [(.12, 0), (.06, .3), (.05, 2.6)], 4, IRON); m.lathe(x, 3.6, 9.1, [(.16, 0), (.34, .62), (.05, .9)], 5, '#ffe6b4', 1)
    m.lathe(0, -3.05, 2.2, [(.1, 0), (.05, .4), (.05, 2.4)], 4, IRON); m.lathe(0, -.7, 2.2, [(.14, 0), (.28, .5), (.05, .7)], 5, '#ffdca0', 1)
    for x in (-5, 5): pool(m, x, -1.6, 8.94, 4.6, 1.55, np.array(rgb(LIME) * .91), .5)
    return m


# ---------------------------------------------------------------------------------------------------------------- the bridges: x along, the river's flow across
def arch_bay(L, W, rise=3.4, n=12, deck=.75, pier=2.6, col=LIME):      # one low arch and half a pier at each end; the deck at y = 0 (its road), the water 5.7 under it
    def f(far):
        m = M(11); k = 6 if far else n; a = L / 2 - pier / 2; T = np.linspace(-1, 1, k + 1); X = a * T; spr = -4.6; Rr = (a * a + rise * rise) / (2 * rise); Y = spr + rise - Rr + np.sqrt(Rr * Rr - X * X)
        for z, s in ((-W / 2, -1), (W / 2, 1)):
            for i in range(k):
                q = [(X[i], Y[i], z), (X[i + 1], Y[i + 1], z), (X[i + 1], -.35, z), (X[i], -.35, z)]; m.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), rgb(col) * (.95 + .05 * (i % 2)))
                if not far:      # the ring of the arch, proud of the wall
                    o = z + s * .12; q = [(X[i], Y[i], o), (X[i + 1], Y[i + 1], o), (X[i + 1] * 1.0, min(-.4, Y[i + 1] + .62), o), (X[i], min(-.4, Y[i] + .62), o)]; m.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), rgb(LIGHT) * (.92 + .1 * (i % 2)))
            for q in (-1, 1): x0, x1 = sorted((q * a, q * L / 2)); p = [(x0, -8, z), (x1, -8, z), (x1, -.35, z), (x0, -.35, z)]; m.quad(*(p if s > 0 else [p[1], p[0], p[3], p[2]]), col)
            for q in (-1, 1): m.lathe(q * L / 2, -8, z, [(pier * .62, 0), (pier * .62, 4.6), (pier * .2, 5.6), (.05, 5.7)], 6 if far else 10, LIGHT)      # a cutwater round the pier's nose
            m.box(0, -.4, z + s * .1, L, .34, .75, LIGHT); baluster_run(m, -L / 2 + .5, L / 2 - .5, -.06, z + s * .02, 1.0, 1 if far or L > 30 else 0, LIGHT, .55)
            for q in (-1, 1): m.box(q * (L / 2 - .28), -.06, z + s * .02, .56, 1.15, .6, LIGHT)
        for i in range(k): m.quad((X[i], Y[i], W / 2), (X[i], Y[i], -W / 2), (X[i + 1], Y[i + 1], -W / 2), (X[i + 1], Y[i + 1], W / 2), rgb(SHADE) * .9, .16)
        for q in (-1, 1): m.quad((q * a, -8, -q * W / 2), (q * a, -8, q * W / 2), (q * a, spr, q * W / 2), (q * a, spr, -q * W / 2), SHADE, .12, both=True)
        m.quad((-L / 2, 0, -W / 2), (-L / 2, 0, W / 2), (L / 2, 0, W / 2), (L / 2, 0, -W / 2), '#6b6862')
        for s in (-1, 1): m.box(0, 0, s * (W / 2 - 1.7), L, .14, 3.0, '#aca28f')
        for i, v in enumerate(m.V):      # lamps under each arch, and at the piers' feet
            if m.K[i][0] < 60 and v[1] < -.36 and abs(v[2]) >= W / 2 - 2: g = .05 + .26 * max(0, 1 - (v[1] + 5) / 4.6); m.K[i] = (round(255 * g), 0, 0, 0); m.C[i] = m.C[i] * .6 + rgb('#ffb562') * .3
        return m
    return f
HUMP = lambda x, L=126.73, h=2.5: h * (1 - (2 * x / L) ** 2)
def humped(far, L=126.73, W=17.0, N=5):      # the oldest one: five round-shouldered arches, its back arched like a cat's, so that it stands up over the quay
    m = M(14); B = L / N; pier = 3.4; k = 6 if far else 12; a = B / 2 - pier / 2
    for b in range(N):
        cx = -L / 2 + (b + .5) * B; T = np.linspace(-1, 1, k + 1); X = cx + a * T; spr = -4.4; rise = HUMP(cx) - 1.3 - spr; Y = spr + rise * np.sqrt(np.maximum(0, 1 - (np.abs(T)) ** 2.3)); E = np.linspace(cx - B / 2, cx + B / 2, 2 * k + 1)
        for s in (-1, 1):
            z = s * W / 2; f = lambda q: q if s > 0 else [q[1], q[0], q[3], q[2]]
            for i in range(k):
                x0, x1 = X[i], X[i + 1]; m.quad(*f([(x0, Y[i], z), (x1, Y[i + 1], z), (x1, HUMP(x1) - .3, z), (x0, HUMP(x0) - .3, z)]), rgb(LIME) * (.94 + .06 * (i % 2)))
                if not far: o = z + s * .13; m.quad(*f([(x0, Y[i], o), (x1, Y[i + 1], o), (cx + (x1 - cx) * 1.05, Y[i + 1] + .6, o), (cx + (x0 - cx) * 1.05, Y[i] + .6, o)]), rgb(LIGHT) * (.92 + .1 * (i % 2)))
            for q in (-1, 1): e0, e1 = sorted((cx + q * a, cx + q * B / 2)); m.quad(*f([(e0, -8, z), (e1, -8, z), (e1, HUMP(e1) - .3, z), (e0, HUMP(e0) - .3, z)]), LIME)
            if b: m.lathe(cx - B / 2, -8, z, [(pier * .6, 0), (pier * .6, 5.2), (pier * .25, 6.6), (.05, 6.8)], 6 if far else 10, LIGHT); win(m, cx - B / 2, 1.3, -1.0, HUMP(cx - B / 2) - 1.0, 0, 2, 1) if 0 else None
            n = 4 if far else 8
            for i in range(n):      # cornice and parapet, following the back
                x0, x1 = cx - B / 2 + B * i / n, cx - B / 2 + B * (i + 1) / n; h0, h1 = HUMP(x0), HUMP(x1)
                for lo, hi, o, c in ((-.42, -.05, .42, LIGHT), (-.05, .95, .12, LIME), (.95, 1.1, .24, LIGHT)): zo = z + s * o; m.quad(*f([(x0, h0 + lo, zo), (x1, h1 + lo, zo), (x1, h1 + hi, zo), (x0, h0 + hi, zo)]), c); zi = z - s * (o + .3); (m.quad(*f([(x1, h1 + lo, zi), (x0, h0 + lo, zi), (x0, h0 + hi, zi), (x1, h1 + hi, zi)]), c) if hi > 0 else None); m.quad((x0, h0 + hi, max(zo, zi)), (x1, h1 + hi, max(zo, zi)), (x1, h1 + hi, min(zo, zi)), (x0, h0 + hi, min(zo, zi)), c)
        for i in range(k): m.quad((X[i], Y[i], W / 2), (X[i], Y[i], -W / 2), (X[i + 1], Y[i + 1], -W / 2), (X[i + 1], Y[i + 1], W / 2), rgb(SHADE) * .95, .3)
        for i in range(6): x0, x1 = cx - B / 2 + B * i / 6, cx - B / 2 + B * (i + 1) / 6; m.quad((x0, HUMP(x0), -W / 2), (x0, HUMP(x0), W / 2), (x1, HUMP(x1), W / 2), (x1, HUMP(x1), -W / 2), '#77726a')
        for q in (-1, 1): m.quad((cx + q * a, -8, -W / 2), (cx + q * a, -8, W / 2), (cx + q * a, spr, W / 2), (cx + q * a, spr, -W / 2), SHADE, .25, both=True)
    for i, v in enumerate(m.V):
        if m.K[i][0] < 60 and abs(v[2]) >= W / 2 - .1: g = .05 + .27 * max(0, 1 - max(0, v[1] + 4.6) / 6.5); m.K[i] = (round(255 * g), 0, 0, 0); m.C[i] = m.C[i] * .6 + rgb('#ffb562') * .3
    return m
def bridgelamp(far):      # a candelabrum on a pier: three lanterns
    m = M(12); s = 5 if far else 8; m.box(0, 0, 0, .8, 1.25, .8, LIGHT); m.lathe(0, 1.25, 0, [(.3, 0), (.2, .25), (.12, .5), (.16, .9), (.08, 1.2), (.07, 2.7), (.13, 2.8), (.05, 3.4)], s, IRON); lantern(m, 0, 3.4, 0, s, 1.5)
    for q in (-1, 1): m.rod((0, 2.75, 0), (q * .8, 2.95, 0), .045, .04, 4, IRON); lantern(m, q * .8, 2.95, 0, s, 1.25)
    return m
def footbridge(far, L=132.0, W=8.0):      # one leap of iron: two flat ribs, struts, a deck that rises to meet them, timber boards, light in the handrail
    m = M(13); n = 16 if far else 28; X = np.linspace(-L / 2, L / 2, n + 1); t = X / (L / 2); D = 1.9 * (1 - t * t); A = -3.9 + 5.1 * (1 - t * t); g = '#7f9188'
    for z in (-2.9, 2.9):
        for i in range(n):
            for q, w, h in ((A, .5, .62),): a, b = (X[i], q[i], z), (X[i + 1], q[i + 1], z); m.quad((a[0], a[1] - h, z - w / 2), (b[0], b[1] - h, z - w / 2), (b[0], b[1], z - w / 2), (a[0], a[1], z - w / 2), g, .22, both=True); m.quad((a[0], a[1] - h, z + w / 2), (b[0], b[1] - h, z + w / 2), (b[0], b[1], z + w / 2), (a[0], a[1], z + w / 2), g, .22, both=True); m.quad((a[0], a[1] - h, z - w / 2), (a[0], a[1] - h, z + w / 2), (b[0], b[1] - h, z + w / 2), (b[0], b[1] - h, z - w / 2), g, .3, both=True)
            if i % 2 == 0 and D[i] - A[i] > .5: m.rod((X[i], A[i], z), (X[min(n, i + 1)], D[min(n, i + 1)] - .3, z), .09, .09, 4, g); m.rod((X[i], A[i], z), (X[max(0, i - 1)], D[max(0, i - 1)] - .3, z), .09, .09, 4, g)
    for i in range(n):
        a, b = (X[i], D[i]), (X[i + 1], D[i + 1]); m.quad((a[0], a[1], -W / 2), (a[0], a[1], W / 2), (b[0], b[1], W / 2), (b[0], b[1], -W / 2), rgb('#8a6a48') * (.92 + .12 * (i % 2)), .10); m.quad((a[0], a[1] - .3, -W / 2), (b[0], b[1] - .3, -W / 2), (b[0], b[1] - .3, W / 2), (a[0], a[1] - .3, W / 2), '#59645f', .12, both=True)
        for z in (-W / 2, W / 2):
            m.quad((a[0], a[1] - .34, z), (b[0], b[1] - .34, z), (b[0], b[1] + .03, z), (a[0], a[1] + .03, z), g, both=True); m.quad((a[0], a[1] + 1.02, z), (b[0], b[1] + 1.02, z), (b[0], b[1] + 1.12, z), (a[0], a[1] + 1.12, z), '#ffdca0', .95, both=True); m.rod((a[0], a[1], z), (a[0], a[1] + 1.05, z), .035, .035, 3, g)
            if not far: [m.quad((a[0], a[1] + y, z), (b[0], b[1] + y, z), (b[0], b[1] + y + .03, z), (a[0], a[1] + y + .03, z), g, both=True) for y in (.3, .55, .8)]
    return m


# ---------------------------------------------------------------------------------------------------------------- what floats
def hull(m, L, W, h, col, bow=.22, y0=-.5, band=None):      # pointed at −z, square behind
    n = 7; Z = [-L / 2 + L * bow * (i / (n - 1)) ** 1.0 for i in range(n)] + [L / 2]; X = [W / 2 * math.sin(math.pi / 2 * i / (n - 1)) ** .8 + .04 for i in range(n)] + [W / 2 * .92]
    for (z0, x0), (z1, x1) in zip(zip(Z, X), list(zip(Z, X))[1:]):
        for s in (-1, 1):
            r0, r1 = h + (.5 if z0 == Z[0] else .0), h; q = [(s * x0 * .86, y0, z0), (s * x1 * .86, y0, z1), (s * x1, r1, z1), (s * x0, r0, z0)]; m.quad(*(q if s < 0 else [q[1], q[0], q[3], q[2]]), col, 0, .3)
            if band: q = [(s * x0 * 1.01, r0 - .28, z0), (s * x1 * 1.01, r1 - .28, z1), (s * x1 * 1.01, r1 - .08, z1), (s * x0 * 1.01, r0 - .08, z0)]; m.quad(*(q if s < 0 else [q[1], q[0], q[3], q[2]]), band, .25)
        m.quad((-x0, h - .05, z0), (-x1, h - .05, z1), (x1, h - .05, z1), (x0, h - .05, z0), '#5a4a3a')
    m.quad((W * .46, y0, L / 2), (-W * .46, y0, L / 2), (-W * .46, h, L / 2), (W * .46, h, L / 2), col, both=True)
def peniche(kind):      # a barge people live on: a long low house with lit windows, a wheelhouse, plants, a string of lamps
    def f(far):
        m = M(20 + kind); c, b, w = (('#1f3a5a', '#e8e2d2', '#f0ead9'), ('#7a2a2a', '#e3b64e', '#e9dcc0'), ('#1f4a3a', '#e8e2d2', '#d9c9a4'))[kind]; L = 34; hull(m, L, 5.2, 1.35, c, .16, band=b); m.box(0, 1.3, 1.5, 4.2, 1.15, 19, w); m.box(0, 2.45, 1.5, 4.5, .12, 19.4, '#5b6a72'); m.box(0, 1.3, 13.2, 3.5, 2.3, 3.4, w); m.box(0, 3.6, 13.2, 4.0, .14, 4.0, c)
        for s in (-1, 1):
            for i in range(8): z = -6.5 + i * 2.25; q = [(s * 2.13, 1.65, z), (s * 2.13, 1.65, z + 1.25), (s * 2.13, 2.22, z + 1.25), (s * 2.13, 2.22, z)]; m.quad(*q, '#ffcf8c', .95 if i % 3 else .5, both=True)
            m.quad((s * 1.78, 2.4, 11.8), (s * 1.78, 2.4, 14.6), (s * 1.78, 3.35, 14.6), (s * 1.78, 3.35, 11.8), '#ffd89c', .8, both=True)
        m.rod((0, 1.3, -14), (0, 5.6, -14), .07, .05, 4, '#8a6a48'); pts = [(0, 5.5 - 2.0 * (i / 9) + -1.3 * math.sin(math.pi * i / 9) * .5, -14 + 25.4 * i / 9) for i in range(10)]
        for p in pts[1:]: m.ball(*p, .13, '#ffe2a8', 4, 1)
        for i in range(3 if far else 7): x = (-1) ** i * 1.4; z = -12.5 + i * .8; m.lathe(x, 1.3, z, [(.24, 0), (.3, .45)], 6, '#a3583c'); m.ball(x, 2.0, z, .42, ['#3f6a3a', '#557a3a', '#c2506a'][i % 3], 6)
        m.box(0, 2.57, 4, 1.3, .06, 1.3, '#d9b98a'); return m
    return f
def riverboat(far):      # the glass boat of every evening: a long low hall of light
    m = M(25); L, W = 46, 7.0; hull(m, L, W, 1.15, '#f2efe6', .17, band='#c0392f'); z0, z1 = -14, 18; N = 8 if far else 16
    for s in (-1, 1):
        for i in range(N):
            a, b = z0 + (z1 - z0) * i / N, z0 + (z1 - z0) * (i + 1) / N; q = [(s * 3.0, 1.2, a), (s * 3.0, 1.2, b), (s * 2.35, 3.0, b), (s * 2.35, 3.0, a)]; m.quad(*q, '#ffdca2', .95, both=True); q = [(s * 2.35, 3.0, a), (s * 2.35, 3.0, b), (0, 3.35, b), (0, 3.35, a)]; m.quad(*q, '#cfe0ea' if i % 2 else '#ffe9c4', .55, .5, both=True); m.rod((s * 3.04, 1.2, a), (s * 2.38, 3.02, a), .05, .05, 3, '#f2efe6')
            if not far: m.box(s * 1.6, 1.15, (a + b) / 2, 1.9, .75, .7, '#a83a30', glow=.5)
        m.quad((s * 3.03, 1.05, z0), (s * 3.03, 1.05, z1), (s * 3.03, 1.2, z1), (s * 3.03, 1.2, z0), '#fff0cc', 1, both=True)
    m.quad((2.9, 1.2, z0), (-2.9, 1.2, z0), (-2.3, 3.0, z0), (2.3, 3.0, z0), '#ffdca2', .8, both=True); m.box(0, 1.1, -16.5, 2.6, 2.0, 2.4, '#f2efe6'); m.box(0, 2.0, -16.5, 2.66, .8, 2.46, '#ffe4b0', glow=.8); m.box(0, 1.1, 20.2, 5, .9, 3, '#f2efe6')
    for x, c in ((-1.2, '#d8382e'), (1.2, '#3fb86a')): m.ball(x, 3.3, -16.6, .16, c, 5, 1)
    for i in range(3): m.lathe(-1.4 + i * 1.4, 1.95, 21.8, [(.03, 0), (.03, 1.5)], 3, IRON)
    m.box(-1.0, 2.9, 21.8, .8, .55, .03, '#27408b'); m.box(-.2, 2.9, 21.8, .8, .55, .03, '#f4f1ea'); m.box(.6, 2.9, 21.8, .8, .55, .03, '#c8302a'); return m


# ---------------------------------------------------------------------------------------------------------------- the left bank
def house(kind):      # a Paris front of six floors and a slate roof: stone, balconies on the second and fifth, half its windows lit
    W, bays, G = ((16.0, 5, 3.9), (12.6, 4, 3.7), (19.2, 6, 4.0))[kind % 3]
    def f(far):
        m = M(40 + kind); D = 13; w = W / bays; H = [0, 4.4, 7.4, 11.0, 14.2, 17.2, 20.0]; col = rgb(['#dccfb2', '#d3c5a8', '#e4d9c0', '#cfc2a6', '#ded0b0'][kind % 5]); top = H[-1]; lit = lambda: int(m.R.choice([0, 1, 2], p=[.36, .22, .42]))
        m.quad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, top, 0), (W / 2, top, 0), col)
        for s in (-1, 1): m.quad(*[(s * W / 2, y, z) for y, z in ((0, 0), (0, D), (top + 3.6, D), (top + 3.6, 1.8), (top, 0))][:4], col * .84, both=True); m.box(s * (W / 2 - .6), top + 3, 3.5, .9, 3.2, 1.6, '#a86a4c'); [m.lathe(s * (W / 2 - .6), top + 6.2, 3.1 + k * .4, [(.13, 0), (.1, .5)], 4, '#b5603c') for k in range(3)]
        slope(m, -W / 2, W / 2, top + .3, top + 4.2, -.1, 1.9, SLATE); m.quad((W / 2, top + 4.2, 1.9), (-W / 2, top + 4.2, 1.9), (-W / 2, top + 5.4, 6), (W / 2, top + 5.4, 6), ZINC)
        for y, o, t in ((H[1] - .3, .3, .3), (H[2], .8, .16), (H[5], .7, .16), (top - .1, .55, .45)): bx(m, -W / 2, W / 2, y, y + t, -o, 0, LIGHT, sides=False, under=True)
        for y in (H[2] + .16, H[5] + .16): R(m, -W / 2 + .1, W / 2 - .1, y, y + .85, -.7 if y < 12 else -.6, '#1c2226', 0, 0) if far else [R(m, x - .03, x + .03, y, y + .9, -.72 if y < 12 else -.62, '#1c2226') for x in np.arange(-W / 2 + .2, W / 2, .28)] + [R(m, -W / 2 + .1, W / 2 - .1, y + .84, y + .92, -.72 if y < 12 else -.62, '#1c2226')]
        for i in range(bays):
            x = -W / 2 + (i + .5) * w; win(m, x, w * .74, .3, 3.5, -.03, 0 if m.R.random() < .7 else 1, 1); R(m, x - w * .4, x + w * .4, 3.3, 3.95, -.08, ['#1f4a35', '#6b2226', '#22314a', '#3a2a20'][(kind + i // 2) % 4])
            for j in range(1, 6): y0, y1 = H[j] + (.1 if j in (2, 5) else .75), H[j + 1] - .55; bx(m, x - .78, x + .78, y0 - .1, y1 + .2, -.09, 0, LIGHT, sides=False, top=False) if not far else None; win(m, x, 1.16, y0, y1, -.12, lit(), 1)
            bx(m, x - .75, x + .75, top + .5, top + 3.0, -.05, 1.6, LIGHT); win(m, x, 1.0, top + .8, top + 2.6, -.09, lit(), 1); slope(m, x - .9, x + .9, top + 3.0, top + 3.5, -.15, 1.6, ZINC)
        return wash(m, 0, 13, .30, .035)
    return f
def orsay_bay(far, B=12.6):      # the great station by the river: a tall arch of light in each bay, columns between, a lantern roof of glass behind
    m = M(60); n = 7 if far else 14; H = 20.0; opening(m, 0, 8.4, 1.0, 9.6, 16.2, 0, 1.6, LIME, False, n, ('#ffd08a', '#fff0cc'), .95, B, .7); R(m, -B / 2, B / 2, 0, 1.0, 0, LIGHT); bx(m, -B / 2, B / 2, 16.2, 17.2, -.9, 0, LIGHT, under=True); R(m, -B / 2, B / 2, 17.2, 19.0, -.2, LIME); bx(m, -B / 2, B / 2, 19.0, 19.6, -.8, 0, LIGHT, under=True)
    for x in np.arange(-3.15, 3.2, 1.05): R(m, x - .06, x + .06, 1.0, 13.2, 1.52, '#5d5648')
    for y in (4.2, 7.0, 9.6, 11.6): R(m, -4.2, 4.2, y, y + .14, 1.52, '#5d5648')
    for q in (-1, 1): m.lathe(q * (B / 2 - 1.0), 1.0, -.7, [(.85, 0), (.7, .5), (.62, .7), (.52, 13.6), (.8, 14.4), (.85, 15.2)], 6 if far else 10, LIGHT); bx(m, q * (B / 2 - 1.0) - 1, q * (B / 2 - 1.0) + 1, 0, 1.0, -1.5, 0, LIGHT)
    figure(m, 0, 19.6, .2, 4.2, far, LIGHT); m.box(0, 13.6, -.35, 1.6, 2.4, .7, LIGHT)
    if not far: baluster_run(m, -B / 2, B / 2, 19.6, .5, 1.0, 1, LIGHT)
    P_ = [(19.6, 4), (25, 6.5), (28.4, 11), (29.6, 17)]
    for (y0, z0), (y1, z1) in zip(P_, P_[1:]): slope(m, -B / 2, B / 2, y0, y1, z0, z1, '#ffd9a0' if y0 < 28 else ZINC)
    for i, v in enumerate(m.V):
        if v[2] > 3.9 and v[1] > 19.5 and tuple(np.round(m.C[i])) == tuple(rgb('#ffd9a0')): m.K[i] = (115, 0, 90, 0)
    for x in (np.arange(-B / 2, B / 2, 2.1) if not far else (-B / 2, 0)):
        for (y0, z0), (y1, z1) in zip(P_[:3], P_[1:3]): m.quad((x + .18, y0, z0 - .08), (x, y0, z0 - .08), (x, y1, z1 - .08), (x + .18, y1, z1 - .08), '#6a6f70')
    return wash(m, 0, 24, .5, .14)
def orsay_clock(far):      # its end pavilion: the clock, eight metres across, lit from inside
    m = M(61); W, H, D = 21.0, 27.0, 24.0; s = 16 if far else 32; bx(m, -W / 2, W / 2, 0, H, 0, D, LIME); opening(m, 0, 7.4, .6, 6.2, 11.4, -.3, 1.2, LIME, False, 7 if far else 12, ('#ffd08a', '#fff0cc'), .95, 13, .6)
    for q in (-1, 1):
        for x in (6.2, 9.6): m.lathe(q * x, 0, -.8, [(.9, 0), (.8, .8), (.62, 1.2), (.52, 13.4), (.85, 14.2)], 6 if far else 10, LIGHT)
        win(m, q * 7.9, 1.8, 2, 6, -.05, 0, far); win(m, q * 7.9, 1.8, 8, 12, -.05, 1, far); figure(m, q * 8, 27.8, 1.5, 4.4, far); m.quad(*[(q * (W / 2 + .02), y, z) for y, z in ((3, 5), (3, 19), (12, 19), (12, 5))], '#ffd08a', .7, both=True)
    bx(m, -W / 2 - .3, W / 2 + .3, 13.6, 14.6, -1.5, 0, LIGHT, under=True); bx(m, -W / 2 - .4, W / 2 + .4, 26.6, 27.8, -1.0, D, LIGHT, under=True)
    # the clock: a stone ring, a dial of milk glass, twelve marks, two hands at ten to nine
    cy, cz = 20.6, -.9; m.lathe(0, cy, cz + .9, [(5.4, 0), (5.4, 1.0), (4.9, 1.25), (4.5, 1.0), (4.5, .7)], s, LIGHT, axis=(0, 0, -1)); m.lathe(0, cy, cz + .1, [(4.55, 0, '#ffe2a6'), (3, .02, '#fff2d2'), (.02, .04, '#fffaf0')], s, '#fff2d2', 1, axis=(0, 0, -1)); face = lambda a, r0, r1, w: m.quad(*[(math.sin(a) * r + math.cos(a) * u, cy + math.cos(a) * r - math.sin(a) * u, cz - .16) for r, u in ((r0, -w), (r0, w), (r1, w), (r1, -w))], '#2b2620', both=True)
    for i in range(12): face(-i * math.pi / 6, 3.45, 4.2, .2 if i % 3 == 0 else .11)
    face(-2 * math.pi * (8 + 50 / 60) / 12, -.5, 2.4, .2); face(-2 * math.pi * 50 / 60, -.7, 3.6, .13); m.ring(0, cy, cz - .1, 4.62, .12, s, GILT, sides=4)
    Q = [(W / 2, 0), (W / 2 - 1.2, 2.6), (W / 2 - 3.4, 5.6), (W / 2 - 6.4, 7.6)]
    for (a, y0), (b, y1) in zip(Q, Q[1:]):      # a curved slate dome, square in plan
        for c, e in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): z = lambda v, r: D / 2 + v * (D / 2 - W / 2 + r); m.quad((e[0] * a, H + .8 + y0, z(e[1], a)), (c[0] * a, H + .8 + y0, z(c[1], a)), (c[0] * b, H + .8 + y1, z(c[1], b)), (e[0] * b, H + .8 + y1, z(e[1], b)), SLATE)
    m.box(0, H + 8.4, D / 2, 8.6, .5, 11, LIGHT); m.box(0, H + 8.9, D / 2, 5, 1.6, 7, '#ffdca0', glow=.6); m.lathe(0, H + 10.5, D / 2, [(3.2, 0), (1.4, 1.4), (.1, 2), (.06, 6)], 8, SLATE); bx(m, -2.4, 2.4, H + .8, H + 5, -.3, 4, LIGHT); m.lathe(0, H + 3.2, -.36, [(1.3, 0), (.02, .02)], 12, '#ffe2a6', .9, axis=(0, 0, -1)); return wash(m, 0, 30, .5, .16)
def temple(far):      # the assembly over the bridge: twelve columns under a pediment, washed in light
    m = M(62); W, H = 36, 15.5; [bx(m, -W / 2 - 1.5 - i * .5, W / 2 + 1.5 + i * .5, 0, 3.2 - i * .53, -9 - i * .7, 0, LIGHT) for i in range(6)]; bx(m, -W / 2, W / 2, 3.2, H, 0, 12, LIME)
    for i in range(12): x = -W / 2 + 1.5 + i * (W - 3) / 11; m.lathe(x, 3.2, -6.6, [(1.05, 0), (.92, .5), (.8, 10.2), (1.1, 11.2), (1.1, 11.6)], 6 if far else 12, LIGHT); R(m, x - .8, x + .8, 4, 12, -.05, '#ffcf8c', .7) if i % 2 else None
    bx(m, -W / 2, W / 2, 14.8, 17, -7.8, 0, LIGHT, under=True); bx(m, -W / 2 - .5, W / 2 + .5, 17, 17.7, -8.5, 0, LIGHT, under=True); m.add([(W / 2, 17.7, -7.7), (-W / 2, 17.7, -7.7), (0, 23.6, -7.7)], [(0, 0, -1)] * 3, rgb(LIME), [0, 1, 2])
    for q in (-1, 1): m.quad((0, 24.4, -8.4), (0, 24.4, 6), (q * (W / 2 + .8), 17.6, 6), (q * (W / 2 + .8), 17.6, -8.4), LIGHT, both=True)
    for i in range(9): x = -9.6 + i * 2.4; figure(m, x, 17.8, -8.0, 4.4 - abs(x) * .30, 1)
    for q in (-1, 1): m.box(q * 22, 0, 3, 8, 11, 8, LIME); figure(m, q * 21, 0, -10, 6, far); m.rod((q * 8, 24, 0), (q * 8, 24, 0.1), .1, .1, 4, IRON)
    m.rod((0, 24, 0), (0, 32, 0), .1, .07, 4, IRON); [m.box(.45 + i * .9, 29.6, 0, .9, 2, .05, c, glow=.3) for i, c in enumerate(('#27408b', '#f4f1ea', '#c8302a'))]; return wash(m, 0, 26, .62, .22)
def dome(far):      # the academy down the river: a drum of light, a dome ribbed with gold, two wings curving to the quay
    m = M(63); s = 14 if far else 28; m.box(0, 0, 4, 26, 16, 20, LIME); [m.lathe(-9 + i * 6, 0, -7, [(1.0, 0), (.85, .6), (.72, 12), (1.0, 13)], 7 if far else 10, LIGHT) for i in range(4)]; bx(m, -11, 11, 13, 15.6, -8, -6, LIGHT, under=True); m.add([(11.4, 15.6, -8), (-11.4, 15.6, -8), (0, 20.4, -8)], [(0, 0, -1)] * 3, rgb(LIGHT), [0, 1, 2]); [m.quad((0, 20.8, -8.3), (0, 20.8, -2), (q * 12, 15.6, -2), (q * 12, 15.6, -8.3), LIGHT, both=True) for q in (-1, 1)]
    m.lathe(0, 16, 4, [(9.6, 0), (9.6, 1.2), (8.8, 1.4), (8.8, 9.6), (9.8, 10), (9.8, 10.8)], s, LIME)
    for i in range(12): a = i * math.pi / 6; c, q = math.cos(a), math.sin(a); u = np.array([-q, 0, c]); o = np.array([c * 8.95, 18.6, 4 + q * 8.95]); m.quad(o - u * .9, o + u * .9, o + u * .9 + [0, 5.6, 0], o - u * .9 + [0, 5.6, 0], '#ffdc9c', .95, both=True)
    m.lathe(0, 26.8, 4, [(9.2, 0), (9.0, 2.6), (7.9, 5.8), (5.6, 8.8), (2.6, 10.6), (2.0, 10.8)], s, SLATE)
    for i in range(12):
        a = i * math.pi / 6 + .26; pr = [(9.3, 26.8), (9.1, 29.4), (8.0, 32.6), (5.7, 35.7), (2.7, 37.5)]
        for (r0, y0), (r1, y1) in zip(pr, pr[1:]): m.rod((math.cos(a) * r0, y0, 4 + math.sin(a) * r0), (math.cos(a) * r1, y1, 4 + math.sin(a) * r1), .22, .2, 3 if far else 4, GILT)
    m.lathe(0, 37.4, 4, [(2.4, 0), (2.4, .5), (1.8, .6), (1.8, 4.2), (2.3, 4.6), (1.4, 6), (.12, 7.4), (.08, 10.5)], 8, GILT, .45)
    for q in (-1, 1):
        for i in range(5): x, z = q * (15.5 + i * 5.6), -4 - i * i * .55; m.box(x, 0, z + 4, 6.2, 13.5, 9, LIME); win(m, x, 2, 1, 5, z - .55, 0, 1); win(m, x, 1.8, 7, 11, z - .55, i % 3, 1); m.box(x, 13.5, z + 4, 6.6, .6, 9.6, LIGHT); m.box(x, 14.1, z + 4, 6.0, 3.4, 7, SLATE)
        m.box(q * 43, 0, -11, 11, 17, 14, LIME); m.box(q * 43, 17, -11, 11.8, .7, 14.8, LIGHT); m.lathe(q * 43, 17.6, -11, [(8, 0), (5.6, 5.6), (.3, 6)], 4, SLATE); [win(m, q * 43 + x, 1.8, y, y + 4, -18.05, 0, 1) for x in (-3, 0, 3) for y in (2, 8.6)]
    return wash(m, 0, 26, .6, .2)


# ---------------------------------------------------------------------------------------------------------------- the palace
B6 = 6.0
def lv_bay(kind):      # six metres of palace front, half its roof: an arched ground floor, tall windows under little gables, an attic, a balustrade, a slate roof with dormers
    def f(far):
        m = M(80 + kind); w = B6; H = 19.5; g = [(0, 1), (1, 0), (0, 0)][kind % 3]
        opening(m, 0, 2.7, .2, 3.9, 6.4, 0, .7, LIME, False, 5 if far else 10, ('#ffc87c', '#ffe6b8'), .95, w, 0 if far else .35); R(m, -w / 2, w / 2, -2.5, .2, 0, SHADE)
        bx(m, -w / 2, w / 2, 6.4, 7.1, -.35, 0, LIGHT, sides=False, under=True); R(m, -w / 2, w / 2, 7.1, H - 1.2, 0, LIME)
        for s in (-1, 1): bx(m, *sorted((s * w / 2, s * (w / 2 - .42))), 0, H - 1.2, -.28, 0, LIGHT, top=False)      # half a pilaster each side
        bx(m, -1.35, 1.35, 7.4, 12.6, -.14, 0, LIGHT, top=False, sides=not far); win(m, 0, 1.9, 7.9, 12.2, -.18, g[0], far); win(m, 0, 1.6, 14.4, 17.6, -.12, g[1] if kind != 1 else 2, far)
        m.add([(1.75, 12.6, -.42), (-1.75, 12.6, -.42), (0, 13.6, -.42)], [(0, 0, -1)] * 3, rgb(LIGHT), [0, 1, 2]); bx(m, -1.75, 1.75, 12.45, 12.7, -.42, 0, LIGHT, under=True, sides=False)
        if not far: [R(m, a, b, 14.2, 17.9, -.08, LIGHT) for a, b in ((-1.1, -.8), (.8, 1.1))]; m.lathe(0, 18.1, -.12, [(.5, 0), (.05, .1)], 8, LIGHT, axis=(0, 0, -1)); [m.ball(q * 1.9, 15.8, -.15, .3, LIGHT, 5, sy=1.7) for q in (-1, 1)]; bx(m, -1.1, 1.1, 7.1, 7.9, -.5, 0, LIGHT)
        bx(m, -w / 2, w / 2, H - 1.2, H - .3, -.75, 0, LIGHT, sides=False, under=True); baluster_run(m, -w / 2, w / 2, H - .3, -.35, 1.0, 1 if far or kind else 0, LIGHT, .5); m.box(-w / 2, H - .3, -.35, .8, 1.3, .6, LIGHT)
        slope(m, -w / 2, w / 2, H - .3, H + 5.2, .5, 2.6, SLATE); m.quad((w / 2, H + 5.2, 2.6), (-w / 2, H + 5.2, 2.6), (-w / 2, H + 6.6, 8), (w / 2, H + 6.6, 8), ZINC)
        bx(m, -1.0, 1.0, H + .4, H + 3.4, .1, 2.6, LIGHT); win(m, 0, 1.1, H + .9, H + 2.9, .05, (0, 2, 1)[kind % 3], far, False); m.add([(1.3, H + 3.4, 0), (-1.3, H + 3.4, 0), (0, H + 4.4, 0)], [(0, 0, -1)] * 3, rgb(LIGHT), [0, 1, 2]); [m.quad((0, H + 4.5, -.05), (0, H + 4.5, 2.6), (q * 1.4, H + 3.4, 2.6), (q * 1.4, H + 3.4, -.05), SLATE2, both=True) for q in (-1, 1)]
        if kind == 2 and not far: figure(m, -w / 2, H + 1.0, -.35, 2.6, 0)
        return wash(m, 0, 23, .50, .13)
    return f
def lv_pav(far):      # a pavilion: three bays, sculpture, a square dome of slate with a crown of gilt, lamps at its foot
    m = M(85); W, H, D = 21.6, 26.0, 18.4; n0 = 0
    R(m, -W / 2, W / 2, -2.5, H, 0, LIME)
    for x in (-6.8, 0, 6.8):
        big = x == 0; a = 3.4 if big else 2.5; m.quad((x + a / 2, .2, -.05), (x - a / 2, .2, -.05), (x - a / 2, 4.2, -.05), (x + a / 2, 4.2, -.05), '#ffd08a', .95); m.add([(x + math.cos(t) * a / 2, 4.2 + math.sin(t) * a / 2, -.05) for t in np.linspace(0, math.pi, 9)], [(0, 0, -1)] * 9, rgb('#ffe6b8'), [i for k in range(1, 8) for i in (0, k + 1, k)], .95)
        bx(m, x - 1.6, x + 1.6, 8, 14.2, -.18, 0, LIGHT); win(m, x, 2.1, 8.6, 13.4, -.22, 0, far); win(m, x, 1.9, 16.2, 20.2, -.1, 0 if big else 1, far); m.add([(x + 2.1, 14.2, -.6), (x - 2.1, 14.2, -.6), (x, 15.6, -.6)], [(0, 0, -1)] * 3, rgb(LIGHT), [0, 1, 2]); bx(m, x - 2.1, x + 2.1, 13.95, 14.25, -.6, 0, LIGHT, under=True)
    for x in (-10.2, -9, -4, -2.9, 2.9, 4, 9, 10.2): m.lathe(x, .9, -.55, [(.5, 0), (.42, .3), (.36, 5.2), (.5, 5.7)], 5 if far else 8, LIGHT); m.lathe(x, 7.6, -.5, [(.45, 0), (.36, .3), (.32, 6), (.46, 6.5)], 5 if far else 8, LIGHT)
    for q in (-1, 1): [figure(m, q * x, 15.4, -.7, 5.2, far, turn=q) for x in (3.4, 10)]
    for y, o in ((0, .9), (6.7, .9), (14.6, .55), (21, .8), (H - .5, 1.1)): bx(m, -W / 2 - .15, W / 2 + .15, y, y + .75, -o, 0, LIGHT, under=True)
    m.add([(4.6, 21.8, -.9), (-4.6, 21.8, -.9), (-4.6, 23.4, -.9), (0, 26, -.9), (4.6, 23.4, -.9)], [(0, 0, -1)] * 5, rgb(LIGHT), [0, 1, 2, 0, 2, 3, 0, 3, 4]); figure(m, 0, 21.9, -1.3, 3.4, far); [figure(m, q * 1.9, 21.9, -1.2, 2.5, far, turn=q) for q in (-1, 1)]
    for s in (-1, 1): m.quad(*[(s * W / 2, y, z) for y, z in ((-2.5, 0), (-2.5, D / 2 + .01), (H, D / 2 + .01), (H, 0))], LIME, both=True); figure(m, s * 9.6, H + .3, .2, 3.8, far); figure(m, s * 5.4, H + .3, .2, 3.4, far)
    Q = [(0, 0), (.9, 3.4), (2.2, 6.6), (4.3, 9.2)]
    for (a, y0), (b, y1) in zip(Q, Q[1:]):
        m.quad((W / 2 - a, H + .25 + y0, .8 + a), (-W / 2 + a, H + .25 + y0, .8 + a), (-W / 2 + b, H + .25 + y1, .8 + b), (W / 2 - b, H + .25 + y1, .8 + b), SLATE)
        for s in (-1, 1): m.quad(*[(s * (W / 2 - o), H + .25 + y, z) for o, y, z in ((a, y0, .8 + a), (a, y0, D / 2), (b, y1, D / 2), (b, y1, .8 + b))], SLATE, both=True)
    m.quad((W / 2 - 4.3, H + 9.45, 5.1), (-W / 2 + 4.3, H + 9.45, 5.1), (-W / 2 + 4.3, H + 9.45, D / 2), (W / 2 - 4.3, H + 9.45, D / 2), ZINC); m.box(0, H + 9.4, 5.2, W - 8.4, .9, .3, GILT, glow=.35); [m.lathe(-5 + i * 2, H + 10.3, 5.2, [(.22, 0), (.02, .8)], 4, GILT, .35) for i in range(6)]
    m.lathe(0, H + 4.6, 1.6, [(1.9, 0), (1.9, .5), (1.4, .8), (1.35, .5)], 8 if far else 16, LIGHT, axis=(0, .2, -1)); m.lathe(0, H + 4.6, 1.2, [(1.35, 0), (.02, .02)], 16, '#ffe2a6', .9, axis=(0, .2, -1))
    return wash(m, 0, 32, .56, .17)
def arcfront(m, z, holes, x0, x1, top, far, col=LIME, y0=-2.5):      # a wall at z with round-headed ways through it: [(x, w, springing)]
    n = 7 if far else 16; edge = x0
    for x, w, spr in holes:
        a = x - w / 2
        if a > edge: R(m, edge, a, y0, top, z, col)
        T = np.linspace(math.pi, 0, n + 1); X = x + np.cos(T) * w / 2; Y = spr + np.sin(T) * w / 2
        for i in range(n): m.add([(X[i + 1], Y[i + 1], z), (X[i], Y[i], z), (X[i], top, z), (X[i + 1], top, z)], [(0, 0, -1)] * 4, rgb(col), [0, 1, 2, 0, 2, 3]); m.add([(X[i + 1], Y[i + 1], z - .25), (X[i], Y[i], z - .25), (x + (X[i] - x) * 1.14, spr + (Y[i] - spr) * 1.14, z - .25), (x + (X[i + 1] - x) * 1.14, spr + (Y[i + 1] - spr) * 1.14, z - .25)], [(0, 0, -1)] * 4, rgb(LIGHT) * (.93 + .08 * (i % 2)), [0, 1, 2, 0, 2, 3])
        for s in (-1, 1): bx(m, *sorted((x + s * w / 2, x + s * w / 2 * 1.14)), 0, spr, -.25 + z, z, LIGHT)
        edge = x + w / 2
    R(m, edge, x1, y0, top, z, col)
def vault(m, x, w, spr, z0, z1, far, col='#e3cfa4', glow=.5):      # the way through: walls and a coffered barrel, lit from sconces
    n = 7 if far else 16; T = np.linspace(math.pi, 0, n + 1); X = x + np.cos(T) * w / 2; Y = spr + np.sin(T) * w / 2; K = 1 if far else 3
    for k in range(K):
        a, b = z0 + (z1 - z0) * k / K, z0 + (z1 - z0) * (k + 1) / K
        for i in range(n): m.quad((X[i], Y[i], b), (X[i], Y[i], a), (X[i + 1], Y[i + 1], a), (X[i + 1], Y[i + 1], b), rgb(col) * (1.0 if (i + k) % 2 else .86), glow * (1.0 if (i + k) % 2 else .8), both=True)
    for s in (-1, 1):
        e = x + s * w / 2; Y5 = [-2.5, .9] + ([spr] if far else list(np.linspace(.9, spr, 5)[1:])); N = 1 if far else 6
        for r_, (y0, y1) in enumerate(zip(Y5, Y5[1:])):
            for k in range(N): a, b = z0 + (z1 - z0) * k / N, z0 + (z1 - z0) * (k + 1) / N; m.quad((e, y0, a), (e, y0, b), (e, y1, b), (e, y1, a), rgb(col) * (.76 + .05 * ((r_ + k) % 2) + .04 * r_), glow * (.34 + .12 * r_), both=True)
        [m.ball(e - s * .3, spr - .5, z0 + (z1 - z0) * t, .17, '#ffe9c0', 9, 1) for t in (.2, .5, .8)]
HOLES = [(-10.9, 4.2, 3.9), (0, 12.2, 3.7), (10.9, 4.2, 3.9)]
def lv_gate(far):      # the passage the ride goes through: one broad arch and two small, a frieze, a gallery of windows, a winged figure over the crown
    m = M(86); D, H = 8.0, 19.5; arcfront(m, 0, HOLES, -15, 15, 13, far); R(m, -15, 15, 13, H, 0, LIME)
    for q in (-1, 1): bx(m, *sorted((q * 6.45, q * 8.5)), 0, 12.6, -.9, 0, LIGHT, sides=True); figure(m, q * 7.5, 12.8, -.5, 5.2, far, turn=q); m.lathe(q * 7.5, 1.2, -1.3, [(.5, 0), (.42, .4), (.38, 9.4), (.55, 10.2)], 6 if far else 10, LIGHT); bx(m, q * 7.5 - .8, q * 7.5 + .8, 0, 1.2, -2.0, 0, LIGHT)
    bx(m, -15, 15, 12.4, 13.3, -.8, 0, LIGHT, under=True); m.box(0, 9.9, -.5, 1.7, 2.7, 1.0, LIGHT); figure(m, 0, 13.3, -.6, 4.6, far); [m.quad((q * .3, 16.6, -.5), (q * 2.6, 18.0, -.4), (q * 2.2, 15.2, -.4), (q * .4, 15.4, -.5), GILT, .4, both=True) for q in (-1, 1)]
    for x in (-12.5, -4.2, 4.2, 12.5): win(m, x, 2.0, 14.2, 17.8, -.06, 0, far)
    bx(m, -15, 15, H - 1.2, H - .3, -.9, 0, LIGHT, under=True); baluster_run(m, -15, 15, H - .3, -.4, 1.0, 1, LIGHT); slope(m, -15, 15, H - .3, H + 5.2, .5, 2.6, SLATE); m.quad((15, H + 5.2, 2.6), (-15, H + 5.2, 2.6), (-15, H + 6.6, D), (15, H + 6.6, D), ZINC); wash(m, 0, 23, .6, .2)
    for x, w, spr in HOLES: vault(m, x, w, spr, 0, D, far)
    return m
def pyramid(far):      # glass in a net of lozenges, the hall below glowing up through it
    m = M(90); S_, H = 24.0, 29.0; n = 9 if far else 18; C = [(S_, -S_), (-S_, -S_), (-S_, S_), (S_, S_)]; c0, c1, c2 = rgb('#ffcf86'), rgb('#ffe4b0'), rgb('#9fc0dc')
    m.box(0, -1.5, 0, 2 * S_ + 2.4, 1.75, 2 * S_ + 2.4, '#cfc6b4')
    for k in range(4):
        a, b = C[k], C[(k + 1) % 4]; at = lambda u, v, o=0: ((a[0] + (b[0] - a[0]) * u) * (1 - v), .3 + H * v + o * .6, (a[1] + (b[1] - a[1]) * u) * (1 - v)); mid = np.array([(a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2]); nn = mid / np.linalg.norm(mid) * H + [0, S_, 0]; nn /= np.linalg.norm(nn); out = lambda p, d=.10: tuple(np.array(p) + nn * d)
        for j in range(n):
            v0, v1 = j / n, (j + 1) / n; K = n - j
            for i in range(K):      # each pane its own light: here and there a brighter one
                f = lambda v: c0 + (c1 - c0) * min(1, v * 3) if v < .34 else c1 + (c2 - c1) * min(1, (v - .34) / .5); q = m.R.uniform(.82, 1.06); g = (.92 - .5 * v0) * q
                p = [at(i / K, v0), at((i + 1) / K, v0)] + ([at((i + 1) / K, v1), at(i / K, v1)] if j < n - 1 else [at(.5, 1)]); I = [0, 1, 2, 0, 2, 3] if len(p) == 4 else [0, 1, 2]; m.add(p, [nn] * len(p), np.clip(np.array([f(v0)] * 2 + [f(v1)] * (len(p) - 2)) * q, 0, 255), I, min(1, g), .75)
        bar = lambda p, q, w, col='#eef2f4', gl=.5: m.add([out(np.array(p) - u * w), out(np.array(p) + u * w), out(np.array(q) + u * w), out(np.array(q) - u * w)], [nn] * 4, rgb(col), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2], gl) if (u := np.cross(nn, np.array(q) - np.array(p)) / np.linalg.norm(np.array(q) - np.array(p))) is not None else None
        N = n // 2 + 1
        for j in range(1, 2 * N):      # the net: lines parallel to each edge of the face
            u = j / (2 * N); bar(at(u, 0), at(1, 1 - (1 - u)) if False else tuple(np.array(at(1, 0)) * u + np.array(at(1, 1)) * (1 - u) if False else np.array(at(0, 1)) * (1 - u) + np.array(at(1, 0)) * u), .055 if not far else .09); bar(at(u, 0), tuple(np.array(at(0, 0)) * (1 - u) * 1 + np.array(at(0, 1)) * u), .055 if not far else .09)
        for j in range(0, n, 3): bar(at(0, j / n), at(1, j / n), .06)
        m.rod(at(0, 0), at(0, 1), .24, .2, 4, '#f2f4f4')
    m.box(0, .25, -S_ + 2.4, 7, 5, 5, '#dfe8ec', glow=.2, gloss=.6); R(m, -2.8, 2.8, .4, 4.6, -S_ - .15, '#fff0cc', 1); return m
def smallpyr(far):
    m = M(91); S_, H = 5.2, 6.4; m.box(0, -.3, 0, 2 * S_ + .8, .5, 2 * S_ + .8, '#cfc6b4')
    for k in range(4): a = k * math.pi / 2; c, s = math.cos(a), math.sin(a); T = lambda x, y, z: (x * c - z * s, y, x * s + z * c); n = T(0, S_, -H); n = np.array(n) / np.linalg.norm(n); m.add([T(S_, .2, -S_), T(-S_, .2, -S_), T(0, H, 0)], [n] * 3, np.array([rgb('#ffcf86'), rgb('#ffcf86'), rgb('#b4d0e4')]), [0, 1, 2], .85, .7); m.rod(T(S_, .2, -S_), T(0, H, 0), .1, .08, 4, '#f2f4f4'); [m.rod(T(S_ * (1 - 2 * t), .22, -S_ - .03), T(0, H, 0), .04, .02, 3, '#f2f4f4') for t in (.2, .4, .6, .8)]
    return m
def basin(far):      # a three-cornered pool with a lit lip and a row of jets; 26 m on its long side
    m = M(92); T = [(13, 0), (-13, 0), (0, 12)]; mid = np.array([0, 4.0])
    for i in range(3):
        a, b = np.array(T[i]), np.array(T[(i + 1) % 3]); k = .93; ai, bi = mid + (a - mid) * k, mid + (b - mid) * k; m.quad((a[0], .42, a[1]), (ai[0], .42, ai[1]), (bi[0], .42, bi[1]), (b[0], .42, b[1]), '#6b6a6a', both=True); m.quad((a[0], -.4, a[1]), (a[0], .42, a[1]), (b[0], .42, b[1]), (b[0], -.4, b[1]), '#8a8680', both=True); m.quad((ai[0], .24, ai[1]), (ai[0], .4, ai[1]), (bi[0], .4, bi[1]), (bi[0], .24, bi[1]), '#ffe2a8', .95, both=True)
    I = [mid + (np.array(p) - mid) * .93 for p in T]; m.add([(p[0], .3, p[1]) for p in I], [(0, 1, 0)] * 3, rgb('#24405e'), [0, 1, 2, 0, 2, 1], .22, 1.0)
    for i in range(3 if far else 7): x = -8.4 + i * (8.4 if far else 2.8); m.lathe(x, .3, 2.2, [(.05, 0), (.09, 1.2), (.22, 2.0), (.5, 1.3), (.62, .1)], 6, '#fff4dc', .75)
    return m
def court_lamp(far):      # a tall standard with five lanterns
    m = M(93); s = 5 if far else 8; m.box(0, 0, 0, 1.3, .5, 1.3, LIGHT); m.lathe(0, .5, 0, [(.42, 0), (.36, .5), (.2, .8), (.24, 1.3), (.11, 1.6), (.085, 4.8), (.17, 4.95), (.06, 5.5)], s, IRON); m.ring(0, 1.2, 0, .27, .05, 8, GILT, axis=(0, 1, 0), sides=4); lantern(m, 0, 5.5, 0, s, 1.5)
    for i in range(4): a = i * math.pi / 2; c, q = math.cos(a), math.sin(a); m.rod((0, 4.7, 0), (c * .95, 5.0, q * .95), .05, .04, 4, IRON); lantern(m, c * .95, 5.0, q * .95, s, 1.25)
    return m
def star(far):      # a compass of two stones laid in the court, 16 m across
    m = M(94); up = [(0, 1, 0)]
    for r, c in ((8.0, '#8d8371'), (7.4, '#e4dac3')): n = 24; m.add([(0, .02 if c[1] == '8' else .035, 0)] + [(math.cos(i * 2 * math.pi / n) * r, .02 if c[1] == '8' else .035, math.sin(i * 2 * math.pi / n) * r) for i in range(n)], up * (n + 1), rgb(c), [j for i in range(n) for j in (0, 1 + (i + 1) % n, 1 + i)])
    for i in range(16): a = i * math.pi / 8; r = 7.2 if i % 2 == 0 else 4.4; f = lambda t, q: (math.cos(t) * q, .055, math.sin(t) * q); m.add([(0, .055, 0), f(a - .19, r * .42), f(a, r)], up * 3, rgb('#8d8371'), [0, 2, 1]); m.add([(0, .055, 0), f(a, r), f(a + .19, r * .42)], up * 3, rgb('#b5a88e'), [0, 2, 1])
    return m
def floor(kind):      # 24 m of the court: flags in two tones between lighter bands; kind 0 plain, 1 a lamp stands in its middle, 2 in the pyramid's own light
    def f(far):
        m = M(98); n = 8 if far else 16; L = 24.0; c = L / n; a, b, w = rgb('#9c907b'), rgb('#887d6a'), rgb('#cdbf9f')
        def lum(x, z): return (.035, .035 + .5 * math.exp(-(x * x + z * z) / 42), .16)[kind]
        for i in range(n):
            for j in range(n):
                x, z = -L / 2 + i * c, -L / 2 + j * c; band = i in (0, n - 1) or j in (0, n - 1) if not far else False; q = (w if band else a if (i // 2 + j // 2) % 2 else b) * m.R.uniform(.93, 1.05); P4 = [(x, 0, z), (x, 0, z + c), (x + c, 0, z + c), (x + c, 0, z)]; i0 = len(m.K); G = [lum(p[0], p[2]) for p in P4]; m.add(P4, [(0, 1, 0)] * 4, np.array([q * (1 - g) + np.array([255, 190, 112]) * g for g in G]), [0, 1, 2, 0, 2, 3], 0, .12); m.K[i0:] = [(round(255 * g), 0, 30, 0) for g in G]
        for s in range(4): t = s * math.pi / 2; p = lambda x, y: (x * math.cos(t) - 12 * math.sin(t), y, x * math.sin(t) + 12 * math.cos(t)); m.quad(p(-12, -.6), p(12, -.6), p(12, 0), p(-12, 0), '#b8ab8f', both=True)
        return m
    return f
def horse(m, x, y, z, k, col, far, step=0):      # it looks out along −z
    s = 6 if far else 9; g = dict(gloss=.4); m.lathe(x, y + 1.35 * k, z, [(.04 * k, -.95 * k), (.30 * k, -.78 * k), (.36 * k, -.3 * k), (.31 * k, .15 * k), (.36 * k, .6 * k), (.08 * k, .92 * k)], s, col, axis=(0, 0, 1), **g)
    m.rod((x, y + 1.5 * k, z - .72 * k), (x, y + 2.28 * k, z - 1.12 * k), .25 * k, .14 * k, s, col); m.rod((x, y + 2.32 * k, z - 1.02 * k), (x, y + 2.0 * k, z - 1.62 * k), .17 * k, .09 * k, s, col); [m.rod((x + q * .07 * k, y + 2.4 * k, z - 1.05 * k), (x + q * .09 * k, y + 2.62 * k, z - 1.05 * k), .05 * k, .01, 4, col) for q in (-1, 1)]
    for i in range(4 if not far else 0): m.box(x, y + (1.75 + i * .17) * k, z - (.72 + i * .1) * k, .07 * k, .26 * k, .2 * k, col)
    for q, zz, f in ((-1, -.62, step), (1, -.62, 1 - step), (-1, .62, 1), (1, .62, 0)):
        hip = (x + q * .2 * k, y + 1.25 * k, z + zz * k); knee = (x + q * .2 * k, y + (.98 if f and zz < 0 else .68) * k, z + (zz - (.5 if f and zz < 0 else .12 if zz < 0 else -.1)) * k); foot = (x + q * .2 * k, y + (.52 if f and zz < 0 else 0) * k, z + (zz - (.34 if f and zz < 0 else .02 if zz < 0 else -.04)) * k); m.rod(hip, knee, .15 * k, .085 * k, 5, col); m.rod(knee, foot, .08 * k, .07 * k, 5, col)
    m.rod((x, y + 1.5 * k, z + .86 * k), (x, y + .7 * k, z + 1.18 * k), .1 * k, .04 * k, 5, col)
def carrousel(far):      # the small arch of the court: rose columns, three ways, reliefs, soldiers on its cornice, four horses and a gilded car
    m = M(96); D = 4.6; hs = [(-7.1, 3.6, 4.6), (0, 6.8, 6.2), (7.1, 3.6, 4.6)]; arcfront(m, 0, hs, -11.5, 11.5, 11, far)
    for x in (-10.2, -4.35, 4.35, 10.2): bx(m, x - .85, x + .85, 0, 1.6, -1.7, 0, LIGHT); m.lathe(x, 1.6, -.95, [(.55, 0), (.44, .3), (.38, 7.3), (.62, 8.1)], 6 if far else 9, '#c98f80', gloss=.4); bx(m, x - .75, x + .75, 9.7, 11.6, -1.7, 0, LIGHT); figure(m, x, 11.6, -.95, 2.9, far)
    for x in (-7.1, 7.1): bx(m, x - 1.7, x + 1.7, 7.5, 9.6, -.22, 0, LIGHT); [figure(m, x - 1.1 + i * .55, 7.6, -.3, 1.75, 1) for i in range(0 if far else 5)]
    bx(m, -11.9, 11.9, 9.7, 10.2, -.5, 0, LIGHT, under=True); bx(m, -12.1, 12.1, 11.0, 11.6, -.9, 0, LIGHT, under=True); R(m, -11.5, 11.5, 11.6, 14.6, 0, LIME); bx(m, -3.4, 3.4, 12.1, 14.1, -.12, 0, '#c98f80'); bx(m, -11.8, 11.8, 14.6, 15.2, -.5, D, LIGHT, under=True)
    for q in (-1, 1): m.quad(*[(q * 11.5, y, z) for y, z in ((-2.5, 0), (-2.5, D), (14.6, D), (14.6, 0))], LIME, both=True)
    wash(m, 0, 17, .62, .24)
    for x, w, spr in hs: vault(m, x, w, spr, 0, D, far, glow=.55)
    return m
def quadriga(far):
    m = M(97); n = 0; m.box(0, 15.2, 0, 9, .7, 6, LIGHT); br = '#a88a4e'
    for i in range(4):      # four abreast, fanning out from the car
        i0 = len(m.V); horse(m, 0, 0, -.2, 1.45, br, far, i % 2); t = (1.5 - i) * .30; c, q = math.cos(t), math.sin(t); o = np.array([-2.9 + i * 1.93, 15.9, -.9 - (.5 if i in (1, 2) else 0)]); T = lambda v: np.array([v[0] * c + v[2] * q, v[1], v[2] * c - v[0] * q]); m.V[i0:] = [T(v) + o for v in m.V[i0:]]; m.N[i0:] = [T(v) for v in m.N[i0:]]
    m.lathe(0, 16.5, 2.2, [(.9, 0), (1.1, .5), (1.05, 1.5), (.9, 1.55)], 6 if far else 12, GILT); figure(m, 0, 17.0, 2.1, 3.3, far, GILT); [m.ring(q * 1.25, 16.7, 2.4, .75, .08, 12, GILT, axis=(1, 0, 0), sides=4) for q in (-1, 1)]; [figure(m, q * 4.1, 15.9, .6, 3.0, far, GILT, turn=q) for q in (-1, 1)]
    for i in range(n, len(m.V)): m.K[i] = (max(m.K[i][0], 62), 0, m.K[i][2], 0)
    return m


# ---------------------------------------------------------------------------------------------------------------- Rivoli and the garden
def rivoli(kind):      # eight metres of the long street: two arches of light, a lantern in each, shops behind, three floors, an iron balcony, a round zinc roof
    def f(far):
        m = M(110 + kind); W = 8.0; D0 = 4.0; H = 19.4; lit = lambda: int(m.R.choice([0, 1, 2], p=[.34, .2, .46])); shop = ['#1f4a35', '#6b2226', '#22314a', '#3a2a20', '#2d2d33', '#7a4a1e']
        arcfront(m, 0, [(-2, 3.0, 4.3), (2, 3.0, 4.3)], -4, 4, 6.7, far, y0=-1.5)
        for c, x in enumerate((-2, 2)):
            col = shop[(kind * 2 + c * 3) % 6]; z = D0; R(m, x - 2, x + 2, 0, 6.3, z, '#e2c896', .34); R(m, x - 1.7, x + 1.7, .1, 4.7, z - .05, col); R(m, x - 1.5, x + 1.5, .7, 3.6, z - .1, '#ffd28a', 1, 0, '#fff0cc'); R(m, x - 1.5, x + 1.5, 3.85, 4.4, z - .12, '#f0dcae', .5)
            if not far:
                [R(m, x + q - .03, x + q + .03, .7, 3.6, z - .14, col) for q in (-.5, .5)]; [m.box(x - 1.2 + i * .48, .75, z - .3, .3, m.R.uniform(.3, 1.2), .2, ['#b23a34', '#e8d8b0', '#3f7a8a', '#d9a03e', '#efe9dc', '#7b3b5e'][m.R.integers(6)], glow=.4) for i in range(6)]; m.lathe(x, 5.2, D0 * .5, [(.02, 0), (.02, 1.0)], 3, IRON)
            lantern(m, x, 4.3, D0 * .5, 5 if far else 8, 1.5); m.quad((x + 2, 6.3, 0), (x - 2, 6.3, 0), (x - 2, 6.3, D0), (x + 2, 6.3, D0), '#efd9a8', .5, both=True); m.quad((x - 2, .04, 0), (x - 2, .04, D0), (x + 2, .04, D0), (x + 2, .04, 0), '#a8957a', .3)
        bx(m, -4, 4, 6.7, 7.1, -.35, 0, LIGHT, sides=False, under=True); R(m, -4, 4, 7.1, H, 0, LIME)
        Y = [(7.3, 8.9), (9.7, 12.6), (13.7, 15.9), (16.7, 18.4)]; bx(m, -4, 4, 9.35, 9.55, -.95, 0, LIGHT, sides=False, under=True); bx(m, -4, 4, H - .1, H + .4, -.6, 0, LIGHT, sides=False, under=True); bx(m, -4, 4, 16.3, 16.5, -.3, 0, LIGHT, sides=False)
        if far: R(m, -4, 4, 9.55, 10.4, -.9, '#2a2f33')
        else: [R(m, x - .025, x + .025, 9.55, 10.45, -.9, '#1c2226') for x in np.arange(-3.9, 4, .2)]; R(m, -4, 4, 10.4, 10.48, -.9, '#1c2226')
        for x in (-2.95, -1.05, 1.05, 2.95):
            for j, (a, b) in enumerate(Y):
                if not far: bx(m, x - .66, x + .66, a - .12, b + .22, -.1, 0, LIGHT, sides=False); bx(m, x - .78, x + .78, b + .2, b + .36, -.28, 0, LIGHT, sides=False, under=True) if j in (1, 2) else None
                win(m, x, .98, a, b, -.13, lit(), far or j == 0)
        T = [(H + .4, .1), (H + 2.6, .5), (H + 4.6, 1.7), (H + 6.0, 3.7), (H + 6.5, 6.5)]
        for (y0, z0), (y1, z1) in zip(T, T[1:]): slope(m, -4, 4, y0, y1, z0, z1, ZINC)
        for x in (-2, 2): bx(m, x - .75, x + .75, H + .9, H + 3.4, -.05, 1.6, LIGHT); win(m, x, 1.0, H + 1.2, H + 3.1, -.1, lit(), far, False); m.lathe(x, H + 3.4, .8, [(.8, 0), (.55, .45), (.02, .62)], 6 if far else 10, ZINC)
        return wash(m, 0, 17, .36, .07)
    return f
def rivoli_end(far):      # the side of a block where a street comes in: the arcade's own end arch, plain stone, chimneys
    m = M(118); D = 14.0; arcfront(m, 0, [(-D / 2 + 2, 3.0, 4.3)], -D / 2, D / 2, 6.7, far, y0=-1.5); R(m, -D / 2, D / 2, 6.7, 24.6, 0, rgb(LIME) * .93); bx(m, -D / 2, D / 2, 6.7, 7.1, -.3, 0, LIGHT, under=True); bx(m, -D / 2, D / 2, 19.3, 19.8, -.4, 0, LIGHT, under=True); [win(m, x, 1, a, b, -.08, k, far) for x, k in ((-1.6, 0), (1.2, 2), (4, 1)) for a, b in ((9.7, 12.6), (13.7, 15.9), (16.7, 18.4))]; m.box(2, 24.4, .8, 3.4, 1.6, 1.2, '#a86a4c'); wash(m, 0, 17, .36, .06); m.V = [v - np.array([0, 0, 9.0]) for v in m.V]; return m      # (its middle nine metres inside the block: a side street clears what has its middle in it)
def rail(far, L=6.0):      # the garden's railing: a stone kerb, iron spears tipped with gold
    m = M(120); m.box(0, -1.2, 0, L, 1.65, .5, LIGHT); m.box(-L / 2, .45, 0, .16, 2.5, .16, IRON); m.lathe(-L / 2, 2.95, 0, [(.12, 0), (.15, .12), (.02, .5)], 5, GILT, .45); [m.box(0, y, 0, L, .07, .07, IRON) for y in (.75, 2.35)]
    for i in range(1, 9 if far else 20): x = -L / 2 + i * L / (9 if far else 20); m.box(x, .45, 0, .05 if not far else .07, 2.15, .05, IRON); m.lathe(x, 2.6, 0, [(.055, 0), (.08, .08), (.005, .34)], 4 if not far else 3, GILT, .5)
    return m
def gate(far):      # a way into the garden, 11 m wide: stone piers with urns and lamps, two leaves of iron with gilt scrolls standing open
    m = M(121)
    for q in (-1, 1):
        m.box(q * 5.0, -1.2, 0, 1.5, 6.2, 1.5, LIME); m.box(q * 5.0, 0, 0, 1.8, .7, 1.8, LIGHT); m.box(q * 5.0, 5.0, 0, 2.0, .35, 2.0, LIGHT); m.lathe(q * 5.0, 5.35, 0, [(.4, 0), (.2, .3), (.75, 1.0), (.8, 1.25), (.5, 1.3)], 6 if far else 12, LIGHT); m.ball(q * 5.0, 6.8, 0, .6, '#4f7a3f', 7); m.rod((q * 5.0, 3.6, -.75), (q * 5.0, 3.9, -1.35), .05, .05, 4, IRON); lantern(m, q * 5.0, 3.2, -1.4, 5 if far else 8, 1.4)
        a = q * 1.15; c, s = math.cos(a), math.sin(a); T = lambda d, y: (q * 4.2 - q * d * abs(c), y, d * abs(s)); n = 6 if far else 13
        for i in range(n): d = .1 + 3.9 * i / (n - 1); top = 3.4 + 1.0 * math.sin(d / 4 * math.pi / 2); m.rod(T(d, .1), T(d, top), .035, .03, 4, IRON); m.ball(*T(d, top + .12), .1, GILT, 4, .5)
        for y in (.3, 1.4, 3.1): m.rod(T(.1, y), T(4, y), .05, .05, 4, IRON)
        for d in (1.2, 2.9): p = T(d, 2.25); m.ring(*p, .52, .06, 12, GILT, axis=(math.sin(a), 0, math.cos(a)), sides=4)
    for i, v in enumerate(m.V):
        if tuple(np.round(m.C[i])) == tuple(rgb(GILT)): m.K[i] = (120, 0, 160, 0)
    return wash(m, 0, 7, .4, .06)
def clipped(kind):      # a lime clipped to a box, its trunk clear to three metres; leaves stand off its faces and its edges
    def f(far):
        m = M(130 + kind); s = 6 if far else 9; w, d, y0, y1 = 4.8, 4.4, 2.9, 7.5; m.lathe(0, 0, 0, [(.34, 0), (.2, .35), (.16, 3.2)], s, '#4d4036'); n = 3 if far else 7; c = [rgb(q) for q in ('#4b6d35', '#5a7d3f', '#43642f')]; J, mid = {}, np.array([0, (y0 + y1) / 2, 0]); size = np.array([w, y1 - y0, d]) / 2
        def pt(q):
            if q not in J:
                u = np.array(q) / n * 2 - 1; r = np.linalg.norm(u); u = u * (1 - .05 * max(0, r - 1.1)); v = mid + u * size + m.R.normal(size=3) * .07; lo = (v[1] - y0) / (y1 - y0); J[q] = (v, u ** 5 + u * .25 + m.R.normal(size=3) * .28, c[m.R.integers(3)] * (.52 + .58 * lo) * m.R.uniform(.8, 1.2))
            return J[q]
        def face(*q): V = [pt(k) for k in q]; m.add([v[0] for v in V], [v[1] for v in V], np.array([v[2] for v in V]), [0, 1, 2, 0, 2, 3])
        for a in range(n):
            for b in range(n): face((0, a, b), (0, a, b + 1), (0, a + 1, b + 1), (0, a + 1, b)); face((n, a, b), (n, a + 1, b), (n, a + 1, b + 1), (n, a, b + 1)); face((a, b, 0), (a, b + 1, 0), (a + 1, b + 1, 0), (a + 1, b, 0)); face((a, b, n), (a + 1, b, n), (a + 1, b + 1, n), (a, b + 1, n)); face((a, n, b), (a, n, b + 1), (a + 1, n, b + 1), (a + 1, n, b)); face((a, 0, b), (a + 1, 0, b), (a + 1, 0, b + 1), (a, 0, b + 1))
        for _ in range(0 if far else 260):      # sprays of leaves
            u = m.R.uniform(-1, 1, 3); k = m.R.choice([0, 2, 0, 2, 1]); u[k] = m.R.choice([-1, 1]) if k != 1 else 1; v = mid + u * size * 1.01; o = u * [k == 0, k == 1, k == 2]; t = np.cross(o, m.R.normal(size=3)); t /= np.linalg.norm(t) + 1e-6; e = np.cross(o, t); q = m.R.uniform(.13, .3); lo = (v[1] - y0) / (y1 - y0); nn = o + m.R.normal(size=3) * .35; m.add([v - t * q, v + e * q * .6 + o * .1, v + t * q + o * .16, v - e * q * .6 + o * .1], [nn] * 4, c[m.R.integers(3)] * (.62 + .62 * lo) * m.R.uniform(.85, 1.25), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
        for i, v in enumerate(m.V):      # (lamps in the garden catch the undersides)
            if 1 < v[1] < y0 + 1: k = 1 - max(0, v[1] - y0); m.K[i] = (round(34 * k), 0, 0, 0); m.C[i] = m.C[i] * (1 - .25 * k) + rgb('#c9a24e') * .2 * k
        return m
    return f
def statue(kind):
    def f(far):
        m = M(140 + kind); m.box(0, 0, 0, 1.7, .4, 1.7, LIGHT); m.box(0, .4, 0, 1.25, 1.5, 1.25, LIME); m.box(0, 1.9, 0, 1.5, .22, 1.5, LIGHT)
        if kind == 2: horse(m, 0, 2.1, .1, 1.05, '#e6ddc8', far, 1); [m.quad((q * .15, 3.9, 0), (q * 1.5, 5.4, .5), (q * 1.4, 4.4, 1.1), (q * .2, 3.7, .9), '#e6ddc8', both=True) for q in (-1, 1)]
        else: figure(m, 0, 2.12, 0, 2.9, far, '#e6ddc8', turn=kind * 2.4)
        return wash(m, 0, 6, .6, .28, '#ffe0b0')
    return f
def pond(far):      # the round basin where children sail boats
    m = M(150); s = 24 if far else 48; m.lathe(0, 0, 0, [(12.6, -.5), (12.6, .42), (12.4, .5), (11.7, .5), (11.6, .1)], s, LIGHT); n = s; m.add([(0, .26, 0)] + [(math.cos(i * 2 * math.pi / n) * 11.65, .26, math.sin(i * 2 * math.pi / n) * 11.65) for i in range(n)], [(0, 1, 0)] * (n + 1), np.array([rgb('#3f6a86')] + [rgb('#20384f')] * n), [j for i in range(n) for j in (0, 1 + (i + 1) % n, 1 + i)], .2, 1.0)
    m.lathe(0, .25, 0, [(.9, 0), (.7, .4), (.3, .5)], 10, LIGHT); m.lathe(0, .6, 0, [(.07, 0), (.09, 3.0), (.2, 4.0), (.42, 3.3), (.62, .3)], 6 if far else 10, '#e8eef4', .5)
    for i in range(12 if not far else 6): a = i * 2 * math.pi / (12 if not far else 6); m.ball(math.cos(a) * 11.2, .34, math.sin(a) * 11.2, .2, '#ffe6b0', 5, 1)
    return m
def toyboat(kind):
    def f(far):
        m = M(160 + kind); c, h = (('#f4f1ea', '#b3202a'), ('#c8302a', '#1d2f55'), ('#2f6a9a', '#7a4a26'), ('#e8b63e', '#1f4a35'))[kind]; k = 1.7
        for s in (-1, 1): m.quad((0, .0, -.55 * k), (s * .16 * k, .16 * k, 0), (s * .12 * k, .16 * k, .42 * k), (0, .0, .42 * k), h, .15, both=True); m.quad((0, .16 * k, -.55 * k), (s * .16 * k, .16 * k, 0), (s * .12 * k, .16 * k, .42 * k), (0, .16 * k, .42 * k), '#c9a26a', .2, both=True)
        m.rod((0, .15 * k, -.05), (0, 1.35 * k, -.05), .02, .012, 4, '#c9a26a'); m.add([(0, .25 * k, .0), (.05, .25 * k, .5 * k), (0, 1.3 * k, .0)], [(1, 0, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1], .35); m.add([(0, .25 * k, -.12), (.04, .25 * k, -.5 * k), (0, 1.1 * k, -.1)], [(1, 0, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1], .35); return m
    return f
def chair(far): m = M(170); g = '#4f7a5a'; m.box(0, .42, 0, .44, .04, .42, g); m.quad((-.22, .46, .2), (.22, .46, .2), (.22, .92, .32), (-.22, .92, .32), g, both=True); [m.rod((a * .2, 0, b * .19), (a * .2, .43, b * .19), .018, .018, 4, g) for a in (-1, 1) for b in (-1, 1)]; return m
def terrace(far, L=6.0):      # the garden's terrace over the river road: a wall of dressed stone, panelled, a balustrade on it
    m = M(180); h = L / 2 + .01; courses(m, -h, h, -1, 2.5, 0, far, -1, .58); bx(m, -h, -h + .7, -1, 2.6, -.22, 0, LIGHT); bx(m, -h, h, 2.5, 2.74, -.22, .5, LIGHT, under=True); bx(m, -h, h, -1, .35, -.14, 0, LIGHT); baluster_run(m, -h + .6, h, 2.74, .1, .95, far, LIGHT, .4); m.box(-h + .3, 2.74, .1, .66, 1.05, .55, LIGHT); m.quad((-h, 2.72, .3), (-h, 2.72, 12), (h, 2.72, 12), (h, 2.72, .3), '#a89a78')
    pool(m, .35, 1.2, -.03, 2.7, 1.24, np.array(rgb(LIME) * .955), .5); m.lathe(.35, 1.75, -.3, [(.05, 0), (.12, .1), (.17, .42), (.02, .55)], 5, '#ffe2a8', 1)
    return m
def urn(far): m = M(181); m.lathe(0, 0, 0, [(.42, 0), (.2, .25), (.2, .4), (.62, .9), (.74, 1.35), (.66, 1.4)], 7 if far else 12, LIGHT); [m.ball(math.cos(i * 1.26) * .32, 1.5, math.sin(i * 1.26) * .32, .3, ['#c2506a', '#d96a7a', '#5a7f42', '#e8a0a8', '#4c7038'][i], 6) for i in range(5)]; return m


def build():
    keep('sn_quay', quay, 700); keep('sn_para', parapet, 420); keep('sn_pylon', pylon, 700); keep('sn_books', bookstall, 260); keep('sn_qlamp', quaylamp, 700); keep('sn_farquay', farquay, 1500)
    for n, L, W in (('A', 156 / 5, 34), ('C', 131.67 / 5, 30)): keep('sn_arch' + n, arch_bay(L, W), 1500)
    keep('sn_royal', humped, 1500); keep('sn_blamp', bridgelamp, 1200); keep('sn_foot', footbridge, 1500)
    for k in range(3): keep(f'sn_peniche{k}', peniche(k), 900)
    keep('sn_boat', riverboat, 1200)
    for k in range(5): keep(f'sn_house{k}', house(k), 1600)
    keep('sn_orsay', orsay_bay, 1600); keep('sn_clock', orsay_clock, 1700); keep('sn_temple', temple, 1600); keep('sn_dome', dome, 1700)
    for k in range(3): keep(f'sn_lv{k}', lv_bay(k), 900)
    keep('sn_lvpav', lv_pav, 1000); keep('sn_lvgate', lv_gate, 900); keep('sn_pyr', pyramid, 1000); keep('sn_pyr2', smallpyr, 500); keep('sn_basin', basin, 450); keep('sn_clamp', court_lamp, 700); keep('sn_star', star, 300); [keep(f'sn_floor{k}', floor(k), 600) for k in range(3)]; keep('sn_carr', carrousel, 900); keep('sn_quad', quadriga, 900)
    for k in range(4): keep(f'sn_riv{k}', rivoli(k), 700)
    keep('sn_rivend', rivoli_end, 700); keep('sn_rail', rail, 330); keep('sn_gate', gate, 420)
    keep('sn_clip0', clipped(0), 420, 1)
    for k in range(3): keep(f'sn_stat{k}', statue(k), 330, 1)
    keep('sn_pond', pond, 420); [keep(f'sn_toy{k}', toyboat(k), 170) for k in range(4)]; keep('sn_chair', chair, 110, 1); keep('sn_terr', terrace, 420); keep('sn_urn', urn, 200)


def main():
    build(); f = P('models/paris/seine.json'); json.dump({'format': 'bikefree-street-kit-1', 'note': 'tools/paris/seine_kit.py', 'assets': ASSETS, 'reach': REACH, 'foot': FOOT, 'strings': {}, 'glow': GLOW}, open(f, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:14s} {len(gzip.compress(json.dumps(L).encode(), mtime=0)) // 1024:4d}K {len(base64.b64decode(L[0]["i"])) // 6:6d} {len(base64.b64decode(L[1]["i"])) // 6:6d}', end='   ')
    print('\n', len(ASSETS), 'things,', os.path.getsize(f) // 1024, 'KB,', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
