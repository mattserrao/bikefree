"""Houses, works and towers of the north: the pit town's rows, the village, Roubaix's streets and mills. Fronts look along −z and stand at z 0. [roubaix treatment, 25 Dec 2026]"""
import math
import numpy as np
from .forms import *
SIZE = {}      # name → width, depth


def chimney(m, x, y, z, h=1.5, far=False, w=.7):
    m.box(x, y, z, w, h, .55, BRICK2); m.box(x, y + h, z, w + .14, .14, .7, STONE)
    if not far: [m.lathe(x + e, y + h + .14, z, [(.11, 0), (.09, .4)], 6, TILE) for e in (-w * .25, w * .25)]
def door(m, x, w, h, col, far, lit=0, step=True):
    m.F(x - w / 2, x + w / 2, .15, h, -.03, col); m.F(x - w / 2, x + w / 2, h, h + .42, -.03, tint(LIT, .8) if lit else GLASS, lit); m.box(x, h + .42, -.05, w + .4, .24, .14, STONE)
    if far: return
    for s in (-1, 1): m.box(x + s * (w / 2 + .09), 0, -.05, .18, h + .42, .12, STONE)
    m.F(x - w * .32, x + w * .32, .4, h * .45, -.045, tint(col, .82)); m.F(x - w * .32, x + w * .32, h * .52, h * .92, -.045, tint(col, 1.18)); step and m.box(x, 0, -.2, w + .3, .15, .5, STONE)
def shopwin(m, a, b, y0, y1, z, far, k=0):      # a shop's window: dim within, a lit strip under its lintel, goods on the sill
    m.F(a, b, y0, y1, z, '#3a3630', 0, .45); m.F(a + .06, b - .06, y1 - .28, y1 - .04, z - .01, '#ffcf8a', .55); w = b - a; C = [['#c9a05a', '#b8834a', '#dcb878'], ['#7a2a2a', '#e8dcc0', '#3f6a4a'], ['#2f5a8a', '#e8dcc0', '#c8283a']][k % 3]
    n = max(2, int(w / (.75 if far else .42))); [m.F(a + w * (i + .2) / n, a + w * (i + .85) / n, y0 + .04, y0 + .28 + .34 * m.R.random(), z - .012, tint(C[i % 3], .8 + .3 * m.R.random()), .08) for i in range(n)]
    if not far: [m.F(a + w * t - .03, a + w * t + .03, y0, y1, z - .02, WHITE) for t in (.5,)]; m.F(a, b, y0 + (y1 - y0) * .72, y0 + (y1 - y0) * .72 + .05, z - .02, WHITE)
def shell(m, W, D, H, brick, far, sides=True, back=True):      # four walls
    n = max(1, round(W / 3.2)); m.wall(-W / 2, W / 2, 0, H, 0, brick, n=1 if far else n)
    if back: m.face((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), tint(brick, .86), (0, 0, 1))
    if sides:
        for s in (-1, 1):
            i = len(m.C); m.face((s * W / 2, 0, 0), (s * W / 2, 0, D), (s * W / 2, H, D), (s * W / 2, H, 0), tint(brick, .92), (s, 0, 0)); m.C[i:] = [c * (.74 if v[1] < .01 else 1) for c, v in zip(m.C[i:], m.V[i:])]
def sidewin(m, W, D, Y, far, lit=0):      # a window or two in each gable end, so no end of a row is blank
    for s in (-1, 1):
        for z, y in Y:
            x = s * (W / 2 + .02); g = tint(LIT, .9) if lit and m.R.random() < .5 else GLASS; to = (s, 0, 0); m.face((x + s * .02, y - .12, z - .62), (x + s * .02, y - .12, z + .62), (x + s * .02, y + 1.62, z + .62), (x + s * .02, y + 1.62, z - .62), WHITE, to); m.face((x + s * .04, y, z - .5), (x + s * .04, y, z + .5), (x + s * .04, y + 1.4, z + .5), (x + s * .04, y + 1.4, z - .5), g, to, lit if g != GLASS else 0, .4); m.box(x, y + 1.5, z, .16, .22, 1.5, STONE); m.face((x + s * .05, y, z - .03), (x + s * .05, y, z + .03), (x + s * .05, y + 1.4, z + .03), (x + s * .05, y + 1.4, z - .03), WHITE, to)


# ---------------------------------------------------------------------------------------------------------------- the pit town
def minerow(k):
    def f(far):
        """six small houses under one roof: bands of pale brick, doors in pairs, a yard wall in front"""
        U, n = 5.4, 6; W, D, H = U * n, 8.0, 4.3; m = K(900 + k); brick = [BRICK, BRICK2, '#84503c'][k]; band = ['#c9b08a', '#d8cdb8', '#c9a05a'][k]; roof = [TILE, SLATE, '#7a4030'][k]; shell(m, W, D, H, brick, far); m.saddle(-W / 2, W / 2, 0, D, H, 3.1, roof, gable=brick)
        for y in (.0, 1.0, 3.55): m.F(-W / 2, W / 2, y + .02, y + (.55 if y == 0 else .16), -.012, '#4e4644' if y == 0 else band)
        m.F(-W / 2, W / 2, H - .34, H - .06, -.02, band); sidewin(m, W, D, ((D * .3, 1.1), (D * .7, 1.1), (D * .5, 4.4)), far, .5)
        for i in range(n):
            x0 = -W / 2 + U * i; s = 1 if i % 2 else -1; xd = x0 + U / 2 - s * (U / 2 - .85); xw = x0 + U / 2 + s * .75; lit = .7 if m.R.random() < .62 else 0; door(m, xd, .95, 2.1, ['#5a2a24', '#2f4a3a', '#2a3a5a', '#6a5a3a', '#7a7468', '#3a2a2a'][(i * 5 + k) % 6], far, lit * .8); m.win(xw, 1.15, 1.35, 1.5, 0, far, lit, lintel=band)
            if not far: [m.F(xw + e * .98 - .24, xw + e * .98 + .24, 1.1, 2.68, -.05, ['#5f7a6a', '#6a7f96', '#8a6a4a', '#7a3a34'][(i + k) % 4]) for e in (-1, 1)]
            if k != 1:      # dormers
                z = 1.5; m.box(xw, H + .35, z + .9, 1.5, 1.35, 2.2, brick); m.F(xw - .45, xw + .45, H + .55, H + 1.5, z - .22, tint(LIT, .9) if lit and i % 2 else GLASS, .6 if lit and i % 2 else 0, .4); m.box(xw, H + 1.7, z + .8, 1.9, .16, 2.6, roof)
            if i % 2 == 0: chimney(m, x0 + U, H + 2.7, D / 2, 1.5, far, .95)
            z = -3.0; g = 1.1      # its yard: a low wall, a gate, something growing or standing there
            m.box(xw - s * .1, 0, z, U - g - .35, .75, .24, tint(brick, .95)); m.box(xw - s * .1, .75, z, U - g - .25, .1, .36, band)
            if not far:
                for e in (-1, 1): m.box(xd + e * (g / 2 + .08), 0, z, .3, 1.15, .3, brick); m.box(xd + e * (g / 2 + .08), 1.15, z, .4, .12, .4, band)
                for q in range(6): m.F(xd - g / 2 + .1 + q * .17, xd - g / 2 + .15 + q * .17, .1, .95, z, '#3c4a44')
                m.F(xd - g / 2, xd + g / 2, .8, .87, z - .01, '#3c4a44'); c = ['#4a6a34', '#5a7a3a', '#6a7a4a'][i % 3]
                for q in range(4): m.ball(xw - 1.2 + q * .8 + m.R.uniform(-.2, .2), .3, z + .9 + m.R.uniform(0, .8), .34 + .14 * m.R.random(), tint(c, .8 + .4 * m.R.random()), 6, sy=.8)
                if i % 3 == 1: m.box(xw, .25, -.9, .9, .06, .5, WOOD); m.box(xw, 0, -.9, .8, .25, .1, WOOD)
        return m
    return f
for _k in range(3): thing(f'mn_row{_k}', reach=1100, foot=.5)(minerow(_k)); SIZE[f'mn_row{_k}'] = (32.6, 8)


def semi(k):
    def f(far):      # a foreman's double house: a gable to the street at either end
        m = K(910 + k); W, D, H = 13.0, 9.0, 5.0; brick = [BRICK3, BRICK][k]; band = '#d8cdb8'; shell(m, W, D, H, brick, far); m.saddle(-W / 2, W / 2, 0, D, H, 3.4, [SLATE, TILE][k], gable=brick); m.F(-W / 2, W / 2, .02, .6, -.012, '#4e4644'); sidewin(m, W, D, ((D * .3, 1.2), (D * .7, 1.2), (D * .5, 5.0)), far, .5)
        for s in (-1, 1):
            x = s * (W / 2 - 2.3); m.box(x, 0, -.35, 4.0, H, .7, brick); m.tri((x - 2.2, H, -.7), (x + 2.2, H, -.7), (x, H + 2.9, -.7), brick, (0, 0, -1)); [m.face((x + e * 2.4, H - .25, -.95), (x, H + 3.0, -.95), (x, H + 3.0, D / 2), (x + e * 2.4, H - .25, D / 2 - 3.4), [SLATE, TILE][k], (e, 1, 0)) for e in (-1, 1)]; [m.rod((x + e * 2.4, H - .3, -.96), (x, H + 2.95, -.96), .10, .10, 4, WHITE) for e in (-1, 1)]
            z = -.7; lit = .7 if m.R.random() < .7 else 0; m.win(x, 1.1, 1.9, 1.6, z, far, lit, lintel=band); m.win(x, H - .5, 1.2, 1.5, z, far, 0, lintel=band); door(m, s * 1.5, 1.0, 2.1, '#2f4a3a' if s > 0 else '#5a2a24', far); m.win(s * 1.5, 3.1, .9, 1.2, 0, far, lit, lintel=band); chimney(m, s * 1.6, H + 2.9, D / 2, 1.8, far, 1.0)
        m.box(0, 0, -3.4, W + 1, .8, .26, brick); m.box(0, .8, -3.4, W + 1.1, .1, .38, band); return m
    return f
for _k in range(2): thing(f'mn_semi{_k}', reach=900, foot=.5)(semi(_k)); SIZE[f'mn_semi{_k}'] = (14.4, 9)


@thing('mn_hall', reach=1500, foot=.6)
def hall(far):      # the pit's own building: washrooms and lamp room, tall round-headed windows, stepped gable, a clock
    m = K(920); W, D, H = 40.0, 15.0, 9.0; shell(m, W, D, H, BRICK2, far); m.saddle(-W / 2, W / 2, 0, D, H, 4.6, '#5a5f63', gable=BRICK2); m.F(-W / 2, W / 2, .02, 1.1, -.012, '#473d3b'); m.F(-W / 2, W / 2, H - .7, H - .3, -.04, '#c9b08a'); sidewin(m, W, D, ((4, 3), (7.5, 3), (11, 3), (7.5, 8.6)), far, .6)
    for x in np.linspace(-W / 2 + 2.6, W / 2 - 2.6, 10):
        if abs(x) < 5.4: continue
        lit = .75 if m.R.random() < .75 else .0; n = 4 if far else 8; P = [(x - 1.1, 2.0), (x + 1.1, 2.0)] + [(x + 1.1 * math.cos(t), 6.0 + 1.1 * math.sin(t)) for t in np.linspace(0, math.pi, n)]; m.poly([(a, b) for a, b in P], -.05, tint(LIT, .9) if lit else GLASS, lit)
        if not far: [m.F(x + e - .04, x + e + .04, 2.0, 7.0, -.07, '#3c4a44') for e in (-.5, 0, .5)]; [m.F(x - 1.1, x + 1.1, y, y + .07, -.07, '#3c4a44') for y in (3.3, 4.6, 5.9)]
        m.box(x + 2.0, 0, -.12, .7, H, .3, BRICK); m.box(x, 1.75, -.14, 2.7, .22, .3, '#c9b08a')
    m.box(0, 0, 2.3, 9.6, H + 2.2, 6.0, BRICK2)
    for i in range(5): m.box(0, H + 2.2 + i * .95, -.35, 9.6 - i * 1.9, .95, .7, BRICK2); m.box(0, H + 3.15 + i * .95, -.35, 9.8 - i * 1.9, .14, .9, STONE)
    m.F(-2.0, 2.0, .1, 4.4, -.75, '#2f4a3a'); m.box(0, 4.4, -.8, 5.0, .4, .5, STONE); m.lathe(0, H + 1.9, -1.0, [(1.25, 0), (1.25, .08), (.01, .08)], 10 if far else 20, '#f7f2e4', .5, axis=(0, 0, -1)); m.rod((0, H + 1.9, -1.12), (0, H + 2.8, -1.12), .05, .04, 4, '#1c1c1e'); m.rod((0, H + 1.9, -1.12), (.55, H + 1.7, -1.12), .05, .04, 4, '#1c1c1e'); m.box(0, 5.4, -.75, 8.6, 1.5, .1, '#e8dcc0'); m.word('FOSSE 9', 0, 5.75, -.82, .8, '#3a2a26'); return m
SIZE['mn_hall'] = (41, 15)


@thing('mn_tower', reach=4000)
def headframe(far):
    """the winding tower: four riveted legs, two back stays leaning to the engine house, the stage for its wheels (mn_wheel turns there), a shed at its foot"""
    m = K(930); C1 = '#3f4a4c'; H = 33.0; a = 4.6; b = 2.9
    leg = lambda s, t, y: np.array((s * (a + (b - a) * y / H), y, t * (a + (b - a) * y / H)))
    Y = np.linspace(0, H, 5 if far else 9)
    for s in (-1, 1):
        for t in (-1, 1): m.rod(leg(s, t, 0), leg(s, t, H), .34, .26, 4, C1)
    for y0, y1 in zip(Y, Y[1:]):
        for (s, t), (u, v) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.rod(leg(s, t, y1), leg(u, v, y1), .16, .16, 3, C1); m.rod(leg(s, t, y0), leg(u, v, y1), .11, .11, 3, C1); m.rod(leg(u, v, y0), leg(s, t, y1), .11, .11, 3, C1)
    for s in (-1, 1): m.rod((s * 5.2, 0, 21), (s * 2.6, H + 1, 1.5), .42, .32, 4, C1); [m.rod((s * (5.2 - 2.6 * q), H * q, 21 - 19.5 * q), (-s * (5.2 - 2.6 * (q + .16)), H * (q + .16), 21 - 19.5 * (q + .16)), .12, .12, 3, C1) for q in (.1, .3, .5, .7)]
    m.box(0, H, 0, 9.0, .35, 9.6, '#59605e'); [m.rod((x, H + .35, z), (x, H + 1.45, z), .05, .05, 3, C1) for x in (-4.4, 0, 4.4) for z in (-4.7, 4.7)]; [m.box(0, H + 1.4, z, 9, .08, .08, C1) for z in (-4.7, 4.7)]; [m.box(x, H + 1.4, 0, .08, .08, 9.5, C1) for x in (-4.4, 4.4)]
    for x in (-3.1, -.4, .4, 3.1): m.lattice((x, H + .3, 0), (x, H + 4.1, 0), (1.6, .7), 2, C1, .10)
    m.saddle(-4.3, 4.3, -3.2, 3.2, H + 8.0, 1.5, '#5a5f63', gable='#4e5654'); [m.rod((x, H + .3, z), (x, H + 8.0, z), .13, .13, 4, C1) for x in (-4.1, 4.1) for z in (-3.0, 3.0)]
    m.box(0, 0, 0, 12.5, 7.4, 12.5, BRICK2); m.box(0, 7.4, 0, 13.0, .35, 13.0, STONE)
    for z, t in ((-6.27, -1),):
        for x in (-4, 0, 4): m.F(x - 1.1, x + 1.1, 2.4, 5.8, z, tint(LIT, .85), .7); [m.F(x + e - .04, x + e + .04, 2.4, 5.8, z - .02, '#3c4a44') for e in (-.4, .4)]; m.box(x, 5.8, z, 2.7, .3, .2, STONE)
    for s in (-1, 1):
        for zz in (-3.6, 0, 3.6): m.face((s * 6.27, 2.4, zz - 1), (s * 6.27, 2.4, zz + 1), (s * 6.27, 5.8, zz + 1), (s * 6.27, 5.8, zz - 1), tint(LIT, .8), (s, 0, 0), .6)
    for x, y in ((-3.6, H + .8), (3.6, H + .8), (0, H * .55)): m.ball(x, y, -4.9 if y > 20 else -3.9, .28, '#fff0c8', 6, 1)
    return m
@thing('mn_wheel', reach=4000)
def wheel(far):
    m = K(931); m.ring(0, 0, 0, 3.0, .20, 14 if far else 28, '#2f3638', sides=4); m.ring(0, 0, 0, 2.7, .08, 12 if far else 24, '#2f3638', sides=3); m.lathe(0, 0, -.35, [(.42, 0), (.42, .7)], 8, '#2f3638', axis=(0, 0, 1))
    for i in range(8): t = i * math.pi / 4 + .2; m.rod((0, 0, 0), (2.9 * math.cos(t), 2.9 * math.sin(t), 0), .08, .07, 4, '#59605e')
    return m


def stack(H, r0, r1, name=None, seed=0):
    def f(far):      # a works' chimney of round brick, iron hoops, a crown
        m = K(940 + seed); n = 10 if far else 18; m.box(0, 0, 0, r0 * 2.8, 5.0, r0 * 2.8, BRICK2); m.box(0, 5.0, 0, r0 * 3.0, .4, r0 * 3.0, STONE); prof = [(r0 + (r1 - r0) * t, 5.4 + (H - 5.4) * t, tint(BRICK, 1.04 - .34 * t ** 3)) for t in np.linspace(0, 1, 5 if far else 9)]; m.lathe(0, 0, 0, prof, n, BRICK); m.lathe(0, H - 2.2, 0, [(r1 * 1.05, 0, BRICK3), (r1 * 1.28, .7, BRICK3), (r1 * 1.28, 1.5, '#4a3632'), (r1 * .9, 2.2, '#2a2220')], n, BRICK3)
        for t in np.linspace(.12, .88, 4 if far else 8): r = r0 + (r1 - r0) * t; m.lathe(0, 5.4 + (H - 5.4) * t, 0, [(r + .05, 0), (r + .05, .16)], n, '#3a3432')
        return m
    return f
thing('mn_stack', reach=4000, foot=.6)(stack(36, 2.1, 1.35, seed=1)); thing('rx_stack', reach=5000, foot=.6)(stack(52, 2.6, 1.5, seed=2)); thing('rx_stack2', reach=5000, foot=.6)(stack(42, 2.3, 1.35, seed=3))


# ---------------------------------------------------------------------------------------------------------------- the village and the farms
WHITEW, OCHRE = '#e6dfd0', '#d8c49a'
def vhouse(k):
    W, D, H, roof, wall, foot_ = [(9.6, 8.6, 3.2, TILE, WHITEW, '#3a3432'), (11.0, 9.0, 5.6, SLATE, BRICK, '#5a4a44'), (8.4, 8.6, 5.8, TILE, BRICK3, '#4e4644'), (12.4, 9.0, 3.4, TILE, BRICK, '#4e4644'), (9.4, 9.0, 6.0, SLATE, OCHRE, '#5a5048'), (10.2, 9.0, 5.8, TILE, WHITEW, '#6b2f26')][k]; SIZE[f'vl_h{k}'] = (W, D)
    def f(far):
        m = K(950 + k); shell(m, W, D, H, wall, far); m.saddle(-W / 2, W / 2, 0, D, H, 3.7 if H < 4 else 3.3, roof, gable=wall, over=.3); m.F(-W / 2, W / 2, .02, .55, -.012, foot_); sidewin(m, W, D, ((D * .32, 1.2), (D * .68, 1.2), *(((D * .32, 3.9), (D * .68, 3.9)) if H > 5 else ()), (D * .5, H + .5)), far, 0); sh = ['#3f6a5a', '#7a3a34', '#4a6a8a', '#e0dccf', '#6a4a34', '#2f5f7a'][k]; band = STONE if wall not in (WHITEW, OCHRE) else '#b5694a'
        n = max(2, round(W / 2.5)); X = np.linspace(-W / 2, W / 2, n + 1); X = (X[1:] + X[:-1]) / 2; dd = {0: 1, 1: 2, 2: 0, 3: 2, 4: 1, 5: 1}[k]
        shop = k in (2, 4)
        if shop:
            x0, x1 = (-W / 2 + 2.6, W / 2 - .5) if dd == 0 else (-W / 2 + .5, W / 2 - .5); col = ['#2f4a3a', '#6b2f26'][k == 4]; m.F(x0, x1, .1, 3.2, -.05, col); q = [(x0 + .3, (x0 + x1) / 2 - (.6 if dd else .15)), ((x0 + x1) / 2 + (.6 if dd else .15), x1 - .3)]; [shopwin(m, a, b, .75, 2.5, -.08, far, 0 if k == 4 else 1) for a, b in q]; m.box((x0 + x1) / 2, 2.65, -.1, x1 - x0, .55, .16, tint(col, 1.1)); m.word(['CAFE', 'BOULANGERIE'][0] if k == 2 else 'BOULANGER', (x0 + x1) / 2, 2.76, -.2, .32, '#f0e2b0', bold=.18); dd and m.F((x0 + x1) / 2 - .5, (x0 + x1) / 2 + .5, .12, 2.5, -.09, tint(col, .7)); dd == 0 and door(m, X[0] + .1, 1.0, 2.15, sh, far)
            if not far: m.quad((x0, 3.2, -.1), (x1, 3.2, -.1), (x1, 2.75, -1.35), (x0, 2.75, -1.35), ['#c8283a', '#e8dcc0'][k == 4], both=True); m.quad((x0, 2.75, -1.35), (x1, 2.75, -1.35), (x1, 2.5, -1.37), (x0, 2.5, -1.37), WHITE, both=True)
        else:
            for i, x in enumerate(X):
                if i == dd: door(m, x, 1.05, 2.1, sh, far)
                else: m.win(x, 1.0, 1.05, 1.45, 0, far, 0, lintel=band); not far and [m.F(x + e * .82 - .24, x + e * .82 + .24, .95, 2.5, -.05, sh) for e in (-1, 1)]
        if H > 5: [m.win(x, 3.6, 1.0, 1.45, 0, far, 0, lintel=band) for x in X]; m.F(-W / 2, W / 2, 3.12, 3.3, -.03, band)
        else: [(m.box(x, H + .5, 1.3, 1.3, 1.25, 2.4, wall), m.F(x - .4, x + .4, H + .7, H + 1.55, .09, GLASS, 0, .4), m.box(x, H + 1.75, 1.2, 1.7, .15, 2.8, roof)) for x in X[::2]]
        m.box(0, H - .16, -.1, W + .1, .2, .26, WHITE if wall != WHITEW else '#b9b2a4'); chimney(m, -W / 2 + .8, H + 2.6, D / 2, 1.7, far); chimney(m, W / 2 - .8, H + 2.6, D / 2, 1.5, far); return m
    return f
for _k in range(6): thing(f'vl_h{_k}', reach=1000, foot=.4)(vhouse(_k))


@thing('vl_church', reach=5000, foot=.6)
def church(far):      # a brick church of the plain: a square tower before the nave, a slate spire
    m = K(960); T, H = 7.2, 19.0; m.box(0, 0, T / 2, T, H, T, BRICK); W, D, h = 13.0, 27.0, 8.5
    for s in (-1, 1):
        m.face((s * W / 2, 0, T), (s * W / 2, 0, T + D), (s * W / 2, h, T + D), (s * W / 2, h, T), BRICK, (s, 0, 0)); m.face((s * (W / 2 + .5), h - .4, T - .3), (s * (W / 2 + .5), h - .4, T + D + .3), (0, h + 6.5, T + D + .3), (0, h + 6.5, T - .3), SLATE, (s, 1, 0))
        for z in np.arange(T + 3, T + D - 1, 4.6):
            m.face((s * (W / 2 + .03), 2.4, z - .8), (s * (W / 2 + .03), 2.4, z + .8), (s * (W / 2 + .03), 6.0, z + .8), (s * (W / 2 + .03), 6.0, z - .8), '#4a5a74', (s, 0, 0), 0, .4); m.tri((s * (W / 2 + .03), 6.0, z - .8), (s * (W / 2 + .03), 6.0, z + .8), (s * (W / 2 + .03), 7.0, z), '#4a5a74', (s, 0, 0)); m.box(s * (W / 2 + .3), 0, z + 2.3, .9, 6.6, .8, BRICK2); m.box(s * (W / 2 + .3), 6.6, z + 2.3, 1.0, .25, .9, STONE)
    for z, t in ((T, -1), (T + D, 1)): m.face((-W / 2, 0, z), (W / 2, 0, z), (W / 2, h, z), (-W / 2, h, z), BRICK, (0, 0, t)); m.tri((-W / 2, h, z), (W / 2, h, z), (0, h + 6.4, z), BRICK, (0, 0, t))
    for s in (-1, 1): [m.box(s * T / 2, 0, zz, 1.0, 15.0, 1.0, BRICK2) for zz in (0, T)]
    for y in (6.4, 12.8, H - .3): m.box(0, y, T / 2, T + .5, .35, T + .5, STONE)
    m.poly([(-1.3, 0), (1.3, 0), (1.3, 3.0), (.7, 4.1), (0, 4.6), (-.7, 4.1), (-1.3, 3.0)], -.06, '#4a3426'); m.lathe(0, 9.4, -.05, [(.01, 0), (1.4, 0), (1.4, .1)], 10 if far else 20, '#f2ecdc', axis=(0, 0, -1)); m.rod((0, 9.4, -.18), (0, 10.4, -.18), .05, .04, 4, '#1c1c1e'); m.rod((0, 9.4, -.18), (-.6, 9.1, -.18), .05, .04, 4, '#1c1c1e')
    for ax, s in (((0, 0, -1), -1), ((0, 0, 1), 1), ((-1, 0, 0), -1), ((1, 0, 0), 1)):
        for e in (-1.4, 1.4):
            if ax[2]: z = -.05 if s < 0 else T + .05; m.face((e - .7, 13.8, z), (e + .7, 13.8, z), (e + .7, 17.6, z), (e - .7, 17.6, z), '#2a2826', ax)
            else: x = s * (T / 2 + .05); m.face((x, 13.8, T / 2 + e - .7), (x, 13.8, T / 2 + e + .7), (x, 17.6, T / 2 + e + .7), (x, 17.6, T / 2 + e - .7), '#2a2826', ax)
    m.lathe(0, H, T / 2, [(T * .74, 0), (T * .52, 1.6), (.08, 17.5)], 8, SLATE); m.rod((0, H + 17.3, T / 2), (0, H + 20.0, T / 2), .07, .05, 4, '#c9a03a'); m.box(0, H + 19.0, T / 2, 1.1, .12, .1, '#c9a03a'); [m.lathe(s * 3.0, H, T / 2 + t * 3.0, [(.55, 0), (.55, 1.0), (.02, 3.2)], 6, SLATE) for s in (-1, 1) for t in (-1, 1)]; return m


@thing('vl_cense', reach=1800, foot=.5)
def cense(far):      # a great square farm: white walls round a yard, a gate tower with a dovecote, long tiled barns
    m = K(965); W, D, w, H = 52.0, 46.0, 9.0, 5.2; wall = WHITEW; foot_ = '#3a3432'
    def wing(x, z, L, turn, brick=wall, rise=4.4):
        def g():
            shell(m, L, w, H, brick, far); m.saddle(-L / 2, L / 2, 0, w, H, rise, TILE, gable=brick); m.F(-L / 2, L / 2, .02, .9, -.012, foot_)
            for q in np.arange(-L / 2 + 4, L / 2 - 2, 6.2): m.win(q, 1.6, 1.0, 1.3, 0, far, 0, frame='#6a7a4a', lintel='#b5694a', sill=False)
            m.F(-L / 2, L / 2, H - .5, H - .2, -.02, '#b5694a')
        m.turned(g, x, z, turn)
    wing(-W / 4 - 2.6, 0, W / 2 - 5.2, 0); wing(W / 4 + 2.6, 0, W / 2 - 5.2, 0); wing(-W / 2, D / 2, D, 90, BRICK, 4.8); wing(W / 2, D / 2, D, -90, BRICK, 4.8); wing(0, D, W, 180, wall)
    m.box(0, 0, w / 2 - .6, 10.6, 9.4, w - 1.0, wall); m.lathe(0, 9.4, w / 2 - .6, [(8.0, -.1), (5.4, 2.4), (.3, 5.4)], 4, TILE); m.F(-2.3, 2.3, 0, 4.0, -.66, '#241f1c'); n = 10; m.poly([(2.3 * math.cos(t), 4.0 + 1.6 * math.sin(t)) for t in np.linspace(0, math.pi, n)], -.66, '#241f1c'); m.F(-5.3, 5.3, .02, .9, -.62, foot_); [m.F(x - .3, x + .3, 7.0, 7.7, -.64, '#241f1c') for x in (-1.6, -.5, .5, 1.6)]; m.box(0, 6.4, -.7, 5.2, .16, .3, '#b5694a'); return m


@thing('vl_barn', reach=1400, foot=.5)
def barn(far):
    m = K(967); W, D, H = 22.0, 11.0, 5.0; shell(m, W, D, H, BRICK, far); m.saddle(-W / 2, W / 2, 0, D, H, 5.0, TILE, gable=BRICK); m.F(-2.4, 2.4, .05, 4.4, -.04, '#4a5a44'); [m.F(-.03, .03, .05, 4.4, -.06, '#2a2f28')]; [m.F(x - .16, x + .16, 1.6, 3.4, -.03, '#241f1c') for x in (-9, -7, -5, 5, 7, 9)]; sidewin(m, W, D, ((D * .5, 5.6),), far); return m
SIZE['vl_barn'] = (22, 11)


# ---------------------------------------------------------------------------------------------------------------- Roubaix
GLAZE = ['#e8dfc8', '#8a4a38', '#d8b878', '#b56a4e', '#6f3a30', '#cfd4cc', '#a85a40']
def town(k):
    W, H, lv, roof, wall, kind = [(7.2, 10.4, 3, SLATE, 0, 'bow'), (8.4, 11.8, 3, SLATE, 1, 'shop'), (6.6, 10.0, 3, TILE, 2, 'plain'), (9.6, 13.4, 4, SLATE, 4, 'shop'), (7.6, 11.0, 3, SLATE, 3, 'gable'), (8.8, 12.0, 3, SLATE, 5, 'bow'), (12.0, 13.8, 4, SLATE, 6, 'corner'), (7.0, 9.6, 3, TILE, 1, 'gable')][k]; D = 11.0; SIZE[f'rx_h{k}'] = (W, D); wall = GLAZE[wall]
    def f(far):
        m = K(970 + k); brick = wall; band = STONE if k not in (0, 5) else '#a85a40'; shell(m, W, D, H, brick, far, sides=False); [m.face((s * W / 2, 0, 0), (s * W / 2, 0, D), (s * W / 2, H, D), (s * W / 2, H, 0), tint(BRICK2, .96), (s, 0, 0)) for s in (-1, 1)]; fh = 3.7; uh = (H - fh - .5) / (lv - 1); n = 2 if W < 7.5 else 3 if W < 11 else 4; X = np.linspace(-W / 2, W / 2, n + 1); X = (X[1:] + X[:-1]) / 2; pal = ['#24443a', '#6b2f26', '#2a3f5a', '#3a2a22', '#8a2a2a', '#24486f', '#2f4f3f', '#5a4a34'][k]
        m.F(-W / 2, W / 2, .02, .7, -.02, '#5a5450'); sidewin(m, W, D, [(D * q, fh + .9 + uh * j) for j in range(lv - 1) for q in (.3, .7)], far)
        if kind in ('shop', 'corner'):
            x0, x1 = -W / 2 + .35, W / 2 - .35; m.F(x0, x1, .1, 3.35, -.06, pal); q = np.linspace(x0 + .2, x1 - .2, n + 1); mid = n // 2
            for i in range(n): a, b = q[i] + .1, q[i + 1] - .1; shopwin(m, a, b, .65, 2.55, -.09, far, k + i) if i != mid else m.F(a, b, .1, 2.55, -.09, tint(pal, .7), 0, .3)
            m.box(0, 2.75, -.14, x1 - x0, .62, .22, tint(pal, 1.12)); m.word(['', 'CHEZ LOUIS', '', 'ESTAMINET', '', '', 'GRAND CAFE'][k], 0, 2.88, -.27, .36, '#f0dca8', bold=.18, glow=.35)
            if not far: m.quad((x0, 3.4, -.12), (x1, 3.4, -.12), (x1, 2.9, -1.5), (x0, 2.9, -1.5), ['', '#c8283a', '', '#2d4a9a', '', '', '#f0e6d0'][k], both=True); m.quad((x0, 2.9, -1.5), (x1, 2.9, -1.5), (x1, 2.62, -1.52), (x0, 2.62, -1.52), WHITE, both=True)
        else: door(m, X[0], 1.15, 2.5, pal, far, .6 if k % 2 else 0); [m.win(x, 1.1, 1.25, 1.9, 0, far, .6 if (i + k) % 2 else 0, lintel=band) for i, x in enumerate(X[1:])]
        for j in range(lv - 1):
            y = fh + uh * j + .55; h = min(2.1, uh - .95)
            m.F(-W / 2, W / 2, fh + uh * j - .1, fh + uh * j + .14, -.05, band)
            for i, x in enumerate(X):
                if kind == 'bow' and i == n - 1 and j < 2: continue
                m.win(x, y, 1.15, h, 0, far, .65 if m.R.random() < .22 else 0, lintel=band)
                if not far and j == 0 and kind in ('plain', 'shop', 'corner'): m.box(x, y - .28, -.32, 1.7, .1, .62, STONE); [m.F(x - .8 + e * .2, x - .77 + e * .2, y - .2, y + .7, -.6, '#23282b') for e in range(9)]; m.box(x, y + .7, -.6, 1.7, .05, .05, '#23282b')
        if kind == 'bow':      # a bow window up the front
            x, y0, y1 = X[-1], fh, fh + uh * 2 - .2; w = min(2.6, W / n - .2); P = [(x - w / 2, 0), (x - w * .32, -.85), (x + w * .32, -.85), (x + w / 2, 0)]
            for (a, b), (c, d) in zip(P, P[1:]):
                to = ((b - d) * 1.0, 0, (c - a) * -1.0); m.face((a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b), tint(brick, 1.04), to); mx, mz, ux, uz = (a + c) / 2, (b + d) / 2, (c - a) * .36, (d - b) * .36; e = np.array(to) / np.linalg.norm(to) * .05
                for j in range(2): yy = y0 + uh * j + .6; m.face((mx - ux + e[0], yy, mz - uz + e[2]), (mx + ux + e[0], yy, mz + uz + e[2]), (mx + ux + e[0], yy + uh * .62, mz + uz + e[2]), (mx - ux + e[0], yy + uh * .62, mz - uz + e[2]), tint(LIT, .9) if j == 0 else GLASS, to, .6 if j == 0 else 0, .4)
                if not far:
                    n_ = e * .4; bar = lambda p, q, lo, hi: m.face((mx + ux * p + e[0] + n_[0], lo, mz + uz * p + e[2] + n_[2]), (mx + ux * q + e[0] + n_[0], lo, mz + uz * q + e[2] + n_[2]), (mx + ux * q + e[0] + n_[0], hi, mz + uz * q + e[2] + n_[2]), (mx + ux * p + e[0] + n_[0], hi, mz + uz * p + e[2] + n_[2]), WHITE, to)
                    for j in range(2): yy = y0 + uh * j + .6; hh = uh * .62; bar(-.05, .05, yy, yy + hh); bar(-1, 1, yy + hh * .66, yy + hh * .69); bar(-1.06, -.96, yy, yy + hh); bar(.96, 1.06, yy, yy + hh); bar(-1.06, 1.06, yy - .06, yy + .04); bar(-1.06, 1.06, yy + hh - .04, yy + hh + .06)
            m.lathe(x, y0 - .45, -.05, [(.3, 0), (w * .5, .45)], 6, band); m.lathe(x, y1, -.1, [(w * .56, 0), (w * .5, .3), (.05, 1.0)], 6, SLATE)
        for s in (-1, 1): m.box(s * (W / 2 - .18), 0, -.05, .36, H, .16, tint(brick, .86)) if not far else None
        m.box(0, H - .45, -.16, W + .1, .45, .5, band); not far and [m.box(-W / 2 + .35 + i * .62, H - .75, -.12, .2, .3, .3, band) for i in range(int(W / .62))]
        if kind == 'gable':      # a stepped gable to the street
            for i in range(5): m.box(0, H + i * .78, .25, W - i * W * .2, .78, .5, brick); m.box(0, H + .78 * (i + 1), .25, W - i * W * .2 + .1, .12, .62, band)
            m.F(-.55, .55, H + .4, H + 1.9, -.03, GLASS, 0, .4)
        # a slate roof, steep to the street, with dormers
        m.face((-W / 2, H, -.1), (W / 2, H, -.1), (W / 2, H + 2.6, 1.7), (-W / 2, H + 2.6, 1.7), roof, (0, 1, -1)); m.face((-W / 2, H + 2.6, 1.7), (W / 2, H + 2.6, 1.7), (W / 2, H + 3.1, D / 2), (-W / 2, H + 3.1, D / 2), tint(roof, 1.1), (0, 1, 0)); m.face((-W / 2, H, D), (W / 2, H, D), (W / 2, H + 3.1, D / 2), (-W / 2, H + 3.1, D / 2), roof, (0, 1, 1)); [m.add([(s * W / 2, H, 0), (s * W / 2, H + 2.6, 1.7), (s * W / 2, H + 3.1, D / 2), (s * W / 2, H, D)], [(s, 0, 0)] * 4, rgb(tint(BRICK2, .9)), [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]) for s in (-1, 1)]
        if kind != 'gable': [(m.box(x, H + .35, .95, 1.35, 1.6, 1.9, band), m.F(x - .42, x + .42, H + .6, H + 1.7, -.02, GLASS, 0, .4), m.box(x, H + 1.95, .9, 1.7, .22, 2.2, roof)) for x in (X[::2] if n > 2 else X[:1])]
        chimney(m, -W / 2 + .55, H + 2.4, D * .42, 2.0, far, .9); return m
    return f
for _k in range(8): thing(f'rx_h{_k}', reach=900, foot=.4)(town(_k))


@thing('rx_hall', reach=5000, foot=.6)
def cityhall(far):      # the town hall: pale stone and brick, a colonnade, a belfry with a clock and a gilt crown
    m = K(985); W, D, H = 46.0, 17.0, 15.0; shell(m, W, D, H, '#d9cdb4', far); m.F(-W / 2, W / 2, .02, 1.4, -.03, '#8f8676'); X = np.linspace(-W / 2 + 2.5, W / 2 - 2.5, 13)
    for i, x in enumerate(X):
        if abs(x) < 3: continue
        m.F(x - .8, x + .8, 1.9, 5.0, -.05, tint(LIT, .85), .6); m.box(x, 5.0, -.1, 2.1, .3, .25, STONE); m.poly([(x - .85, 6.8), (x + .85, 6.8)] + [(x + .85 * math.cos(t), 10.6 + .85 * math.sin(t)) for t in np.linspace(0, math.pi, 4 if far else 8)], -.05, tint(LIT, .8) if i % 3 else GLASS, .5 if i % 3 else 0); m.F(x - .7, x + .7, 12.2, 13.7, -.05, GLASS, 0, .4)
        if not far: [m.F(x + e - .04, x + e + .04, 6.8, 11.2, -.08, WHITE) for e in (-.3, .3)]
        m.lathe(x + 1.75, 6.0, -.5, [(.42, 0), (.34, .3), (.30, 5.2), (.46, 5.6)], 5 if far else 9, '#e6dcc6')
    for y, h, d in ((5.7, .35, 1.4), (11.7, .5, 1.6), (H - .5, .7, 1.3)): m.box(0, y, -.35, W + .5, h, d, STONE)
    m.face((-W / 2 - .3, H, -.3), (W / 2 + .3, H, -.3), (W / 2 - 3, H + 5.5, 5), (-W / 2 + 3, H + 5.5, 5), SLATE, (0, 1, -1)); m.face((-W / 2 - .3, H, D), (W / 2 + .3, H, D), (W / 2 - 3, H + 5.5, D - 5), (-W / 2 + 3, H + 5.5, D - 5), SLATE, (0, 1, 1)); [m.face((s * (W / 2 + .3), H, -.3), (s * (W / 2 + .3), H, D), (s * (W / 2 - 3), H + 5.5, D - 5), (s * (W / 2 - 3), H + 5.5, 5), SLATE, (s, 1, 0)) for s in (-1, 1)]; m.box(0, H + 5.4, D / 2, W - 6, .3, D - 10, '#5d6066')
    for s in (-1, 1): m.box(s * (W / 2 - 3.2), 0, .6, 7.4, H + 1.6, 3.0, '#d9cdb4'); m.lathe(s * (W / 2 - 3.2), H + 1.6, 1.0, [(5.2, 0), (4.2, 3.4), (1.0, 6.4), (.1, 8.6)], 4, SLATE); m.F(s * (W / 2 - 3.2) - 1.2, s * (W / 2 - 3.2) + 1.2, 6.8, 11.0, -.95, tint(LIT, .85), .6); m.F(s * (W / 2 - 3.2) - 1.0, s * (W / 2 - 3.2) + 1.0, 1.8, 5.0, -.95, tint(LIT, .85), .6)
    T = 7.0; m.box(0, 0, 2.2, T + 1.6, H + 4, T, '#d9cdb4'); m.box(0, H + 4, 2.2, T, 13, T - .8, '#d2c5aa'); m.F(-1.7, 1.7, .2, 4.8, -1.36, '#3a2a20'); m.box(0, 4.9, -1.5, 5, .5, .8, STONE); y = H + 9.5
    for ax in ((0, -1), (0, 1), (-1, 0), (1, 0)): c = np.array((ax[0] * (T / 2 + .02), y, 2.2 + ax[1] * (T / 2 - .38))); m.lathe(*c, [(2.1, 0), (2.1, .12), (.01, .12)], 12 if far else 24, '#f7f2e4', .45, axis=(ax[0], 0, ax[1])); m.rod(c + (ax[0] * .2, 0, ax[1] * .2), c + (ax[0] * .2, 1.6, ax[1] * .2), .08, .06, 4, '#1c1c1e')
    [m.F(e - .55, e + .55, H + 12.6, H + 16.2, -.93, '#2a2826') for e in (-1.8, 0, 1.8)]; m.box(0, H + 17, 2.2, T + 1.0, .6, T + .2, STONE); m.lathe(0, H + 17.6, 2.2, [(4.4, 0), (3.6, 2.6), (2.0, 4.0), (1.9, 7.0), (2.4, 7.2), (1.2, 9.6), (.10, 13.5), (.05, 17.0)], 8, SLATE); m.ball(0, H + 31.4, 2.2, .5, '#d9a93c', 8, .1, .6); return m
SIZE['rx_hall'] = (47, 17)


def mill(k):
    W, D, lv = [(46.0, 17.0, 4), (36.0, 16.0, 5)][k]; H = 1.2 + 4.0 * lv; SIZE[f'rx_mill{k}'] = (W, D)
    def f(far):      # a spinning mill like a castle: brick, storeys of wide windows, a stair tower with battlements, the works' name across the top
        m = K(990 + k); brick = [BRICK, '#94523c'][k]; shell(m, W, D, H, brick, far); n = round(W / 3.8); X = np.linspace(-W / 2, W / 2, n + 1); band = STONE; m.F(-W / 2, W / 2, .02, 1.0, -.03, '#4e4644')
        for x in X: m.box(min(W / 2 - .35, max(-W / 2 + .35, x)), 0, -.1, .7, H + .4, .4, tint(brick, .9))
        for j in range(lv):
            y = 1.5 + 4.0 * j; m.F(-W / 2, W / 2, y - .5, y - .22, -.05, band)
            for x in (X[1:] + X[:-1]) / 2:
                lit = m.R.random() < .34; w = 2.4; m.F(x - w / 2, x + w / 2, y, y + 2.7, -.04, tint(LIT, .8 + .2 * m.R.random()) if lit else '#38454c', .6 if lit else 0, 0 if lit else .45); m.box(x, y + 2.7, -.06, w + .4, .28, .16, band)
                if not far: [m.F(x + e - .03, x + e + .03, y, y + 2.7, -.065, '#d8d4c8') for e in (-.8, 0, .8)]; [m.F(x - w / 2, x + w / 2, y + q, y + q + .05, -.065, '#d8d4c8') for q in (.9, 1.8)]
        for s in (-1, 1):
            for j in range(lv):
                for z in np.arange(3.2, D - 2, 4.2): y = 1.5 + 4 * j; m.face((s * (W / 2 + .04), y, z - 1.1), (s * (W / 2 + .04), y, z + 1.1), (s * (W / 2 + .04), y + 2.7, z + 1.1), (s * (W / 2 + .04), y + 2.7, z - 1.1), '#38454c', (s, 0, 0), 0, .4)
        m.box(0, H, -.05, W + .3, .5, .7, band); m.box(0, H + .5, .2, W, .9, .4, brick); [m.box(-W / 2 + .8 + i * 1.6, H + 1.4, .2, .8, .7, .4, brick) for i in range(int(W / 1.6))]; m.box(0, H + .2, D / 2, W - .6, .3, D - .8, '#5d5a56'); m.face((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H + 1.2, D), (-W / 2, H + 1.2, D), tint(brick, .84), (0, 0, 1))
        x = [W / 2 - 4.4, -W / 2 + 4.4][k]; T = 7.4; m.box(x, 0, 1.4, T, H + 6.5, T, tint(brick, .96)); m.box(x, H + 6.5, 1.4, T + .7, .5, T + .7, band); [m.box(x + e * 1.75, H + 7.0, 1.4 + z * (T / 2), 1.0, 1.1, .6, brick) for e in (-2, -1, 0, 1, 2) for z in (-1, 1)]; [m.box(x + z * T / 2, H + 7.0, 1.4 + e * 1.75, .6, 1.1, 1.0, brick) for e in (-1, 0, 1) for z in (-1, 1)]
        for j in range(lv + 1): m.F(x - .7, x + .7, 2.2 + 4 * j, 5.0 + 4 * j, -2.34, tint(LIT, .85) if j % 2 else GLASS, .6 if j % 2 else 0, .3); m.box(x, 5.0 + 4 * j, -2.36, 2.0, .28, .2, band)
        m.F(x - .9, x + .9, H + 4.0, H + 6.0, -2.33, '#2a2826'); w = ['FILATURE', 'TISSAGE'][k]; m.box([-4, 4][k], H - .15, -.42, 19 if k == 0 else 16, 1.7, .1, '#e8dcc0'); m.word(w, [-4, 4][k], H + .15, -.50, 1.1, '#5a2a24', bold=.17, gap=.5); return m
    return f
for _k in range(2): thing(f'rx_mill{_k}', reach=4000, foot=.6)(mill(_k))


@thing('rx_shed', reach=2500, foot=.5)
def shed(far):      # weaving sheds: a row of saw teeth, each glazed to the north
    m = K(995); n, u, D, H = 6, 5.6, 20.0, 5.0; W = n * u; shell(m, W, D, H, BRICK2, far); m.F(-W / 2, W / 2, .02, .8, -.02, '#4e4644')
    for i in range(n):
        a, b = -W / 2 + i * u, -W / 2 + (i + 1) * u
        for z, t in ((0, -1), (D, 1)): m.tri((a, H, z), (b, H, z), (a + .5, H + 3.0, z), BRICK2, (0, 0, t))
        m.face((a + .5, H + 3.0, -.2), (a + .5, H + 3.0, D + .2), (b, H, D + .2), (b, H, -.2), '#7a4a38', (1, 1.5, 0)); m.face((a, H, -.1), (a, H, D + .1), (a + .5, H + 3.0, D + .1), (a + .5, H + 3.0, -.1), '#8fa4ac', (-1, .2, 0), .25, .5); m.rod((a + .5, H + 3.0, -.2), (a + .5, H + 3.0, D + .2), .10, .10, 4, WHITE)
        m.win((a + b) / 2, 1.4, 2.2, 2.0, 0, far, .5 if i % 2 else 0); m.lathe((a + b) / 2, H + .6, -.02, [(.55, 0), (.55, .06), (.01, .06)], 10, '#38454c', axis=(0, 0, -1))
    return m
SIZE['rx_shed'] = (33.6, 20)
