"""Monaco's sights. The Casino after Garnier's front of 1879, freely and larger; everything else a type, not a portrait: no modern signature building, no sculpture, no names of hotels. [monaco, 27 Dec 2026]"""
from .forms import *
from .forms import tint, rgb
GOLDEN = '#e2b85a'


def cupola(m, x, z, y, r, far, tall=1.0):
    """an open belfry under a ribbed copper dome"""
    n = 8 if far else 16; m.lathe(x, y, z, [(r * 1.12, 0), (r * 1.12, .5), (r, .55)], n, STONE)
    for i in range(8): a = (i + .5) / 8 * 6.2832; m.box(x + math.cos(a) * r * .92, y + .5, z + math.sin(a) * r * .92, .55, 4.2 * tall, .55, CREAM) if not far or i % 2 == 0 else None
    m.lathe(x, y + .5, z, [(r * .62, 0), (r * .62, 4.2 * tall)], 6 if far else 10, tint(GLOWW, 1.05), .55); m.lathe(x, y + 4.6 * tall, z, [(r * .9, 0), (r * 1.18, .25), (r * 1.18, .75), (r, .8)], n, STONE)
    dome(m, x, y + 5.3 * tall, z, r * .98, far, h=r * 1.25, col=COPPER, ribs=8, lantern=True, cross_=False); t = y + 5.3 * tall + r * 1.25 + r * .8; m.lathe(x, t, z, [(.10, 0), (.05, 2.6), (.01, 3.4)], 4, GOLDEN, .1)


@thing('ms_casino', 66, 74, 6000)
def casino(far):
    m = V(101); W = 66; H = 15.5
    def mass(x0, x1, z0, z1, h, col=CREAM): m.box((x0 + x1) / 2, -4, (z0 + z1) / 2, x1 - x0, h + 4, z1 - z0, col); m.box((x0 + x1) / 2, h - .3, (z0 + z1) / 2, x1 - x0 + 1.2, .6, z1 - z0 + 1.2, STONE); m.box((x0 + x1) / 2, h + .3, (z0 + z1) / 2, x1 - x0 + .2, 1.1, z1 - z0 + .2, tint(CREAM, 1.02))
    mass(-33, 33, 3, 30, H); mass(-26, 26, 30, 74, H + 3); mass(-17, 17, 0, 14, H + 4.5); [mass(s * 21 - 5, s * 21 + 5, .8, 12, H + 6) for s in (-1, 1)]
    def slope(x0, x1, z0, z1, y, h, k): lo = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]; hi = [(x0 + k, y + h, z0 + k), (x1 - k, y + h, z0 + k), (x1 - k, y + h, z1 - k), (x0 + k, y + h, z1 - k)]; [m.quad(lo[(i + 1) % 4], lo[i], hi[i], hi[(i + 1) % 4], tint(COPPER, (1, .9, .86, .94)[i]), 0, .15) for i in range(4)]; m.quad(hi[1], hi[0], hi[3], hi[2], tint(COPPER, 1.08))
    slope(-31, 31, 5, 29, H + 1, 3.4, 5); slope(-24, 24, 32, 72, H + 4, 6.5, 9); slope(-15.5, 15.5, 1.5, 13, H + 5.6, 5.2, 4.2)
    for s in (-1, 1): cupola(m, s * 21, 6.4, H + 6.8, 3.9, far, 1.25)
    # three great arches in the middle, five more to each side, two rows of light
    for x in (-10, 0, 10): window(m, x, 1.0, 5.4, 4.6, far, 'r', .9, z=0, frame=STONE, o=.45, glass=GLOWW, sill=False); window(m, x, 10.2, 14.4, 3.6, far, 'r', .75, z=0, frame=STONE, o=.35, sill=False)
    for x in (-15.6, -5, 5, 15.6): m.box(x, 0, -.35, 1.3, H + 4.2, .9, STONE); far or m.lathe(x, 1, -1.0, [(.62, 0), (.5, .4), (.44, 7.0), (.7, 7.5), (.7, 7.9)], 10, '#f1e6d0'); m.box(x, 8.9, -.9, 1.7, .5, 1.6, STONE)
    for s in (-1, 1):
        window(m, s * 21, 1.2, 5.6, 3.6, far, 'r', .8, z=.8, frame=STONE, o=.4, sill=False); window(m, s * 21, 10.0, 15.6, 3.2, far, 'r', .8, z=.8, frame=STONE, o=.35, sill=False); [m.box(s * 21 + q * 4.6, 0, .5, .8, H + 5.6, .7, STONE) for q in (-1, 1)]
        window(m, s * 29.6, 1.2, 5.4, 3.0, far, 'r', .7, z=3, frame=STONE, sill=False); window(m, s * 29.6, 9.6, 13, 2.6, far, 'r', .6, z=3, frame=STONE, sill=False); [m.F(s * 29.6 - 1, s * 29.6 + 1, 0, 0, 3, CREAM) for _ in ()]
    m.box(0, 8.6, -.5, 33, .5, 1.3, STONE); m.box(0, H + 1.8, -.2, 33, .35, .8, STONE)
    # the clock in its scrolled gable between the towers
    m.box(0, H + 5.4, 1.2, 9, 3.2, 2.6, CREAM); m.poly([(-5.2, H + 8.6), (5.2, H + 8.6), (3.4, H + 10.6), (0, H + 12.2), (-3.4, H + 10.6)], -.12, STONE); m.quad((5.2, H + 8.6, 2.5), (-5.2, H + 8.6, 2.5), (0, H + 12.2, 2.5), (0, H + 12.2, 2.5), STONE, both=True)
    m.poly([(1.9 * math.cos(a), H + 7.6 + 1.9 * math.sin(a)) for a in np.linspace(0, 6.283, 9 if far else 21)[:-1]], -.18, GOLDEN, .25); m.poly([(1.6 * math.cos(a), H + 7.6 + 1.6 * math.sin(a)) for a in np.linspace(0, 6.283, 9 if far else 21)[:-1]], -.22, '#fff6e0', .6); m.box(.32, H + 7.5, -.3, .9, .16, .05, '#2c2f31'); m.box(0, H + 7.6, -.3, .14, 1.3, .05, '#2c2f31')
    # the glass canopy over the steps, and the steps
    m.box(0, 6.6, -3.6, 17, .28, 7.0, '#3a5148'); m.quad((8.3, 6.95, -7.0), (-8.3, 6.95, -7.0), (-8.3, 7.6, -.2), (8.3, 7.6, -.2), '#cfe0dc', .28, .6, both=True); [m.lathe(x, -.2, -6.7, [(.16, 0), (.1, .5), (.09, 6.6), (.3, 6.8)], 6, '#2f3f38') for x in (-7.8, -2.7, 2.7, 7.8)]
    if not far:
        for x in np.linspace(-8, 8, 25): m.ball(x, 6.52, -7.1, .13, '#ffe6b0', 5, .95)
        for s in (-1, 1):
            rail(m, *sorted((s * 17.5, s * 32.5)), H + 1.4, 3.1, False, col=CREAM, step=.6); m.lathe(s * 12.2, H + 5.6, 1.0, [(.9, 0), (.8, .5), (.45, .7), (.75, 1.6), (.5, 2.4), (.1, 2.7)], 8, STONE)
            for q in (s * 17.2, s * 24.8): m.lathe(q, H + 7.4, 1.4, [(.5, 0), (.7, .5), (.4, 1.0), (.1, 1.5)], 7, STONE)
        for x in np.linspace(-32, 32, 40): m.box(x, H - .75, 2.4 if abs(x) > 26 else .3 if abs(x) > 16.5 else -.35, .5, .45, .6, tint(STONE, .94))
        for i in range(7): x = -9 + 3 * i; m.lathe(x, 8.2, -.85, [(.35, 0), (.5, .3), (.2, .6)], 6, GOLDEN, .1)
    for i in range(5): m.box(0, -.2 - 0 * i + .16 * i - .3, -4.4 + .42 * i, 20 - i * .5, .36, 8.4 - .84 * i, STONE)
    for z in np.linspace(36, 70, 5 if far else 7):
        for s in (-1, 1): x = s * 26.06; a, b = (z - 1.6, z + 1.6)[::s]; m.quad((x, 5, b), (x, 5, a), (x, 13, a), (x, 13, b), GLOWW, .6)
    for z in (9, 15, 21, 27):
        for s in (-1, 1): x = s * 33.06; a, b = (z - 1.3, z + 1.3)[::s]; m.quad((x, 1.2, b), (x, 1.2, a), (x, 7, a), (x, 7, b), GLOWW, .6); m.quad((x, 9.5, b), (x, 9.5, a), (x, 13.4, a), (x, 13.4, b), GLOWW, .5)
    m.flood(.10, 14); return m


@thing('ms_hotel', 46, 24, 4000)
def hotel(far, seed=102, wall=CREAM, cloth='#f2ede0', guests=False, deep=5):
    """the grand hotel on the square: six floors of balconies, a round corner under a dome, statuesque but nobody's"""
    m = V(seed); W, D, h0, h, fl = 46, 24, 6.2, 4.0, 5; H = h0 + h * fl; m.box(0, -deep, D / 2, W, H + deep, D, wall); X = np.linspace(-W / 2 + 2.2, W / 2 - 2.2, 13); m.box(0, h0 - .4, -.2, W + .6, .5, .8, STONE)
    for x in X: window(m, x, .9, 3.6, 2.3, far, 'r', .75, frame=STONE, o=.22, sill=False); far or awning(m, x, 5.1, 2.8, far, cloth, None, 1.6, .5)
    for k in range(fl):
        y = h0 + h * k
        for x in X: win(m, x, y + .15, 1.5, 2.8, far, lit(m, .6))
        iron(m, -W / 2 + .4, W / 2 - .4, y + .02, far, col='#4a5258') if k in (0, 2, 4) else [iron(m, x - 1.1, x + 1.1, y + .02, far, deep=.5, col='#4a5258') for x in X if not far]
        for s in (-1, 1): leafs(m, s, W, D, y + .3, 2.6, 5 if not far else 3, far, .5)
        backs(m, W, D, y + .3, 2.4, 10 if not far else 5, .5)
    for x in (-W / 2 + .5, -7.6, 7.6, W / 2 - .5): m.box(x, h0, -.2, 1.0, H - h0, .5, STONE)
    cornice_(m, W, D, H, o=.9, h=.6); mansard(m, W, D, H + .6, far, h=4.6, slope=1.6, col='#7c878d', n=11, p=.5)
    dome(m, 0, H + 4.6, 5.2, 5.4, far, h=5.2, col='#7c878d', ribs=12, cross_=False); m.box(0, H + .4, 3.6, 12.4, 5.2, 7.4, CREAM); m.box(0, H + 5.4, 3.6, 13.2, .5, 8.2, STONE); window(m, 0, H + 1.4, H + 3.4, 3.4, far, 'r', .8, z=-.1, frame=STONE, sill=False)
    m.box(0, 5.4, -3, 12, .3, 6, '#3a4046'); [m.box(x, 0, -5.7, .22, 5.4, .22, '#3a4046') for x in (-5.6, 5.6)]; far or [m.ball(x, 5.3, -5.95, .12, '#ffe6b0', 5, .95) for x in np.linspace(-5.8, 5.8, 17)]; m.lathe(0, H + 14.6, 5.2, [(.08, 0), (.05, 5)], 4, '#d8d8d8'); m.quad((0, H + 17.4, 5.2), (3.2, H + 17.2, 5.4), (3.2, H + 18.3, 5.4), (0, H + 18.4, 5.2), RED_, both=True); m.quad((0, H + 16.3, 5.2), (3.2, H + 16.1, 5.4), (3.2, H + 17.2, 5.4), (0, H + 17.4, 5.2), WHITE_, both=True)
    m.flood(.07, 12); return m


@thing('ms_grand', 46, 24, 4000)
def grand(far):
    """the hotel over the Hairpin: warm walls, red awnings, guests on every balcony, its invented name in lights along the roof"""
    from . import art
    from .things import person
    m = hotel(far, 107, '#f3cfa4', RED_, deep=16)
    if not far:
        for k in range(5):
            for i in range(5 - k // 2): x = m.R.uniform(-20, 20); [person(m, x + .62 * j, 6.2 + 4.0 * k + .04, -.42, m.R, arms=m.R.random() < .5) for j in range(int(m.R.integers(1, 4)))]
    g, w = art.words('HOTEL MIRELUNA', 2.3, 'poster', .09); m.box(-13.5, 31.0, -.1, 17.5, .12, .1, '#5a6266'); board(m, [(art.affinity.translate(g, .1, .1), '#ffe2a0')], w + .2, 2.6, 7.0 + w / 2 - .0 if False else -13.5 + w / 2, 31.1, -.16, glow=.95, step=90)
    return m


@thing('ms_parvis', 30, 20, 1100)
def parvis(far):
    """the chapel's terrace: a balustrade, seven broad steps, two stone urns with flowers, lanterns"""
    m = V(108); m.box(0, -3, 11.0, 27, 3.0, 36, '#e6d8ba')
    for i in range(7): m.box(0, -3, -7.2 - .42 * i, 13 + .5 * i, 2.86 - .28 * (i + 1) + .14, .9, '#efe4ca')
    for s in (-1, 1):
        m.box(s * 10.2, 0, -6.7, 6.6, .9, .35, STONE); m.box(s * 13.3, 0, 8, .35, .9, 29, STONE); m.lathe(s * 7.0, 0, -6.7, [(.55, 0), (.55, 1.2), (.35, 1.3), (.8, 1.9), (.85, 2.0), (.1, 1.9)], 7 if far else 12, '#d9c9a6'); mound(m, s * 7.0, 2.3, -6.7, .75, 10 if far else 26); far or flowers(m, s * 7.0, 2.3, -6.7, .75, 12, ['#ef8fa8', '#f7d8de'], .14)
        m.lathe(s * 12.4, 0, -6.2, [(.12, 0), (.07, 4.2)], 6, '#2f4a42'); m.lathe(s * 12.4, 4.2, -6.2, [(.16, 0), (.30, .2), (.30, .75), (.05, .95)], 7, '#ffe0a8', .95)
    return m


@thing('ms_cafe', 34, 16, 2600)
def cafe(far):
    """the great cafe across the square: a low glass front under striped awnings, a copper dome over its corner"""
    m = V(103); W, D, H = 34, 16, 9.5; m.box(0, -4, D / 2, W, H + 4, D, CREAM)
    for x in np.linspace(-W / 2 + 2.4, W / 2 - 2.4, 8): m.F(x - 1.8, x + 1.8, .3, 3.7, -.08, GLOWW, .85); awning(m, x, 4.6, 4.1, far, RED_, WHITE_, 2.6, .7); window(m, x, 5.6, 7.4, 1.7, far, 'r', .6, frame=STONE)
    if not far: [m.box(x, .2, -.12, .1, 3.6, .1, '#3a4a3c') for x in np.linspace(-W / 2 + .6, W / 2 - .6, 17)]
    cornice_(m, W, D, H, o=.7, h=.5); flat(m, W, D, H + .4, far); dome(m, -W / 2 + 5, H + 2.6, 4.6, 4.2, far, h=4.4, col=COPPER, ribs=8, cross_=False); m.lathe(-W / 2 + 5, H + .2, 4.6, [(4.4, 0), (4.4, 2.5)], 12, CREAM); m.flood(.10, 8); return m


@thing('ms_chapel', 11, 17, 1500)
def chapel(far):
    """the little church in its ravine at the first bend: pale stone, a round window, one slim tower with a red cap"""
    m = V(104); W, D, H = 9, 15, 9; m.box(0, -3, D / 2, W, H + 3, D, '#f4e6c8'); m.poly([(-W / 2, H), (W / 2, H), (0, H + 4.6)], -.02, '#f4e6c8'); [m.quad((s * (W / 2 + .5), H - .4, -.4), (s * (W / 2 + .5), H - .4, D + .3), (0, H + 5.0, D + .3), (0, H + 5.0, -.4), '#b9674a', both=True) for s in (-1, 1)]
    door(m, 0, 2.2, 4.4, far, kind='r', col='#6b4028', frame=STONE); m.poly([(1.2 * math.cos(a), 7.2 + 1.2 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], -.12, STONE); m.poly([(.9 * math.cos(a), 7.2 + .9 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], -.16, '#f0b860', .8)
    for s in (-1, 1): window(m, s * 3.1, 2.0, 4.2, .9, far, 'r', .5, frame=STONE); m.box(s * (W / 2 - .35), 0, -.12, .7, H, .3, STONE)
    m.box(5.6, -3, 3.6, 3.4, 18, 3.4, '#f4e6c8'); [m.F(5.6 - .55, 5.6 + .55, y, y + 2.2, 1.86, '#46565f') for y in (11.2,)]; m.box(5.6, 15, 3.6, 3.9, .4, 3.9, STONE); m.lathe(5.6, 15.4, 3.6, [(2.5, 0), (.05, 5.2)], 4, '#b9674a'); m.box(5.6, 20.6, 3.6, .12, 1.4, .12, GOLDEN); m.box(5.6, 21.3, 3.6, .7, .12, .12, GOLDEN); m.box(0, H + 4.6, -.1, .14, 1.6, .14, GOLDEN); m.box(0, H + 5.5, -.1, .9, .14, .14, GOLDEN)
    m.flood(.14, 7); return m


@thing('ms_palace', 232, 84, 7000)
def palace(far):
    """the palace on the Rock, larger than life so that it crowns the harbour from Tabac: a long pale front of three storeys over a sloping foot and a gallery, medieval towers with swallow-tailed battlements, a clock, the red and white flag"""
    m = V(105); P_, T1, T2 = '#f3dcb6', '#e4cda4', '#d6bd92'
    def crown(x, z, y, w, d, col):      # a gallery on brackets, then battlements
        m.box(x, y, z, w + 2.4, 1.8, d + 2.4, tint(col, .95)); m.box(x, y - 1.1, z, w + 1.2, 1.1, d + 1.2, tint(col, .72))
        for n, L, put in ((max(4, round(w / 4.2)), w, lambda a, s: (x + a, z + s * (d / 2 + .85), 2.3, .8)), (max(3, round(d / 4.6)), d, lambda a, s: (x + s * (w / 2 + .85), z + a, .8, 2.3))):
            for i in range(n):
                a = -L / 2 + (i + .5) * L / n
                for s in (-1, 1):
                    X, Z, ww, dd = put(a, s); m.box(X, y + 1.8, Z, ww, 2.2, dd, col)
                    if not far: [m.box(X + (e * .72 if ww > dd else 0), y + 4.0, Z + (e * .72 if dd > ww else 0), .8 if ww > dd else ww, .9, .8 if dd > ww else dd, col) for e in (-1, 1)]
    def lights(x0, x1, n, y, h, w, z, p=.72, arch=True):
        for x in np.linspace(x0, x1, n):
            g = lit(m, p); c = tint(GLOWW, m.R.uniform(.92, 1.08)) if g else '#5f6f78'
            if arch: m.F(x - w / 2 - .45, x + w / 2 + .45, y - .3, y + h + .7, z - .05, STONE); m.poly([(x + w / 2 * math.cos(a), y + h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 5 if far else 9)] + [(x - w / 2, y), (x + w / 2, y)], z - .12, c, g)
            else: m.F(x - w / 2 - .4, x + w / 2 + .4, y - .3, y + h + .5, z - .05, STONE); m.F(x - w / 2, x + w / 2, y, y + h, z - .10, c, g)
            far or m.box(x, y + h + 1.0, z - .25, w + 1.6, .35, .7, STONE)
    def mass(x0, x1, z0, z1, h, col, k=1): m.box((x0 + x1) / 2, -10, (z0 + z1) / 2, x1 - x0, h + 10, z1 - z0, col); crown((x0 + x1) / 2, (z0 + z1) / 2, h, x1 - x0, z1 - z0, col) if k else None
    mass(-86, 62, 8, 46, 34, P_); mass(-112, -60, 14, 60, 26, tint(P_, .95)); mass(56, 104, 16, 62, 27, tint(P_, .96)); mass(-70, 80, 46, 82, 39, tint(P_, .93))
    m.quad((62, 0, 3.5), (-86, 0, 3.5), (-86, 8.4, 7.9), (62, 8.4, 7.9), tint(T1, .96)); m.quad((62, -10, 3.5), (-86, -10, 3.5), (-86, 0, 3.5), (62, 0, 3.5), T2)
    for x, z, w, h, c in ((-98, 12, 19, 43, T1), (70, 9, 23, 52, T1), (102, 30, 16, 36, T2), (-4, 52, 19, 58, '#ead6b0'), (-56, 62, 16, 47, T1), (44, 66, 17, 50, T2)):
        m.box(x, -10, z, w, h + 10, w, c); crown(x, z, h, w, w, c)
        for y in ((h - 12, h - 25, h - 38) if h > 42 else (h - 11, h - 23)): y > 4 and lights(x - w * .22, x + w * .22, 2, y, 4.4, 2.0, z - w / 2, .7)
        for s in (-1, 1):
            X = x + s * (w / 2 + .1)
            for zz in (z - w * .2, z + w * .2): a, b = (zz - .9, zz + .9)[::s]; m.quad((X, h - 12, b), (X, h - 12, a), (X, h - 7.6, a), (X, h - 7.6, b), GLOWW, .6)
    lights(-79, 54, 15, 11.5, 5.6, 2.9, 7.95); lights(-79, 54, 15, 20.4, 5.0, 2.5, 7.95, .6); lights(-79, 54, 15, 28.3, 2.8, 1.9, 7.95, .5, False); lights(-86.5, -64, 3, 15, 4.6, 2.4, 13.9); m.box(-12, 18.4, 7.6, 148, .8, 1.2, STONE); m.box(-12, 27.0, 7.6, 148, .7, 1.1, STONE)
    lights(84, 99, 3, 15, 4.6, 2.4, 15.9)
    for x in np.linspace(-74.3, 49.3, 14): m.box(x, 8.4, 7.7, 1.2, 25, .6, tint(STONE, 1.02))      # flat piers between the windows
    # the gate under its loggia, two flights of steps
    m.box(-12, 0, 3.6, 30, 9.6, 5.4, STONE); m.box(-12, 9.6, 3.4, 32, .8, 6.4, tint(STONE, .96)); far or rail(m, -28, 4, 10.4, .4, False, col=STONE, step=.9)
    for x in (-22, -12, -2): m.poly([(x + 3 * math.cos(a), 5 + 3 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(x - 3, .2), (x + 3, .2)], .82, GLOWW if x != -12 else '#7a3a2a', .8 if x != -12 else .25)
    m.poly([(-4 + 4.6 * math.cos(a), 49 + 4.6 * math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]], 42.3, GOLDEN, .3); m.poly([(-4 + 3.9 * math.cos(a), 49 + 3.9 * math.sin(a)) for a in np.linspace(0, 6.283, 25)[:-1]], 42.2, '#fff6e0', .85); m.box(-4, 49, 42.0, .5, 3.1, .1, '#2c2f31'); m.box(-3.0, 48.8, 42.0, 2.2, .45, .1, '#2c2f31')
    m.lathe(70, 54, 9, [(.34, 0), (.16, 24)], 6, '#e6e6e6')
    for h0, h1, c in ((68, 72.5, WHITE_), (72.5, 77, RED_)):
        for i in range(4): x0, x1 = 70.2 + 3.6 * i, 73.8 + 3.6 * i; w0, w1 = (.9 * math.sin(i * 1.4), .9 * math.sin(i * 1.4 + 1.4)); m.quad((x0, h0 - .25 * i, 9 + w0), (x1, h0 - .25 * i - .25, 9 + w1), (x1, h1 - .25 * i - .25, 9 + w1), (x0, h1 - .25 * i, 9 + w0), c, .12, both=True)
    m.flood(.20, 34); return m


@thing('ms_cathedral', 26, 40, 6000)
def cathedral(far):
    """the white church of the Rock: a short tower over the crossing, two turrets"""
    m = V(106); C = '#f2efe8'; m.box(0, -12, 20, 18, 28, 36, C); m.poly([(-9, 16), (9, 16), (0, 22)], 1.98, C); [m.quad((s * 9.6, 15.8, 1.6), (s * 9.6, 15.8, 38.4), (0, 22.4, 38.4), (0, 22.4, 1.6), '#b9b2a4', both=True) for s in (-1, 1)]; m.box(0, -12, 26, 28, 26, 12, C)
    for s in (-1, 1): m.box(s * 10.6, -12, 4, 5, 34, 5, C); m.lathe(s * 10.6, 22, 4, [(3.4, 0), (.05, 6)], 4, '#a9a294'); m.F(s * 10.6 - .8, s * 10.6 + .8, 16, 19.5, 1.45, '#5a676c')
    m.box(0, 14, 26, 11, 14, 11, C); m.box(0, 28, 26, 12, .8, 12, STONE); m.lathe(0, 28.8, 26, [(7.4, 0), (.05, 5)], 4, '#a9a294'); [m.F(x - .7, x + .7, 21, 26, 20.45, '#5a676c') for x in (-3, 0, 3)]; door(m, 0, 4, 7.6, far, kind='r', col='#6b4a30', frame=STONE) if False else m.F(-2, 2, 0, 6, 1.94, '#6b4a30'); m.flood(.14, 14); return m


@thing('ms_terrace', 92, 44, 4200)
def terrace(far):
    """the great white hotel over the tunnel: a ship of balconies stepping back above the sea, gardens on every deck. It stands on the tunnel's roof"""
    m = V(107); W = 92
    for k in range(7):
        w, z0, y = W - 7 * max(0, k - 2), 3.6 * k, 3.6 * k; m.box(0, y - (3 if k == 0 else 0), z0 + (44 - z0) / 2, w, 3.6 + (3 if k == 0 else 0), 44 - z0, '#f4f1ea'); m.box(0, y + 3.45, z0 + 20, w + .8, .3, 44, WHITE_); n = round(w / 5.2)
        for i in range(n if not far else n // 2):
            k_ = n if not far else n // 2; a, b = -w / 2 + w * i / k_ + .45, -w / 2 + w * (i + 1) / k_ - .45; g = lit(m, .55); m.F(a, b, y + .3, y + 3.0, z0 - .06, GLOWW if g else '#4b5c66', g, 0 if g else .5)
            if not far: m.box(b + .45, y, z0 - .8, .16, 3.4, 1.7, WHITE_)
        m.box(0, y - .1, z0 - .9, w, .2, 1.9, WHITE_); m.quad((w / 2, y + .1, z0 - 1.84), (-w / 2, y + .1, z0 - 1.84), (-w / 2, y + 1.05, z0 - 1.84), (w / 2, y + 1.05, z0 - 1.84), '#c4d6da', 0, .35, both=True)
        if k < 6:
            for x in np.linspace(-w / 2 + 3, w / 2 - 3, 6 if far else 13): m.ball(x, y + 4.1, z0 + 2.5, 1.0 if far else .85, ['#5b7a3e', '#6b8a44', '#4f6d38'][m.R.integers(3)], 5)
        for s in (-1, 1): leafs(m, s, w, 40, y + .5, 2.2, 5 if not far else 2, True, .5, z0=z0 + 4)
    m.box(0, 25.2, 32, 30, 3, 14, '#f4f1ea'); m.F(-14, 14, 25.6, 27.6, 24.95, GLOWW, .7); m.box(0, 28.2, 32, 33, .3, 17, WHITE_); return m


def pits(col, second, seed, title):
    """one bay of the pit building: two open garages with an old racer on stands, mechanics, tools and tyres, each stable in its own colours; a glass box with guests above, a white roof that flies out"""
    def f(far):
        from . import art
        from .things import racer, person
        m = V(seed); W, D = 14, 9; m.box(0, -.4, D / 2 + .3, W, .5, D, '#8d9092'); m.box(0, 0, D - .2, W, 7.4, .4, WHITE_); [m.box(x, 0, D / 2, .35, 3.9, D, WHITE_) for x in (-W / 2 + .17, 0)]; m.F(-W / 2, W / 2, .1, 3.7, D - .45, col, .22); m.F(-W / 2, W / 2, 1.2, 1.7, D - .47, second, .25); m.F(-W / 2, W / 2, 2.9, 3.0, D - .47, second, .25)
        B_ = lambda x0, x1, y0, y1, c, o=.03, **k: m.quad((x0, y0, D + o), (x1, y0, D + o), (x1, y1, D + o), (x0, y1, D + o), c, **k)
        B_(-W / 2, W / 2, 3.75, 4.1, col); B_(-W / 2, W / 2, 0, .9, col); [B_(x - 1.35, x + 1.35, 4.5, 6.6, '#5d7a88', .05) for x in (-5.2, -1.75, 1.75, 5.2)]
        for x in (-3.5, 3.5):      # behind: a shutter with an old poster pasted on it
            B_(x - 2.4, x + 2.4, 0, 3.2, '#9aa4a9', .04)
            if not far: [B_(x - 2.4, x + 2.4, y, y + .06, '#7d878c', .06) for y in np.arange(.4, 3.1, .4)]; S_ = art.POSTERS[(seed + int(x > 0)) % 6](3); [m.add([(x - 1.5 + u, 1.2 + v, D + .09) for u, v in (t if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0 else [t[0], t[2], t[1]])], [(0, 0, 1)] * 3, rgb(c), [0, 1, 2]) for _, c, _, t in art.cells(art.flatten(3, art.H, S_), 3)]
        m.box(0, 3.8, D / 2, W, .5, D, WHITE_); m.box(0, 3.75, -.1, W, .9, .3, col); m.F(-W / 2 + .1, W / 2 - .1, 4.8, 6.9, .5, '#6b8793', .3, .7); [m.box(x, 4.6, .5, .1, 2.5, .1, WHITE_) for x in np.linspace(-W / 2 + .1, W / 2 - .1, 3 if far else 7)]; m.box(0, 7.1, D / 2 - 1.2, W, .3, D + 2.6, WHITE_); [m.box(0, 7.41, z, W, .05, 1.1, c) for z, c in ((-1.6, col), (D - .4, col))]; [m.box(x, 7.41, D / 2 - .8, 2.7, .10, 4.6, '#dfe6e8', gloss=.6) for x in (-5.1, -1.7, 1.7, 5.1)]; m.box(0, 6.98, -2.4, W, .12, .16, '#fff0d0', glow=.8); [m.box(x, 3.6, D / 2 - 1.5, 3.2, .08, .3, '#fff4dc', glow=.95) for x in (-3.5, 3.5)]
        L = 10.4; g, w = art.words(title, .56, 'poster', .06); board(m, [(art.box(0, 0, L, .86), col), (art.affinity.translate(g, (L - w) / 2, .15), WHITE_ if col != '#f0c83c' else '#24282c')], L, .86, L / 2, 3.77, -.27)
        if far: [m.box(x, .1, 3.4, 1.3, .9, 3.6, c) for x, c in ((-3.5, col), (3.5, second))]; return m
        for x, c in ((-3.5, col), (3.5, second)):
            m.turned(lambda: _join(m, racer(c, seed + 7)(False)), x, 3.6, 0, .34, 1.15); [m.box(x + e, .1, 3.6 + z, .5, .26, .3, '#3a4046') for e in (-.5, .5) for z in (-1.2, 1.2)]
            [m.lathe(x + 2.5, .1 + .28 * j, D - 1.6, [(.36, 0), (.4, .06), (.4, .22), (.36, .28)], 10, '#24272a') for j in range(4)]; [m.lathe(x - 2.5, .1 + .28 * j, 2.2, [(.36, 0), (.4, .06), (.4, .22), (.36, .28)], 10, '#24272a') for j in range(3)]
            m.box(x - 2.0, .1, D - 1.5, 1.7, 1.0, .7, second); [m.box(x - 2.0, .28 + .26 * j, D - 1.87, 1.5, .03, .03, '#dfe3e6') for j in range(3)]; m.box(x - 2.0, 1.1, D - 1.5, 1.8, .06, .8, '#c9ced1'); [m.box(x - 1.9 + .5 * j, 2.0, D - .55, .10, .6, .06, '#c9ced1') for j in range(4)]
            for px, pz in ((x + 1.35, 2.2), (x - 1.4, 4.6), (x + 1.2, 5.4)): person(m, px, .1, pz, m.R, col=col if px > x else WHITE_, trousers='#2c3446', arms=px > x + 1.3, k=1.05)
        for c, k in ((m.R.uniform(-5.6, -3.4), int(m.R.integers(2, 5))), (m.R.uniform(1.2, 4.6), int(m.R.integers(2, 4)))): [person(m, c + .58 * i + m.R.uniform(-.1, .1), 4.35, -.02 + .5 * (i % 2), m.R, arms=m.R.random() < .4, k=m.R.uniform(.94, 1.06)) for i in range(k)]      # (guests in twos to fours)
        m.box(0, 4.3, -.42, W, .06, .06, STEEL); m.box(0, 5.35, -.42, W, .07, .07, STEEL); [m.box(x, 4.3, -.42, .06, 1.05, .06, STEEL) for x in np.linspace(-W / 2 + .1, W / 2 - .1, 9)]; m.box(0, 4.18, -.1, W, .12, .95, WHITE_)
        return m
    return f
def _join(m, q): k = len(m.V); m.V += [np.array(v, float) for v in q.V]; m.N += list(q.N); m.C += list(q.C); m.K += list(q.K); m.I += [k + j for j in q.I]
for _n, _a in (('ms_pits', ('#c8202c', '#f3e6c8', 180, 'SCUDERIA ORSOLLO')), ('ms_pits2', ('#1f5a3c', '#e2b04a', 181, 'GARAGE MISTRELLO')), ('ms_pits3', ('#2f5a9a', '#f7f5f0', 182, 'ÉCURIE GARRIVANE')), ('ms_pits4', ('#f0c83c', '#24282c', 183, 'ATELIER TIQUELLE'))): thing(_n, 14, 9, 900, glow=[13, '#fff0d8', .8, 3.2])(pits(*_a))


@thing('ms_corner', 17, 13, 1600, glow=[17, '#ffb868', 1.0, 2.6])
def corner(far):
    """the bar at the harbour's last bends: coral walls, green shutters, a glazed ground floor under a long awning, people on a roof terrace beneath strings of lamps"""
    from . import art
    from .things import person
    m = V(190); W, D, H = 17, 13, 7.6; C = '#e08a6a'; m.box(0, -3, D / 2, W, H + 3, D, C); [m.box(s * (W / 2 - .2), 0, z, .7, H, .7, '#f3e6c8') for s in (-1, 1) for z in (.1, D - .1)]; m.box(0, 3.75, -.06, W + .1, .22, .3, '#f3e6c8'); cornice_(m, W, D, H, o=.4, h=.36, col='#f3e6c8')
    for x in np.linspace(-W / 2 + 2, W / 2 - 2, 5): m.F(x - 1.35, x + 1.35, .25, 3.0, -.05, GLOWW, .8); far or [m.box(x + q, .2, -.10, .09, 2.9, .09, '#2f5a48') for q in (-1.35, -.45, .45, 1.35)]; win(m, x, 4.3, 1.15, 2.2, far, .75 if m.R.random() < .8 else 0, shut='#2f6a56'); far or iron(m, x - .9, x + .9, 4.2, False, deep=.45, step=.2)
    awning(m, 0, 3.7, W - .6, far, '#1f5a48', '#f3e6c8', 2.4, .75)
    for s in (-1, 1):
        x = s * (W / 2 + .05); n = (s, 0, 0)
        for z in (2.6, 6.5, 10.4):
            for y, h, g in ((.6, 2.2, .75), (4.4, 2.1, .7 if z != 6.5 else 0)):
                a, b = (z - .6, z + .6)[::s]; m.quad((x, y, b), (x, y, a), (x, y + h, a), (x, y + h, b), GLOWW if g else '#46565f', g, 0 if g else .5)
                if not far: a, b = (z - .74, z + .74)[::s]; q = s * (W / 2 + .025); m.quad((q, y - .12, b), (q, y - .12, a), (q, y + h + .14, a), (q, y + h + .14, b), '#f3e6c8'); [m.box(s * (W / 2 + .08), y, z + e * .98, .06, h, .5, '#2f6a56') for e in (-1, 1)]
            if not far: m.quad((s * (W / 2 + .1), 3.6, z - 1.1), (s * (W / 2 + .1), 3.6, z + 1.1), (s * (W / 2 + 1.3), 2.9, z + 1.1), (s * (W / 2 + 1.3), 2.9, z - 1.1), '#1f5a48', both=True)
    L = 11; g, w = art.words('BAR DU DERNIER VIRAGE', .62, 'poster', .07); board(m, [(art.box(0, 0, L, .95), '#1f4a3c'), (art.box(0, 0, L, .07), '#e2a63c'), (art.box(0, .88, L, .95), '#e2a63c'), (art.affinity.translate(g, (L - w) / 2, .17), '#f3e6c8')], L, .95, L / 2, 6.75, -.24, glow=.35); m.box(0, 6.72, -.10, L + .2, 1.0, .2, '#e2a63c')
    rail(m, -W / 2, W / 2, H + .3, .1, far, col='#f3e6c8', step=.5); [m.box(s * (W / 2 - .1), H + .3, D / 2, .16, .95, D, '#f3e6c8') for s in (-1, 1)]; m.quad((W / 2, H + .34, 0), (-W / 2, H + .34, 0), (-W / 2, H + .34, D), (W / 2, H + .34, D), '#c9a884')
    P = [(-W / 2 + .4, .4), (W / 2 - .4, .4), (W / 2 - .4, D - .4), (-W / 2 + .4, D - .4)]; [m.box(x, H + .3, z, .09, 3.3, .09, '#3a4046') for x, z in P]
    for (x0, z0), (x1, z1) in ((P[0], P[1]), (P[1], P[2]), (P[3], P[0]), (P[0], P[2]), (P[1], P[3])): [m.ball(x0 + (x1 - x0) * i / 12, H + 3.55 - .8 * math.sin(i / 12 * math.pi), z0 + (z1 - z0) * i / 12, .09 if not far else .14, '#ffe0a0', 5, 1) for i in range(1, 12, 1 if not far else 2)]
    if not far:
        for i in range(12): person(m, m.R.uniform(-7, 7), H + .34, m.R.uniform(.9, 5.5), m.R, arms=i % 3 == 0)
        for x in (-5.5, 0, 5.5): m.lathe(x, H + .34, 3.6, [(.05, 0), (.04, 2.3)], 5, '#d8d8d8'); m.lathe(x, H + 2.4, 3.6, [(1.5, 0), (.05, .55)], 10, ['#f3e6c8', '#c8202c', '#f3e6c8'][int(x > -1) + int(x > 1)])
        for s in (-1, 1): m.lathe(s * (W / 2 - .9), 0, -.9, [(.30, 0), (.42, .6)], 9, '#b8623a'); mound(m, s * (W / 2 - .9), 1.15, -.9, .62, 26); flowers(m, s * (W / 2 - .9), 1.15, -.9, .62, 12, ['#e05a94', '#f7f5f0'], .10)
    m.flood(.16, 6); return m


@thing('ms_gantry', 0, 0, 1200, glow=[16, '#fff0d8', .8, 6])
def gantry(far):
    """the start line's bridge of lights over the road: white trusses, no name but the race's"""
    m = V(109); [m.box(s * 6.4, 0, 0, .7, 7.4, 1.4, WHITE_) for s in (-1, 1)]; m.box(0, 6.2, 0, 13.5, 1.7, 1.2, RED_); m.box(0, 7.9, 0, 13.9, .22, 1.5, WHITE_); m.box(0, 6.0, 0, 13.9, .22, 1.5, WHITE_)
    for s in (-1, 1): [m.quad((x + .32 * s, 6.55, s * .62), (x - .32 * s, 6.55, s * .62), (x - .32 * s, 7.6, s * .62), (x + .32 * s, 7.6, s * .62), WHITE_ if (i + j) % 2 else '#24272a') for i, x in enumerate(np.linspace(-6, 6, 19)) for j in (0,)]
    for i in range(5): x = -1.8 + .9 * i; m.box(x, 5.0, 0, .56, 1.0, .4, '#24272a'); [m.ball(x, 5.25 + .45 * j, s * .2, .17, '#ff3a2c', 8, .9) for j in (0, 1) for s in (-1, 1)]
    return m
