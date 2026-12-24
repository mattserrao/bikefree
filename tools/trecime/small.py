"""[trecime treatment, 24 Dec 2026] The small things of the ride: the grand hotel and the boats at Misurina, hay huts and hay on poles, the toll house, fallen blocks and needles of the towers' own rock, a gun gallery of 1915, a chapel, climbers. Our own shapes; no real names. Front −z."""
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
    Y, W, G = '#e3c27a', '#f3ead4', '#4f6a4f'; R = np.random.default_rng(5)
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


def haypoles(m):
    """Hay drying on three poles: shaggy cones, no two alike."""
    for x, z, h, k in ((-2.3, .3, 2.3, 1.), (.3, 1.5, 2.6, 1.1), (2.6, -.1, 2.1, .95)):
        tube(m, (x, -.5, z), (x, h + .45, z), .05, .04, LOGD, 5); R = np.random.default_rng(int(h * 10)); n = (13, 9, 6)[m.l]; P = [(1.0 * k, .12), (.98 * k, .7), (.72 * k, 1.35), (.42 * k, h * .86), (.05, h + .1)]
        # (armfuls of hay laid like shingles, each hanging over the one below)
        rows = (9, 5, 3)[m.l]; k2 = (15, 9, 7)[m.l]
        for q in range(rows):
            t = q / rows; y0, y1 = .10 + t * h * .98, .10 + (t + 1.45 / rows) * h * .98; r0 = k * 1.0 * (1 - t) ** .75 + .10; r1 = k * 1.0 * max(0, 1 - t - 1.2 / rows) ** .75 + .04
            for i in range(k2):
                g0 = (i + .5 * (q % 2)) / k2 * math.tau; dw = math.pi / k2 * 1.25; w = R.uniform(.92, 1.10); c = rgb(HAY) * R.uniform(.78, 1.16); f = lambda a_, r_, y_: (x + r_ * math.cos(a_), y_, z + r_ * math.sin(a_)); y2 = y0 - R.uniform(0, .13); m.quad(f(g0 + dw, r0 * w, y2), f(g0 + dw * .7, r1, y1), f(g0 - dw * .7, r1, y1), f(g0 - dw, r0 * w, y2 + R.uniform(-.06, .06)), c, both=m.l == 0)


def tollhouse(m):
    """The old toll house of the high road: a small stone house, its bar up, a lamp in the window."""
    house(6.4, 5.2, 2.9, 1.9, '#d9ccb2', '#6f6a63', front='gable', base=STONE, wins=(-1.7,), upper=((0, 3.2),), door=1.3, doorc='#5c3f2a', sign='PEDAGGIO', signc=('#f4ead2', '#5a3d2a'), shutter='#7a3b2c', chimney=1.8)(m)
    m.box(-4.4, -.3, -2.2, .34, 1.35, .34, '#c9c1b2'); tube(m, (-4.4, .95, -2.2), (-3.2, 5.9, -2.2), .07, .05, '#e9e4d8', 7); [tube(m, (-4.4 + 1.2 * t, .95 + 4.95 * t, -2.2), (-4.4 + 1.2 * (t + .1), .95 + 4.95 * (t + .1), -2.2), .075, .072, '#b2352b', 7) for t in (.1, .34, .58, .82)]


def rock(seed, a, h, b, cuts=9):
    """A block fallen from the towers: a hull of flat broken faces, yellow where it is fresh, grey where it is old, dust on its top."""
    def f(m):
        from scipy.spatial import ConvexHull, HalfspaceIntersection
        R = np.random.default_rng(seed); H = [(1, 0, 0, -a), (-1, 0, 0, -a), (0, 1, 0, -h), (0, -1, 0, -.9), (0, 0, 1, -b), (0, 0, -1, -b)]
        for i in range(cuts + 7): n = R.normal(size=3) * (1, .8, 1); n[1] = abs(n[1]) * (1 if R.uniform() < .8 else -.3); n /= np.linalg.norm(n); H.append((*n, -float(np.dot(np.abs(n), (a, h, b))) * R.uniform(.60, .80)))
        P = HalfspaceIntersection(np.array(H, float), np.array([0, h * .25, 0])).intersections; Q = ConvexHull(P); C = P.mean(0); faces = {}
        for s, eq in zip(Q.simplices, Q.equations): faces.setdefault(tuple(np.round(eq, 3)), set()).update(s)
        for eq, vs in faces.items():
            n = np.array(eq[:3]); v = P[list(vs)]; c = v.mean(0); u = v[0] - c; u /= np.linalg.norm(u) + 1e-9; w = np.cross(n, u); v = v[np.argsort(np.arctan2((v - c) @ w, (v - c) @ u))]; q = R.uniform(); base = rgb('#d6c7ab') if n[1] > .6 else rgb('#cdb48c') * (1 - q) + rgb('#a9a094') * q; base = base * R.uniform(.92, 1.06); k = (3, 1, 0)[m.l]
            # (level beds and upright cracks run through the whole block: each face is cut along them and the pieces stand a hand's breadth in or out)
            if m.l == 2: [tri(m, c, p0, p1, base) for p0, p1 in zip(v, np.roll(v, -1, 0))]; continue
            e1, e2 = (u, w); X = np.c_[(v - c) @ e1, (v - c) @ e2]; polys = [v]
            for ax, step_, ph in ((np.array([.12, 1., .07]), h / (4 if m.l == 0 else 2), .3), (np.array([1., .06, .35]), a / (1.7 if m.l == 0 else 1.), .55)):
                new = []
                for p in polys:
                    d = p @ ax / step_ + ph
                    for q0 in range(int(math.floor(d.min())), int(math.floor(d.max())) + 1):
                        r_ = p
                        for sg, lim in ((1, q0), (-1, -(q0 + 1))):
                            o, D = [], (r_ @ ax / step_ + ph) * sg - lim
                            for A_, B_, da, db in zip(r_, np.roll(r_, -1, 0), D, np.roll(D, -1)):
                                if da >= 0: o.append(A_)
                                if (da >= 0) != (db >= 0): o.append(A_ + (B_ - A_) * da / (da - db))
                            r_ = np.array(o)
                            if len(r_) < 3: break
                        if len(r_) >= 3: new.append(r_)
                polys = new
            for p in polys:
                k0 = p.mean(0); bed = math.floor(float(k0 @ np.array([.12, 1., .07])) / (h / 4) + .3); rs = np.random.default_rng(seed * 100 + bed * 7 + int(abs(k0[0]) * 3)); off = n * rs.uniform(-.22, .05) * a / 4; g = base * (1 + .11 * math.sin(bed * 2.4)) * rs.uniform(.93, 1.06); s_ = .985; top = [k0 + (x - k0) * s_ + off for x in p]
                [tri(m, top[0], b0, b1, g) for b0, b1 in zip(top[1:], top[2:])]
                for b0, b1, t0, t1 in zip(p, np.roll(p, -1, 0), top, top[1:] + top[:1]): lo = n * -.30 * a / 4; tri(m, t0, b0 + lo, b1 + lo, base * .74); tri(m, t0, b1 + lo, t1, base * .74)
        if m.l < 2: [blob(m, *(P[i] * (1.0, 0, 1.0) + np.array([R.uniform(-.5, .5), .05, R.uniform(-.5, .5)])), .55 * R.uniform(.6, 1.2), .4, .5, '#bdb09a', 6, 4, R.uniform(0, 3), .05, i, .1) for i in range(0, len(P), 4)]
    return f


def climbers(m):
    """The big block at the last bends, where climbers train: two on the rope, one below who holds it, mats and packs at its foot."""
    rock(77, 5.2, 9.4, 4.2, 6)(m)
    def man(x, y, z, shirt, helm, arms):
        blob(m, x, y + 1.05, z, .21, .33, .15, shirt, 9, 6); m.ball(x, y + 1.62, z, .15, helm, 9); m.ball(x, y + 1.53, z - .05, .11, '#d9a57e', 7); [tube(m, (x + s * .1, y + .8, z), (x + s * (.16 + .1 * (s > 0)), y + .02 + .22 * (s > 0), z + .05), .08, .06, '#3c4654', 6) for s in (-1, 1)]
        [tube(m, (x + s * .2, y + 1.28, z), (x + s * .32, y + 1.28 + a, z + .08), .055, .045, shirt, 6) for s, a in zip((-1, 1), arms)]
    man(-1.2, 5.2, -4.05, '#c63b2f', '#e9e4d8', (.62, .35)); man(1.5, 2.4, -4.3, '#2f7f95', '#e5b22f', (.3, .6)); man(.4, 0, -7.2, '#e0a52c', '#c9372c', (.5, .35)); tube(m, (-1.2, 6.2, -4.2), (-.6, 9.2, -3.2), .02, .02, '#e04f8a', 4); tube(m, (.4, 1.3, -7.2), (-1.2, 6.1, -4.3), .02, .02, '#e04f8a', 4); pack(m, 2.8, -6.6, '#5a7f4a'); pack(m, 3.5, -6.3, '#a8372b'); m.box(-1, 0, -5.6, 2.2, .16, 1.4, '#44506a')


def gallery(m):
    """A gallery cut in the rock by soldiers of 1915: a timbered mouth, a second opening for a gun, sandbags, rails for a barrow, a lamp inside."""
    R = np.random.default_rng(19); n = (12, 8, 5)[m.l]; X = np.linspace(-8, 8, n + 1); ht = lambda x: 5.6 - 3.8 * (abs(x) / 8) ** 2.2
    P = {(i, j): (x, -1 + (ht(x) + 1) * j / 4 + (R.uniform(-.3, .3) if 0 < j else 0), 1.1 * (j / 4) ** 1.6 + (abs(x) / 8) ** 2 * 1.8 + R.uniform(-.35, .35) * (abs(x) > 2.2)) for i, x in enumerate(X) for j in range(5)}
    for i in range(n):
        for j in range(4):
            if abs((X[i] + X[i + 1]) / 2) < 1.35 and j < 3 and m.l == 0: continue
            a, b, c, d = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]; g = rgb('#bba98c') * R.uniform(.88, 1.08); tri(m, a, b, c, g); tri(m, a, c, d, g)
        a, b = P[i, 4], P[i + 1, 4]; g = rgb('#c9bea9') * R.uniform(.9, 1.05); m.quad(a, (a[0], a[1] + .3, 6), (b[0], b[1] + .3, 6), b, g, both=True)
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


def camp(m):
    """Fans who came up last night: four tents, a line of flags, a stove."""
    for x, z, y, c in ((-4.2, .5, .4, '#d8492f'), (.2, 2.8, -.3, '#e9b93a'), (4.2, .2, .9, '#3f86a8'), (7.6, 3.4, .1, '#5f8f4a')): tent(m, x, z, y, c)
    for x in (-5.5, 6.2): tube(m, (x, -.4, -2), (x, 2.5, -2), .05, .04, LOGD, 6)
    n = 12
    for i in range(n): t0, t1 = i / n, (i + 1) / n; f = lambda t: (-5.5 + 11.7 * t, 2.4 - 1.6 * t * (1 - t), -2); a, b = f(t0), f(t1); m.quad(a, b, ((a[0] + b[0]) / 2, a[1] - .42, -2), ((a[0] + b[0]) / 2, a[1] - .42, -2), ('#2f8a4e', '#efe9dc', '#c5332c')[i % 3], both=True)
    pack(m, -2.2, -1.2, '#c9a233'); pack(m, 2.6, -1.4, '#a8372b')


KIT = {'tc_hotel': hotel, 'tc_rimessa': boathouse, 'tc_barca': boat('#a5382c', CREAM), 'tc_barcab': boat('#2f6f8a', CREAM), 'tc_barcac': boat('#e0b23a', '#5a3d2a'), 'tc_fienile': hayhut(6.2, 4.6, 2.5, 3), 'tc_fienileb': hayhut(4.6, 4.0, 2.2, 8, False), 'tc_covoni': haypoles, 'tc_casello': tollhouse,
       'tc_scalatori': climbers, 'tc_galleria': gallery, 'tc_cappella': chapel, 'tc_cavalletto': easel, 'tc_segnavia': signpost, 'tc_legna': logs, 'tc_tende': camp}
