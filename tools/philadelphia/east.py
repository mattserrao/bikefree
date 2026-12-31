"""The working city of 1976: shops and lofts, warehouses and piers, mills, the elevated railway's train, trolleys, parked cars, the great bridge, the old hall with its steeple, boathouses, the old prison's walls. All shapes only; every sign is a trade, never a name. A front looks along -z at z 0, y 0 is the pavement. [philadelphia, 30 Dec 2026]"""
from .forms import *
from .houses import body, wall, TRIM
from .things import beast, blob
STO = ['#b7ab95', '#a79c88', '#8f8878', '#c2b8a4']


def inside(m, x, w, seed):
    """what stands behind a lit shop window: shelves with their goods, a hanging lamp, someone at work"""
    for j, y in enumerate((1.45, 2.05)):
        m.F(x - w / 2 + .05, x + w / 2 - .05, y, y + .035, -.045, '#6a4a2c', .1)
        for i in range(int(w / .2)): h = m.R.uniform(.12, .34); m.R.random() < .85 and m.F(x - w / 2 + .1 + .2 * i, x - w / 2 + .24 + .2 * i, y + .035, y + .035 + h, -.045, tint(['#8a4a34', '#4a5a4a', '#a8823c', '#5a4a6a', '#7a2f2a'][m.R.integers(5)], m.R.uniform(.7, 1.1)), .10)
    m.poly([(x + .32 * math.cos(a), 2.72 + .12 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], -.05, '#ffeec4', .95)
    if m.R.random() < .7: u = x + m.R.uniform(-.25, .25) * w; m.poly([(u - .26, .58), (u + .26, .58), (u + .24, 1.5), (u + .1, 1.62), (u - .1, 1.62), (u - .24, 1.5)], -.055, '#4a3a30', .08); m.poly([(u + .12 * math.cos(a), 1.76 + .14 * math.sin(a)) for a in np.arange(8) * .785], -.055, '#6a4a38', .10)
# ---- shops with floors over them, lofts of iron and stone
def loft(n, W, floors, seed, word=None, skin=None, trim=0, open_=False, D=14.0, tall=3.7, arch=False):
    @thing(f'co_{n}', W, D, 1400, foot=0)
    def f(far):
        m = V(6000 + seed); g = 4.1; H = g + tall * (floors - 1) + 1.3; a, b = -W / 2, W / 2; T = TRIM[trim % 6]; body(m, W, D, H, far)
        if skin: m.F(a, b, g, H, 0, skin)
        else: wall(m, a, b, g, H)
        m.F(a, b, 0, g, .02, tint(T, .8)); [m.box(x, 0, -.08, .34, g, .3, T) for x in (a + .17, b - .17)]; m.box(0, g - .15, -.14, W, .28, .5, tint(T, 1.15)); m.box(0, g + .13, -.16, W, .05, .46, SNOW)
        w = (W - 2.3) / 2
        for s in (-1, 1): x = s * (W / 2 - .45 - w / 2); m.F(x - w / 2, x + w / 2, .55, 2.95, -.03, '#d8ac70' if open_ else '#20282d', .40 if open_ else 0, 0 if open_ else .5); open_ and not far and inside(m, x, w, seed); far or [m.box(x + q * w / 2, .5, -.08, .09, 2.5, .14, T) for q in (-1, 0, 1)]; m.box(x, 0, -.08, w, .52, .2, tint(T, .9)); open_ and not far and [m.box(x - w * .35 + w * .14 * i, .58, -.05, .34, .3 + .3 * m.R.random(), .03, ['#8a3a2c', '#2f5a7a', '#c8a030', '#3f6a44'][i % 4]) for i in range(6)]
        m.F(-.55, .55, .1, 2.5, .0, tint(T, .55)); m.F(-.38, .38, 1.1, 2.3, -.02, '#e8c48a' if open_ else '#1c2226', .45 if open_ else 0)
        if word: m.box(0, 3.08, -.18, W - .7, .66, .1, word[1]); far or write(m, word[0], 0, 3.19, -.24, .42, word[2], most=W * .82)
        k = max(2, round(W / 2.1))
        for q in range(floors - 1):
            for i in range(k): x = a + W * (i + .5) / k; y = g + .75 + q * tall; lit_ = .55 if (seed * 5 + q * 3 + i) % 13 == 0 else 0; sash(m, x, y, min(1.25, W / k * .6), tall * .58, far, lit_, head_=STO[seed % 4])
            if skin and not far: m.box(0, g + (q + 1) * tall - .1, -.1, W, .22, .3, tint(skin, 1.08)); [m.box(a + W * i / k, g + q * tall, -.06, .3, tall, .2, tint(skin, 1.05)) for i in range(k + 1)]
        cornice(m, W, H, far, tint(skin or T, .95), big=.7); chimney(m, a + .8, D * .6, H, far); return m
loft('a', 7.2, 4, 1, ('HARDWARE', '#23372c', '#d8c890')); loft('b', 6.4, 3, 2, ('BARBER', '#6a2320', '#efe6d0'), trim=1, open_=True); loft('c', 8.2, 5, 3, ('PRINTERS', '#2a2c30', '#c9b88a'), skin='#a59a86', trim=2); loft('d', 6.8, 3, 4, ('BAKERY', '#5a3418', '#f4d890'), trim=3, open_=True)
loft('e', 7.6, 4, 5, ('FURNITURE', '#283a52', '#e2d8c0'), trim=4); loft('f', 9.4, 6, 6, None, skin='#8f8778', trim=5); loft('g', 6.6, 3, 7, ('LUNCHEONETTE', '#7a2a22', '#f2e8d0'), trim=0, open_=True); loft('h', 7.0, 4, 8, ('PAINT & GLASS', '#3a4a30', '#e8dcb0'), trim=2)
loft('i', 6.4, 3, 9, ('LAUNDRY', '#2a4a5a', '#eef0e6'), trim=1, open_=True); loft('k', 10.5, 7, 10, None, skin='#b3a88f', trim=3)
loft('l', 7.8, 4, 11, ('PIANOS', '#2a2430', '#d8c48a'), skin='#99907c', trim=4); loft('m', 6.6, 3, 12, ('TAILOR', '#24384a', '#e6dcc0'), trim=5, open_=True); loft('n', 8.6, 5, 13, ('RADIO REPAIR', '#5a2420', '#ecdcb0'), skin='#b0a48e', trim=0); loft('o', 7.2, 4, 14, ('SHOES & HATS', '#33402c', '#e0d2a4'), trim=3)
@thing('co_church', 17, 34, 2200, foot=0)
def church(far):
    """a brown stone church with one tall spire"""
    m = V(6020); c = '#7a6352'; m.paint(lambda: None); a, b, H = -8.5, 8.5, 12
    m.quad((b, 0, 34), (b, 0, 0), (b, H, 0), (b, H, 34), c); m.quad((a, 0, 0), (a, 0, 34), (a, H, 34), (a, H, 0), c); m.F(a, b, 0, H, 0, c); m.add([(a, H, 0), (b, H, 0), (0, 20, 0)], [(0, 0, -1)] * 3, rgb(c), [0, 2, 1]); [m.quad((s * 9, H - .4, -.4), (0, 20.4, -.4), (0, 20.4, 34), (s * 9, H - .4, 34), '#4a4d52', both=True) for s in (-1, 1)]
    m.poly(outline('r', 0, 8, 11, 4.2, 10), -.05, '#8a5a4a', .2); m.poly(outline('r', 0, 0, 3.6, 2.6, 8), -.06, '#3a241a'); [m.poly(outline('r', x, 2, 6, 1.4, 8), -.05, '#4a5a6a', .12) for x in (-5.4, 5.4)]; m.box(7.2, 0, 1.2, 5.6, 24, 5.6, tint(c, 1.05)); m.lathe(7.2, 24, 1.2, [(3.9, 0), (0, 19)], 4 if far else 8, '#56585c'); m.rod((7.2, 43, 1.2), (7.2, 45, 1.2), .07, .05, 4, '#c8a84a'); m.rod((6.6, 44.2, 1.2), (7.8, 44.2, 1.2), .05, .05, 4, '#c8a84a'); [m.poly(outline('r', 7.2 + x, 16, 20, 1.1, 8), -1.65, '#2a2622') for x in (-1.2, 1.2)]
    far or [m.box(s * 8.6, 0, z, .8, 9, 1.0, tint(c, .92)) for s in (-1, 1) for z in range(4, 33, 6)]; return m


# ---- warehouses, mills, chimneys, tanks
def mill(n, W, D, floors, seed, lit=.0, word=None, bay=3.1, stack=False, tank=False, dock=False):
    @thing(f'ml_{n}', W, D, 2400, foot=0)
    def f(far):
        m = V(6040 + seed); fl = 4.1; H = fl * floors + 1.0; a, b = -W / 2, W / 2; body(m, W, D, H, far); wall(m, a, b, 0, H); k = int(W / bay); R = m.R
        for q in range(floors):
            for i in range(k):
                x = a + W * (i + .5) / k; y = 1.1 + q * fl; on = R.random() < lit; c = '#ffcf86' if on else '#39444b'; g_ = .62 if on else 0
                if dock and q == 0 and i % 3 == 1: m.F(x - 1.25, x + 1.25, .1, 3.3, -.03, '#4a5a50'); far or [m.F(x - 1.25, x + 1.25, .1 + .4 * j, .14 + .4 * j, -.05, '#38443c') for j in range(8)]; continue
                m.F(x - .95, x + .95, y, y + 2.3, -.03, c, g_, 0 if on else .4)
                if far: continue
                m.box(x, y - .16, -.06, 2.1, .16, .2, LIME2); m.box(x, y + 2.3, -.02, 2.1, .3, .08, '#8a4a3a'); [m.F(x - .95 + 1.9 * j / 4 - .025, x - .95 + 1.9 * j / 4 + .025, y, y + 2.3, -.05, '#2a2f30') for j in range(1, 4)]; [m.F(x - .95, x + .95, y + 2.3 * j / 3 - .02, y + 2.3 * j / 3 + .02, -.05, '#2a2f30') for j in (1, 2)]
            far or [m.paint(lambda i=i, q=q: m.box(a + W * i / k, q * fl, -.02, .42, fl, .2, '#e8e8e8')) for i in range(k + 1)]
        m.box(0, H, -.02, W + .2, .5, .5, LIME2); m.box(0, H + .5, -.02, W + .2, .06, .5, SNOW)
        if word: m.box(0, H - 1.5, -.12, min(W * .8, len(word) * 1.3), 1.3, .06, '#d8d0bc'); far or write(m, word, 0, H - 1.28, -.17, .85, '#3a2a24', most=W * .74)
        if stack: m.lathe(b - 5, 0, D + 4, [(2.3, 0), (1.5, 34), (1.9, 34.6), (1.8, 36)], 7 if far else 16, '#8a4c3a')
        if tank: tank_(m, a + 7, H, D * .5, far)
        return m
def tank_(m, x, y, z, far):
    [m.rod((x + s * 1.6, y, z + t * 1.6), (x + s * 1.3, y + 5, z + t * 1.3), .14, .12, 4, '#3a3632') for s in (-1, 1) for t in (-1, 1)]; m.lathe(x, y + 5, z, [(2.2, 0), (2.25, 4.4), (0, 6.2)], 8 if far else 16, '#6a5240'); far or [m.lathe(x, y + 5 + h, z, [(2.27, 0), (2.27, .1)], 16, '#2f2a26') for h in (.5, 1.5, 2.6, 3.7)]
mill('a', 42, 18, 5, 1, .30, 'TEXTILES', stack=True); mill('b', 32, 18, 4, 2, .14, None, tank=True, dock=True); mill('c', 52, 20, 4, 3, .42, 'CARPET MILL', stack=True); mill('d', 30, 16, 3, 4, .0, 'COLD STORAGE', dock=True, tank=True); mill('e', 38, 20, 5, 5, .05, 'IMPORT EXPORT', dock=True); mill('f', 26, 16, 3, 6, .2, None)
@thing('ml_brew', 64, 30, 3000, foot=0)
def brewery(far):
    """the old brewery on its hill: round arches, a tower, two copper kettles behind lit glass, steam over it"""
    m = V(6060); body(m, 64, 30, 22, far); wall(m, -32, 32, 0, 22)
    for i in range(11): x = -29 + 5.8 * i; m.poly(outline('r', x, 1.5, 9, 3.6, 9), -.05, '#ffca7a' if 3 < i < 7 else '#38434a', .7 if 3 < i < 7 else 0); far or m.band(outline('r', x, 1.5, 9, 3.6, 9), outline('r', x, 1.5, 9, 3.6, 9, .45), -.18, '#9a5a44'); m.F(x - 1.3, x + 1.3, 14, 18, -.05, '#38434a', 0, .4)
    for x in (-3, 5): m.lathe(x, .6, -.35, [(1.6, 0), (2.3, 1.6), (2.2, 3), (1.0, 4.4), (.35, 5.0), (.35, 9)], 8 if far else 16, '#b8683a', .25, .6)
    m.paint(lambda: m.box(-24, 0, 10, 10, 36, 10, '#ffffff')); [m.poly(outline('r', -24 + s * 2.2, 28, 32, 1.8, 8), 4.9, '#2a2c30') for s in (-1, 1)]; mm = [(-29.6, 36), (-18.4, 36)]; m.lathe(-24, 36, 10, [(7.4, 0), (4.6, 5), (1, 11), (.1, 13)], 4 if far else 8, '#4f7a6a'); [m.lathe(x, 0, 26, [(1.8, 0), (1.2, 38), (1.5, 39)], 7 if far else 14, '#8a4c3a') for x in (16, 23)]; m.box(6, 18.6, -.12, 24, 2.0, .08, '#d8d0bc'); far or write(m, 'BREWERY', 6, 18.95, -.18, 1.3, '#5a2a1c', most=20); m.box(0, 22, 0, 64.6, .8, .8, LIME2); return m


# ---- the harbour
@thing('hb_pier', 26, 120, 2600, foot=0)
def pier(far):
    """a pier's long shed over the water, its gable to the avenue"""
    m = V(6080); W, D, H = 25.0, 118.0, 11.0; c = '#7c8a84'; a, b = -W / 2, W / 2; m.box(0, -3.5, D / 2 - 1, W + 4, 3.6, D + 6, '#5f5850'); m.F(a, b, 0, H, 0, '#a7a48f'); m.quad((b, 0, D), (b, 0, 0), (b, H, 0), (b, H, D), c); m.quad((a, 0, 0), (a, 0, D), (a, H, D), (a, H, 0), c); m.F(-6, 6, H, H + 4.5, 0, '#a7a48f'); m.box(0, H + 4.5, 0, 13.4, .5, .6, LIME); [m.quad((s * (W / 2 + .4), H, -.3), (0, H + 3.4, -.3), (0, H + 3.4, D), (s * (W / 2 + .4), H, D), '#8d9296', both=True) for s in (-1, 1)]
    for x in (-7.5, 0, 7.5): m.F(x - 2.6, x + 2.6, .1, 6.2, -.05, '#33443c' if x else '#e8bc78', 0 if x else .45); far or [m.F(x - 2.6, x + 2.6, y, y + .07, -.07, '#26332d') for y in np.arange(.6, 6, .6) if x]
    for i in range(6 if far else 14): z = 6 + (D - 10) * i / (6 if far else 14); [m.quad((s * (W / 2 + .04), .3, z), (s * (W / 2 + .04), .3, z + 4.2), (s * (W / 2 + .04), 5.4, z + 4.2), (s * (W / 2 + .04), 5.4, z), '#46564e', both=True) for s in (-1, 1)]
    m.F(-5, 5, H + .9, H + 2.6, -.06, '#e4dcc4'); far or write(m, 'PIER', 0, H + 1.1, -.12, 1.3, '#2a3a4a', most=8); return m
@thing('hb_ship', 20, 130, 5000, foot=0)
def freighter(far):
    """a freighter at its berth, rust along the water, its deck lamps still burning; it lies along x"""
    m = V(6081); L, B, H = 124.0, 17.0, 9.0; n = 8 if far else 20; X = np.linspace(-L / 2, L / 2, n); w = lambda x: B / 2 * (1 - max(0, (abs(x) - L * .30) / (L * .20)) ** 2.2 * .96) if abs(x) < L / 2 else .3; h = lambda x: H + 2.8 * max(0, (abs(x) - L * .30) / (L * .2)) ** 2
    for s in (-1, 1):
        for p, q in zip(X, X[1:]):
            for y0, y1, c in ((-1, 1.5, '#7a3a2c'), (1.5, 9, '#23323e')): f0, f1 = (h(p) if y1 == 9 else y1), (h(q) if y1 == 9 else y1); m.quad((p, y0, s * w(p) * .9), (q, y0, s * w(q) * .9), (q, f1, s * w(q)), (p, f0, s * w(p)), tint(c, .9 + .2 * m.R.random()), both=True)
            m.quad((p, h(p), s * w(p)), (q, h(q), s * w(q)), (q, h(q) + .2, s * w(q) * .98), (p, h(p) + .2, s * w(p) * .98), '#e8e0cc', both=True)
    for p, q in zip(X, X[1:]): m.quad((p, h(p) - .8, -w(p)), (q, h(q) - .8, -w(q)), (q, h(q) - .8, w(q)), (p, h(p) - .8, w(p)), '#6a5a48', both=True)
    m.box(-38, 8, 0, 20, 7, 14, '#ded8c8'); m.box(-38, 15, 0, 15, 3.2, 12, '#ded8c8'); m.box(-38, 18.2, 0, 9, 3, 13, '#ded8c8'); m.lathe(-42, 18, 0, [(2.2, 0), (2.2, 7), (2.4, 7.2), (2.2, 9)], 7 if far else 14, '#a8402c'); [m.F(-46 + i * 2.2, -44.8 + i * 2.2, 10 + 3.3 * j, 11 + 3.3 * j, -7.05, '#ffd89a', .8) for i in range(8) for j in (0, 1)]
    for x in np.arange(-33, 37, 4.4): (z := -w(x) * .97 - .06, m.F(x - .32, x + .32, 5.4, 6.04, z, '#ffd89a', .8 if int(x * 7) % 5 else .1))
    far or [m.F(-31 + 1.3 * i, -30.75 + 1.3 * i, 7.3, 8.5, -w(-30) - .05, '#d8d2c0') for i in range(0, 14, 2)]
    for x in (-12, 14, 38): m.rod((x, 8, 0), (x, 27, 0), .4, .25, 5, '#c8b070'); [m.rod((x, 10, 0), (x + e, 22, s * 3), .18, .12, 4, '#c8b070') for e, s in ((-9, 1), (9, -1), (9, 1))]; m.box(x + 8, 8.4, 0, 9, 1.4, 9, '#55655c'); m.ball(x, 26, 0, .45, '#ffe2a8', 5, 1.0)
    return m
@thing('hb_tug', 7, 24, 1400, foot=0, glow=[16, '#ffd8a0', .4, 3])
def tug(far):
    """a harbour tug going down on the tide: black hull, red house, a tall stack, lamps at its mast, white water at its bow; it goes along -z"""
    m = V(6086); L = 23.0; n = 7 if far else 16; Z = np.linspace(-L / 2, L / 2, n); w = lambda z: 3.1 * (1 - max(0, (-z - 2) / (L / 2 - 2)) ** 2.3 * .97) * (1 - max(0, (z - 6) / (L / 2 - 6)) ** 3 * .55); h = lambda z: 1.5 + 1.5 * max(0, -z / (L / 2)) ** 1.8 + .3 * max(0, z / (L / 2))
    for s in (-1, 1):
        for p, q in zip(Z, Z[1:]):
            m.quad((s * w(p) * .92, -.6, p), (s * w(q) * .92, -.6, q), (s * w(q) * .97, .35, q), (s * w(p) * .97, .35, p), '#7a2c22', both=True); m.quad((s * w(p) * .97, .35, p), (s * w(q) * .97, .35, q), (s * w(q), h(q), q), (s * w(p), h(p), p), '#1d2226', both=True); m.quad((s * w(p) * 1.03, h(p) - .28, p), (s * w(q) * 1.03, h(q) - .28, q), (s * w(q) * 1.03, h(q), q), (s * w(p) * 1.03, h(p), p), '#c9c2ae', both=True)
        far or [m.lathe(s * (w(z) + .12), .9, z, [(.36, -.10), (.36, .10), (.18, .10), (.18, -.10)], 9, '#17181a', axis=(1, 0, 0)) for z in (-5, -1.5, 2, 5.5)]
        m.quad((s * .2, .04, -L / 2 - .4), (s * 3.3, .04, -4), (s * 5.4, .04, -1.5), (s * 1.4, .55, -L / 2 + 2.2), '#dfe7ee', .10, both=True); m.quad((s * 3.0, .05, -4), (s * 5.2, .05, -1.8), (s * 7.4, .02, 10), (s * 6.6, .02, 10), '#aebccb', .05, both=True)
    for p, q in zip(Z, Z[1:]): m.quad((w(p), h(p) - .35, p), (-w(p), h(p) - .35, p), (-w(q), h(q) - .35, q), (w(q), h(q) - .35, q), '#5f5648', both=True)
    m.quad((2.2, .06, L / 2 - .5), (-2.2, .06, L / 2 - .5), (-3.4, .03, L / 2 + 15), (3.4, .03, L / 2 + 15), '#93a3b4', .04, both=True)
    m.box(0, 1.2, 1.6, 3.7, 2.4, 10.5, '#8a2f26'); m.box(0, 3.6, 1.6, 4.1, .16, 11, '#d8d2c0'); m.box(0, 3.7, -1.7, 3.1, 2.3, 3.0, '#d8c9a4'); m.box(0, 6.0, -1.7, 3.6, .16, 3.5, '#8a2f26')
    for x in (-.95, 0, .95): m.F(x - .40, x + .40, 4.65, 5.65, -3.22, '#ffd898', .85)
    for s in (-1, 1): [m.quad((s * 1.57, 4.65, z - .45), (s * 1.57, 4.65, z + .45), (s * 1.57, 5.6, z + .45), (s * 1.57, 5.6, z - .45), '#ffd898', .85, both=True) for z in (-2.5, -1.1)]; [m.quad((s * 1.87, 2.1, z - .3), (s * 1.87, 2.1, z + .3), (s * 1.87, 2.75, z + .3), (s * 1.87, 2.75, z - .3), '#ffc070', .8, both=True) for z in (-1.5, .8, 3.1, 5.3)]
    m.lathe(0, 3.7, 3.2, [(.85, 0), (.82, 4.2), (.95, 4.4), (.86, 4.6)], 7 if far else 14, '#1f2224'); m.lathe(0, 6.1, 3.2, [(.87, 0), (.87, .8)], 7 if far else 14, '#d8c060'); m.rod((0, 6.1, -1), (0, 11.6, -.6), .10, .06, 5, '#c8b070'); [m.ball(0, y, -.75, .20, c, 6, 1.0) for y, c in ((9.2, '#fff0cc'), (10.4, '#fff0cc'))]; [m.ball(s * 1.75, 6.35, -2.6, .16, c, 5, 1.0) for s, c in ((-1, '#ff4a3a'), (1, '#5affa0'))]
    m.lathe(0, 1.4, 8.6, [(.55, 0), (.4, .3), (.4, .7), (.6, .9)], 7 if far else 12, '#3a3f42'); far or [m.lathe(0, 1.15 + .16 * j, 6.8, [(.7 - .04 * j, 0), (.7 - .04 * j, .15), (.3, .15)], 10, '#a08a5c') for j in range(4)]; return m
@thing('hb_gangway', 4, 12, 700, foot=0)
def gangway(far): m = V(6087); [m.rod((s * .55, .5, 0), (s * .55, 7.2, 10.4), .06, .06, 4, '#c8c2b0') for s in (-1, 1)]; [m.rod((s * .55, 1.5, 0), (s * .55, 8.2, 10.4), .035, .035, 3, '#e0d8c0') for s in (-1, 1)]; m.quad((.55, .5, 0), (-.55, .5, 0), (-.55, 7.2, 10.4), (.55, 7.2, 10.4), '#7a6448', both=True); [m.ball(.55, 1.6 + 6.7 * t, 10.4 * t, .10, '#ffe2a8', 5, 1.0) for t in ((.1, .9) if far else (.05, .28, .5, .72, .95))]; return m
@thing('hb_crane', 12, 12, 2600, foot=1)
def crane(far): m = V(6082); c = '#5a6a62'; [m.rod((s * 4, 0, t * 4), (s * 2, 16, t * 2), .3, .25, 4, c) for s in (-1, 1) for t in (-1, 1)]; m.box(0, 16, 0, 6, 4, 6, '#7a4a34'); m.rod((0, 18, -2), (0, 38, -20), .5, .2, 4, c); m.rod((0, 24, 2), (0, 38, -20), .06, .06, 3, '#222222'); m.rod((0, 20, 2), (0, 26, 2), .3, .2, 4, c); m.rod((0, 38, -20), (0, 14, -20), .05, .05, 3, '#222222'); far or [m.rod((s * 4 * (1 - y / 32), y, -4 * (1 - y / 32)), (-s * 4 * (1 - (y + 5) / 32), y + 5, -4 * (1 - (y + 5) / 32)), .12, .12, 3, c) for s in (-1, 1) for y in (0, 5, 10)]; return m
@thing('hb_piles', 3, 3, 500, foot=1)
def bollards(far): m = V(6083); [m.lathe(x, 0, z, [(.24, 0), (.20, .5), (.32, .62), (.26, .8), (0, .84)], 6 if far else 10, '#2a2c2d') for x, z in ((0, 0),)]; [carton_(m, x, z, far) for x, z in ((1.6, .8), (2.6, .3))]; return m
def carton_(m, x, z, far): m.box(x, 0, z, .95, .9, .95, '#7a5a3a'); far or [m.box(x, y, z, 1.0, .09, 1.0, '#8f6c48') for y in (.05, .42, .80)]
@thing('hb_cargo', 9, 5, 700, foot=1, glow=[13, '#ffdca8', .75, 4.6])
def cargo(far):
    """what waits on the quay under a tall lamp: crates, barrels, sacks on pallets, a hand truck, coils of rope"""
    m = V(6085); R = m.R; m.rod((0, 0, 1.8), (0, 7.4, 1.8), .11, .08, 5, '#3a423f'); m.rod((0, 7.3, 1.8), (0, 7.3, .6), .05, .05, 4, '#3a423f'); m.lathe(0, 6.95, .6, [(.42, 0), (.12, .32)], 6 if far else 12, '#3f5a4c'); m.ball(0, 6.95, .6, .2, '#fff0cc', 6, 1.0)
    for i in range(5 if far else 11): x = -3.6 + 1.05 * (i % 6) + R.uniform(-.1, .1); y = 0 if i < 6 else .95; m.box(x, y, R.uniform(-.2, .5), .92, .93, .92, tint(['#8a6844', '#75583a', '#9a7a52'][i % 3], R.uniform(.85, 1.1)), yaw=R.uniform(-.1, .1)); far or m.box(x, y + .42, .0, .96, .08, 1.1, '#5f4630')
    for i in range(3 if far else 7): x, z = 2.8 + .66 * (i % 4), -.9 + .7 * (i // 4); m.lathe(x, 0, z, [(.25, 0), (.31, .42), (.25, .84), (0, .85)], 6 if far else 11, ['#4a5a66', '#7a3a2a', '#6a5a3a'][i % 3])
    far or [m.lathe(-4.3, .10 * j, -.8, [(.42 - .02 * j, 0), (.42 - .02 * j, .1), (.2, .1)], 10, '#a08a5c') for j in range(4)]; return m
@thing('hb_wall', 24, 2, 1500, foot=0)
def quay(far): m = V(6084); m.box(0, -5, .5, 24.1, 5.35, 1.0, '#8d857a'); m.box(0, .35, .5, 24.1, .25, 1.3, '#a39b8e'); m.box(0, .6, .5, 24.1, .04, 1.2, SNOW); far or [m.box(-10.5 + 7 * i, -4, -.3 + 1.55, .4, 4, .4, '#4a3a2c') for i in range(4)]; return m


# ---- the great bridge over the avenue: x along its deck, 0 at the ride
@thing('br_tower', 44, 12, 9000, foot=0)
def tower(far):
    """one steel tower on its granite foot, 116 m high, crossed braces between its legs; the deck runs along z"""
    m = V(6100); c = '#5c7f96'
    for s in (-1, 1): m.box(s * 13.6, -3, 0, 9, 17, 13, '#a39a8a'); m.box(s * 13.6, 14, 0, 10, 1.6, 14, '#b5ac9a'); m.quad(*[(s * 13.6 + a, y, b) for a, y, b in ((-2.6, 15, -3.4), (2.6, 15, -3.4), (1.7, 113, -2.4), (-1.7, 113, -2.4))], c, both=True); m.quad(*[(s * 13.6 + a, y, b) for a, y, b in ((-2.6, 15, 3.4), (2.6, 15, 3.4), (1.7, 113, 2.4), (-1.7, 113, 2.4))], tint(c, .95), both=True); [m.quad(*[(s * 13.6 + e * k, y, b) for k, y, b in ((2.6, 15, -3.4), (2.6, 15, 3.4), (1.7, 113, 2.4), (1.7, 113, -2.4))], tint(c, .85), both=True) for e in (-1, 1)]
    for y0, y1 in ((52, 72), (72, 92), (92, 108)): [m.rod((-11.5, a, z), (11.5, b, z), .7, .7, 4, tint(c, 1.05)) for a, b in ((y0, y1), (y1, y0)) for z in ((0,) if far else (-2.2, 2.2))]; m.box(0, y1, 0, 24, 1.6, 5, c)
    m.box(0, 43, 0, 24, 2.4, 6, c); [m.rod((-11.5, a, 0), (11.5, b, 0), .6, .6, 4, c) for a, b in ((17, 42), (42, 17))]; [m.box(s * 13.6, 113, 0, 5, 2.6, 6.4, tint(c, 1.08)) for s in (-1, 1)]; m.ball(0, 112, 0, .8, '#ff4a3a', 5, 1.0); return m
@thing('br_span', 42, 36, 9000, foot=0)
def span(far):
    """36 m of the bridge's deck, 41 m over the water: two stiffening trusses, the roadway, trains outside them; it runs along z"""
    m = V(6101); c = '#54758b'; L = 36.05; m.box(0, 41, L / 2, 39, 1.0, L, '#4a5a64'); m.quad((19.5, 40.98, 0), (-19.5, 40.98, 0), (-19.5, 40.98, L), (19.5, 40.98, L), '#3a464e', both=True)
    for s in (-1, 1):
        for y in (42, 49.6): m.box(s * 13.6, y, L / 2, .8, .9, L, c)
        for i in range(4): z = L * i / 4; m.box(s * 13.6, 42, z + .3, .5, 8, .6, c); m.rod((s * 13.6, 42.5 if i % 2 else 50, z), (s * 13.6, 50 if i % 2 else 42.5, z + L / 4), .3, .3, 4, c)
        m.box(s * 19.3, 42, L / 2, .2, 1.2, L, c)
    far or [m.box(0, 39.6, L * (i + .5) / 6, 39, 1.4, .5, c) for i in range(6)]; return m
@thing('br_anchor', 48, 60, 6000, foot=0)
def anchor(far): m = V(6102); [m.box(s * 14, -2, 26, 15, 46, 52, '#9c9382') for s in (-1, 1)]; m.box(0, 30, 26, 14, 13, 52, '#8f8676'); [m.box(s * 14, 44, 26, 17, 2, 54, '#b0a794') for s in (-1, 1)]; [m.poly(outline('r', s * 14, 4, 26, 7, 10), -.1, '#5a544a') for s in (-1, 1)]; return m
@thing('br_pier', 40, 8, 5000, foot=0)
def viaduct(far): m = V(6103); [m.box(s * 13, -2, 0, 6, 42, 6, '#9c9382') for s in (-1, 1)]; m.box(0, 34, 0, 34, 6.6, 5, '#a69d8b'); return m


# ---- the elevated railway over Front Street
STEEL = '#5e4a40'
@thing('el_bay', 15, 15, 900, foot=1)
def el(far, posts=(-1, 1)):
    """15 m of the railway on its posts over the whole street: posts at the kerbs, a girder across, ties with the sky between them"""
    m = V(6120); L = 15.0; Y = 5.4
    for s in posts: m.box(s * 4.95, -.2, .35, .46, Y + .2, .46, STEEL); m.box(s * 4.95, 0, .35, .8, .5, .8, '#8a8478'); far or [m.quad((s * 4.95, Y - 1.4, .35), (s * 4.95 - s * 1.5, Y, .35), (s * 4.95 - s * 1.9, Y, .35), (s * 4.95, Y - 1.8, .35), STEEL, both=True)]
    m.box(0, Y, .35, 11.6, .95, .5, STEEL)
    for x in (-4.1, -1.4, 1.4, 4.1): m.box(x, Y + .95, L / 2, .34, .8, L + .02, tint(STEEL, .92))
    n = 5 if far else 22
    for i in range(n): m.box(0, Y + 1.75, L * (i + .5) / n, 10.4, .2, L / n * (.5 if not far else .62), tint('#4a3f38', .9 + .2 * m.R.random()))
    for x in (-3.5, -2.05, 2.05, 3.5): m.box(x, Y + 1.95, L / 2, .08, .16, L + .02, '#9a8a80', 0, 0, .5)
    for s in (-1, 1): m.box(s * 5.3, Y + 1.8, L / 2, .9, .1, L + .02, '#5a5048'); [m.box(s * 5.7, y, L / 2, .06, .06, L + .02, STEEL) for y in (Y + 2.4, Y + 2.9)]; far or [m.box(s * 5.7, Y + 1.85, L * (i + .5) / 6, .06, 1.1, .06, STEEL) for i in range(6)]
    return m
@thing('el_deck', 15, 15, 900, foot=0)
def deck(far): return el(far, ())
@thing('el_lamp', 1, 1, 700, foot=0, glow=[12, '#ffd9a0', .62, -.4])
def ellamp(far):
    """a lamp under a tin shade, hung from the girders over the middle of the street"""
    m = V(6123); m.rod((0, -.1, 0), (0, .15, 0), .03, .03, 4, '#2a2826'); m.lathe(0, -.5, 0, [(.46, 0), (.16, .3), (.06, .42)], 7 if far else 14, '#3f5a4c'); m.lathe(0, -.52, 0, [(.40, .02), (0, 0)], 7 if far else 14, '#ffe6b4', 1.0); m.ball(0, -.56, 0, .13, '#fff0cc', 6, 1.0); return m
@thing('el_car', 3, 16, 1600, foot=0)
def elcar(far):
    """a plain steel car of the elevated line, its windows lit; it runs along -z"""
    m = V(6121); W, L, H = 2.9, 15.6, 3.3; c = '#9aa2a6'; m.box(0, .9, 0, W, H - .9, L, c); m.box(0, H, 0, W - .5, .35, L - .8, '#7d8488'); m.box(0, .35, 0, W - .5, .6, L - 1.5, '#2f3234')
    for s in (-1, 1): m.quad((s * (W / 2 + .02), 1.75, -L / 2 + .6), (s * (W / 2 + .02), 1.75, L / 2 - .6), (s * (W / 2 + .02), 2.75, L / 2 - .6), (s * (W / 2 + .02), 2.75, -L / 2 + .6), '#ffe0a4', .85, both=True); far or [m.box(s * (W / 2 + .02), .95, z, .06, 2.1, .28, tint(c, .9)) for z in np.linspace(-L / 2 + .7, L / 2 - .7, 9)]; m.quad((s * (W / 2 + .03), 1.25, -L / 2), (s * (W / 2 + .03), 1.25, L / 2), (s * (W / 2 + .03), 1.45, L / 2), (s * (W / 2 + .03), 1.45, -L / 2), '#c8742a', both=True)
    m.F(-1.1, 1.1, 1.75, 2.8, -L / 2 - .02, '#ffe0a4', .6); [m.ball(s * .95, 1.2, -L / 2 - .02, .13, '#fff2cf', 5, 1.0) for s in (-1, 1)]; return m
@thing('el_station', 16, 45, 1200, foot=0)
def station(far):
    """a station house over the street, its platforms' lamps lit"""
    m = V(6122); Y = 7.4
    for s in (-1, 1): m.box(s * 6.1, Y, 22, 2.6, .35, 44, '#6a5c50'); m.box(s * 6.6, Y + 3.3, 22, 3.6, .2, 44, '#3f5a4c'); m.quad((s * 7.4, Y + .3, 0), (s * 7.4, Y + .3, 44), (s * 7.4, Y + 3.3, 44), (s * 7.4, Y + 3.3, 0), '#7a5a40', both=True); [m.box(s * 5.2, Y + .3, z, .16, 3, .16, '#3f5a4c') for z in range(2, 44, 7)]; [m.ball(s * 5.4, Y + 3.0, z, .16, '#ffe2ac', 5, 1.0) for z in range(4, 44, 7)]; [m.rod((s * 6.9, 0, z), (s * 6.9, Y, z), .16, .16, 5, '#5e4a40') for z in (2, 22, 42)]
    for i in range(3 if far else 12): m.box(7.6, i * 7.4 / (3 if far else 12), -1 - 7.0 + 7.0 * i / (3 if far else 12), 1.8, .14, .7, '#5a4a40')
    return m


# ---- on wheels
def car(n, seed, L, style):
    @thing(f'ca_{n}', L, 2, 420, foot=1)
    def f(far):
        """a parked car of the sixties and seventies, long and square, frost on its roof; it lies along x, nose to +x"""
        m = V(6140 + seed); W = 1.95; h0, h1 = .34, .92; roof = 1.42; cx = -.25 if style != 'wagon' else -.7; rl = {'sedan': 1.9, 'coupe': 1.4, 'wagon': 2.9, 'bug': 1.4}[style]; k = 1 if style != 'bug' else .8
        P = [(-L / 2, h0), (L / 2, h0), (L / 2, h1 - .14), (L / 2 - .25, h1 - .02), (cx + rl / 2 + .75, h1 + .04), (cx - rl / 2 - (.6 if style != 'wagon' else .15), h1 + .05), (-L / 2 + .1, h1)]; Q = [(cx + rl / 2 + .7, h1 + .03), (cx + rl / 2, roof), (cx - rl / 2, roof), (cx - rl / 2 - (.55 if style != 'wagon' else .12), h1 + .04)]
        def shell():
            for s in (-1, 1): c = np.mean(P, 0); m.add([(c[0], c[1], s * W / 2)] + [(x, y, s * W / 2) for x, y in P], [(0, 0, s)] * (len(P) + 1), rgb('#ffffff'), [v for i in range(len(P)) for v in ((0, 1 + i, 1 + (i + 1) % len(P)) if s > 0 else (0, 1 + (i + 1) % len(P), 1 + i))], 0, .35)
            for (a, b), (c, d) in zip(P[1:], P[2:] + P[:1]): m.quad((a, b, -W / 2), (a, b, W / 2), (c, d, W / 2), (c, d, -W / 2), '#ffffff', 0, .35, both=True)
        m.paint(shell); w = W / 2 - .16
        for s in (-1, 1): m.quad(*[(x, y, s * (w if y > 1 else W / 2 - .03)) for x, y in Q], '#1d252b', gloss=.6, both=True)
        for (a, b), (c, d), t in ((Q[0], Q[1], 0), (Q[1], Q[2], 1), (Q[2], Q[3], 0)): za, zc = (w if b > 1 else W / 2 - .03), (w if d > 1 else W / 2 - .03); m.quad((a, b, -za), (a, b, za), (c, d, zc), (c, d, -zc), '#aeb8c2' if t else '#4c5963', gloss=.3 if t else .55, both=True)
        for x in (-L * .31, L * .31): [m.lathe(x, .32, s * (W / 2 - .1), [(.32, -.10), (.32, .11), (.2, .12), (0, .10)], 7 if far else 14, '#1b1b1c', axis=(0, 0, s)) for s in (-1, 1)]; far or [m.lathe(x, .32, s * (W / 2 + .015), [(.17, 0), (0, .03)], 10, '#b9bec2', 0, .5, axis=(0, 0, s)) for s in (-1, 1)]
        for e, c in ((1, '#e8e2d0'), (-1, '#8a1c18')): m.box(e * (L / 2 + .04), .40, 0, .14, .14, W + .04, '#b4babd'); [m.box(e * (L / 2 + .01), .62, s * .68, .05, .16, .30, c) for s in (-1, 1)]
        return m
# (the parked cars: marks.py)
@thing('ca_van', 5, 2, 600, foot=1, glow=[5, '#ffe0b0', .5, 1.2])
def milk(far): m = V(6150); m.box(0, .42, 0, 4.6, 2.0, 2.0, '#ece6d6'); m.box(.0, .5, 0, 4.64, .5, 2.04, '#4f7f8f'); m.box(0, 2.42, 0, 4.4, .12, 1.8, SNOW); m.box(2.45, .42, 0, .6, .9, 1.9, '#4f7f8f'); [m.quad((x0, 1.3, s * 1.02), (x1, 1.3, s * 1.02), (x1, 2.1, s * 1.02), (x0, 2.1, s * 1.02), c, g, both=True) for s in (-1, 1) for x0, x1, c, g in ((1.0, 2.0, '#d8ac70', .35),)]; [m.lathe(x, .36, s * .92, [(.36, -.1), (.36, .1), (0, .11)], 8 if far else 14, '#1b1b1c', axis=(0, 0, s)) for x in (-1.4, 1.5) for s in (-1, 1)]; far or [write(m, 'MILK', -.7, 1.45, -1.03, .55, '#2f5f70', most=2)]; [m.ball(2.78, .85, s * .7, .12, '#fff0c8', 5, 1.0) for s in (-1, 1)]; return m
@thing('ca_trolley', 3, 15, 1200, foot=0)
def trolley(far):
    """a streamlined trolley of 1947, cream over green, lit inside, its pole on the wire; it runs along -z"""
    m = V(6151); W, L = 2.6, 14.2; n = 3 if far else 6; Z = [(-L / 2, .55), (-L / 2 + .35, .85), (-L / 2 + 1.0, 1), (L / 2 - 1.0, 1), (L / 2 - .35, .85), (L / 2, .55)]
    for (z0, k0), (z1, k1) in zip(Z, Z[1:]):
        for y0, y1, c, g, i0, i1 in ((.35, 1.25, '#3f6a4c', 0, 1, 1), (1.25, 1.4, '#a83a2c', 0, 1, 1), (1.4, 2.25, '#e8bf80', .42, 1, .97), (2.25, 2.55, '#e6dcbc', 0, .97, .9), (2.55, 2.95, '#e6dcbc', 0, .9, .55)):
            for s in (-1, 1): m.quad((s * W / 2 * k0 * i0, y0, z0), (s * W / 2 * k1 * i0, y0, z1), (s * W / 2 * k1 * i1, y1, z1), (s * W / 2 * k0 * i1, y1, z0), c, g, both=True)
        m.quad((-W / 2 * k0 * .55, 2.95, z0), (W / 2 * k0 * .55, 2.95, z0), (W / 2 * k1 * .55, 2.95, z1), (-W / 2 * k1 * .55, 2.95, z1), '#c9c4b4', both=True)
    for e in (-1, 1): w = W / 2 * .55; m.quad((-w, .35, e * L / 2), (w, .35, e * L / 2), (w, 1.4, e * L / 2), (-w, 1.4, e * L / 2), '#3f6a4c', both=True); m.quad((-w, 1.4, e * L / 2), (w, 1.4, e * L / 2), (w * .9, 2.5, e * L / 2 * .985), (-w * .9, 2.5, e * L / 2 * .985), '#e8bf80', .36, both=True)
    for s in (-1, 1):      # who rides in it: shapes against the light
        for z in ([] if far else np.linspace(-L / 2 + 1.7, L / 2 - 1.5, 11)):
            if m.R.random() < .7: q = lambda a, y: (s * W / 2 * 1.004, y, z + a); m.quad(q(-.24, 1.4), q(.24, 1.4), q(.2, 1.74), q(-.2, 1.74), '#4a3a32', .06, both=True); m.quad(q(-.1, 1.74), q(.1, 1.74), q(.11, 1.98), q(-.11, 1.98), '#5a4236', .08, both=True)
        m.quad((s * W / 2 * .99, 2.18, -L / 2 + 1), (s * W / 2 * .99, 2.18, L / 2 - 1), (s * W / 2 * .975, 2.25, L / 2 - 1), (s * W / 2 * .975, 2.25, -L / 2 + 1), '#fff0cc', .9, both=True)
    m.ball(0, 1.05, -L / 2 - .04, .16, '#fff4d8', 6, 1.0); far or [m.box(s * W / 2 * .985, 1.4, z, .05, .85, .12, '#e6dcbc') for s in (-1, 1) for z in np.linspace(-L / 2 + 1.2, L / 2 - 1.2, 9)]; [m.box(0, 0, z, 2.0, .6, 1.9, '#2a2c2d') for z in (-4.2, 4.2)]; m.rod((0, 2.95, 1), (0, 5.4, 5.5), .035, .025, 4, '#2a2c2d'); return m
@thing('ca_box', 3.2, 13, 1200, foot=1)
def boxcar(far): m = V(6152); c = '#7a4234'; m.box(0, 1.0, 0, 3.0, 3.1, 12.4, c); m.box(0, 4.1, 0, 2.7, .2, 12.4, SNOW); far or [m.box(s * 1.52, 1.0, z, .06, 3.1, .12, tint(c, .8)) for s in (-1, 1) for z in np.linspace(-6, 6, 13)]; [m.box(s * 1.55, 1.1, 0, .08, 2.8, 2.6, tint(c, 1.15)) for s in (-1, 1)]; [m.lathe(s * .75, .46, z, [(.46, -.06), (.46, .06), (0, .07)], 7 if far else 12, '#2a2826', axis=(s, 0, 0)) for s in (-1, 1) for z in (-5, -3.4, 3.4, 5)]; m.box(0, .7, 0, 2.2, .3, 12.8, '#2f2b28'); return m
@thing('ca_dray', 3, 9, 700, foot=0)
def dray(far):
    """a brewer's wagon with its barrels and two heavy horses, kept for the old streets; it goes along -z"""
    m = V(6153); [m.turned(lambda: beast(m, far, c, tint(c, 1.15), 2.3, 1.45, .10, .24, .16, [(0, 1.0, 1.35), (0, .7, 1.4)], .40), x, -3.0) for x, c in ((-.62, '#6a4630'), (.62, '#5a3a28'))]; [m.lathe(x, .02, -3 + z, [(.17, 0), (.13, .28)], 5, '#e4dccb') for x0 in (-.62, .62) for x in (x0 - .24, x0 + .24) for z in (-.83, .83)]
    m.box(0, 1.05, 1.6, 2.1, .16, 4.4, '#7a2a22'); [m.lathe(s * 1.1, r, z, [(r, -.05), (r, .05), (r * .86, .06), (r * .86, .01)], 10 if far else 20, '#c8a030', axis=(s, 0, 0)) for s in (-1, 1) for z, r in ((0, .5), (3.0, .62))]; far or [m.rod((s * 1.1, r + math.cos(a) * r * .9, z + math.sin(a) * r * .9), (s * 1.1, r - math.cos(a) * r * .9, z - math.sin(a) * r * .9), .03, .03, 4, '#c8a030') for s in (-1, 1) for z, r in ((0, .5), (3.0, .62)) for a in np.arange(5) * .628]
    [m.lathe(x, y, z, [(.30, -.42), (.37, 0), (.30, .42), (0, .425)], 7 if far else 12, '#8a5a34', axis=(1, 0, 0)) for x in (-.5, .5) for y, z in ((1.6, .9), (1.6, 1.7), (1.6, 2.5), (2.25, 1.3), (2.25, 2.1))]; m.box(0, 1.8, -.4, 1.9, .1, .5, '#5a2018'); m.rod((0, .9, -.6), (0, 1.0, -4.0), .06, .05, 4, '#5a3a24'); return m


# ---- the old hall with the steeple, the college, the prison, the boathouses, the rowers
@thing('si_hall1', 74, 32, 3500, foot=0)
def oldhall(far):
    """the old state house: red brick, white windows, a low wing on each side, a white steeple with its clock lit"""
    m = V(6180); W, D, H = 33.0, 14.0, 10.5; m.box(0, 0, D / 2, W, H, D, '#8a4634'); m.box(0, 0, -.05, W + .2, .9, .3, MARBLE2); m.quad((W / 2, H, 0), (-W / 2, H, 0), (-W / 2 + 2, H + 4, D / 2), (W / 2 - 2, H + 4, D / 2), '#5a554e', both=True); m.quad((W / 2, H, D), (-W / 2, H, D), (-W / 2 + 2, H + 4, D / 2), (W / 2 - 2, H + 4, D / 2), '#5a554e', both=True); m.box(0, H - .5, D / 2, W + .8, .6, D + .8, '#ece6d8')
    for i in range(9):
        x = -W / 2 + W * (i + .5) / 9
        for y, h in ((1.4, 2.9), (6.0, 2.7)):
            if i == 4 and y < 2: m.F(-1.2, 1.2, .3, 4.2, -.2, '#ece6d8'); m.F(-.8, .8, .3, 3.5, -.22, '#3a4a42'); continue
            m.F(x - .85, x + .85, y - .15, y + h + .3, -.04, '#ece6d8'); m.F(x - .62, x + .62, y, y + h, -.06, '#ffd08a' if (i + int(y)) % 4 == 0 else '#3c464c', .5 if (i + int(y)) % 4 == 0 else 0, .3); far or [m.F(x - .62, x + .62, y + h * q, y + h * q + .05, -.08, '#ece6d8') for q in (.25, .5, .75)]
    for s in (-1, 1): x = s * 28; m.box(x, 0, 6, 15, 6.6, 9, '#8a4634'); m.quad((x + 7.8, 6.6, 1), (x - 7.8, 6.6, 1), (x - 6, 9.6, 6), (x + 6, 9.6, 6), '#5a554e', both=True); [m.F(x + e - .7, x + e + .7, 1.2, 3.8, 1.42, '#ece6d8') or m.F(x + e - .5, x + e + .5, 1.4, 3.6, 1.40, '#3c464c', 0, .4) for e in (-5, -1.7, 1.7, 5)]; [m.box(s * 19 + q * 1.6, 0, 4, .5, 3.4, .5, '#ece6d8') for q in (-1, 0, 1)]; m.box(s * 18.6, 3.4, 5, 5, .5, 3, '#ece6d8')
    z = D + 3.6; m.box(0, 0, z, 9.4, 19, 9.4, '#8a4634'); m.box(0, 19, z, 10.2, .8, 10.2, '#ece6d8'); w = '#efe9da'; m.box(0, 19.8, z, 7.6, 6.4, 7.6, w); m.box(0, 26.2, z, 8.4, .6, 8.4, w)
    for k in range(4): m.turned(lambda: (m.poly(outline('r', 0, 10, 13.4, 2.2, 9), -4.75, '#ece6d8'), m.lathe(0, 23, -3.86, [(1.9, 0), (1.9, .12), (1.65, .14)], 12 if far else 26, '#c8a84a', axis=(0, 0, -1)), m.lathe(0, 23, -3.9, [(1.62, .10), (0, .11)], 12 if far else 26, '#fff0c4', .95, axis=(0, 0, -1)), m.quad((-.07, 22.6, -4.06), (.07, 22.6, -4.06), (.07, 24.3, -4.06), (-.07, 24.3, -4.06), '#2a2420', both=True), m.quad((-.3, 22.9, -4.06), (1.0, 22.5, -4.06), (1.0, 22.68, -4.06), (-.3, 23.08, -4.06), '#2a2420', both=True)), 0, z, 90 * k)
    n = 7 if far else 16; m.lathe(0, 26.8, z, [(3.2, 0), (3.2, .5), (2.7, .6), (2.6, 5.4), (3.1, 5.8), (3.1, 6.3), (2.0, 7.2), (1.4, 8.4), (1.3, 11.0), (1.7, 11.3), (1.1, 12.6), (.35, 15), (.12, 20.5)], n, w); far or [m.poly(outline('r', 0, 28, 30.6, 1.0, 7), 0, w)]; m.ball(0, 47.6, z, .4, '#d8b04a', 6); m.box(0, 48, z, .08, 1.6, .08, '#d8b04a'); return m
@thing('si_wall', 24, 1.2, 1400, foot=0)
def collegewall(far): m = V(6190); m.box(0, 0, .4, 24.05, 3.1, .8, '#9a9386'); m.box(0, 3.1, .4, 24.05, .3, 1.15, '#b0a99b'); m.box(0, 3.4, .4, 24.05, .05, 1.0, SNOW); far or [m.F(x, x + .03, 0, 3.1, -.01, '#7a7468') for x in np.arange(-12, 12, 1.7)]; far or [m.F(-12, 12, y, y + .03, -.01, '#7a7468') for y in (.8, 1.55, 2.3)]; return m
@thing('si_college', 34, 50, 3500, foot=0)
def college(far):
    """the college behind its wall: a white marble temple with columns all round"""
    from .sights import column; m = V(6191); W, D, y, h = 32.0, 46.0, 2.4, 16.0; c = '#dcd7ca'; [m.box(0, y * i / 5, D / 2, W + 5 - i, y / 5, D + 5 - i, tint(c, .95)) for i in range(5)]; m.box(0, y, D / 2, W - 9, h, D - 9, tint(c, .82)); k = 8
    for i in range(k): x = -W / 2 + 1 + (W - 2) * i / (k - 1); column(m, x, 1, y, h, .95, far, c)
    for s in (-1, 1): [column(m, s * (W / 2 - 1), 1 + (D - 2) * i / 10, y, h, .95, True, c) for i in range(1, 11)]
    t = y + h; m.box(0, t, D / 2, W + 1, 2.6, D + 1, c); m.add([(-W / 2 - .8, t + 2.6, -.5), (W / 2 + .8, t + 2.6, -.5), (0, t + 7, -.5)], [(0, 0, -1)] * 3, rgb(c), [0, 2, 1]); [m.quad((s * (W / 2 + .8), t + 2.6, -.8), (0, t + 7.2, -.8), (0, t + 7.2, D + 1), (s * (W / 2 + .8), t + 2.6, D + 1), '#a9a89f', both=True) for s in (-1, 1)]; m.F(-1.6, 1.6, y, y + 7, 4.4, '#3a3a36'); return m
@thing('si_gate', 12, 3, 900, foot=0)
def gate(far): m = V(6192); [m.box(s * 4.4, 0, .5, 1.8, 5.4, 1.8, '#b0a99b') for s in (-1, 1)]; [m.lathe(s * 4.4, 5.4, .5, [(1.1, 0), (1.1, .4), (.5, .6), (.62, 1.4), (0, 2)], 6 if far else 10, '#c2bbad') for s in (-1, 1)]; [m.turned(lambda: [m.box(s * -.0 + (-1.75 * s) + .35 * s * i, 0, 0, .05, 3.4 - .1 * abs(5 - i), .05, '#1f2426') for i in range(11)], s * 3.4 - s * 0, .5 + 1.6, s * 62) for s in (-1, 1) if not far]; return m
@thing('si_prison', 30, 3, 2200, foot=0)
def prisonwall(far): m = V(6200); c = '#6f6a62'; m.box(0, 0, 1, 30.1, 9.2, 2.2, c); m.box(0, 9.2, .9, 30.1, .5, 2.9, tint(c, 1.15)); m.box(0, 9.7, .9, 30.1, .05, 2.7, SNOW); far or [m.F(x, x + w, y, y + .62, -.12, tint(c, m.R.uniform(.82, 1.18))) for y in np.arange(.2, 8.8, .68) for x, w in [(q + m.R.uniform(-.2, .2), m.R.uniform(.7, 1.2)) for q in np.arange(-14.6, 14, 1.35 + .1 * (y % 2))]]; return m
@thing('si_keep', 40, 14, 3000, foot=0)
def prisongate(far):
    """the old prison's gatehouse: two square towers with battlements, a tall arch between them"""
    m = V(6201); c = '#77716a'; bat = lambda x, z, w, y, d: [m.box(x - w / 2 + w * (i + .5) / 5, y, z, w / 5 * .6, 1.3, d, tint(c, 1.08)) for i in range(5)]
    m.box(0, 0, 5, 16, 17, 10, c); m.poly(outline('r', 0, 0, 6.2, 4.4, 10), -.08, '#2a2622'); m.band(outline('r', 0, 0, 6.2, 4.4, 10), outline('r', 0, 0, 6.2, 4.4, 10, .8), -.3, tint(c, 1.2)); bat(0, 0, 16, 17, 1.0); m.lathe(0, 17, 5, [(3.4, 0), (3.2, 9), (3.8, 9.4), (3.8, 10.6)], 8, c)
    for s in (-1, 1): m.box(s * 11, 0, 4.4, 8, 22, 9.6, c); m.box(s * 11, 21, 4.4, 9, 1, 10.6, tint(c, 1.1)); bat(s * 11, -.4, 9, 22, .8); bat(s * 11, 9.2, 9, 22, .8); [m.F(s * 11 + e - .28, s * 11 + e + .28, y, y + 3.4, -.45, '#1f1d1a') for e in (-2, 2) for y in (5, 13)]
    return m
def boathouse(n, seed, W, wall_, roofc, tower=False, half=True):
    @thing(f'bh_{n}', W, 20, 2200, foot=0)
    def f(far):
        """a rowing club's house: boat doors below, a steep roof, dormers, ordinary lamps by its door"""
        m = V(6220 + seed); D, H = 19.0, 7.0; a, b = -W / 2, W / 2; [m.quad(*q, tint(wall_, k)) for q, k in ((((b, 0, 0), (a, 0, 0), (a, H, 0), (b, H, 0)), 1), (((b, 0, D), (b, 0, 0), (b, H, 0), (b, H, D)), .92), (((a, 0, 0), (a, 0, D), (a, H, D), (a, H, 0)), .92), (((a, 0, D), (b, 0, D), (b, H, D), (a, H, D)), .9))]
        P = H + W * .42; [m.quad((e * (W / 2 + .7), H - .5, -.9), (0, P, -.9), (0, P, D + .9), (e * (W / 2 + .7), H - .5, D + .9), roofc, both=True) for e in (-1, 1)]; [m.add([(a, H, z), (b, H, z), (0, P - .3, z)], [(0, 0, 1 if z else -1)] * 3, rgb(tint(wall_ if not half else '#e6dcc4', 1)), [0, 2, 1] if z == 0 else [0, 1, 2]) for z in (0, D)]
        if half and not far:
            for z, s in ((-.06, -1),): [m.quad((x - .1, y0, z), (x + .1, y0, z), (x + .1 + dx, y1, z), (x - .1 + dx, y1, z), '#4a3426', both=True) for x, y0, y1, dx in ((-W * .25, H, H + W * .2, 0), (0, H, P - .6, 0), (W * .25, H, H + W * .2, 0), (-W * .22, H, H + 2.2, W * .2), (W * .22, H, H + 2.2, -W * .2))]; m.F(a, b, H - .1, H + .15, -.07, '#4a3426')
        k = 3 if W > 15 else 2
        for i in range(k): x = a + W * (i + .5) / k; m.poly(outline('r', x, .1, 2.9, 2.9, 8), -.06, ['#4a5f52', '#6a3a30', '#3f4f66'][seed % 3]); m.F(x - .8, x + .8, 4.6, 6.2, -.05, '#ffcf8a' if (i + seed) % 3 == 0 else '#3c464c', .6 if (i + seed) % 3 == 0 else 0, .3)
        for i in range(0 if far else 3): z = 4 + 5.5 * i; [m.box(e * (W * .30), H + W * .10, z, 1.9, 2.0, 1.9, wall_) or m.quad((e * W * .30 - 1.2, H + W * .1 + 2.0, z - 1.2), (e * W * .30 + 1.2, H + W * .1 + 2.0, z - 1.2), (e * W * .30 + 1.2, H + W * .1 + 2.9, z), (e * W * .30 - 1.2, H + W * .1 + 2.9, z), roofc, both=True) for e in (-1, 1)]
        for e in (-1, 1): [m.quad(*[(e * (W / 2 + .03), y, z) for y, z in ((y0, z0 - .6), (y0, z0 + .6), (y0 + h, z0 + .6), (y0 + h, z0 - .6))], '#ffcf8a' if (i + j + seed) % 4 == 0 else '#3c464c', .5 if (i + j + seed) % 4 == 0 else 0, .3, both=True) for i, z0 in enumerate((3, 7, 11, 15)) for j, (y0, h) in enumerate(((1.2, 1.7), (4.4, 1.6)))]
        if tower: m.lathe(a + .6, 0, .6, [(2.2, 0), (2.2, 10.4), (2.6, 10.6), (0, 16.4)], 8 if far else 16, tint(wall_, 1.05)); m.lathe(a + .6, 10.5, .6, [(2.75, 0), (0, 6.4)], 8 if far else 16, roofc)
        [m.ball(x, 3.4, -.5, .15, '#ffe0a8', 5, 1.0) for x in (a + W * .5,)]; m.box(b - 1.6, H + 2, D * .6, 1.1, W * .42, 1.1, '#8a5a48'); return m
boathouse('a', 1, 15, '#8f6a55', '#5a4a42', True); boathouse('b', 2, 18, '#b0a48c', '#6a4038'); boathouse('c', 3, 13, '#7a4a3c', '#4f5a5c', False, False); boathouse('d', 4, 17, '#9c8f7a', '#574a44', True); boathouse('e', 5, 14, '#94796a', '#5f4a40')
@thing('ro8_shell', 2, 18, 900, foot=0)
def eight(far):
    """an eight on the river, eight backs and a small cox, oars out; it goes along -z"""
    m = V(6240); n = 6 if far else 12; Z = np.linspace(-9, 9, n); w = lambda z: .30 * (1 - (abs(z) / 9) ** 2.4) + .02
    for p, q in zip(Z, Z[1:]): [m.quad((s * w(p), .28, p), (s * w(q), .28, q), (0, .0, q), (0, .0, p), '#c9a868', both=True) for s in (-1, 1)]; m.quad((-w(p), .27, p), (w(p), .27, p), (w(q), .27, q), (-w(q), .27, q), '#e0d2a8', both=True)
    for i in range(8):
        z = -5.6 + 1.32 * i; s = 1 if i % 2 else -1; m.rod((0, .3, z + .1), (0, .86, z - .16), .17, .20, 5 if far else 7, ['#7a2a2a', '#e6e0d0'][i % 2]); m.ball(0, 1.04, z - .22, .12, ['#5a3a28', '#c89a78'][i % 3 > 0], 5 if far else 7); m.rod((s * .25, .55, z - .45), (s * 3.6, .06, z - 1.0 + .5), .022, .02, 3, '#e8e0c8'); m.quad((s * 3.1, .12, z - .55), (s * 3.75, .02, z - .5), (s * 3.75, .12, z - .30), (s * 3.1, .2, z - .4), '#b02a24', both=True); [m.rod((e * .15, .78, z - .14), (s * .3, .56, z - .45), .05, .04, 4, ['#7a2a2a', '#e6e0d0'][i % 2]) for e in (-1, 1)]
    m.rod((0, .3, 5.6), (0, .72, 5.55), .15, .16, 6, '#2f4a6a'); m.ball(0, .9, 5.5, .12, '#c89a78', 6); return m
@thing('st_steam', 1.4, 1.4, 200, foot=0)
def grate(far): m = V(6250); m.box(0, .0, 0, 1.3, .02, .8, '#2c2c2c'); far or [m.box(-.6 + .15 * i, .02, 0, .05, .015, .76, '#5a5a58') for i in range(9)]; return m
@thing('st_gym', 7.2, 14, 900, foot=0, glow=[6, '#ffe2b0', .5, 1.5])
def gym(far):
    """a gym's steamed-up window, one man alone at the bag behind it (a shape, no likeness)"""
    m = V(6251); body(m, 7.2, 14, 11.2, far); wall(m, -3.6, 3.6, 4, 11.2); m.F(-3.6, 3.6, 0, 4, .0, '#3f3a34'); m.F(-2.9, 1.6, .9, 3.3, -.05, '#f0cf98', .72); m.F(2.2, 3.2, .1, 2.6, -.05, '#2a3a34')
    k = '#8f7450'; m.poly([(-1.1, .9), (-.7, .9), (-.62, 1.5), (-.45, 1.9), (-.5, 2.35), (-.95, 2.35), (-1.05, 1.8)], -.07, k, .3); m.poly([(-.72 + .17 * math.cos(a), 2.55 + .19 * math.sin(a)) for a in np.arange(8) * .785], -.07, k, .3); m.poly([(-.55, 2.12), (.18, 2.28), (.2, 2.45), (-.55, 2.32)], -.08, k, .3); m.poly([(.35, 1.35), (.75, 1.35), (.78, 2.5), (.32, 2.5)], -.07, '#7a4a30', .25); m.rod((.55, 2.5, -.07), (.55, 3.3, -.07), .015, .015, 3, k)
    m.box(-.6, 3.45, -.1, 4.6, .5, .08, '#2a3038'); far or write(m, 'GYMNASIUM', -.6, 3.52, -.16, .32, '#d8c890', most=4.0); [sash(m, x, y, 1.1, 1.9, far) for x in (-2.2, 0, 2.2) for y in (4.9, 8.2)]; cornice(m, 7.2, 11.2, far, '#5a4a3a'); return m

def block(n, seed, W, D, tall, kinds):
    @thing(f'bk_{n}', W, D, 5200, foot=0)
    def f(far):
        """a whole block of the city, for the distance only: rows of roofs at uneven heights, a yard between them, chimneys, snow on the roofs"""
        m = V(6300 + seed); R = m.R
        for s in (-1, 1):
            x = -W / 2
            while x < W / 2 - 3:
                w = R.uniform(9, 19); w = min(w, W / 2 - x); h = R.uniform(*tall); d = R.uniform(11, 14); z = s * (D / 2 - d / 2); c = kinds[R.integers(len(kinds))]; m.box(x + w / 2, -1.5, z, w, h + 1.5, d, tint(c, R.uniform(.85, 1.1))); m.box(x + w / 2, h, z, w - .4, .12, d - .4, '#c9ced6'); zz = s * (D / 2 + .05)
                for q in range(int(h / 3.2)): y = 1.2 + 3.1 * q; m.quad((x + .7, y, zz), (x + w - .7, y, zz), (x + w - .7, y + 1.5, zz), (x + .7, y + 1.5, zz), tint('#4a4f56', R.uniform(.8, 1.3)), .0, .2, both=True)
                m.box(x + w * .3, h, z + 2, .9, 1.6, .9, '#7a4a3c'); x += w + (.0 if R.random() < .85 else 5)
        for e in (-1, 1): m.box(e * (W / 2 - 6), -1.5, 0, 12, R.uniform(*tall) + 1.5, D - 26, tint(kinds[0], R.uniform(.85, 1.1)))
        return m
BR = ['#7a4032', '#6a382c', '#86503e', '#7e4a3a', '#8f8576']
block('a', 1, 96, 56, (7, 10), BR); block('b', 2, 96, 56, (8, 13), BR); block('c', 3, 104, 60, (7, 11), BR); block('d', 4, 90, 58, (9, 18), BR + ['#9a917f']); block('e', 5, 80, 62, (12, 26), ['#8a5544', '#a0957f', '#8f8678', '#7a4a3c'])
