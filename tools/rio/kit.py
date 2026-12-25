#!/usr/bin/env python3
"""[rio treatment, 24 Dec 2026] What stands on Rio's beaches, in its streets, at the garden's wall and in the carnival, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py). Lettering is invented; no real brand, club or band.
  python3 tools/rio/kit.py [-v]      → models/rio/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import tint
P = lambda *a: os.path.join(ROOT, *a); EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
WHITE, CREAM, STONE, BLACK, IRON, WOOD, LEAF, LEAF2, WARM = '#f4f1e8', '#e9dfc8', '#c9bda6', '#2b2b2d', '#28302e', '#8a5f3a', '#3f7a38', '#5c9444', '#ffdca4'
YEL, GRN, BLU, RED, ORA, PNK, TUR, PUR = '#f7cf2c', '#1f9a4c', '#1f55b0', '#d8332e', '#f0802a', '#e8559a', '#24a7ae', '#7c4fb8'
GAY = [YEL, RED, TUR, PNK, GRN, ORA, PUR, BLU]
def thing(name, reach=120, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f
def cone(m, x, y, z, r, h, n, cols, glow=0, under=.8):      # a cloth roof in gores, seen from below too
    for i in range(n):
        a, b = i / n * 6.28318, (i + 1) / n * 6.28318; p, q, t = np.array((x + r * math.cos(a), y, z + r * math.sin(a))), np.array((x + r * math.cos(b), y, z + r * math.sin(b))), np.array((x, y + h, z)); u = np.cross(t - p, q - p); u = u / np.linalg.norm(u); u = u if u[1] > 0 else -u; c = rgb(cols[i % len(cols)])
        m.add([p, q, t], [u] * 3, c, [0, 2, 1], glow); m.add([p, q, t], [-u] * 3, c * under, [0, 1, 2], glow)
def sheet(m, a, b, c, d, col, glow=0): m.quad(a, b, c, d, col, glow, both=True)
def flat(m, pts, col, y=.012, up=(0, 1, 0)):      # a plate on the ground, its corners in order
    n = len(pts); m.add([(x, y, z) for x, z in pts], [up] * n, rgb(col), [k for i in range(1, n - 1) for k in ((0, i + 1, i) if (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0]) > 0 else (0, i, i + 1))])
def tube(m, pts, r, col, seg=5):
    for a, b in zip(pts, pts[1:]): m.rod(a, b, r, r, seg, col)
def tuft(m, x, y, z, r, col, far, n=9, sy=.8):      # a bush: a dark heart and leaves turned every way over it
    m.ball(x, y, z, r * .8, tint(col, .55), 6 if not far else 5, sy=sy)
    for i in range(n if not far else 0):
        a, e = m.R.uniform(0, 6.28), m.R.uniform(-.1, 1.4); d = np.array((math.cos(a) * math.cos(e), math.sin(e) * sy, math.sin(a) * math.cos(e))); c = np.array((x, y, z)) + d * r * .8; s = np.cross(d, (0, 1, .1)); s = s / (np.linalg.norm(s) + 1e-6) * r * .28; t = d * r * .5; sheet(m, c - s, c + s, c + t + s * .3, c + t - s * .3, tint(col, float(m.R.uniform(.8, 1.2))))


# ------------------------------------------------------------------------------------------------------------ pavements
def onda(kind):      # 12 m of mosaic pavement, 7.2 m wide: Copacabana's running waves, Ipanema's linked rings. It lies on the avenue's own pavement
    def f(far):
        m = M(1); L, W = 12.0, 7.2; flat(m, [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)], '#ece6d8', .010); n = 24 if not far else 12
        if kind == 0:
            for k in range(4):
                z0 = -W / 2 + .9 + k * 1.8; w = lambda x: .62 * math.sin(x * 2 * math.pi / 4.0)
                for i in range(n): a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; h = lambda x: .40 + .22 * math.cos(x * 2 * math.pi / 4.0); flat(m, [(a, z0 + w(a) - h(a)), (b, z0 + w(b) - h(b)), (b, z0 + w(b) + h(b)), (a, z0 + w(a) + h(a))], BLACK, .022)
        else:
            for k in range(2):
                for j in range(4):
                    cx, cz = -L / 2 + 1.5 + j * 3.0, -W / 2 + 1.8 + k * 3.6; s = 20 if not far else 10
                    for i in range(s):
                        a, b = i / s * 6.28318, (i + 1) / s * 6.28318; R = lambda t: 1.36 + .22 * math.cos(4 * t); r = lambda t: .82 + .22 * math.cos(4 * t); flat(m, [(cx + r(a) * math.cos(a), cz + r(a) * math.sin(a)), (cx + R(a) * math.cos(a), cz + R(a) * math.sin(a)), (cx + R(b) * math.cos(b), cz + R(b) * math.sin(b)), (cx + r(b) * math.cos(b), cz + r(b) * math.sin(b))], BLACK, .022)
                    flat(m, [(cx - .34, cz), (cx, cz - .34), (cx + .34, cz), (cx, cz + .34)], BLACK, .022)
        return m
    return f
thing('rj_onda', 300, 0)(onda(0)); thing('rj_ondab', 300, 0)(onda(1))
@thing('rj_ciclovia', 240, 0)
def ciclovia(far):      # 12 m of cycle track, terracotta, a dashed middle
    m = M(1); flat(m, [(-6, -1.25), (6, -1.25), (6, 1.25), (-6, 1.25)], '#b0573f', .012)
    for i in range(4): flat(m, [(-5.4 + i * 3, -.05), (-3.9 + i * 3, -.05), (-3.9 + i * 3, .05), (-5.4 + i * 3, .05)], '#f2ead8', .022)
    for z in (-1.2, 1.2): flat(m, [(-6, z - .05), (6, z - .05), (6, z + .05), (-6, z + .05)], '#f2ead8', .022)
    return m


# ---------------------------------------------------------------------------------------------------------------- light
@thing('rj_poste', 340, .5, [26, '#ffd8a0', 1, 9.4])
def poste(far):      # the sea front's tall mast: a ring of lamps, one low arm over the sand side
    m = M(2); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.26, 0), (.26, .5), (.15, .62), (.09, 10.2)], s, '#dfe0dc')
    for q in (-1, 1): m.rod((0, 9.4, 0), (q * 1.7, 9.9, 0), .05, .04, 4, '#dfe0dc'); m.box(q * 1.95, 9.82, 0, .9, .1, .32, '#dfe0dc'); m.box(q * 1.95, 9.76, 0, .78, .06, .26, '#fff2d8', glow=1)
    return m
@thing('rj_farol', 260, .5, [16, '#ffd096', 1, 4.6])
def farol(far):      # the streets behind: dark green iron, one globe
    m = M(3); s = 9 if not far else 5; m.lathe(0, 0, 0, [(.24, 0), (.24, .18), (.13, .3), (.11, 1.0), (.06, 1.15), (.05, 4.2), (.13, 4.3)], s, '#234236'); m.ball(0, 4.62, 0, .29, '#fff0cc', 10 if not far else 6, 1); m.lathe(0, 4.84, 0, [(.2, 0), (.05, .16), (.01, .26)], 6, '#234236'); return m


# ---------------------------------------------------------------------------------------------------------------- beach
def barraca(k):      # a striped parasol, two low chairs, a cool box or a towel
    def f(far):
        m = M(20 + k); a, b = [(YEL, WHITE), (RED, YEL), (GRN, YEL), (TUR, WHITE), (PNK, ORA), (BLU, WHITE)][k]; m.rod((0, 0, 0), (.10, 2.35, 0), .03, .025, 5, WHITE); n = 10 if not far else 6; cone(m, .1, 1.98, 0, 1.55, .5, n, [a, b], .05)
        for i in range(n): t, u = i / n * 6.28318, (i + 1) / n * 6.28318; p = lambda q, y: (.1 + 1.55 * math.cos(q), y, 1.55 * math.sin(q)); sheet(m, p(t, 1.82), p(u, 1.82), p(u, 1.98), p(t, 1.98), [b, a][i % 2], .05) if not far else None
        for q, c in ((-1, a), (1, [WHITE, RED, GRN, ORA, TUR, YEL][k])):
            x = q * .72; sheet(m, (x - .27, .30, -.55), (x + .27, .30, -.55), (x + .27, .20, .1), (x - .27, .20, .1), c); sheet(m, (x - .27, .20, .1), (x + .27, .20, .1), (x + .27, .85, .5), (x - .27, .85, .5), c)
            if not far: tube(m, [(x - .29, 0, -.5), (x - .29, .34, -.5), (x - .29, .24, .12), (x - .29, .92, .54)], .018, '#d8dade', 3); tube(m, [(x + .29, 0, -.5), (x + .29, .34, -.5), (x + .29, .24, .12), (x + .29, .92, .54)], .018, '#d8dade', 3)
        if k % 2: m.box(-1.5, 0, -.3, .5, .38, .34, [RED, BLU, ORA][k // 2]); m.box(-1.5, .38, -.3, .52, .06, .36, WHITE)
        else: flat(m, [(.9, -1.9), (1.75, -1.7), (1.4, -.1), (.55, -.3)], [PNK, TUR, YEL][k // 2], .03); flat(m, [(1.0, -1.45), (1.68, -1.3), (1.62, -1.02), (.94, -1.16)], WHITE, .036)
        return m
    return f
for k in range(6): thing(f'rj_barraca{k}', 230, .7)(barraca(k))
@thing('rj_tenda', 260, .6)
def tenda(far):      # a beach keeper's tent: his chairs stacked, his board of prices, parasols waiting
    m = M(31); H, w = 2.4, 1.7
    for x in (-w, w):
        for z in (-w, w): m.rod((x, 0, z), (x, H, z), .035, .03, 4, WHITE)
    cone(m, 0, H, 0, w * 1.5, .95, 4, [YEL, GRN], .05); [m.box(-.7 + .42 * i, 0, .7, .38, .25 + .2 * j, .5, [YEL, GRN, YEL, BLU][i]) for i in range(4) for j in range(1, 4 if not far else 2)]; m.box(0, 0, -1.2, 2.0, .9, .55, WHITE); m.box(0, .9, -1.2, 2.1, .06, .65, WOOD); m.box(0, .25, -1.5, 1.5, .4, .04, BLU)
    for i in range(6 if not far else 2): m.rod((1.1 + .12 * i, 0, 1.1), (1.25 + .12 * i, 2.0, 1.3), .07, .03, 4, GAY[i])
    return m
@thing('rj_rede', 260, .2)
def rede(far):      # a footvolley court: two posts, a net, the lines pegged on the sand
    m = M(32)
    for q in (-1, 1): m.rod((q * 4.6, 0, 0), (q * 4.55, 2.45, 0), .06, .05, 6, YEL); m.rod((q * 4.6, 2.3, 0), (q * 6.0, 0, 0), .012, .012, 3, WHITE)
    for y in (1.55, 2.3): sheet(m, (-4.55, y, 0), (4.55, y, 0), (4.55, y + .08, 0), (-4.55, y + .08, 0), WHITE)
    if not far:
        for i in range(31): x = -4.5 + i * .3; m.rod((x, 1.6, 0), (x, 2.3, 0), .007, .007, 3, '#e8e8e4')
        for j in range(4): y = 1.72 + j * .15; m.rod((-4.5, y, 0), (4.5, y, 0), .007, .007, 3, '#e8e8e4')
    for a, b in (((-4.5, -9), (4.5, -9)), ((-4.5, 9), (4.5, 9))): flat(m, [(a[0], a[1] - .05), (b[0], b[1] - .05), (b[0], b[1] + .05), (a[0], a[1] + .05)], BLU, .06)
    for x in (-4.5, 4.5): flat(m, [(x - .05, -9), (x + .05, -9), (x + .05, 9), (x - .05, 9)], BLU, .06)
    return m
@thing('rj_bola', 90, .3)
def bola(far): m = M(33); m.ball(0, 2.9, 0, .13, YEL, 10 if not far else 6); return m
@thing('rj_trave', 220, 0)
def trave(far):      # a goal on the sand
    m = M(34); [m.rod((q * 2.5, 0, 0), (q * 2.5, 2.1, 0), .06, .06, 6, WHITE) for q in (-1, 1)]; m.rod((-2.5, 2.1, 0), (2.5, 2.1, 0), .06, .06, 6, WHITE)
    for i in range(11 if not far else 4): x = -2.5 + 5 * i / (10 if not far else 3); m.rod((x, 2.1, 0), (x, 0, 1.2), .008, .008, 3, '#dfe3e4')
    for j in range(1, 6 if not far else 2): y = 2.1 * (1 - j / 6); m.rod((-2.5, y, 1.2 * j / 6), (2.5, y, 1.2 * j / 6), .008, .008, 3, '#dfe3e4')
    return m
@thing('rj_posto', 460, .8, [12, '#ffe0b0', .6])
def posto(far):      # a lifeguards' post: a white shell on one leg, its number, a red flag
    def digit(m, x, y, z, n, h):      # seven bars
        S = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abfgcd'}[n]; w, t = h * .5, h * .12
        for k, (a, b, c, d) in dict(a=(0, h, w, t), g=(0, h / 2, w, t), d=(0, 0, w, t), f=(w / 2, h * .75, t, h / 2), b=(-w / 2, h * .75, t, h / 2), e=(w / 2, h * .25, t, h / 2), c=(-w / 2, h * .25, t, h / 2)).items():
            if k in S: m.box(x + a, y + b - d / 2, z, c + t * (k in 'agd'), d, .03, WHITE)
    m = M(35); m.box(0, 0, 0, 6.4, .3, 4.6, STONE); m.box(0, .3, .4, 4.6, 2.5, 2.8, WHITE); m.box(-1.2, .3, -1.03, 1.0, 2.1, .08, BLU); m.box(1.0, .3, -1.03, 1.0, 2.1, .08, BLU); m.box(0, 2.8, 0, 6.2, .22, 4.4, CREAM); m.lathe(0, 3.0, .5, [(.95, 0), (.8, 1.5), (1.5, 2.6)], 12 if not far else 6, WHITE); m.lathe(0, 5.6, .5, [(1.9, 0), (2.0, .9)], 12 if not far else 6, WHITE); m.lathe(0, 6.5, .5, [(1.96, 0), (1.96, .9)], 12 if not far else 6, '#2c4a58', gloss=.6); m.lathe(0, 7.4, .5, [(2.5, 0), (2.4, .22), (.01, .5)], 12 if not far else 6, ORA)
    m.box(0, 3.3, -1.02, 1.7, 1.7, .12, BLU); digit(m, 0, 3.6, -1.1, 9, 1.1); m.rod((2.6, 3.0, 1.6), (2.6, 7.2, 1.6), .04, .03, 5, WHITE); sheet(m, (2.6, 6.3, 1.6), (3.9, 6.2, 1.9), (3.9, 7.0, 1.9), (2.6, 7.1, 1.6), RED); return m
@thing('rj_quiosque', 300, .7, [15, '#ffd8a0', .9])
def quiosque(far):      # a beach kiosk: an oval counter under a wide pale roof, bottles, coconuts, tables with parasols on the deck
    m = M(36); s = 16 if not far else 8; m.box(0, 0, 0, 12.5, .16, 6.4, '#9a7550')
    for i in range(12 if not far else 0): m.box(-6 + i * 1.09, .161, 0, .03, .004, 6.3, '#7a5a3c')
    m.lathe(0, .16, .4, [(2.2, 0), (2.2, 1.05)], s, WHITE); m.lathe(0, 1.21, .4, [(2.5, 0), (2.5, .09), (.4, .1)], s, WOOD); m.lathe(0, .62, .4, [(2.24, 0), (2.24, .28)], s, TUR); m.lathe(0, .16, .7, [(1.05, 0), (1.05, 3.2)], s, '#2f6f78'); m.lathe(0, 1.6, .7, [(1.1, 0), (1.1, .7)], s, '#ffe2b4', .55); m.lathe(0, 3.2, .4, [(4.3, 0), (4.35, .16), (3.2, .5), (.3, .85)], s, CREAM); m.lathe(0, 3.18, .4, [(.3, .02), (4.3, 0)], s, '#ffe8c4', .35)
    for i in range(5 if not far else 0): a = 3.6 + i * .5; m.ball(2.3 * math.cos(a), 1.42, .4 + 2.3 * math.sin(a), .13, LEAF2, 6)
    for i in range(6 if not far else 0): a = -2.7 + i * .42; m.lathe(3.05 * math.cos(a), .16, .4 + 3.05 * math.sin(a), [(.03, 0), (.03, .66), (.2, .7), (.2, .76)], 7, '#c8a070')
    for x, c in ((-5.0, YEL), (5.0, RED), (4.6, GRN)):
        z = -1.2 if x != 4.6 else 2.2; m.rod((x, .16, z), (x, 2.6, z), .035, .03, 5, WHITE); cone(m, x, 2.2, z, 1.35, .45, 8 if not far else 5, [c, WHITE], .08); m.lathe(x, .16, z, [(.05, 0), (.05, .68), (.42, .7), (.42, .74)], 8 if not far else 5, WHITE)
        for q in (0, 1.6, 3.1, 4.7) if not far else (): m.box(x + .78 * math.cos(q), .16, z + .78 * math.sin(q), .38, .42, .38, c); m.box(x + .95 * math.cos(q), .56, z + .95 * math.sin(q), .08 + .3 * abs(math.sin(q)), .42, .08 + .3 * abs(math.cos(q)), c)
    return m
@thing('rj_castelo', 220, .7)
def castelo(far):      # the sand sculptor's castle: towers, a gate, little flags, his bucket and spade
    m = M(37); SA, SB = '#d9b982', '#cba96f'; s = 12 if not far else 6; m.lathe(0, 0, 0, [(3.0, 0), (2.5, .55), (2.2, .6)], s, SB); m.box(0, .5, 0, 2.6, .9, 2.2, SA); m.box(0, .5, -1.12, .7, .7, .1, '#8a6c40')
    for x, z, r, h in ((-1.35, -1.05, .48, 1.9), (1.35, -1.05, .48, 1.9), (-1.3, 1.0, .45, 1.6), (1.3, 1.0, .45, 1.6), (0, .15, .72, 2.8), (-.62, .5, .3, 2.3), (.7, .4, .32, 2.1)):
        m.lathe(x, .45, z, [(r * 1.12, 0), (r, .3), (r * .92, h - .45), (r * 1.18, h - .35), (r * 1.18, h - .1), (r * .95, h - .08)], s, SA); m.lathe(x, .35 + h, z, [(r * .98, 0), (.02, r * 2.1)], s, SB); m.rod((x, .3 + h + r * 2, z), (x, .3 + h + r * 2 + .55, z), .012, .012, 3, WHITE); c = GAY[int(abs(x * 7 + z * 3)) % 8]; y = .3 + h + r * 2 + .3; sheet(m, (x, y, z), (x + .4, y + .05, z + .05), (x + .4, y + .22, z + .05), (x, y + .24, z), c)
    for i in range(18 if not far else 0): a = i / 18 * 6.28; m.box(2.15 * math.cos(a), .58, 2.15 * math.sin(a), .22, .22, .22, SA, yaw=-a)
    m.lathe(2.9, 0, -1.6, [(.16, 0), (.2, .3)], 7, RED); m.rod((2.5, 0, -2.0), (2.7, 1.1, -2.1), .02, .02, 4, WOOD); return m
@thing('rj_pranchas', 200, .5)
def pranchas(far):      # surfboards standing in a rack
    m = M(38); m.box(0, .5, .1, 3.4, .07, .07, WOOD); m.box(0, 1.5, .25, 3.4, .07, .07, WOOD); [m.rod((q * 1.6, 0, 0), (q * 1.6, 1.7, .25), .05, .05, 4, WOOD) for q in (-1, 1)]
    for i in range(6):
        x, c, d = -1.35 + i * .54, GAY[(i * 3 + 1) % 8], [WHITE, YEL, WHITE][i % 3]; prof = [(.04, 0), (.2, .35), (.25, .9), (.24, 1.5), (.15, 2.0), (.02, 2.3)]
        for (a, h), (b, g) in zip(prof, prof[1:]): sheet(m, (x - a, h, -.05 + h * .13), (x + a, h, -.05 + h * .13), (x + b, g, -.05 + g * .13), (x - b, g, -.05 + g * .13), c if h < .8 or h > 1.6 else d)
    return m
@thing('rj_ginasio', 170, .4)
def ginasio(far):      # bars to train on by the sand
    m = M(39); C = '#c8ccd0'
    for x, h in ((-2.4, 2.5), (-.8, 2.5), (.8, 2.1), (2.4, 2.1)): m.rod((x, 0, 0), (x, h, 0), .05, .05, 6, C)
    m.rod((-2.4, 2.5, 0), (-.8, 2.5, 0), .035, .035, 5, C); m.rod((.8, 2.1, 0), (2.4, 2.1, 0), .035, .035, 5, C); [m.rod((q, 0, -1.6), (q, 1.1, -1.6), .045, .045, 5, C) for q in (-.4, .4, 1.4)]; m.rod((-.4, 1.1, -1.6), (1.4, 1.1, -1.6), .04, .04, 5, C); m.box(-2.0, .35, -1.8, 1.7, .1, .45, WOOD); m.box(-2.0, 0, -1.8, 1.5, .35, .12, STONE); return m
@thing('rj_coco', 150, .6)
def coco(far):      # a coconut seller's cart under a parasol
    m = M(40); m.box(0, .45, 0, 1.7, .75, .85, GRN); m.box(0, .7, -.44, 1.3, .3, .03, YEL); m.box(0, 1.2, 0, 1.8, .05, .95, WHITE); [m.lathe(q * .6, .3, z, [(.3, -.03), (.3, .03)], 10 if not far else 6, BLACK, axis=(0, 0, 1)) for q in (-1, 1) for z in (-.46, .46)]; m.rod((.5, 1.2, .2), (.5, 2.9, .2), .03, .03, 5, WHITE); cone(m, .5, 2.45, .2, 1.4, .5, 8 if not far else 5, [GRN, YEL], .05)
    for i in range(12 if not far else 4): m.ball(-.7 + (i % 5) * .27, 1.38 + .2 * (i // 5 // 1 % 3), -.15 + .12 * (i % 3), .15, LEAF2, 6)
    return m
@thing('rj_lancha', 420, 0)
def lancha(far): m = M(41); [m.quad((-3.2, .9, q * 1.0), (2.4, 1.0, q * 1.0), (3.4, 1.15, 0), (-3.2, .1, q * .3), WHITE, both=True) for q in (-1, 1)]; m.box(-.2, .8, 0, 4.6, .14, 1.7, CREAM); m.box(.2, .95, 0, 1.2, .8, 1.3, '#2c4a58', gloss=.6); m.box(-2.9, .5, 0, .4, .9, .5, BLACK); m.box(-1.5, .95, 0, 1.0, .35, 1.4, BLU); return m
def vela(k):
    def f(far):
        m = M(42 + k); c, d = [(WHITE, RED), (YEL, TUR), (WHITE, BLU)][k]; [m.quad((-2.8, .7, q * .9), (2.0, .75, q * .9), (3.4, .9, 0), (-2.8, -.1, q * .2), WHITE, both=True) for q in (-1, 1)]; m.box(-.3, .62, 0, 4.4, .1, 1.5, WOOD); m.rod((.4, .6, 0), (.4, 8.4, 0), .06, .04, 5, '#d8dade'); n = 4 if not far else 2
        for i in range(n): a, b = i / n, (i + 1) / n; X = lambda t: -3.0 * (1 - t) ** .8; sheet(m, (.3, 1.3 + 6.8 * a, 0), (.3 + X(a), 1.3 + 6.8 * a, .35 * (1 - a)), (.3 + X(b), 1.3 + 6.8 * b, .35 * (1 - b)), (.3, 1.3 + 6.8 * b, 0), [c, d][i % 2], .05); sheet(m, (3.1 * (1 - a) + .4 * a, 1.0 + 6.2 * a, 0), (.55, 1.0 + 6.2 * a, .2), (.55, 1.0 + 6.2 * b, .2), (3.1 * (1 - b) + .4 * b, 1.0 + 6.2 * b, 0), c, .05)
        return m
    return f
for k in range(3): thing(f'rj_vela{k}', 900, 0)(vela(k))
def rocha(k):      # Arpoador's rounded granite, and the forest's: a heap of smooth boulders
    def f(far):
        m = M(50 + k); R = m.R; n = 7 if not far else 4; seg = 9 if not far else 6
        for i in range(n):
            a = R.uniform(0, 6.28); d = 0 if i == 0 else R.uniform(1.6, 3.8); r = 2.3 if i == 0 else R.uniform(.9, 1.7); c = rgb(['#a08f7c', '#8f8172', '#b09c84', '#7f766a'][i % 4]) * R.uniform(.9, 1.08); prof = [(r * .98, -r * .4), (r * 1.08, r * .1), (r * .92, r * .52), (r * .55, r * .8), (.02, r * .88)]; k0 = len(m.V); m.lathe(d * math.cos(a), 0, d * math.sin(a), prof, seg, '#a08f7c')
            for j in range(k0, len(m.V)): v = m.V[j]; w = 1 + .10 * math.sin(v[0] * 2.1 + i * 3) + .08 * math.cos(v[2] * 2.7 + i); m.V[j] = np.array((v[0] * w, v[1] * (1 + .07 * math.sin(v[0] + v[2] * 2)), v[2] * w)); m.C[j] = c * (.72 + .28 * min(1, max(0, v[1] / 1.2))) * (1 + .05 * math.sin(v[1] * 5 + v[0]))
        return m
    return f
for k in range(3): thing(f'rj_rocha{k}', 420, 0)(rocha(k))


# -------------------------------------------------------------------------------------------------------------- streets
@thing('rj_orelhao', 150, .5)
def orelhao(far):      # the egg-shaped telephone hood on its post
    m = M(60); m.rod((0, 0, .1), (0, 1.5, .1), .06, .06, 6, '#c9ccce'); s = 10 if not far else 6
    for i in range(s):
        for j in range(5 if not far else 3):
            n = 5 if not far else 3; A = lambda u, v: np.array((.52 * math.sin(math.pi * u) * math.cos(v), 1.78 + .62 * math.cos(math.pi * u), .15 + .5 * math.sin(math.pi * u) * math.sin(v))); u0, u1, v0, v1 = j / n * .86, (j + 1) / n * .86, -.7 + i / s * 4.55, -.7 + (i + 1) / s * 4.55; sheet(m, A(u0 + 1e-3, v0), A(u0 + 1e-3, v1), A(u1, v1), A(u1, v0), BLU if j < n - 1 else ORA)
    m.box(0, 1.35, .25, .28, .4, .12, BLACK); return m
@thing('rj_banca', 200, .6, [9, '#ffe0b0', .7])
def banca(far):      # a news stand
    m = M(61); m.box(0, 0, 0, 3.6, 2.5, 1.9, '#2e6f5a'); m.box(0, 2.5, -.25, 4.0, .16, 2.6, CREAM); m.box(0, .8, -.97, 3.0, 1.5, .06, '#ffe6bd', glow=.45); m.box(0, 2.15, -1.0, 3.6, .34, .08, YEL)
    for i in range(24 if not far else 6): m.box(-1.35 + (i % 8) * .385, .85 + (i // 8) * .46, -1.02, .3, .4, .02, GAY[(i * 5 + i // 8) % 8])
    m.box(0, 0, -1.25, 3.2, .6, .5, WOOD); [m.box(-1.2 + i * .6, .6, -1.25, .5, .08, .4, GAY[i]) for i in range(5)]; return m
def mesas(k):      # a corner bar's folding tables in yellow or red, cold bottles on them
    def f(far):
        m = M(62 + k); c = [YEL, RED][k]
        for x, z in ((-1.2, 0), (1.2, .25)):
            m.box(x, .70, z, .72, .04, .72, c); [m.rod((x + a * .3, 0, z + b * .3), (x - a * .3, .7, z + b * .3), .015, .015, 3, '#d8dade') for a in (-1, 1) for b in (-1, 1)] if not far else None
            for q in (-1, 1): m.box(x + q * .72, .42, z, .4, .04, .42, c); m.box(x + q * .91, .46, z, .04, .46, .42, c); [m.box(x + q * .72 + u * .17, 0, z + v * .18, .03, .42, .03, '#d8dade') for u in (-1, 1) for v in (-1, 1)] if not far else None
            m.lathe(x + .1, .74, z, [(.04, 0), (.04, .2), (.015, .28), (.015, .33)], 6, '#6a4a1c', gloss=.6); m.lathe(x - .15, .74, z + .1, [(.035, 0), (.04, .13)], 6, '#f0c860')
        return m
    return f
for k in range(2): thing(f'rj_mesas{k}', 140, .5)(mesas(k))
@thing('rj_guardasol', 180, .5, [7, '#ffd8a0', .4])
def guardasol(far): m = M(64); m.rod((0, 0, 0), (0, 2.8, 0), .035, .03, 5, WOOD); cone(m, 0, 2.3, 0, 1.7, .55, 8 if not far else 5, [GRN, WHITE], .08); m.lathe(0, 0, 0, [(.3, 0), (.3, .1)], 8, STONE); return m
@thing('rj_banco', 120, .5)
def banco(far): m = M(65); m.box(0, .42, 0, 2.2, .09, .5, STONE); [m.box(q * .8, 0, 0, .16, .42, .42, STONE) for q in (-1, 1)]; return m
@thing('rj_lixeira', 90, .4)
def lixeira(far): m = M(66); m.rod((0, 0, 0), (0, 1.0, 0), .03, .03, 4, BLACK); m.lathe(0, .5, -.16, [(.15, 0), (.2, .5), (.21, .58), (.05, .64)], 8 if not far else 5, ORA); return m
def canteiro(k):      # a bed in the pavement, plants with big leaves
    def f(far):
        m = M(67 + k); m.box(0, 0, 0, 2.4, .32, 1.1, STONE); m.box(0, .32, 0, 2.2, .02, .9, '#4a3826')
        for i in range(5 if not far else 3): tuft(m, -.9 + i * (.45 if not far else .9), .55, m.R.uniform(-.15, .15), .42, [LEAF, LEAF2, '#7a3f5a'][(i + k) % 3], far, 8)
        for i in range(8 if not far else 3): m.ball(-1 + i * .28, .85 + .15 * math.sin(i * 3), m.R.uniform(-.35, .1), .07, [PNK, ORA, YEL][k], 5)
        return m
    return f
for k in range(3): thing(f'rj_canteiro{k}', 130, .6)(canteiro(k))
@thing('rj_onibus', 320, .7, [9, '#ffe2b0', .5])
def onibus(far):      # a city bus, long and pale, a stripe in two colours; its nose is −z
    m = M(70); m.box(0, .35, 0, 2.5, 1.15, 11.6, WHITE); m.box(0, 1.5, 0, 2.46, 1.15, 11.5, '#24323a', gloss=.8); m.box(0, 2.65, 0, 2.5, .45, 11.6, WHITE); m.box(0, .75, 0, 2.53, .3, 11.63, TUR); m.box(0, 1.05, 0, 2.53, .14, 11.63, YEL); m.box(0, 3.1, 1.5, 1.8, .22, 3.0, '#d8dade'); m.box(0, 2.72, -5.82, 1.7, .3, .04, '#ffb340', glow=.9)
    for z in (-3.9, 3.4):
        for q in (-1, 1): m.lathe(q * 1.2, .5, z, [(.5, -.12), (.5, .12)], 12 if not far else 7, BLACK, axis=(1, 0, 0)); m.lathe(q * 1.25, .5, z, [(.24, -.1), (.24, .1)], 8, '#b8bcc0', axis=(1, 0, 0))
    for i in range(6 if not far else 0): [m.box(q * 1.24, 1.5, -4.6 + i * 1.75, .03, 1.15, .09, WHITE) for q in (-1, 1)]
    [m.box(q * .85, .8, -5.83, .4, .2, .04, '#fff4d8', glow=.7) for q in (-1, 1)]; return m
@thing('rj_ponto', 200, .5, [8, '#ffe2b0', .5])
def ponto(far): m = M(71); [m.rod((q * 1.7, 0, .6), (q * 1.7, 2.5, .5), .05, .05, 5, IRON) for q in (-1, 1)]; m.box(0, 2.5, .1, 3.9, .1, 1.7, '#2f7f86'); m.box(0, .5, .68, 3.4, 1.7, .04, '#9fc0c4', gloss=.6); m.box(0, .45, .35, 2.4, .07, .4, WOOD); m.box(1.72, .4, 0, .08, 1.9, .9, '#ffe8c0', glow=.35); return m
def muro(k):      # 4 m of garden wall: a plinth, iron bars or a painted top, a creeper over it
    def f(far):
        m = M(72 + k); c = ['#efe6d2', '#d8a45c', '#a9c4bc', '#f2eee4'][k]; h = [.7, 1.9, 2.0, .55][k]; m.box(0, -.6, 0, 4.04, h + .6, .24, c); m.box(0, h, 0, 4.04, .09, .34, WHITE)
        if k in (0, 3):
            H = 1.5 if k == 0 else 2.3; m.box(0, h + H - .1, 0, 4.0, .05, .04, IRON); [m.rod((-1.9 + i * .345, h, 0), (-1.9 + i * .345, h + H + .12, 0), .014, .010, 3, IRON) for i in range(12 if not far else 5)]; m.box(-2, -.6, 0, .34, h + H + .8, .34, c); m.box(-2, h + H + .2, 0, .44, .1, .44, WHITE)
        else: [tuft(m, -1.6 + i * .8, h + .05, -.12, .5, [LEAF, LEAF2][i % 2], far, 9, .6) for i in range(5 if not far else 3)]; [m.ball(-1.7 + i * .38, h + .05 - .2 * abs(math.sin(i * 2)), -.42, .09, [PNK, PUR][k - 1], 5) for i in range(10 if not far else 0)]
        return m
    return f
for k in range(4): thing(f'rj_muro{k}', 230, 0)(muro(k))
def mural(k):      # a painted wall, 9 by 5 m, flat: birds, leaves, hills and sea, invented
    def f(far):
        m = M(76 + k); W, H, z = 4.5, 5.0, -.03; m.box(0, -.6, .14, 9.3, 5.8, .3, CREAM); m.box(0, 5.2, .14, 9.6, .16, .44, WHITE); bg, c1, c2, c3 = [('#f0a040', '#1f6f5a', '#2f9f76', '#f6e0a0'), ('#2f8fa8', '#174f6a', '#f2c84a', '#e8583a'), ('#e8604a', '#5a2a5a', '#f7cf5c', '#2a9d8f')][k]; m.quad((W, 0, z), (-W, 0, z), (-W, H, z), (W, H, z), bg)
        def poly(pts, col, zz):
            pts = [(-x, y) for x, y in pts]; n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if area < 0 else pts[::-1]; m.add([(x, y, zz) for x, y in pts], [(0, 0, -1)] * n, rgb(col), [q for i in range(1, n - 1) for q in (0, i, i + 1)])
        disc = lambda x, y, r, col, zz, n=20: poly([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 6.28318, n, endpoint=False)], col, zz)
        disc(2.2, 3.5, 1.05, c3, -.04); poly([(-W, 0), (W, 0), (W, 1.3), (2.6, 1.7), (1.2, 1.1), (-.6, 2.5), (-2.0, 1.4), (-3.2, 2.1), (-W, 1.2)], c1, -.05); poly([(-W, 0), (W, 0), (W, .7), (1.5, .9), (-1.2, .55), (-3, .95), (-W, .6)], c2, -.06)
        for i in range(5): x = -3.9 + i * .55; poly([(x, .2), (x + .5, 1.6 + .3 * math.sin(i * 2)), (x + .2, 2.7 + .4 * math.cos(i)), (x - .25, 1.5)], [LEAF2, '#1f7a4c'][i % 2], -.07)
        bx, by = .2, 3.1; poly([(bx - 1.5, by - .5), (bx - .3, by - .45), (bx + .5, by + .1), (bx + .2, by + .5), (bx - .5, by + .35)], ['#d8332e', '#f7cf2c', '#1f55b0'][k], -.08); poly([(bx - .7, by), (bx + .1, by + .1), (bx - 1.0, by + 1.4)], ['#1f55b0', '#1f9a4c', '#f7cf2c'][k], -.09); disc(bx + .45, by + .32, .36, ['#d8332e', '#f7cf2c', '#1f55b0'][k], -.09, 14); poly([(bx + .7, by + .5), (bx + 1.35, by + .3), (bx + .68, by + .12)], '#2a2a2a' if k else '#f0802a', -.10); disc(bx + .55, by + .4, .07, WHITE, -.11, 8); return m
    return f
for k in range(3): thing(f'rj_mural{k}', 260, 0)(mural(k))


# --------------------------------------------------------------------------------------------------- the botanical garden
@thing('rj_portao', 320, 0, [12, '#ffd8a0', .5])
def portao(far):      # the garden's gate: two stone piers with urns, an iron arch, a lodge on each side
    m = M(80)
    for q in (-1, 1): m.box(q * 3.4, 0, 0, 1.2, 4.6, 1.2, CREAM); m.box(q * 3.4, 4.6, 0, 1.6, .25, 1.6, WHITE); m.lathe(q * 3.4, 4.85, 0, [(.2, 0), (.55, .5), (.62, .7), (.3, .8)], 10 if not far else 6, STONE); m.box(q * 6.4, 0, .4, 4.2, 3.2, 3.4, '#f0dfb4'); m.box(q * 6.4, 3.2, .4, 4.6, .2, 3.8, WHITE); m.lathe(q * 6.4, 3.4, .4, [(3.1, 0), (.05, 1.5)], 4, '#b0603f'); m.box(q * 6.4, .8, -1.32, 1.0, 1.7, .06, '#2e5a4a'); m.box(q * 6.4, .7, -1.34, 1.3, .1, .1, WHITE)
    n = 10 if not far else 5; A = [(3.0 * math.cos(math.pi * i / n), 3.6 + 1.5 * math.sin(math.pi * i / n), 0) for i in range(n + 1)]; tube(m, A, .05, IRON, 4); tube(m, [(x * .86, y - .35, 0) for x, y, _ in A], .035, IRON, 4); [m.rod((x, y, 0), (x * .86, y - .35, 0), .025, .025, 3, IRON) for x, y, _ in A]; sheet(m, (-1.9, 4.0, 0), (1.9, 4.0, 0), (1.9, 4.5, 0), (-1.9, 4.5, 0), '#234236')
    for q in (-1, 1): [m.rod((q * (1.0 + i * .28), .1, .8 - i * .1), (q * (1.0 + i * .28), 2.9 + .1 * i, .8 - i * .1), .018, .018, 3, IRON) for i in range(7 if not far else 3)]
    return m
@thing('rj_lago', 260, 0)
def lago(far):      # a round pond with giant water lilies, a stone rim
    m = M(81); s = 28 if not far else 14; m.lathe(0, 0, 0, [(7.6, 0), (7.6, .45), (7.0, .45), (7.0, .2)], s, STONE); m.lathe(0, .2, 0, [(7.0, 0), (.01, .001)], s, '#1f4a48', gloss=.95)
    for i in range(17 if not far else 8):
        r, a = m.R.uniform(.6, 5.9), i * 2.4; q = m.R.uniform(.55, 1.05); x, z = r * math.cos(a), r * math.sin(a); n = 12 if not far else 7; m.lathe(x, .235, z, [(q, .10), (q, 0), (.01, .004)], n, LEAF2); m.lathe(x, .235, z, [(q * .98, .0), (q * 1.0, .10)], n, '#a8604a')
        if i % 4 == 0: m.lathe(x + q * 1.2, .24, z, [(.05, 0), (.3, .16), (.22, .3), (.05, .22)], 8, WHITE if i % 8 else PNK)
    return m
@thing('rj_estufa', 340, 0)
def estufa(far):      # a small white orchid house
    m = M(82); W, H, D = 9, 3.2, 5.5; m.box(0, 0, 0, W, .6, D, CREAM); m.box(0, .6, 0, W - .1, H - .6, D - .1, '#a9c6c0', gloss=.8); n = 9 if not far else 4
    for i in range(n + 1): x = -W / 2 + W * i / n; [m.box(x, .6, q * D / 2, .09, H - .6, .09, WHITE) for q in (-1, 1)]; [m.rod((x, H, q * D / 2), (x, H + 1.9, 0), .045, .045, 4, WHITE) for q in (-1, 1)]
    for q in (-1, 1): m.quad((-W / 2, H, q * D / 2), (W / 2, H, q * D / 2), (W / 2, H + 1.9, 0), (-W / 2, H + 1.9, 0), '#b9d2cc', 0, .8, both=True)
    for q in (-1, 1): sheet(m, (q * W / 2, H, -D / 2), (q * W / 2, H, D / 2), (q * W / 2, H + 1.9, 0), (q * W / 2, H + 1.9, 0), '#b9d2cc')
    m.box(0, H + 1.86, 0, W, .16, .2, WHITE); m.box(0, .1, -D / 2 - .1, 1.6, 2.6, .2, WHITE); m.box(0, .1, -D / 2 - .18, 1.2, 2.3, .06, '#2e5a4a'); return m
def heliconia(k):      # broad leaves on long stalks, arching over, a few red and yellow claws hanging among them
    def f(far):
        m = M(83 + k * 40); n = 15 if not far else 6
        for i in range(n):
            a, h = i * 2.4 + k, m.R.uniform(1.0, 2.5); d = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-d[2], 0, d[0])); L, w = m.R.uniform(.9, 1.5), m.R.uniform(.17, .27) * (1 if not far else 1.5); g = tint([LEAF, LEAF2, '#2f6a34', '#4a8a3c'][i % 4], float(m.R.uniform(.8, 1.15))); foot = d * m.R.uniform(.05, .35); st = foot + d * .18 + (0, h * .62, 0); m.rod(foot, st, .018, .014, 3, '#6f8a3c')
            P = [(st + d * L * t + (0, h * .38 * math.sin(min(1, t * 1.25) * 1.9) - .55 * t * t, 0), w * u) for t, u in ((0, .15), (.3, 1.0), (.68, .85), (1.0, .06))]
            for (p, a_), (q, b_) in zip(P, P[1:]): sheet(m, p - s * a_, p + s * a_, q + s * b_, q - s * b_, g)
        for i in range(3 if not far else 1): a = i * 2.1 + .5 + k; x, z = .45 * math.cos(a), .45 * math.sin(a); m.rod((x * .4, 0, z * .4), (x, 1.75, z), .014, .012, 3, '#6f8a3c'); [m.lathe(x + (.07 if j % 2 else -.07), 1.68 - j * .13, z, [(.01, .11), (.05, .04), (.008, -.02)], 4, [RED, ORA][j % 2]) for j in range(5 if not far else 3)]
        return m
    return f
for k in range(3): thing(f'rj_heliconia{k}', 150, 0)(heliconia(k))
def samambaia(k):      # ferns on a bank, three or four together
    def f(far):
        m = M(86 + k * 9); c = 4 if not far else 2
        for q in range(c):
            x, z = (q - 1.5) * 1.1 + m.R.uniform(-.3, .3), m.R.uniform(-.7, .7); n = 7 if not far else 4
            for i in range(n): a = i / n * 6.28 + q; d = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-d[2], 0, d[0])) * (.13 if not far else .2); L = m.R.uniform(.55, 1.0); p = np.array((x, 0, z)); u, v = p + d * L * .5 + (0, L * .55, 0), p + d * L + (0, L * .30, 0); g = tint(['#4f8a34', '#6aa040', '#3a7030'][(i + q) % 3], float(m.R.uniform(.8, 1.15))); sheet(m, p - s * .3, p + s * .3, u + s, u - s, g); sheet(m, u - s, u + s, v + s * .1, v - s * .1, g)
        return m
    return f
for k in range(2): thing(f'rj_samambaia{k}', 110, 0)(samambaia(k))
@thing('rj_balaustrada', 260, 0)
def balaustrada(far):      # 4 m of a terrace's white balustrade
    m = M(84); m.box(0, -1.2, 0, 4.04, 1.35, .5, CREAM); m.box(0, .95, 0, 4.04, .14, .42, WHITE); m.box(-2, .1, 0, .4, 1.0, .46, WHITE); [m.lathe(-1.6 + i * .4, .15, 0, [(.07, 0), (.13, .22), (.05, .52), (.09, .8)], 7 if not far else 4, WHITE) for i in range(9 if not far else 5)]; return m
FLAG = ['#c4baa6', '#b8ad98', '#cdc4b2', '#b0a591', '#c0b5a0']
@thing('rj_lajes', 330, 0)
def lajes(far):      # 8 by 18 m of a terrace's stone floor, two metres a flag, a dark joint between
    m = M(87); flat(m, [(-4, -9), (4, -9), (4, 9), (-4, 9)], '#7d7464', .0); e = .025 if not far else 0
    for i in range(4):
        for j in range(9): x, z = -4 + 2 * i, -9 + 2 * j; flat(m, [(x + e, z + e), (x + 2 - e, z + e), (x + 2 - e, z + 2 - e), (x + e, z + 2 - e)], FLAG[(i * 3 + j * 2 + (i * j) % 3) % 5], .02)
    return m
@thing('rj_lequen', 330, 0)
def lequen(far):      # the round end of that terrace: a fan of 170 degrees and 30.3 m, about straight ahead (−z)
    m = M(88); A = lambda r, d: (-r * math.sin(math.radians(d)), -r * math.cos(math.radians(d)))
    for k in range(34):
        for q, (r0, r1) in enumerate(((.3, 9), (9, 14), (14, 19), (19, 24.5), (24.5, 30.3))): a, b = -78 + k * 5, -78 + k * 5 + 5; flat(m, [A(r0, a), A(r1, a), A(r1, b - .1), A(r0, b - .1)], FLAG[(k * 2 + q * 3) % 5] if q != 2 else '#4a4a4c', .02)
    return m
@thing('rj_raia', 240, 0)
def raia(far):      # 4 m of a racecourse's white rail
    m = M(85); [m.rod((x, -.4, 0), (x, 1.15, 0), .05, .05, 5, WHITE) for x in (-2, 0)]; m.rod((-2, 1.15, 0), (2, 1.15, 0), .06, .06, 5, WHITE); m.rod((-2, .65, 0), (2, .65, 0), .04, .04, 5, WHITE); return m


# --------------------------------------------------------------------------------------------------------- the carnival
@thing('rj_trio', 420, .8, [22, '#ffd080', 1, 5])
def trio(far):      # the band's truck: a stage on wheels, walls of loudspeakers, a rail of flags, sunbursts on its sides; its nose is −z
    m = M(90); m.box(0, .5, 1.0, 3.0, 1.0, 13, PUR); m.box(0, 1.5, 1.4, 3.1, 2.3, 12, PNK); m.box(0, .5, -6.9, 2.6, 2.5, 2.4, YEL); m.box(0, 1.9, -8.12, 2.3, .95, .06, '#24323a', gloss=.8); m.box(0, .5, -8.14, 2.7, .4, .12, WHITE); m.box(0, 3.8, 1.4, 3.7, .18, 12.6, WHITE); m.box(0, 6.4, 1.4, 3.6, .16, 9.0, TUR)
    for z in (-6.6, -2.2, 4.2, 5.6): [m.lathe(q * 1.4, .55, z, [(.55, -.16), (.55, .16)], 12 if not far else 7, BLACK, axis=(1, 0, 0)) for q in (-1, 1)]
    for q in (-1, 1):
        for z in (-2.8, 1.4, 5.6): m.rod((q * 1.65, 3.9, z), (q * 1.65, 6.4, z), .06, .06, 5, WHITE)
        for i in range(6): m.box(q * 1.57, 1.7, -3.4 + i * 1.9, .1, 1.8, 1.5, BLACK); [m.lathe(q * 1.6, 2.15 + j * .85, -3.4 + i * 1.9, [(.36, 0), (.12, .06)], 10 if not far else 6, '#4a4a50', axis=(q, 0, 0)) for j in range(2)]
        for i in range(14 if not far else 6): t = -4.6 + i * 12 / (13 if not far else 5); sheet(m, (q * 1.86, 3.35, t - .4), (q * 1.86, 3.35, t + .4), (q * 1.86, 3.98, t + .3), (q * 1.86, 3.98, t - .3), GAY[i % 8], .12); m.ball(q * 1.88, 4.1, t, .10, WARM, 6 if not far else 4, 1)
        for i in range(12 if not far else 6): a, b = i / 12 * 6.28, (i + .5) / 12 * 6.28; c = np.array((q * 1.60, 1.0, -6.9)); u = lambda t, r: c + (0, r * math.sin(t), r * math.cos(t)); m.add([c, u(a, 1.0), u(b, 1.0)], [(q, 0, 0)] * 3, rgb(ORA), [0, 1, 2, 0, 2, 1])
    for i in range(18 if not far else 7): t = -5.0 + i * 12.6 / (17 if not far else 6); [m.ball(q * 1.8, 6.6, 1.4 + (t - 1.3) * .7, .12, [YEL, PNK, TUR][i % 3], 6 if not far else 4, 1) for q in (-1, 1)]
    for i, (x, z) in enumerate(((-.7, -2), (.8, -1), (-.6, 1), (.7, 2.4), (-.8, 4.4), (.6, 5.6))): c = GAY[(i * 3) % 8]; m.lathe(x, 3.98, z, [(.2, 0), (.24, .8), (.26, 1.35), (.1, 1.45)], 7 if not far else 5, c); m.ball(x, 5.62, z, .15, ['#8a5a3c', '#6b442e', '#c98f5e'][i % 3], 8 if not far else 5); [m.rod((x + s * .25, 5.3, z), (x + s * .55, 5.95 - .3 * (i % 2), z - .2), .05, .04, 4, ['#8a5a3c', '#6b442e', '#c98f5e'][i % 3]) for s in (-1, 1)]; cone(m, x, 5.72, z, .2, .22, 6, [YEL, PNK, TUR], .1)
    return m
def boneco(k):      # a giant of cloth and papier-mâché walking over the crowd: a skirt to the ground, long arms, a great head
    def f(far):
        m = M(91 + k); body, skirt, trim, skin, hair = [(YEL, GRN, RED, '#8a5a3c', '#2a1a14'), (PNK, PUR, YEL, '#c98f5e', '#5a2a1a'), (TUR, WHITE, ORA, '#6b442e', '#1c1c1e'), (RED, WHITE, BLU, '#dcab7c', '#b8602a')][k]; s = 12 if not far else 7
        m.lathe(0, .1, 0, [(1.05, 0), (.95, .5), (.55, 2.2), (.42, 2.5)], s, skirt); m.lathe(0, .12, 0, [(1.08, 0), (1.03, .28)], s, trim); m.lathe(0, 1.0, 0, [(.86, 0), (.81, .22)], s, trim); m.lathe(0, 2.45, 0, [(.42, 0), (.62, .5), (.66, 1.05), (.3, 1.3)], s, body); m.lathe(0, 2.45, 0, [(.45, 0), (.45, .16)], s, trim); m.lathe(0, 3.7, 0, [(.2, 0), (.2, .2)], 8, skin); m.ball(0, 4.55, 0, .78, skin, 14 if not far else 8, sy=1.05)
        for q in (-1, 1): tube(m, [(q * .6, 3.4, 0), (q * 1.25, 2.9, -.1), (q * 1.5, 3.6 if (k + q) % 2 else 2.2, -.3)], .13, body, 6); m.ball(q * 1.52, 3.72 if (k + q) % 2 else 2.05, -.3, .2, skin, 7); m.ball(q * .28, 4.72, -.66, .16, WHITE, 8); m.ball(q * .28, 4.72, -.79, .08, BLACK, 6); m.box(q * .28, 4.93, -.74, .3, .06, .06, hair); m.ball(q * .46, 4.42, -.6, .13, '#e07a6a', 6)
        m.ball(0, 4.52, -.84, .14, skin, 7); m.box(0, 4.18, -.72, .5, .12, .1, '#c8283a'); m.box(0, 4.23, -.75, .4, .05, .08, WHITE); m.lathe(0, 4.75, .06, [(.83, 0), (.82, .3), (.5, .68), (.02, .78)], s, hair)
        if k == 0: m.lathe(0, 5.2, 0, [(1.1, 0), (1.1, .06), (.55, .1), (.5, .5), (.05, .55)], s, CREAM); m.lathe(0, 5.3, 0, [(.58, 0), (.55, .16)], s, RED)
        if k == 1: [m.lathe(.75 * math.cos(i * .785), 5.25 + .1 * math.sin(i * 2), .75 * math.sin(i * .785) * .8, [(.03, 0), (.2, .12), (.06, .2)], 6, [YEL, ORA, WHITE][i % 3]) for i in range(8)]
        if k == 2: [sheet(m, (.12 * math.cos(a) * 3, 5.2, .1), (.12 * math.cos(a) * 3 + .14, 5.2, .1), (1.1 * math.cos(a) + .14, 5.4 + 1.0 * math.sin(a), .2), (1.1 * math.cos(a) - .14, 5.4 + 1.0 * math.sin(a), .2), GAY[i], .05) for i, a in enumerate(np.linspace(.3, 2.84, 7))]
        if k == 3: m.lathe(0, 5.15, 0, [(.7, 0), (.75, .4), (.5, .42)], 6, YEL); [m.lathe(.7 * math.cos(i * 1.047), 5.5, .7 * math.sin(i * 1.047), [(.14, 0), (.01, .35)], 4, YEL) for i in range(6)]
        return m
    return f
for k in range(4): thing(f'rj_boneco{k}', 320, .8)(boneco(k))
def bandeiras(k):      # bunting from mast to mast over the whole road, three strings
    def f(far):
        m = M(95 + k); W = 9.5; [m.lathe(q * W, 0, 0, [(.12, 0), (.1, 7.0)], 6, WHITE) for q in (-1, 1)]; [m.ball(q * W, 7.1, 0, .2, YEL, 7) for q in (-1, 1)]
        for j in range(3):
            z = (j - 1) * .5; Y = lambda t: 6.9 - j * .15 - 1.0 * 4 * t * (1 - t); p = [(-W + 2 * W * t, Y(t), z * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9 if not far else 4)]; tube(m, p, .012, '#3a3a38', 3); n = 26 if not far else 13
            for i in range(n): t = (i + .5) / n; x, y, zz = -W + 2 * W * t, Y(t), z * 4 * t * (1 - t); w = W / n * .8; c = rgb(GAY[(i + j * 3 + k * 2) % 8]); [m.add([(x - w, y, zz), (x + w, y, zz), (x, y - .62, zz + .08)], [(0, 0, -s)] * 3, c, [0, 1, 2] if s > 0 else [0, 2, 1], .10) for s in (1, -1)]
        return m
    return f
for k in range(2): thing(f'rj_bandeiras{k}', 420, 0)(bandeiras(k))
@thing('rj_arco', 460, 0, [18, '#ffcf80', 1, 5])
def arco(far):      # the way into the street party: a wave of colour over the road on two parrots' posts, bulbs along it
    m = M(97); n = 24 if not far else 12; W = 8.6
    for q in (-1, 1): m.box(q * W, 0, 0, 1.1, 5.2, 1.1, [TUR, PNK][q > 0]); m.box(q * W, 5.2, 0, 1.4, .25, 1.4, YEL); [m.box(q * W, .6 + i * 1.2, 0, 1.14, .35, 1.14, YEL) for i in range(4)]
    for i in range(n):
        a, b = i / n, (i + 1) / n; X = lambda t: -W + 2 * W * t; Y = lambda t: 5.6 + 2.2 * math.sin(math.pi * t)
        for j, c in enumerate((GRN, YEL, BLU)): h = .55; y0 = j * h + .15 * math.sin(6.28 * a * 2); y1 = j * h + .15 * math.sin(6.28 * b * 2); [m.quad((X(b), Y(b) + y1, z), (X(a), Y(a) + y0, z), (X(a), Y(a) + y0 + h, z), (X(b), Y(b) + y1 + h, z), c, .10, both=True) for z in (-.2, .2)]
        if i % 2 == 0: m.ball(X(a), Y(a) - .1, -.3, .12, WARM, 6 if not far else 4, 1); m.ball(X(a), Y(a) + 1.85, -.3, .12, WARM, 6 if not far else 4, 1)
    cone(m, 0, 9.4, 0, .9, .7, 8, [YEL, PNK, TUR, ORA], .1); return m
@thing('rj_tambor', 160, .4)
def tambor(far):      # big drums set down between two songs
    m = M(98); [m.lathe(x, 0, z, [(.36, 0), (.36, .7), (.33, .71), (.01, .72)], 12 if not far else 7, c) or m.lathe(x, .02, z, [(.375, 0), (.375, .07)], 12 if not far else 7, WHITE) or m.lathe(x, .62, z, [(.375, 0), (.375, .07)], 12 if not far else 7, WHITE) for x, z, c in ((-.5, 0, BLU), (.35, .2, RED), (0, -.6, GRN))]; return m
@thing('rj_confete', 130, 0)
def confete(far):      # what lies on the road when a street has danced: paper by the hundred, streamers
    m = M(99)
    for i in range(150 if not far else 40): x, z, a, r = m.R.uniform(-5, 5), m.R.uniform(-3, 3), m.R.uniform(0, 6.28), m.R.uniform(.035, .075) * (1 if not far else 1.8); flat(m, [(x + r * math.cos(a + q), z + r * math.sin(a + q)) for q in (0, 1.57, 3.14, 4.71)], GAY[i % 8], .03)
    for i in range(5 if not far else 2):
        x, z, a = m.R.uniform(-4, 4), m.R.uniform(-2.4, 2.4), m.R.uniform(0, 6.28); p = [(x + t * math.cos(a) + .18 * math.sin(t * 5), z + t * math.sin(a) + .18 * math.cos(t * 5)) for t in np.linspace(0, 1.6, 9)]
        for u, v in zip(p, p[1:]): flat(m, [(u[0], u[1]), (v[0], v[1]), (v[0], v[1] + .05), (u[0], u[1] + .05)], GAY[(i * 3 + 1) % 8], .033)
    return m


# ------------------------------------------------------------------------------------------------------ finds, the climb
@thing('rj_pipa', 200, 0)
def pipa(far):      # a paper kite caught in a crown, its tail hanging
    m = M(100); a, b, c, d = (0, .9, 0), (.65, .1, .1), (0, -.9, 0), (-.65, .1, .1); [m.add([a, q, (0, .1, .05)], [(0, 0, -1)] * 3, rgb(k), [0, 1, 2, 0, 2, 1], .1) or m.add([c, q, (0, .1, .05)], [(0, 0, -1)] * 3, rgb(e), [0, 1, 2, 0, 2, 1], .1) for q, k, e in ((b, RED, YEL), (d, YEL, RED))]; p = [(0, -.9 - t * .5, .15 * math.sin(t * 2)) for t in range(6)]; tube(m, p, .012, WHITE, 3); [sheet(m, (x - .16, y, z), (x + .16, y, z), (x + .1, y - .14, z), (x - .1, y - .14, z), GAY[i]) for i, (x, y, z) in enumerate(p[1:])]; return m
@thing('rj_tucano', 110, 0)
def tucano(far):      # a toucan on a branch
    m = M(101); m.rod((-.9, 0, 0), (.9, .08, 0), .05, .035, 5, '#6a5238'); m.ball(0, .34, 0, .17, '#1c1c20', 9, sy=1.35); m.ball(-.05, .62, -.02, .13, '#1c1c20', 8); m.ball(-.1, .52, -.05, .105, '#fff0c8', 7); m.lathe(-.16, .62, -.02, [(.075, 0), (.07, .2), (.02, .42)], 7, ORA, axis=(-1, -.22, 0)); m.ball(-.12, .66, -.10, .035, TUR, 6); m.quad((.06, .2, -.05), (.06, .2, .05), (.34, -.12, .06), (.34, -.12, -.06), '#1c1c20', both=True); return m
@thing('rj_mico', 90, 0)
def mico(far):      # a small grey monkey sitting, white tufts at its ears, a long ringed tail
    m = M(102); G, D = '#8f8070', '#6a5c50'; m.ball(0, .17, 0, .13, G, 8, sy=1.3); m.ball(0, .38, -.03, .085, G, 8); m.ball(0, .37, -.10, .045, '#4a3c34', 6); [m.ball(q * .085, .41, 0, .045, WHITE, 6) for q in (-1, 1)]; [m.rod((q * .07, .2, -.06), (q * .08, .02, -.16), .022, .018, 4, D) for q in (-1, 1)]
    for i in range(7): a, b = i / 7, (i + 1) / 7; T = lambda t: (.05 + .25 * t, .08 - .42 * t, .10 + .08 * math.sin(t * 3)); m.rod(T(a), T(b), .025, .024, 4, [D, '#b8aa98'][i % 2])
    return m
def entrada(q):      # one side of the forest's gate: a stone pier with a lamp, a wall that goes on beside the road and curves away from it down into the bank (q: 1 left, -1 right)
    def f(far):
        m = M(121); ST = ['#a49a88', '#978c7a', '#b0a694', '#8d8373']; m.box(0, -2, 0, 1.5, 4.6, 1.5, ST[0]); m.box(0, 2.6, 0, 1.8, .22, 1.8, STONE); m.box(0, 2.82, 0, .5, .12, .5, IRON); m.lathe(0, 2.94, 0, [(.2, 0), (.27, .22), (.2, .46), (.03, .62)], 8 if not far else 5, '#ffe8b8', gloss=.4)
        n = 7 if not far else 4
        for i in range(n): a = (i + .5) / n * 1.15; x, z = .6 + 7.4 * math.sin(a), q * (-6.4 * (1 - math.cos(a)) - .1); m.box(x, -2.4, z, 7.4 * 1.15 / n + .12, 3.75 - .5 * i / n, .62, ST[i % 4], yaw=q * a); m.box(x, 1.35 - .5 * i / n, z, 7.4 * 1.15 / n + .16, .16, .8, STONE, yaw=q * a)
        m.box(0, 1.05, q * .79, 1.0, .8, .06, '#2c4a34'); m.box(0, 1.42, q * .83, .7, .07, .02, WHITE); m.box(0, 1.24, q * .83, .5, .05, .02, WHITE); return m
    return f
for k, q in enumerate((1, -1)): thing(f'rj_entrada{k}', 420, 0, [3.1, '#ffd8a0', .5])(entrada(q))
@thing('rj_poco', 260, 0)
def poco(far):      # the pool a waterfall drops into: dark water, foam where it lands (+z, away from the road), boulders round it
    m = M(122); R = m.R; n = 20 if not far else 10; rim = [1 + .13 * math.sin(i * 1.9) + .09 * math.cos(i * 3.1) for i in range(n)]; P = lambda i, k, y: (7.6 * k * rim[i % n] * math.cos(i / n * 6.283), y, 5.4 * k * rim[i % n] * math.sin(i / n * 6.283))
    for i in range(n): flat3 = [P(i, 1, .22), (0, .22, 0), P(i + 1, 1, .22)]; m.add(flat3, [(0, 1, 0)] * 3, rgb('#24443f') * R.uniform(.95, 1.06), [0, 1, 2, 0, 2, 1], .95)
    for i in range(16 if not far else 6): x, z, r = R.uniform(-3.4, 3.4), R.uniform(1.2, 4.4), R.uniform(.35, .95); m.lathe(x, .2, z, [(r, 0), (r * .8, .07), (.02, .1)], 7, ['#eef4f2', '#cfe0dc'][i % 2])
    for i in range(n): x, _, z = P(i, 1.04, 0); r = R.uniform(.5, 1.05) * (1.25 if z < 0 and i % 3 == 0 else 1); c = ['#5d5a50', '#4c4a42', '#6a665a'][i % 3]; m.lathe(x, -.35, z, [(r, 0), (r * 1.05, r * .45), (r * .72, r * .95), (.02, r * 1.12)], 7 if not far else 5, c)
    return m
@thing('rj_bica', 260, .3)
def bica(far):      # an old roadside spring: a tiled arch in a stone wall, water into a basin
    m = M(103); m.box(0, -.5, .35, 5.2, 3.0, .7, '#8f8578'); m.box(0, 2.5, .35, 5.5, .2, .9, STONE); m.lathe(0, 2.7, .35, [(1.3, 0), (1.2, .4), (.05, .9)], 12 if not far else 6, STONE); m.box(0, .4, -.02, 2.4, 2.0, .06, '#3f7fb0')
    for i in range(6 if not far else 3):
        for j in range(5 if not far else 2): m.box(-1.0 + i * (.4 if not far else 1.0), .5 + j * (.4 if not far else 1.0), -.06, .22, .22, .02, [WHITE, YEL][(i + j) % 2], yaw=0)
    m.box(0, 0, -.7, 2.6, .55, 1.3, STONE); m.box(0, .5, -.7, 2.2, .06, .95, '#3f6f70', gloss=.9); m.lathe(0, 1.25, -.05, [(.12, 0), (.05, .22)], 7, '#8a6a30', axis=(0, 0, -1)); m.rod((0, 1.23, -.27), (0, .55, -.5), .035, .06, 5, '#dbeef2'); [tuft(m, x, .1, -.2, .4, LEAF, far, 9) for x in (-2.0, 2.05)]; return m
def bambu(k):      # a clump of giant bamboo that leans over the road: canes in an arc, leaves at their ends
    def f(far):
        m = M(104 + k); n = 13 if not far else 6
        for i in range(n):
            a, r = i * 2.4, .15 + .10 * i ** .7; x0, z0 = r * math.cos(a), r * math.sin(a) * 1.3; H = m.R.uniform(9, 13); lean = m.R.uniform(3.4, 6.2); side = m.R.uniform(-1.6, 1.6); c = tint(['#7f9a4a', '#a8a850', '#5f8a42'][i % 3], float(m.R.uniform(.85, 1.1))); Q = lambda t: np.array((x0 + side * t * t, H * (t - .28 * t ** 3), z0 - lean * t * t)); st = 6 if not far else 3
            for j in range(st): m.rod(Q(j / st), Q((j + 1) / st), .075 * (1 - .6 * j / st), .075 * (1 - .6 * (j + 1) / st), 5 if not far else 3, c)
            for j in range(11 if not far else 7):
                t = .42 + .58 * j / (10 if not far else 6); p = Q(min(1, t)); w = .55 if not far else .95
                for q in range(2): b = m.R.uniform(0, 6.28); d = np.array((math.cos(b), -.55, math.sin(b))) * m.R.uniform(.9, 1.6); s = np.array((-math.sin(b), 0, math.cos(b))) * w * .5; sheet(m, p - s * .2, p + s * .2, p + d + s, p + d - s, tint(['#5f8f3a', '#7fa845', '#4a7a34'][(i + j + q) % 3], float(m.R.uniform(.8, 1.15))))
        return m
    return f
for k in range(3): thing(f'rj_bambu{k}', 320, .5)(bambu(k))
@thing('rj_placa', 200, .4)
def placa(far):      # a park's wooden board, blank but for a toucan's shape
    m = M(108); [m.box(q * 1.1, 0, 0, .16, 2.3, .16, WOOD) for q in (-1, 1)]; m.box(0, 1.1, 0, 2.6, 1.1, .1, '#5a3f28'); m.box(0, 1.2, -.07, 2.3, .9, .02, '#2e5a3a'); m.ball(-.5, 1.65, -.09, .16, WHITE, 8, sy=1.2); m.box(-.85, 1.68, -.1, .42, .12, .03, ORA); m.box(.35, 1.75, -.09, .9, .07, .02, CREAM); m.box(.35, 1.55, -.09, .7, .07, .02, CREAM); return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'hatch', 'suv', 'bikes', 'scooter', 'shitsugaiki', 'suiso')}
    for n, f in EXTRA.items(): A[n] = two(f)
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Rio: tools/rio/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; b = json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode(); os.makedirs(P('models/rio'), exist_ok=True); open(P('models/rio/street.json'), 'wb').write(b)
    pack(P('models/rio/street.json')); b = open(P('models/rio/street.json'), 'rb').read(); print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
