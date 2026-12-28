"""The famous things, a little larger than life: St Mark's basilica and bell tower, the Doge's palace, the Bridge of Sighs, the clock tower, the arcades of the square, the two columns, the Salute, San Giorgio, the Arsenal's gate, the Rialto; Burano's leaning tower. Drawn freely, fronts along −z."""
from .forms import *
from .houses import thing, WHITE, lamps, window_side, THINGS
PINK, PINK2, MOSAIC, BLUE = '#e6c0a8', '#f1e2d2', '#d8a540', '#2f5fa8'


def spire(m, x, y, z, r, h, col, n=4, far=False):
    m.lathe(x, y, z, [(r, 0), (.02, h)], n, col, 0, .15) if n > 4 else pyramid(m, x, y, z, r, h, col)
def pyramid(m, x, y, z, r, h, col):
    q = [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; n = np.cross(np.array((b[0] - a[0], 0, b[1] - a[1])), np.array((x - a[0], h, z - a[1]))); n = -n / np.linalg.norm(n); n = n if n[1] > 0 else -n; m.add([(a[0], y, a[1]), (b[0], y, b[1]), (x, y + h, z)], [n] * 3, rgb(col), [0, 2, 1], 0, .15)
def angel(m, x, y, z, k=1, col=GOLD): m.lathe(x, y, z, [(.55 * k, 0), (.42 * k, 1.2 * k), (.5 * k, 2.2 * k), (.2 * k, 2.6 * k)], 8, col, .12, .4); m.ball(x, y + 3.0 * k, z, .36 * k, col, 8, .12); [m.quad((x, y + 2.3 * k, z), (x + s * 1.5 * k, y + 1.3 * k, z + .3 * k), (x + s * 1.9 * k, y + 3.6 * k, z + .3 * k), (x + s * .3 * k, y + 2.7 * k, z), col, .12, both=True) for s in (-1, 1)]
def sq(m, x, z, r, y, h, col, glow=0): m.box(x, y, z, 2 * r, h, 2 * r, col, glow=glow)
def sides(m, fn, r):      # the same thing on four sides of a square tower: fn draws one looking along −z at z 0
    for k in range(4): a = math.radians(90 * k); m.turned(fn, -math.sin(a) * r, -math.cos(a) * r, 90 * k)


def belltower(H, r, brick=BRICK, spirecol='#4f8a72', top='pyr', gold=True, ribs=6, loggetta=False, lean=0):
    """a square brick shaft, a white belfry, a pointed roof"""
    def f(far):
        m = V(H); sh = H * .56; sq(m, 0, 0, r * 1.08, -1, 3.2, ISTRIA2)
        def face():
            m.grad((r, 2, 0), (-r, 2, 0), (-r, sh, 0), (r, sh, 0), tint(brick, .86), brick)
            for i in range(ribs + 1 if not far else 3): x = -r + 2 * r * i / (ribs if not far else 2); m.box(x, 2, -.02, r * .17, sh - 2.6, .3, tint(brick, 1.12))
            if not far: [m.box(x, y, -.05, .42, 1.6, .12, '#2a2422') for y in np.arange(sh * .16, sh * .95, sh * .13) for x in (-r / 2 + r * .17,)]
        sides(m, face, r); m.box(0, sh - 1.0, 0, 2 * r + .7, 1.0, 2 * r + .7, ISTRIA2); m.box(0, sh, 0, 2 * r + 1.3, .8, 2 * r + 1.3, ISTRIA)
        b = H * .11
        def bell():
            m.F(-r, r, sh + .8, sh + .8 + b, 0, ISTRIA); n = 4; p = 2 * r / n
            for i in range(n): x = -r + (i + .5) * p; P = outline('r', x, sh + 1.7, sh + .8 + b * .62, p * .6, 3 if far else 8); m.poly(P, -.03, '#39424a', .04); not far and (m.band(P, outline('r', x, sh + 1.7, sh + .8 + b * .62, p * .6, 8, .2), -.14, MARBLE), m.box(x, sh + 1.6, -.1, p * .62, 1.1, .12, ISTRIA2))
        sides(m, bell, r); y = sh + .8 + b; m.box(0, y, 0, 2 * r + 1.6, 1.0, 2 * r + 1.6, ISTRIA); y += 1.0
        if not far: sides(m, lambda: rail(m, -r - .5, r + .5, y, 0, far, 1.1, step=.5, d=.2), r + .5)
        a = H * .085; m.box(0, y, 0, 2 * r - .6, a, 2 * r - .6, tint(brick, 1.05)); sides(m, lambda: (m.poly([(-1.6, y + a * .2), (-1.6, y + a * .7), (1.6, y + a * .7), (1.6, y + a * .2)][::-1], -.05, ISTRIA2),), r - .3); y += a; m.box(0, y, 0, 2 * r + .2, .6, 2 * r + .2, ISTRIA); y += .6
        h = H - y - 3.5
        if top == 'pyr': pyramid(m, 0, y, 0, r - .1, h, spirecol)
        elif top == 'onion': m.lathe(0, y, 0, [(r * .8, 0), (r * .8, r * .7), (r * .95, r * .8)], 8 if far else 16, ISTRIA); dome(m, 0, y + r * .8, 0, r * .8, far, r * 1.2, spirecol, 8, lantern=False, onion=True, cross_=False)
        else: m.lathe(0, y, 0, [(r * .72, 0), (r * .72, r * .8), (r * .82, r * .9), (r * .02, h)], 8 if far else 14, spirecol)
        if gold and top == 'pyr': angel(m, 0, y + h - .3, 0, 1.15)
        else: m.box(0, H - 3.6, 0, .18, 3.4, .18, GOLD, glow=.1); m.box(0, H - 1.6, 0, 1.4, .18, .18, GOLD, glow=.1)
        if loggetta:      # the marble porch at its foot
            def lo():
                m.box(0, 0, -2.2, 15, .9, 4.4, ISTRIA2); m.box(0, .9, -1.7, 14, 7.6, 3.4, '#d8b0a0')
                for i in range(3): x = (i - 1) * 4.4; m.poly(outline('r', x, .9, 5.0, 2.9, 4 if far else 10), -3.45, '#4a3c34', .10); not far and m.band(outline('r', x, .9, 5.0, 2.9, 10), outline('r', x, .9, 5.0, 2.9, 10, .35), -3.5, MARBLE)
                if not far: [m.lathe(x, .9, -3.7, [(.3, 0), (.24, .3), (.21, 5.6), (.34, 6.1)], 8, MARBLE) for x in (-6.7, -2.6, -1.8, 1.8, 2.6, 6.7)]
                m.box(0, 8.5, -1.9, 15, 1.0, 4.2, MARBLE); m.box(0, 9.5, -1.7, 14.2, 1.7, 3.4, '#e4c8b4'); m.box(0, 11.2, -1.8, 14.8, .4, 3.8, ISTRIA)
            m.turned(lo, r, 0, -90)
        if lean:      # the whole thing out of true
            t = math.radians(lean); c, n = math.cos(t), math.sin(t); m.V = [np.array((v[0] * c + v[1] * n, -v[0] * n + v[1] * c, v[2])) for v in m.V]; m.N = [np.array((v[0] * c + v[1] * n, -v[0] * n + v[1] * c, v[2])) for v in m.N]
        return m
    return f
thing('sm_campanile', 13, 13, 7000)(belltower(112, 6.6, loggetta=True))
thing('gi_campanile', 9, 9, 5000)(belltower(72, 4.4, spirecol='#c9c2b4', top='cone'))
thing('ve_tower1', 7, 7, 4500)(belltower(46, 3.1, spirecol='#b8b2a6', top='cone'))
thing('ve_tower2', 7, 7, 4500)(belltower(38, 2.9, brick='#b87a58', spirecol='#8f9a98', top='onion'))
thing('bu_tower', 8, 8, 5000)(belltower(56, 3.7, brick='#b3634a', spirecol='#a9b0ae', top='cone', lean=7.5))


@thing('sm_basilica', 62, 58, 5000)
def basilica(far):
    m = V(100); W = 62; m.box(0, -1, 30, W, 15.5, 58, '#e4d6c0'); m.box(0, 14.2, 2, W + .8, .9, 5, ISTRIA)
    P = [(-24.5, 8.4), (-12.6, 8.6), (0, 11.4), (12.6, 8.6), (24.5, 8.4)]; n = 5 if far else 16
    for i, (x, w) in enumerate(P):      # five deep portals, mosaics over the doors
        s = 6.6 if i == 2 else 6.0; m.poly(outline('r', x, 0, s, w, n), -.05, '#3a2c26', .05); H = head('r', w * .96, n); m.poly([(x + a, s + b) for a, b in H], -.12, MOSAIC, .32, .3)
        for k, c in enumerate((ISTRIA, '#c98a72', MARBLE) if not far else (MARBLE,)): m.band(outline('r', x, 0, s, w + .5 * k, n), outline('r', x, 0, s, w + .5 * k, n, .28), -.35 - .3 * k, c)
        if not far:
            for a, b, c in ((-.5, .32, '#b8442e'), (-.18, .5, '#2f5a9a'), (.18, .5, '#f0e6d0'), (.5, .32, '#3a7a5a')): m.lathe(x + a * w * .5, s + .5, -.2, [(.42, 0), (.3, 1.3 + b), (.1, 1.6 + b)], 6, c, .2); m.ball(x + a * w * .5, s + 2.4 + b, -.22, .34, '#f0d8a8', 6, .3)
            for e in (-1, 1):
                for k in range(3): m.lathe(x + e * (w / 2 + .35 + .1 * k), 0, -.5 - .5 * k, [(.34, 0), (.24, .3), (.22, s - .5), (.4, s)], 8, ['#7a4a40', MARBLE, '#4f6a5a'][k])
            m.box(x, 0, -.1, w * .4, s * .72, .1, '#5a3c22', glow=.03)
    m.box(0, 11.4 + 1.6, -.9, W + 1, 1.0, 3.4, ISTRIA); rail(m, -W / 2, W / 2, 14.0, -1.6, far, 1.1, step=.6)
    for i, (x, w) in enumerate(P):      # the upper lunettes under their crested gables
        w = w * 1.02; y = 14.2; s = 3.4 if i != 2 else 4.4; c = [MOSAIC, '#c99a3c', '#5f86a8', '#c99a3c', MOSAIC][i]; m.poly(outline('r', x, y, y + s, w, n), 2.0, c, .3, .3); m.band(outline('r', x, y, y + s, w, n), outline('r', x, y, y + s, w, n, .5), 1.7, MARBLE)
        G = [(a * 1.15, b) for a, b in head('g', w + 1.6, n)]; k = 1.35; O = [(x + a * .5 / .5, y + s + b * k) for a, b in G]; I = outline('r', x, y, y + s, w, len(G) - 1, .5)[1:-1]; m.band(I[:len(O)], O, 1.8, ISTRIA, 1.8); m.band(O, [(x + (a - x) * 1.05, y + s + (b - y - s) * 1.08) for a, b in O], 1.5, MARBLE)
        if not far:
            for (a, b) in O[1:-1:2]: m.lathe(a, b, 1.7, [(.12, 0), (.42, .5), (.1, 1.0)], 5, MARBLE)
        angel(m, x, y + s + (w + 1.6) * .71 * k, 1.8, .85, MARBLE)
    for x in (-31, -18.6, -6.8, 6.8, 18.6, 31):      # the pinnacled niches between
        m.box(x, 14.2, 1.6, 2.2, 6, 2.2, ISTRIA); m.lathe(x, 20.2, 1.6, [(1.3, 0), (1.0, .4), (.05, 5.2)], 4 if far else 8, ISTRIA2)
    if not far:
        for i, x in enumerate((-2.6, -.9, .9, 2.6)):      # four bronze horses
            z = -.6; m.box(x, 14.3, z, .8, .5, 2.0, ISTRIA); m.lathe(x, 16.3, z + .9, [(.42, 0), (.5, .7), (.42, 1.8)], 7, '#b98a3c', .06, .5, axis=(0, 0, -1)); m.rod((x, 16.6, z - .8), (x, 17.9, z - 1.3), .26, .18, 6, '#b98a3c'); m.rod((x, 17.9, z - 1.2), (x, 17.5, z - 1.9), .17, .11, 5, '#b98a3c'); [m.rod((x + a, 14.8, z + b), (x + a, 16.2, z + b), .08, .11, 4, '#b98a3c') for a in (-.2, .2) for b in (-.7, .7)]
    for x, z, r in ((0, 13, 7.2), (0, 31, 8.6), (-19, 31, 6.6), (19, 31, 6.6), (0, 49, 6.6)):      # five domes on their drums
        m.lathe(x, 14.5, z, [(r * .98, 0), (r * .98, 5.6), (r * 1.05, 5.8), (r * 1.05, 6.4)], 12 if far else 32, '#d8cdb8')
        if not far: [m.quad((x + math.sin(a - .06) * r * 1.0, 16, z - math.cos(a - .06) * r * 1.0), (x + math.sin(a + .06) * r, 16, z - math.cos(a + .06) * r), (x + math.sin(a + .06) * r, 19, z - math.cos(a + .06) * r), (x + math.sin(a - .06) * r, 19, z - math.cos(a - .06) * r), '#3c4650', 0, .4, both=True) for a in np.arange(0, 6.28, 6.283 / 16)]
        dome(m, x, 20.9, z, r, far, r * 1.22, LEAD, 16, lantern=True, onion=False); y = 20.9 + r * 1.22; m.lathe(x, y + .4, z, [(r * .22, 0), (r * .34, r * .16), (r * .30, r * .36), (.05, r * .62)], 8 if far else 14, LEAD, 0, .3)
    return m


@thing('sm_ducale', 74, 40, 4500)
def ducale(far):
    """two storeys of white tracery under a great wall of rose and white; it looks along −z and along +x, the same on both"""
    m = V(101); W, D, H = 74, 64, 25.5; m.box(0, 11.6, D / 2, W, H - 11.6, D, PINK); m.box(0, -1, D / 2 + 1.7, W - 3.4, 13, D - 3.4, '#8a7460')
    def front(W):
        n = round(W / 4.1); p = W / n; w = W / 2
        for i in range(n):
            x = -w + (i + .5) * p; P = outline('g' if far else 'g', x, 0, 3.4, p * .80, 4 if far else 10); lit = .85 if i % 2 else .6; m.poly(P, .7 if not far else -.02, '#d89a50', lit); T = [(x - p / 2, 0)] + [(x - p / 2 + p * k / (len(P) - 3), 6.0) for k in range(len(P) - 2)] + [(x + p / 2, 0)]; m.band(P, T, -.12, ISTRIA, -.12)
            if far: continue
            m.F(x - p * .34, x + p * .34, 0, 2.1, .66, '#7a4a2a', .12); m.box(x, 0, .55, .34, 3.2, .1, '#a8743c', glow=.25); m.ball(x, 3.55, .2, .2, '#ffe6b0', 6, .95)      # what stands in the shade behind, a lamp in every arch
            for a, b in zip(P, P[1:]): m.quad((*a, .7), (*a, -.12), (*b, -.12), (*b, .7), tint(ISTRIA, .8), both=True)
            m.lathe(x - p / 2, 0, -.1, [(.55, 0), (.50, .15), (.44, .2), (.42, 2.5), (.72, 3.2), (.74, 3.5)], 10, MARBLE)
        m.box(0, 6.0, -.1, W, .5, .9, ISTRIA); 
        for i in range(2 * n):
            q = p / 2; x = -w + (i + .5) * q; P = outline('g', x, 7.4, 9.0, q * .74, 3 if far else 8); m.poly(P, .5 if not far else -.02, '#c98c4a', .6); T = [(x - q / 2, 7.4)] + [(x - q / 2 + q * k / (len(P) - 3), 11.9) for k in range(len(P) - 2)] + [(x + q / 2, 7.4)]; m.band(P, T, -.1, ISTRIA, -.1)
            if far: continue
            m.lathe(x - q / 2, 7.3, -.12, [(.24, 0), (.16, .15), (.15, 1.6), (.28, 1.95)], 7, MARBLE); r = .5; cx, cy = x - q / 2, 10.95; m.poly([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], -.14, '#a87c50', .2); m.band([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(6.283, 0, 13)], [(cx + r * 1.3 * math.cos(t), cy + r * 1.3 * math.sin(t)) for t in np.linspace(6.283, 0, 13)], -.17, MARBLE)
        if far: m.F(-w, w, 6.5, 7.4, -.14, ISTRIA2)
        else: rail(m, -w, w, 6.5, -.3, far, 1.0, step=.42)
        m.box(0, 11.9, -.15, W + .3, .55, .6, ISTRIA)
        if not far:      # the rose and white lozenges
            s = 1.5
            for j in range(9):
                for i in range(int(W / s / 2)): x, y = -w + s + i * 2 * s + (j % 2) * s, 12.9 + j * 1.35; y < H - .8 and x < w - .6 and not any(abs(x - (-w + W * (q_ + .5) / 7)) < (3.6 if q_ == 3 else 2.4) and y < (26 if q_ == 3 else 21.6) for q_ in range(7)) and m.poly([(x - .72, y), (x, y - .62), (x + .72, y), (x, y + .62)][::-1], -.02, PINK2)
        k = 7; 
        for i in range(k):
            x = -w + W * (i + .5) / k
            if i == k // 2: window(m, x, 14.6, 19.4, 3.4, far, 'g', .5, frame=MARBLE, o=.4); balcony(m, x - 2.6, x + 2.6, 14.4, far, 1.4); m.box(x, 21.8, -.2, 5.4, 3.4, .5, MARBLE); m.lathe(x, 25.2, -.2, [(2.2, 0), (1.4, 1.2), (.05, 4.4)], 4 if far else 8, MARBLE); angel(m, x, 29, -.2, .8, MARBLE)
            else: window(m, x, 15.0, 18.6, 2.6, far, 'g', .42 * (i % 2 + .5), frame=MARBLE, o=.3)
        m.box(0, H, -.05, W + .5, .6, .8, ISTRIA)
        c = round(W / (2.4 if far else 1.6))
        for i in range(c): x = -w + W * (i + .5) / c; m.lathe(x, H + .6, .1, [(.45, 0), (.5, .7), (.2, 1.2), (.32, 1.6), (.02, 2.6)] if not far else [(.6, 0), (.02, 2.4)], 4 if far else 6, MARBLE)
    front(W); m.turned(lambda: front(D), W / 2, D / 2, -90); m.turned(lambda: front(D), -W / 2, D / 2, 90)
    for x, z in ((W / 2, 0), (-W / 2, 0), (W / 2, D)): m.lathe(x, 0, z, [(.8, 0), (.8, H + 2), (.2, H + 6)], 8, MARBLE)
    m.paint(lambda: None); roof(m, W - 4, D - 4, H + .4, True, 5); return m


@thing('sm_sospiri', 14, 5, 2500)
def sospiri(far):
    """the covered white bridge high over its canal: its span along x"""
    m = V(102); w, y0 = 13, 6.4; n = 5 if far else 14
    for s in (-1, 1):
        def side():
            A = [(-w / 2 * math.cos(t), y0 + 2.6 * math.sin(t)) for t in np.linspace(0, math.pi, n)]; T = [(x, y0 + 7.0) for x, _ in A]; m.band(A, T, 0, MARBLE, 0); m.band(A, [(x * 1.0, y + .5) for x, y in A], -.3, ISTRIA2, -.3)
            for x in (-3.0, 3.0): m.box(x, y0 + 4.0, -.08, 2.3, 2.1, .1, '#ffbf72', glow=.62); not far and [m.box(x + e, y0 + 4.0, -.18, .09, 2.1, .1, ISTRIA) for e in np.linspace(-1.1, 1.1, 8)] and [m.box(x, y0 + 4.0 + e, -.18, 2.3, .09, .1, ISTRIA) for e in (0, .7, 1.4, 2.05)]
            for x in (-6.2, -4.6, -1.4, 1.4, 4.6, 6.2): m.box(x, y0 + 2.7, -.2, .5, 4.2, .4, ISTRIA)
            m.box(0, y0 + 6.7, -.25, w + .4, .6, .7, ISTRIA); H = [(a, y0 + 7.2 + b * .36) for a, b in head('r', w, n)]; m.poly(H, -.1, MARBLE); m.band(H, [(a * 1.03, b + .35) for a, b in H], -.3, ISTRIA); not far and (m.lathe(0, y0 + 8.3, -.15, [(1.0, 0), (.9, .2)], 12, ISTRIA, axis=(0, 0, -1)), [m.lathe(x, y0 + 7.6 + .7 * (1 - abs(x) / 6), -.3, [(.35, 0), (.5, .4), (.2, .8)], 6, MARBLE) for x in (-6, -3, 3, 6)])
        m.turned(side, 0, s * 2.1, 0 if s < 0 else 180)
    A = [(-w / 2 * math.cos(t), y0 + 2.6 * math.sin(t)) for t in np.linspace(0, math.pi, n)]
    for (a, b), (c, d) in zip(A, A[1:]): m.quad((a, b, -2.1), (c, d, -2.1), (c, d, 2.1), (a, b, 2.1), ISTRIA2, both=True); e, g = y0 + 7.2 + math.sqrt(max(0, 1 - (a / w * 2) ** 2)) * w * .18, y0 + 7.2 + math.sqrt(max(0, 1 - (c / w * 2) ** 2)) * w * .18; m.quad((a, e, 2.2), (c, g, 2.2), (c, g, -2.2), (a, e, -2.2), LEAD, both=True)
    return m


@thing('sm_clock', 26, 9, 3500)
def clocktower(far):
    m = V(103); W, H = 9.6, 27
    for x, h in ((-8.6, 17.5), (8.6, 17.5)): m.box(x, 0, 4.5, 7.8, h, 9, '#e0d5c0'); [m.box(x, y, -.1, 7.8, .4, .5, ISTRIA) for y in (6, 11.4)]; [window(m, x + e, y, y + 2.6, 1.3, far, 'r', .3, frame=MARBLE) for e in (-2, 2) for y in (2, 7.4, 12.6)]; rail(m, x - 3.9, x + 3.9, h, .2, far, 1.1)
    s = 6.2; n = 5 if far else 14; A = outline('r', 0, 0, s, 5.0, n); T = [(-W / 2, 0)] + [(-W / 2 + W * k / (len(A) - 3), 10.4) for k in range(len(A) - 2)] + [(W / 2, 0)]; m.band(A, T, 0, MARBLE, 0); m.poly(A, 6.0, '#c9a06a', .35); [m.quad((*a, 6), (*a, 0), (*b, 0), (*b, 6), ISTRIA2, both=True) for a, b in zip(A, A[1:])]; m.box(0, 10.4, 4.5, W, H - 10.4, 9, ISTRIA); [m.box(q * W / 2, 0, 4.5, .4, 10.4, 9, ISTRIA) for q in (-1, 1)]
    cy = 14.2; k = 14 if far else 40; ring = lambda r, z, c, g=.1: m.poly([(r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0, 6.2832, k + 1)[:-1]][::1], z, c, g)
    m.F(-W / 2, W / 2, 10.6, 18, -.05, BLUE, .06); ring(3.7, -.12, GOLD, .22); ring(3.45, -.17, ISTRIA); ring(2.9, -.22, GOLD, .22); ring(2.72, -.27, BLUE, .18)
    if not far:
        for i in range(24): a = i / 24 * 6.2832; m.box(3.17 * math.cos(a), cy + 3.17 * math.sin(a) - .16, -.25, .1, .32, .06, '#3a3026')
        for i in range(26): a, r = m.R.uniform(0, 6.28), 2.4 * m.R.random() ** .5; m.poly([(r * math.cos(a) + .1 * math.cos(t), cy + r * math.sin(a) + .1 * math.sin(t)) for t in np.linspace(0, 6.283, 6)[:-1]], -.3, '#f4d88a', .5)
    m.box(1.1, cy - .1, -.34, 2.4, .2, .08, GOLD, glow=.4); m.poly([(.75 * math.cos(t), cy + .75 * math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], -.36, '#f0c050', .4)
    m.box(0, 18, -.1, W + .5, .5, 1, MARBLE); window(m, 0, 18.8, 20.6, 1.6, far, 'r', .3, frame=GOLD); [m.F(e - .55, e + .55, 18.9, 20.7, -.05, '#1f3f7a', .1) for e in (-3, 3)]; m.F(-W / 2, W / 2, 21.6, H, -.05, BLUE, .1); not far and [m.poly([(x + .13 * math.cos(t), y + .13 * math.sin(t)) for t in np.linspace(0, 6.283, 6)[:-1]], -.09, '#f4d88a', .5) for x in np.arange(-4.2, 4.4, .95) for y in np.arange(22.1, H - .2, .95)]
    lion(m, 0, 22.4, -.5, 1.25); m.box(0, H, 4.5, W + .8, .8, 9.8, MARBLE); rail(m, -W / 2, W / 2, H + .8, -.1, far, 1.1); m.lathe(0, H + 1.0, 3, [(1.6, 0), (1.5, .3), (1.25, 1.6), (.7, 2.3), (.05, 2.5)], 10, '#6a5a34', 0, .5); [m.lathe(q * 2.6, H + .9, 3, [(.6, 0), (.7, 1.4), (.6, 2.4), (.25, 2.6)], 7, '#4a4436') or m.ball(q * 2.6, H + 3.8, 3, .36, '#4a4436', 6) or m.rod((q * 2.6, H + 3.0, 3), (q * 1.6, H + 3.4, 2.2), .08, .08, 4, '#4a4436') for q in (-1, 1)]
    return m
def lion(m, x, y, z, k=1, col=GOLD):      # a winged lion, walking to the left
    m.lathe(x - 1.1 * k, y + 1.15 * k, z, [(.36 * k, 0), (.46 * k, .5 * k), (.38 * k, 1.5 * k), (.44 * k, 2.0 * k), (.1 * k, 2.2 * k)], 8, col, .14, .4, axis=(1, 0, 0)); m.ball(x - 1.5 * k, y + 1.7 * k, z, .56 * k, col, 8, .14); m.ball(x - 1.95 * k, y + 1.6 * k, z, .27 * k, col, 6, .14)
    for a, b in ((-.9, -.18), (-.6, .18), (.8, -.18), (1.05, .18)): m.rod((x + a * k, y, z + b * k), (x + a * k, y + 1.0 * k, z + b * k), .12 * k, .18 * k, 5, col)
    for i in range(5): a = .5 + i * .16; m.quad((x - .5 * k, y + 1.4 * k, z - .32 * k), (x - .1 * k + .25 * i * k, y + 1.4 * k, z - .34 * k), (x + (.6 + .42 * i) * k, y + (3.0 - .24 * i) * k, z - .5 * k), (x + (.2 + .40 * i) * k, y + (3.15 - .22 * i) * k, z - .5 * k), tint(col, .9 + .06 * i), .14, both=True)
    m.rod((x + 1.1 * k, y + 1.2 * k, z), (x + 1.9 * k, y + 1.9 * k, z), .07 * k, .05 * k, 4, col)


@thing('sm_arcade', 28, 12, 2200)
def arcade(far):
    """seven bays of the square's long arcades: shops below, two floors of windows, a white crest"""
    m = V(104); W, n, H = 28.0, 7, 17.6; p = W / n; m.box(0, -1, 7.5, W, H + 1, 9, '#ddd2be'); [window_side(m, s, W, z, y, far) for s in (-1, 1) for z in (5.4, 8.6) for y in (1.6, 7.4, 12.4)]; m.F(-W / 2, W / 2, 6.1, H, 0, '#ddd2be')
    for i in range(n):
        x = -W / 2 + (i + .5) * p; k = 5 if far else 10; A = outline('r', x, 0, 3.6, p * .74, k); T = [(x - p / 2, 0)] + [(x - p / 2 + p * j / (len(A) - 3), 6.1) for j in range(len(A) - 2)] + [(x + p / 2, 0)]; m.band(A, T, 0, ISTRIA, 0); m.poly(A, 2.9, ['#ffbe6a', '#f0a858', '#ffca80'][i % 3], .95); [m.quad((*a, 2.9), (*a, 0), (*b, 0), (*b, 2.9), '#d8b880', .34, both=True) for a, b in zip(A, A[1:])]; m.box(x, 0, 2.7, p * .5, 1.0, .3, ['#5a2f26', '#33483e', '#2f3f52'][i % 3], glow=.1); far or [m.box(x + e, 1.0, 2.7, .3, .5 + .5 * m.R.random(), .2, ['#8a3a2a', '#d9b060', '#efe4cc', '#4f6a6a'][(i + k) % 4], glow=.3) for k, e in enumerate((-.7, -.25, .25, .7))]; far or [m.box(x + e, 0, 2.8, .1, 4.8, .1, '#6a4a30') for e in (-1.05, 0, 1.05)]
        for y, h in ((7.2, 2.5), (12.2, 2.4)): window(m, x, y, y + h, p * .46, far, 'r', lamps(m, .3), frame=MARBLE, o=.22)
        if not far:
            m.lathe(x - p / 2, 0, -.16, [(.42, 0), (.36, .3), (.34, 5.4), (.5, 5.9)], 8, MARBLE); [m.lathe(x - p / 2, y, -.12, [(.26, 0), (.2, .2), (.19, 3.6), (.32, 4.0)], 7, MARBLE) for y in (6.7, 11.7)]; m.lathe(x, 5.4, 1.3, [(.05, 0), (.24, .1), (.28, .55), (.08, .7)], 6, '#ffe2ae', .95); m.lathe(x - p / 2, H + .9, .1, [(.3, 0), (.32, .5), (.1, .9), (.24, 1.2), (.02, 1.9)], 6, MARBLE)
    for y, h, d in ((6.1, .55, .5), (11.1, .5, .45), (16.4, 1.2, .7)): m.box(0, y, 0, W, h, 2 * d, ISTRIA)
    rail(m, -W / 2, W / 2, 6.6, -.2, far, .8, step=.45) if not far else None
    def back():
        for i in range(n):
            x = -W / 2 + (i + .5) * p; [window(m, x, y, y + h, 1.5, far, 'r', lamps(m, .2), frame=MARBLE, shut=None if y < 5 else '#4a6a5a') for y, h in ((6.8, 2.5), (11.8, 2.4))]; A_ = outline('r', x, 0, 3.1, 2.7, 5 if far else 10); m.poly(A_, -.05, ['#e0a45c', '#8a2f3a', '#cfe0dc'][i % 3], .4); m.band(A_, outline('r', x, 0, 3.1, 2.7, 5 if far else 10, .35), -.2, MARBLE); far or [m.box(x + q_, 0, -.1, .09, 4.3, .07, '#33483e') for q_ in (-.45, .45)]
        m.box(0, 5.4, 0, W, .4, .3, ISTRIA); m.box(0, 16.2, 0, W, .7, .5, ISTRIA)
    m.turned(back, 0, 12.02, 180)
    m.box(0, H, 7.5, W, 1.2, 9, TILE); return m


@thing('sm_colonna', 4, 4, 3000)
def column(far, top='lion'):
    m = V(105); n = 8 if far else 18; [m.box(0, -.5 + .4 * i, 0, 5.4 - 1.0 * i, .45, 5.4 - 1.0 * i, ISTRIA) for i in range(4)]; m.lathe(0, 1.2, 0, [(1.1, 0), (.95, .4), (.92, .6), (.80, 12.4), (.98, 12.9), (1.35, 14.2)], n, '#b9a59a', 0, .3); m.box(0, 15.4, 0, 2.9, .6, 2.9, ISTRIA)
    if top == 'lion': lion(m, 0, 16.0, 0, 1.35, '#b08a4a')
    else: m.lathe(0, 16.0, 0, [(.8, 0), (.7, 1.4), (.85, 2.6), (.3, 3.1)], 8, ISTRIA); m.ball(0, 19.5, 0, .5, ISTRIA, 8); m.rod((.9, 16, 0), (.9, 21, 0), .06, .04, 5, GOLD); m.lathe(-.2, 16, .9, [(.3, 0), (.5, .8), (.2, 1.6)], 6, tint(ISTRIA, .85), axis=(1, .2, 0))
    return m
thing('sm_colonna2', 4, 4, 3000)(lambda far: column(far, 'saint'))


@thing('sa_salute', 76, 84, 6500)
def salute(far):
    """a great white octagon on its steps at the water, scrolls round the drum, two domes, two towers"""
    m = V(106); n = 8; R0 = 25; C = MARBLE; cx, cz = 0, 34
    for i in range(9 if not far else 3): k = i * (1 if not far else 3); m.lathe(cx, -1.2 + .45 * k, cz, [(R0 + 10.5 - k * .95, 0), (R0 + 10.5 - k * .95, .45 if not far else 1.35), (R0 + 9 - k * .95, .46 if not far else 1.36)], 24 if not far else 16, tint(ISTRIA, .97 + .05 * (i % 2)))
    y = 2.8; m.box(cx, -1.4, cz - 28, 44, 4.2, 10, ISTRIA2)
    def octa(r, y0, y1, col):
        P = [(cx + r / math.cos(math.pi / 8) * math.sin((i + .5) * math.pi / 4), cz - r / math.cos(math.pi / 8) * math.cos((i + .5) * math.pi / 4)) for i in range(8)]
        for i in range(8): a, b = P[i - 1], P[i]; m.quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), col); m.add([(a[0], y1, a[1]), (b[0], y1, b[1]), (cx, y1, cz)], [(0, 1, 0)] * 3, rgb(tint(col, .95)), [0, 2, 1])
    octa(R0, 0, 21, C)
    for i in range(8):      # the chapels' fronts: a great arched window each, a pediment
        def bay():
            h = 0 if i else 0; w = 13.5; m.box(0, y, .6, w + 2.2, 16.2, 4.4, C); s = 9.4; A = outline('r', 0, y + 4.8, y + s, 7.6, 5 if far else 14); m.poly(A, -1.66, '#ffc07a', .62); m.band(A, outline('r', 0, y + 4.8, y + s, 7.6, 5 if far else 14, .6), -1.9, ISTRIA2)
            if not far: [m.box(e, y + 4.8, -1.78, .22, 7.6 if abs(e) < 1 else 6.6, .12, ISTRIA) for e in (-1.4, 1.4)]; m.box(0, y + s, -1.78, 7.6, .22, .12, ISTRIA); [m.lathe(e, y, -1.9, [(.7, 0), (.55, .5), (.5, 13.2), (.85, 14.2)], 9, C) for e in (-7.2, -5.2, 5.2, 7.2)]
            m.box(0, y + 14.4, -.6, w + 3.6, 1.5, 3.6, ISTRIA); a = (w + 3.6) / 2; m.add([(-a, y + 15.9, -2.3), (a, y + 15.9, -2.3), (0, y + 20.4, -2.3)], [(0, 0, -1)] * 3, rgb(C), [0, 2, 1]); [m.quad((q * a, y + 15.9, -2.5), (0, y + 20.8, -2.5), (0, y + 20.8, 1.8), (q * a, y + 15.9, 1.8), ISTRIA2, both=True) for q in (-1, 1)]
            [angel(m, e, y + 16 if e else y + 20.6, -1.8, .8, C) for e in (-a + .8, 0, a - .8)]
        a = i * math.pi / 4
        if i in (0, 1, 2, 6, 7) or far: m.turned(bay, cx + math.sin(a) * (R0 + .8), cz - math.cos(a) * (R0 + .8), -math.degrees(a))
    def porch():      # the triumphal front, larger than its sisters
        m.box(0, y, 0, 21, 20.5, 5, C); s = 11.2; A = outline('r', 0, y, y + s, 7.4, 6 if far else 16); m.poly(A, -2.55, '#7a5a3c', .28); m.band(A, outline('r', 0, y, y + s, 7.4, 6 if far else 16, .8), -2.8, ISTRIA2); m.F(-1.7, 1.7, y, y + 7, -2.62, '#5a3c26', .1)
        [m.lathe(e, y, -3.1, [(1.0, 0), (1.0, 1.6), (.74, 1.8), (.68, 14.6), (1.15, 15.8)], 6 if far else 14, MARBLE) for e in (-9, -5.4, 5.4, 9)]; [m.poly(outline('r', e, q, q + 2.6, 1.6, 3 if far else 8), -2.6, '#b9ad98') for e in (-7.2, 7.2) for q in (y + 2.4, y + 8)] ; [angel(m, e, q, -3.1, .75, C) for e in (-7.2, 7.2) for q in (y + 2.5, y + 8.1)]
        m.box(0, y + 15.8, -1.6, 23, 2.2, 5.4, ISTRIA); a = 11.5; m.add([(-a, y + 18, -4.2), (a, y + 18, -4.2), (0, y + 23.6, -4.2)], [(0, 0, -1)] * 3, rgb(C), [0, 2, 1]); [m.quad((q * a, y + 18, -4.4), (0, y + 24, -4.4), (0, y + 24, 1.6), (q * a, y + 18, 1.6), ISTRIA2, both=True) for q in (-1, 1)]; angel(m, 0, y + 23.8, -3.6, 1.3, C)
    m.turned(porch, cx, cz - R0 - 3.6, 0)
    m.lathe(cx, 21, cz, [(R0 + 1.4, 0), (R0 + 1.4, 1.0), (20.5, 1.4)], 8 if far else 32, ISTRIA)
    r = 17.2; m.lathe(cx, 22, cz, [(r, 0), (r, 14.5), (r + 1.3, 15), (r + 1.3, 16.4), (r + .2, 16.6)], 16 if far else 48, C)
    for i in range(16):      # the scrolls, and the drum's windows between them
        a = (i + .5) * math.pi / 8 if i % 2 == 0 else (i - .5) * math.pi / 8 + math.pi / 8; a = i * math.pi / 8 + math.pi / 16; c, s = math.sin(a), -math.cos(a); t = np.array((-s, 0, c)); O = np.array((cx, 0, cz)); U = np.array((c, 0, s))
        Q = [(r - .3, 22.4), (r + 7.4, 22.4), (r + 8.2, 24.2), (r + 7.2, 26.4), (r + 4.8, 27.2), (r + 3.2, 29.6), (r + 2.2, 33.4), (r - .3, 34.6)]
        for sg in (-1, 1): m.add([O + U * q + np.array((0, h, 0)) + t * sg * .85 for q, h in Q], [t * sg] * len(Q), rgb(ISTRIA), [k for j in range(1, len(Q) - 1) for k in ((0, j, j + 1) if sg > 0 else (0, j + 1, j))])
        for (q0, h0), (q1, h1) in zip(Q[1:], Q[2:]): m.quad(O + U * q0 + (0, h0, 0) - t * .85, O + U * q0 + (0, h0, 0) + t * .85, O + U * q1 + (0, h1, 0) + t * .85, O + U * q1 + (0, h1, 0) - t * .85, C, both=True)
        if not far: m.lathe(*(O + U * (r + 6.6) + (0, 24.6, 0) - t * .95), [(1.9, 0), (1.9, 1.9), (.4, 1.95)], 14, C, axis=t); angel(m, *(O + U * (r + 7.0) + (0, 26.6, 0)), .8, C)
        a = i * math.pi / 8; c, s = math.sin(a), -math.cos(a); t = np.array((-s, 0, c)); U = np.array((c, 0, s)); p = lambda e, h: O + U * (r * 1.006) + t * e + np.array((0, h, 0)); m.quad(p(-1.4, 26), p(1.4, 26), p(1.4, 33.6), p(-1.4, 33.6), '#ffc888', .5, 0, both=True)
    dome(m, cx, 38.4, cz, 17.0, far, 17.5, '#9fb0b4', 24, lantern=False, cross_=False); y = 55.4; m.lathe(cx, y, cz, [(4.2, 0), (4.4, .8), (3.2, 1.0), (3.1, 6.6), (4.0, 7.2), (3.9, 7.8), (3.0, 9.6), (.9, 11.2), (.6, 13)], 10 if far else 20, ISTRIA); angel(m, cx, y + 13, cz, 1.2, ISTRIA)
    m.lathe(cx, 0, cz + 36, [(13, 0), (13, 23), (13.6, 23.4), (12, 24)], 10 if far else 28, C); m.lathe(cx, 24, cz + 36, [(9.6, 0), (9.6, 6.5), (10.4, 7), (9.8, 7.6)], 10 if far else 28, C); dome(m, cx, 31.6, cz + 36, 9.6, far, 10.4, '#9fb0b4', 16); m.box(cx, 0, cz + 24, 24, 22, 16, C)
    for q in (-1, 1): x = cx + q * 17; m.box(x, 0, cz + 38, 6.4, 38, 6.4, C); [m.poly(outline('r', x + e, 32, 35.4, 1.5, 3 if far else 8), cz + 34.7, '#4a555c') for e in (-1.4, 1.4)]; m.box(x, 38, cz + 38, 7.4, .9, 7.4, ISTRIA); dome(m, x, 39.4, cz + 38, 3.0, far, 4.2, '#9fb0b4', 8, lantern=False, onion=True)
    return m


@thing('gi_chiesa', 34, 60, 4500)
def giorgio(far):      # a temple front in white stone, a dome behind
    m = V(107); m.box(0, -1, 26, 21, 23, 50, '#c98a6a'); m.box(0, -1, 24, 33, 15, 44, '#c98a6a'); m.F(-16.5, 16.5, 0, 12, -.05, MARBLE); m.box(0, 0, .2, 20, 19.5, 1.6, MARBLE)
    for x in (-8.4, -4.6, 4.6, 8.4): m.lathe(x, 0, -.8, [(1.1, 0), (1.1, 3.2), (.85, 3.4), (.76, 16.6), (1.2, 18)], 6 if far else 14, MARBLE)
    m.F(-1.9, 1.9, 0, 7.4, -.66, '#5a4030', .08); [m.poly(outline('r', x, 5, 8.4, 2, 8), -.12, '#cfc6b4') for x in (-13, 13)]; m.box(0, 18, -.4, 22, 1.6, 3, ISTRIA); a = 11; m.add([(-a, 19.6, -1.9), (a, 19.6, -1.9), (0, 25, -1.9)], [(0, 0, -1)] * 3, rgb(MARBLE), [0, 2, 1]); [m.quad((q * a, 19.6, -2.1), (0, 25.4, -2.1), (0, 25.4, 48), (q * a, 19.6, 48), TILE if False else ISTRIA2, both=True) for q in (-1, 1)]
    for q in (-1, 1): m.add([(q * 9.6, 12, -.5), (q * 17.2, 12, -.5), (q * 9.6, 16.6, -.5)], [(0, 0, -1)] * 3, rgb(MARBLE), [0, 1, 2, 0, 2, 1]); m.quad((q * 17.4, 12, -.6), (q * 9.6, 16.8, -.6), (q * 9.6, 16.8, 45), (q * 17.4, 12, 45), TILE, both=True)
    [angel(m, x, h, -1.4, 1, MARBLE) for x, h in ((-10.6, 19.8), (0, 25.2), (10.6, 19.8))]; m.lathe(0, 20, 36, [(7.4, 0), (7.4, 9), (8, 9.4), (7.6, 10)], 12 if far else 28, '#d8cdb8'); dome(m, 0, 30, 36, 7.4, far, 8.2, LEAD, 16); return m


@thing('ar_gate', 40, 10, 2600)
def arsenal(far):
    """two square brick towers over the water gate, white battlements, a clock, lions before them"""
    m = V(108)
    for q in (-1, 1):
        x = q * 14; m.paint(lambda: None); m.box(x, -2, 0, 9, 25, 9, BRICK); m.box(x, -2, 0, 9.5, 4.2, 9.5, ISTRIA2); [m.box(x, y, 0, 9.35, .5, 9.35, ISTRIA) for y in (13.4, 20.8)]; m.box(x, 23, 0, 10.2, .9, 10.2, ISTRIA)
        far or [m.box(x, y, 0, 9.08, .09, 9.08, tint(BRICK, .78)) for y in np.arange(3.2, 23, 1.15) if abs(y - 13.6) > .4 and abs(y - 21) > .4]
        for k in range(5): [m.box(x + (k - 2) * 2.2, 23.9, z, 1.2, 1.9, .7, ISTRIA) or m.lathe(x + (k - 2) * 2.2, 25.8, z, [(.7, 0), (.02, 1.0)], 4, ISTRIA) for z in (-4.7, 4.7)]; [m.box(x + s * 4.7, 23.9, (k - 2) * 2.2, .7, 1.9, 1.2, ISTRIA) for s in (-1, 1)]
        sides_ = [(x, -4.5, 0)]; window(m, x, 15.4, 17.6, 1.5, far, 'r', .4, z=-4.52, frame=ISTRIA); r = 1.75; k = 10 if far else 26
        if q < 0: m.turned(lambda: ([m.poly([(R * math.cos(t), 10.0 + R * math.sin(t)) for t in np.linspace(0, 6.2832, k + 1)[:-1]], z, c, g) for R, z, c, g in ((r * 1.18, -.08, ISTRIA, 0), (r, -.14, '#24365a', .1))], m.box(0, 10, -.2, .14, 1.3, .06, GOLD, glow=.3), m.box(.5, 9.93, -.2, 1.0, .14, .06, GOLD, glow=.3)), x, -4.5)
        else: A_ = outline('r', x, 7.2, 10.6, 5.6, 5 if far else 14); m.poly(A_, -4.6, '#3f5a78', .05); m.band(A_, outline('r', x, 7.2, 10.6, 5.6, 5 if far else 14, .55), -4.8, ISTRIA); m.box(x, 6.6, -4.9, 7.2, .6, 1.0, ISTRIA); lion(m, x + .2, 7.2, -5.1, 1.35, GOLD)
    m.box(22 + 8, -2, 1.5, 24, 11, 3, BRICK); m.box(-22 - 8, -2, 1.5, 24, 11, 3, BRICK)
    for s in (-1, 1): [m.box(s * (19 + 2.4 * k), 9, 1.5, 1.4, 1.7, 1.2, tint(BRICK, 1.08)) for k in range(10)]; m.box(s * 30, 8.6, 1.5, 24.2, .4, 3.4, ISTRIA)
    return m


def rialto(far):
    """the covered bridge, made to be ridden through: its road along z between two rows of shops, a tall white arch over the middle. Its deck follows plan.height"""
    from . import plan
    b = next(q for q in plan.BR if q['kind'] == 'rialto'); m = V(109); W0, W1 = 4.9, 11.0; h = lambda z: plan.height(b['m'] + z) - plan.QUAY + .24; R = plan.reach(b) + 2; Z = np.arange(-R, R + .1, 3.0 if far else 2.4); g = b['gap']; under = lambda z: -1.9 + (h(0) + 1.05) * math.sqrt(max(0, 1 - (z / (g + .3)) ** 2)) if abs(z) < g + .3 else DEEP
    for s in (-1, 1):      # its two great sides: the arch over the water, rings of stone, the balustrade
        X = s * W1
        for a, c in zip(Z, Z[1:]):
            q = lambda y0a, y0c, y1a, y1c, x, col, e=0: m.quad((x, y0a, a), (x, y0c, c), (x, y1c, c), (x, y1a, a), col, e, both=True)
            q(under(a), under(c), h(a), h(c), X, ISTRIA); m.quad((X, h(a), a), (X, h(c), c), (s * W0, h(c), c), (s * W0, h(a), a), '#cfc4b0', both=True); q(-2.3, -2.3, h(a) + .12, h(c) + .12, s * (W0 - .55), ISTRIA2)
            if abs(a) < g + 1 and abs(c) < g + 1: m.quad((-W1, under(a), a), (W1, under(a), a), (W1, under(c), c), (-W1, under(c), c), ISTRIA2, both=True); q(under(a), under(c), under(a) + 1.1, under(c) + 1.1, X + s * .22, MARBLE)
            m.quad((X + s * .3, h(a) + .0, a), (X + s * .3, h(c) + .0, c), (X + s * .3, h(c) - .5, c), (X + s * .3, h(a) - .5, a), MARBLE, both=True)
        if not far:
            for z in np.arange(-R + .4, R, .7): m.lathe(X, h(z), z, [(.08, 0), (.13, .25), (.06, .5), (.08, .85)], 5, ISTRIA)
        for a, c in zip(Z, Z[1:]):
            y0, y1 = h(a) + .95, h(c) + .95; [m.quad((X - s * .2 + o0, y0 + p0, a), (X - s * .2 + o1, y0 + p1, a), (X - s * .2 + o1, y1 + p1, c), (X - s * .2 + o0, y1 + p0, c), ISTRIA, both=True) for o0, p0, o1, p1 in ((0, 0, s * .4, 0), (0, 0, 0, .14), (0, .14, s * .4, .14), (s * .4, .14, s * .4, 0))]
        lion(m, 0, 0, 0, .001)
        n = 6; z0, z1 = 5.0, 44.0      # the shops: six arches either side of the middle, stepping down with the road
        for d in (-1, 1):
            for i in range(n):
                p = (z1 - z0) / n; zc = d * (z0 + (i + .5) * p); f = min(h(zc - p / 2), h(zc + p / 2)); H = 5.2; x0, x1 = s * (W0 + .35), s * (W1 - 2.3); xm, w = (x0 + x1) / 2, abs(x1 - x0); m.box(xm, f - 2, zc, w - .1, H + 2, p - .02, '#d9c3a2'); m.box(xm, f + H, zc, w + .7, .34, p + .02, ISTRIA)
                m.quad((x0 - s * .5, f + H + .3, zc - p / 2), (xm, f + H + 1.5, zc - p / 2), (xm, f + H + 1.5, zc + p / 2), (x0 - s * .5, f + H + .3, zc + p / 2), LEAD, 0, .2, both=True); m.quad((x1 + s * .5, f + H + .3, zc - p / 2), (xm, f + H + 1.5, zc - p / 2), (xm, f + H + 1.5, zc + p / 2), (x1 + s * .5, f + H + .3, zc + p / 2), LEAD, 0, .2, both=True); [m.add([(x0, f + H, zz), (x1, f + H, zz), (xm, f + H + 1.4, zz)], [(0, 0, k)] * 3, rgb(ISTRIA), [0, 1, 2, 0, 2, 1]) for zz, k in ((zc - p / 2, -1), (zc + p / 2, 1))]
                if i == n - 1: m.turned(lambda: (m.band(outline('r', 0, 0, 2.7, 2.5, 8), outline('r', 0, 0, 2.7, 2.5, 8, .32), -.14, MARBLE), m.poly(outline('r', 0, 0, 2.7, 2.5, 8), -.06, '#ffb868', .7), [m.box(q, 0, -.1, .09, 3.8, .06, '#5a3c26') for q in (-.42, .42)], [m.box(0, q, -.1, 2.5, .09, .06, '#5a3c26') for q in (.9, 1.8, 2.7)], [m.box(q * (w / 2 - .1), 0, -.1, .3, H, .24, ISTRIA) for q in (-1, 1)], m.box(0, H - .4, -.12, w, .3, .3, ISTRIA)), xm, zc + d * p / 2, 0 if d < 0 else 180, f)
                fy = h(zc)
                def shop(road):
                    A = outline('r', 0, 0, 2.9, p * .7, 4 if far else 10); m.poly(A, -.05, '#f0a050' if road else '#ffb860', .74 if road else .5); far or not road or [(m.box(0, yy, -.09, p * .62, .07, .08, '#7a5030'), [m.box(xx, yy + .07, -.1, .16, .16 + .26 * m.R.random(), .06, ['#8a3a2a', '#3f6a6a', '#b8862e', '#6a3f6a', '#e8dcc0'][m.R.integers(5)], glow=.35) for xx in np.arange(-p * .26, p * .27, .56)]) for yy in (1.55, 2.35)]; m.band(A, outline('r', 0, 0, 2.9, p * .7, 4 if far else 10, .3), -.2, MARBLE)
                    if far or not road: return
                    C = ['#c9543a', '#e2b04a', '#4f8a8a', '#d98aa0', '#7a9a58', '#e8dcc0', '#3f6aa0']; m.box(0, 0, -.35, p * .66, .8, .6, '#5a3c26'); k_ = (i + (s > 0) + (d > 0)) % 3; m.box(0, .8, -.35, p * .7, .07, .72, '#8a5a36', glow=.1); m.box(0, .16, -.67, p * .58, .5, .04, ['#7a2438', '#2f5f6a', '#6a7a3a'][k_])
                    if k_ == 0: [(m.ball(x, 1.14, -.42, .15, c_, 7, .34, sy=1.35), [m.box(x + e, 1.18, -.575, .05, .035, .02, '#1a1416') for e in (-.055, .055)], m.quad((x - .13, 1.3, -.42), (x + .13, 1.3, -.42), (x + .2, 1.6, -.4), (x - .2, 1.6, -.4), f_, .3, both=True)) for x, c_, f_ in zip(np.arange(-p * .27, p * .3, .5), ['#fbf7ee', GOLD, '#fbf7ee', '#c9b8e0', '#fbf7ee', GOLD, '#e8a0a0', '#fbf7ee'], [GOLD, '#b8322a', '#2f6a8a', GOLD, '#7a3a8a', '#2f7a5a', GOLD, '#b8322a'])]
                    elif k_ == 1: [m.lathe(x, .87, -.38 + .12 * (n_ % 2), [(.05, 0), (.12, .16 + .04 * (n_ % 3)), (.045, .34), (.10, .46 + .05 * (n_ % 3))], 6, C[(n_ * 3) % 7], .45, .5) for n_, x in enumerate(np.arange(-p * .29, p * .3, .3))]
                    else: [(m.box(x, .87, -.36, .56, .14, .5, '#b08a5a', glow=.1), [m.ball(x + e, 1.07, -.36 + z_, .105, c_, 5, .28) for e in (-.17, 0, .17) for z_ in (-.13, .1)]) for x, c_ in zip(np.arange(-p * .25, p * .3, .62), ['#e8903a', '#d8403a', '#8ab04a', '#f2d04a', '#7a3a6a', '#e8903a'])]
                    c = ['#a8442f', '#2f6a6a', '#c98a2f'][(i + (s > 0)) % 3]; m.quad((p * .4, 3.5, -.2), (-p * .4, 3.5, -.2), (-p * .4, 3.0, -1.15), (p * .4, 3.0, -1.15), c, .03, both=True)
                m.turned(lambda: shop(True), x0, zc, 90 if s > 0 else -90, fy - .02); m.turned(lambda: shop(False), x1, zc, -90 if s > 0 else 90, f)
    if not far:      # garlands of lanterns from side to side, one before every pair of shops
        for i in range(-6, 7):
            if i == 0: continue
            z = 5.0 * np.sign(i) + 6.5 * (abs(i) - 1) * np.sign(i) + .2; y = h(z) + 6.0; X = np.linspace(-5.4, 5.4, 9)
            for a, c in zip(X, X[1:]): ya, yc = y - 1.0 * (1 - (a / 5.4) ** 2), y - 1.0 * (1 - (c / 5.4) ** 2); m.rod((a, ya, z), (c, yc, z), .02, .02, 3, '#2a2320')
            [m.ball(a, y - 1.0 * (1 - (a / 5.4) ** 2) - .2, z, .19, ['#ffd98a', '#ff9a6a', '#ffe6b8'][k % 3], 5, .95, sy=1.25) for k, a in enumerate(X[1:-1])]
    f0 = h(0); n = 6 if far else 18      # the portico at the crown
    for z, k in ((-4.2, -1), (4.2, 1)):
        def ps():
            S, w = 5.4, 9.2; A = outline('r', 0, 0, S, w, n); X = 8.4; T = [(-X, 0)] + [(-X + 2 * X * j / (len(A) - 3), 11.6) for j in range(len(A) - 2)] + [(X, 0)]; m.band(A, T, 0, MARBLE, 0); m.band(A, outline('r', 0, 0, S, w, n, .55), -.2, ISTRIA2); m.box(0, 11.6, .2, 2 * X + 1, .8, 1.4, ISTRIA); a = X + .6; m.add([(-a, 12.4, -.4), (a, 12.4, -.4), (0, 16.4, -.4)], [(0, 0, -1)] * 3, rgb(MARBLE), [0, 2, 1]); [m.quad((q * a, 12.3, -.7), (0, 16.8, -.7), (0, 16.8, 4.4), (q * a, 12.3, 4.4), LEAD, 0, .2, both=True) for q in (-1, 1)]
            [m.box(q * 6.7, 0, -.15, .9, 11.6, .5, ISTRIA) for q in (-1, 1)]; [m.quad((*a_, 4.3), (*a_, 0), (*b_, 0), (*b_, 4.3), '#d8ccb6', .05, both=True) for a_, b_ in zip(A, A[1:])]
            if not far: m.lathe(0, 9.6, -.3, [(.05, 0), (.34, .15), (.4, .75), (.1, .95)], 8, '#ffe2ae', .95); lion(m, 0, 13.1, -.6, .55, GOLD)
        m.turned(ps, 0, z, 0 if k < 0 else 180, f0)
        def bay(): A = outline('r', 0, 0, 2.7, 2.5, 4 if far else 10); m.poly(A, -.04, '#f0a050', .74); m.band(A, outline('r', 0, 0, 2.7, 2.5, 4 if far else 10, .3), -.16, MARBLE); far or ([m.box(q, 0, -.1, .08, 3.9, .06, '#5a3c26') for q in (-.42, .42)], m.box(0, 0, -.4, 2.3, .8, .6, '#5a3c26'), [(m.box(e, .8, -.4, .62, .16, .5, '#b08a5a', glow=.1), [m.ball(e + x_, 1.02, -.4 + z_, .11, c, 6, .28) for x_ in (-.19, 0, .19) for z_ in (-.13, .11)]) for e, c in zip((-.72, 0, .72), ['#e8903a', '#d8403a', '#8ab04a'])], [m.box(q * 1.86, 0, -.12, .34, 5.0, .26, ISTRIA) for q in (-1, 1)])
        def flank(): m.F(-4.25, 4.25, 0, 11.7, 0, ISTRIA); m.box(0, 11.3, 0, 8.7, .4, .5, MARBLE); m.box(0, 0, 0, 8.7, .5, .4, ISTRIA2); m.poly(outline('r', 0, 3.4, 7.2, 3.2, 4 if far else 12), -.05, '#ffb860', .8); m.band(outline('r', 0, 3.4, 7.2, 3.2, 4 if far else 12), outline('r', 0, 3.4, 7.2, 3.2, 4 if far else 12, .45), -.2, MARBLE); far or ([m.box(q, 3.4, -.1, .1, 5.2, .08, '#5a3c26') for q in (-.55, .55)], m.box(0, 6.2, -.1, 3.1, .1, .08, '#5a3c26'), balcony(m, -2.4, 2.4, 3.1, far, 1.1))
        z < 0 and [m.turned(flank, s * 8.42, 0, -90 if s > 0 else 90, f0) for s in (-1, 1)]
        [m.turned(bay, s * 4.56, z / 2, 90 if s > 0 else -90, f0) for s in (-1, 1)]
    # [28 Dec 2026] the street bends at both ends of its ramps: the bridge bends with it (a straight one laid its balustrade across the lane)
    o, u = plan.at(b['m']), plan.way(b['m']); r = np.array((u[1], -u[0]))
    for i, (v, w) in enumerate(zip(m.V, m.N)):
        d = plan.off(b['m'] + v[2], -v[0]) - o; t = plan.way(b['m'] + v[2]); c, k = float(t @ u), float(t @ r); m.V[i] = np.array((-float(d @ r), v[1], float(d @ u))); m.N[i] = np.array((w[0] * c - w[2] * k, w[1], w[0] * k + w[2] * c))
    return m
thing('ri_ponte', 0, 0, 3000)(rialto)
@thing('sm_ala', 21, 12, 2200)
def ala(far):      # the square's west gate: one tall arch the road goes through
    m = V(110); W, H, n = 20.5, 17.6, 6 if far else 16; A = outline('r', 0, 0, 5.2, 11.0, n); T = [(-W / 2, 0)] + [(-W / 2 + W * j / (len(A) - 3), 11.6) for j in range(len(A) - 2)] + [(W / 2, 0)]
    for z, turn in ((0, 0), (12, 180)): m.turned(lambda: (m.band(A, T, 0, ISTRIA, 0), m.band(A, outline('r', 0, 0, 5.2, 11.0, n, .7), -.2, MARBLE), m.F(-W / 2, W / 2, 11.6, H, 0, '#ddd2be'), [window(m, x, 12.4, 14.9, 1.6, far, 'r', .3, frame=MARBLE, o=.22) for x in (-7, -3.5, 0, 3.5, 7)], m.box(0, 11.1, 0, W, .5, .9, ISTRIA), m.box(0, 16.4, 0, W, 1.2, 1.4, ISTRIA), [m.lathe(x, 0, -.3, [(.6, 0), (.5, .4), (.46, 10.4), (.7, 11)], 8, MARBLE) for x in (-9.2, -6.6, 6.6, 9.2)]), 0, z, turn)
    for a, b in zip(A, A[1:]): m.quad((*a, 12), (*a, 0), (*b, 0), (*b, 12), '#d8c8ae', .10, both=True)
    m.box(0, H, 6, W, 1.2, 12, TILE); m.box(0, 11.7, 6, W, H - 11.7, 11.8, '#cfc3ae'); [m.lathe(0, 8.6, z, [(.05, 0), (.34, .15), (.4, .75), (.1, .95)], 8, '#ffe2ae', .95) for z in (3, 9)]
    return m
@thing('bu_church', 17, 30, 2600)
def buchurch(far):      # Burano's church beside its tower: a plain rose front with a white pediment
    m = V(111); W, D, H = 15, 28, 11; m.box(0, -.5, D / 2, W, H + .5, D, '#e0a898'); [m.box(x, 0, -.1, 1.0, H, .5, ISTRIA) for x in (-7, -3.4, 3.4, 7)]; m.box(0, H, -.1, W + .8, .8, 1.0, ISTRIA); a = W / 2 + .4; m.add([(-a, H + .8, -.3), (a, H + .8, -.3), (0, H + 5.2, -.3)], [(0, 0, -1)] * 3, rgb('#ead0c0'), [0, 2, 1])
    [m.quad((q * a, H + .8, -.6), (0, H + 5.6, -.6), (0, H + 5.6, D), (q * a, H + .8, D), ISTRIA2 if False else TILE, both=True) for q in (-1, 1)]; door(m, 0, 2.6, 5, far, col='#4a6a5a'); m.poly([(1.3 * math.cos(t), 8.6 + 1.3 * math.sin(t)) for t in np.linspace(0, 6.283, 17)[:-1]], -.2, '#4a555c', .1, .4); [window(m, x, 4.6, 7.4, 1.2, far, 'r') for x in (-5.2, 5.2)]; m.box(0, H + 5.4, -.3, .2, 2, .2, GOLD); m.box(0, H + 6.6, -.3, 1.1, .2, .2, GOLD); return m

# ---- the great sights stand in light at night: lamps at their feet (they go out with the city's: kit glow is the lamps')
for _n, _k, _h in (('sa_salute', .27, 20), ('gi_chiesa', .28, 18), ('gi_campanile', .40, 40), ('sm_campanile', .40, 46), ('sm_basilica', .34, 18), ('sm_ducale', .20, 12), ('sm_arcade', .20, 10), ('sm_clock', .28, 16), ('sm_colonna', .34, 9), ('sm_colonna2', .34, 9), ('sm_sospiri', .26, 14), ('ar_gate', .24, 10), ('ri_ponte', .10, 12)):
    THINGS[_n] = (lambda f, k, h: lambda far: f(far).flood(k, h))(THINGS[_n], _k, _h)
from .houses import REACH
REACH.update({n: 620 for n in ('ve_h7', 've_h8', 've_h9', 've_h1', 've_h2', 've_h3', 've_h4', 've_h5', 've_h6')} | {n: 820 for n in ('ve_p1', 've_p2', 've_p3', 've_p4', 've_p5', 've_p6', 've_p7', 've_p8')} | {'sm_arcade': 850, 'sm_ducale': 1700, 'sm_basilica': 2800, 've_m1': 900, 've_m2': 900, 've_m3': 900, 've_m4': 900})      # (in full to a sixth of it)
