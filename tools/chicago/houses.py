"""Chicago's buildings: brick lofts with fire stairs and water tanks, white terracotta fronts, limestone blocks, greystone houses with bays, and slim lit towers for the skyline. Old forms, no real house; what is new is invented. Walls take the scene's colour. [chicago, 28 Dec 2026]"""
from .forms import *
from .forms import tint, rgb, GOLD
from monaco import art

def _words(m, t, xc, y0, z, h, w, col, glow=0, font='poster'):
    """a word on a front that looks along -z, its middle at xc"""
    g, wd = art.words(t, h, font); k = min(1, w / wd)
    for q in art.parts(g.simplify(h * .012)):
        for tr in art.cdt(q).geoms: c = [(xc + wd * k / 2 - u * k, y0 + v * k, z) for u, v in list(tr.exterior.coords)[:3]]; a = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]); m.add(c if a < 0 else [c[0], c[2], c[1]], [(0, 0, -1)] * 3, rgb(col), [0, 1, 2], glow)
# trades, not firms
TRADES = [('DINER', '#8c2f2a', '#f2d9a4', '#e8b070'), ('BOOKS', '#27455a', '#f0e2c0', '#d8a868'), ('HATS', '#2c2c2e', '#e8c878', '#e6cfae'), ('BAKERY', '#7a4a2c', '#f6e4c0', '#f0c890'), ('RECORDS', '#4a2f5a', '#f0b0c0', '#c89ab8'), ('SHOES', '#3c5a44', '#f2e6c8', '#e0c08c'), ('FLOWERS', '#5a7a4c', '#f7f2e0', '#e8d8a8'), ('CYCLES', '#22466a', '#f0c04a', '#d8b47c'), ('TAILOR', '#4c3a2c', '#e8d4a0', '#d6b488'), ('PIANOS', '#1f2a34', '#e6c878', '#d0a068'), ('COFFEE', '#5a3424', '#f2dcb4', '#e2a868'), ('CLOCKS', '#6a5a2c', '#f6ecc8', '#d8b878'), ('TOYS', '#a8402c', '#f7ecc8', '#f0cc90'), ('RADIO', '#2c4a4a', '#f0d890', '#d8b080'), ('TEA', '#3a5a3c', '#f2e8c4', '#e0c898'), ('CAMERAS', '#3a3a44', '#f0e4c8', '#d0b490'), ('CANDY', '#9a4a6a', '#fbeee0', '#f2c4c0'), ('GLOVES', '#5a4a3a', '#ecd8a8', '#dcbc90')]
GOODS = ['#c8503a', '#e8c05a', '#3f7f8a', '#f0e4cc', '#7a9a5a', '#b8708a']
def _disc(m, x, y, r, z, c, g=0, n=9, a0=0, a1=math.tau, ky=1): m.poly([(x + r * math.cos(a0 + (a1 - a0) * i / n), y + ky * r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n if a1 - a0 > 6.2 else n + 1)], z, c, g)
def goods(m, t, a, b, Z, g):
    """what stands in the window: each trade its own things"""
    R = m.R; w = b - a; F = lambda x0, x1, y0, y1, c, z=0, k=.3: m.F(x0, x1, y0, y1, Z - z, c, g * k); col = lambda: GOODS[int(R.integers(6))]
    shelf = lambda y: F(a, b, y - .05, y, '#5a4030')
    if t in ('DINER', 'COFFEE', 'TEA'):
        F(a, b, .85, 1.45, '#6a3a2c' if t != 'TEA' else '#4a5a3a', .01); F(a, b, 1.45, 1.52, '#f0e4cc', .02); n = max(2, int(w / .75))
        for i in range(n):
            x = a + w * (i + .5) / n
            if i % 2 == 0: c = col(); F(x - .2, x + .2, 1.5, 2.0, c, .015, .2); _disc(m, x, 2.16, .15, Z - .015, '#c89a78', g * .2, 7)
            else: F(x - .07, x + .07, 1.52, 1.72, '#fbf6e8', .02); F(x - .22, x + .22, 1.1, 1.16, '#c8463a', .02)
    elif t == 'RECORDS' or t == 'CAMERAS':
        for y in (1.0, 1.62, 2.24):
            for x in np.arange(a + .3, b - .2, .58): F(x - .22, x + .22, y, y + .44, col() if t == 'RECORDS' else '#2c2c34', .012); _disc(m, x, y + .22, .14, Z - .02, '#22262c' if t == 'RECORDS' else '#8ab0c0', 0, 8); t == 'RECORDS' and _disc(m, x, y + .22, .05, Z - .026, '#e8c05a', g * .4, 6)
    elif t == 'HATS':
        for y in (1.15, 1.95):
            shelf(y)
            for x in np.arange(a + .35, b - .25, .68): c = ['#3a342e', '#8a5a3c', '#c8b48c', '#5a6a70', '#a8402c'][int(R.integers(5))]; F(x - .27, x + .27, y + .02, y + .07, c, .02); _disc(m, x, y + .07, .17, Z - .02, c, g * .2, 7, 0, math.pi, 1.3)
    elif t in ('SHOES', 'GLOVES'):
        for y in (1.05, 1.6, 2.15):
            shelf(y)
            for x in np.arange(a + .28, b - .2, .5): c = ['#3a2a24', '#7a3a2a', '#c89a5a', '#2c3a4a', '#a8402c'][int(R.integers(5))]; F(x - .17, x + .17, y, y + .1, c, .02); F(x - .17, x - .03, y + .1, y + .24, c, .02)
    elif t == 'FLOWERS':
        for x in np.arange(a + .3, b - .2, .5):
            F(x - .14, x + .14, .87, 1.18, '#6a7a80', .02); _disc(m, x, 1.5, .27, Z - .014, '#4a7a44', g * .2, 8)
            for k in range(4): _disc(m, x + float(R.uniform(-.2, .2)), 1.5 + float(R.uniform(-.12, .26)), .09, Z - .024, ['#e8506a', '#f0c04a', '#f7f2e8', '#c85aa8', '#f08a3a'][int(R.integers(5))], g * .5, 6)
    elif t in ('BAKERY', 'CANDY'):
        for y in (1.1, 1.62, 2.14):
            shelf(y)
            for x in np.arange(a + .25, b - .15, .42): _disc(m, x, y + .01, .17, Z - .02, ['#c88a4a', '#a8683a', '#e0b06a'][int(R.integers(3))] if t == 'BAKERY' else ['#e8506a', '#7ac0b8', '#f0c04a', '#f7e8f0'][int(R.integers(4))], g * .4, 7, 0, math.pi, .9)
    elif t == 'CYCLES':
        for x in np.arange(a + .75, b - .5, 1.55):
            for e in (-.42, .42): _disc(m, x + e, 1.3, .34, Z - .014, '#2c2c30', 0, 12); _disc(m, x + e, 1.3, .29, Z - .02, '#e8cfa0', g * .5, 12)
            c = col(); [m.rod((x + p[0], p[1], Z - .05), (x + q[0], q[1], Z - .05), .03, .03, 4, c) for p, q in (((-.42, 1.3), (-.12, 1.75)), ((-.12, 1.75), (.3, 1.75)), ((.3, 1.75), (.42, 1.3)), ((-.12, 1.75), (0, 1.3)), ((0, 1.3), (.3, 1.75)))]
    elif t == 'TAILOR':
        for x in np.arange(a + .4, b - .3, .82): c = ['#3a4250', '#5a4a3c', '#6a3034', '#c8b890'][int(R.integers(4))]; m.poly([(x - .27, 2.05), (x - .2, 1.2), (x + .2, 1.2), (x + .27, 2.05), (x, 2.2)], Z - .02, c, g * .15); m.poly([(x - .07, 2.05), (x, 1.6), (x + .07, 2.05)], Z - .026, '#f4efe0', g * .4); F(x - .03, x + .03, .87, 1.2, '#4a3a2c', .02); _disc(m, x, 2.32, .1, Z - .02, '#d8b48c', g * .2, 6)
    elif t == 'PIANOS':
        x = (a + b) / 2; W = min(1.1, w / 2 - .1); F(x - W, x + W, 1.0, 2.05, '#241e1c', .02, .05); F(x - W, x + W, 1.42, 1.56, '#fbf6e8', .03, .6); [F(x - W + W * 2 * (i + .7) / 14, x - W + W * 2 * (i + 1.05) / 14, 1.47, 1.56, '#1c1c1e', .04, 0) for i in range(13) if i % 7 not in (2, 6)]; F(x - .3, x + .3, 1.7, 1.96, '#f0e4cc', .03, .5)
    elif t == 'CLOCKS':
        for i, (x, y) in enumerate((x, y) for y in (1.25, 2.05) for x in np.arange(a + .4, b - .25, .72)): r = .24 if i % 2 else .18; _disc(m, x, y, r + .05, Z - .014, ['#7a4a2c', '#c8a04a', '#3a342e'][i % 3], g * .2, 10); _disc(m, x, y, r, Z - .02, '#fbf4e0', g * .7, 10); F(x - .015, x + .015, y, y + r * .8, '#22262c', .03, 0); F(x, x + r * .55, y - .015, y + .015, '#22262c', .03, 0)
    elif t == 'RADIO':
        for y in (1.0, 1.8):
            shelf(y)
            for x in np.arange(a + .42, b - .3, .86): c = ['#8a5230', '#5a3020', '#c8a878'][int(R.integers(3))]; F(x - .3, x + .3, y, y + .34, c, .02); _disc(m, x, y + .34, .3, Z - .02, c, g * .2, 8, 0, math.pi, .7); _disc(m, x, y + .3, .16, Z - .028, '#e8c890', g * .6, 8)
    else:      # books, toys: upright things of many colours
        for y in (1.0, 1.55, 2.1):
            shelf(y); u = a + .08
            while u < b - .25: d = float(R.uniform(.07, .13) if t == 'BOOKS' else R.uniform(.16, .34)); F(u, u + d, y, y + float(R.uniform(.28, .4)), col(), .012); u += d + (.012 if t == 'BOOKS' else .12)


def shopbay(m, x, w, i, far, top=3.55):
    """one shop: a plinth, a lit room behind glass with goods, a door, its name on the board, a blade sign"""
    t, frame, ink, room = TRADES[i % len(TRADES)]; a, b = x - w / 2 + .12, x + w / 2 - .12; g = .52 + .2 * m.R.random(); Z = -.05
    if far: m.F(a, b, .4, top, Z, room, g); m.F(a, b, top, top + .62, -.1, frame); return
    m.F(a, b, 0, .45, -.10, tint(frame, .8)); m.F(a, b, .45, top, Z, tint(room, .72), g * .6); q = (b - a) * .13; m.F(a + q, b - q, .85, top - .4, Z - .006, room, g); m.quad((b, .45, Z - .008), (a, .45, Z - .008), (a + q, .85, Z - .008), (b - q, .85, Z - .008), '#6a4c34', g * .4)
    goods(m, t, a + q, b - q, Z - .012, g)
    for k in range(3): px = a + (b - a) * (k + .5) / 3; m.lathe(px, top - .62, Z - .16, [(.16, 0), (.05, .18)], 7, '#fff0c8', .95); m.box(px, top - .45, Z - .16, .02, .45, .02, DARK)
    for px in (a, b, x + (b - a) * .18): m.box(px, .45, Z - .03, .07, top - .45, .07, tint(frame, 1.15))
    dx = x - (b - a) * .32; m.F(dx - .48, dx + .48, .05, 2.35, Z - .04, tint(frame, .9)); m.F(dx - .34, dx + .34, .75, 2.2, Z - .05, room, g * .9)
    m.box(x, top, -.09, b - a, .66, .16, frame); m.box(x, top + .62, -.14, b - a + .06, .08, .28, tint(frame, 1.3)); _words(m, t, x, top + .13, -.185, .40, (b - a) * .8, ink, .55)
def cloth(m, x, w, far, c0, c1, y=3.5, deep=1.35):
    n = 1 if far else max(3, round(w / .5) | 1)
    for i in range(n): a, b = x - w / 2 + w * i / n, x - w / 2 + w * (i + 1) / n; c = c0 if i % 2 == 0 else c1; m.quad((b, y - .62, -deep), (a, y - .62, -deep), (a, y, -.05), (b, y, -.05), c, both=True); far or m.quad((b, y - .86, -deep), (a, y - .86, -deep), (a, y - .62, -deep), (b, y - .62, -deep), tint(c, .9), both=True)


def walls(m, W, D, H, base=LIME2, side_=.95):
    """four walls in the scene's colour; darker towards the street"""
    def f():
        m.grad((W / 2, 0, 0), (-W / 2, 0, 0), (-W / 2, H, 0), (W / 2, H, 0), '#d8d4cc', '#ffffff')
        for s in (-1, 1): x = s * W / 2; a, b = (0, D) if s > 0 else (D, 0); m.grad((x, 0, b), (x, 0, a), (x, H, a), (x, H, b), tint('#d8d4cc', side_), tint('#ffffff', side_))
        m.grad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, H, D), (-W / 2, H, D), '#d0ccc4', '#f0ece4')
    m.paint(f); m.box(0, -3.2, D / 2, W + .1, 3.7, D + .1, base); m.quad((W / 2, H + .02, 0), (-W / 2, H + .02, 0), (-W / 2, H + .02, D), (W / 2, H + .02, D), '#6a6660')
GLOWS = ['#e9bd84', '#e9bd84', '#f0cc98', '#e0a268', '#d98a4e', '#ecd9b4']
def pane(m, x0, x1, y0, y1, z, lit, far, frame=LIME, bars=0, o=.1):
    c = tint(GLOWS[int(m.R.integers(len(GLOWS)))], .82 + .3 * m.R.random()) if lit else tint(PANE, .85 + .3 * m.R.random())
    if not far: m.F(x0 - o, x1 + o, y0 - .12, y1 + o, z - .035, frame); [m.F(x - .03, x + .03, y0, y1, z - .075, tint(frame, .7)) for x in np.linspace(x0, x1, bars + 2)[1:-1]]; m.F(x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, z - .075, tint(frame, .7)); m.box((x0 + x1) / 2, y0 - .2, z - .1, x1 - x0 + 2 * o + .1, .1, .2, frame)
    m.F(x0, x1, y0, y1, z - .06, c, lit, 0 if lit else .6)
    if not far and y1 - y0 > 1.2:
        b = m.R.random()
        if b < .42: h = (y1 - y0) * (.22 + .4 * m.R.random()); m.F(x0, x1, y1 - h, y1, z - .066, tint('#d8c49c', .8 + .3 * b), lit * .55)      # a blind half down
        m.F(x0, x1, y1 - .16, y1, z - .069, tint('#3a332c', 1), 0)      # the shade of its own head
def flank(m, s, D, x, ys, h, n, p, far, w=1.2):
    """windows down a side wall and none left blank"""
    for y in ys:
        for z in np.linspace(D * .5 / n, D - D * .5 / n, n):
            g = m.R.uniform(.3, .6) if m.R.random() < p else 0; c = tint(GLOWW, .8 + .3 * m.R.random()) if g else tint(PANE, .85 + .3 * m.R.random()); a, b = (z - w / 2, z + w / 2)[::s]; X = s * (x + .05); m.quad((X, y, b), (X, y, a), (X, y + h, a), (X, y + h, b), c, g, 0 if g else .5)
            if not far: a, b = (z - w / 2 - .12, z + w / 2 + .12)[::s]; X = s * (x + .025); m.quad((X, y - .16, b), (X, y - .16, a), (X, y + h + .1, a), (X, y + h + .1, b), LIME2)
def flank0(m, s, D, x, n, far, top=3.7, trim=LIME):
    """the side wall's foot: broad shop windows between piers, a plinth, a band over them"""
    X = s * (x + .05); w = D / n
    for i in range(n): z0, z1 = w * i + .55, w * (i + 1) - .55; a, b = (z0, z1)[::s]; g = m.R.uniform(.35, .6) if m.R.random() < .75 else 0; m.quad((X, .7, b), (X, .7, a), (X, top, a), (X, top, b), '#e6b47a' if g else PANE, g, 0 if g else .5)
    a, b = (0, D)[::s]; X = s * (x + .08); [m.quad((X, y0, b), (X, y0, a), (X, y1, a), (X, y1, b), c) for y0, y1, c in ((-.2, .55, LIME2), (top + .25, top + .75, trim))]
    if not far:      # glazing bars, a sill, a cloth over every other window
        for i in range(n):
            z0, z1 = w * i + .55, w * (i + 1) - .55; [m.box(s * (x + .1), .7, z0 + (z1 - z0) * q, .07, top - .7, .07, '#4a4038') for q in (0, .5, 1)]; m.box(s * (x + .1), top - .85, (z0 + z1) / 2, .07, .07, z1 - z0, '#4a4038'); m.box(s * (x + .12), .6, (z0 + z1) / 2, .24, .12, z1 - z0 + .2, LIME)
            if i % 2 == 0:
                c = ['#7a2f28', '#2f4a3c', '#2c3a54'][(i // 2 + n) % 3]; X0, X1 = s * (x + .08), s * (x + 1.15); k = 6
                for j in range(k): u, v = z0 + (z1 - z0) * j / k, z0 + (z1 - z0) * (j + 1) / k; m.quad((X1, top - .75, u), (X1, top - .75, v), (X0, top + .1, v), (X0, top + .1, u), c if j % 2 else '#efe4cc', both=True)
    if not far: [m.box(s * (x + .06), 0, w * i if 0 < i < n else (.3 if i == 0 else D - .3), .16, top + .3, .6, trim) for i in range(n + 1)]
def rear(m, W, D, ys, h, n, p):
    for y in ys:
        for x in np.linspace(-W / 2 + W * .5 / n, W / 2 - W * .5 / n, n): g = m.R.uniform(.3, .6) if m.R.random() < p else 0; m.quad((x - .6, y, D + .05), (x + .6, y, D + .05), (x + .6, y + h, D + .05), (x - .6, y + h, D + .05), GLOWW if g else PANE, g, 0 if g else .5)
def tank(m, x, z, y, far, k=1):
    """a wooden water tank on its legs"""
    if not far: [m.box(x + a * k, y, z + b * k, .16, 2.7 * k, .16, STEEL2) for a in (-1.1, 1.1) for b in (-1.1, 1.1)]; m.box(x, y + 1.3 * k, z, 2.3 * k, .1, .1, STEEL2)
    m.box(x, y + 2.6 * k, z, 2.9 * k, .16, 2.9 * k, STEEL2); n = 6 if far else 14; m.lathe(x, y + 2.75 * k, z, [(1.45 * k, 0), (1.42 * k, 3.1 * k)], n, '#7a5c42'); m.lathe(x, y + 5.8 * k, z, [(1.6 * k, 0), (.05, 1.25 * k)], n, '#5a4636')
    if not far: [m.lathe(x, y + (2.9 + .75 * i) * k, z, [(1.48 * k, 0), (1.48 * k, .07)], n, '#4a3c30') for i in range(4)]
def firestairs(m, x, y0, hs, n, col='#3a3634', w=2.7):
    """iron landings and slanting stairs down a front"""
    for i in range(n):
        y = y0 + hs * i; m.box(x, y - .06, -.62, w, .06, 1.1, col)
        for yy in (.5, 1.0): m.box(x, y + yy, -1.15, w, .045, .045, col)
        for q in np.linspace(-w / 2, w / 2, 8): m.box(x + q, y, -1.15, .035, 1.02, .035, col)
        if i < n - 1: s = 1 if i % 2 else -1; a, b = (x - s * w * .36, y), (x + s * w * .36, y + hs); [m.quad((a[0], a[1] + e, z), (a[0], a[1] + e + .14, z), (b[0], b[1] + e + .14, z), (b[0], b[1] + e, z), col, both=True) for z in (-.42, -.92) for e in (0, .9)]; [m.box(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.67, .2, .04, .5, col) for t in np.linspace(.08, .92, 8)]
def cornice(m, W, D, y, deep=.8, h=1.1, col=LIME, far=False, teeth=True):
    m.box(0, y, D / 2 - .1, W + 2 * deep * .5, h * .45, D + deep * .9, tint(col, .9)); m.box(0, y + h * .45, D / 2 - .1, W + 2 * deep, h * .35, D + 2 * deep * .8, col); m.box(0, y + h * .8, D / 2 - .1, W + 1.6 * deep, h * .3, D + 1.5 * deep, tint(col, 1.05))
    if teeth and not far: [m.box(x, y + h * .12, -deep * .55, .22, h * .34, deep * .7, col) for x in np.arange(-W / 2 + .35, W / 2, .85)]


def loft(W, D, seed, floors=6, bays=4, h=3.9, stairs=True, tank_=True, p=.42, trim=LIME, shops=True, white=False, gable=False, arch=False):
    """big three-part windows between brick piers, shops below"""
    def f(far):
        m = V(seed); g0 = 5.0; H = g0 + h * floors + .9; walls(m, W, D, H); bw = W / bays; k0 = seed * 7 % len(TRADES)
        for i in range(bays):
            x = -W / 2 + bw * (i + .5)
            if shops:
                shopbay(m, x, bw - .5, k0 + i, far)
                if (i + seed) % 3 == 0: t = TRADES[(k0 + i) % len(TRADES)]; cloth(m, x, bw - .7, far, t[1], t[2])
            else: pane(m, x - bw * .32, x + bw * .32, .9, 3.8, 0, .6 if m.R.random() < .6 else 0, far, trim, 2)
            for j in range(floors):
                y = g0 + h * j; q = bw * .36; lit = m.R.uniform(.32, .66) if m.R.random() < p else 0
                pane(m, x - q * .52, x + q * .52, y + .75, y + h - .75, 0, lit, far, trim, 0); [pane(m, x + s * q * .82 - q * .22, x + s * q * .82 + q * .22, y + .75, y + h - .75, 0, lit if m.R.random() < .8 else 0, far, trim) for s in (-1, 1)]
                if not far and j < floors - 1: m.F(x - q, x + q, y + h - .42, y + h - .1, -.03, tint(trim, .92))
        if not far:
            for i in range(bays + 1): x = min(W / 2 - .32, max(-W / 2 + .32, -W / 2 + bw * i)); m.box(x, 0, -.09, .55, 4.55, .22, trim); m.paint(lambda x=x: m.box(x, g0, -.07, .6, H - g0 - .3, .18, '#f4efe8')); m.box(x, H - 1.6, -.14, .7, .5, .3, trim)
        m.box(0, 4.5, -.10, W + .1, .42, .34, trim); ys = [g0 + h * j + .8 for j in range(floors)]; n = max(2, round(D / 4.2)); [flank0(m, s, D, W / 2, n, far, 3.6, trim) for s in (-1, 1)]; [flank(m, s, D, W / 2, ys, h - 1.7, n if not far else max(2, n // 2), p * .8, far) for s in (-1, 1)]; rear(m, W, D, ys, h - 1.7, 3, p * .6); cornice(m, W, D, H - .1, .75, 1.2, trim, far)
        if gable:      # a stepped gable with a round light and the year's stone
            for k, (w_, h_) in enumerate(((.62, 1.6), (.4, 1.5), (.18, 1.2))): yy = H + .8 + sum(q for q in (1.6, 1.5, 1.2)[:k]); m.paint(lambda w_=w_, h_=h_, yy=yy: m.box(0, yy, .25, W * w_, h_, .6, '#f4efe8')); m.box(0, yy + h_, .2, W * w_ + .3, .2, .85, trim)
            _disc(m, 0, H + 2.3, .95, -.09, trim, 0, 6 if far else 14); _disc(m, 0, H + 2.3, .7, -.11, GLOWW, .6, 6 if far else 14)
        if arch and not far:
            for i in range(bays):
                x = -W / 2 + bw * (i + .5); q = bw * .40; y = g0 + h * floors - .72; A = np.linspace(0, math.pi, 11); m.band([(x - q * math.cos(a), y + q * .5 * math.sin(a)) for a in A], [(x - (q + .3) * math.cos(a), y + (q * .5 + .34) * math.sin(a)) for a in A], -.17, trim); m.box(x, y + q * .5 - .05, -.24, .5, .6, .2, tint(trim, 1.05))
        if tank_: tank(m, W * .2, D * .55, H + .9, far, 1.1)
        m.box(-W * .22, H + .8, D * .6, 3.4, 2.7, 3.2, '#7a6a5e')
        if stairs and not far: firestairs(m, -W / 2 + bw * (bays - .5) if seed % 2 else -W / 2 + bw * .5, g0 + .75, h, floors)
        return m
    return f
def stone(W, D, seed, floors=12, bays=5, h=3.7, setback=0, p=.45, trim=LIME, crown='cornice', shops=True, deco=None, arch=False, pil=False, iron=False):
    """a limestone or terracotta office block: base, plain shaft with paired windows, crown; the taller ones step back"""
    def f(far):
        m = V(seed); g0 = 6.4; n1 = floors - setback; H = g0 + h * n1 + .8; walls(m, W, D, H); bw = W / bays; k0 = seed * 7 % len(TRADES)
        for i in range(bays):
            x = -W / 2 + bw * (i + .5)
            if shops and not (i == bays // 2): shopbay(m, x, bw - .7, k0 + i, far, 4.0)
            else: window(m, x, .2, 4.0, bw * .5, far, 'r', .7, frame=trim, o=.3); far or m.box(x, 5.2, -.3, bw * .8, .3, 1.0, trim)
        def shaft(W, D, z0, y0, n, top=False):
            bw = W / bays; Z = z0
            for i in range(bays):
                x = -W / 2 + bw * (i + .5)
                for j in range(n):
                    y = y0 + h * j; lit = m.R.uniform(.32, .66) if m.R.random() < p else 0
                    if far: m.F(x - bw * .3, x + bw * .3, y + .7, y + h - .75, Z - .06, tint(GLOWW, .8 + .3 * m.R.random()) if lit else PANE, lit, 0 if lit else .5); continue
                    for s in (-1, 1): pane(m, x + s * bw * .19 - bw * .12, x + s * bw * .19 + bw * .12, y + .7, y + h - .75, Z, lit if m.R.random() < .75 else 0, far, trim, o=.07)
            if not far: [m.paint(lambda x=x: m.box(x, y0, Z - .10, .55, h * n, .24, '#f6f2ea')) for x in np.linspace(-W / 2 + .3, W / 2 - .3, bays + 1)]
            for i in range(bays):      # coloured panels from window to window: the front runs up in stripes
                x = -W / 2 + bw * (i + .5)
                if deco:
                    for j in range(n - 1): y = y0 + h * (j + 1); m.F(x - bw * .33, x + bw * .33, y - .72, y + .66, Z - .03, deco); far or (m.F(x - bw * .27, x + bw * .27, y - .5, y + .44, Z - .05, tint(deco, 1.35)), _disc(m, x, y - .03, .36, Z - .07, GOLD, 0, 10), [m.quad((x + a * bw * .27, y - .5, Z - .06), (x + a * bw * .27 - .1, y - .5, Z - .06), (x + a * .3 - .1, y - .03, Z - .06), (x + a * .3, y - .03, Z - .06), GOLD, both=True) for a in (-1, 1)])
                if arch and not far:      # the top floor behind round heads
                    y = y0 + h * n - .75; [m.band([(x + s * bw * .19 - bw * .12 * math.cos(q), y + bw * .12 * math.sin(q)) for q in np.linspace(0, math.pi, 9)], [(x + s * bw * .19 - (bw * .12 + .22) * math.cos(q), y + (bw * .12 + .22) * math.sin(q)) for q in np.linspace(0, math.pi, 9)], Z - .16, trim) for s in (-1, 1)]; [_disc(m, x + s * bw * .19, y, bw * .12, Z - .05, GLOWW, .4, 9, 0, math.pi) for s in (-1, 1)]
                if iron and not far and i % 2 == 0: from monaco.forms import iron as _iron; _iron(m, x - bw * .4, x + bw * .4, y0 + h + .1, far, .8, .95, '#2f3a36', trim, .4)
            if pil:      # tall half columns through the middle floors, capitals under the band
                a_, b_ = y0 + h * 2, y0 + h * (n - 1) - .3
                for x in np.linspace(-W / 2 + .3, W / 2 - .3, bays + 1): x = min(W / 2 - .5, max(-W / 2 + .5, x)); m.lathe(x, a_, Z - .12, [(.42, 0), (.34, .3), (.32, b_ - a_ - .7)], 5 if far else 9, trim); far or (m.box(x, b_ - .7, Z - .2, .95, .7, .75, tint(trim, 1.04)), m.box(x, b_ - .1, Z - .25, 1.15, .16, .95, trim), m.box(x, a_ - .1, Z - .2, .95, .4, .8, trim))
        shaft(W, D, 0, g0, n1); ys = [g0 + h * j + .8 for j in range(n1)]; n = max(2, round(D / 3.8)); [flank0(m, s, D, W / 2, n, far, 4.2, trim) for s in (-1, 1)]; [flank(m, s, D, W / 2, ys, h - 1.6, n if not far else max(2, n // 2), p * .85, far) for s in (-1, 1)]; rear(m, W, D, ys[::1 if not far else 2], h - 1.6, 4, p * .6)
        m.box(0, 5.4, -.14, W + .3, .55, .5, trim); far or [m.box(0, g0 + h * 2 - .25, -.08, W + .16, .3, .3, trim), m.box(0, H - h - .9, -.08, W + .16, .3, .3, trim)]
        cornice(m, W, D, H - .2, .7, 1.2, trim, far); y = H + .9
        if setback:
            w2, d2 = W * .66, D * .66; z2 = D * .17; y2 = y + h * setback
            def box2(): m.box(0, y, D / 2, w2, h * setback, d2, '#ffffff')
            m.paint(box2)
            for i in range(bays - 1):
                x = -w2 / 2 + w2 / (bays - 1) * (i + .5)
                for j in range(setback):
                    for zz, sg in ((D / 2 - d2 / 2 - .05, -1), (D / 2 + d2 / 2 + .05, 1)): lit = .6 if m.R.random() < p + .15 else 0; c = GLOWW if lit else PANE; a, b = x - .7, x + .7; Y0, Y1 = y + h * j + .7, y + h * j + h - .6; m.quad(*(((b, Y0, zz), (a, Y0, zz), (a, Y1, zz), (b, Y1, zz)) if sg < 0 else ((a, Y0, zz), (b, Y0, zz), (b, Y1, zz), (a, Y1, zz))), c, lit, 0 if lit else .5)
            for s in (-1, 1): flank_z(m, s, D / 2 - d2 / 2, d2, w2 / 2, [y + h * j + .7 for j in range(setback)], h - 1.3, 3, p + .1)
            m.box(0, y2, D / 2, w2 + .8, .9, d2 + .8, trim); y = y2 + .9
            if crown == 'steps':
                for q, (k, g) in enumerate(((.74, 3.0), (.5, 2.6), (.26, 3.4))): m.paint(lambda k=k, y=y, g=g: m.box(0, y, D / 2, w2 * k, g, d2 * k, '#ffffff')); m.box(0, y + g - .3, D / 2, w2 * k + .3, .35, d2 * k + .3, trim); [m.quad((x + .5, y + .5, D / 2 - d2 * k / 2 - .04), (x - .5, y + .5, D / 2 - d2 * k / 2 - .04), (x - .5, y + g - .5, D / 2 - d2 * k / 2 - .04), (x + .5, y + g - .5, D / 2 - d2 * k / 2 - .04), GLOWW, .75) for x in np.linspace(-w2 * k / 2 + 1, w2 * k / 2 - 1, 3 - q)]; y += g
                m.lathe(0, y, D / 2, [(.3, 0), (.05, 9)], 4 if far else 6, GOLD, 0, .4)
            elif crown == 'mansard': m.lathe(0, y, D / 2, [(w2 * .72, 0), (w2 * .58, 4.6), (.1, 5.2)], 4, '#4f7a70', 0, .2)
            if crown == 'copper': m.lathe(0, y, D / 2, [(w2 * .52, 0), (w2 * .34, w2 * .36), (.2, w2 * .72)], 4 if far else 8, '#6f9a86', 0, .25)
        else: m.box(W * .18, y - .3, D * .55, W * .3, 3.2, D * .3, '#8a8074'); tank(m, -W * .22, D * .6, y - .2, far, .95)
        return m
    return f
def flank_z(m, s, z0, D, x, ys, h, n, p):
    for y in ys:
        for z in np.linspace(z0 + D * .5 / n, z0 + D - D * .5 / n, n): g = .55 if m.R.random() < p else 0; a, b = (z - .7, z + .7)[::s]; X = s * (x + .05); m.quad((X, y, b), (X, y, a), (X, y + h, a), (X, y + h, b), GLOWW if g else PANE, g, 0 if g else .5)
def greystone(W, D, seed, floors=3, bay=1, p=.5, roof='flat'):
    """a house of the side streets: a stone bay, steps up to a door, an iron fence"""
    def f(far):
        m = V(seed); b0 = 1.3; h = 3.6; H = b0 + h * floors + .7; walls(m, W, D, H); bx = -W * .18 * bay; r = W * .27
        m.paint(lambda: m.lathe(bx, 0, .2, [(r, 0), (r, H + .2)], 6 if far else 8, '#f4efe6')) if not far else m.paint(lambda: m.box(bx, 0, -r * .5, r * 1.7, H + .2, r * 1.4, '#f4efe6'))
        for j in range(floors):
            y = b0 + h * j; lit = m.R.uniform(.32, .66) if m.R.random() < p else 0; z = -r * .96
            pane(m, bx - r * .34, bx + r * .34, y + .7, y + h - .7, z + .08, lit, far, LIME, o=.08); dx = W * .3 * bay
            if j: pane(m, dx - .55, dx + .55, y + .7, y + h - .7, 0, .55 if m.R.random() < p else 0, far, LIME)
            else: door(m, dx, 1.25, 2.6, far, y=y, kind='r', col=['#7a2f28', '#2f4a3c', '#2c3a54'][seed % 3], frame=LIME, lit=0); window(m, dx, y + 2.75, y + 2.95, .9, True, 's', .8, z=-.05)
            if not far: m.lathe(bx, y + h - .25, .2, [(r + .07, 0), (r + .07, .2)], 8, LIME)
        if not far:
            dx = W * .3 * bay; [m.box(dx, 0, -.35 - .3 * i, 1.7, b0 * (1 - i / 5), .32, LIME2) for i in range(5)]; [m.box(dx + s * .95, 0, -1.0, .16, b0 + .5, 1.9, LIME) for s in (-1, 1)]
        cornice(m, W, D, H, .45, .9, tint('#7a5a44', 1.1) if seed % 2 else LIME, far); ys = [b0 + h * j + .8 for j in range(floors)]; [flank(m, s, D, W / 2, ys, 1.8, 3, p * .8, far) for s in (-1, 1)]; rear(m, W, D, ys, 1.8, 2, p)
        return m
    return f
LOFTS = {'cl_1': (16, 18, dict(seed=1, floors=5, bays=4)), 'cl_2': (20, 18, dict(seed=2, floors=7, bays=5, stairs=False)), 'cl_3': (12, 17, dict(seed=3, floors=4, bays=3)), 'cl_4': (18, 18, dict(seed=4, floors=6, bays=4, tank_=False)), 'cl_5': (14, 17, dict(seed=5, floors=3, bays=3, stairs=True, tank_=False)), 'cl_6': (11, 17, dict(seed=6, floors=6, bays=2, stairs=False))}
STONES = {'cs_1': (22, 22, dict(seed=11, floors=12, bays=5)), 'cs_2': (18, 20, dict(seed=12, floors=16, bays=4, setback=4, crown='copper')), 'cs_3': (26, 24, dict(seed=13, floors=10, bays=6)), 'cs_4': (16, 20, dict(seed=14, floors=14, bays=4)), 'cs_5': (24, 24, dict(seed=15, floors=20, bays=5, setback=6))}
GREYS = {'cg_1': (7.6, 15, dict(seed=21)), 'cg_2': (8.2, 15, dict(seed=22, bay=-1)), 'cg_3': (7.2, 14, dict(seed=23, floors=2)), 'cg_4': (9, 16, dict(seed=24, floors=4, bay=-1))}
LOFTS.update({'cl_7': (17, 18, dict(seed=7, floors=5, bays=4, gable=True, arch=True, stairs=False, tank_=False)), 'cl_8': (13, 17, dict(seed=8, floors=6, bays=3, arch=True, trim='#d8c08a')), 'cl_9': (21, 18, dict(seed=9, floors=4, bays=5, gable=True, trim='#cfe0d2', stairs=False))})
STONES.update({'cs_6': (20, 22, dict(seed=16, floors=13, bays=4, deco='#1f6a5c', setback=3, crown='steps')), 'cs_7': (24, 24, dict(seed=17, floors=9, bays=5, pil=True, arch=True, iron=True)), 'cs_8': (17, 20, dict(seed=18, floors=15, bays=4, deco='#8c2f34', arch=True)), 'cs_9': (26, 24, dict(seed=19, floors=11, bays=6, pil=True, setback=3, crown='mansard', iron=True)), 'cs_0': (15, 20, dict(seed=20, floors=17, bays=3, deco='#23487a', setback=4, crown='steps'))})
for n, (W, D, a) in LOFTS.items(): thing(n, W, D, 1500, glow=[13, '#ffc27a', .8, 2.4])(loft(W, D, **a))
for n, (W, D, a) in STONES.items(): thing(n, W, D, 2200, glow=[14, '#ffc27a', .8, 2.6])(stone(W, D, **a))
for n, (W, D, a) in GREYS.items(): thing(n, W, D, 1000)(greystone(W, D, **a))


# ---- the railway's cars, and what stands in the streets
def car(end=False):
    """a carriage of an invented line: ribbed silver, a dark red band, warm windows. It runs along -z"""
    def f(far):
        m = V(5); L, W, H = 14.4, 2.75, 2.75; y = .85; m.box(0, y, 0, W, H, L, '#c3c6c4', gloss=.35); m.lathe(0, 0, 0, [(0.01, 0), (.01, .01)], 3, DARK); m.box(0, y + H, 0, W * .82, .3, L - .3, '#a4a8a8'); m.box(0, .25, 0, W * .8, .6, L * .9, DARK)
        for s in (-1, 1):
            x = s * (W / 2 + .012); Q = lambda z0, z1, y0, y1, c, g=0, e=0: m.quad(*(((x + s * e, y0, z1), (x + s * e, y0, z0), (x + s * e, y1, z0), (x + s * e, y1, z1)) if s > 0 else ((x + s * e, y0, z0), (x + s * e, y0, z1), (x + s * e, y1, z1), (x + s * e, y1, z0))), c, g, 0 if g else .4)
            Q(-L / 2, L / 2, y + .25, y + .62, '#8c2c30'); Q(-L / 2, L / 2, y + 1.02, y + 2.2, '#2c3438')
            for i in range(7 if not far else 3): n = 7 if not far else 3; z = -L / 2 + L * (i + .5) / n; w = L / n * .4; Q(z - w, z + w, y + 1.1, y + 2.1, '#ffdf9e', .85, .01)
            if not far:
                for z in (-L * .27, L * .27): Q(z - .65, z + .65, y + .1, y + 2.3, '#a8acaa', 0, .02); Q(z - .5, z - .08, y + 1.1, y + 2.1, '#ffe4ac', .85, .03); Q(z + .08, z + .5, y + 1.1, y + 2.1, '#ffe4ac', .85, .03)
                for yy in (.7, .8, .9): Q(-L / 2, L / 2, y + yy, y + yy + .03, '#8f9492', 0, .008)
        for z, sg in ((-L / 2 - .02, -1), (L / 2 + .02, 1)):
            q = lambda x0, x1, y0, y1, c, g=0, e=0: m.quad(*(((x1, y0, z + sg * e), (x0, y0, z + sg * e), (x0, y1, z + sg * e), (x1, y1, z + sg * e)) if sg < 0 else ((x0, y0, z + sg * e), (x1, y0, z + sg * e), (x1, y1, z + sg * e), (x0, y1, z + sg * e))), c, g)
            q(-1.1, -.42, y + 1.15, y + 2.1, '#2c3438'); q(.42, 1.1, y + 1.15, y + 2.1, '#2c3438'); q(-.3, .3, y + .1, y + 2.2, '#8f9492'); q(-1.2, 1.2, y + .3, y + .62, '#8c2c30')
            if end: [m.ball(e, y + .85, z + sg * .03, .13, '#fff4d8' if sg < 0 else '#e03a30', 7, glow=1) for e in (-.85, .85)]
        for z in (-L * .33, L * .33): [m.box(e, 0, z + d, .16, .72, .72, '#3a3a3a') for e in (-.72, .72) for d in (-.95, .95)]; m.box(0, .35, z, 1.7, .3, 2.4, DARK)
        return m
    return f
thing('el_car', reach=900)(car()); thing('el_cab', reach=900)(car(True))
def lamp(far):
    """a street lamp of cast iron with two globes"""
    m = V(6); c = '#33413a'; m.lathe(0, 0, 0, [(.26, 0), (.26, .12), (.17, .3), (.17, .9), (.10, 1.1), (.075, 4.3), (.12, 4.4), (.06, 4.6)], 3 if far else 9, c); m.box(0, 4.25, 0, 1.5, .08, .08, c)
    for x in (-.7, .7): m.box(x, 4.2, 0, .09, .3, .09, c); m.ball(x, 4.72, 0, .25, '#ffe3ac', 4 if far else 10, glow=1)
    return m
thing('st_lamp', reach=520, glow=[11, '#ffcf8e', 1, 4.6])(lamp)
def flaglamp(far):
    """the same lamp with two long cloths in the chapter's colour hanging from an arm"""
    m = lamp(far); m.box(0, 3.9, 0, 1.9, .06, .06, '#33413a'); m.box(0, 2.0, 0, 1.9, .05, .05, '#33413a')
    def cl():
        for s in (-1, 1):
            x = s * .55
            m.quad((x - .37, 1.75, .0), (x + .37, 1.75, .0), (x + .37, 3.9, .0), (x - .37, 3.9, .0), '#f6f6f6', 0, .03, both=True); far or m.add([(x - .37, 1.75, 0), (x, 1.75, 0), (x - .37, 1.5, 0)], [(0, 0, -1)] * 3, rgb('#dddddd'), [0, 1, 2, 0, 2, 1], 0, .03); far or m.add([(x + .37, 1.75, 0), (x, 1.75, 0), (x + .37, 1.5, 0)], [(0, 0, -1)] * 3, rgb('#dddddd'), [0, 1, 2, 0, 2, 1], 0, .03)
    m.paint(cl)
    if not far:
        for s in (-1, 1):
            for z in (-.012, .012): _disc2(m, s * .55, 3.1, .24, z, '#f6f0e0')
    return m
def _disc2(m, x, y, r, z, c, n=12): m.add([(x, y, z)] + [(x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z) for i in range(n)], [(0, 0, 1 if z > 0 else -1)] * (n + 1), rgb(c), [k for i in range(n) for k in ((0, 1 + i, 1 + (i + 1) % n) if z > 0 else (0, 1 + (i + 1) % n, 1 + i))])
thing('st_flag', reach=520, glow=[11, '#ffcf8e', 1, 4.6])(flaglamp)
def bed(cols, seed):
    """a long bed of flowers in a stone edge: a low hedge, two drifts of colour"""
    def f(far):
        m = V(seed); W, D = 8.4, 1.5; m.box(0, 0, 0, W, .30, D, '#b9b2a2'); m.box(0, .24, 0, W - .3, .16, D - .3, '#4a5a34'); R_ = m.R
        if far:
            for i in range(6): x = -W / 2 + .8 + 1.36 * i; m.box(x, .36, 0, 1.3, .30, D - .5, cols[i % len(cols)])
            return m
        for i in range(17): x = -W / 2 + .45 + .47 * i; m.lathe(x, .30, -.12 * (i % 2), [(.34, 0), (.38, .14), (.22, .34), (.03, .42)], 7, ('#4f7440', '#5b8248', '#466a3a')[i % 3])
        for i in range(150):
            x = R_.uniform(-W / 2 + .3, W / 2 - .3); z = R_.uniform(-.55, .55); y = .60 + .12 * R_.random(); c = cols[int((x + W / 2) / W * 3.99) % len(cols)] if R_.random() < .85 else '#fbf6ea'; r = R_.uniform(.055, .095); m.lathe(x, y, z, [(r * .5, -.05), (r, 0), (.01, .05)], 5, c, .06)
        return m
    return f
thing('st_bed0', reach=420)(bed(['#f0b83a', '#e8573a', '#f6e8c8'], 41)); thing('st_bed1', reach=420)(bed(['#d8447a', '#f0a0c0', '#8a5ac0'], 42)); thing('st_bed2', reach=420)(bed(['#3f6fd0', '#f4f0e4', '#f0c84a'], 43))
def hut(c):
    """a bathing hut on the sand: striped boards, a pitched roof, a flag"""
    def f(far):
        m = V(44); W, D, H = 2.2, 2.4, 2.3; n = 1 if far else 7
        for i in range(n): a, b = -W / 2 + W * i / n, -W / 2 + W * (i + 1) / n; col = c if i % 2 == 0 else '#f8f2e4'; m.F(a, b, .25, H, 0, col); m.quad((a, .25, D), (b, .25, D), (b, H, D), (a, H, D), col)
        for s in (-1, 1):
            for i in range(n): a, b = D * i / n, D * (i + 1) / n; col = c if i % 2 == 0 else '#f8f2e4'; m.quad((s * W / 2, .25, a), (s * W / 2, .25, b), (s * W / 2, H, b), (s * W / 2, H, a), col, both=True)
            m.quad((s * (W / 2 + .25), H - .12, -.3), (s * (W / 2 + .25), H - .12, D + .2), (0, H + .95, D + .2), (0, H + .95, -.3), tint(c, .8), both=True)
        for z in (0, D): m.add([(-W / 2, H, z), (W / 2, H, z), (0, H + .85, z)], [(0, 0, -1 if z == 0 else 1)] * 3, rgb('#f8f2e4'), [0, 2, 1] if z == 0 else [0, 1, 2])
        m.box(0, 0, D / 2 - .3, W + .3, .25, D + .9, '#a08058'); m.F(-.42, .42, .3, 2.0, -.02, tint(c, .62)); m.F(-.12, .12, 1.4, 1.7, -.03, '#f8f2e4'); m.box(0, H + .9, 0, .04, 1.3, .04, '#e8e0d0'); m.quad((0, H + 1.75, 0), (.75, H + 1.95, 0), (.75, H + 2.05, 0), (0, H + 2.2, 0), c, both=True); return m
    return f
for _i, _c in enumerate(('#d8483a', '#1f8f98', '#e8b030', '#2f5fa8')): thing(f'bh_hut{_i}', reach=520)(hut(_c))
def tier(rows, W=12.0):
    """wooden steps for a crowd: a cloth in the chapter's colour along the front, a rail behind"""
    def f(far):
        m = V(31); D = rows * .85 + .4
        m.paint(lambda: m.F(-W / 2, W / 2, 0, .95, -.02, '#ffffff', 0, .03))
        for r in range(rows): y = .55 + .42 * r; z = .35 + .85 * r; m.quad((W / 2, y + .4, z), (-W / 2, y + .4, z), (-W / 2, y + .4, z + .87), (W / 2, y + .4, z + .87), '#a8875c'); m.F(-W / 2, W / 2, y, y + .4, z, '#7a5f40')
        for s in (-1, 1): x = s * W / 2; P = [(0, 0), (D, 0), (D, .55 + .42 * rows)]; a, b, c = [(x, h, z) for z, h in P]; m.quad(a, b, c, (x, .95, 0), '#6a5238', both=True)
        m.quad((-W / 2, 0, D), (W / 2, 0, D), (W / 2, .95 + .42 * rows, D), (-W / 2, .95 + .42 * rows, D), '#5f4a34')
        if not far: [m.box(x, .9 + .42 * (rows - 1), D - .05, .07, 1.2, .07, '#33413a') for x in np.linspace(-W / 2, W / 2, 7)]; m.box(0, 2.05 + .42 * (rows - 1), D - .05, W, .07, .07, '#33413a')
        return m
    return f
for _r in (4, 5, 6): thing(f'st_tier{_r}', reach=700)(tier(_r))
def hydrant(far): m = V(7); m.lathe(0, 0, 0, [(.17, 0), (.15, .1), (.13, .5), (.16, .55), (.08, .72), (.02, .76)], 5 if far else 9, '#b8392c'); far or [m.lathe(0, .42, 0, [(.06, 0), (.06, .22)], 6, '#c84a38', axis=a) for a in ((1, 0, 0), (-1, 0, 0), (0, 0, -1))]; return m
thing('st_hydrant', reach=180)(hydrant)
def box_(far): m = V(8); m.box(0, .12, 0, .52, .95, .48, '#2f5a7a'); m.lathe(0, 1.07, -.24, [(.26, 0), (.26, .48)], 9, '#2f5a7a', axis=(0, 0, 1)); m.box(0, 0, 0, .44, .14, .4, DARK); return m
thing('st_box', reach=180)(box_)
def planter(far):
    from monaco.forms import mound, flowers
    m = V(9); m.box(0, 0, 0, 1.7, .55, .8, '#8f8a80'); m.box(0, .5, 0, 1.8, .08, .9, LIME); far or [(mound(m, x, .85, 0, .38, 12), flowers(m, x, .85, 0, .38, 10, ['#e8663c', '#f0c04a', '#c8384a'], .08, lite=True)) for x in (-.5, 0, .5)]; far and m.box(0, .55, 0, 1.6, .5, .6, '#6a8a48'); return m
thing('st_planter', reach=260)(planter)

def underlamp(col):
    """a lamp on the lower road's ceiling: what it throws on the road (its housing is laid by ways.py)"""
    def f(far): m = V(3); m.box(0, 0, 0, .3, .06, .3, col, glow=1); return m
    return f
thing('lo_amber', reach=420, glow=[10, '#ffab4e', 1.25, .6])(underlamp('#ffb864')); thing('lo_green', reach=420, glow=[10, '#8df0a4', 1.05, .6])(underlamp('#a8f0b8'))
def news(far):
    """a news stand: a green hut, papers and magazines in rows"""
    m = V(12); m.box(0, 0, 0, 2.4, 2.5, 1.3, '#2f5546'); m.box(0, 2.5, -.25, 2.8, .14, 2.0, '#24443a'); m.F(-1.05, 1.05, .9, 2.2, -.66, '#ffd9a0', .6)
    for i in range(0 if far else 12): x, y = -.86 + .34 * (i % 6), 1.0 + .55 * (i // 6); m.F(x - .13, x + .13, y, y + .42, -.69, ['#c8463a', '#f4efe0', '#2f6f96', '#e2b04a', '#7a4a6a'][i % 5], .25)
    m.box(0, 0, -.9, 2.2, .8, .5, '#3c6a58'); far or [m.box(-.8 + .4 * i, .8, -.9, .3, .14, .4, '#efe9da') for i in range(5)]; return m
thing('st_news', reach=260, glow=[6, '#ffd09a', .6, 2])(news)


# ---- the finds: a bass player's pitch, the pigeon man's bench, the stage door, the heron
def bass(far):
    """a double bass on its spike beside a stool, an open case with coins, a lamp on a wire"""
    m = V(21); w = '#a8562c'; n = 7 if far else 14
    for y, r in ((.62, .42), (1.18, .32)): m.lathe(0, y, -.02, [(r, 0), (r + .02, .06), (r + .02, .22), (r, .28)], n, w, axis=(0, 0, 1))
    m.box(0, .75, .12, .5, .45, .27, tint(w, .95)); m.box(0, 1.3, .06, .09, .85, .09, '#2c2420'); m.lathe(0, 2.15, .06, [(.07, 0), (.09, .1), (.04, .22)], 6, '#6a3a22'); m.box(0, 0, .12, .04, .3, .04, '#c9ced1'); far or [m.box(x, .55, -.05, .012, 1.6, .012, '#f0e6d0') for x in (-.045, -.015, .015, .045)]
    m.box(1.15, 0, -.75, 1.5, .16, .6, '#2f2a28'); m.box(1.15, .16, -.75, 1.36, .03, .46, '#8c2c30'); far or [m.lathe(.7 + .17 * i, .19, -.8 + .07 * (i % 3), [(.05, 0), (.05, .015)], 6, '#ffd45a', glow=.2) for i in range(6)]
    m.lathe(-1.0, 0, .2, [(.2, 0), (.2, .7), (.24, .74), (.24, .8)], 8, '#6a4a34'); m.lathe(1.9, 0, .4, [(.16, 0), (.03, .05), (.03, 2.3)], 6, '#2c2c30'); m.ball(1.9, 2.45, .4, .2, '#ffe0a0', 7, glow=1); return m
thing('fd_bass', reach=420, glow=[8, '#ffd090', 1.1, 2.3])(bass)
def bench(far):
    """the pigeon man's bench, his bag of seed, birds on its back"""
    m = V(22); [m.box(0, .45 + .0 * i, -.18 + .13 * i, 1.9, .05, .1, '#8a5c38') for i in range(4)]; [m.box(0, .66 + .15 * i, .3, 1.9, .1, .05, '#8a5c38') for i in range(3)]; [m.box(x, 0, .05, .08, .45, .6, '#2f3a36') for x in (-.8, .8)]; m.box(.6, .5, 0, .34, .4, .24, '#c9a86a')
    for i in range(0 if far else 9): x, y, z = ((-.8 + .27 * i, 1.08, .3) if i < 5 else (-1.5 + .7 * (i - 5), .02, -.9)); g = ['#8a94a0', '#a8aeb6', '#d8d8d6'][i % 3]; m.lathe(x, y + .1, z - .12, [(.02, -.1), (.075, 0), (.07, .14), (.02, .3)], 6, g, axis=(0, .15, 1)); m.ball(x, y + .22, z - .13, .05, '#5a7a6e', 6)
    return m
thing('fd_bench', reach=300)(bench)
def stagedoor(far):
    """a brick porch with a green door ajar, a lamp in a cage and two painted words"""
    from .sights import _words
    m = V(23); m.box(0, 0, .45, 3.6, 4.4, 1.1, '#8c4c40'); m.box(0, 4.4, .4, 3.9, .22, 1.4, LIME); m.F(-.95, .95, .12, 2.75, -.12, '#ffd9a0', .7); m.box(-.5, .12, -.2, .92, 2.6, .08, '#3f6a58'); m.box(1.25, .12, -.55, .08, 2.6, .9, '#3f6a58'); m.box(0, 0, -.5, 2.6, .14, 1.0, '#a39e93')
    m.F(-1.45, 1.45, 3.0, 3.75, -.13, '#f4ead0', .55); far or _words(m, 'STAGE DOOR', 0, 3.17, -.17, .42, 2.6, '#8c2c30'); m.rod((0, 4.1, -.1), (0, 4.1, -.7), .03, .03, 5, '#2c2c30'); m.ball(0, 3.98, -.7, .17, '#ffe6b0', 7, glow=1); return m
thing('fd_door', reach=420, glow=[10, '#ffd090', 1.1, 3.6])(stagedoor)
def heron(far):
    """a grey heron on an old mooring post"""
    m = V(24); n = 6 if far else 10; m.lathe(0, -3, 0, [(.26, -8), (.26, 0), (.24, 4.7), (.05, 4.78)], n, '#5a4636'); y = 1.78; g = '#72838f'
    [m.box(x, y, 0, .035, .62, .035, '#c8a45a') for x in (-.07, .07)]; m.lathe(0, y + .74, .3, [(.02, -.12), (.15, .05), (.2, .3), (.13, .6), (.03, .8)], n, g, axis=(0, .32, -1)); m.lathe(0, y + .9, -.42, [(.15, 0), (.10, .25), (.09, .6), (.10, .7)], n, '#eef2f4', axis=(0, 1, .12)); m.ball(0, y + 1.65, -.36, .14, '#e8ecee', 7); m.box(0, y + 1.69, -.3, .05, .05, .3, '#22262c'); m.lathe(0, y + 1.64, -.42, [(.06, 0), (.008, .6)], 5, '#e2a63c', axis=(0, -.12, -1)); return m
thing('fd_heron', reach=420)(heron)
