"""Monaco's houses: the Belle Epoque fronts of the climb and the harbour street, apartment towers with their long balconies, the pastel houses of the Rock, and plainer ones for the hillside. Walls take the scene's colour. [monaco, 27 Dec 2026]"""
from .forms import *


def belle(W, D, seed, floors=4, cols=5, hs=(4.6, 3.6), roof='mansard', bal=(1, 4), shop=None, bay=0, shut=None, awn=.0, orn=True):
    """ground floor, floors of french windows, balconies right across on those in bal, a roof. shop: 'cafe', 'glass' or None"""
    def f(far):
        m = V(seed); H = hs[0] + hs[1] * floors; shell(m, W, D, H); X = np.linspace(-W / 2 + W / cols / 2, W / 2 - W / cols / 2, cols); w = min(1.25, W / cols * .42)
        m.box(0, hs[0] - .3, -.1, W + .16, .32, .3, STONE)
        if not far: [m.box(0, y, -.03, W + .04, .06, .08, tint(STONE, .86)) for y in np.arange(.9, hs[0] - .6, .75)] if not shop else None; [m.box(s * (W / 2 - .28), hs[0], -.05, .56, H - hs[0], .12, STONE) for s in (-1, 1)]
        # the ground floor
        if shop:
            from . import shops
            n = max(2, round(W / 4)); sw = W / n; own = [q for q in (('cafe', 'cakes', 'glaces', 'fleurs') if shop == 'cafe' else ('mode', 'livres', 'velo', 'montres', 'fleurs', 'cakes'))]; m.R.shuffle(own)
            for i in range(n):
                x = -W / 2 + sw * (i + .5); kind = own[i % len(own)]; shops.bay(m, x, sw - .36, kind, far); m.box(x - sw / 2, 0, -.12, .36, hs[0] - .3, .26, STONE); shops.awn(m, x, sw, kind, far)
                if not far: m.box(x - sw / 2, hs[0] - .85, -.16, .44, .16, .34, STONE); m.box(x - sw / 2, 0, -.15, .44, .38, .32, tint(STONE, .9))
            m.box(W / 2, 0, -.12, .36, hs[0] - .3, .26, STONE)
        else:
            for i, x in enumerate(X):
                if i == cols // 2: door(m, x, 1.8, 3.4, far, kind='r', col='#3c4a3a', frame=STONE)
                else: window(m, x, .95, 2.7, w * 1.05, far, 'r', lit(m, .5) * .9, frame=STONE)
        # its floors
        for k in range(floors):
            y = hs[0] + hs[1] * k
            for i, x in enumerate(X):
                g = lit(m, .5); win(m, x, y + .12, w, hs[1] * .68, far, g, shut=shut)
                if orn and not far and k == 0: m.box(x, y + .12 + hs[1] * .68 + .16, -.14, w + .7, .16, .3, STONE)
                if awn and m.R.random() < awn: awning(m, x, y + hs[1] * .74, w + .5, far, deep=1.0, drop=.45)
            if k + 1 in bal: iron(m, -W / 2 + .5, W / 2 - .5, y + .02, far)
            elif not far: [iron(m, x - w * .72, x + w * .72, y + .02, False, deep=.4, step=.2) for x in X]
            if not far: m.box(0, y - .1, -.05, W + .06, .14, .14, STONE)
        if bay:      # a rounded corner tower of windows in the middle
            r = W / cols * .52
            for k in range(1, floors):      # [monaco 3] the wall's own colour, three tall windows round it on every floor, a band of stone between the floors
                y = hs[0] + hs[1] * k; m.paint(lambda y=y: m.lathe(0, y, .25, [(r, 0), (r, hs[1])], 6 if far else 14, '#ffffff')); m.lathe(0, y - .1, .25, [(r, 0), (r + .12, .05), (r + .12, .22), (r, .28)], 6 if far else 14, STONE)
                for a in (-52, 0, 52):
                    g = lit(m); t = math.radians(a); u = np.array((math.cos(t), 0, math.sin(t))); o = np.array((math.sin(t) * r, 0, .25 - math.cos(t) * r)); e = np.array((math.sin(t), 0, -math.cos(t))); q = lambda w, h0, h1, d, c, gl=0, sh=0: m.quad(*[tuple(o + u * (s * w) + e * d + np.array((0, y + h, 0))) for s, h in ((-1, h0), (1, h0), (1, h1), (-1, h1))], c, gl, sh, both=True)
                    q(.46, .35, hs[1] * .84, .05, STONE); q(.36, .45, hs[1] * .8, .08, GLOWW if g else '#46565f', g, 0 if g else .4)
                    if not far: q(.03, .45, hs[1] * .8, .10, STONE)
            m.lathe(0, hs[0] + hs[1] - 1.1, .25, [(.1, 0), (r * .55, .35), (r * .9, .8), (r, 1.1)], 6 if far else 14, STONE)
            m.lathe(0, hs[0] + hs[1] * floors, .25, [(r + .2, 0), (r + .2, .3), (r * .9, r * .8), (r * .4, r * 1.4), (.05, r * 1.75)], 6 if far else 12, SLATE if roof == 'mansard' else COPPER, 0, .2)
        cornice_(m, W, D, H - .1)
        n = max(2, round(D / 4)); bn = max(2, round(W / 4.2))
        for k in range(floors + 1):
            y = 1.2 if k == 0 else hs[0] + hs[1] * (k - 1) + .5; [leafs(m, s, W, D, y, 2.0, n if not far else max(1, n // 2), far) for s in (-1, 1)]; backs(m, W, D, y, 2.0, bn if not far else max(2, bn // 2))
        if roof == 'mansard': mansard(m, W, D, H + .3, far, n=cols if cols < 6 else cols - 1)
        elif roof == 'flat': flat(m, W, D, H + .3, far)
        else: tiles(m, W, D, H + .3, far)
        return m
    return f
BELLE = {'mc_a1': (16, 14, dict(seed=1, floors=5, cols=5, shop='cafe')), 'mc_a2': (20, 15, dict(seed=2, floors=5, cols=7, bay=1, bal=(1, 3, 5))), 'mc_a3': (13, 14, dict(seed=3, floors=4, cols=4, roof='flat', shut='#7f9a92', shop='glass')), 'mc_a4': (18, 14, dict(seed=4, floors=6, cols=6, roof='flat', bal=(1, 2, 4, 6), awn=.25)),
         'mc_a5': (15, 13, dict(seed=5, floors=4, cols=5, roof='tile', shut='#5f7f74')), 'mc_a6': (22, 16, dict(seed=6, floors=5, cols=7, shop='glass', bay=1)), 'mc_a7': (12, 13, dict(seed=7, floors=5, cols=3, bal=(2, 4), shut='#8a9aa4')), 'mc_a8': (17, 14, dict(seed=8, floors=3, cols=5, shop='cafe', roof='flat', awn=.3))}
for n, (W, D, a) in BELLE.items(): thing(n, W, D, 900, glow=[13, '#ffbe70', .8, 2.4] if a.get('shop') else None)(belle(W, D, **a))
# lower ones whose roof is about level with the climb's own road: what stands between the climb and the harbour street
for n, W, a in (('mc_l1', 15, dict(seed=21, floors=1, cols=4, roof='flat', shop='cafe', bal=())), ('mc_l2', 18, dict(seed=22, floors=2, cols=6, roof='flat', shop='glass', bal=(1,))), ('mc_l3', 14, dict(seed=23, floors=3, cols=4, roof='flat', shop='cafe', bal=(1, 3), awn=.3)), ('mc_l4', 17, dict(seed=24, floors=5, cols=5, roof='flat', shop='glass', bal=(1, 2, 3, 4, 5)))): thing(n, W, 11, 900, glow=[13, '#ffbe70', .8, 2.4])(belle(W, 11, **a))


AWN = ['#d8703c', '#e2a63c', '#c8404a', '#3f7f96', '#f0dcb0', '#5f8f6a']
def tower(W, D, seed, floors, h=3.1, style='slab', top=1, col='#ffffff', bay=4.2):
    """an apartment house of the hillside or the harbour: long balconies, glass behind them, plants on the roof"""
    def f(far):
        m = V(seed); H = 4.2 + h * floors; shell(m, W, D, H, foot=-14, baseh=3.9, base='#d8ccb6'); n = max(2, round(W / bay)); deep = 1.5 if style != 'plain' else .1
        def level(k, s):      # one floor on one long side: s -1 the front, 1 the back
            y = 4.2 + h * k; z = 0 if s < 0 else D; o = -.06 if s < 0 else .06; Q = lambda a, b, y0, y1, c, g=0, l=0, e=0: m.quad(*(((b, y0, z + o + e), (a, y0, z + o + e), (a, y1, z + o + e), (b, y1, z + o + e)) if s < 0 else ((a, y0, z + o + e), (b, y0, z + o + e), (b, y1, z + o + e), (a, y1, z + o + e))), c, g, l)
            for i in range(n if not far else max(1, n // 2)):
                k_ = n if not far else max(1, n // 2); a, b = -W / 2 + W * i / k_ + .5, -W / 2 + W * (i + 1) / k_ - .5; g = lit(m, .5); Q(a, b, y + .15, y + h * .78, GLOWW if g else '#6f8794', g, 0 if g else .6)
                if m.R.random() < (.22 if not far else .16): q0 = s * deep; c0 = AWN[(seed + int(m.R.integers(2))) % len(AWN)]; m.quad(*(((b, y + h * .52, z + q0 * 1.02), (a, y + h * .52, z + q0 * 1.02), (a, y + h * .92, z + s * .1), (b, y + h * .92, z + s * .1)) if s < 0 else ((a, y + h * .52, z + q0 * 1.02), (b, y + h * .52, z + q0 * 1.02), (b, y + h * .92, z + s * .1), (a, y + h * .92, z + s * .1))), c0, both=True)
            if style != 'plain':
                q = s * deep; w = W if style == 'slab' else W * .82; m.box(0, y - .12, z + q / 2, w, .16, deep, WHITE_); y0, y1 = y + .06, y + 1.0; zz = z + q
                m.quad(*(((w / 2, y0, zz), (-w / 2, y0, zz), (-w / 2, y1, zz), (w / 2, y1, zz)) if s < 0 else ((-w / 2, y0, zz), (w / 2, y0, zz), (w / 2, y1, zz), (-w / 2, y1, zz))), '#c4d2d6' if style == 'slab' else WHITE_, 0, .35 if style == 'slab' else 0, both=not far)
                if not far:
                    [m.box(x, y, z + q / 2, .12, h, deep, WHITE_) for x in np.linspace(-w / 2, w / 2, n + 1)[1:-1]]
                    if m.R.random() < .5: x = m.R.uniform(-w / 2 + 1, w / 2 - 1); m.box(x, y + .06, z + q * .8, .9, .5, .36, '#a85a36'); mound(m, x, y + .74, z + q * .8, .42, 9, sy=.7)
        for k in range(floors): level(k, -1); level(k, 1); [leafs(m, s, W, D, 4.2 + h * k + .5, 1.6, 2 if not far else 1, True, z0=D * .3) for s in (-1, 1)]
        [m.box(e * (W / 2 - .2), 0, z, 1.1, H + .4, 1.1, STONE) for e in (-1, 1) for z in (.1, D - .1)]; [m.box(0, 4.2 + h * k - .14, D / 2, W + .5, .20, D + .5, STONE) for k in range(0, floors + 1, 4)]
        m.F(-W / 2 + .8, W / 2 - .8, .3, 3.4, -.1, GLOWW, .5); m.box(0, 3.6, -.9, W * .5, .2, 1.9, WHITE_)
        if top: m.box(0, H, D / 2, W * .62, 2.8, D * .6, tint(CREAM, .98)); m.F(-W * .29, W * .29, H + .4, H + 2.3, D * .2 - .05, GLOWW, .5); m.box(0, H + 2.8, D / 2, W * .7, .2, D * .7, WHITE_)
        m.quad((W / 2, H + .03, 0), (-W / 2, H + .03, 0), (-W / 2, H + .03, D), (W / 2, H + .03, D), '#cdbfaa'); m.box(0, H, .06, W, .9, .12, WHITE_); m.box(0, H, D - .06, W, .9, .12, WHITE_)
        if not far: [mound(m, x, H + 1.0, D * .1, .85, 16) for x in np.linspace(-W * .4, W * .4, 5)]
        return m
    return f
TOWER = {'mt_1': (22, 15, dict(seed=31, floors=8)), 'mt_2': (17, 16, dict(seed=32, floors=13, style='part')), 'mt_3': (28, 15, dict(seed=33, floors=6)), 'mt_4': (15, 15, dict(seed=34, floors=18, style='slab')), 'mt_5': (24, 17, dict(seed=35, floors=11)), 'mt_6': (19, 14, dict(seed=36, floors=5, style='part')), 'mt_7': (34, 16, dict(seed=37, floors=9, style='part')), 'mt_8': (18, 18, dict(seed=38, floors=26, style='slab'))}
for n, (W, D, a) in TOWER.items(): thing(n, W, D, 5000)(tower(W, D, **a))


def villa(W, D, seed, floors, cols, shut='#5f7f74', roof='tile', h=3.3):
    """a house of the Rock or a villa up the hill: pastel plaster, shutters, a tiled roof"""
    def f(far):
        m = V(seed); H = 3.6 + h * (floors - 1); shell(m, W, D, H, foot=-9, baseh=.4); X = np.linspace(-W / 2 + W / cols / 2, W / 2 - W / cols / 2, cols)
        for k in range(floors):
            y = .9 if k == 0 else 3.6 + h * (k - 1) + .6
            for i, x in enumerate(X):
                if k == 0 and i == cols // 2: door(m, x, 1.3, 2.6, far, kind='r', col='#6b4a30', frame=STONE); continue
                win(m, x, y, .95, 1.75, far, lit(m, .5), shut=shut)
            [leafs(m, s, W, D, y, 1.6, 2, far) for s in (-1, 1)]; backs(m, W, D, y, 1.6, cols)
        if not far: m.box(0, 3.4, -.05, W + .06, .14, .14, STONE)
        cornice_(m, W, D, H - .2, o=.25, h=.22); tiles(m, W, D, H, far); return m
    return f
for n, W, D, a in (('mv_1', 9, 10, dict(seed=41, floors=3, cols=3)), ('mv_2', 11, 10, dict(seed=42, floors=4, cols=4, shut='#7a9ab0')), ('mv_3', 7.5, 9, dict(seed=43, floors=4, cols=2, shut='#8a6a4c')), ('mv_4', 13, 11, dict(seed=44, floors=3, cols=4, shut='#6f8f7c')), ('mv_5', 16, 12, dict(seed=45, floors=5, cols=5, shut='#8fa2ac'))): thing(n, W, D, 3200)(villa(W, D, **a))
