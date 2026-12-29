"""Chicago's sights: the invented Meridian Tower, the white clock tower and the Gothic tower at the bridge, the theatre, the planetarium, the great riverside block, a museum, Buckingham Fountain, the pier with its wheel, the lighthouse; the leaves of the bridges; and the skyline's own towers, all invented. Old landmarks as plain shapes without their names (all finished by 1931). [chicago, 28 Dec 2026]"""
from .forms import *
from .forms import tint, rgb
from .houses import pane, flank, flank0, flank_z, rear, walls, cornice, shopbay, _words
P_ = lambda m, p: m.R.uniform(.4, .7) if m.R.random() < p else 0


def stage(m, x0, x1, z0, z1, y0, y1, bay, fh, p, col, far, pier=.0, glass=PANE, top=True, spandrel=None, lamp=GLOWW):
    """one block of a tower: upright piers, windows between them on all four sides, some lit"""
    m.box((x0 + x1) / 2, y0, (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, col)
    H = y1 - y0; nf = max(1, round(H / fh)); fh = H / nf; k = 3 if far else 1; rows = range(0, nf, k)
    for sx, sz in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        L = (x1 - x0) if sz else (z1 - z0); n = max(2, round(L / bay)); w = L / n
        for i in range(n):
            u = -L / 2 + w * (i + .5)
            for j in rows:
                g = P_(m, p * (.6 if far else 1)); c = tint(lamp, .8 + .35 * m.R.random()) if g else tint(glass, .8 + .4 * m.R.random()); c = c if not far else (rgb(c) if isinstance(c, str) else np.array(c)) * .55 + (rgb(col) if isinstance(col, str) else np.array(col)) * .45; a, b = y0 + fh * j + fh * .22, y0 + fh * min(nf, j + k) - fh * .18; q = w * .31; o = .06
                if sz: z = (z0 - o) if sz < 0 else (z1 + o); X = (x0 + x1) / 2; A = [(X + u + q, a, z), (X + u - q, a, z), (X + u - q, b, z), (X + u + q, b, z)]
                else: x = (x0 - o) if sx < 0 else (x1 + o); Z = (z0 + z1) / 2; A = [(x, a, Z + u - q), (x, a, Z + u + q), (x, b, Z + u + q), (x, b, Z + u - q)]
                if (sz > 0) or (sx > 0): A = [A[1], A[0], A[3], A[2]]
                m.quad(*A, c, g, 0 if g else .55)
            if pier and not far:
                e = u - w / 2
                if sz: m.box((x0 + x1) / 2 + e, y0, z0 if sz < 0 else z1, pier, H + pier, pier, tint(col, 1.06))
                else: m.box(x0 if sx < 0 else x1, y0, (z0 + z1) / 2 + e, pier, H + pier, pier, tint(col, 1.06))
    if top: m.box((x0 + x1) / 2, y1, (z0 + z1) / 2, x1 - x0 + .5, .7, z1 - z0 + .5, tint(col, 1.08))


def meridian(far):
    """the hero: a slim setback tower with upright ribs, a stepped crown that glows and a lantern on it"""
    m = V(100); c = '#e3d3b4'; C = 20; S = lambda r, y0, y1, p=.42, pier=.9: stage(m, -r, r, C - r, C + r, y0, y1, 4.6, 4.2, p, c, far, pier)
    S(20, 0, 34); S(16, 34, 120); S(13, 120, 196); S(10, 196, 240, .5)
    for s in (-1, 1):
        for a, b, y1 in ((16, 6, 150), (13, 5, 216), (10, 4, 252)): stage(m, -b, b, C + s * a - (1.6 if s < 0 else 0), C + s * a + (0 if s < 0 else 1.6), 34, y1, 4.4, 4.2, .4, c, True, 0); m.box(s * a, 34, C, 2.6, y1 - 34, 2 * b, c)
    for i, (r, y0, y1) in enumerate(((8, 240, 252), (6.4, 252, 263), (4.8, 263, 273), (3.2, 273, 282))):      # the crown: steps, each with lit slots
        m.box(0, y0, C, 2 * r, y1 - y0, 2 * r, tint(c, 1.05)); n = 5 - i
        for j in range(n):
            u = -r + 2 * r * (j + .5) / n; w = r / n * .55
            for A in (((u + w, C - r - .08), (u - w, C - r - .08)), ((u - w, C + r + .08), (u + w, C + r + .08))): (x0, z0), (x1, z1) = A; m.quad((x0, y0 + 1, z0), (x1, y0 + 1, z1), (x1, y1 - 1, z1), (x0, y1 - 1, z0), '#ffd48a', .95)
            for A in (((-r - .08, C + u - w), (-r - .08, C + u + w)), ((r + .08, C + u + w), (r + .08, C + u - w))): (x0, z0), (x1, z1) = A; m.quad((x0, y0 + 1, z0), (x1, y0 + 1, z1), (x1, y1 - 1, z1), (x0, y1 - 1, z0), '#ffd48a', .95)
        m.box(0, y1 - .3, C, 2 * r + .8, .6, 2 * r + .8, GOLD, glow=.12)
    m.lathe(0, 282, C, [(2.4, 0), (2.4, 1), (1.9, 1.2), (1.9, 7), (2.5, 7.2), (1.6, 9.5), (.5, 12), (.3, 20), (.05, 26)], 8 if far else 16, '#6f9a86', 0, .3); m.lathe(0, 283.4, C, [(1.95, 0), (1.95, 5.4)], 8 if far else 16, '#fff2cc', 1)
    m.box(0, 0, -.2, 10, 12, 1.2, tint(c, 1.08)); m.F(-3.4, 3.4, .3, 9.6, -.86, '#ffd9a0', .7)
    return m
thing('sk_meridian', 40, 40, 9000)(meridian)


def clock(far):
    """the white tower at the bridge: glazed terracotta, a great clock on each side, a little temple on top"""
    m = V(101); c = '#ece2cd'; stage(m, -26, 26, 0, 30, 0, 62, 3.6, 3.9, .4, c, far, .5); m.box(0, 60.5, 15, 53.4, 2.6, 31.4, tint(c, .97)); m.box(0, 9.5, 15, 53, .8, 31, tint(c, .94))
    for i in range(12): x = -23.8 + 4.33 * i; far or m.F(x - 1.5, x + 1.5, .6, 8.4, -.14, '#ffd9a0', .55)
    for i in range(9 if not far else 0): x = -24 + 6 * i; m.lathe(x, 63, .6, [(.5, 0), (.3, 1.1), (.45, 1.7), (.1, 3.2)], 6, c)
    stage(m, -8.5, 8.5, 5, 22, 62, 102, 3.4, 3.9, .35, c, far, .5); m.box(0, 101, 13.5, 19, 1.6, 19, c)
    C = 13.5; r = 7.6; m.box(0, 102, C, 2 * r, 13, 2 * r, c)      # the clocks
    for ax, o in (((0, 0, -1), (0, C - r - .05)), ((0, 0, 1), (0, C + r + .05)), ((-1, 0, 0), (-r - .05, C)), ((1, 0, 0), (r + .05, C))):
        x, z = o; n = 12 if far else 28; m.lathe(x, 108.5, z, [(4.6, 0), (4.6, .18), (4.0, .2)], n, '#3a4a5a', axis=ax); m.lathe(x, 108.5, z, [(4.05, 0), (4.05, .24), (.01, .26)], n, '#fff4d6', .85, axis=ax)
        d = np.array(ax); t = np.cross((0, 1, 0), d)
        for a, L, w in ((math.radians(200), 2.4, .42), (math.radians(35), 3.3, .3)):
            u = t * math.sin(a) + np.array((0, 1, 0)) * math.cos(a); v = np.cross(d, u) * w / 2; q = np.array((x, 108.5, z)) + d * .32; m.quad(q - v, q + v, q + u * L + v, q + u * L - v, '#2a3440', both=True)
    m.box(0, 115, C, 17, 1.4, 17, c); far or [m.lathe(a * 7.6, 116.4, C + b * 7.6, [(.7, 0), (.5, 1.6), (.7, 2.4), (.05, 5)], 7, c) for a in (-1, 1) for b in (-1, 1)]
    m.lathe(0, 116.4, C, [(6.2, 0), (6.2, 8), (6.8, 8.4), (6.8, 9.2), (4.6, 9.4), (4.6, 14), (5.0, 14.4), (3.2, 17), (1.4, 19.5), (.6, 21), (.4, 26), (.05, 29)], 8 if far else 16, c)
    for i in range(8): a = i * .785 + .39; x, z = 6.25 * math.sin(a), C + 6.25 * math.cos(a); d = np.array((math.sin(a), 0, math.cos(a))); t = np.array((d[2], 0, -d[0])); q = np.array((x, 0, z)) + d * .02; m.quad(q - t * .8 + (0, 117.4, 0), q + t * .8 + (0, 117.4, 0), q + t * .8 + (0, 123, 0), q - t * .8 + (0, 123, 0), '#ffdda0', .8, both=True)
    m.flood(.13, 60); return m
thing('sg_clock', 54, 32, 6000)(clock)
def gothic(far):
    """the grey Gothic tower across from it: a tall shaft of ribs and a crown of flying buttresses"""
    m = V(102); c = '#cfc5b0'; stage(m, -17, 17, 0, 30, 0, 98, 3.4, 3.9, .38, c, far, 1.0); C = 15
    for i in range(-2, 3): far or window(m, i * 6.4, .3, 6.5, 4.2, far, 'g', .6, z=-.2, frame='#e0d8c4', o=.4)
    m.box(0, 97, C, 35, 2, 31, tint(c, 1.05)); r = 9.4; m.lathe(0, 98, C, [(r, 0), (r, 24), (r + .7, 24.5), (r + .7, 25.5)], 8, tint(c, 1.02))
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8; d = np.array((math.sin(a), 0, math.cos(a))); t = np.array((d[2], 0, -d[0])); o = np.array((0, 0, C)); q = o + d * r * .94
        for w, y0, y1 in ((1.5, 100, 119),): m.quad(q - t * w + (0, y0, 0) + d * .03, q + t * w + (0, y0, 0) + d * .03, q + t * w + (0, y1, 0) + d * .03, q - t * w + (0, y1, 0) + d * .03, '#ffd9a0', .6, both=True)
        a = i * math.pi / 4; d = np.array((math.sin(a), 0, math.cos(a))); t = np.array((d[2], 0, -d[0])); q = o + d * 14.6; x, _, z = q; m.box(x, 98, z, 2.0, 19, 2.0, tint(c, 1.04), yaw=a); m.lathe(x, 117, z, [(1.3, 0), (.9, 2), (.05, 7)], 6, tint(c, 1.08))
        for k in (0, 1):      # the flying arch to the crown
            y0, y1 = 112 - 7 * k, 119 - 7 * k; p = q; e = o + d * (r + .2)
            for s in (-1, 1): m.quad(p + t * .5 * s + (0, y0 - 1.6, 0), p + t * .5 * s + (0, y0, 0), e + t * .5 * s + (0, y1, 0), e + t * .5 * s + (0, y1 - 1.6, 0), c, both=True)
            m.quad(p - t * .5 + (0, y0, 0), p + t * .5 + (0, y0, 0), e + t * .5 + (0, y1, 0), e - t * .5 + (0, y1, 0), tint(c, 1.1), both=True)
        q = o + d * (r + .4); m.lathe(q[0], 123.5, q[2], [(1.0, 0), (.8, 3), (.05, 9)], 6, tint(c, 1.06))
    m.lathe(0, 123.5, C, [(6.4, 0), (6.4, 5), (4.6, 7), (.1, 12)], 8, '#7d8a86'); m.flood(.15, 70); return m
thing('sg_gothic', 36, 32, 6000)(gothic)


def theatre(far):
    """an old picture palace: a triumphal arch of terracotta with a stained window, a blade sign and a canopy of bulbs; its name is our own"""
    m = V(103); c = '#efe2c6'; W, D, H = 30, 40, 27; m.box(0, 0, D / 2, W, H, D, '#b98a68'); m.box(0, 0, -.35, 22, H + 1.5, .9, c); m.box(0, H + 1.4, -.35, 23.4, 1.2, 1.8, tint(c, .95)); m.box(0, -3, D / 2, W + .2, 3.4, D + .2, LIME2)
    ys = [4.5 + 4.2 * j for j in range(5)]; [flank(m, s, D, W / 2, ys, 2, 7, .25, far) for s in (-1, 1)]; [flank0(m, s, D, W / 2, 7, far) for s in (-1, 1)]; rear(m, W, D, ys, 2, 5, .2); [pane(m, s * 13 - 1, s * 13 + 1, 9 + 5 * j, 12 + 5 * j, 0, P_(m, .5), far) for s in (-1, 1) for j in range(3)]
    window(m, 0, 9.5, 17, 13, far, 'r', .85, z=-.85, frame=c, o=.9); n = 6 if far else 14
    for i in range(n): a = math.pi * (i + .5) / n; m.box(5.6 * math.cos(a), 17 + 5.6 * math.sin(a), -1.0, .5, .5, .2, ['#ffce5a', '#ff8a5a', '#8ad8e0', '#e8a0d0'][i % 4], glow=.9)
    for s in (-1, 1): m.box(s * 8.6, 0, -1.0, 1.7, 23, 1.0, tint(c, 1.03)); m.box(s * 8.6, 22.6, -1.1, 2.4, 1.3, 1.5, c); far or [m.box(s * 8.6, 3 + 3.2 * i, -1.55, 1.2, 1.7, .1, tint(c, .9)) for i in range(6)]
    y = 5.0; m.box(0, y, -3.6, 21, 2.7, 6.4, '#7c1f24'); m.box(0, y - .06, -3.6, 21.2, .1, 6.6, '#f0c070', glow=.6); m.box(0, y + 2.6, -3.6, 21.4, .24, 6.8, GOLD, glow=.4)
    m.F(-9.6, 9.6, y + .35, y + 2.3, -6.86, '#f3e2b8', .6); far or (_words(m, 'TONIGHT', -4.6, y + 1.45, -6.9, .55, 8, '#a82026'), _words(m, 'LAKE TO FOUNTAIN', 0, y + .55, -6.9, .72, 18, '#22262c'), _words(m, 'SOLD OUT', 5.0, y + 1.45, -6.9, .55, 8, '#a82026'))
    for i in range(0 if far else 44): x = -10.4 + i * 20.8 / 43; [m.box(x, yy, -6.95, .16, .16, .1, '#fff0b8', glow=1) for yy in (y + .1, y + 2.42)]
    for s in (-1, 1):      # the canopy's ends, read by whoever comes along the street
        m.box(s * 10.62, y + .35, -3.6, .06, 1.95, 5.8, '#f3e2b8', glow=.5)
        if not far:
            for t, yy, h, w, c_ in (('STARLING', y + 1.12, .78, 5.2, '#a82026'), ('TONIGHT', y + .5, .42, 3.4, '#22262c')): k = len(m.V); _words(m, t, 0, 0, 0, h, w, c_); [_turn(m, j, s, s * 10.68, yy, -3.6) for j in range(k, len(m.V))]
    bx = -12.4; m.box(bx, 9, -2.1, .9, 19.5, 3.4, '#7c1f24'); m.box(bx, 28.4, -2.1, 1.3, 1.0, 4.0, GOLD, glow=.5); m.box(bx, 8.4, -2.1, 1.3, .8, 4.0, GOLD, glow=.5)
    for i, ch in enumerate('STARLING'):      # the blade: read from both ways along the street
        yy = 25.9 - 2.25 * i
        for s in (-1, 1): k = len(m.V); _words(m, ch, 0, 0, 0, 1.75, 2.4, '#fff2c0', 1); [_turn(m, j, s, bx + s * .5, yy, -2.1) for j in range(k, len(m.V))]
    for i in range(0 if far else 22): yy = 9.4 + i * .88; [m.box(bx + s * .47, yy, -2.1 + e, .1, .17, .17, ['#fff0b8', '#ffb050'][i % 2], glow=1) for s in (-1, 1) for e in (-1.55, 1.55)]
    for x in np.linspace(-7, 7, 5): m.F(x - 1.2, x + 1.2, .1, 3.4, -.86, '#ffcf8a', .85); far or m.box(x, 0, -.9, .1, 3.4, .1, GOLD)
    return m
def _turn(m, j, s, x, y, z): v, n = m.V[j], m.N[j]; m.V[j] = np.array((x, v[1] + y, z + s * v[0])); m.N[j] = np.array((s, 0, 0))
def blade(word, col, back):
    """a neon sign that stands out from a wall, read from both ways along the street"""
    def f(far):
        m = V(131); n = len(word); H = .62 * n + .5; m.box(0, 0, -.72, .3, H, 1.05, back); m.box(0, H, -.72, .4, .14, 1.2, tint(back, 1.4)); m.box(0, .3, -.1, .12, .12, .3, '#2c2c30'); m.box(0, H - .4, -.1, .12, .12, .3, '#2c2c30')
        for s in (-1, 1):
            X = s * .158; q = lambda z0, z1, y0, y1: m.quad(*(((X, y0, z1), (X, y0, z0), (X, y1, z0), (X, y1, z1)) if s > 0 else ((X, y0, z0), (X, y0, z1), (X, y1, z1), (X, y1, z0))), col, 1)
            for a in ((-1.2, -1.15, .06, H - .06), (-.29, -.24, .06, H - .06), (-1.2, -.24, .06, .11), (-1.2, -.24, H - .11, H - .06)): q(*a)
            for i, ch in enumerate(word):
                yy = H - .72 - .62 * i
                if far: q(-.95, -.5, yy, yy + .42)
                else: k = len(m.V); _words(m, ch, 0, 0, 0, .56, .9, tint(col, 1.15), 1); [_turn(m, j, s, s * .165, yy, -.72) for j in range(k, len(m.V))]
        return m
    return f
def painted(kind):
    """an old advertisement painted on a side wall, its colours gone soft: our own words and pictures"""
    def f(far):
        m = V(140 + kind); W, H = 12.4, 10.2; bg, ink, hot = (('#24506a', '#f2e4c4', '#e8a04a'), ('#8a3428', '#f2e0bc', '#e2b04a'), ('#e6d6b0', '#2c3a4a', '#b8442e'), ('#2f6a60', '#f4e8cc', '#e88a4a'))[kind]
        F = lambda x0, x1, y0, y1, c, z=0, g=.1: m.F(x0, x1, y0, y1, z, c, g)
        F(-W / 2, W / 2, 0, H, tint(ink, .94)); F(-W / 2 + .28, W / 2 - .28, .28, H - .28, bg, -.02)
        disc = lambda x, y, r, c, z, a0=0, a1=math.tau, n=18: m.poly([(x, y)] + [(x + r * math.cos(a0 + (a1 - a0) * i / n), y + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)], z, c, .12)
        T = lambda t, x, y, h, w, c: _words(m, t, x, y, -.08, h, w, c, .12)
        if kind == 0:
            for i in range(9): a = math.pi * (i + .5) / 9; m.poly([(0, 3.2), (6.6 * math.cos(a - .07), 3.2 + 6.4 * math.sin(a - .07)), (6.6 * math.cos(a + .07), 3.2 + 6.4 * math.sin(a + .07))], -.03, '#3a6a80', .1)
            disc(0, 3.2, 2.3, hot, -.05, 0, math.pi); F(-W / 2 + .28, W / 2 - .28, 2.5, 3.2, '#17384c', -.06); T('LAKE TO', 0, 7.2, 1.5, 9, ink); T('FOUNTAIN', 0, .75, 1.4, 10.4, ink)
        elif kind == 1: disc(0, 4.9, 1.9, ink, -.05, 0, math.pi); F(-1.9, 1.9, 3.9, 4.9, ink, -.05); F(-3.4, 3.4, 3.5, 3.95, ink, -.05); F(-1.92, 1.92, 4.0, 4.55, hot, -.07); T('HATS', 0, 7.4, 1.8, 9, ink); T('FOR WINDY DAYS', 0, 1.3, 1.1, 10.4, hot)
        elif kind == 2:
            for i in range(14): F(-5.0 + i * .72, -5.0 + i * .72 + .66, 3.1, 6.3, '#fbf6e8', -.05); i % 7 in (2, 6) or F(-5.0 + i * .72 + .48, -5.0 + i * .72 + .9, 4.4, 6.3, '#22262c', -.07)
            T('PIANOS', 0, 7.2, 1.8, 10, hot); T('OLD AND NEW', 0, 1.1, 1.2, 9.6, ink)
        else:
            disc(2.6, 6.4, 1.5, hot, -.05); [m.poly([(-W / 2 + .28 + 2.37 * i, 2.9), (-W / 2 + .28 + 2.37 * i + 1.18, 3.5), (-W / 2 + .28 + 2.37 * (i + 1), 2.9), (-W / 2 + .28 + 2.37 * (i + 1), 2.3), (-W / 2 + .28 + 2.37 * i, 2.3)], -.05, '#8ac4b4', .1) for i in range(5)]
            m.poly([(-3.4, 3.7), (-1.0, 3.7), (-1.0, 8.6)], -.06, ink, .12); m.poly([(-.7, 3.7), (1.0, 3.7), (-.7, 7.6)], -.06, ink, .12); m.poly([(-3.8, 3.5), (1.4, 3.5), (.7, 2.7), (-3.0, 2.7)], -.08, '#7a3a2a', .1); T('SET SAIL', 0, .7, 1.4, 9.0, ink)
        return m
    return f
for i in range(4): thing(f'gs_{i}', 12.4, .2, 900)(painted(i))
BLADES = [('JAZZ', '#ff5a7a', '#2a1c30'), ('HATS', '#5ad0e0', '#1c2a38'), ('DANCE', '#ffb040', '#3a1c1c'), ('PIES', '#ff8a5a', '#24301f'), ('BOOKS', '#9ae07a', '#1c3028'), ('SOUP', '#ffd060', '#3a2418')]
for i, b in enumerate(BLADES): thing(f'sn_{i}', reach=700, glow=[7, b[1], .9, 2.2])(blade(*b))
thing('sg_theatre', 30, 40, 1400, glow=[18, '#ffce8a', 1, 4])(theatre)


def planetarium(far):
    """the first house of its kind: twelve sides of rainbow granite in three steps, a copper dome"""
    m = V(104); c = '#b89a86'; n = 12
    for r, y0, y1 in ((24, -1, 7), (20, 7, 13), (16.5, 13, 18)): m.lathe(0, y0, 0, [(r, 0), (r, y1 - y0 - .8), (r + .5, y1 - y0 - .7), (r + .5, y1 - y0), (r - 4, y1 - y0)], n, c)
    dome(m, 0, 18, 0, 15.6, far, h=11.5, col='#6f9a86', ribs=24, lantern=False, cross_=False); m.lathe(0, 29, 0, [(1.2, 0), (1.2, 1.4), (.1, 2.6)], 8, GOLD)
    for i in range(n):
        a = (i + .5) / n * 6.28318; d = np.array((math.cos(a), 0, math.sin(a))); t = np.array((-d[2], 0, d[0]))
        for r, y0, y1, w in ((24, 1.2, 5.2, 1.6), (20, 8.4, 11.4, 1.3)): q = d * (r * math.cos(math.pi / n) + .06); m.quad(q - t * w + (0, y0, 0), q + t * w + (0, y0, 0), q + t * w + (0, y1, 0), q - t * w + (0, y1, 0), '#ffd9a0', .5, both=True)
    for i in range(6): m.box(0, 1.6 - .3 * i, -24 - .5 * i, 16, .3, 1.2, LIME)
    m.box(0, 0, -23.6, 13, 9.5, 3, tint(c, 1.06)); [m.F(x - 1.2, x + 1.2, 1.7, 7, -25.14, '#ffd9a0', .6) for x in (-3.6, 0, 3.6)]
    return m
thing('sg_planetarium', 0, 0, 5000)(planetarium)
def mart(far):
    """the great block by the river: a storehouse as big as a town, limestone, low towers at its corners"""
    m = V(105); c = '#ddd2bc'; stage(m, -88, 88, 0, 60, 0, 52, 4.4, 4.1, .34, c, far, .7); stage(m, -80, 80, 6, 54, 52, 64, 4.4, 4.1, .34, c, far, .5); stage(m, -26, 26, 4, 34, 64, 92, 4.2, 4.1, .4, c, far, .7); m.box(0, 92, 19, 30, 6, 22, c); m.lathe(0, 98, 19, [(15, 0), (.4, 7)], 4, '#7d8a86')
    for s in (-1, 1): stage(m, s * 88 - 9, s * 88 + 9, -1, 17, 0, 60, 4.4, 4.1, .34, c, far, .7); m.box(s * 88, 60, 8, 15, 4, 15, c); stage(m, s * 88 - 9, s * 88 + 9, 43, 61, 0, 60, 4.4, 4.1, .34, c, far, .7)
    for i in range(20): x = -80 + 8.42 * i; far or m.F(x - 2.6, x + 2.6, .5, 6.8, -.4, '#ffd09a', .5)
    m.box(0, 8, 30, 180, .9, 63, tint(c, .92)); return m
thing('sg_mart', 196, 62, 5000)(mart)
def museum(far):
    """a museum of 1893: a long stone front, three arches, steps, two bronze lions gone green"""
    m = V(106); c = '#d9cfb8'; m.box(0, 0, 22, 96, 15, 40, c); m.box(0, 14.4, 22, 98, 1.2, 42, tint(c, 1.06)); m.box(0, 15.6, 24, 60, 4, 28, tint(c, .97)); m.box(0, 0, 0, 30, 18, 6, tint(c, 1.03)); m.box(0, 17.8, 0, 32, 1.4, 8, c)
    for x in (-9, 0, 9): window(m, x, 2.2, 9, 5.4, far, 'r', .8, z=-3.05, frame=tint(c, 1.08), o=.6)
    for x in [s * (19 + 5.6 * i) for s in (-1, 1) for i in range(5)]: pane(m, x - 1.7, x + 1.7, 2.6, 7.2, 1.98, .5, far, tint(c, 1.08), 1); m.F(x - 2, x + 2, 9, 12.4, 1.93, tint(c, .88))
    for i in range(9): m.box(0, 2.0 - .25 * i, -3.4 - .55 * i, 34, .25, 1.1, LIME)
    for s in (-1, 1): m.box(s * 21, 0, -4.6, 3.4, 2.5, 6.4, LIME); _lion(m, s * 21, 2.5, -4.6, far)
    ys = [2.6, 8.6]; [flank_z(m, s, 2, 40, 48, ys, 3.6, 6, .4) for s in (-1, 1)]; rear(m, 96, 42, ys, 3.4, 14, .3); u = tint(c, .72); [m.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), u, both=True) for x0, x1, y, z0, z1 in ((-49, 49, 14.38, 1, 43), (-16, 16, 17.78, -4, 4))]; m.box(0, 13.4, 22, 97, 1.0, 41, tint(c, 1.02)); m.flood(.16, 26); return m
def _lion(m, x, y, z, far):
    c, d = '#5f8a78', '#4f7566'; m.lathe(x, y + 1.55, z + 1.9, [(.05, 0), (.62, .3), (.74, 1.4), (.62, 2.5), (.75, 3.3), (.6, 3.9), (.1, 4.2)], 6 if far else 11, c, axis=(0, .06, -1)); m.ball(x, y + 2.35, z - 2.1, .95, d, 7 if far else 12); m.ball(x, y + 2.45, z - 2.65, .62, c, 7 if far else 10); m.box(x, y + 2.05, z - 3.2, .5, .42, .5, c)
    [m.lathe(x + a, y, z + b, [(.27, 0), (.22, .3), (.2, .9), (.34, 1.7)], 5 if far else 8, c) for a in (-.42, .42) for b in (-1.7, 1.4)]; far or (m.rod((x, y + 1.8, z + 2.2), (x + .2, y + .9, z + 3.1), .12, .08, 5, c), m.ball(x + .2, y + .8, z + 3.1, .2, d, 6), [m.ball(x + s * .5, y + 3.05, z - 2.3, .17, c, 6) for s in (-1, 1)])
thing('sg_museum', 98, 44, 1800)(museum)
def fountain(far):
    """Buckingham Fountain: three basins of pink marble one over the other in a great pool, sea horses in bronze"""
    m = V(107); c, d = '#dcb8a4', '#c9a290'; n = 24 if far else 56
    m.lathe(0, 0, 0, [(44, 0), (44, .9), (43.7, 1.0), (43.0, 1.0), (42.8, .55)], n, c); m.lathe(0, .5, 0, [(42.8, 0), (.01, 0)], n, '#2f6f80', .10, .9)
    for r, y, w in ((15.8, 4.2, 1.2), (9.2, 7.0, 1.0), (4.0, 10.2, .8)):
        m.lathe(0, 0, 0, [(r * .42, y - 3.8 if y > 4.5 else .3), (r * .36, y - 2), (r * .55, y - 1.1), (r * .95, y - .3), (r, y + .1), (r, y + .5), (r - .6, y + .5), (r - .8, y + .15)], n // 2, c); m.lathe(0, y + .22, 0, [(r - .8, 0), (.01, 0)], n // 2, '#7fd0dc', .55, .6)
        if not far: [m.ball((r + .05) * math.cos(a), y + .1, (r + .05) * math.sin(a), .34, d, 6) for a in np.linspace(0, 6.283, 17)[:-1]]
    for i in range(4):      # a pair of sea horses for each quarter
        for e in (-.16, .16):
            a = i * math.pi / 2 + math.pi / 4 + e; x, z = 26 * math.cos(a), 26 * math.sin(a); u = np.array((math.cos(a), 0, math.sin(a))); g = '#5f8a78'
            m.lathe(x, .5, z, [(1.0, 0), (1.1, 1.0), (.8, 2.2), (.55, 3.4), (.62, 3.9)], 6 if far else 9, g); q = np.array((x, 4.6, z)) + u * .5; m.lathe(*q, [(.5, -.6), (.42, .3), (.2, 1.3), (.05, 1.4)], 5 if far else 8, g, axis=(u[0], -.25, u[2])); far or [m.quad(np.array((x, .8, z)) - u * k * 1.2, np.array((x, 2.0, z)) - u * k * 1.2, np.array((x, 1.6, z)) - u * (k + 1) * 1.2, np.array((x, .6, z)) - u * (k + 1) * 1.2, g, both=True) for k in range(3)]
    for i in range(12 if far else 36): a = i / (12 if far else 36) * 6.283; m.ball(41.6 * math.cos(a), .6, 41.6 * math.sin(a), .22, ['#ff8aa8', '#8ad8ff', '#ffd27a', '#a0f0b0'][i % 4], 5, glow=1)
    return m
thing('sg_fountain', 0, 0, 2600, glow=[56, '#ffc8b0', .7, 3])(fountain)


# ---- the lake
def umbrella(a, b):
    def f(far):
        m = V(150); m.rod((0, 0, 0), (.12, 2.1, 0), .035, .03, 5, '#e8e0d0'); n = 10
        for i in range(n):
            p, q = [(1.25 * math.cos(t), 1.75, 1.25 * math.sin(t)) for t in (i * math.tau / n, (i + 1) * math.tau / n)]; m.quad(p, q, (.12, 2.32, 0), (.12, 2.32, 0), a if i % 2 else b, .05, both=True)
        m.box(.9, .05, .7, .8, .05, 1.8, a); far or m.box(-1.0, .04, .3, .85, .04, 1.8, b); return m
    return f
for i, (a, b) in enumerate((('#c8463a', '#f6f0e0'), ('#22668a', '#f6f0e0'), ('#e2a63c', '#f6f0e0'))): thing(f'bh_umb{i}', reach=900)(umbrella(a, b))
def wheel(far):
    m = V(110); r = 24; n = 20; c = '#c8463a'
    for z in (-1.6, 1.6): m.ring(0, 0, z, r, .55, 20 if far else 60, c, sides=4); far or m.ring(0, 0, z, r * .86, .16, 40, c, sides=4)
    for i in range(n):
        a = i / n * 6.283; x, y = math.cos(a), math.sin(a); far and i % 2 or [m.rod((0, 0, z), (r * x, r * y, z), .2, .16, 4, '#8a4a44') for z in (-1.6, 1.6)]; m.ball(r * .5 * x, r * .5 * y, -1.8, .3, ['#ffd27a', '#7ad0ff', '#ff8aa0'][i % 3], 5, glow=1); m.ball((r + .5) * x, (r + .5) * y, 0, .42, ['#ffe0a0', '#ff9a6a'][i % 2], 5, glow=1); m.lathe((r + 1.2) * x, (r + 1.2) * y - 1.6, 0, [(.2, 2.3), (1.15, 1.9), (1.25, .5), (.9, 0)], 6 if far else 9, ['#c8463a', '#2f6fa0', '#e2b04a', '#3f8a6a'][i % 4])
    m.lathe(0, 0, -2.4, [(1.3, 0), (1.3, 4.8)], 8 if far else 14, '#c8463a', axis=(0, 0, 1)); return m
thing('lk_wheel', reach=4500)(wheel)
def wheelfoot(far): m = V(111); [m.rod((s * 11, 0, z * 1.7), (0, 27, z), .5, .38, 5 if far else 8, '#e9eef0') for s in (-1, 1) for z in (-2.8, 2.8)]; m.box(0, 0, 0, 26, 1.0, 9, '#b8b2a4'); return m
thing('lk_wheelfoot', reach=4500)(wheelfoot)
def pierhead(far):
    """the old brick house at the root of the pier: two towers, an arcade between them"""
    m = V(112); c = '#a85a44'; m.box(0, 0, 14, 46, 13, 26, c); m.box(0, 13, 14, 48, .9, 28, LIME); [window(m, x, .6, 5.5, 4.6, far, 'r', .7, z=-.1, frame=LIME, o=.4) for x in (-14, -7, 0, 7, 14)] if not far else m.F(-17, 17, .6, 8, 0.9, '#ffd09a', .6)
    for s in (-1, 1): m.box(s * 21, 0, 4, 9, 32, 9, c); m.box(s * 21, 31.5, 4, 10.4, 1.2, 10.4, LIME); m.lathe(s * 21, 32.7, 4, [(6.6, 0), (.3, 8.5)], 4, '#5f8a78'); [m.F(s * 21 - 1.2, s * 21 + 1.2, y, y + 3.6, -.58, '#ffd9a0', .6) for y in (8, 15, 22)]; m.quad((s * 25.56, 8, 6), (s * 25.56, 8, 2), (s * 25.56, 26, 2), (s * 25.56, 26, 6), '#ffd9a0', .4, both=True)
    m.box(0, 0, 15, 45.4, 1.2, 28.4, LIME2); return m
thing('lk_pierhead', 0, 0, 3000)(pierhead)
def pierhall(far):
    """a long shed on the pier, all lamps along its eaves"""
    m = V(113); L = 90; m.box(0, 0, 0, L, 7, 26, '#c98a6a'); m.poly([(-13, 7), (13, 7), (0, 13)], 0, '#8a9a94') if False else None
    for s in (-1, 1): m.quad(*[(L / 2, 7, s * 13.6), (-L / 2, 7, s * 13.6), (-L / 2, 12.4, 0), (L / 2, 12.4, 0)][::1 if s < 0 else -1], '#5f8a78')
    for x in (-L / 2, L / 2): m.add([(x, 7, -13), (x, 7, 13), (x, 12.4, 0)], [(math.copysign(1, x), 0, 0)] * 3, rgb('#c98a6a'), [0, 1, 2] if x < 0 else [0, 2, 1])
    n = 8 if far else 18
    for i in range(n):
        x = -L / 2 + L * (i + .5) / n; w = L / n * .34
        for z, s in ((-13.05, -1), (13.05, 1)): A = [(x + w, 1, z), (x - w, 1, z), (x - w, 5.4, z), (x + w, 5.4, z)]; m.quad(*(A if s < 0 else [A[1], A[0], A[3], A[2]]), '#ffcf94', .6); m.ball(x, 7.1, z * 1.05, .22, '#ffe6b0', 5, glow=1)
    return m
thing('lk_pierhall', 0, 0, 3000)(pierhall)
def pierdome(far): m = V(114); m.box(0, 0, 0, 34, 9, 34, '#b8705a'); m.lathe(0, 9, 0, [(17, 0), (17, 2), (15.5, 7), (11, 12.5), (5, 16), (.2, 17)], 10 if far else 24, '#5f8a78'); [m.box(s * 15, 0, -15, 7, 20, 7, '#a85a44') or m.lathe(s * 15, 20, -15, [(5, 0), (.2, 6)], 4, '#5f8a78') for s in (-1, 1)]; [m.F(x - 2, x + 2, 1, 7, -17.1, '#ffd09a', .6) for x in (-7, 0, 7)]; return m
thing('lk_pierdome', 0, 0, 3000)(pierdome)
def light(far):
    m = V(115); c = '#f4f1ea'; m.lathe(0, 0, 0, [(9, 0), (9, 3), (8.4, 3.2)], 10, LIME2); m.box(0, 3, 0, 9, 6, 7, c); m.quad((5, 9, -4), (-5, 9, -4), (-5, 12, 0), (5, 12, 0), '#a03a30', both=True); m.quad((-5, 9, 4), (5, 9, 4), (5, 12, 0), (-5, 12, 0), '#a03a30', both=True); m.lathe(6, 3, 0, [(3.1, 0), (2.4, 16), (3.0, 16.4), (3.0, 17)], 9 if far else 18, c); m.lathe(6, 20, 0, [(1.5, 0), (1.5, 2.6)], 8, '#fff2c4', 1); m.lathe(6, 22.6, 0, [(2.1, 0), (.1, 1.8)], 8 if far else 14, '#a03a30'); [m.F(x - .5, x + .5, 5, 7, -3.56, '#ffd9a0', .7) for x in (-2.4, 0)]; return m
thing('lk_light', reach=3500)(light)
def beachhouse(far):
    """a bathing house like a lake steamer: white decks, blue funnels, portholes, flags"""
    m = V(116); c, b = '#f3f0e6', '#2f6f96'; m.box(0, 0, 0, 52, 4.2, 14, c); m.box(-1, 4.2, 0, 44, 3.6, 11, c); m.box(-4, 7.8, 0, 22, 3, 8, c); m.box(0, 4.1, 0, 53, .3, 15, b); m.box(-1, 7.7, 0, 45, .3, 12, b)
    for x in (-10, 0): m.lathe(x, 10.8, 0, [(1.7, 0), (1.6, 6)], 8 if far else 16, '#c8463a'); m.lathe(x, 15.4, 0, [(1.72, 0), (1.72, .9)], 8 if far else 16, c)
    n = 6 if far else 15
    for i in range(n):
        x = -24 + 48 * (i + .5) / n
        for z in (-7.06, 7.06): m.lathe(x, 2.3, z, [(.75, 0), (.01, .05)], 8, '#ffdca0', .6, axis=(0, 0, math.copysign(1, z))); abs(x) < 21 and m.lathe(x, 6.1, z * .79, [(.6, 0), (.01, .05)], 8, '#ffdca0', .6, axis=(0, 0, math.copysign(1, z)))
    for y, w, d in ((4.4, 52, 14.4), (8, 44, 11.4)): [m.box(0, y + .9, s * d / 2, w, .07, .07, '#8a949a') for s in (-1, 1)]; far or [m.box(x, y, s * d / 2, .07, .95, .07, '#8a949a') for s in (-1, 1) for x in np.arange(-w / 2, w / 2 + .1, 2)]
    m.rod((22, 4, 0), (22, 17, 0), .14, .08, 5, c); m.quad((22, 15, 0), (25.4, 14.6, .3), (25.4, 16.4, .3), (22, 16.8, 0), '#c8463a', both=True); return m
thing('lk_beachhouse', reach=2200)(beachhouse)
def sail(cols, k=1):
    def f(far):
        m = V(117); hull(m, 8.5 * k, 2.5 * k, 1.1 * k, '#f4f1ea', cols[2]); m.rod((0, .9 * k, -.6 * k), (0, 12.6 * k, -.4 * k), .09 * k, .05 * k, 5, '#d8d4c8')
        for pts, c in (([(0, 1.9 * k, -.3 * k), (0, 1.8 * k, 3.9 * k), (0, 12.2 * k, -.2 * k)], cols[0]), ([(0, 1.4 * k, -4.0 * k), (0, 1.7 * k, -.9 * k), (0, 10.4 * k, -.7 * k)], cols[1])):
            a, b, t = (np.array(p) for p in pts); n = 3 if far else 7; bow = lambda u, v: np.array((.95 * k * math.sin(math.pi * u) * (1 - v) ** .7, 0, 0)); G_ = [[a + (b - a) * u * (1 - v) + (t - a) * v + bow(u, v) for u in np.linspace(0, 1, n)] for v in np.linspace(0, .985, n)]
            for i in range(n - 1):
                for j in range(n - 1): m.quad(G_[i][j], G_[i][j + 1], G_[i + 1][j + 1], G_[i + 1][j], tint(c, .95 + .1 * (i % 2)), both=True)
        return m
    return f
def hull(m, L, B, H, col, band=None, deck='#b98a5a'):
    """a boat's body: its bow at -z, the water at y 0"""
    Z = np.linspace(-1, 1, 11); w = lambda t: max(.02, (1 - max(0, -t) ** 2.2) * (1 - .32 * max(0, t) ** 2)); S = [[np.array((s * B / 2 * w(t) * q, y * H - .35 * (1 - y) * 0 + (H * .28 * max(0, -t) ** 2 if y > .5 else 0), t * L / 2 * (1 - (.06 if y < .5 and t < 0 else 0)))) for y, q in ((-.3, .55), (.35, .9), (1, 1))] for t in Z for s in (1,)]
    for a, b in zip(S, S[1:]):
        for i in (0, 1):
            c = col if i or not band else band; m.quad(a[i], a[i + 1], b[i + 1], b[i], c, 0, .3); q = [p * (-1, 1, 1) for p in (a[i], b[i], b[i + 1], a[i + 1])]; m.quad(*q, c, 0, .3)
        m.quad(a[2] - (0, .12, 0), a[2] * (-1, 1, 1) - (0, .12, 0), b[2] * (-1, 1, 1) - (0, .12, 0), b[2] - (0, .12, 0), deck, both=False)
    e = S[-1]; m.quad(e[0], e[2], e[2] * (-1, 1, 1), e[0] * (-1, 1, 1), col)
for n, c in (('a', ('#fbf7ee', '#fbf7ee', '#c8463a')), ('b', ('#fbf7ee', '#e2603a', '#22466a')), ('c', ('#fff4dc', '#2f6f96', '#2f4a42')), ('d', ('#f8e8c4', '#fbf7ee', '#8a2f2a'))): thing(f'bt_sail{n}', reach=2600)(sail(c, 1.25))
def tall(far):
    """a two-masted sailing ship, lamps strung from bow to masthead to stern"""
    m = V(118); L = 30; hull(m, L, 7, 2.6, '#2b3338', '#7a2f28'); m.rod((0, 3, -14), (0, 5.4, -21), .2, .1, 6, '#8a6a48')
    M_ = [(-4.6, 26), (5.2, 24)]; [m.rod((0, 2.2, z), (0, h, z), .28, .12, 5 if far else 8, '#8a6a48') for z, h in M_]
    for z, h in M_:      # sails half furled, warm in the light
        a, b, t, q = (0, 4.0, z + .4), (0, 3.8, z + 8.4), (0, h * .84, z + 5.0), (0, h * .70, z + .4); m.quad(a, b, t, q, '#f2dfba', both=True); m.rod((0, 3.8, z), (0, 3.6, z + 9), .13, .1, 5, '#8a6a48'); m.rod((0, h * .70, z), (0, h * .86, z + 5.4), .11, .08, 5, '#8a6a48')
    m.quad((0, 4.2, -19), (0, 3.6, -6), (0, 21, -4.8), (0, 20.6, -5.0), '#f6e6c8', both=True); m.box(0, 2.4, 8.4, 4, 1.7, 6, '#8a5a3a'); [m.quad((s * 2.03, 2.8, 6 + e), (s * 2.03, 2.8, 7.2 + e), (s * 2.03, 3.6, 7.2 + e), (s * 2.03, 3.6, 6 + e), '#ffd9a0', .9, both=True) for s in (-1, 1) for e in (0, 2, 4)]
    W_ = [(0, 5.4, -21), (0, 26, -4.6), (0, 24, 5.2), (0, 5, 15)]
    for a, b in zip(W_, W_[1:]): a, b = np.array(a, float), np.array(b, float); n = max(3, int(np.linalg.norm(b - a) / (2.6 if far else 1.3))); [m.ball(*(a + (b - a) * i / n - (0, .5 * math.sin(math.pi * i / n), 0)), .17, '#ffe2a0', 4, glow=1) for i in range(n + 1)]
    return m
thing('bt_tall', reach=2600)(tall)
def tour(far):
    """a flat excursion boat, open upper deck, lamps along its rails"""
    m = V(119); hull(m, 24, 6, 1.5, '#f4f1ea', '#22466a'); m.box(0, 1.5, 1, 4.9, 2.3, 17, '#f4f1ea'); [m.quad((s * 2.48, 2.0, -7), (s * 2.48, 2.0, 9), (s * 2.48, 3.3, 9), (s * 2.48, 3.3, -7), '#ffd39a', .75, both=True) for s in (-1, 1)]; m.box(0, 3.8, 1, 5.3, .16, 18, '#22466a'); m.box(0, 3.95, -6, 2.6, 1.7, 2.2, '#f4f1ea')
    for s in (-1, 1): m.box(s * 2.55, 4.8, 2, .07, .07, 15.6, '#c9ced1'); [m.ball(s * 2.55, 4.95, z, .14, '#ffe2a0', 4, glow=1) for z in np.linspace(-5, 9.6, 6 if far else 13)]
    if not far:
        for i in range(24): x = [-1.7, -.6, .6, 1.7][i % 4]; z = -3 + 2 * (i // 4); c = ['#c8463a', '#2f6f96', '#e2b04a', '#f4f1ea', '#4f7a5a'][m.R.integers(5)]; m.lathe(x, 3.95, z, [(.24, 0), (.27, .5), (.16, .85)], 6, c); m.ball(x, 4.98, z, .14, ['#e2b088', '#8a5634', '#f0c8a4'][m.R.integers(3)], 6)
    return m
thing('bt_tour', reach=1800)(tour)
def eight(far):
    """a rowing eight with its cox"""
    m = V(120); hull(m, 18, .62, .34, '#8a2f2a', deck='#f0e2c0')
    for i in range(8):
        z = -5.6 + 1.45 * i; m.lathe(0, .28, z, [(.2, 0), (.23, .38), (.12, .62)], 6, '#f4f1ea'); m.ball(0, 1.06, z, .13, '#c98f63', 6); s = 1 if i % 2 else -1; m.rod((s * .2, .72, z + .25), (s * 3.7, .12, z + .7), .03, .03, 4, '#e8dcc0'); m.quad((s * 3.3, .06, z + .64), (s * 4.0, .06, z + .76), (s * 4.0, .30, z + .76), (s * 3.3, .30, z + .64), '#c8463a', both=True); m.rod((0, .6, z), (s * .5, .72, z + .28), .05, .05, 4, '#c98f63')
    m.lathe(0, .3, 6.6, [(.18, 0), (.2, .34), (.1, .55)], 6, '#22466a'); m.ball(0, 1.0, 6.6, .13, '#e2b088', 6); return m
thing('bt_eight', reach=420)(eight)


# ---- the leaves of the bridges: they hinge at the origin and reach out along -z; the ride's road lies on one of them
def leaf(L, W, road_, col='#7a4636', deep=3.4):
    def f(far):
        m = V(121); w = W / 2; m.quad((-w, .16, 2), (w, .16, 2), (w, .16, -L), (-w, .16, -L), '#4c4a50'); m.quad((w, -.5, 2), (-w, -.5, 2), (-w, -.5, -L), (w, -.5, -L), '#4a342a')
        m.F(-w, w, -.5, .16, -L, tint(col, 1.2))
        for z in np.arange(-3, -L + 1, -3.1): m.quad((-w + 2.7, .172, z), (w - 2.7, .172, z), (w - 2.7, .172, z - .16), (-w + 2.7, .172, z - .16), '#6a6870')      # steel ribs across the deck: it reads as a road when it stands on end
        if road_:      # the chapter's band along both kerbs, as on the road before and after it
            for s in (-1, 1):
                for e, w_, c_ in ((3.55, .15, '#e2582c'), (3.33, .035, '#efe6d2'), (3.77, .035, '#efe6d2')): m.quad((s * (w - e) - w_, .176, 1), (s * (w - e) + w_, .176, 1), (s * (w - e) + w_, .176, -L + .3), (s * (w - e) - w_, .176, -L + .3), c_)
        for x in (-.25, .25): m.quad((x - .07, .175, 1), (x + .07, .175, 1), (x + .07, .175, -L + .5), (x - .07, .175, -L + .5), '#e2b04a')
        for s in (-1, 1):
            x = s * (w + .5); m.box(s * (w - 1.3), .16, -L / 2 + 1, 2.6, .16, L + 2, '#96938c'); m.box(s * (w - 2.66), .16, -L / 2 + 1, .14, .2, L + 2, '#d6d2c6'); m.box(x, -.3, -L / 2 + 1, .5, .7, L + 2, col); H = lambda t: 1.0 + deep * (1 - t) ** 1.5; n = 5 if far else 9
            for i in range(n):
                a, b = i / n, (i + 1) / n; z0, z1 = 1 - a * (L + 1), 1 - b * (L + 1); m.quad((x, .4 + H(a) - .4, z0), (x, .4 + H(a), z0), (x, .4 + H(b), z1), (x, .4 + H(b) - .4, z1), col, both=True); m.quad((x - .25, .4 + H(a), z0), (x - .25, .4 + H(b), z1), (x + .25, .4 + H(b), z1), (x + .25, .4 + H(a), z0), tint(col, 1.1), both=True); m.box(x, .3, z0, .34, H(a), .34, col)
                far or m.quad((x, .4, z0), (x, .8, z0), (x, .4 + H(b), z1), (x, H(b), z1), tint(col, 1.06), both=True)
                m.ball(x, .7 + H(b), z1, .2, '#ffe2a0', 5, glow=1); [m.box(x + .1 * s, .55 + H(a) + (H(b) - H(a)) * q, z0 + (z1 - z0) * q, .16, .16, .16, '#ffb060', glow=1) for q in ((.33, .66) if not far else (.5,))]
            for z in np.linspace(-1, -L + 1, 4 if far else 8): m.box(0, -1.2, z, W, .7, .4, col)
        return m
    return f
thing('br_leaf', reach=2200)(leaf(41.2, 15, False)); thing('br_home', reach=2200)(leaf(50.05, 14.5, True, deep=4.2))
def pierhouse(far):
    """a bridge keeper's tower, stone below, copper above, a lit room all round"""
    m = V(122); m.box(0, -12, 0, 6.4, 13, 6.4, LIME2); m.box(0, 1, 0, 5.6, 5.4, 5.6, LIME); m.box(0, 3.1, 0, 5.72, 2.4, 3.6, '#d8a052', glow=.34); m.box(0, 3.1, 0, 3.6, 2.4, 5.72, '#d8a052', glow=.34); m.box(0, 6.4, 0, 6.6, .45, 6.6, LIME); m.lathe(0, 6.85, 0, [(4.6, 0), (3.6, 1.7), (1.2, 3.0), (.1, 4.4)], 4, '#6f9a86'); return m
thing('br_house', reach=1800, glow=[12, '#ffcf94', .8, 4])(pierhouse)


# ---- the skyline: towers of our own, each a plain body with windows, a crown of its own. No real one is meant
SKY = ['#c9b79a', '#a9b4bb', '#8f9ea8', '#d6cab2', '#b08a70', '#9aa39a', '#c4c8c8', '#a08c80']
def slab(W, D, H, seed, col, kind, bay=5.2, p=.42):
    def f(far):
        m = V(seed); fh = 4.0; z0, z1 = 0, D; S = lambda x0, x1, a, b, y0, y1, pier=.6: stage(m, x0, x1, a, b, y0, y1, bay, fh, p, col, far, pier, glass='#46586a')
        m.box(0, -3, D / 2, W, 3.2, D, LIME2)
        if kind == 'steps':
            for r, a, b in ((1, 0, .45), (.82, .45, .7), (.62, .7, .88), (.4, .88, 1)): S(-W / 2 * r, W / 2 * r, D / 2 - D / 2 * r, D / 2 + D / 2 * r, H * a, H * b)
            m.lathe(0, H, D / 2, [(W * .2, 0), (.2, W * .5)], 4, '#6f9a86')
        elif kind == 'fin': S(-W / 2, W / 2, 0, D, 0, H); [m.box(x, H, D / 2, 1.2, 12, D * .8, tint(col, 1.1)) for x in np.linspace(-W / 2 + 1, W / 2 - 1, 5)]; m.box(0, H + 2, D / 2, W - 3, 5, D * .6, '#ffd9a0', glow=.6)
        elif kind == 'twin': S(-W / 2, -W * .08, 0, D, 0, H); S(W * .08, W / 2, 0, D, 0, H * .86); S(-W * .1, W * .1, D * .2, D * .8, 0, H * .7, 0); m.rod((-W * .29, H, D / 2), (-W * .29, H + 26, D / 2), .7, .15, 5, '#c9ced1')
        elif kind == 'dome': S(-W / 2, W / 2, 0, D, 0, H * .86); S(-W * .3, W * .3, D * .2, D * .8, H * .86, H * .95, .4); dome(m, 0, H * .95, D / 2, W * .27, far, h=W * .3, col='#b98a4a', ribs=8, cross_=False); [m.lathe(a * W * .42, H * .86, D / 2 + b * D * .42, [(2.4, 0), (2.4, 6), (.1, 10)], 6, tint(col, 1.05)) for a in (-1, 1) for b in (-1, 1)]
        elif kind == 'slope': S(-W / 2, W / 2, 0, D, 0, H * .86); a = H * .86 + .7; m.add([(-W / 2, a, 0), (W / 2, a, 0), (W / 2, a, D), (-W / 2, a, D), (-W / 2, H, D), (W / 2, H, D)], [(0, 1, -.5)] * 6, rgb('#d8dcd8'), [0, 4, 1, 1, 4, 5, 1, 5, 2, 0, 3, 4, 2, 5, 4, 2, 4, 3], 0, .5)
        elif kind == 'round': n = 10 if far else 20; m.lathe(0, 0, D / 2, [(W / 2, 0), (W / 2, H)], n, col); [m.lathe(0, y, D / 2, [(W / 2 + .1, .8), (W / 2 + .1, 3.0)], n, tint(GLOWW, .8) if m.R.random() < p * .8 else '#46586a', .4 if m.R.random() < p else 0) for y in np.arange(4, H - 5, fh * (3 if far else 1))]; m.lathe(0, H, D / 2, [(W / 2 + .4, 0), (W / 2 + .4, 1), (W * .3, 1.2), (W * .3, 7), (.1, 7.5)], n, tint(col, 1.1))
        else:      # an office block of the old kind: two setbacks, a cornice, a copper roof, a water tank
            S(-W / 2, W / 2, 0, D, 0, H * .72); S(-W * .38, W * .38, D * .12, D * .88, H * .72, H * .92); S(-W * .24, W * .24, D * .25, D * .75, H * .92, H)
            for r, y in ((1, H * .72), (.76, H * .92), (.48, H)): m.box(0, y - 1.4, D / 2, W * r + 2, 1.4, D * (r if r < 1 else 1) + 2, tint(col, 1.12))
            m.lathe(0, H, D / 2, [(W * .32, 0), (W * .1, H * .06), (.2, H * .1)], 4, '#6f9a86')
        return m
    return f
def quarter(seed, tall=1):
    """a whole block of the city seen from afar: a dozen plain houses round a yard, their windows a few lit bands"""
    def f(far):
        m = V(seed); R = m.R; W, D = 98, 74; C = ['#9c5a48', '#b08468', '#8c4c40', '#c4b49a', '#a8765c', '#d2c6ae', '#7e5a4c']
        for i in range(5):
            for z in (0, 1):
                w = W / 5; x = -W / 2 + w * (i + .5); h = float(R.choice([9, 12, 15, 19, 24])) * tall * R.uniform(.85, 1.15); d = R.uniform(20, 30); zc = (d / 2 if z == 0 else D - d / 2); c = C[int(R.integers(7))]; m.box(x, -2, zc, w - .4, h + 2, d, c); m.box(x, h, zc, w * .3, 2.4, 5, tint(c, .8))
                for y in np.arange(3.2, h - 2, 3.7):
                    for k in range(3):
                        lit = R.random() < .42; skip = far and k == 1
                        if skip: continue
                        col = '#f0bd74' if lit else '#3c4650'; g = .42 if lit else 0; a, b = x + (k - 1) * w * .3 - w * .1, x + (k - 1) * w * .3 + w * .1
                        if z == 0: m.F(a, b, y, y + 2, zc - d / 2 - .06, col, g)
                        else: m.quad((a, y, D + .06), (b, y, D + .06), (b, y + 2, D + .06), (a, y + 2, D + .06), col, g)
                        if i in (0, 4) and not (far and k):
                            X = x + (w / 2 - .14) * (-1 if i == 0 else 1); q = [(X, y, zc + (k - 1) * d * .3 - 1.8), (X, y, zc + (k - 1) * d * .3 + 1.8), (X, y + 2, zc + (k - 1) * d * .3 + 1.8), (X, y + 2, zc + (k - 1) * d * .3 - 1.8)]; m.quad(*(q if i == 0 else q[::-1]), col, g)
        return m
    return f
for i in range(4): thing(f'sq_{i}', 98, 74, 9000)(quarter(300 + i, (1, .8, 1.25, 1.6)[i]))
TOWERS = [(34, 30, 178, 'steps'), (30, 30, 212, 'fin'), (46, 26, 150, 'twin'), (32, 32, 140, 'dome'), (38, 28, 190, 'slope'), (30, 30, 166, 'steps'), (44, 30, 120, 'flat'), (28, 28, 232, 'steps'), (36, 26, 134, 'fin'), (40, 34, 104, 'flat')]
for i, (W, D, H, k) in enumerate(TOWERS): thing(f'sk_{i}', W, D, 9000)(slab(W, D, H, 200 + i, SKY[i % 8], k, bay=5.6))
