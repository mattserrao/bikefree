"""The Strip's tall hotel-casinos, each with a sight one knows at once: Venice's bell tower, a Roman palace, the tower of Paris, New York's skyline, a castle, a pyramid, the great wheel, the tower one looks out from, the hotel on the lake. What they quote is old and belongs to everyone; names, colours, signs and plans are our own, and none follows a real hotel's. [lasvegas second round, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *
from .resorts import doors, pylon, _bar
from .canyon import wall, soffit, shops, giant, curve, wings, steps_, PEARL, SAND, ROSE, NIGHT, PLUM
PI = math.pi
MARBLE, BRICK, VERDI, STONE = '#efe6d6', '#b8583e', '#5fa08c', '#d8c8a8'


def arches(m, x0, x1, y, h, n, z, col, glow, far, edge=None, pointed=False):
    """a row of lit arches in a wall: n of them between x0 and x1, h high from y"""
    w = (x1 - x0) / n; r = w * .36; k = 3 if far else 7
    for i in range(n):
        x = x0 + w * (i + .5); s = y + h - r * (1.35 if pointed else 1); A = [(x + r * math.cos(t), s + (r * 1.35 * math.sin(t) ** (.75 if pointed else 1))) for t in np.linspace(PI, 0, k + 1)]; m.poly([(x - r, y), *A, (x + r, y)], z - .06, col, glow)
        if edge and not far: m.tube([(a, b, z - .16) for a, b in [(x - r, y), *A, (x + r, y)]], edge, .07, STILL)


def cone(m, x, y, z, r, h, seg, col, glow=0): m.lathe(x, y, z, [(r, 0), (r * .52, h * .42), (.05, h)], seg, col, glow)
def tower(m, x, z, r, h, col, roof, far, ring_=None, cap=1.0):
    """a round castle tower with its battlements and its coloured hat"""
    s = 8 if far else 16; m.lathe(x, 0, z, [(r * 1.06, 0), (r, 3), (r, h), (r * 1.22, h + 1.6), (r * 1.22, h + 4)], s, col); cone(m, x, h + 4, z, r * 1.16, r * 3.0 * cap, s, roof, .18)
    for j in range(2 if far else 4): y = h * (.35 + .17 * j); [m.box(x + (r + .02) * math.sin(a), y, z - (r + .02) * math.cos(a), .9, 2.2, .3, '#ffd890', .85) for a in (-.6, 0, .6)]
    if ring_: m.tube([(x + r * 1.26 * math.cos(a), h + 4, z + r * 1.26 * math.sin(a)) for a in np.linspace(0, 2 * PI, 17)], ring_, .2, STILL); m.bulbs([(x, h + 4 + r * 3.0 * cap, z), (x, h + 4 + r * 3.0 * cap + .1, z), (x, h + 7 + r * 3 * cap, z)], '#fff0c8', 1.2, .3, GLIMMER)


@thing('hc_laguna', 92, 46, 4200)
def laguna(far):
    """Venice: a rose palace on two rows of arches, a canal with a little bridge before it, the brick bell tower with its green spire"""
    m = M(401); W, H = 92, 25; P_ = '#e2a898'
    m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), tint(P_, 1.1), P_, 0, 1.0); [m.quad(*((((s * W / 2, 0, 20), (s * W / 2, 0, 0), (s * W / 2, H, 0), (s * W / 2, H, 20)))[::1 if s > 0 else -1]), tint(P_, .85)) for s in (-1, 1)]; m.quad((W / 2, H, 0), (-W / 2, H, 0), (-W / 2, H, 20), (W / 2, H, 20), '#7a6058')
    arches(m, -W / 2 + 1, W / 2 - 1, .3, 6.2, 18, 0, '#ffd08c', .75, far, AMBER, True); m.box(0, 7.2, -.3, W, .5, 1.0, MARBLE, .05); arches(m, -W / 2 + 1, W / 2 - 1, 8.0, 5.0, 24, 0, '#ffc478', .65, far, None, True); m.box(0, 13.6, -.2, W, .45, .8, MARBLE, .05)
    for x in np.linspace(-40, 40, 7): m.F(x - 1.8, x + 1.8, 16, 21.5, -.08, '#ffd49a', .7); m.box(x, 15.6, -.3, 4.6, .4, .7, MARBLE); m.box(x, 21.8, -.2, 4.6, .5, .5, MARBLE)
    if not far: [m.box(x, H, 0, 1.3, 1.9, .5, MARBLE) for x in np.arange(-45, 45.1, 2.5)]
    m.tube([(-W / 2, H + .1, -.4), (W / 2, H + .1, -.4)], GOLD, .14, STILL); m.bulbs([(-W / 2, 13.5, -.7), (W / 2, 13.5, -.7)], '#ffe2a8', 1.1, .15, RUN)
    m.quad((W / 2, .32, -6.4), (-W / 2, .32, -6.4), (-W / 2, .32, -1.6), (W / 2, .32, -1.6), '#2c8a94', .32, .95); [m.box(0, 0, z, W, .6, .5, MARBLE) for z in (-6.6, -1.4)]
    for i, (a, b) in enumerate(zip(np.linspace(-5, 5, 9), np.linspace(-5, 5, 9)[1:])): h = lambda x: .6 + 2.2 * math.cos(x / 5 * PI / 2); m.quad((b, h(b), -7), (a, h(a), -7), (a, h(a), -1), (b, h(b), -1), MARBLE, .05, both=True); m.quad((b, h(b) - .6, -7), (a, h(a) - .6, -7), (a, h(a) + .9, -7), (b, h(b) + .9, -7), MARBLE, .08, both=True)
    for x in (-28, 24):      # two gondolas
        Q = [(x + 4.2 * q, .55 + 1.1 * abs(q) ** 4, -4 + .0) for q in np.linspace(-1, 1, 7)]
        for a, b in zip(Q, Q[1:]): m.quad((b[0], b[1], -4.7), (a[0], a[1], -4.7), (a[0], a[1], -3.3), (b[0], b[1], -3.3), '#201c28', .05, both=True); m.quad((b[0], b[1] - .4, -4.6), (a[0], a[1] - .4, -4.6), (a[0], a[1], -4.7), (b[0], b[1], -4.7), '#c03848', .2, both=True)
    m.word('LAGUNA', 0, 16.4, -.9, 5.0, '#fff0dc', 'poster', HOT, STILL, pw=.95, wide=30)
    tx, tz = 27, 30; w = 6.4; h = 74      # the bell tower
    for s in (-1, 1): m.grad((tx + w, 0, tz - s * w), (tx - w, 0, tz - s * w), (tx - w, h, tz - s * w), (tx + w, h, tz - s * w), tint(BRICK, 1.15), BRICK, 0, 1.0) if s > 0 else m.quad((tx - w, 0, tz + w), (tx + w, 0, tz + w), (tx + w, h, tz + w), (tx - w, h, tz + w), tint(BRICK, .8)); q = ((tx + s * w, 0, tz + w), (tx + s * w, 0, tz - w), (tx + s * w, h, tz - w), (tx + s * w, h, tz + w)); m.grad(*(q if s > 0 else (q[1], q[0], q[3], q[2])), tint(BRICK, 1.0), tint(BRICK, .85), 0, .8)
    for k in range(1, 5): x = tx - w + 2 * w * k / 5; m.box(x, 4, tz - w - .1, .7, h - 6, .3, tint(BRICK, 1.18), .05)
    m.box(tx, h, tz, 2 * w + 1.6, 1.4, 2 * w + 1.6, MARBLE, .1); m.box(tx, h + 1.4, tz, 2 * w, 11, 2 * w, MARBLE, .06); arches(m, tx - w + .4, tx + w - .4, h + 2.4, 8.6, 4, tz - w, '#ffc060', .9, far); [m.box(tx + s * (w + .08), h + 3 + 0, tz + q, .2, 7.4, 1.8, '#ffc060', .85) for s in (-1, 1) for q in (-4, -1.3, 1.3, 4)]
    m.box(tx, h + 12.4, tz, 2 * w + 1.4, 1.2, 2 * w + 1.4, MARBLE, .1); m.box(tx, h + 13.6, tz, 2 * w - 1, 6, 2 * w - 1, tint(BRICK, 1.1), .08); y = h + 19.6; a = w - .2
    for p, q in (((a, -a), (-a, -a)), ((-a, -a), (-a, a)), ((-a, a), (a, a)), ((a, a), (a, -a))): m.add([(tx + p[0], y, tz + p[1]), (tx + q[0], y, tz + q[1]), (tx, y + 19, tz)], [tuple(np.array((-(p[0] + q[0]) * -1, 6.0, (p[1] + q[1]))) / np.linalg.norm((p[0] + q[0], 6.0, p[1] + q[1])))] * 3, rgb(VERDI), [0, 1, 2, 0, 2, 1], .30)
    m.lathe(tx, y + 18.6, tz, [(.5, 0), (.9, 1), (.2, 2), (.12, 5)], 8, GOLD, .9)
    for yy in (h, h + 12.6): m.tube([(tx - w - .9, yy + .6, tz + w), (tx - w - .9, yy + .6, tz - w - .9), (tx + w + .9, yy + .6, tz - w - .9), (tx + w + .9, yy + .6, tz + w)], GOLD, .22, STILL)
    [m.tube([(tx + s * a, y, tz - a), (tx, y + 19, tz)], LIME, .2, WAVE, 0, .03) for s in (-1, 1)]; return m


def columns(m, X, z, y, h, r, far, col=MARBLE):
    for x in X: m.lathe(x, y, z, [(r * 1.4, 0), (r * 1.3, .5), (r, .9), (r * .86, h - 1.2), (r * 1.35, h - .5), (r * 1.4, h)], 7 if far else 14, col, .34)
def pediment(m, x, y, z, w, h, col, glow=.34): m.poly([(x - w / 2, y), (x, y + h), (x + w / 2, y)], z, col, glow); [_bar(m, (x + s * w / 2, y, z - .5), (x, y + h, z - .5), .9, tint(col, 1.1), .16) for s in (-1, 1)]; m.box(x, y - 1.2, z - .3, w + 1.5, 1.3, 1.6, tint(col, 1.08), .10)


@thing('hc_aurelia', 150, 66, 4200)
def aurelia(far):
    """Rome: a marble temple front with a dome behind it, colonnades on both sides, fountains, and three white towers with temples on their heads"""
    m = M(402); [m.box(0, .5 * i, -7 + 1.0 * i, 62 - 2 * i, .5, 2.0, tint(MARBLE, .96)) for i in range(4)]; m.box(0, 2, 6, 56, 16, 14, MARBLE); m.F(-26, 26, 2.2, 15.5, -1.06, '#ffb870', .62); columns(m, np.linspace(-25, 25, 8), -3.6, 2, 14.5, 1.35, far); pediment(m, 0, 17.8, -4.6, 57, 10.5, MARBLE); m.box(0, 17, -1.6, 56, 1, 6, MARBLE, .1); m.lathe(0, 21.2, -5.2, [(.01, -.5), (3.0, 0), (.01, .5)], 8 if far else 16, GOLD, .8, axis=(0, 0, 1)) if False else m.poly([(a, b) for a, b, _ in ring(0, 21.8, 2.7, 16, 0)], -5.1, GOLD, .85)
    m.lathe(0, 18, 13, [(15, 0), (15, 7), (14.4, 7.4), (13.4, 12), (10.2, 17), (5.4, 20.6), (1.6, 22), (1.6, 25), (.1, 28)], 12 if far else 28, '#f4ead4', .14); m.tube([(15.2 * math.cos(a), 25, 13 + 15.2 * math.sin(a)) for a in np.linspace(0, 2 * PI, 29)], GOLD, .24, STILL)
    for k in range(0 if far else 12): a = PI + PI * (k + .5) / 12; m.tube([(r * math.cos(a), y, 13 + r * math.sin(a)) for r, y in ((14.5, 25.6), (13.6, 30), (10.4, 35), (5.6, 38.7), (1.7, 40))], '#ffe0a0', .10, WAVE, k / 12, .01, .7)
    for s in (-1, 1):
        x0, x1 = sorted((s * 30, s * 75)); m.box((x0 + x1) / 2, 0, 8, 45, 13, 14, MARBLE); shops(m, x0 + .5, x1 - .5, 0, 4.8, .9, far, ['#ffd49a', '#ffe0b8', '#ffc0a0']); m.F(x0 + .6, x1 - .6, 5.6, 11.6, .86, '#ffcf98', .45); columns(m, np.linspace(x0 + 1.6, x1 - 1.6, 9), -.4, 0, 11.6, .8, far); m.box((x0 + x1) / 2, 11.6, -.2, 46, 1.6, 3.0, MARBLE, .1); m.tube([(x0, 13.2, -1.8), (x1, 13.2, -1.8)], AMBER, .14, STILL)
        for x in np.linspace(x0 + 5, x1 - 5, 4): m.lathe(x, 13.2, -.2, [(.7, 0), (.5, .6), (.62, 1.4), (.34, 2.6), (.5, 3.0), (.42, 3.8), (.01, 4.3)], 6 if far else 10, '#fff6e6', .30)
        m.lathe(s * 19, 0, -11.2, [(5.4, 0), (5.4, .8), (4.9, .8)], 8 if far else 18, MARBLE, .06); [m.tube([(s * 19 + 4.2 * q * math.cos(a), .8 + 6.4 * q * (1.5 - q) * 1.3, -11.2 + 3.4 * q * math.sin(a)) for q in np.linspace(0, 1, 6)], '#d8f4ff', .13, RUN, a * .16, -.08, .85) for a in np.linspace(0, 5.5, 8)]
    for x, z, w, h, n in ((-50, 34, 44, 96, 'l'), (50, 34, 44, 96, 'r'), (0, 46, 50, 122, 'c')):
        wall(m, (x - w / 2, z), (x + w / 2, z), h, '#f0e8dc', '#4a5a74', far); wall(m, (x - w / 2, z + 18), (x - w / 2, z), h, '#e0d6c8', '#4a5a74', far); wall(m, (x + w / 2, z), (x + w / 2, z + 18), h, '#e0d6c8', '#4a5a74', far); m.quad((x + w / 2, 0, z + 18), (x - w / 2, 0, z + 18), (x - w / 2, h, z + 18), (x + w / 2, h, z + 18), '#c0b8ac', both=True)
        for e in np.linspace(-w / 2 + 1.2, w / 2 - 1.2, 6): m.box(x + e, 0, z - .5, 1.5, h, .9, '#fbf4e8', .10)
        m.box(x, h, z + 9, w + 3, 2.6, 21, MARBLE, .12); columns(m, np.linspace(x - w / 2 + 2, x + w / 2 - 2, 6), z + .4, h + 2.6, 7.4, .9, True); m.F(x - w / 2 + 2, x + w / 2 - 2, h + 2.8, h + 9.6, z + 3, '#ffd090', .8); pediment(m, x, h + 11.4, z - .6, w + 1, 7.5, MARBLE, .2); m.tube([(x - w / 2 - 1.5, h + 1.3, z - 1.7), (x + w / 2 + 1.5, h + 1.3, z - 1.7)], GOLD, .3, STILL); m.tube([(x - w / 2 - .5, h + 11.6, z - 1.7), (x, h + 19.4, z - 1.7), (x + w / 2 + .5, h + 11.6, z - 1.7)], GOLD, .3, WAVE, 0, .01)
    m.flood(.5, 44); m.word('AURELIA', 0, 103, 44.6, 8.6, '#fff4dc', 'poster', GOLD, STILL, pw=1, wide=44); m.word('HOTEL  CASINO', 0, 14.6 - .2, -5.4, 1.5, '#7a4a20', 'poster', None, STILL, pw=.7, wide=26); return m


@thing('hc_lumiere', 104, 62, 4200)
def lumiere(far):
    """Paris: the iron tower at half its size, its feet on the roofs of a boulevard; mansard fronts and a triumphal arch below; on the last lap it glitters"""
    m = M(403); H = 152; C, Z = (0, 24); IRON = '#c08a50'; N = 9 if far else 17
    hw = lambda t: 19.5 * math.exp(-3.05 * t) + 1.1 * (1 - t); ys = [H * .90 * (1 - (1 - i / N) ** 1.35) for i in range(N + 1)]; leg = lambda t: max(.0, 5.4 * (1 - t / .34)) if t < .34 else 0
    for i in range(N):
        y0, y1 = ys[i], ys[i + 1]; a, b = hw(y0 / H), hw(y1 / H); la, lb = (2 * a * .34 if y0 < H * .30 else a), (2 * b * .34 if y1 < H * .30 else b); g = .34 + .22 * (i / N); T = .95 - .55 * i / N
        for sx in (-1, 1):
            for sz in (-1, 1):
                p, q = (C + sx * a, y0, Z + sz * a), (C + sx * b, y1, Z + sz * b); _bar(m, p, q, T * 1.5, IRON, g)
                px, qx = (C + sx * (a - la), y0, Z + sz * a), (C + sx * (b - lb), y1, Z + sz * b); pz, qz = (C + sx * a, y0, Z + sz * (a - la)), (C + sx * b, y1, Z + sz * (b - lb))
                if y0 < H * .30: _bar(m, px, qx, T, IRON, g); _bar(m, pz, qz, T, IRON, g)
                for u, v in ((p, qx), (px, q), (p, qz), (pz, q)): _bar(m, u, v, T * .62, tint(IRON, 1.12), g) if sz < 0 or not far or u is p else None
                _bar(m, q, qx, T * .6, IRON, g); _bar(m, q, qz, T * .6, IRON, g)
    for t, e, h in ((.185, 3.4, 3.2), (.375, 2.0, 2.6), (.86, 1.6, 2.4)): y = H * t; w = hw(t) + e; m.box(C, y, Z, 2 * w, h, 2 * w, '#d8a060', .45); m.F(C - w + .4, C + w - .4, y + .5, y + h - .5, Z - w - .06, '#ffe0a0', .95); m.tube([(C - w, y + h, Z + w), (C - w, y + h, Z - w), (C + w, y + h, Z - w), (C + w, y + h, Z + w)], GOLD, .18, STILL)
    R_ = hw(.02) * .62; [m.tube([(C + R_ * math.cos(a), 4 + (H * .165 - 5) * math.sin(a), Z + sz * hw(.08)) for a in np.linspace(PI, 0, 15)], AMBER, .5, STILL) for sz in (-1, 1)]
    m.lathe(C, H * .875, Z, [(2.3, 0), (2.5, 3), (1.4, 5.5), (.5, 8), (.16, 19)], 10, '#e0b070', .5); m.bulbs([(C, H, Z), (C, H + .5, Z)], '#fff8e0', .5, 1.5, BREATHE)
    for sx in (-1, 1): m.tube([(C + sx * hw(y / H), y, Z - hw(y / H) - .3) for y in ys], '#ffcf80', .20, WAVE, 0, .006, .9)
    # the boulevard at its feet
    for s in (-1, 1):
        x0, x1 = sorted((s * 14, s * 52)); m.grad((x1, 0, 0), (x0, 0, 0), (x0, 17, 0), (x1, 17, 0), tint(STONE, 1.12), STONE, 0, 1.0); m.quad((x1, 17, 0), (x0, 17, 0), (x0, 23, 2.6), (x1, 23, 2.6), '#5c6c84', .06, .3); m.quad((x1, 23, 2.6), (x0, 23, 2.6), (x0, 23, 14), (x1, 23, 14), '#48505e'); xe = s * 52; q = ((xe, 0, 14), (xe, 0, 0), (xe, 17, 0), (xe, 17, 14)); m.quad(*(q if s > 0 else q[::-1]), tint(STONE, .85)); shops(m, x0 + .4, x1 - .4, 0, 4.6, 0, far, ['#ffc890', '#ffb0a8', '#ffe0b0', '#b8e0d8'])
        n = 9; [(m.F(x - .8, x + .8, y, y + 2.9, -.05, '#ffd898', .75 if (i + j) % 3 else .25), None if far else m.box(x, y - .3, -.3, 2.4, .8, .1, '#38343c')) for i, x in enumerate(np.linspace(x0 + 2.4, x1 - 2.4, n)) for j, y in enumerate((5.9, 9.8, 13.6))]
        for x in np.linspace(x0 + 4, x1 - 4, 5): m.box(x, 18, .6, 1.8, 3, 1.6, STONE); m.F(x - .6, x + .6, 18.4, 20.4, -.24, '#ffd898', .8)
        for k in range(10): a = x0 + 3.8 * k; c = ('#c84858', '#f4ead8')[k % 2]; m.quad((a + 3.8, 4.4, -2.4), (a, 4.4, -2.4), (a, 5.4, 0), (a + 3.8, 5.4, 0), c, .32, both=True)
        m.tube([(x0, 17.1, -.2), (x1, 17.1, -.2)], AMBER, .13, STILL); m.bulbs([(x0, 5.5, -.5), (x1, 5.5, -.5)], '#ffe2a8', .8, .12, RUN)
    m.box(-9.6, 0, -1.2, 7.2, 20, 6, STONE); m.box(9.6, 0, -1.2, 7.2, 20, 6, STONE); m.box(0, 14.4, -1.2, 12.2, 5.6, 6, STONE); m.box(0, 20, -1.2, 27.6, 1.3, 7, tint(STONE, 1.1)); m.box(0, 21.3, -1.2, 25, 3.6, 5.6, STONE); m.poly([(x, y) for x, y, _ in arc(0, 9.0, 6.0, PI, 0, 8 if far else 16, 0)] + [(6, 0), (-6, 0)], 1.6, '#ffc478', .75); m.tube([(-6, 0, -4.4), (-6, 9, -4.4)] + arc(0, 9, 6.0, PI, 0, 16, -4.4) + [(6, 9, -4.4), (6, 0, -4.4)], GOLD, .16, STILL); [(m.box(x, 3.2, -4.4, 4.6, 7.6, .4, tint(STONE, 1.18), .26), m.box(x, 11.6, -4.35, 5.2, 2.2, .3, tint(STONE, .86), .18), m.box(x, 0, -4.5, 7.0, 1.6, .6, tint(STONE, 1.1), .2)) for x in (-9.7, 9.7)]; [m.F(x - .55, x + .55, 21.9, 24.2, -4.08, '#ffd898', .8) for x in (-11, -9.4, 9.4, 11)]; m.bulbs([(-13.6, 20.7, -4.8), (13.6, 20.7, -4.8)], '#ffe2a8', .8, .13, RUN); m.word('LUMIÈRE', 0, 15.2, -4.5, 3.4, '#fff0d0', 'swing', AMBER, STILL, pw=.95, wide=18); m.word('HOTEL  CASINO', 0, 21.9, -4.2, 1.6, '#fff0d0', 'poster', None, STILL, pw=.8, wide=20)
    wall(m, (-52, 48), (52, 48), 78, '#c8b8a0', '#3c4458', far, lit=.4); wall(m, (-52, 62), (-52, 48), 78, '#b0a08c', '#3c4458', far); wall(m, (52, 48), (52, 62), 78, '#b0a08c', '#3c4458', far); m.quad((52, 78, 48), (-52, 78, 48), (-52, 88, 53), (52, 88, 53), '#4c5c74', .1); m.tube([(-52, 78.4, 47.6), (52, 78.4, 47.6)], GOLD, .26, STILL)
    m.stage = 2; [m.bulbs([(C + sx * hw(y / H) * q, y, Z - hw(y / H) - .5) for y in ys], '#ffffff', 2.3, .34, GLIMMER, q + sx * .3, .31) for sx in (-1, 1) for q in (1, .45)]; return m


@thing('hc_boroughs', 140, 60, 4200)
def boroughs(far):
    """New York: five towers of the twenties shoulder to shoulder over brownstone fronts, the lady with the torch in her harbour, an elevated railway before them"""
    m = M(404)
    def block_(x, z, w, d, h, col, y0=0, lit=.5, glass='#2c3444', floor=3.6): wall(m, (x - w / 2, z), (x + w / 2, z), h, col, glass, far, y0, floor, lit); wall(m, (x - w / 2, z + d), (x - w / 2, z), h, tint(col, .88), glass, far, y0, floor, lit); wall(m, (x + w / 2, z), (x + w / 2, z + d), h, tint(col, .88), glass, far, y0, floor, lit); m.quad((x + w / 2, h, z), (x - w / 2, h, z), (x - w / 2, h, z + d), (x + w / 2, h, z + d), '#4c4a50'); m.quad((x - w / 2, y0, z + d), (x + w / 2, y0, z + d), (x + w / 2, h, z + d), (x - w / 2, h, z + d), tint(col, .7))
    # the tallest: set back three times, a mast on its head
    for w, h, y, z in ((36, 62, 0, 22), (28, 98, 56, 25), (19, 122, 92, 28), (11, 132, 118, 31)): block_(-6, z, w, 44 - z + 12, h, '#c4b49c', y); m.tube([(-6 - w / 2, h + .3, z - .2), (-6 + w / 2, h + .3, z - .2)], ('#ff5a5a', '#ffffff', '#5a90ff', '#ffffff')[int(w) % 4], .3, STILL)
    m.lathe(-6, 132, 40, [(3.4, 0), (3.0, 5), (1.2, 8), (.5, 12), (.12, 26)], 10, '#e8e0f0', .5); m.bulbs([(-6, 158, 40), (-6, 158.4, 40)], '#ff5040', .4, .9, BREATHE)
    # the one with the crown of silver arches
    block_(34, 24, 25, 24, 96, '#b8b4b8'); 
    for k in range(6): r, y = 11.5 - 1.8 * k, 96 + 5.2 * k; P = [(34 + r * math.cos(a), y + r * 1.25 * math.sin(a)) for a in np.linspace(PI, 0, 6 if far else 12)]; m.poly(P, 24 - .1 + 1.6 * k, '#d8dce4', .22, .7); m.tube([(a, b, 23.6 + 1.6 * k) for a, b in P], '#fff4e0', .2, FILL, k / 7, .002); [m.poly([(34 + r * .82 * math.cos(a - .13), y + r * 1.02 * math.sin(a - .13)), (34 + r * .82 * math.cos(a + .13), y + r * 1.02 * math.sin(a + .13)), (34 + r * .5 * math.cos(a), y + r * .62 * math.sin(a))], 23.8 + 1.6 * k, '#ffe6a8', .95) for a in np.linspace(.35, PI - .35, 5 if k < 3 else 3)]; m.box(34, y - .2, 34 + 1.4 * k, 2 * r, .3 + r * .9, 18 - 2.6 * k, '#b8bcc8', .1)
    m.lathe(34, 126, 34, [(2.0, 0), (1.0, 6), (.12, 22)], 8, '#e8ecf4', .4)
    block_(-40, 24, 26, 22, 84, '#a86850'); block_(-40, 27, 16, 16, 100, '#a86850', 82); cone(m, -40, 100, 35, 10.5, 20, 4, VERDI, .28); block_(61, 26, 20, 20, 70, '#8c98a8', lit=.6); m.tube([(51, 70.4, 25.6), (71, 70.4, 25.6)], AQUA, .24, STILL); block_(-62, 28, 16, 18, 58, '#c89c74', lit=.6); block_(14, 30, 13, 20, 78, '#7c6458', lit=.6)
    # brownstones and shops
    for i, x in enumerate(np.arange(-65, 66, 13)): c = ('#8c4a3c', '#a8704c', '#74505c', '#b08c68', '#7c3c38')[i % 5]; h = (15, 18, 13.5, 17)[i % 4]; m.grad((x + 6.5, 0, 0), (x - 6.5, 0, 0), (x - 6.5, h, 0), (x + 6.5, h, 0), tint(c, 1.2), c, 0, 1.0); [m.quad(*(((x + s * 6.5, 0, 14), (x + s * 6.5, 0, 0), (x + s * 6.5, h, 0), (x + s * 6.5, h, 14))[::1 if s > 0 else -1]), tint(c, .8)) for s in (-1, 1)]; m.quad((x + 6.5, h, 0), (x - 6.5, h, 0), (x - 6.5, h, 14), (x + 6.5, h, 14), '#40383c'); m.box(x, h - .5, -.3, 13.3, .9, 1.1, tint(c, 1.3)); shops(m, x - 6.1, x + 6.1, 0, 4.2, 0, far, [('#ffd090', '#ffb0a0', '#a8e0e0')[i % 3]]); [m.F(a - .75, a + .75, y, y + 2.3, -.05, '#ffd898', .8 if (j + k + i) % 3 else .2) for j, a in enumerate(np.linspace(x - 4.5, x + 4.5, 4)) for k, y in enumerate(np.arange(5.6, h - 3, 3.6))]
    # the lady in the harbour
    lx, lz, G = -52, -4.2, '#6fb8a0'; m.lathe(lx, 0, lz, [(7.2, 0), (7.2, .7), (6.8, .7)], 20, STONE, .05); m.box(lx, 0, lz, 6.4, 5, 6.4, STONE, .08); m.box(lx, 5, lz, 4.8, 7, 4.8, STONE, .10); m.box(lx, 12, lz, 5.6, .7, 5.6, STONE, .14); s = 8 if far else 16
    m.lathe(lx, 12.7, lz, [(2.2, 0), (1.95, 4), (1.7, 8), (1.75, 10.2), (1.3, 12), (.62, 12.8), (.6, 13.4)], s, G, .24)
    if not far: [m.tube([(lx + r * math.cos(a), 12.8 + y, lz + r * math.sin(a)) for r, y in ((2.24, 0), (1.98, 4), (1.74, 8))], '#a8e8cc', .07, STILL, 0, 0, .35) for a in np.linspace(PI + .3, 2 * PI - .3, 7)]
    m.ball(lx, 27.1, lz, .95, G, 10); [_bar(m, (lx + .8 * math.sin(a), 27.7 + .3 * math.cos(a), lz - .2), (lx + 2.4 * math.sin(a), 27.8 + 2.0 * math.cos(a), lz - .4), .22, G, .5) for a in np.linspace(-1.25, 1.25, 7)]
    _bar(m, (lx - 1.3, 24, lz), (lx - 2.6, 28.4, lz - .3), .95, G, .24); _bar(m, (lx - 2.6, 28.4, lz - .3), (lx - 2.5, 32.2, lz - .4), .75, G, .24); m.lathe(lx - 2.5, 32, lz - .4, [(.3, 0), (.75, .9), (.6, 1.1)], 8, G, .4); m.lathe(lx - 2.5, 33, lz - .4, [(.5, 0), (.75, .8), (.05, 2.6)], 8, '#ffc850', 1); m.bulbs([(lx - 2.5, 34, lz - .6), (lx - 2.5, 34.2, lz - .6)], '#ffe0a0', .2, .9, BREATHE); m.box(lx + 1.75, 20.6, lz - 1.1, 1.5, 2.7, .5, G, .3)
    # the elevated railway, a train with all its windows lit, and the water tanks on the roofs
    for z in (-3.6, -1.0): _bar(m, (69, 9.6, z), (-38, 9.6, z), .5, '#3c5a54', .1)
    m.box(15.5, 9.8, -2.3, 107, .3, 3.4, '#4a4440'); m.tube([(69, 9.4, -4.0), (-38, 9.4, -4.0)], AMBER, .12, RUN, 0, .02)
    for x in np.linspace(66, -35, 9): [_bar(m, (x, 0, z), (x, 9.5, z), .5, '#3c5a54', .08) for z in (-3.6, -1.0)]
    for k in range(4): x = 48 - 15.2 * k; m.box(x, 10.3, -2.3, 14.6, 3.1, 2.7, '#b0442c' if k % 2 else '#c8a060', .1); m.F(x - 6.6, x + 6.6, 11.5, 12.8, -3.68, '#ffe2a4', .95); m.box(x, 13.4, -2.3, 14.2, .3, 2.4, '#5a5450')
    for x, y, z in ((-62, 58, 34), (14, 78, 38), (61, 70, 34), (26, 18, 6), (-13, 15, 6), (52, 17, 6)): [_bar(m, (x + a, y, z + b), (x + a * .8, y + 3.4, z + b * .8), .24, '#4a4448') for a in (-1.4, 1.4) for b in (-1.4, 1.4)]; m.lathe(x, y + 3.4, z, [(2.1, 0), (2.1, 4.2), (2.3, 4.3), (.05, 6.2)], 7 if far else 12, '#8a6244', .12)
    m.word('UPTOWN', 0, 21.0, -.9, 4.0, '#ffe8d8', 'black', RED, STILL, pw=.95, wide=44); m.box(0, 20.4, -.2, 30, 5.4, .8, '#1c1424'); m.bulbs([(-15.4, 20.6, -.8), (15.4, 20.6, -.8), (15.4, 25.7, -.8), (-15.4, 25.7, -.8)], '#ffe6b4', .8, .15, RUN, close=True); m.word('CASINO', 0, 14.2, -1.0, 2.6, '#ffe0a0', 'black', GOLD, RUN, pw=.9, wide=14); return m


@thing('hc_lionheart', 114, 60, 4200)
def lionheart(far):
    """a castle of rose sandstone: gate towers with hats of green copper, long banners, battlements, a drawbridge, and two hotel keeps behind them"""
    m = M(405); C = '#c89a80'; R_, B_, G_ = '#3f8a78', '#2f7468', '#58a088'
    m.grad((57, 0, 2), (-57, 0, 2), (-57, 18, 2), (57, 18, 2), tint(C, 1.05), C, 0, 1.0); m.quad((57, 18, 2), (-57, 18, 2), (-57, 18, 16), (57, 18, 16), '#8a8680'); [m.quad(*(((s * 57, 0, 16), (s * 57, 0, 2), (s * 57, 18, 2), (s * 57, 18, 16))[::1 if s > 0 else -1]), tint(C, .85)) for s in (-1, 1)]
    if not far: [m.box(x, 18, 2.3, 1.6, 1.9, 1.0, C, .05) for x in np.arange(-56, 56.5, 3.2)]
    for x in np.linspace(-48, 48, 9): abs(x) > 14 and (m.F(x - 1.0, x + 1.0, 8, 13, 1.92, '#ffd48c', .85), m.lathe(x, 13.0, 1.9, [(.01, -.1), (1.0, 0)], 8, '#ffd48c', .85, axis=(0, 0, 1)))
    [shops(m, *sorted((s * 17, s * 34)), 0, 4.6, 1.9, far, ['#ffc890', '#ffb0a0', '#c8d8ff']) for s in (-1, 1)]
    for x, z, r, h, c, e in ((-13, 0, 4.6, 30, R_, AMBER), (13, 0, 4.6, 30, B_, AMBER), (-37, 1, 4.0, 23, B_, AQUA), (37, 1, 4.0, 23, R_, AQUA), (-56, 3, 5.0, 34, G_, GOLD), (56, 3, 5.0, 34, G_, GOLD), (-23, 19, 5.6, 58, R_, AMBER), (22, 19, 5.0, 48, B_, AMBER), (0, 22, 7.0, 74, B_, AQUA)): tower(m, x, z, r, h, C, c, far, e)
    if not far:      # courses of stone, corner stones, arrow slits
        for y in (5.4, 9.2, 14.8, 17.2): m.box(0, y, 1.96, 114, .22, .16, tint(C, .78))
        for k in range(90): x, y = m.R.uniform(-55, 55), m.R.uniform(5.8, 17); m.F(x - .8, x + .8, y, y + .7, 1.93, tint(C, m.R.uniform(.86, 1.16)))
    for i, x in enumerate((-51, -43, -31, -19.5, 19.5, 31, 43, 51)):      # (banners, each lit from above)
        c = ('#8c2438', '#1f4a7c')[i % 2]; m.quad((x + 1.5, 6.2, 1.5), (x - 1.5, 6.2, 1.5), (x - 1.5, 17.0, 1.7), (x + 1.5, 17.0, 1.7), c, .42, both=True); m.poly([(x - 1.5, 6.2), (x + 1.5, 6.2), (x, 4.9)], 1.5, c, .4); m.tube([(x - .75, 11.6, 1.38), (x, 13.4, 1.4), (x + .75, 11.6, 1.38), (x, 9.8, 1.36), (x - .75, 11.6, 1.38)], GOLD, .10, STILL); m.box(x, 17.0, 1.5, 3.6, .22, .3, GOLD)
    for s in (-1, 1):      # (the towers at the two ends stand close to the road: they carry the largest)
        a = s * 56; m.quad((a + 2.0, 8.5, -2.5), (a - 2.0, 8.5, -2.5), (a - 2.0, 29, -2.4), (a + 2.0, 29, -2.4), '#8c2438', .45, both=True); m.tube(ring(a, 21, 1.2, 18, -2.66), GOLD, .13, STILL, close=True); m.tube([(a, 23.4, -2.66), (a, 12, -2.66)], GOLD, .13, STILL); [m.tube([(a - 1.2 * q, 15.5, -2.66), (a, 14.2, -2.66), (a + 1.2 * q, 15.5, -2.66)], AMBER, .10, STILL) for q in (1,)]
    m.box(0, 0, 1.6, 20, 23, 5, C); m.poly([(x, y) for x, y, _ in arc(0, 8.6, 5.4, PI, 0, 14, 0)] + [(5.4, 0), (-5.4, 0)], -1.0, '#ffbc70', .8); m.tube([(-5.6, 0, -1.2)] + arc(0, 8.6, 5.6, PI, 0, 14, -1.2) + [(5.6, 0, -1.2)], GOLD, .16, STILL); [m.box(x, 6.4, -1.2, .2, 7.2 - abs(x) * .55, .2, '#5a3c28') for x in np.linspace(-4, 4, 7)]; [m.box(0, y, -1.25, 10.4, .2, .2, '#5a3c28') for y in (7.0, 8.8, 10.6)]      # (a portcullis, drawn halfway up)
    m.quad((56, .3, -7.4), (-56, .3, -7.4), (-56, .3, -.8), (56, .3, -.8), '#2c7a9c', .30, .95); m.box(0, .3, -4.4, 9.6, .5, 8, '#8a5c3c', .05); [_bar(m, (s * 4.6, .8, -7.6), (s * 4.6, 9.5, -1), .10, '#b8a890') for s in (-1, 1)]
    for x, h, ed in ((-36, 92, R_), (36, 92, B_)):
        wall(m, (x - 17, 34), (x + 17, 34), h, '#b88c78', '#3c3448', far, lit=.45); wall(m, (x - 17, 54), (x - 17, 34), h, '#a47c6a', '#3c3448', far); wall(m, (x + 17, 34), (x + 17, 54), h, '#a47c6a', '#3c3448', far); m.quad((x + 17, h, 34), (x - 17, h, 34), (x - 17, h, 54), (x + 17, h, 54), '#5a5458'); [m.box(q, h, 34.4, 3.0, 3.4, 1.6, C, .1) for q in np.linspace(x - 15.5, x + 15.5, 6)]
        for s in (-1, 1): m.lathe(x + s * 17, 0, 34, [(4.2, 0), (4.2, h + 2), (5.2, h + 4), (5.2, h + 7)], 8 if far else 14, C); cone(m, x + s * 17, h + 7, 34, 5.0, 16, 8 if far else 14, ed, .2); m.tube([(x + s * 17 + 5.3 * math.cos(a), h + 7, 34 + 5.3 * math.sin(a)) for a in np.linspace(0, 6.283, 13)], GOLD, .2, STILL)
        m.tube([(x - 13, h + .2, 33.6), (x + 13, h + .2, 33.6)], GOLD, .26, STILL)
    m.flood(.30, 26); m.word('LIONHEART', 0, 16.4, -1.9 + .7, 4.0, '#fff0d8', 'poster', RED, STILL, pw=.95, wide=19); m.word('CASINO', 0, 24.2, -.4, 2.6, '#ffe0a0', 'poster', GOLD, RUN, pw=.9, wide=12); m.box(0, 23, .2, 13, 5, 1.0, '#3c1c2c'); return m


@thing('hc_nile', 124, 124, 4600)
def nile(far):
    """a pyramid in seven golden terraces: rooms behind each, palms along each edge, a stair of light up the middle, a star at the top (the crown of beams: city.py, searchLights)"""
    m = M(406); z0 = 62; N = 7; A0, A1, HT = 60.0, 9.0, 12.2; col = '#c8985c'
    for j in range(N):
        a = A0 + (A1 - A0) * j / (N - 1); y0, y1 = HT * j, HT * (j + 1); b = a - 2.6; c = tint(col, 1 + .03 * j); Q0 = [(a, z0 - a), (-a, z0 - a), (-a, z0 + a), (a, z0 + a)]; Q1 = [(b, z0 - b), (-b, z0 - b), (-b, z0 + b), (b, z0 + b)]
        for k in range(4):
            (p, q), (u, v) = (Q0[k], Q0[(k + 1) % 4]), (Q1[k], Q1[(k + 1) % 4]); P = [(p[0], y0, p[1]), (q[0], y0, q[1]), (v[0], y1, v[1]), (u[0], y1, u[1])]; n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[3], P[0])); o = np.array(((p[0] + q[0]) / 2, 0, (p[1] + q[1]) / 2 - z0)); P = P if np.dot(n, o) > 0 else P[::-1]; m.quad(*P, c, .10)
            if k == 2 and True: continue
            L = np.hypot(q[0] - p[0], q[1] - p[1]); w = max(2, int(L / (7.5 if far else 4.6))); e = o / np.linalg.norm(o) * .14      # rooms, two rows on a terrace
            for r in range(2):
                for i in range(w):
                    if m.R.random() < .22: continue
                    f0, f1 = (i + .22) / w, (i + .78) / w; h0, h1 = (.12 + .44 * r), (.42 + .44 * r); pt = lambda f, h: tuple(np.array([*(np.array(p) + (np.array(q) - p) * f), 0])[[0, 2, 1]] * (1 - h) + np.array([*(np.array(u) + (np.array(v) - u) * f), 0])[[0, 2, 1]] * h + (0, y0 + HT * h, 0) + e); S_ = [pt(f0, h0), pt(f1, h0), pt(f1, h1), pt(f0, h1)]; S_ = S_ if np.dot(np.cross(np.subtract(S_[1], S_[0]), np.subtract(S_[3], S_[0])), o) > 0 else S_[::-1]; m.quad(*S_, WARM[int(m.R.integers(4))], .40 + .5 * m.R.random())
        nx = A0 + (A1 - A0) * (j + 1) / (N - 1) if j < N - 1 else 0; m.quad((b, y1, z0 - b), (-b, y1, z0 - b), (-b, y1, z0 + b), (b, y1, z0 + b), '#8a7a58')
        m.tube([(x * 1.005, y1 + .15, z0 + (z - z0) * 1.005) for x, z in Q1 + Q1[:1]], (GOLD, AMBER)[j % 2], .42, FILL, j / N, .0)
        if j < N - 1:
            for i in range(5 if far else 11): x = -b + 2 * b * (i + .5) / (5 if far else 11); abs(x) > 6 and m.lathe(x, y1, z0 - b + 1.6, [(.3, 0), (.2, 2.4), (2.0, 2.6), (1.5, 3.8), (.1, 4.4)], 5 if far else 7, '#5c8a4c', .20)
    H = HT * N; ys = [(HT * j, z0 - (A0 + (A1 - A0) * j / (N - 1))) for j in range(N)]      # the stair up the middle
    for (y, z), k in zip(ys, range(N)): zz = z + 2.6; m.quad((4, y, z - 5), (-4, y, z - 5), (-4, y + HT, zz - .3), (4, y + HT, zz - .3), '#e8c890', .42); [m.quad(*(((s * 4, y, z - 5), (s * 4, y + HT, zz - .3), (s * 4, y, zz))[i] for i in (0, 1, 2, 2)), '#a87c48', .08, both=True) for s in (-1, 1)]; [m.tube([(s * 4.1, y + .3, z - 5.1), (s * 4.1, y + HT + .2, zz - .5)], '#fff0c0', .22, RUN, -k / 4, -.02) for s in (-1, 1)]
    for a in range(8): r = 9 if a % 2 == 0 else 4.6; m.tube([(0, H + 9, z0 - 9), (r * math.sin(a * PI / 4), H + 9 + r * math.cos(a * PI / 4), z0 - 9)], (GOLD, '#fff0c8')[a % 2], .5, WAVE, a / 8, .02)
    m.lathe(0, H, z0 - 9, [(.7, 0), (.4, 7)], 6, '#d8a868', .3); m.ball(0, H + 9, z0 - 9, 2.2, '#fff2c0', 10) if False else m.lathe(0, H + 7, z0 - 9, [(.1, 0), (2.0, 1.2), (2.0, 2.8), (.1, 4)], 10, '#fff2c0', 1)
    for s in (-1, 1): m.lathe(s * 22, 0, -8, [(3.2, 0), (3.2, 1.4), (2.0, 1.5), (1.4, 25), (.02, 28)], 4, '#d8a868', .16); m.tube([(s * 22, 1.5, -10.1), (s * 22, 25, -9.5)], GOLD, .16, FILL, 0, .03)
    for s in (-1, 1):      # rams on their plinths, lying in two rows
        for k in range(4): x, z = s * (30 + 7.5 * k), -5; m.box(x, 0, z, 4.6, 1.6, 6.4, STONE, .08); m.lathe(x, 2.7, z + .4, [(.2, -2.4), (1.15, -1.6), (1.25, .6), (.95, 1.8), (.2, 2.2)], 8, '#d0a878', .12, axis=(0, 0, 1)); m.ball(x, 4.3, z - 2.0, .95, '#d0a878', 8)
    m.box(0, 0, 1.5, 34, 11, 10, '#c89858', .06); m.F(-7, 7, .2, 8.2, -3.56, '#ffc070', .85); [m.box(x, 0, -4.4, 2.2, 10.4, 2.0, '#d8a868', .10) for x in (-15.5, -9, 9, 15.5)]; m.box(0, 11, 1.2, 37, 1.6, 11.6, '#e0b070', .14); m.word('NILE STAR', 0, 13.2, -3.6, 5.0, '#ffe8b8', 'poster', GOLD, STILL, pw=1, wide=34); m.word('HOTEL  CASINO', 0, 8.9, -5.6, 1.4, '#fff0d0', 'poster', None, STILL, pw=.8, wide=17); return m


@thing('hc_wheel', 118, 20, 4200)
def wheel(far):
    """the great wheel, as tall as a hotel: a double rim of running light, glass cabins, spokes like threads"""
    m = M(407); R_, Y = 54, 62; n = 18 if far else 36; P = lambda a, r, z: (r * math.cos(a), Y + r * math.sin(a), z)
    for z in (-2.2, 2.2):
        for a, b in zip(np.linspace(0, 2 * PI, n + 1), np.linspace(0, 2 * PI, n + 1)[1:]): _bar(m, P(a, R_, z), P(b, R_, z), .9, '#e4e4f4', .22)
        m.tube([P(a, R_ + .8, z * 1.3) for a in np.linspace(0, 2 * PI, 73)], VIOLET if z < 0 else BLUE, .42, RUN, 0, .012)
    m.bulbs([P(a, R_ - 1.6, -2.9) for a in np.linspace(0, 2 * PI, 73)], '#ffe8ff', 2.4, .42, RUN, 0, .012); m.tube([P(a, R_ * .72, -1.2) for a in np.linspace(0, 2 * PI, 49)], PINK, .24, RUN, .5, -.012); m.tube([P(a, R_ * .40, -1.0) for a in np.linspace(0, 2 * PI, 33)], AQUA, .24, RUN, .2, .016)
    for i in range(28):
        a = 2 * PI * i / 28; m.tube([P(a, 3, -.8), P(a, R_ - 1, -2.0)], ('#8c6cff', '#ff70c0', '#60d0ff')[i % 3], .12, WAVE, i / 28 * 3, .004, .75); c = P(a, R_ + 3.4, 0); m.lathe(c[0], c[1] - 1.9, 0, [(.6, 0), (1.9, 1.0), (1.9, 2.8), (.6, 3.8)], 6 if far else 12, '#cfe8ff', .55, .8)
    m.lathe(0, Y, 0, [(3.4, -4.5), (3.4, 4.5)], 8 if far else 18, '#f0ecff', .3, axis=(0, 0, 1)); m.poly([(x, y) for x, y, _ in ring(0, Y, 3.4, 18, 0)], -4.6, '#fff0ff', .8)
    for s in (-1, 1): [_bar(m, (s * 25, 0, z * 1.7), (0, Y, z), 2.0, '#e4e0f0', .14) for z in (-4.2, 4.2)]; m.tube([(s * 25, 1, -8.6), (0, Y, -5.6)], VIOLET, .26, WAVE, 0, .012)
    m.box(0, 0, 0, 56, 9, 16, '#3c2c60', .05); shops(m, -27.5, 27.5, 0, 4.4, -8.0, far, ['#c8a8ff', '#ffb0d8', '#a8d8ff']); m.word('HIGH NOON', 0, 5.4, -8.7, 2.9, '#f4e8ff', 'black', VIOLET, STILL, pw=.95, wide=30); m.tube([(-28, 9.1, -8.2), (28, 9.1, -8.2)], PINK, .16, STILL); return m


@thing('hc_lookout', 34, 34, 4600)
def lookout(far):
    """the tower one looks out from: three white legs that lean together, a round house of windows on their heads, a red mast"""
    m = M(408); s = 12 if far else 28; H = 158
    for k in range(3): a = 2 * PI * k / 3 + PI / 2; Q = [((15 * (1 - t) ** 1.7 + 4.2) * math.cos(a), H * t, (15 * (1 - t) ** 1.7 + 4.2) * math.sin(a)) for t in np.linspace(0, 1, 8)]; [_bar(m, p, q, 3.4 - .2 * i, '#f0ece8', .14) for i, (p, q) in enumerate(zip(Q, Q[1:]))]; m.tube([(x * 1.15, y, z * 1.15) for x, y, z in Q], ROSE if False else HOT, .34, WAVE, k / 3, .006)
    m.lathe(0, 0, 0, [(3.0, 0), (3.0, H)], s, '#d8d4dc', .10); m.lathe(0, H, 0, [(5, 0), (15.5, 7), (16.5, 9)], s, '#e8e4ec', .16)
    for j in range(4): y = H + 9 + 4.6 * j; r = 16.5 - .7 * j; m.lathe(0, y, 0, [(r, 0), (r, 3.4)], s, '#ffd898', .85); m.lathe(0, y + 3.4, 0, [(r + .5, 0), (r + .3, 1.2)], s, '#f4f0f4', .14); m.tube([(r * 1.04 * math.cos(a), y + 4.0, r * 1.04 * math.sin(a)) for a in np.linspace(0, 2 * PI, 33)], (HOT, AMBER, GOLD, HOT)[j], .3, RUN, j * .25, .02)
    m.lathe(0, H + 27.4, 0, [(14.4, 0), (6, 4), (2.2, 6), (1.6, 16), (.8, 17), (.16, 46)], s, '#e85a50', .25); m.bulbs([(0, H + 73, 0), (0, H + 73.3, 0)], '#ff5040', .3, 1.2, BREATHE); m.flood(.55, 60); return m
# the hotel on the lake: one long tower like an open book, pale as water
giant('hc_miravalle', 124, 44, curve, 'MIRAVALLE', '#b8cce0', '#24405c', AQUA, '#e8fbff', 'poster')
giant('cn_wings3', 118, 62, wings, 'SOLANA', '#e0a878', '#4a3028', '#f0c890', AMBER, HOT, '#fff0dc'); giant('cn_steps3', 84, 34, steps_, 'ELECTRA', '#8478c0', '#241c48', VIOLET, PINK, '#f0e8ff'); giant('cn_curve3', 124, 44, curve, 'TIVOLI', '#7cb0a0', '#1c4038', LIME, '#f0ffe8', 'swing')


def _plain(text, col, edge, font='black', extra=None):
    def f(m, W, H, Q): m.tube(Q, edge, .10, STILL, close=True); m.bulbs([(x * 1.12, y, z) for x, y, z in Q], '#ffe6b4', .55, .12, RUN, close=True); n = len(text); h = min(2.2, (H - 6.5) / n / 1.22); m.word(text, 0, 4.6, -.02, h, col, font, edge, STILL, down=True); m.word('CASINO', 0, 2.5, -.02, .92, '#ffe8c0', 'black', None, STILL, pw=.9); extra and extra(m, W, H)
    return f
pylon('sg_laguna', 4.6, 20, '#6a2c40', _plain('LAGUNA', '#ffeee0', HOT)); pylon('sg_aurelia', 4.8, 23, '#5c3a18', _plain('AURELIA', '#fff4dc', GOLD)); pylon('sg_lumiere', 4.6, 23, '#1c2c58', _plain('LUMIERE', '#fff0d0', AMBER)); pylon('sg_boroughs', 4.8, 24, '#1c1c2c', _plain('UPTOWN', '#ffe8e0', RED)); pylon('sg_lionheart', 4.6, 24, '#7c1c30', _plain('LIONHEART', '#fff0d8', GOLD)); pylon('sg_miravalle', 4.6, 24, '#163c54', _plain('MIRAVALLE', '#e8fbff', AQUA))
