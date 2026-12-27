"""Mason's work for the town and the gods' road: columns, temples, houses, walls, braziers. Metres; a model's front is −z. Two looks and no third: mortal() honey stone, limewash, red tile, painted trim; the gods' white marble and gold (palace_kit.py)."""
import math
import numpy as np
from pittsburgh_kit import M, rgb
from olympus.palace_kit import MARBLE, WARM, SHADE, GOLD, GOLD2
HONEY, OLD, LIME, OCHRE, ROSE, TILE, TILE2, WOOD, DARK, BLUE, RED = '#d6bd8e', '#c2a877', '#efe6d4', '#dcb878', '#d59a78', '#b4583a', '#9d4830', '#6a4830', '#33291f', '#3f6f9a', '#a83f2c'
tint = lambda c, k: '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in rgb(c))


def drum(m, x, y, z, r, h, seg, col=MARBLE, cap=GOLD, base=True, order='ionic', broken=0., glow=0):
    """a column with its foot and head; broken: how much of it is gone"""
    H = h * (1 - broken); t = lambda u: r * (1 - .16 * u ** 1.5); b = .05 * h if base else 0
    if base: m.lathe(x, y, z, [(r * 1.42, 0), (r * 1.42, b * .4), (r * 1.18, b * .55), (r * 1.26, b * .8), (r * 1.02, b)], seg, col)
    n = 5 if seg > 8 else 2; m.lathe(x, y + b, z, [(t(k / n * (H - b) / h), (H - b) * k / n) for k in range(n + 1)] + ([(0.01, H - b - .001)] if broken else []), seg, col)
    if seg >= 14:      # flutes: thin dark grooves
        for k in range(0, seg, 1):
            a = (k + .5) / seg * 6.283; q = r * .10; c, s = math.cos(a), math.sin(a); u0, u1 = t(0) * 1.004, t((H - b) / h) * 1.004; m.quad((x + c * u0 - s * q, y + b * 1.1, z + s * u0 + c * q), (x + c * u0 + s * q, y + b * 1.1, z + s * u0 - c * q), (x + c * u1 + s * q * .85, y + H * .985, z + s * u1 - c * q * .85), (x + c * u1 - s * q * .85, y + H * .985, z + s * u1 + c * q * .85), tint(col, .80), both=False)
    if broken: return y + H
    k = r * .84
    if order == 'doric': m.lathe(x, y + h, z, [(k, 0), (k * 1.5, r * .5)], seg, col); m.box(x, y + h + r * .5, z, k * 3.1, r * .35, k * 3.1, cap); return y + h + r * .85
    m.lathe(x, y + h, z, [(k, 0), (k * 1.12, r * .12), (k * 1.02, r * .3), (k * 1.5, r * .75)], seg, cap, gloss=.35)
    for e in (-1, 1): m.lathe(x + e * k * 1.45, y + h + r * .55, z - k * 1.25, [(r * .44, 0), (r * .44, k * 2.5), (.001, k * 2.5 + .001)], max(6, seg // 2), cap, axis=(0, 0, 1), gloss=.35); m.lathe(x + e * k * 1.45, y + h + r * .55, z - k * 1.25, [(r * .44, 0), (.001, -.02)], max(6, seg // 2), tint(cap, .8), axis=(0, 0, 1))
    m.box(x, y + h + r * .85, z, k * 3.3, r * .25, k * 2.9, col); return y + h + r * 1.1


def roof(m, x, y, z, w, d, rise, col, far, over=.5, ridge='x', gable=None):
    """a tiled gable roof; ridge along x or z"""
    W, D = w / 2 + over, d / 2 + over
    if ridge == 'x': a, b, c, e = (x - W, y, z - D), (x + W, y, z - D), (x + W, y + rise, z), (x - W, y + rise, z); f, g = (x + W, y, z + D), (x - W, y, z + D)
    else: a, b, c, e = (x - W, y, z + D), (x - W, y, z - D), (x, y + rise, z - D), (x, y + rise, z + D); f, g = (x + W, y, z - D), (x + W, y, z + D)
    m.quad(b, a, e, c, col, both=True); (m.quad(g, f, c, e, tint(col, .95), both=True) if ridge == 'x' else m.quad(g, f, c, e, tint(col, .95), both=True))
    gc = gable or LIME
    for s in (-1, 1):
        if ridge == 'x': p = [(x + s * w / 2, y, z - d / 2), (x + s * w / 2, y, z + d / 2), (x + s * w / 2, y + rise * (d / 2) / D, z)]
        else: p = [(x - w / 2, y, z + s * d / 2), (x + w / 2, y, z + s * d / 2), (x, y + rise * (w / 2) / W, z + s * d / 2)]
        n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); out = np.array((s, 0, 0) if ridge == 'x' else (0, 0, s)); p = p if n @ out > 0 else [p[0], p[2], p[1]]; m.add(p, [out] * 3, rgb(gc), [0, 1, 2])
    if far: return
    L = w + 2 * over if ridge == 'x' else d + 2 * over; n = int(L / .42)
    for k in range(n + 1):      # the rows of round tiles
        u = -L / 2 + L * k / n
        for s in (-1, 1):
            if ridge == 'x': p, q = (x + u, y + .03, z + s * D), (x + u, y + rise + .03, z)
            else: p, q = (x + s * W, y + .03, z + u), (x, y + rise + .03, z + u)
            m.rod(p, q, .065, .065, 4, tint(col, 1.10 if k % 2 else .9))


def house(kind, far):
    """a town house of the old time: thick walls with a painted foot, few windows, a gallery on posts, a tiled roof"""
    R = np.random.default_rng(40 + kind); m = M(kind); w, d, h = [(9.6, 8, 6.2), (7.8, 8.5, 3.6), (11.2, 8, 6.4), (8.6, 9, 6.0), (10.4, 7.6, 3.8), (7.4, 8, 6.6)][kind % 6]; wall = [LIME, OCHRE, ROSE, HONEY, LIME, '#e2cfa6'][kind % 6]; trim = [RED, BLUE, RED, RED, BLUE, RED][kind % 6]; f = -d / 2; storey = 3.2
    m.box(0, 0, 0, w, h, d, wall); m.box(0, 0, 0, w + .10, .95, d + .10, trim); m.box(0, .95, 0, w + .13, .10, d + .13, tint(LIME, .96)); m.box(0, h - .30, 0, w + .10, .30, d + .10, tint(trim, 1.12))
    if h > 5: m.box(0, storey - .1, 0, w + .08, .16, d + .08, tint(wall, .82))
    roof(m, 0, h, 0, w, d, 1.7 + .2 * (kind % 3), TILE if kind % 2 else TILE2, far, .55, 'x' if kind % 6 not in (3, 5) else 'z', wall); dx = [-1.6, 1.2, 0, -.9, 2.2, .8][kind % 6]
    m.box(dx, 0, f - .04, 1.75, 2.55, .16, tint(HONEY, .92)); m.box(dx, 0, f - .10, 1.25, 2.25, .14, WOOD if kind % 2 else '#7c3a28'); m.box(dx, 2.55, f - .1, 2.1, .22, .4, tint(HONEY, 1.05))
    if not far: [m.box(dx + e * .31, .15, f - .18, .54, 1.95, .04, tint(WOOD, 1.25)) for e in (-1, 1)]; m.box(dx, 0, f - .55, 1.9, .16, .9, OLD)
    def window(x, y, back=False): z, s = (d / 2, 1) if back else (f, -1); m.box(x, y, z + s * .03, 1.02, 1.12, .10, tint(HONEY, .95)); m.box(x, y + .1, z + s * .07, .76, .92, .08, DARK, glow=.35 if not back else 0); far or [m.box(x + e * .62, y + .06, z + s * .10, .44, 1.0, .06, BLUE if trim == RED else '#7c3a28') for e in (-1, 1)]
    xs = [x for x in np.linspace(-w / 2 + 1.4, w / 2 - 1.4, 3) if abs(x - dx) > 1.6]; [window(x, 1.35) for x in xs[:2]]; [window(x, 1.4, True) for x in (-w / 4, w / 4)]
    if h > 5:
        if kind % 3 == 0:      # a gallery on wooden posts
            G = w * .92; m.box(0, storey - .05, f - .75, G, .18, 1.5, tint(WOOD, 1.1)); n = 5
            for k in range(n): x = -G / 2 + .1 + (G - .2) * k / (n - 1); m.box(x, storey, f - 1.42, .14, 2.45, .14, WOOD); k in (0, n - 1) and m.box(x, 0, f - 1.42, .18, storey, .18, WOOD)
            m.box(0, storey + .92, f - 1.42, G, .10, .10, WOOD); far or [m.box(-G / 2 + .3 * k, storey + .12, f - 1.42, .05, .8, .05, tint(WOOD, 1.2)) for k in range(1, int(G / .3))]; m.quad((-G / 2 - .2, storey + 2.45, f - 1.8), (-G / 2 - .2, storey + 3.0, f), (G / 2 + .2, storey + 3.0, f), (G / 2 + .2, storey + 2.45, f - 1.8), TILE, both=True); [m.box(x, storey, f - .02, 1.1, 2.1, .1, DARK, glow=.3) for x in (-w / 4, w / 4)]
        else: [window(x, storey + .85) for x in np.linspace(-w / 2 + 1.4, w / 2 - 1.4, 3)]; [window(x, storey + .9, True) for x in (-w / 4, w / 4)]
    for s in (-1, 1): m.box(s * (w / 2 + .02), h - 2.0, .6, .1, .9, .7, DARK); m.box(s * (w / 2 + .01), 1.5, -1.2, .1, .8, .6, DARK)
    if not far:      # pots by the door
        for k, x in enumerate((dx + 1.45, dx - 1.5)): amphora(m, x, 0, f - .6, .85 + .15 * k, ['#b5683f', '#c98a55'][k])
    return m.shade(2.2, .80)


def amphora(m, x, y, z, k, col='#b5683f', seg=9): m.lathe(x, y, z, [(.10 * k, 0), (.13 * k, .06 * k), (.33 * k, .46 * k), (.36 * k, .66 * k), (.24 * k, .92 * k), (.11 * k, 1.02 * k), (.10 * k, 1.16 * k), (.16 * k, 1.24 * k), (.09 * k, 1.22 * k)], seg, col); m.lathe(x, y + .60 * k, z, [(.362 * k, 0), (.355 * k, .08 * k)], seg, '#3a2a20')


def stoa(far, n=7, two=False):
    """an open hall along the street: a row of columns, a painted back wall, a red roof, goods in the shade"""
    m = M(60); L = n * 3.0; seg = 14 if not far else 6; m.box(0, 0, 0, L + 1, .42, 6.6, OLD); m.box(0, 0, -3.5, L + 1, .21, .6, OLD); m.box(0, .42, 2.8, L, 4.2, .5, OCHRE); m.box(0, .42, 2.52, L - .2, 1.3, .08, RED); m.box(0, 1.72, 2.50, L - .2, .12, .10, LIME); [m.box(e * (L / 2 - .2), .42, .3, .5, 4.2, 5.4, OCHRE) for e in (-1, 1)]
    for k in range(n + 1): x = -L / 2 + L * k / n; drum(m, x * .985, .42, -2.7, .30, 3.5, seg, LIME, RED if k % 2 else BLUE, order='doric'); far or m.lathe(x * .985, .42, -2.7, [(.315, 0), (.305, 1.1)], seg, RED)
    m.box(0, 4.30, -2.7, L + .8, .45, .85, LIME); far or [m.box(-L / 2 + .5 * k, 4.40, -3.15, .24, .25, .06, BLUE if k % 2 else RED) for k in range(int(L / .5) + 1)]; roof(m, 0, 4.72, 0, L + .4, 6.2, 1.7, TILE, far, .4, 'x', LIME)
    if not far:
        R = np.random.default_rng(3)
        for k in range(n):
            x = -L / 2 + 3 * k + 1.5
            if k % 3 == 1: m.box(x, .42, .6, 2.0, .85, .8, WOOD); [m.ball(x - .8 + .23 * i, 1.38, .5 + .18 * (i % 2), .13, ['#c8562e', '#d9a23a', '#7a3a5a', '#8a9a3c'][(k + i // 2) % 4], 6) for i in range(8)]
            else: [amphora(m, x - .7 + .7 * i, .42, 1.6, R.uniform(.8, 1.15), ['#b5683f', '#c98a55', '#a3552f'][i]) for i in range(3)]
    return m.shade(1.5, .85)


def naos(far, w=8, d=13, h=5.2, n=4, k=6, paint=True, ruin=0, seg=14, col=None, roofc=None, cap=None, step=.32):
    """a temple: steps, columns all round, a hall, beams, a pediment, a roof; ruin 1: roof gone, columns broken"""
    m = M(80 + n); col = col or LIME; cap = cap or RED; seg = seg if not far else 6; R = np.random.default_rng(9)
    for q in range(3): m.box(0, q * step, 0, w + 2.4 - q * .8, step, d + 2.4 - q * .8, tint(OLD if paint else col, 1 - .05 * q))
    y = 3 * step; r = w / n * .20; X, Z = np.linspace(-w / 2 + r * 1.5, w / 2 - r * 1.5, n), np.linspace(-d / 2 + r * 1.5, d / 2 - r * 1.5, k); top = y + h
    for i, x in enumerate(X):
        for j, z in enumerate(Z):
            if 0 < i < n - 1 and 0 < j < k - 1: continue
            b = 0 if not ruin or (j < 2 and i != n - 1) else [0, .35, .62, .8, .15, 0][(i * 3 + j * 2) % 6]; top = max(top, drum(m, x, y, z, r, h, seg, col, cap, order='doric' if paint else 'ionic', broken=b)); paint and not far and not b and m.lathe(x, y, z, [(r * 1.03, 0), (r * 1.0, h * .28)], seg, RED)
    cw, cd = w - 5.2 * r, d - 9 * r
    if not ruin: m.box(0, y, r * 1.0, cw, h * 1.02, cd, tint(col, .93)); m.box(0, y, r - cd / 2 - .06, cw * .34, h * .74, .14, DARK, glow=.5)
    else: m.box(-cw / 2 + .4, y, r * 3, .8, h * .55, cd * .8, tint(col, .88)); m.box(cw * .1, y, d / 2 - 4 * r, cw * .8, h * .34, .8, tint(col, .86))
    e = r * 2.1; B = r * 1.15; ends = [(0, -d / 2 + r * 1.5, w, e)] + ([(0, d / 2 - r * 1.5, w, e), (-w / 2 + r * 1.5, 0, e, d), (w / 2 - r * 1.5, 0, e, d)] if not ruin else [(-w / 2 + r * 1.5, -d * .22, e, d * .5)])
    for x, z, a, b in ends:
        m.box(x, top, z, a, B, b, col); m.box(x, top + B, z, a + .02, B * .9, b + .02, tint(BLUE, 1.05) if paint else tint(col, .9)); m.box(x, top + B * 1.9, z, a + r, B * .35, b + r, col)
        if not far and a > b: [m.box(x - a / 2 + r * .9 * q, top + B * .98, z - b / 2 - .05, r * .42, B * .86, .06, RED if paint else GOLD2) for q in range(1, int(a / (r * .9)))]
    t = top + B * 2.25; rise = w * .17
    if not ruin: roof(m, 0, t, 0, w, d, rise, roofc or TILE, far, r * .7, 'z', col); s = -d / 2 - r * .05; m.add([(-w * .40, t + rise * .08, s - .04), (0, t + rise * .80, s - .04), (w * .40, t + rise * .08, s - .04)], [(0, 0, -1)] * 3, rgb(tint(BLUE, .95) if paint else GOLD2), [0, 1, 2]); far or [m.lathe(x, yy, -d / 2 - r * .4, [(r * .3, 0), (r * .5, r * .6), (.01, r * 1.7)], 6, GOLD) for x, yy in ((0, t + rise * 1.06), (-w / 2 - r * .4, t), (w / 2 + r * .4, t))]
    else:
        m.add([(-w / 2 - r * .5, t, -d / 2 + r * .6), (-w * .02, t + rise * .96, -d / 2 + r * .6), (w * .20, t + rise * .55, -d / 2 + r * .6), (w * .28, t, -d / 2 + r * .6)], [(0, 0, -1)] * 4, rgb(col), [0, 1, 2, 0, 2, 3]); m.add([(-w / 2 - r * .5, t, -d / 2 + r * 1.9), (-w * .02, t + rise * .96, -d / 2 + r * 1.9), (w * .20, t + rise * .55, -d / 2 + r * 1.9), (w * .28, t, -d / 2 + r * 1.9)], [(0, 0, 1)] * 4, rgb(tint(col, .9)), [0, 2, 1, 0, 3, 2]); m.quad((-w / 2 - r * .5, t, -d / 2 + r * .6), (-w / 2 - r * .5, t, -d / 2 + r * 1.9), (-w * .02, t + rise * .96, -d / 2 + r * 1.9), (-w * .02, t + rise * .96, -d / 2 + r * .6), tint(col, 1.04), both=True); m.quad((-w * .02, t + rise * .96, -d / 2 + r * .6), (-w * .02, t + rise * .96, -d / 2 + r * 1.9), (w * .20, t + rise * .55, -d / 2 + r * 1.9), (w * .20, t + rise * .55, -d / 2 + r * .6), tint(col, .97), both=True)
        for q in range(11): a = R.uniform(-1, 1) * w * .8, R.uniform(-.1, .75) * d; m.lathe(a[0], y * .2 + r * .9, a[1], [(.01, -r), (r * .95, -r), (r * .95, r * R.uniform(.6, 1.6)), (.01, r * 1.6)], max(6, seg - 4), tint(col, R.uniform(.86, 1)), axis=(R.uniform(-1, 1), R.uniform(-.1, .1), R.uniform(-1, 1)))
    return m.shade(1.2, .85)


def flames(m, x, y, z, w, h, seed=1, planes=3):
    """tongues of fire as crossed sheets, each layer paler and lower than the one behind it; seen from every side"""
    R = np.random.default_rng(seed)
    for p in range(planes):
        a = math.pi * p / planes + .3; c, s = math.cos(a), math.sin(a)
        for col, n, k, off in (('#d8420f', 3, 1., 0), ('#ff8a1e', 3, .74, .02), ('#ffd062', 2, .48, .04)):
            for q in range(n):
                u = (q + .5) / n * 2 - 1; cx = u * w * .5 * k; ww = w / n * .62; H = h * k * (1 - .45 * u * u) * R.uniform(.85, 1.1); lean = R.uniform(-.25, .25) * w
                L = [(-ww, 0), (-ww * 1.05, .22), (-ww * .55, .58)]; M_ = [(ww, 0), (ww * .95, .20), (ww * .30, .52)]; tip = (lean, 1.)
                P = lambda e, side: (x + (cx + e[0] + lean * e[1] * .5) * c - side * off * s, y + e[1] * H, z + (cx + e[0] + lean * e[1] * .5) * s + side * off * c)
                for side in (-1, 1):
                    for (l0, l1), (r0, r1) in zip(((L[0], L[1]), (L[1], L[2]), (L[2], tip)), ((M_[0], M_[1]), (M_[1], M_[2]), (M_[2], (tip[0] + .012, 1.)))):
                        A_, B_, C_, D_ = P(r0, side), P(l0, side), P(l1, side), P(r1, side); m.quad(*((A_, B_, C_, D_) if side < 0 else (B_, A_, D_, C_)), col, glow=1)


def brazier(far, gods=False):
    """a bowl of fire on a tall foot"""
    m = M(90); s = 12 if not far else 6; c, d, k = (GOLD, '#b57a20', 1.5) if gods else ('#7a5630', '#5d4024', 1.)
    m.lathe(0, 0, 0, [(.46 * k, 0), (.46 * k, .08 * k), (.36 * k, .12 * k), (.17 * k, .24 * k, d), (.085 * k, .5 * k), (.075 * k, .92 * k), (.15 * k, .98 * k, d), (.15 * k, 1.06 * k, d), (.08 * k, 1.12 * k), (.09 * k, 1.44 * k), (.22 * k, 1.60 * k, d), (.50 * k, 1.78 * k), (.63 * k, 1.98 * k), (.66 * k, 2.03 * k, d), (.52 * k, 1.95 * k, d)], s, c, gloss=.5); m.lathe(0, 1.90 * k, 0, [(.52 * k, 0), (.40 * k, .10 * k)], s, '#a8330f', glow=1)
    flames(m, 0, 1.92 * k, 0, 1.0 * k, 1.35 * k, 3, 3 if not far else 2); return m
