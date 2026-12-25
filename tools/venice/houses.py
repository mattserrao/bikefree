"""Venice's palaces and houses, Burano's painted houses, and the roofs behind them. Each thing's front stands at z 0; walls take the scene's colour."""
from .forms import *
THINGS, GLOW, REACH, FOOT, SIZE = {}, {}, {}, {}, {}
def thing(name, W=0, D=0, reach=900, foot=0, glow=None):
    def f(fn):
        THINGS[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if W: SIZE[name] = (W, D)
        if glow: GLOW[name] = glow
        return fn
    return f
def lamps(m, p=.5): return .85 if m.R.random() < p else 0
WHITE = '#ffffff'


def palace(W, D, seed, kind, floors, mid, side, water=True, hs=(4.6, 5.2, 4.6), top=2.9, shut=None, stone=False, chim=2, deck=False, bal2=False, half=None):
    """ground floor, noble floors with a loggia of `mid` lights between single windows, a low top floor"""
    def f(far):
        m = V(seed); H = hs[0] + sum(hs[1 + i] for i in range(floors)) + top; walls(m, W, D, H, MARBLE if stone else WHITE, tint(MARBLE, .82) if stone else '#c9c0b8'); corners(m, W, H, far)
        c = -W * .14 if half == 'l' else W * .14 if half == 'r' else 0; lw = mid * 1.18; y = hs[0]
        door(m, c, 2.5 if W > 11 else 1.9, 3.5, far, kind='g' if kind == 'g' else 'r', water=water, y=-.15 if water else 0)
        side_x = [x for x in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, side) if abs(x - c) > lw / 2 + .9]
        for x in side_x: window(m, x, 1.5, 2.6, .85, far, 's', lamps(m, .4), shut=None)
        m.box(0, y - .3, -.08, W + .1, .26, .22, ISTRIA)
        for i in range(floors):
            h = hs[1 + i]; g = lamps(m, .75); loggia(m, c, y + .75, y + h * .60, lw, mid, far, kind, g, bal=i == 0 or bal2, quatre=i == 0)
            for x in side_x: window(m, x, y + .85, y + h * .58, 1.02, far, kind, lamps(m, .62), shut=shut)
            if i == 0 and W > 13 and side_x: [balcony(m, x - .95, x + .95, y + .72, far, .7) for x in (side_x[0], side_x[-1])]
            y += h; m.box(0, y - .22, -.06, W + .1, .2, .18, ISTRIA)
        for x in np.linspace(-W / 2 + 1.5, W / 2 - 1.5, max(side, round(W / 2.6))): window(m, x, y + .7, y + 1.75, .8, far, 's' if kind != 'r' else 'r', lamps(m, .35), sill=not far)
        cornice(m, W, D, H - .3); roof(m, W, D, H, far)
        for k in range(chim): chimney(m, (-1) ** k * W * (.30 - .03 * k), D * (.28 + .3 * (k % 2)), H + .3, 2.6 + .5 * (k % 2), far)
        if deck: altana(m, W * .12, D * .4, H + 1.6, far)
        backwall(m, W, D, (1.3, hs[0] + 1, hs[0] + hs[1] + 1, H - top + .7)); far and [window_side(m, s, W, zz, yy, far, lamps(m, .25)) for s in (-1, 1) for zz in (D * .28, D * .72) for yy in (1.3, hs[0] + 1, hs[0] + hs[1] + 1)]
        if not far:
            for x in side_x[:1]: m.lathe(x + .75, hs[0] + 1.6, -.28, [(.05, 0), (.13, .1), (.15, .4), (.03, .5)], 6, '#ffdca0', .9)
            for s in (-1, 1): [window_side(m, s, W, zz, yy, far, lamps(m, .3)) for zz in np.linspace(2.5, D - 2.5, 3) for yy in (1.3, hs[0] + 1, hs[0] + hs[1] + 1, H - top + .7)]; [m.box(0, yy, D / 2, W + .12, .2, D + .12, ISTRIA2) for yy in (hs[0] - .2, hs[0] + hs[1] - .2)]
        return m
    return f
SHUT = ['#3f5a48', '#5a3a2a', '#4a5a4c', '#6a7a6a', '#7a4a34']
def backwall(m, W, D, rows):      # the back of a house: plain windows, near and far alike
    for y in rows:
        for x in np.arange(-W / 2 + 1.7, W / 2 - 1.2, 3.1):
            for e, w, y0, y1, c in ((.03, .68, -.14, 1.9, ISTRIA), (.07, .48, 0, 1.75, '#2f3f49')): m.quad((x - w, y + y0, D + e), (x + w, y + y0, D + e), (x + w, y + y1, D + e), (x - w, y + y1, D + e), c)
def leaf(m, x, y, z, h, w, col, s):      # a flat piece on a side wall, its one face outwards
    a, b = (z - w / 2, z + w / 2)[::s]; m.quad((x, y, b), (x, y, a), (x, y + h, a), (x, y + h, b), col, both=False); n = m.N[-1]; (n[0] * s < 0) and m.I.__setitem__(slice(-6, None), m.I[-6:][::-1]); m.N[-4:] = [(s, 0, 0)] * 4
def window_side(m, s, W, z, y, far, lit=0):      # a plain window in a side wall
    x = s * (W / 2 + .02); a, b = (z - .5, z + .5)[::s]; c = tint(LIT, .9) if lit else GLASS
    if far: leaf(m, x + s * .03, y - .12, z, 2.0, 1.34, ISTRIA, s); leaf(m, x + s * .07, y, z, 1.75, 1.0, c if lit else '#2f3f49', s); return
    m.quad((x + s * .03, y - .15, b + s * .18), (x + s * .03, y - .15, a - s * .18), (x + s * .03, y + 1.9, a - s * .18), (x + s * .03, y + 1.9, b + s * .18), ISTRIA, both=True); m.quad((x + s * .06, y, b), (x + s * .06, y, a), (x + s * .06, y + 1.75, a), (x + s * .06, y + 1.75, b), c, lit, 0 if lit else .4, both=True)
    if not far:      # its sill, its bars and its shutters
        col = SHUT[int(W * 10) % len(SHUT)]; m.box(x + s * .1, y - .28, z, .26, .14, 1.4, ISTRIA); leaf(m, x + s * .09, y, z, 1.75, .06, '#4a3a2c', s); leaf(m, x + s * .09, y + 1.05, z, .06, 1.0, '#4a3a2c', s); [leaf(m, x + s * .08, y - .05, z + q * .98, 1.85, .56, col, s) for q in (-1, 1)]


for n, W, D, a in (('ve_p1', 15, 14, dict(seed=1, kind='g', floors=2, mid=5, side=6, chim=2)), ('ve_p2', 20, 15, dict(seed=2, kind='g', floors=2, mid=7, side=8, chim=3, bal2=True)), ('ve_p3', 17, 14, dict(seed=3, kind='r', floors=2, mid=4, side=6, stone=True, chim=2)),
                  ('ve_p4', 9.5, 13, dict(seed=4, kind='g', floors=2, mid=3, side=4, chim=1, half='r', deck=True)), ('ve_p5', 24, 17, dict(seed=5, kind='r', floors=2, mid=9, side=10, hs=(5.6, 6.2, 5.6), stone=True, chim=2, bal2=True)),
                  ('ve_p6', 12.5, 13, dict(seed=6, kind='g', floors=2, mid=4, side=5, shut='#3f5a48', chim=2, half='l')), ('ve_p7', 14, 14, dict(seed=7, kind='r', floors=2, mid=3, side=6, shut='#4a5a4c', hs=(4.2, 4.6, 4.2), chim=2, deck=True)), ('ve_p8', 11, 12, dict(seed=8, kind='g', floors=3, mid=3, side=4, hs=(4.2, 4.4, 4.2, 3.8), chim=1))):
    thing(n, W, D, 1000)(palace(W, D, **a))


def plain(W, D, seed, floors, cols, shop=False, shut='#3f5a48', h=3.1, rise=None, flowers=True, kind='s', deck=False, awn=None, wares='books'):
    """a house on a quay or a back street: shutters, flower boxes, a shop below"""
    def f(far):
        m = V(seed); H = 3.7 + h * (floors - 1); walls(m, W, D, H, WHITE, '#c4bab0'); X = list(np.linspace(-W / 2 + 1.35, W / 2 - 1.35, cols)); dx = X[cols // 2] if not shop else X[-1]
        door(m, dx, 1.3, 2.75, far, kind='r', col=['#3a4c3c', '#5a3626', '#2f4454'][seed % 3])
        if shop:
            a, b = -W / 2 + .7, X[-1] - 1.15; m.box((a + b) / 2, 0, -.04, b - a + .5, 3.0, .12, ISTRIA2)
            m.F(a, b, .55, 2.65, -.13, ['#e0a45c', '#d8b070', '#c98f5a'][seed % 3], .42); m.F(a, b, 1.95, 2.65, -.135, '#8a5a34', .3); m.box((a + b) / 2, 0, -.2, b - a, .55, .24, ['#33483e', '#5a2f26', '#2f3f52'][seed % 3])
            if wares != 'books': m.F(a, b, .55, 2.65, -.136, {'masks': '#8a2f3a', 'glass': '#cfe0dc', 'bread': '#f0c27a', 'lace': '#5f7f8a'}[wares], .42 if wares != 'glass' else .55)
            if not far:
                if wares == 'masks':
                    for i in range(int((b - a) / .52)):
                        for j in (0, 1): x, y_ = a + .34 + i * .52, 1.05 + .8 * j; m.ball(x, y_, -.17, .17, ['#fbf7ee', GOLD, '#fbf7ee', '#c9b8e0'][(i + j) % 4], 8, .4, sy=1.3); [m.box(x + e, y_ + .03, -.345, .07, .03, .02, '#1a1416') for e in (-.07, .07)]; m.quad((x - .16, y_ + .16, -.2), (x + .16, y_ + .16, -.2), (x + .24, y_ + .44, -.2), (x - .24, y_ + .44, -.2), [GOLD, '#b8322a', '#2f6a8a'][(i + j) % 3], .35, both=True)
                elif wares == 'glass':
                    for y_ in (.57, 1.25, 1.92):
                        m.box((a + b) / 2, y_ - .04, -.17, b - a, .04, .12, '#e8f0ee', glow=.3)
                        for i in range(int((b - a) / .36)): c = ['#d8343a', '#2f8fc4', '#f0b02a', '#2f9a6a', '#8a4ab0', '#19a7b0'][m.R.integers(6)]; h_ = .28 + .2 * m.R.random(); m.lathe(a + .22 + i * .36, y_, -.17, [(.05, 0), (.11, h_ * .35), (.04, h_ * .7), (.09, h_)], 6, c, .5, .5)
                elif wares == 'bread':
                    for y_ in (.57, 1.2, 1.8):
                        m.box((a + b) / 2, y_ - .04, -.17, b - a, .05, .14, '#7a4a26', glow=.15)
                        for i in range(int((b - a) / .30)): m.ball(a + .2 + i * .30, y_ + .1, -.18, .115, ['#b06a2a', '#d09a4a', '#8a4a20', '#e8d0a0'][m.R.integers(4)], 6, .3, sy=.8 + .5 * m.R.random())
                elif wares == 'lace':
                    for i in range(int((b - a) / .8)): x = a + .5 + i * .8; [m.poly([(x + r_ * math.cos(t), 1.6 + r_ * math.sin(t)) for t in np.linspace(0, 6.283, 11)[:-1]], -.15 - .006 * k_, c, .45) for k_, (r_, c) in enumerate(((.34, '#ffffff'), (.25, '#7f97a0'), (.17, '#ffffff'), (.08, '#7f97a0')))]
                for x in np.linspace(a, b, 4): m.box(x, .55, -.2, .07, 2.1, .1, ['#33483e', '#5a2f26', '#2f3f52'][seed % 3])
                cols_ = [] if wares != 'books' else ['#b8543a', '#d9a94a', '#4f7a7a', '#c98a7a', '#efe4cc', '#7a8a58']; cols_ and [m.box((a + b) / 2, y_, -.17, b - a, .04, .1, '#5a3c26', glow=.12) for y_ in (1.22, 1.72)]
                for i in range(int((b - a) / .26) if cols_ else 0):
                    x = a + .16 + i * .26
                    for y_ in (.57, 1.26, 1.76): hh = .12 + .22 * m.R.random(); m.R.random() < .8 and m.box(x, y_, -.17, .13 + .07 * m.R.random(), hh, .06, cols_[m.R.integers(6)], glow=.22)
            def aw():
                m.quad((b + .2, 2.75, -.1), (a - .2, 2.75, -.1), (a - .2, 2.2, -1.65), (b + .2, 2.2, -1.65), awn or '#a8442f', .03, both=True); m.quad((b + .2, 1.95, -1.65), (a - .2, 1.95, -1.65), (a - .2, 2.2, -1.65), (b + .2, 2.2, -1.65), tint(awn or '#a8442f', .85), .03, both=True)
                if not far: k = int((b - a) / .5); [m.quad((a + (i + .5) * .5, 2.76, -.1), (a + i * .5, 2.76, -.1), (a + i * .5, 2.21, -1.66), (a + (i + .5) * .5, 2.21, -1.66), '#f0e6d2', .03) for i in range(k)]
            aw()
        else: [window(m, x, 1.25, 2.55, .95, far, 's', lamps(m, .3), shut=shut) for x in X if x != dx]
        for q in range(1, floors):
            y = 3.7 + h * (q - 1)
            for x in X:
                window(m, x, y + .75, y + 2.3, .98, far, kind, lamps(m, .42), shut=shut)
                if flowers and not far and m.R.random() < .45: m.box(x, y + .56, -.32, 1.1, .2, .26, BRICK2); [m.ball(x + e, y + .84, -.36, .15 + .05 * m.R.random(), ['#d8455a', '#e8788a', '#f0e6e0', '#c23b74', '#5d7a40'][m.R.integers(5)], 5) for e in np.linspace(-.45, .45, 6)]
        if far and flowers: pass
        cornice(m, W, D, H - .22, h=.24, o=.14); roof(m, W, D, H, far, rise); chimney(m, W * .28, D * .35, H + .2, 2.3, far)
        if deck: altana(m, -W * .1, D * .45, H + 1.3, far)
        [m.box(0, yy - .75, D / 2, W + .10, .16, D + .10, ISTRIA2) for yy in np.arange(4.6, H - 1.8, h)[:1 if far else 9]]
        backwall(m, W, D, (1.0, *np.arange(4.6, H - 1.8, h))); far and [window_side(m, s, W, zz, yy, far, lamps(m, .2)) for s in (-1, 1) for zz in (D * .28, D * .72) for yy in (1.0, *np.arange(4.6, H - 1.8, h))]
        if not far: [window_side(m, s, W, zz, yy, far, lamps(m, .3)) for s in (-1, 1) for zz in (D * .2, D * .5, D * .8) for yy in (1.0, *np.arange(4.6, H - 1.8, h))]
        return m
    return f
for n, W, D, a in (('ve_h1', 8.6, 11, dict(seed=11, floors=4, cols=3)), ('ve_h2', 11, 11, dict(seed=12, floors=3, cols=4, shop=True)), ('ve_h3', 7, 10, dict(seed=13, floors=3, cols=3, deck=True)), ('ve_h4', 9.6, 11, dict(seed=14, floors=4, cols=4, shut='#5a4030')),
                  ('ve_h5', 8, 10, dict(seed=15, floors=3, cols=3, shop=True, awn='#2f6a6a')), ('ve_h6', 12.5, 12, dict(seed=16, floors=4, cols=5, shop=True, awn='#c98a2f', deck=True)), ('ve_h7', 10, 11, dict(seed=17, floors=3, cols=4, shop=True, awn='#7a2438', wares='masks')),
                  ('ve_h8', 11.5, 11, dict(seed=18, floors=4, cols=4, shop=True, awn='#2f5f8a', wares='glass')), ('ve_h9', 9, 10, dict(seed=19, floors=3, cols=3, shop=True, awn='#c9742f', wares='bread'))): thing(n, W, D, 900)(plain(W, D, **a))


def mass(W, D, H, seed):      # roofs behind the front rows, seen over them and from the bridges
    def f(far):
        m = V(seed); m.paint(lambda: [m.quad(*q, c) for q, c in (((( W / 2, -1, 0), (-W / 2, -1, 0), (-W / 2, H, 0), (W / 2, H, 0)), WHITE), (((-W / 2, -1, D), (W / 2, -1, D), (W / 2, H, D), (-W / 2, H, D)), WHITE), (((W / 2, -1, D), (W / 2, -1, 0), (W / 2, H, 0), (W / 2, H, D)), '#efe8e0'), (((-W / 2, -1, 0), (-W / 2, -1, D), (-W / 2, H, D), (-W / 2, H, 0)), '#efe8e0'))])
        for y in np.arange(H - 2.6, 2 if not far else 5, -3.2):
            for x in np.arange(-W / 2 + 1.6, W / 2 - 1, 3.1):
                g = lamps(m, .22)
                for z, s in ((-.04, 1), (D + .04, -1)): a, b = (x + .5, x - .5)[::s]; m.quad((a, y, z), (b, y, z), (b, y + 1.6, z), (a, y + 1.6, z), LIT if g else '#3f4b50', g); m.quad((a, y - .0, z), (b, y - .0, z), (b, y - .16, z), (a, y - .16, z), ISTRIA, both=True) if not far else None
            for z in np.arange(1.6, D - 1, 3.4):
                for s in (-1, 1): a, b = (z + .5, z - .5)[::s]; m.quad((s * (W / 2 + .04), y, a), (s * (W / 2 + .04), y, b), (s * (W / 2 + .04), y + 1.6, b), (s * (W / 2 + .04), y + 1.6, a), '#4a5558')
        m.box(0, H - 3.5, D / 2, W + .12, .18, D + .12, ISTRIA2)
        if not far:      # shutters, windows down at the pavement, and a door
            [window_side(m, s_, W, zz, 1.0, far) for s_ in (-1, 1) for zz in np.arange(2.2, D - 1.4, 4.6)]; [window(m, x, 1.1, 2.6, .95, far, 's', shut=SHUT[seed % len(SHUT)]) for x in np.arange(-W / 2 + 2.2, W / 2 - 1.5, 4.2) if abs(x) > 1.8]
            sh = SHUT[seed % len(SHUT)]
            for y in np.arange(H - 2.6, 2, -3.2):
                for x in np.arange(-W / 2 + 1.6, W / 2 - 1, 3.1): [m.F(x + q * .82 - .26, x + q * .82 + .26, y - .04, y + 1.66, -.09, sh) for q in (-1, 1)]; [m.quad((x + q * .82 - .26, y - .04, D + .09), (x + q * .82 + .26, y - .04, D + .09), (x + q * .82 + .26, y + 1.66, D + .09), (x + q * .82 - .26, y + 1.66, D + .09), sh) for q in (-1, 1)]
                for z in np.arange(1.6, D - 1, 3.4): [leaf(m, s_ * (W / 2 + .09), y - .04, z + q * .82, 1.7, .52, sh, s_) for q in (-1, 1) for s_ in (-1, 1)]
            door(m, 0, 1.4, 2.8, far, kind='r', col='#3a4c3c')
        roof(m, W, D, H, far); [chimney(m, x, z, H + .4, 2.4, True) for x, z in ((-W * .25, D * .3), (W * .3, D * .6))]
        return m
    return f
for n, W, D, H in (('ve_m1', 18, 16, 13), ('ve_m2', 24, 14, 14.5), ('ve_m3', 14, 20, 11.5), ('ve_m4', 28, 18, 13.5)): thing(n, W, D, 1500)(mass(W, D, H, int(n[-1]) + 30))


# ---------------------------------------------------------------------------------------------------------------- Burano
def cottage(W, D, seed, floors, cols, shut='#2f5a40', dcol='#2f5a40', kind='s', stripe=False, boxes=True, tall=0):
    def f(far):
        m = V(seed); m.flat = far; H = 3.05 + 2.75 * (floors - 1) + tall; walls(m, W, D, H, WHITE, '#e2dcd6'); w = '#f7f4ec'; X = list(np.linspace(-W / 2 + 1.05, W / 2 - 1.05, cols)) if cols > 1 else [0]; dx = X[seed % cols]
        P = [(dx - .62, .05), (dx - .62, 2.35), (dx + .62, 2.35), (dx + .62, .05)]; m.F(dx - .62, dx + .62, .05, 2.35, -.04, dcol)      # the door in its broad white frame, a striped curtain before it
        for x in (dx - .74, dx + .74): m.box(x, 0, -.06, .24, 2.35, .16, w)
        m.box(dx, 2.35, -.06, 1.72, .26, .18, w); m.box(dx, 0, -.18, 1.6, .14, .4, ISTRIA2)
        if stripe:
            for i in range(8 if not far else 4): q = 1.24 / (8 if not far else 4); m.F(dx - .62 + i * q, dx - .62 + (i + 1) * q, .12, 2.33, -.10, ['#f4ead2', '#3a6ea0', '#f4ead2', '#d8803a'][i % 4])
        for q in range(floors):
            y = 3.05 + 2.75 * (q - 1) if q else 0
            for x in X:
                if q == 0 and x == dx: continue
                yy = y + (.95 if q == 0 else .8); m.box(x, yy - .16, -.06, 1.3, 1.72, .12, w); g = lamps(m, .2); m.F(x - .44, x + .44, yy, yy + 1.4, -.13, LIT if g else '#3b4c55', g, 0 if g else .5)
                if not far: m.box(x, yy, -.14, .05, 1.4, .05, w); m.box(x, yy + .8, -.14, .88, .05, .05, w); m.box(x, yy - .2, -.14, 1.42, .1, .3, w)
                for s in (-1, 1):
                    m.box(x + s * .93, yy - .04, -.08, .5, 1.5, .07, shut)
                    if not far: [m.box(x + s * .93, yy + .1 + k * .19, -.125, .4, .04, .03, tint(shut, 1.35)) for k in range(7)]
                if boxes and (q or m.R.random() < .7) and m.R.random() < .75:
                    m.box(x, yy - .36, -.3, 1.05, .2, .24, BRICK2); c = ['#e0405a', '#f07a90', '#f4e8e8', '#e8a02c', '#c23b8a'][m.R.integers(5)]
                    if far: m.box(x, yy - .18, -.3, 1.1, .22, .3, c)
                    else: [m.ball(x + e, yy - .08 + .05 * m.R.random(), -.32, .13 + .04 * m.R.random(), c if m.R.random() < .7 else '#5a7f3c', 5) for e in np.linspace(-.46, .46, 8)]
        [window_side(m, s_, W, zz, yy, far, lamps(m, .2)) for s_ in (-1, 1) for zz in ((D * .5,) if far else (D * .3, D * .72)) for yy in (.95, *np.arange(3.9, H - 1.6, 2.75))]; [(m.F(x - .6, x + .6, yy - .12, yy + 1.5, D + .03, w), m.quad((x - .42, yy, D + .06), (x + .42, yy, D + .06), (x + .42, yy + 1.36, D + .06), (x - .42, yy + 1.36, D + .06), '#3b4c55', 0, .4), m.quad((x - .6, yy - .12, D + .03), (x + .6, yy - .12, D + .03), (x + .6, yy + 1.5, D + .03), (x - .6, yy + 1.5, D + .03), w)) for x in ([] if far else X) for yy in np.arange(1.0, H - 1.4, 2.8)]
        m.box(0, H - .16, D / 2, W + .2, .16, D + .2, w); roof(m, W, D, H, far, D * .16, .25, hip=False if W < D else True); chimney(m, W * .25, D * .3, H + .1, 2.0, far, col=['#e8d8c0', '#d8b8a0', '#c9d0c8'][seed % 3])
        if not far: m.lathe(-W / 2 + .12, .1, -.14, [(.055, 0), (.055, H - .4)], 5, '#c9ccc8'); [m.lathe(dx + s * 1.15, 0, -.42, [(.16, 0), (.23, .34), (.2, .36)], 8, BRICK) or [m.ball(dx + s * 1.15 + m.R.uniform(-.12, .12), .5 + .16 * k, -.42 + m.R.uniform(-.1, .1), .2, '#4f7a3a' if k < 2 else '#e0506a', 6) for k in range(3)] for s in (-1, 1)]
        return m
    return f
for n, W, a in (('bu_a', 5.2, dict(seed=51, floors=2, cols=2)), ('bu_b', 6.6, dict(seed=52, floors=2, cols=3, shut='#7a3a2a', dcol='#5a3020', stripe=True)), ('bu_c', 4.6, dict(seed=53, floors=3, cols=2, shut='#2a4f7a', dcol='#f0ece0', stripe=True)), ('bu_d', 7.4, dict(seed=54, floors=2, cols=3, shut='#f4f0e6', dcol='#2f5a40')),
                ('bu_e', 5.8, dict(seed=55, floors=3, cols=2, shut='#2f5a40', stripe=True)), ('bu_f', 4.9, dict(seed=56, floors=2, cols=2, shut='#f0ece0', dcol='#8a2f2a', tall=.5)), ('bu_g', 8.2, dict(seed=57, floors=3, cols=4, shut='#3f6a5a', dcol='#e8e2d4', stripe=True))): thing(n, W, 8.5, 700)(cottage(W, 8.5, **a))
@thing('bu_shop', 7.6, 8.5, 700)
def bushop(far):      # lace on its door and in its window
    m = cottage(7.6, 8.5, 58, 2, 3, '#f4f0e6', '#2f5a40')(far); m.F(-3.3, .1, .5, 2.4, -.18, '#31434b', .06, .4); [m.box(x, .5, -.2, .1, 1.95, .12, '#f7f4ec') for x in (-3.3, -1.6, .1)]; m.box(-1.6, 2.36, -.2, 3.5, .12, .12, '#f7f4ec'); m.box(-1.6, 2.5, -.9, 4.0, .08, 1.8, '#f4eee0'); m.box(-1.6, .42, -.24, 3.7, .1, .3, '#f7f4ec')
    if not far:
        for i in range(6): x = -3.0 + i * .56; [m.poly([(x + .2 * math.cos(t) * r, 1.40 + .40 * (i % 2) + .2 * math.sin(t) * r) for t in np.linspace(0, 6.283, 9)[:-1]], -.21 - .01 * k, c) for k, (r, c) in enumerate(((1.15, '#ffffff'), (.85, '#e6dcc4'), (.55, '#ffffff')))]
    return m
