"""[trecime treatment, 24 Dec 2026] The small things of the ride: the grand hotel and the boats at Misurina, hay huts and hay on poles, the toll house, a gun gallery of 1915, a chapel, climbers' ropes. Our own shapes; no real names. Front −z."""
import math
import numpy as np
from silverton.kit import rgb
from paine.kit import blob, tube
from chalten.houses import letters, window, gable, house
from chalten.small import tent, pack, coil
LOG, LOGD, PLANK, ROOF, STONE, HAY, CREAM, PANE = '#6d543c', '#57422f', '#8b6e4e', '#6f6a63', '#9c958a', '#9c8a55', '#efe6d2', '#f3cf96'


def tri(m, a, b, c, col):
    a, b, c = (np.array(q, float) for q in (a, b, c)); n = np.cross(b - a, c - a); L = np.linalg.norm(n)
    if L > 1e-6: m.add([a, b, c], [n / L] * 3, col, [0, 1, 2])


def hotel(m):
    """The old grand hotel on the lake: long, yellow, five storeys, a higher middle under its own gable, green shutters, wooden balconies, half its windows lit."""
    Y, W, G = '#d8bb84', '#f1e8d3', '#3f5f49'; R = np.random.default_rng(5)
    for x, w, h, d in ((-15.5, 17, 15.2, 14), (15.5, 17, 15.2, 14), (0, 15, 18.4, 15.4)):
        z = 7.6 if x else 7.0; m.box(x, -2.5, z, w + .3, 4.4, d + .3, STONE); m.box(x, 1.9, z, w, h - 1.9, d, Y); m.box(x, h, z, w + .8, .35, d + .8, W); f = z - d / 2
        for y in (1.75, 5.0): m.box(x, y, z, w + .25, .28, d + .25, W)
        for s in (-1, 1): m.roof(x - w / 2 - .5, x + w / 2 + .5, z + s * (d / 2 + .5), z, h + .3, h + 4.6, ROOF, .9)
        for s in ((-1,) if x < 0 else (1,) if x > 0 else (-1, 1)): m.quad((x + s * w / 2, h, z - d / 2), (x + s * w / 2, h, z + d / 2), (x + s * w / 2, h + 4.4, z), (x + s * w / 2, h + 4.4, z), Y, both=True)
        n = 6 if x else 5
        for k in range(5 if x else 6):
            y = 2.35 + k * 3.05
            if y + 1.7 > h: break
            for i in range(n):
                a = x + (i - (n - 1) / 2) * w / n; lit = R.uniform() < .5; m.box(a, y, f - .03, 1.05, 1.62, .08, PANE if lit else '#4a5358', glow=.55 if lit else 0)
                if m.l < 2: m.box(a, y - .12, f - .08, 1.4, .12, .16, W); [m.box(a + s * .78, y - .02, f - .06, .46, 1.68, .07, G) for s in (-1, 1)]
                if m.l < 1: m.box(a, y, f - .09, .06, 1.62, .04, W); m.box(a, y + .95, f - .09, 1.05, .06, .04, W)
            if m.l < 2 and k in (1, 2, 3): m.box(x, y - .34, f - .62, w * (.92 if x else .6), .12, 1.15, PLANK); m.box(x, y + .62, f - 1.16, w * (.92 if x else .6), .09, .09, LOG); q = w * (.92 if x else .6); [m.box(x - q / 2 + q * (i + .5) / 22, y - .24, f - 1.16, .11, .86, .05, PLANK) for i in range(0, 22, 1 + m.l)]
        if x and m.l < 2:      # (its end walls)
            s = 1 if x > 0 else -1
            m.box(x + s * (w / 2 + .05), 1.9, z, .1, .5, d + .1, W); m.quad((x + s * (w / 2 + .09), h, z - d / 2), (x + s * (w / 2 + .09), h, z + d / 2), (x + s * (w / 2 + .09), h + 4.4, z), (x + s * (w / 2 + .09), h + 4.4, z), LOG, both=True)
            for k in (1, 2, 3): y = 2.0 + k * 3.05; m.box(x + s * (w / 2 + .6), y, z, 1.15, .12, d * .86, PLANK); m.box(x + s * (w / 2 + 1.15), y + .95, z, .09, .09, d * .86, LOG); [m.box(x + s * (w / 2 + 1.15), y + .1, z - d * .42 + d * .84 * q / 21, .05, .86, .11, PLANK) for q in range(0, 22, 1 + m.l)]
            for k in range(4):
                for j in (-1, 0, 1): lit = R.uniform() < .4; y, q = 2.35 + k * 3.05, z + j * d * .29; m.box(x + s * (w / 2 + .03), y, q, .08, 1.62, 1.05, PANE if lit else '#4a5358', glow=.55 if lit else 0); m.box(x + s * (w / 2 + .08), y - .12, q, .16, .12, 1.4, W); [m.box(x + s * (w / 2 + .06), y - .02, q + e * .78, .07, 1.68, .46, G) for e in (-1, 1)]
        for i in (-1, 1): m.box(x + i * w * .28, h + 1.2, z - d * .30, 1.7, 1.7, 1.4, Y); m.box(x + i * w * .28, h + 1.5, z - d * .30 - .74, .9, 1.1, .06, PANE, glow=.5); m.box(x + i * w * .28, h + 2.9, z - d * .30, 2.1, .14, 1.9, ROOF)
    m.box(0, 0, -2.6, 9, .35, 5, STONE); [m.box(x, .35, -4.7, .28, 3.0, .28, W) for x in (-4, -1.4, 1.4, 4)]; m.box(0, 3.35, -2.5, 9.6, .3, 5.4, W); m.box(0, .4, -.75, 2.2, 2.6, .1, PANE, glow=.7); letters(m, 'GRAND HOTEL', 0, 3.95, -5.1, .75, '#7a5a2c')


def boathouse(m):
    """A plank boathouse on posts over the water, its doors open on a lantern, a landing stage before it."""
    for x in (-3, 3):
        for z in (.4, 4, 7.6): tube(m, (x, -3, z), (x, .3, z), .16, .15, LOGD, 7)
    m.box(0, .2, 4, 7, .22, 8.2, PLANK); [m.box(s * 3.2, .4, 4, .16, 2.7, 7.6, LOG) for s in (-1, 1)]; m.box(0, .4, 7.8, 6.5, 2.7, .16, LOG); [m.box(s * 2.3, .4, .2, 1.9, 2.7, .14, LOG) for s in (-1, 1)]; m.box(0, .45, 7.6, 2.6, 2.3, .06, PANE, glow=.6)
    for s in (-1, 1): gable(m, 0, 0, 1, 0, .1, .1, LOG, s) if 0 else m.quad((-3.3, 3.1, .2 if s < 0 else 7.8), (3.3, 3.1, .2 if s < 0 else 7.8), (0, 5.0, .2 if s < 0 else 7.8), (0, 5.0, .2 if s < 0 else 7.8), LOG, both=True)
    for s in (-1, 1): m.quad((s * 3.9, 2.85, -.6), (0, 5.2, -.6), (0, 5.2, 8.5), (s * 3.9, 2.85, 8.5), ROOF, both=True)
    m.box(0, .12, -5, 2.0, .16, 10, PLANK); [tube(m, (x, -3, z), (x, .9 if z < -6 else .2, z), .1, .1, LOGD, 6) for x in (-.95, .95) for z in (-9.6, -5, -.8)]; letters(m, 'BARCHE', 0, 3.3, .08, .5, CREAM, LOGD)


def boat(col, col2):
    """A rowing boat, 4.4 m, its oars shipped."""
    def f(m):
        n = (12, 8, 5)[m.l]; X = np.linspace(-2.2, 2.2, n + 1); w = lambda x: .72 * max(.02, 1 - abs(x / 2.25) ** 2.6); keel = lambda x: -.22 + .20 * abs(x / 2.2) ** 3; rim = lambda x: .34 + .16 * abs(x / 2.2) ** 2.4
        for a, b in zip(X, X[1:]):
            for s in (-1, 1): m.quad((s * w(a), rim(a), a), (s * w(b), rim(b), b), (s * w(b) * .5, keel(b), b), (s * w(a) * .5, keel(a), a), col, both=True); m.quad((s * w(a), rim(a), a), (s * w(b), rim(b), b), (s * (w(b) + .05), rim(b) + .05, b), (s * (w(a) + .05), rim(a) + .05, a), col2, both=True)
            m.quad((-w(a) * .5, keel(a) + .05, a), (-w(b) * .5, keel(b) + .05, b), (w(b) * .5, keel(b) + .05, b), (w(a) * .5, keel(a) + .05, a), PLANK, both=True)
        for z in (-1.1, .1, 1.2): m.box(0, .14, z, 1.15, .06, .28, PLANK)
        if m.l < 2: [tube(m, (s * .35, .30, -1.6), (s * .55, .36, 1.1), .03, .025, '#c9ad7c', 5) for s in (-1, 1)]
    return f


def hayhut(L, D, H, seed, hay=True):
    """A hut for hay: round logs with air between them, a stone foot, a shingle roof with stones on it, hay in its door."""
    def f(m):
        R = np.random.default_rng(seed); m.box(0, -1.2, D / 2, L + .1, 1.6, D + .1, STONE); n = (round(H / .27), 5, 3)[m.l]; g = H / n
        for i in range(n):
            y = .4 + g * (i + .5); c = rgb(LOG) * R.uniform(.82, 1.14); r = g * .46
            for z in (0, D):
                if z == 0 and y < 2.1: [tube(m, (s * (L / 2 + .3), y, z), (s * .85, y, z), r, r, c, (7, 5, 4)[m.l]) for s in (-1, 1)]
                else: tube(m, (-L / 2 - .3, y, z), (L / 2 + .3, y, z), r, r, c, (7, 5, 4)[m.l])
            [tube(m, (s * L / 2, y + g * .3, -.3), (s * L / 2, y + g * .3, D + .3), r, r, c * .94, (7, 5, 4)[m.l]) for s in (-1, 1)]
        m.box(0, .4, .5, L - .3, H * .9, .1, '#3a2c20'); hay and blob(m, 0, 1.15, .1, .82, .75, .5, HAY, 10, 6, 0, .10, seed, .12); T = .4 + H; rise = D * .30
        for s in (-1, 1): m.quad((s * L / 2, T, 0), (s * L / 2, T, D), (s * L / 2, T + rise, D / 2), (s * L / 2, T + rise, D / 2), LOGD, both=True)
        for s, z in ((-1, -.9), (1, D + .9)): m.roof(-L / 2 - .8, L / 2 + .8, z, D / 2, T - .25, T + rise + .1, '#7c7468' if s < 0 else '#6e675d', .5)
        if m.l < 2: [blob(m, x, T + .28 + .5 * rise * q, D * .5 * q - .35, .2, .14, .17, STONE, 6, 4) for x in np.linspace(-L / 2, L / 2, 5) for q in (.12,)]
    return f


def haypole(h, k):
    """Hay drying on a pole: a shaggy cone. Each stands on ground of its own, so that a group of them can stand on a slope."""
    def f(m):
        x = z = 0.
        tube(m, (x, -.5, z), (x, h + .45, z), .05, .04, LOGD, 5); R = np.random.default_rng(int(h * 10)); n = (13, 9, 6)[m.l]; P = [(1.0 * k, .12), (.98 * k, .7), (.72 * k, 1.35), (.42 * k, h * .86), (.05, h + .1)]
        # (armfuls of hay laid like shingles, each hanging over the one below)
        rows = (12, 7, 4)[m.l]; k2 = (20, 12, 8)[m.l]
        for q in range(rows):
            t = q / rows; y0, y1 = .10 + t * h * .98, .10 + (t + 1.45 / rows) * h * .98; bell = lambda q: k * 1.05 * max(0, 1 - max(0, q) ** 2.3) ** .62; r0 = bell(t) + .10; r1 = bell(min(1, t + 1.35 / rows)) + .05
            for i in range(k2):
                g0 = (i + .5 * (q % 2)) / k2 * math.tau; dw = math.pi / k2 * 1.25; w = R.uniform(.92, 1.10); c = rgb(HAY) * R.uniform(.66, 1.22); f = lambda a_, r_, y_: (x + r_ * math.cos(a_), y_, z + r_ * math.sin(a_)); y2 = y0 - R.uniform(0, .13); m.quad(f(g0 + dw, r0 * w, y2), f(g0 + dw * .7, r1, y1), f(g0 - dw * .7, r1, y1), f(g0 - dw, r0 * w, y2 + R.uniform(-.06, .06)), c, both=m.l == 0)
    return f


def sawmill(m):
    """An old water-driven sawmill in the wood: a long log shed open to the road, a trunk on its carriage, lamps, stacks of pale planks, a wheel under its wooden flume."""
    L, D, H = 15, 8, 4.4; m.box(0, -2.2, D / 2, L + .4, 2.4, D + .4, STONE); [tube(m, (x, 0, .2), (x, H, .2), .19, .17, LOG, 8) for x in (-7.3, -2.6, 2.6, 7.3)]; n = (13, 6, 3)[m.l]
    for i in range(n): y = .25 + (H - .3) * (i + .5) / n; r = (H - .3) / n * .48; tube(m, (-L / 2, y, D), (L / 2, y, D), r, r, LOGD, (7, 5, 4)[m.l]); [tube(m, (s * L / 2, y, 0), (s * L / 2, y, D), r, r, LOG, (7, 5, 4)[m.l]) for s in (-1, 1)]
    m.box(0, .15, D / 2, L - .4, .12, D - .4, PLANK); m.box(0, .3, D - .35, L - 1, H - .6, .08, '#c9975a', glow=.35)
    for s, z in ((-1, -1.3), (1, D + 1.1)): m.roof(-L / 2 - 1, L / 2 + 1, z, D / 2, H - .35, H + 3.1, '#7c7468' if s < 0 else '#6e675d', .5)
    for s in (-1, 1): m.quad((s * L / 2, H, 0), (s * L / 2, H, D), (s * L / 2, H + 2.9, D / 2), (s * L / 2, H + 2.9, D / 2), PLANK, both=True)
    tube(m, (-5.4, 1.25, 2.6), (1.4, 1.25, 2.6), .42, .36, '#7d5a3f', 11); m.lathe(1.42, 1.25, 2.6, [(.001, 0), (.36, .01)], 11, '#d8b07a', axis=(1, 0, 0)); [m.box(x, .27, 2.6, .3, .6, 1.5, LOGD) for x in (-4.6, -1.6, 1.0)]; m.box(2.2, .3, 2.6, .12, 3.2, 1.9, '#5b6064'); [m.box(x, 3.3, 1.2, .26, .34, .26, PANE, glow=1.) for x in (-4.6, 0, 4.6)]
    for x, z, k in ((-10.2, 1.6, 7), (-10.4, 4.6, 5), (4.9, -3.4, 5)): [m.box(x, i * .24 - .2, z, 3.6, .17, 1.5, rgb('#cfae7c') * (1 - .05 * (i % 3)), yaw=.03 * i) for i in range(k)]
    # the wheel on its right side, the flume that feeds it
    x, y, z, r = L / 2 + 1.1, .6, 3.6, 2.5; N = (20, 12, 8)[m.l]; ring = lambda R_, X: [(X, y + R_ * math.sin(a), z + R_ * math.cos(a)) for a in np.linspace(0, math.tau, N, endpoint=False)]
    for X in (x - .5, x + .5):
        A, B = ring(r, X), ring(r - .34, X); [m.quad(A[i], A[(i + 1) % N], B[(i + 1) % N], B[i], LOG, both=True) for i in range(N)]
        [tube(m, (X, y, z), B[i], .07, .06, LOGD, 5) for i in range(0, N, max(1, N // 6))]
    A, B = ring(r + .04, x - .5), ring(r + .04, x + .5); C, D2 = ring(r - .42, x - .5), ring(r - .42, x + .5); [m.quad(A[i], B[i], D2[i], C[i], PLANK, both=True) for i in range(N)]; tube(m, (x - 1.2, y, z), (x + .8, y, z), .2, .2, LOGD, 8)
    top = y + r + .35; m.box(x, top, z + 5.2, 1.1, .1, 11, PLANK); [m.box(x + s * .52, top, z + 5.2, .08, .42, 11, LOG) for s in (-1, 1)]; m.box(x, top + .16, z + 5.2, .95, .05, 10.9, '#a8cbd0', gloss=.6); m.box(x, y + .2, z - .45, .8, r + .2, .10, '#d6e8ea', gloss=.5); [tube(m, (x + s * .5, -2.5, q), (x + s * .3, top, q), .1, .09, LOGD, 6) for s in (-1, 1) for q in (z + 4, z + 8, z + 10.4)]


def tollhouse(m):
    """The old toll house of the high road: a small stone house, its bar up, a lamp in the window."""
    house(6.4, 5.2, 2.9, 1.9, '#d9ccb2', '#6f6a63', front='gable', base=STONE, wins=(-1.7,), upper=((0, 3.2),), door=1.3, doorc='#5c3f2a', sign='PEDAGGIO', signc=('#f4ead2', '#5a3d2a'), shutter='#7a3b2c', chimney=1.8)(m)
    m.box(-4.4, -.3, -2.2, .34, 1.35, .34, '#c9c1b2'); tube(m, (-4.4, .95, -2.2), (-3.2, 5.9, -2.2), .07, .05, '#e9e4d8', 7); [tube(m, (-4.4 + 1.2 * t, .95 + 4.95 * t, -2.2), (-4.4 + 1.2 * (t + .1), .95 + 4.95 * (t + .1), -2.2), .075, .072, '#b2352b', 7) for t in (.1, .34, .58, .82)]


def banner(m):
    """A cloth the fans have put up on larch posts: the towers in their evening colour, a cheer."""
    for x in (-7, 0, 7): tube(m, (x, -1, .12), (x, 6.4, .12), .13, .10, LOG, 7)
    n = 14 if m.l == 0 else 6
    for i in range(n): a, b = -7.2 + 14.4 * i / n, -7.2 + 14.4 * (i + 1) / n; g = lambda x: .10 * math.sin(x * 1.9); m.quad((b, 1.0, g(b)), (b, 6.0, g(b)), (a, 6.0, g(a)), (a, 1.0, g(a)), '#f1ead8', both=True)
    for y, c in ((1.0, '#2f8a4e'), (5.62, '#c5332c')): m.box(0, y, -.13, 14.5, .38, .05, c)
    for x, w, h in ((5.4, .5, 1.5), (4.3, 1.0, 2.4), (3.0, 1.1, 2.1)): m.box(x, 1.9, -.16, w, h, .05, '#e0785a')
    letters(m, 'TUTTI SU!', -1.9, 2.5, -.2, 1.5, '#2b3f6b')


def ropes(m):
    """Climbers' things at the foot of the rock: a mat, two ropes, three rucksacks, helmets."""
    m.box(0, -.02, 0, 2.6, .10, 1.7, '#44506a'); coil(m, -.5, .16, -.2, '#e04f8a', .34); coil(m, .5, .16, .2, '#4fae8a', .34); pack(m, -1.8, .3, '#5a7f4a'); pack(m, 1.75, .1, '#a8372b'); pack(m, 2.25, .6, '#c9a233'); [m.ball(x, .22, z, .15, c, 9) for x, z, c in ((0, -.55, '#e9e4d8'), (.45, -.6, '#e5b22f'))]


def gallery(m):
    """A gallery cut in the rock by soldiers of 1915: a timbered mouth, a second opening for a gun, sandbags, rails for a barrow, a lamp inside."""
    R = np.random.default_rng(19); n = (12, 8, 5)[m.l]; X = np.linspace(-8, 8, n + 1); ht = lambda x: 5.6 - 3.8 * (abs(x) / 8) ** 2.2
    P = {(i, j): (x, -1 + (ht(x) + 1) * j / 4 + (R.uniform(-.3, .3) if 0 < j else 0), 1.1 * (j / 4) ** 1.6 + (abs(x) / 8) ** 2 * 1.8 + R.uniform(-.35, .35) * (abs(x) > 2.2)) for i, x in enumerate(X) for j in range(5)}
    for i in range(n):
        for j in range(4):
            if abs((X[i] + X[i + 1]) / 2) < 1.35 and j < 3 and m.l == 0: continue
            a, b, c, d = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]; g = rgb('#8f7f68') * R.uniform(.82, 1.12); tri(m, a, b, c, g); tri(m, a, c, d, g)
        a, b = P[i, 4], P[i + 1, 4]; g = rgb('#857a62') * R.uniform(.88, 1.08); m.quad(a, (a[0], a[1] + .3, 6), (b[0], b[1] + .3, 6), b, g, both=True)
    m.box(0, -.6, 2.4, 3.4, 3.8, .2, '#2a231c'); [m.box(s * 1.15, -.4, -.25, .28, 2.95, .3, LOG) for s in (-1, 1)]; m.box(0, 2.45, -.28, 3.0, .32, .36, LOGD); m.box(0, .02, 1.0, 1.9, .06, 3.2, '#4b4035'); m.box(0, .3, 2.25, 1.3, 1.5, .06, PANE, glow=.75); [m.box(s * .32, .05, -.6, .06, .07, 4.4, '#6b4a38') for s in (-1, 1)]
    for r, k in ((0, 7), (1, 6)): [blob(m, 2.1 + i * .62 + .3 * r, .15 + r * .27, -.9, .34, .16, .22, '#a4977a', 7, 5) for i in range(k - m.l * 2)]
    m.box(-3.4, .2, -.6, 2.3, 1.15, .08, '#5a4636'); letters(m, '1915', -3.4, .52, -.66, .5, CREAM)


def chapel(m):
    """A small stone chapel under the towers, a bell in its gable, candles inside."""
    house(4.6, 6.4, 3.2, 2.7, '#b7ab97', '#6b655d', front='gable', base=STONE, door=0., doorc='#5c3f2a')(m); m.box(0, .3, -.06, 1.25, 2.2, .08, PANE, glow=.8); m.box(0, 5.9, .35, 1.3, .2, .8, STONE); [m.box(s * .5, 6.1, .35, .22, 1.2, .5, '#b7ab97') for s in (-1, 1)]; m.box(0, 7.3, .35, 1.6, .2, .9, ROOF); m.lathe(0, 6.45, .35, [(.27, 0), (.2, .22), (.13, .45), (.02, .52)], 9, '#a88a4a'); m.box(0, 7.5, .35, .08, .95, .08, LOGD); m.box(0, 8.05, .35, .5, .08, .08, LOGD); m.box(0, -.3, -1.3, 2.4, .5, 1.6, STONE)


def easel(m):
    """A painter's easel by the small lake: the towers half done on the canvas, a stool, a box of colours."""
    for a, b in (((-.45, 0, -.1), (0, 1.75, .1)), ((.45, 0, -.1), (0, 1.75, .1)), ((0, 0, .75), (0, 1.75, .1))): tube(m, a, b, .025, .02, LOG, 5)
    m.box(0, .85, -.02, 1.0, .72, .04, '#eef0ea'); m.box(0, .87, -.045, .96, .34, .02, '#7f9a6a'); m.box(0, 1.2, -.045, .96, .35, .02, '#9fb9cf'); [m.box(x, 1.12, -.06, w, h, .02, '#d8a27a') for x, w, h in ((-.24, .09, .2), (0, .16, .32), (.24, .17, .29))]; m.box(.1, .42, -1.0, .4, .05, .36, PLANK); [m.box(.1 + s * .15, 0, -1.0 + t * .13, .04, .43, .04, LOGD) for s in (-1, 1) for t in (-1, 1)]; m.box(.75, .0, -.6, .42, .14, .3, '#7a3b28')


def signpost(m):
    """Red-and-white path signs on a larch post, a heap of stones at its foot."""
    tube(m, (0, -.5, 0), (.03, 2.7, 0), .08, .07, LOG, 7)
    for y, s, L, w in ((2.35, 1, 1.25, 'RIFUGIO'), (2.02, -1, 1.1, 'FORCELLA'), (1.69, 1, 1.0, 'LAGO')): x = s * L / 2; m.box(x, y, -.1, L, .25, .04, '#e7dcc2'); m.quad((s * L, y, -.1), (s * L, y + .25, -.1), (s * (L + .18), y + .125, -.1), (s * (L + .18), y + .125, -.1), '#b2352b', both=True); letters(m, w, x, y + .06, -.13, .13, '#3a2c20')
    [blob(m, .35 * math.cos(a), .02, .35 * math.sin(a), .26, .18, .22, STONE, 6, 4, a) for a in np.linspace(0, 5.2, 5)]


def logs(m):
    """Larch trunks stacked beside the road, held by two stakes."""
    R = np.random.default_rng(2)
    for r, k in enumerate((6, 5, 4, 3)):
        for i in range(k): x, y = (i - (k - 1) / 2) * .46, .22 + r * .39; d = R.uniform(-.25, .25); tube(m, (d - 2.6, y, x), (d + 2.6, y, x), .22, .20, rgb('#7d5a3f') * R.uniform(.85, 1.1), (9, 6, 5)[m.l]); m.l < 2 and [m.lathe(d + s * 2.61, y, x, [(.001, 0), (.2, .005)], 9, '#cfa672', axis=(s, 0, 0)) for s in (-1, 1)]
    [tube(m, (x, -.5, s * 1.45), (x, 1.5, s * 1.35), .06, .05, LOGD, 5) for x in (-1.7, 1.7) for s in (-1, 1)]


def onetent(col, bag):
    """One small tent of the fans who came up last night, a rucksack before it."""
    def f(m): m.box(0, -1.0, 0, 3.0, 1.0, 2.2, '#5a563e', yaw=.3); tent(m, 0, 0, .3, col); pack(m, 1.7, -1.5, bag)
    return f


KIT = {'tc_hotel': hotel, 'tc_rimessa': boathouse, 'tc_barca': boat('#a5382c', CREAM), 'tc_barcab': boat('#2f6f8a', CREAM), 'tc_barcac': boat('#e0b23a', '#5a3d2a'), 'tc_fienile': hayhut(6.2, 4.6, 2.5, 3), 'tc_fienileb': hayhut(4.6, 4.0, 2.2, 8, False), 'tc_covone': haypole(2.4, 1.05), 'tc_covoneb': haypole(2.0, .92), 'tc_segheria': sawmill, 'tc_casello': tollhouse,
       'tc_striscione': banner, 'tc_corde': ropes, 'tc_galleria': gallery, 'tc_cappella': chapel, 'tc_cavalletto': easel, 'tc_segnavia': signpost, 'tc_legna': logs, 'tc_tenda': onetent('#d8492f', '#c9a233'), 'tc_tendab': onetent('#e9b93a', '#a8372b'), 'tc_tendac': onetent('#3f86a8', '#5a7f4a')}
