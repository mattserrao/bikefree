"""Guanajuato's houses: painted fronts for the streets, stacked boxes for the slopes. Walls take the scene's colour; stone, doors, iron and what lives on the roofs is their own. [guanajuato, 28 Dec 2026]"""
from .forms import *


def front(W, D, seed, floors=2, cols=3, h=(4.2, 3.6), shop=None, bal='each', par=.8, crown=None, arch=False):
    """a street front: tall windows in stone frames, a balcony to each or one right across, a shop or a great door below"""
    def f(far):
        m = V(seed); H = h[0] + h[1] * floors; shell(m, W, D, H, foot=-1.2, base=.95); X = np.linspace(-W / 2 + W / cols / 2, W / 2 - W / cols / 2, cols); w = min(1.2, W / cols * .40)
        gate = cols // 2 if not shop else (0 if shop == 'one' else -1)
        for i, x in enumerate(X):
            if i == gate: door(m, x, 1.7, 3.1, far, kind='r' if arch else 's', col=['#5a3422', '#3f5a4a', '#6a2f2a', '#2f4a62'][seed % 4], frame=CANT)
            elif shop:      # an open shop: warm light, shelves, what is sold today
                g = .9 if m.R.random() < .8 else .3; a = W / cols * .36; m.F(x - a - .16, x + a + .16, 0, 3.05, -.05, CANT); m.F(x - a, x + a, .12, 2.9, -.08, '#c98a45', g)
                if not far:
                    [m.box(x, y, -.12, 2 * a - .1, .05, .1, '#5a3a24') for y in (.95, 1.55, 2.15)]
                    goods(m, SHOPS[(seed * 5 + i * 3) % len(SHOPS)][1], x, a)
                    m.box(x, .12, -.32, 1.6 * a, .55, .5, '#7a5236'); marigolds(m, x, .68, -.34, 1.5 * a, .42, 16, .14)
                nm = SHOPS[(seed * 5 + i * 3) % len(SHOPS)][0]; bw = 2 * a + .3; bc = ['#2a3f5a', '#5a1f2a', '#f0e2c4', '#1f4a3f', '#3a2418'][(seed + i) % 5]; m.box(x, 3.36, -.09, bw, .46, .09, bc); far or letters(m, nm, x, 3.45, -.142, .28, bw - .2, '#7a2a1c' if bc == '#f0e2c4' else '#f7d98a', .12)
                q = ['#c8302c', '#2f8f8a', '#d8327a', '#e8a12e'][m.R.integers(4)]; z = -1.25; m.quad((x + a + .2, 2.75, z), (x - a - .2, 2.75, z), (x - a - .2, 3.28, -.05), (x + a + .2, 3.28, -.05), q, both=True); m.quad((x + a + .2, 2.52, z), (x - a - .2, 2.52, z), (x - a - .2, 2.75, z), (x + a + .2, 2.75, z), tint(q, 1.15), both=True)
            else: pane(m, x, 1.15, w, 2.1, far, lit(m))
        for k in range(floors):
            y = h[0] + h[1] * k; m.box(0, y - .22, -.04, W + .04, .16, .14, CANT)
            for x in X:
                pane(m, x, y + .1, w, h[1] * .68, far, lit(m, .6))
                if bal == 'each': balc(m, x, y + .06, w + .75, far)
            if bal == 'wide' and k == 0: balc(m, 0, y + .06, W - .6, far, .8)
            elif bal == 'wide': [balc(m, x, y + .06, w + .5, far, .4) for x in X]
        n = 2 if D < 11 else 3; zs = np.linspace(2.2, D - 2.2, n)
        for k in range(floors + 1): y = 1.4 if k == 0 else h[0] + h[1] * (k - 1) + .7; [side(m, s, W, D, 0, y, 0, .95, 1.6, zs if not far else zs[:1 + n // 2], far) for s in (-1, 1)]; back(m, W, D, 0, y, 0, .95, 1.6, np.linspace(-W / 2 + 1.6, W / 2 - 1.6, max(2, cols - 1)))
        m.box(0, H - .28, -.1, W + .2, .3, .32, CANT)
        if not far: [m.box(s * (W / 2 - .2), 1, -.03, .4, H - 1.2, .1, CANT) for s in (-1, 1)]; [m.lathe(x, H - .1, -.05, [(.05, 0), (.06, .55)], 5, CANT2, axis=(0, -.12, -1)) for x in np.linspace(-W * .36, W * .36, 3)]
        flatroof(m, W, D, H, far, par=par)
        if crown == 'curve': P = [(x, H + par + 1.5 * math.cos(x / (W * .30) * math.pi / 2) ** .7 if abs(x) < W * .30 else H + par) for x in np.linspace(-W * .30, W * .30, 13)]; Q = [(P[0][0], H)] + P + [(P[-1][0], H)]; m.paint(lambda: (m.poly(Q, -.02, '#ffffff'), m.turned(lambda: m.poly([(-a, b) for a, b in Q], -.02, '#f3ede4'), 0, .3, 180))); far or m.band(P, [(a * 1.03, b + .16) for a, b in P], -.14, CANT)
        elif crown == 'balls': [m.lathe(x, H + par, .1, [(.14, 0), (.10, .12), (.20, .30), (.18, .48), (0, .62)], 5 if far else 8, CANT) for x in np.linspace(-W / 2 + .3, W / 2 - .3, cols + 1)]
        return m
    return f
FRONTS = {'gf_1': (9, 10, dict(seed=1, floors=2, cols=3)), 'gf_2': (12, 11, dict(seed=2, floors=2, cols=4, shop='all', bal='wide', crown='balls')), 'gf_3': (7.5, 10, dict(seed=3, floors=3, cols=2, shop='one')), 'gf_4': (10.5, 11, dict(seed=4, floors=2, cols=3, arch=True, crown='curve')), 'gf_5': (14, 12, dict(seed=5, floors=2, cols=5, bal='wide', arch=True)),
          'gf_6': (8.5, 10, dict(seed=6, floors=1, cols=2, shop='all', bal='each')), 'gf_7': (11, 11, dict(seed=7, floors=3, cols=3, shop='one', crown='balls')), 'gf_8': (6.5, 9, dict(seed=8, floors=2, cols=2, shop='one', crown='curve')), 'gf_9': (10, 10, dict(seed=9, floors=1, cols=3, arch=True)), 'gf_10': (13, 11, dict(seed=10, floors=3, cols=4, shop='all', bal='each'))}
for n, (W, D, a) in FRONTS.items(): thing(n, W, D, 1650)(front(W, D, **a))


def hill(W, D, seed, parts, stair=False):
    """a house of the slopes: painted boxes set on and beside each other, small windows, a door, a terrace with washing. parts: (x, y, z, w, d, h)"""
    def f(far):
        m = V(seed); top = {}
        for i, (x, y, z, w, d, h) in enumerate(parts):
            shell(m, w, d, h, x, y, z, foot=-1.2 if y == 0 else 0, base=.5 if y == 0 else 0, basec=tint(CANT2, .9), paint=i % 2 == 0 or len(parts) < 3) if i != 1 else (lambda: (shell(m, w, d, h, x, y, z, foot=-1.2 if y == 0 else 0, base=0, paint=True)))()
            n = max(1, round(w / 3)); fl = max(1, round(h / 3))
            for k in range(fl):
                q = y + .95 + 3 * k
                for j, u in enumerate(np.linspace(-w / 2 + w / n / 2, w / 2 - w / n / 2, n)):
                    if k == 0 and j == 0 and y == 0: m.F(x + u - .62, x + u + .62, .02, 2.3, z - .05, CANT); m.F(x + u - .48, x + u + .48, .02, 2.15, z - .08, ['#5a3422', '#2f6a72', '#7a2f2a', '#3f5a3a'][(seed + i) % 4])
                    else: pane(m, x + u, q, .95, 1.35, far, lit(m, .6), z, o=.12, bars=not far)
                    if not far and k == 1 and m.R.random() < .5: m.turned(lambda: balc(m, x + u, q - .1, 1.5, far, .5), 0, z)
                [side(m, s, w, d, x, q, z, .85, 1.25, [d * .5] if d < 7 or far else [d * .3, d * .72], far) for s in (-1, 1)]; back(m, w, d, x, q, z, .85, 1.25, [0] if w < 5 else [-w * .25, w * .25])
            flatroof(m, w, d, y + h, far, x, z, par=.55, extras=i == len(parts) - 1 or m.R.random() < .4)
        if stair and not far:
            s = -W / 2 - .7
            for k in range(10): m.box(s, -.2 + .3 * k - (3 if k > 99 else 0), k * .42 + .2, 1.2, .34, .46, '#b8a48c')
        return m
    return f
HILL = {'gh_1': (7, 8, dict(seed=31, parts=[(0, 0, 0, 7, 8, 5.8)])), 'gh_2': (8, 9, dict(seed=32, parts=[(0, 0, 0, 8, 9, 3.2), (-1.4, 3.2, 2.2, 5.2, 6.8, 3.0)])), 'gh_3': (9.5, 8, dict(seed=33, parts=[(-2.2, 0, 0, 5.1, 8, 6.2), (2.55, 0, .9, 4.4, 7, 3.2)])), 'gh_4': (6, 8, dict(seed=34, parts=[(0, 0, 0, 6, 8, 8.8)])), 'gh_5': (10, 9, dict(seed=35, parts=[(0, 0, 0, 10, 9, 3.2), (2, 3.2, 1.8, 6, 7.2, 3.0), (3, 6.2, 3.6, 4, 5.2, 2.8)])),
        'gh_6': (7.5, 7.5, dict(seed=36, parts=[(0, 0, 0, 7.5, 7.5, 3.3)])), 'gh_7': (8.5, 9, dict(seed=37, parts=[(1.5, 0, 0, 5.5, 9, 6.0), (-2.7, 0, 2.2, 3, 6.5, 8.6)])), 'gh_8': (11, 8, dict(seed=38, parts=[(-2.7, 0, .6, 5.6, 7.4, 3.2), (2.8, 0, 0, 5.4, 8, 6.4), (2.8, 6.4, 3, 3.6, 4.6, 2.7)]))}
for n, (W, D, a) in HILL.items(): thing(n, W, D, 1650)(hill(W, D, **a))
def footing(W, D, deep):      # what a house on a slope stands on: only where the ground falls away under it (city.py)
    def f(far): m = V(1); m.box(0, -deep, D / 2, W + .04, deep - 1.1, D + .04, ROUGH, 0, 0, RUB); return m
    return f
for n, (W, D, _) in {**FRONTS, **HILL}.items(): [thing(f'gb{n[1:]}{k}', reach=1500)(footing(W, D, q)) for k, q in (('s', 5), ('d', 13))]


TOWN_ = ['#c65a38', '#d99a3a', '#b04450', '#4a7f8c', '#dcb450', '#7d4a68', '#6f9466', '#d8845f', '#ead9b8', '#a84e36', '#54779c', '#d8b48c', '#c98488', '#8aaca0', '#f0e4cc', '#bd6c38']
def cluster(seed, slope, W=34, D=30):
    """a piece of hillside seen from across the ravine: a dozen painted boxes in steps up a slope, lanes between, tanks and washing on the roofs. Its foot at z 0, the slope rises to the back"""
    def f(far):
        m = V(seed); R = np.random.default_rng(seed); z = 0
        while z < D - 5:
            d = R.uniform(6, 8); x = -W / 2 + R.uniform(0, 1.5)
            while x < W / 2 - 4:
                w = min(W / 2 - x, R.uniform(4.5, 8.5)); h = R.choice([3.3, 5.8, 6.2, 8.6], p=[.3, .32, .24, .14]); y = slope * (z + d * .55) - .4; c = TOWN_[R.integers(len(TOWN_))]; cx, z0 = x + w / 2, z + R.uniform(0, 1.2); a, b, e = x, x + w, z0 + d
                if R.random() < .90:
                    lo = y - slope * d - 3.5
                    m.quad((b, lo, z0), (a, lo, z0), (a, y + h, z0), (b, y + h, z0), c); m.quad((b, lo, e), (b, lo, z0), (b, y + h, z0), (b, y + h, e), tint(c, .90)); m.quad((a, lo, z0), (a, lo, e), (a, y + h, e), (a, y + h, z0), tint(c, .86)); m.quad((a, y - 1, e), (b, y - 1, e), (b, y + h, e), (a, y + h, e), tint(c, .8))
                    m.quad((b - .2, y + h - .45, z0 + .2), (a + .2, y + h - .45, z0 + .2), (a + .2, y + h - .45, e - .2), (b - .2, y + h - .45, e - .2), '#b48e72')
                    if not far: m.quad((b, y + h, z0 + .2), (a, y + h, z0 + .2), (a, y + h, z0), (b, y + h, z0), tint(c, 1.12))
                    n = max(1, int(w // 2.8)); fl = max(1, int(h // 2.9))
                    for k in range(fl):
                        for u in np.linspace(a + w / n / 2, b - w / n / 2, n):
                            g = .85 if R.random() < .5 else 0; q = y + 1.0 + 2.9 * k; tall = R.random() < .25; m.F(u - .5, u + .5, q - (.8 if tall else 0), q + 1.35, z0 - .05, GLOW_ if g else '#4a5056', g, 0 if g else .3)
                            if not far: m.F(u - .64, u + .64, q + 1.35, q + 1.5, z0 - .07, CANT)
                    for s, t in ((1, b), (-1, a)):
                        if R.random() < (.35 if far else .6): g = .8 if R.random() < .5 else 0; p, r = (z0 + d * .5 - .5, z0 + d * .5 + .5)[::s]; m.quad((t + s * .05, y + h - 2.2, r), (t + s * .05, y + h - 2.2, p), (t + s * .05, y + h - .95, p), (t + s * .05, y + h - .95, r), GLOW_ if g else '#4a5056', g)
                    if R.random() < .55: m.box(cx + R.uniform(-1, 1), y + h - .4, e - 1.4, 1.1, 1.5, 1.1, ['#2c2c2e', '#d8cbb4'][R.integers(2)])
                    if R.random() < .3 and not far: wash(m, a + .6, b - .6, y + h - .45, z0 + d * .45, True)
                elif not far: [m.ball(cx + R.uniform(-1.5, 1.5), y + R.uniform(.6, 2.4), z0 + d * .5 + R.uniform(-1.5, 1.5), R.uniform(1.1, 1.8), ['#5f7238', '#6f7a40'][R.integers(2)], 6) for _ in range(3)]
                x += w + (0.05 if R.random() < .62 else R.uniform(1.2, 2.6))
            z += d + R.uniform(.6, 2.6)
        return m
    return f
CLUSTER = {}
for s, sl in enumerate((.12, .30, .48, .68)):
    for v in range(3): n = f'gh_c{s}{v}'; CLUSTER[n] = sl; thing(n, 34, 30, 2600)(cluster(200 + 10 * s + v, sl))
