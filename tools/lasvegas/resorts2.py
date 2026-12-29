"""More of the invented resorts: the rocket-age motel, the steamship, the mountain with the mine train, the ice palace, the crystal cave, the oasis, the music box, the kite tower. [lasvegas, 28 Dec 2026]"""
import math
import numpy as np
from .forms import *
from .resorts import slab, doors, pylon, _bar
PI = math.pi


def prism(m, x, z, r, y0, y1, n, col, lean=(0, 0), top=0, glow=0, gloss=0, turn=0, both=False):
    """an upright crystal or a block of rock: n sides, its head cut to a point `top` m higher"""
    A = [(x + r * math.cos(2 * PI * i / n + turn), y0, z + r * math.sin(2 * PI * i / n + turn)) for i in range(n)]; B = [(a[0] + lean[0], y1, a[2] + lean[1]) for a in A]; c = (x + lean[0] * 1.15, y1 + top, z + lean[1] * 1.15)
    for i in range(n):
        j = (i + 1) % n; k = .74 + .34 * (.5 - .5 * math.sin(2 * PI * (i + .5) / n + turn)); m.quad(A[j], A[i], B[i], B[j], tint(col, k), glow * k, gloss, both=both)
        P = [B[i], B[j], c]; nn = np.cross(np.subtract(P[2], P[0]), np.subtract(P[1], P[0])); nn = nn / (np.linalg.norm(nn) + 1e-9); m.add(P, [nn] * 3, rgb(tint(col, 1.15 if top < .5 else k * 1.1)), [0, 2, 1], glow * k, gloss)


@thing('lv_rocket', 120, 34, 2600)
def rocket(far):
    """a rocket-age motel grown huge: long low wings on slanting legs, a saucer on a mast, a rocket ready on the roof"""
    m = M(51); TURQ, CORAL, CREAM = '#3fb0a8', '#e86a50', '#f4e8d0'
    for s, (a, b, h) in ((-1, (-60, -12, 17)), (1, (12, 60, 13.5))):
        slab(m, a, b, 6, 24, h, CREAM, far, 4.6, 3.6, .66, 4, sides=(s,)); m.quad((b + 1.5, h + 3.4 if s < 0 else h + 1.2, -1), (a - 1.5, h + 1.2 if s < 0 else h + 3.4, -1), (a - 1.5, h + .6, 25), (b + 1.5, h + .6, 25), TURQ, both=True)
        X = b + .12 if s > 0 else a - .12; [m.tube([(X, 6.5 + 1.2 * math.sin(q), 15 + 1.2 * math.cos(q)), (X, 6.5 + (5.2 if i % 2 == 0 else 3.0) * math.sin(q), 15 + (5.2 if i % 2 == 0 else 3.0) * math.cos(q))], (GOLD, HOT)[i % 2], .13, RUN, i / 12, 0) for i, q in enumerate(np.linspace(0, 2 * PI, 13)[:-1])]; m.tube([(X, 1.2, 6.6), (X, h - .8, 6.6), (X, h - .8, 23.4), (X, 1.2, 23.4)], AQUA, .13, WAVE, 0, .02, close=True)      # (its end wall, seen from the turn: a great star)
        for y in np.arange(4, h - 1, 3.6): m.box((a + b) / 2, y - .3, 5, b - a, .28, 2.2, CORAL); m.F(a, b, y, y + .9, 3.95, tint(TURQ, .9), .05)
        for i, x in enumerate(np.linspace(a + 4, b - 4, 4 if far else 8)): _bar(m, (x, 0, 2.5), (x + 1.6 * s, h + 1.4, 1), .4, CORAL)
        l, r_ = (h + 3.4, h + 1.2) if s > 0 else (h + 1.2, h + 3.4); m.tube([(a - 1.5, l, -1.1), (b + 1.5, r_, -1.1)], AQUA, .14, WAVE, 0, .02); m.bulbs([(a - 1.5, l - .4, -1.1), (b + 1.5, r_ - .4, -1.1)], '#ffe0a0', 1.1, .16)
    m.box(0, 5.2, 0, 24, 1.0, 12, CREAM); m.quad((-12, 5.15, -6), (12, 5.15, -6), (12, 5.15, 6), (-12, 5.15, 6), '#ffe2b0', .85); doors(m, 0, 20, far, 5.8, 5.0); [_bar(m, (x, 0, -5), (x * 1.12, 5.2, -5), .4, CORAL) for x in (-10, 10)]
    n = 10 if far else 22; m.lathe(0, 0, 14, [(3.4, 0), (2.2, 8), (1.7, 34), (2.4, 38)], 8 if far else 12, CREAM); m.lathe(0, 38, 14, [(2.4, 0), (12.5, 2.4), (15, 3.6), (15, 4.4)], n, TURQ); m.lathe(0, 42.4, 14, [(13.6, 0), (12.6, 3.0)], n, '#ffdc9c', .8); m.lathe(0, 45.4, 14, [(12.6, 0), (14.2, .5), (9, 2.2), (1.4, 3.6)], n, CORAL)
    for i, (r, y, c) in enumerate(((15.2, 42.0, AQUA), (14.4, 45.9, HOT), (9.2, 47.8, GOLD))): m.tube([(x, y, 14 + z) for x, z, _ in ring(0, 0, r, 30, 0)], c, .16, RUN, i / 3, 1 / (6.28 * r) * 2, close=True)
    m.bulbs([(x, 41.3, 14 + z) for x, z, _ in ring(0, 0, 14.4, 30, 0)], '#fff0c0', 1.6, .24, RUN, close=True); m.lathe(0, 49, 14, [(.9, 0), (2.3, 3), (2.5, 8), (1.7, 13), (.01, 19)], 8 if far else 14, '#f6f2ea', .06, .35); m.lathe(0, 57, 14, [(2.52, 0), (2.42, 1.2)], 8 if far else 14, CORAL, .2)
    for i in range(3): a = 2 * PI * i / 3 + .5; u, v = math.cos(a), math.sin(a); m.quad((u * 2, 53, 14 + v * 2), (u * 5.4, 48.4, 14 + v * 5.4), (u * 5.4, 50.6, 14 + v * 5.4), (u * 2.3, 57, 14 + v * 2.3), CORAL, .15, both=True)
    m.stage = 1
    for k, (x, y, r, c) in enumerate(((-34, 28, 6.5, GOLD), (36, 25, 5.0, HOT), (-52, 24, 3.4, AQUA))): _bar(m, (x, 13, 12), (x, y, 12), .3, CREAM); [m.tube([(x - r * math.cos(a) * q, y - r * math.sin(a) * q, 11.6), (x + r * math.cos(a) * q, y + r * math.sin(a) * q, 11.6)], c, .10, RUN, i / 8 + k * .2, 0) for i, a in enumerate(np.linspace(0, PI, 9)[:-1]) for q in (1 if i % 2 else .55,)]
    m.stage = 2; [m.tube([(0, 48.6 - j * .1, 14), (math.cos(a) * 1.6, 44 - j * 1.5, 14 + math.sin(a) * 1.6 - 3)], AMBER, .2, FILL, j / 5, .1) for j in range(5) for a in (0, 2, 4)]
    return m


@thing('lv_steamer', 126, 34, 2600)
def steamer(far):
    """a paddle steamer the size of a street, moored in its own long pool: three white decks, two tall funnels, a wheel of light at the stern"""
    m = M(52); HULL, WHITE_, R_ = '#24406c', '#f6efe2', '#c8403c'; m.quad((62, .35, -9), (-62, .35, -9), (-62, .35, 16), (62, .35, 16), '#1c5a78', .22, .95); [m.box(0, 0, z, 126, .8, 1.0, '#d8c8a8') for z in (-9.4, 16.4)]; [m.box(x, 0, 3.5, 1.0, .8, 26, '#d8c8a8') for x in (-62.5, 62.5)]
    N = 6 if far else 14; X = np.linspace(-54, 50, N + 1); half = lambda x: 9.5 * (1 - max(0, (x - 24) / 26) ** 2.4) * (1 - max(0, (-38 - x) / 40) ** 2); top = lambda x: 6.2 + 2.6 * max(0, (x - 18) / 32) ** 2
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): m.quad(*(((b, .2, 4 + s * half(b) * .72), (a, .2, 4 + s * half(a) * .72), (a, top(a), 4 + s * half(a)), (b, top(b), 4 + s * half(b)))[::1 if s < 0 else -1]), HULL, .10); m.quad(*(((b, top(b) - .7, 4 + s * half(b) * 1.01), (a, top(a) - .7, 4 + s * half(a) * 1.01), (a, top(a), 4 + s * half(a) * 1.01), (b, top(b), 4 + s * half(b) * 1.01))[::1 if s < 0 else -1]), R_, .2)
        m.quad((b, top(b), 4 - half(b)), (a, top(a), 4 - half(a)), (a, top(a), 4 + half(a)), (b, top(b), 4 + half(b)), '#c8a878')
    m.bulbs([(-46, 4.5, 4 - half(-30) * .98), (30, 4.5, 4 - half(20) * .98)], '#ffd890', 3.4, .42, STILL); m.tube([(-50, .55, -9.9), (50, .55, -9.9)], '#58d8f0', .13, WAVE, 0, .02)      # (portholes; a line of light along the pool)
    y = 6.4
    for k, (a, b, d) in enumerate(((-50, 34, 8.2), (-44, 26, 7.2), (-34, 16, 6.0))):
        z0 = 4 - d; m.box((a + b) / 2, y, 4, b - a, 4.2, 2 * d - 3, WHITE_); m.windows(a + 1, b - 1, y + .3, y + 4.0, z0 + 1.44, 3.0 * (2 if far else 1), 3.7, .8, .6, .66); m.box((a + b) / 2, y + 4.2, 4, b - a + 3, .34, 2 * d + .6, WHITE_)
        if not far: [m.box(x, y, z0, .16, 4.2, .16, WHITE_) for x in np.arange(a, b + .1, 3.0)]; m.box((a + b) / 2, y + .95, z0, b - a, .1, .1, WHITE_); [m.quad((x + 2.8, y + 4.2, z0 - .05), (x + .2, y + 4.2, z0 - .05), (x + .9, y + 3.5, z0 - .05), (x + 2.1, y + 3.5, z0 - .05), tint(WHITE_, .95), both=True) for x in np.arange(a, b - 2.9, 3.0)]
        m.bulbs([(a - 1, y + 4.55, z0 - .3), (b + 1, y + 4.55, z0 - .3)], '#ffe2a8', 1.0, .17, RUN, k * .3, .08); m.tube([(a - 1, y + 4.2, z0 - .32), (b + 1, y + 4.2, z0 - .32)], (AMBER, RED, GOLD)[k], .10); y += 4.55
    m.box(10, y, 4, 7, 4, 6, WHITE_); m.windows(7, 13, y + .8, y + 3.4, .94, 1.5, 2.6, 1, .8, .8); m.box(10, y + 4, 4, 9, .4, 8, R_)
    for i, x in enumerate((-22, -9)):
        for z in (1.6, 6.4) if not far else (4,): m.lathe(x, y, z, [(1.25, 0), (1.15, 13), (1.7, 13.4), (1.9, 15.2), (1.5, 15.2)], 8 if far else 12, '#2a2c34'); m.lathe(x, y + 8.4, z, [(1.24, 0), (1.22, 2.2)], 8 if far else 12, R_, .25)
        m.tube([(x + 2.0 * math.cos(a), y + 15.3, 1.6 + 2.0 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], RED, .12)
    r, cx, cy = 9.0, -57.5, 8.6
    for z in (-3.5, 11.5): [_bar(m, (cx + r * math.cos(a), cy + r * math.sin(a), z), (cx + r * math.cos(b), cy + r * math.sin(b), z), .4, R_, .16) for a, b in zip(np.linspace(0, 2 * PI, 13), np.linspace(0, 2 * PI, 13)[1:])]
    for i, a in enumerate(np.linspace(0, 2 * PI, 13)[:-1]): c, n = math.cos(a), math.sin(a); m.quad((cx + (r - 1.6) * c, cy + (r - 1.6) * n, -3.5), (cx + (r - 1.6) * c, cy + (r - 1.6) * n, 11.5), (cx + r * c, cy + r * n, 11.5), (cx + r * c, cy + r * n, -3.5), R_, .16, both=True); _bar(m, (cx, cy, -3.5), (cx + r * c, cy + r * n, -3.5), .22, R_, .12); m.tube([(cx, cy, -3.9), (cx + r * c, cy + r * n, -3.9)], '#ffc060', .11, RUN, i / 12, 0)
    m.tube(ring(cx, cy, r + .3, 28, -3.9), RED, .16, close=True); m.bulbs(ring(cx, cy, r + 1.0, 28, -3.9), '#fff0c8', 1.1, .2, RUN, 0, .06, close=True); m.word('MARIGOLD', -12, 7.7, -5.2 + .1, 2.6, '#fff0d8', 'poster', RED, wide=40)
    m.stage = 1; _bar(m, (44, 8, 4), (44, 26, 4), .3, WHITE_); m.bulbs([(44, 26, 4), (12, y + 5, 4)], '#ffe2a8', 1.2, .16, GLIMMER); m.bulbs([(-38, y + 1, 4), (-22, y + 14, 4)], '#ffe2a8', 1.2, .16, GLIMMER)
    m.stage = 2; [m.tube([(-22 + 6 * k + 2.4 * math.sin(k * 1.3 + q), y + 17 + 3.4 * k + 2 * q, 3) for k in np.linspace(0, 3.2, 14)], ('#c8d8ff', '#a8c0ff')[q], .16, FILL, q * .4, .03, .8) for q in range(2)]
    return m


@thing('lv_mountain', 116, 62, 2600)
def mountain(far):
    """a garden mountain with a small railway winding round it: green terraces between pale walls, timber trestles, cabins with lit windows, a train of lanterns"""
    m = M(53); R = np.random.default_rng(53); LV = 6 if far else 9; TOP = 58; n = 14 if far else 22
    def rim(k, i): t = k / LV; a = 2 * PI * i / n; w = np.random.default_rng(1000 + 37 * (i % n) + k).uniform(.86, 1.12); f = (1 - t) ** .82; return (54 * f + 3) * math.cos(a) * w, (28 * f + 2.5) * math.sin(a) * w + 30
    for k in range(LV):
        y0, y1 = TOP * k / LV, TOP * (k + .86) / LV; y2 = TOP * (k + 1) / LV; c = ['#5f8a68', '#d8b48c', '#7aa070', '#c89c78'][k % 4]
        for i in range(n):
            a, b = rim(k, i), rim(k, i + 1); p, q = rim(k + 1, i), rim(k + 1, i + 1); s = .86; A, B = [(u[0] * s + v[0] * (1 - s), u[1] * s + v[1] * (1 - s)) for u, v in ((a, p), (b, q))]; g = .30 * math.exp(-k / 3); sh = R.uniform(.88, 1.1)
            m.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (A[0], y1, A[1]), (B[0], y1, B[1]), tint(c, sh), g, both=True); m.quad((B[0], y1, B[1]), (A[0], y1, A[1]), (p[0], y2, p[1]), (q[0], y2, q[1]), tint(c, sh * 1.18), g * .8, both=True)
    P = []      # the railway: one and a half turns, rising
    for t in np.linspace(0, 1, 30 if far else 64): a = -PI * .02 - 2.6 * PI * t; y = 7 + 33 * t; f = (1 - y / TOP) ** .82; P.append((57 * f * math.cos(a) + 5.5 * math.cos(a), y, (28 * f + 7.5) * math.sin(a) + 30))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        _bar(m, a, b, .5, '#7a5034', .12); d = np.subtract(b, a); s = np.array((-d[2], 0, d[0])); s = s / np.linalg.norm(s) * .8
        if not far: _bar(m, np.array(a) + s + (0, .4, 0), np.array(b) + s + (0, .4, 0), .14, '#c8b8a0', .15); _bar(m, np.array(a) - s + (0, .4, 0), np.array(b) - s + (0, .4, 0), .14, '#c8b8a0', .15); i % 2 == 0 and [_bar(m, np.array(a) + q * s, (a[0] + q * s[0] * 2, max(0, a[1] - 7), a[2] + q * s[2] * 2), .28, '#6a442c', .08) for q in (-1, 1)]
    m.bulbs([(p[0], p[1] + 1.0, p[2]) for p in P], '#ffcf80', 2.4, .22, GLIMMER, 0, .2); m.bulbs([(p[0], p[1] + 2.4, p[2]) for p in P], '#ff9a48', .9, .30, RUN, 0, .018, 1.2)
    for x, y, z, w in ((-20, 0, -1.5, 13), (24, 0, -.5, 11), (2, 17, 8, 9)): m.box(x, y, z + 3, w, 5.2, 6, '#8a5a38'); m.windows(x - w / 2 + .6, x + w / 2 - .6, y + 1, y + 4.6, z - .04, 2.2, 3.6, .9, .6, .6); [m.quad((x + w / 2 + .6, y + 5, z + (3 - 3.6 * s)), (x - w / 2 - .6, y + 5, z + (3 - 3.6 * s)), (x - w / 2 - .6, y + 8, z + 3), (x + w / 2 + .6, y + 8, z + 3), '#5c3a28', both=True) for s in (-1, 1)]; m.tube([(x - w / 2, y + 5.3, z - .4), (x + w / 2, y + 5.3, z - .4)], AMBER, .1)
    prism(m, 2, 1.5, 5.2, 0, 8, 8, '#3a2018'); m.poly([(x + 2, y) for x, y, _ in arc(0, 3.4, 4, PI, 0, 10, 0)] + [(6, 0), (-2, 0)], -4.2, '#ffb860', .8); m.tube([(-2.4, 0, -4.5)] + arc(2, 3.4, 4.4, PI, 0, 12, -4.5) + [(6.4, 0, -4.5)], AMBER, .16)
    m.box(2, 9.4, -3.6, 25, 4.2, .8, '#5c3a28'); m.word('LODESTAR', 2, 10.2, -4.1, 2.7, '#ffe2b0', 'poster', AMBER, wide=22)
    m.stage = 1; [m.tube([(2, TOP + 1, 30), (2 + 9 * math.cos(a) * q, TOP + 9 + 9 * math.sin(a) * q, 29)], GOLD, .14, WAVE, i / 8, 0) for i, (a, q) in enumerate((k * PI / 4, 1 if k % 2 == 0 else .55) for k in range(8))]
    m.stage = 2; [m.tube([(x + .6 * math.sin(j), 44 - 5 * j, 13 - j * 3.2) for j in range(5)], '#8fd8ff', .22, FILL, i * .2, .04) for i, x in enumerate((-10, -8.6, 13))]
    return m


@thing('lv_ice', 112, 48, 2600)
def ice(far):
    """an ice palace: hexagonal towers of pale blue ice, lit from within, a fan of icicles over the gate"""
    m = M(54); n = 6; ICE = '#9cd4f0'
    for i, (x, z, r, h, t) in enumerate(((0, 26, 9.5, 52, 17), (-17, 24, 7.5, 38, 13), (17, 24, 7.5, 41, 13), (-32, 26, 7, 27, 11), (32, 26, 7, 29, 11), (-46, 28, 6.5, 19, 9), (46, 28, 6.5, 20, 9), (-9, 14, 4.6, 23, 9), (9, 14, 4.6, 25, 9), (-25, 15, 4, 16, 7), (25, 15, 4, 17, 7), (-39, 17, 3.6, 12, 6), (39, 17, 3.6, 12, 6))):
        prism(m, x, z, r, 0, h, n, ICE, top=t, glow=.34, gloss=.55, turn=PI / 6)
        A = [(x + r * 1.02 * math.cos(2 * PI * k / n + PI / 6), z + r * 1.02 * math.sin(2 * PI * k / n + PI / 6)) for k in range(n)]
        for k in range(n):
            if A[k][1] < z + r * .3: m.stage = 0 if i < 3 else 1; m.tube([(A[k][0], 1, A[k][1]), (A[k][0], h, A[k][1]), (x, h + t, z)], ('#bfeaff', '#7fc8ff', '#d8c8ff')[k % 3], .12, WAVE, i * .13, .012)
        if not far:
            for y in np.arange(6, h - 2, 5.2): m.stage = 0; [m.quad((a[0] * .42 + b[0] * .58, y, a[1] * .42 + b[1] * .58 - .05), (a[0] * .58 + b[0] * .42, y, a[1] * .58 + b[1] * .42 - .05), (a[0] * .58 + b[0] * .42, y + 3.3, a[1] * .58 + b[1] * .42 - .05), (a[0] * .42 + b[0] * .58, y + 3.3, a[1] * .42 + b[1] * .58 - .05), '#fff0d0', .7, both=True) for a, b in zip(A, A[1:] + A[:1]) if (a[1] + b[1]) / 2 < z]
    m.box(0, 0, 25, 108, 9, 14, '#6fa8cc', .24); m.windows(-53, 53, 1.5, 8.6, 17.9, 4 * (2 if far else 1), 7, .8, .5, .7, cols=['#e8f4ff', '#fff0d0', '#bfe4ff'])
    for i, a in enumerate(np.linspace(-1.25, 1.25, 7 if far else 13)): L = 13 - 5 * abs(a); x = math.sin(a); prism(m, 8 * x, 6, .8, 4.5, 6 + L * math.cos(a) * .55, 5, '#c8ecff', (L * x * .8, -1.2), 3.4, .5, .5); m.stage = 0; m.tube([(8 * x, 5, 4.8), (8 * x + L * x * .92, 7.5 + L * math.cos(a) * .6 + 2.2, 3.4)], '#d8f4ff', .10, RUN, i / 13, 0)
    m.F(-7, 7, 0, 5, 11, '#e8f6ff', .85); m.word('BOREAL', 0, 14.6, 1.6, 4.4, '#e8f8ff', 'black', '#6fc8ff', wide=22)
    m.stage = 2; r = np.random.default_rng(5); m.bulbs([(float(x), float(y), float(z)) for x, y, z in zip(r.uniform(-50, 50, 60), r.uniform(10, 74, 60), r.uniform(4, 16, 60))], '#ffffff', 14, .22, GLIMMER, 0, .31)
    return m


@thing('lv_geode', 104, 46, 2600)
def geode(far):
    """a hill of dark stone broken open: inside it, a cave of violet crystals as tall as houses, with the hotel's lights between them"""
    m = M(55); n = 9 if far else 18; k_ = 4 if far else 7; r = np.random.default_rng(55); SH = '#4c4058'
    def P(i, j, s=1): a = PI * i / n; b = PI / 2 * j / k_; q = np.random.default_rng(7 * i + 131 * j).uniform(.94, 1.06); return (50 * s * math.cos(a) * q, 47 * s * math.sin(a) * math.cos(b * .92) ** .8 * q, 6 + 40 * math.sin(b) * s)
    for i in range(n):
        for j in range(k_): A, B, C, D = P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1); m.quad(A, B, C, D, tint(SH, r.uniform(.8, 1.2)), .05, both=True)
        a, b = P(i, 0), P(i + 1, 0); c, d = [(q[0] * .86, q[1] * .86, 7) for q in (b, a)]; m.quad(a, b, (c[0], c[1], 5), (d[0], d[1], 5), '#e8c8ff', .5, both=True); m.quad((d[0], d[1], 5), (c[0], c[1], 5), (c[0] * .8, c[1] * .8, 34), (d[0] * .8, d[1] * .8, 34), '#5a2c88', .34, both=True)
    m.poly([(P(i, 0)[0] * .7, P(i, 0)[1] * .7) for i in range(n + 1)], 34, '#7a3cb0', .42)
    for i in range(16 if far else 34):
        a = PI * r.uniform(.06, .94); q = r.uniform(.30, .82); x, y = 43 * math.cos(a) * q / .84, 0 if i % 3 else 0; L = r.uniform(9, 25) * (1.25 - abs(x) / 60); z = r.uniform(12, 30); c = ['#b46cff', '#e07cff', '#7c6cff', '#ff8ce0'][i % 4]; prism(m, x, z, L * .12, 0, L * .78, 6, c, (-x * .10 + r.uniform(-2, 2), r.uniform(-3, 0)), L * .22, .5, .6, turn=r.uniform(0, 1))
    for i in range(6 if far else 13): a = PI * (i + .7) / (7 if far else 14); x, y = 41 * math.cos(a), 38 * math.sin(a); L = 7 + 5 * (i % 3); u = np.array((-math.cos(a), -math.sin(a) * .9)); w = np.array((-u[1], u[0])) * L * .13; [m.quad((x + w[0], y + w[1], 9), (x - w[0], y - w[1], 9), (x + u[0] * L, y + u[1] * L, 7 + s), (x + u[0] * L, y + u[1] * L, 7 + s), ['#c88cff', '#a07cff'][s], .5, both=True) for s in (0, 1)]
    Q = [(P(i, 0)[0] * .93, P(i, 0)[1] * .93, 4.7) for i in range(n + 1)]; m.tube(Q, VIOLET, .2, WAVE, 0, .01); m.stage = 1; m.bulbs([(p[0] * 1.03, p[1] * 1.03, 4.5) for p in Q], '#f0d8ff', 1.9, .24, RUN, 0, .05); m.stage = 0; doors(m, 0, 26, far, 14, 5, '#ffd8f0'); m.word('AMETHYST', 0, 7.2, 8, 4.0, '#f4e0ff', 'round', '#c87cff', wide=34)
    m.stage = 2; [m.tube([(x, 3, 11), (x * .92, 3 + L, 10)], c, .13, RUN, i * .17, .05) for i, (x, L, c) in enumerate(((-30, 14, PINK), (-22, 20, VIOLET), (-12, 24, PINK), (12, 26, BLUE), (23, 18, PINK), (31, 13, VIOLET)))]
    return m


@thing('lv_oasis', 122, 50, 2600)
def oasis(far):
    """a hanging garden in steps, water running from terrace to terrace into a pool, hummingbirds of light over it"""
    m = M(56); r = np.random.default_rng(56); SAND = '#e0b488'
    for k in range(6):
        w, z, y = 56 - 7.2 * k, 8 + 6.4 * k, 7.2 * k; m.box(0, y, z + 14 - k * 1.5, 2 * w, 7.2, 28 - k * 3, tint(SAND, 1 + .03 * k), .24); m.windows(-w + 2, w - 2, y + 1.2, y + 6.4, z - .05, 4.4 * (2 if far else 1), 5.2, .92, .56, .6); m.box(0, y + 7.2, z + 1.2, 2 * w, .9, 2.6, tint(SAND, .92))
        for x in np.arange(-w + 1.5, w - 1, 6.5 if far else 2.9): m.ball(x, y + 8.6, z + 1.2 + r.uniform(-.4, .4), r.uniform(.8, 1.4), ['#4a8a4c', '#5f9a50', '#3f7a48', '#c85a84'][int(r.integers(4))], 4 if far else 6)
        for x in (-w * .78, -w * .36, w * .36, w * .78): m.F(x - 1.5, x + 1.5, y - .2, y + 8.0, z - .5, '#a8ecff', .62); m.stage = 0; [m.tube([(x + q, y + 8.0, z - .7), (x + q * 1.2, y, z - .9)], ('#9cf0ff', '#d8fbff')[i % 2], .10, RUN, i * .21 - k * .3, .10, .8) for i, q in enumerate((-1.0, -.1, .9))]; m.quad((x + 1.5, y + 8.0, z - .5), (x - 1.5, y + 8.0, z - .5), (x - 1.5, y + 8.0, z + 3), (x + 1.5, y + 8.0, z + 3), '#6fd0e8', .4)
    m.lathe(0, 43.2, 58, [(10, 0), (10.6, 4), (8, 8.4), (3.4, 10.6), (.4, 12.4)], 10 if far else 18, '#46b0a4', .16) if False else None; m.quad((58, .4, -4), (-58, .4, -4), (-58, .4, 7.4), (58, .4, 7.4), '#2898b0', .34, .95); m.box(0, 0, -4.4, 118, .8, .9, SAND)
    def bird(x, y, k, s, col, c2):
        q = lambda a, b: (x + s * a * k, y + b * k, 1.5); m.tube([q(-3.4, -.1), q(-1.5, .25), q(-.9, .7), q(-.2, .7), q(.5, .2), q(1.2, -.6), q(2.3, -2.0), q(3.6, -2.6), q(2.5, -1.4), q(1.5, -.1), q(.8, .5)], col, .11); m.tube([q(-1.5, .25), q(-.9, -.3), q(0, -1.0), q(1.2, -1.0), q(2.3, -2.0)], c2, .10)
        for i, (a, b) in enumerate(((1.6, 3.4), (2.6, 2.4), (.2, 3.6))): m.tube([q(.2, .4), q(a * .6 - .4, b * .7), q(a, b), q(a * .7 + .5, b * .55), q(.8, .2)], (c2, col, c2)[i], .09, WAVE, i * .33, 0)
    bird(-27, 40, 2.6, -1, AQUA, PINK); m.stage = 1; bird(29, 36, 2.2, 1, LIME, HOT); m.stage = 2; bird(2, 57, 1.9, -1, GOLD, AQUA); bird(-46, 24, 1.3, 1, PINK, GOLD); m.stage = 0
    m.box(0, 1, -5, 34, 6.0, 1.0, '#2c7c80'); m.word('COLIBRI', 0, 2.6, -5.6, 2.9, '#e8fff4', 'swing', AQUA, wide=31); return m


@thing('lv_musicbox', 108, 44, 2600)
def musicbox(far):
    """a music box with its lid up: a lacquered chest, a mirror in the lid, a white horse of light turning on the stage"""
    m = M(57); RED2, GILT = '#a83050', '#f0cc80'; W, H, D = 74, 19, 36
    slab(m, -54, -37, 6, 34, 26, '#c05070', far, sides=(-1,)); slab(m, 37, 54, 6, 34, 26, '#c05070', far, sides=(1,)); m.box(0, 0, D / 2, W, H, D, RED2, .14); m.windows(-W / 2 + 3, -13, 3, H - 2, -.06, 3.6 * (2 if far else 1), 3.6, .75); m.windows(13, W / 2 - 3, 3, H - 2, -.06, 3.6 * (2 if far else 1), 3.6, .75)
    for y in (0, H - 1.4): m.box(0, y, D / 2, W + 1.6, 1.4, D + 1.6, GILT, .12)
    for x in (-W / 2, W / 2): m.box(x, 0, 0, 1.8, H, 1.8, GILT, .14)
    m.quad((W / 2, H + .1, 0), (-W / 2, H + .1, 0), (-W / 2, H + .1, D), (W / 2, H + .1, D), '#c8406a', .30); L0, L1 = (H, D), (H + 37, D + 8); m.quad((W / 2, L0[0], L0[1]), (-W / 2, L0[0], L0[1]), (-W / 2, L1[0], L1[1]), (W / 2, L1[0], L1[1]), '#6a2ca0', .26); m.quad((W / 2 - 5, L0[0] + 4, L0[1] + .2), (-W / 2 + 5, L0[0] + 4, L0[1] + .2), (-W / 2 + 5, L1[0] - 4, L1[1] - 1.4), (W / 2 - 5, L1[0] - 4, L1[1] - 1.4), '#ffb8dc', .42)
    B = [(-W / 2, *L0), (W / 2, *L0), (W / 2, *L1), (-W / 2, *L1)]; [_bar(m, a, b, 1.6, GILT, .16) for a, b in zip(B, B[1:] + B[:1])]; m.quad(*[(x, y, z + .8) for x, y, z in B], RED2, .06); f = [(x * .96, y + (1.6 if i < 2 else -1.6), z - 1.6) for i, (x, y, z) in enumerate(B)]; m.bulbs(f, '#ffe8b0', 1.7, .27, RUN, 0, .05, close=True); m.tube([(x * 1.01, y, z - 1.1) for x, y, z in B], HOT, .16, close=True)
    n = 12 if far else 24; m.lathe(0, H, 17, [(13, 0), (13, 1.6), (12, 1.8), (.1, 1.8)], n, GILT, .35); m.bulbs([(x, H + 1.0, 17 + z) for x, z, _ in ring(0, 0, 13.2, 32, 0)], '#fff0c8', 1.3, .2, RUN, close=True); _bar(m, (0, H + 1.6, 17), (0, H + 31, 17), .5, GILT, .4)
    P = [(-9, 13), (-10.4, 15.2), (-8.4, 18.6), (-6, 20.6), (-5.4, 22.4), (-4.4, 20.4), (-2.4, 17.6), (0, 15.6), (4.6, 15.8), (7.4, 14.8), (9.4, 12.6), (10.6, 8.2), (8.8, 11), (7.4, 11.6), (8.4, 8.2), (6.6, 5.2), (8.0, 2.2), (6.6, 2.0), (4.8, 5.2), (5.4, 8.4), (1.6, 9.4), (-3.0, 9.0), (-6.8, 8.4), (-9.6, 5.6), (-10.6, 6.6), (-7.4, 10.4), (-3.6, 11.2), (-3.4, 14), (-5.6, 16), (-7.4, 14.6)]
    m.tris([[(x, H + 4 + y, 16.6) for x, y in t.exterior.coords[:3]] for t in cdt(__import__('shapely').geometry.Polygon(P).buffer(0)).geoms], '#fff0f4', STILL, 0, .55); m.tube([(x, H + 4 + y, 16.3) for x, y in P], PINK, .16, close=True); m.tube([(-4.8, H + 24.6, 16.2), (-1.8, H + 22.4, 16.2), (.4, H + 20.0, 16.2)], GOLD, .2, WAVE); m.tube([(-1, H + 19.6, 16.2), (3.4, H + 19.7, 16.2), (3, H + 17.2, 16.2), (-.6, H + 17.2, 16.2), (-1, H + 19.6, 16.2)], AQUA, .16)
    doors(m, 0, 22, far, -.4, 6.4); m.box(0, 7.4, -3, 26, 1, 6.4, GILT, .1); m.word('CELESTA', 0, 9.2, -5.8, 3.8, '#fff0dc', 'round', HOT, wide=24)
    m.stage = 1; [m.tube(ring(x, y, 1.2, 10, 34 + (y - H) * .2), GOLD, .12, WAVE, i * .2, 0, close=True) or m.tube([(x + 1.2, y, 34 + (y - H) * .2), (x + 1.2, y + 5, 34 + (y - H) * .2), (x + 3, y + 4, 34 + (y - H) * .2)], GOLD, .12, WAVE, i * .2, 0) for i, (x, y) in enumerate(((-26, H + 12), (-17, H + 22), (21, H + 24), (27, H + 13)))]
    m.stage = 2; [m.tube([(12 * math.cos(a), H + 33, 17 + 12 * math.sin(a)), (0, H + 38, 17)], (HOT, GOLD)[i % 2], .13, RUN, i / 12, 0) for i, a in enumerate(np.linspace(0, 2 * PI, 13)[:-1])]; return m


@thing('lv_kites', 100, 40, 2600)
def kites(far):
    """a slim tower that lets kites of light fly: they climb one over the other on strings of lamps"""
    m = M(58); slab(m, -48, -14, 8, 32, 30, '#3c5a90', far, sides=(-1, 1)); slab(m, 14, 48, 8, 32, 22, '#3c5a90', far, sides=(-1, 1)); n = 8
    for k in range(5 if far else 10): N = 5 if far else 10; y0, y1 = 78 * k / N, 78 * (k + 1) / N; r0, r1 = (9 * (1 - .55 * y / 78) for y in (y0, y1)); prism_ = [(math.cos(2 * PI * i / n + PI / 8 + k * 9 / N * .06), math.sin(2 * PI * i / n + PI / 8 + k * 9 / N * .06)) for i in range(n)]; up = [(math.cos(2 * PI * i / n + PI / 8 + (k + 1) * 9 / N * .06), math.sin(2 * PI * i / n + PI / 8 + (k + 1) * 9 / N * .06)) for i in range(n)]; [m.quad((prism_[(i + 1) % n][0] * r0, y0, 20 + prism_[(i + 1) % n][1] * r0), (prism_[i][0] * r0, y0, 20 + prism_[i][1] * r0), (up[i][0] * r1, y1, 20 + up[i][1] * r1), (up[(i + 1) % n][0] * r1, y1, 20 + up[(i + 1) % n][1] * r1), ['#4a70b0', '#6a90cc'][i % 2], .16 + .2 * math.exp(-k / 3), .2, both=True) for i in range(n)]
    for y in np.arange(9, 74, 6.5 if far else 3.25): r = 9 * (1 - .55 * y / 78) * .955; m.F(-r * .36, r * .36, y, y + 1.9, 20 - r - .15, WARM[int(y) % 4], .7)
    m.lathe(0, 78, 20, [(4.0, 0), (3.2, 5), (.1, 15)], 8, '#6a90cc', .3); [m.tube([(4.1 * math.cos(a), 78, 20 + 4.1 * math.sin(a)), (0, 93, 20)], (AQUA, GOLD)[i % 2], .14, WAVE, i / 8, .02) for i, a in enumerate(np.linspace(0, 2 * PI, 9)[:-1])]
    def kite(x, y, k, a, c, d, t):
        R = lambda u, v: (x + k * (u * math.cos(a) - v * math.sin(a)), y + k * (u * math.sin(a) + v * math.cos(a)), 12); q = [R(0, 3), R(2, .6), R(0, -3), R(-2, .6)]; m.tris([[q[0], q[1], q[3]], [q[1], q[2], q[3]]], c, STILL, 0, .36); m.tube(q, d, .14, close=True); m.tube([q[0], q[2]], d, .09); m.tube([q[1], q[3]], d, .09); m.tube([q[2]] + [(q[2][0] + math.sin(i * 1.2) * k, q[2][1] - i * k * .8, 12) for i in range(1, 7)], d, .10, WAVE, 0, .05); m.bulbs([q[2], t], '#ffe8c0', 1.8, .15, RUN, 0, .04)
    T = (0, 90, 20); kite(-22, 58, 2.6, .5, '#ff4a7c', PINK, T); kite(24, 50, 2.4, -.5, '#ffb030', GOLD, T); m.stage = 1; kite(-34, 42, 1.9, .3, '#30c0b0', AQUA, T); kite(36, 70, 2.2, -.8, '#8050ff', VIOLET, T); m.stage = 2; kite(-14, 84, 1.8, .9, '#50c050', LIME, T); kite(14, 104, 2.4, -.2, '#ff5030', RED, T); m.stage = 0
    m.box(0, 6.2, 5, 28, 1.0, 10, '#e8e0d0'); m.quad((-14, 6.15, 0), (14, 6.15, 0), (14, 6.15, 10), (-14, 6.15, 10), '#ffe2b0', .85); doors(m, 0, 22, far, 10, 5.6); m.word('ZEPHYR', 0, 7.4, .2, 3.6, '#f0f4ff', 'swing', BLUE, wide=24); return m


# ---- each one's tall sign at the kerb
def _plain(word, c, edge, w=None, extra=None):
    def f(m, W, H, Q): m.tube(Q, c, .10, WAVE, close=True); m.bulbs([(x * 1.13, y, z) for x, y, z in Q], '#ffe6b4', .6, .12, RUN, close=True); h = min(W * .42, (H - 5.5) / (len(word) * 1.22)); m.word(word, 0, 2.7, -.02, h, w or '#fff0dc', 'black', edge, down=True); extra and extra(m, W, H)
    return f
def _star(m, W, H): [m.tube([(0, H + 3, 0), (3.6 * math.cos(a) * q, H + 3 + 3.6 * math.sin(a) * q, 0)], GOLD, .10, RUN, i / 12, 0) for i, (a, q) in enumerate((k * PI / 6, 1 if k % 2 == 0 else .55) for k in range(12))]
def _wave(m, W, H): [m.tube([(x, H + 1.2 + j + .5 * math.sin(x * 1.6 + j), 0) for x in np.linspace(-W / 2, W / 2, 14)], (AQUA, BLUE, AQUA)[j], .10, WAVE, j * .3, .1) for j in range(3)]
def _flake(m, W, H): [m.tube([(0, H + 3, 0), (3 * math.cos(a), H + 3 + 3 * math.sin(a), 0)], '#d8f4ff', .10, WAVE, i / 6, 0) or [m.tube([(1.8 * math.cos(a), H + 3 + 1.8 * math.sin(a), 0), (2.5 * math.cos(a + s * .4), H + 3 + 2.5 * math.sin(a + s * .4), 0)], '#7fd0ff', .08) for s in (-1, 1)] for i, a in enumerate(np.linspace(0, 2 * PI, 7)[:-1])]
def _gem(m, W, H): P = [(-2, 3), (2, 3), (3, 1.8), (0, -1.4), (-3, 1.8)]; m.tube([(x, H + 2 + y, 0) for x, y in P], VIOLET, .12, close=True); m.tube([(-3, H + 3.8, 0), (3, H + 3.8, 0)], PINK, .08); [m.tube([(x, H + 5, 0), (0, H + .6, 0)], PINK, .07, RUN) for x in (-2, 0, 2)]
def _note(m, W, H): m.tube([(x - .9, H + 1.6 + y, 0) for x, y, _ in ring(0, 0, 1.0, 12, 0)], GOLD, .14, close=True); m.tube([(.1, H + 1.7, 0), (.1, H + 6, 0), (2.4, H + 5, 0)], GOLD, .14)
def _kite(m, W, H): m.tube([(0, H + 6.4, 0), (2.4, H + 3.8, 0), (0, H + .6, 0), (-2.4, H + 3.8, 0)], RED, .13, close=True); m.tube([(0, H + 6.4, 0), (0, H + .6, 0)], GOLD, .08); m.tube([(2.4, H + 3.8, 0), (-2.4, H + 3.8, 0)], GOLD, .08)
def _moon(m, W, H): m.tube(arc(0, H + 3, 2.8, -1.9, 1.9, 16, 0) + arc(-1.2, H + 3, 2.9, 1.15, -1.15, 12, 0), '#ffe8b0', .12, close=True)
def _wheel(m, W, H): m.tube([(-2.6, H + 1, 0), (0, H + 5.4, 0), (2.6, H + 1, 0)], AMBER, .14); m.tube([(-1.3, H + 3.2, 0), (1.3, H + 3.2, 0)], AMBER, .1); m.bulbs(ring(0, H + 5.8, .8, 8, 0), '#ffe0a0', .5, .16)
for a, H, body, word, c, e, x in (('rocket', 23, '#1f6a70', 'COMET', AQUA, HOT, _star), ('steamer', 19, '#24406c', 'MARIGOLD', RED, RED, _moon), ('mountain', 18, '#6a3424', 'LODESTAR', AMBER, AMBER, _wheel), ('ice', 22, '#2c5c88', 'BOREAL', '#8fd8ff', '#6fc8ff', _flake), ('geode', 20, '#3c2060', 'AMETHYST', VIOLET, '#c87cff', _gem), ('oasis', 16, '#1c6068', 'COLIBRI', AQUA, AQUA, _wave), ('musicbox', 21, '#7c2040', 'CELESTA', HOT, HOT, _note), ('kites', 24, '#2c4478', 'ZEPHYR', BLUE, BLUE, _kite)): pylon('sg_' + a, 4.4, H, body, _plain(word, c, e, None, x))
