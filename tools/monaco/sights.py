"""Monaco's sights. The Casino after Garnier's front of 1879, freely and larger; everything else a type, not a portrait: no modern signature building, no sculpture, no names of hotels. [monaco, 27 Dec 2026]"""
from .forms import *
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
def hotel(far):
    """the grand hotel on the square: six floors of balconies, a round corner under a dome, statuesque but nobody's"""
    m = V(102); W, D, h0, h, fl = 46, 24, 6.2, 4.0, 5; H = h0 + h * fl; m.box(0, -5, D / 2, W, H + 5, D, CREAM); X = np.linspace(-W / 2 + 2.2, W / 2 - 2.2, 13); m.box(0, h0 - .4, -.2, W + .6, .5, .8, STONE)
    for x in X: window(m, x, .9, 3.6, 2.3, far, 'r', .75, frame=STONE, o=.22, sill=False); far or awning(m, x, 5.1, 2.8, far, '#f2ede0', None, 1.6, .5)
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


@thing('ms_palace', 110, 60, 7000)
def palace(far):
    """the palace on the Rock: a long pale front between medieval towers with swallow-tailed battlements, a clock, the red and white flag"""
    m = V(105); P_ = '#f0d9b8'
    def crown(x, z, y, w, d, col):
        m.box(x, y, z, w + 1.2, 1.0, d + 1.2, tint(col, .95))
        for i in range(max(3, round(w / 2.4))): a = x - w / 2 + (i + .5) * w / max(3, round(w / 2.4)); [m.box(a, y + 1.0, z + s * (d / 2 + .3), 1.2, 1.7, .6, col) for s in (-1, 1)]
        for i in range(max(2, round(d / 2.6))): a = z - d / 2 + (i + .5) * d / max(2, round(d / 2.6)); [m.box(x + s * (w / 2 + .3), y + 1.0, a, .6, 1.7, 1.2, col) for s in (-1, 1)]
    m.box(-4, -14, 18, 74, 14 + 15, 26, P_); m.box(-4, 15, 18, 75, .7, 27, STONE); crown(-4, 18, 15.4, 74, 26, P_); m.box(-4, -10, 44, 90, 22, 30, tint(P_, .97)); crown(-4, 44, 12, 90, 30, tint(P_, .97))
    for x, z, w, h, c in ((-46, 16, 11, 25, '#d9c4a0'), (38, 14, 12, 29, '#d9c4a0'), (50, 26, 10, 22, '#cdb893'), (8, 34, 9, 27, '#e6d2ae'), (-30, 40, 9, 22, '#d9c4a0')):
        m.box(x, -14, z, w, h + 14, w, c); crown(x, z, h, w, w, c); [m.F(x - .7 + e, x + .7 + e, h - 6, h - 3.4, z - w / 2 - .05, GLOWW, .6) for e in (-2, 2)]
    m.poly([(8 + 1.7 * math.cos(a), 23 + 1.7 * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], 29.4, '#fff6e0', .7)
    for x in np.linspace(-37, 29, 16):
        for y, h in ((1.4, 2.8), (6.4, 3.4), (11.4, 2.0)): g = lit(m, .7); m.F(x - .8, x + .8, y, y + h, 4.93, GLOWW if g else '#5a676c', g); far or m.box(x, y + h + .1, 4.8, 2.1, .25, .4, STONE)
    window(m, -4, 0, 4.4, 4.0, far, 'r', .5, z=4.9, frame=STONE, o=.6, sill=False); [m.box(-4 + s * 3.4, 0, 4.4, 1, 8, 1, STONE) for s in (-1, 1)]; m.box(-4, 8, 4.2, 9, .6, 1.8, STONE)
    m.lathe(38, 31, 14, [(.12, 0), (.07, 12)], 5, '#e0e0e0'); m.quad((38, 40, 14), (44.5, 39.5, 14.6), (44.5, 41.6, 14.6), (38, 42.4, 14), RED_, both=True); m.quad((38, 37.8, 14), (44.5, 37.4, 14.6), (44.5, 39.5, 14.6), (38, 40, 14), WHITE_, both=True)
    m.flood(.16, 16); return m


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


@thing('ms_pits', 14, 9, 900)
def pits(far):
    """one bay of the pit building: open garage below, a glass box above, a white roof that flies out"""
    m = V(108); W, D = 14, 9; m.box(0, -.4, D / 2 + .3, W, .5, D, '#8d9092'); m.box(0, 0, D - .2, W, 7.4, .4, WHITE_); [m.box(x, 0, D / 2, .35, 3.9, D, WHITE_) for x in (-W / 2 + .17, 0)]; m.F(-W / 2, W / 2, .1, 3.7, D - .45, '#d8dde0', .35)
    B_ = lambda x0, x1, y0, y1, c, o=.03, **k: m.quad((x0, y0, D + o), (x1, y0, D + o), (x1, y1, D + o), (x0, y1, D + o), c, **k)
    [B_(x - 1.35, x + 1.35, 4.5, 6.6, '#5d7a88') for x in (-5.2, -1.75, 1.75, 5.2)]; B_(-W / 2, W / 2, 3.75, 4.1, RED_); B_(-5.9, -2.6, 0, 3.1, '#8b959a'); B_(2.2, 3.5, 0, 2.5, '#5a6468'); far or [B_(-5.9, -2.6, y, y + .07, '#737d82', .05) for y in (.8, 1.55, 2.3)]
    m.box(0, 3.8, D / 2, W, .5, D, WHITE_); m.box(0, 3.75, -.1, W, .62, .3, RED_); m.F(-W / 2 + .1, W / 2 - .1, 4.5, 6.9, .5, '#6b8793', .3, .7); [m.box(x, 4.3, .5, .1, 2.8, .1, WHITE_) for x in np.linspace(-W / 2 + .1, W / 2 - .1, 3 if far else 7)]; m.box(0, 7.1, D / 2 - 1.2, W, .3, D + 2.6, WHITE_); m.box(0, 3.55, D / 2, W * .92, .08, .3, '#fff4dc', glow=.9)
    if not far:
        for x in (-3.5, 3.5): m.box(x - 2.4, 0, D - 1.4, 1.5, 1.1, .8, RED_); m.box(x + 2, 0, D - 1.4, 1.2, 1.7, .7, '#3a4046'); [m.lathe(x + .4, .28 * j, D - 1.6, [(.36, 0), (.4, .06), (.4, .22), (.36, .28)], 10, '#24272a') for j in range(4)]
        m.box(0, 4.3, -.15, W, .06, .06, STEEL); m.box(0, 5.1, .1, W, .06, .06, STEEL)
    return m


@thing('ms_gantry', 0, 0, 1200, glow=[16, '#fff0d8', .8, 6])
def gantry(far):
    """the start line's bridge of lights over the road: white trusses, no name but the race's"""
    m = V(109); [m.box(s * 6.4, 0, 0, .7, 7.4, 1.4, WHITE_) for s in (-1, 1)]; m.box(0, 6.2, 0, 13.5, 1.7, 1.2, RED_); m.box(0, 7.9, 0, 13.9, .22, 1.5, WHITE_); m.box(0, 6.0, 0, 13.9, .22, 1.5, WHITE_)
    for s in (-1, 1): [m.quad((x + .32 * s, 6.55, s * .62), (x - .32 * s, 6.55, s * .62), (x - .32 * s, 7.6, s * .62), (x + .32 * s, 7.6, s * .62), WHITE_ if (i + j) % 2 else '#24272a') for i, x in enumerate(np.linspace(-6, 6, 19)) for j in (0,)]
    for i in range(5): x = -1.8 + .9 * i; m.box(x, 5.0, 0, .56, 1.0, .4, '#24272a'); [m.ball(x, 5.25 + .45 * j, s * .2, .17, '#ff3a2c', 8, .9) for j in (0, 1) for s in (-1, 1)]
    return m
