"""Philadelphia's rowhouses and the shops of its market. Red brick (the walls take the scene's colour; street.skin lays the bricks), marble steps and lintels, a painted cornice, a flat roof. Laid wall to wall; W by D metres. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .bake import bake
from .market import WARM, card, tray, ORANGE
TRIM = ['#8f8a7c', '#2c3d35', '#4f2a26', '#323c48', '#6a6150', '#857b66']
SHOPS = {}


def wall(m, x0, x1, y0, y1, z=0): m.paint(lambda: m.F(x0, x1, y0, y1, z, '#ffffff'))
def body(m, W, D, H, far, y0=0, back=True):
    """sides, back and roof; the front is the caller's"""
    a, b = -W / 2, W / 2
    def f():
        m.quad((b, y0 - 1, D), (b, y0 - 1, 0), (b, H, 0), (b, H, D), '#f2f2f2'); m.quad((a, y0 - 1, 0), (a, y0 - 1, D), (a, H, D), (a, H, 0), '#f2f2f2')
        if back: m.quad((a, y0 - 1, D), (b, y0 - 1, D), (b, H, D), (a, H, D), '#e6e6e6')
    m.paint(f); m.quad((b, H - .1, 0), (a, H - .1, 0), (a, H - .1, D), (b, H - .1, D), SNOW); m.box(0, H - .12, D - .1, W, .3, .2, LIME2)


def shop(n, W, floors, seed, name, words, cloth, trim, goods, depth=1.5, shut=False):
    SHOPS[f'ms_{n}'] = W
    @thing(f'ms_{n}', W, 9, 900, foot=0, glow=[4.6, '#efe6da', .16, 1.6])
    def f(far):
        """a shop: an open lit room behind the front, goods on its shelves, a painted board over it, sash windows above"""
        m = V(2000 + seed); m.lo = True; g, fl = 3.45, 2.95; H = g + fl * (floors - 1) + .95; body(m, W, 9, H, far); a, b = -W / 2, W / 2; wx0, wx1 = a + .30, b - 1.35; T = TRIM[trim]
        wall(m, a, b, g, H); m.box(a + .13, 0, -.05, .26, g, .2, T); m.box(b - .13, 0, -.05, .26, g, .2, T); m.box(wx1 + .1, 0, -.05, .2, g, .2, T); m.box(0, g - .12, -.10, W, .20, .34, tint(T, 1.1)); m.box(0, g + .08, -.12, W, .05, .30, SNOW)
        w = wx1 - wx0; R = m.R
        if shut:      # the roller is down: ribs, rust, bills pasted over each other
            n = 4 if far else 24; [m.quad((wx1, 2.72 * j / n, 0), (wx0, 2.72 * j / n, 0), (wx0, 2.72 * (j + .8) / n, -.05), (wx1, 2.72 * (j + .8) / n, -.05), tint('#6f7678', R.uniform(.75, 1.05))) for j in range(n)]; m.F(wx0, wx1, 0, 2.72, .02, '#2a2c2e')
            far or [m.F(x, x + .42, y, y + .58, -.075 - .002 * i, tint(['#a09a86', '#7a3a30', '#8f8c7c', '#4a5a5e'][i % 4], R.uniform(.7, 1))) for i in range(6) for x, y in [(wx0 + .15 + (w - .75) * R.random(), .55 + 1.1 * R.random())]]
        else:
            # the room
            dk = '#c8a878' if far else '#d0b48c'; m.F(wx0, wx1, .5, 2.72, depth, dk); m.quad((wx0, .5, depth), (wx0, .5, 0), (wx0, 2.72, 0), (wx0, 2.72, depth), tint(dk, .8), both=True); m.quad((wx1, .5, 0), (wx1, .5, depth), (wx1, 2.72, depth), (wx1, 2.72, 0), tint(dk, .8), both=True); m.quad((wx0, 2.72, 0), (wx1, 2.72, 0), (wx1, 2.72, depth), (wx0, 2.72, depth), tint(dk, .9), both=True); m.quad((wx1, .52, 0), (wx0, .52, 0), (wx0, .52, depth), (wx1, .52, depth), tint(WOOD, 1.0))
            m.box((wx0 + wx1) / 2, 0, -.02, wx1 - wx0, .52, .12, T)
            for s in (1.05, 1.62, 2.16):
                m.box((wx0 + wx1) / 2, s, depth - .16, w - .1, .04, .3, WOOD2)
                for i in range(4 if far else int(w / .26)):
                    x = wx0 + .1 + (w - .2) * (i + .5) / (4 if far else int(w / .26)); c = goods[R.integers(len(goods))]; h = .16 + .18 * R.random()
                    if (i + seed) % 3: m.box(x, s + .04, depth - .17, .19 if not far else .4, h, .16, tint(c, .8 + .4 * R.random()))
                    else: m.lathe(x, s + .04, depth - .17, [(.06, 0), (.085, h * .7), (.03, h * .85), (.03, h)], 4 if far else 6, tint(c, .8 + .4 * R.random()))
            for i, x in enumerate(np.linspace(wx0, wx1 - w / 3, 3)): tray(m, x + .03, x + w / 3 - .03, .10, .60, .72, .86, ['ball', 'heap', 'loaf'][(i + seed) % 3], far, goods[(i + seed) % len(goods)], .05 if (i + seed) % 3 == 0 else .026)
            [m.F(x - .02, x + .02, .5, 2.72, -.02, tint(T, .9)) for x in np.linspace(wx0, wx1, 4)[1:-1]]; bulb(m, wx0 + w * .5, 2.35, .72, far, r=.06, wire=.2)
        # the door
        x = b - .72; m.F(x - .42, x + .42, .1, 2.3, .06, tint(T, .7)); m.F(x - .30, x + .30, 1.0, 2.15, .04, '#c8b48c' if not shut else '#20262a', .0 if shut else .34); m.F(x - .42, x + .42, 2.36, 2.72, .03, '#20262a' if shut else '#c8a878', .0 if shut else .3); m.box(x, 0, -.10, 1.0, .12, .4, '#a39f96'); m.F(x - .55, x + .55, 2.72, g, .0, T)
        # the board
        m.box((a + b) / 2, 2.78, -.14, W - .2, .52, .06, words[1]); far or write(m, words[0], 0, 2.86, -.18, .36, words[2], most=W * .8)
        n_ = 2 if W < 5.4 else 3
        for q in range(floors - 1):
            for i in range(n_): sash(m, a + W * (i + .5) / n_, g + .62 + q * fl, .86, 1.62, far, .62 if (seed * 3 + q * 5 + i) % 7 == 0 else 0, head_=LIME if seed % 3 else MARBLE2)
        cornice(m, W, H, far, tint(TRIM[(trim + 1) % 6], .95)); chimney(m, a + .55, 4 + seed % 3, H, far); seed % 2 and aerial(m, b - 1.2, H, 5, far)
        if not far: m.rod((b - .06, 0, -.07), (b - .06, H - .8, -.07), .045, .045, 5, '#5a5a56')
        L = [*([] if shut else [(wx0 + w * .5, 2.32, .72, 1.0, .25, WARM)]), (-1.0, 2.1, -1.6, .7, .5, WARM), (1.1, 2.1, -1.6, .7, .5, WARM), (0, 4.75, -4.9, .8, .8, WARM)]
        return bake(m, L, size=2.4 if far else 1.25, reach=5.5, k=1.0, extra=[(-W / 2, W / 2, 2.85, 2.95, -3.7, -1.2)])
G1, G2, G3 = [ORANGE, '#b3221f', '#5f9a3a', '#f2cf2e', '#c98a3e'], ['#c8d2d4', '#9a3a34', '#e8dcc6', '#1f4a7a', '#b05a4a'], ['#e2b23c', '#c4853e', '#a8302a', '#2f6a4a', '#ecd9a0']
shop('a', 4.9, 3, 1, 'a', ('FRUIT & PRODUCE', '#1f3f2e', '#b0a070'), 0, 1, G1); shop('b', 5.2, 3, 2, 'b', ('GROCERIES', '#7a221c', '#f2e6c8'), 1, 2, G1); shop('c', 4.6, 2, 3, 'c', ('POULTRY & EGGS', '#a59b80', '#7a221c'), 2, 0, G2); shop('d', 5.6, 3, 4, 'd', ('SEAFOOD', '#1f3a5a', '#eef0e6'), 3, 3, G2)
shop('e', 4.9, 3, 5, 'e', ('BUTCHER', '#aaa290', '#a8231c'), 1, 4, G2); shop('f', 5.1, 3, 6, 'f', ('BAKERY', '#5a3418', '#f4d890'), 2, 5, G3); shop('g', 4.7, 2, 7, 'g', ('CHEESE & OIL', '#8f7434', '#3a2410'), 0, 1, G3); shop('h', 5.4, 3, 8, 'h', ('COFFEE ROASTER', '#2a1c14', '#e8c88a'), 4, 2, G3)
shop('x', 4.9, 3, 9, 'x', ('DRY GOODS', '#3a3f42', '#a39c88'), 0, 3, G1, shut=True); shop('y', 5.2, 3, 10, 'y', ('SHOE REPAIR', '#4a3228', '#b09a70'), 0, 4, G1, shut=True)
shop('i', 5.6, 3, 11, 'i', ('BREAD & ROLLS', '#6a4420', '#f8e0a0'), 2, 1, ['#c4853e', '#d8a050', '#a8662a', '#e2b878'])
