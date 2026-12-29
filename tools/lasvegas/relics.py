"""The garden of old signs on Harmon Avenue: the neon of motels that never were, as tall as houses, leaning and lying in the desert where they were set down. And the rings of light over the road by the great lantern. [lasvegas second round, 28 Dec 2026]"""
import math
import numpy as np
from shapely.geometry import Polygon
from .forms import *
from .canyon import car      # noqa: F401 (sizes first)
from .resorts import _bar
from .sights import _arch, PI
RUST, RUST2, STEEL = '#7a4a34', '#5c3a30', '#6c6468'


def moved(m, fn, x=0, y=0, z=0, yaw=0, lean=0, roll=0):
    """what fn draws, with its neon, tipped (lean: its head away from whoever looks at it, roll: to the side), turned and set down; degrees"""
    i, j = len(m.V), len(m.lamps); fn(); a, b, c = (math.radians(q) for q in (lean, roll, yaw)); Rx = np.array(((1, 0, 0), (0, math.cos(a), -math.sin(a)), (0, math.sin(a), math.cos(a)))); Rz = np.array(((math.cos(b), -math.sin(b), 0), (math.sin(b), math.cos(b), 0), (0, 0, 1))); Ry = np.array(((math.cos(c), 0, math.sin(c)), (0, 1, 0), (-math.sin(c), 0, math.cos(c)))); T = Ry @ Rx @ Rz; o = np.array((x, y, z), float)
    for k in range(i, len(m.V)): m.V[k] = T @ np.array(m.V[k], float) + o; m.N[k] = T @ np.array(m.N[k], float)
    for k in range(j, len(m.lamps)): q = m.lamps[k]; m.lamps[k] = (*q[:8], [tuple(float(v) for v in T @ np.array(p) + o) for p in q[8]], q[9])


def sheet(m, P, col, depth=.7, side=None, z=0, glow=.10):
    """a cabinet cut out of sheet metal: front at z, back depth behind it, its edge all round"""
    g = Polygon(P).buffer(0); side = side or tint(col, .62)
    for q in art.parts(g):
        for t in cdt(q).geoms:
            T = [(a, b) for a, b in t.exterior.coords[:3]]; s = (T[1][0] - T[0][0]) * (T[2][1] - T[0][1]) - (T[1][1] - T[0][1]) * (T[2][0] - T[0][0]); F = T if s < 0 else T[::-1]      # (the front looks along -z)
            for D, zz, n, c, gl in ((F, z, -1, col, glow), (F[::-1], z + depth, 1, RUST2, 0)):
                V = [np.array((a, b, zz)) for a, b in D]; k = np.cross(V[1] - V[0], V[2] - V[0])[2]; V = V if k * n > 0 else V[::-1]; m.add(V, [(0, 0, n)] * 3, rgb(c), [0, 1, 2], gl)
        E = list(q.exterior.coords)
        for (a, b), (c, d) in zip(E, E[1:]): m.quad((a, b, z), (c, d, z), (c, d, z + depth), (a, b, z + depth), side, .04, both=True)
def rim(m, P, tube=None, bulbs=None, z=-.12, inn=.45, gap=.75, prog=RUN, size=.17, pw=1):
    for q in art.parts(Polygon(P).buffer(0).buffer(-.10)): tube and m.tube([(a, b, z) for a, b in q.exterior.coords], tube, .11, STILL)
    if bulbs:
        for q in art.parts(Polygon(P).buffer(0).buffer(-inn)): m.bulbs([(a, b, z) for a, b in q.exterior.coords], bulbs, gap, size, prog, 0, .08, pw)
def props(m, X, h, back=4.2, z=.7):
    for x in X: _bar(m, (x, h, z), (x * 1.05, 0, z + back), .28, RUST); _bar(m, (x, h * .45, z), (x * 1.03, 0, z + back * .5), .2, RUST2)
def sand(m, x, z, r, h=.5, seg=9): m.lathe(x, -.05, z, [(r, 0), (r * .62, h * .62), (.05, h)], seg, '#a07a5c')
def relic(name, W, D, glow, reach=2200):
    def g(fn):
        @thing(name, W, D, reach, glow=[W * 1.1, glow, .9, 3])
        def f(far): m = M(700 + len(name) * 7 + ord(name[-1])); fn(m, far); return m
        return fn
    return g
circle = lambda x, y, r, n=28, ry=None, a0=0, a1=2 * PI: [(x + r * math.cos(a), y + (ry or r) * math.sin(a)) for a in np.linspace(a0, a1, n + 1)]
def smooth(P, r): g = Polygon(P).buffer(r).buffer(-2 * r).buffer(r); return list(max(art.parts(g), key=lambda q: q.area).simplify(.03).exterior.coords)


@relic('hs_boot', 13, 8, '#ff9a68')
def boot(m, far):
    """a cowboy boot as tall as a house"""
    P = smooth([(-3.6, 15), (-3.0, 9), (-3.4, 5.6), (-6.4, 3.4), (-6.8, 1.5), (-6.2, 1.1), (-1.2, 1.3), (.2, 2.0), (1.0, 1.9), (1.2, .2), (3.6, .2), (3.9, 3.4), (3.2, 7), (3.3, 10), (3.9, 15), (1.7, 14.2), (.2, 13.0), (-1.4, 14.2)], .35)
    def d():
        sheet(m, P, '#8c2f34', 1.0); rim(m, P, HOT, '#ffe2a8'); m.tube([(x, y, -.14) for x, y in ((-3.3, 6.0), (-1.4, 5.2), (.6, 5.6), (3.2, 5.2))], GOLD, .12); m.tube([(x, y, -.14) for x, y in ((-1.9, 12.6), (-1.0, 9.0), (.2, 7.4), (1.5, 9.0), (2.4, 12.6))], GOLD, .12); m.tube([(1.0 * math.sin(a) * q, 10.6 + 1.0 * q * math.cos(a), -.16) for a, q in ((k * PI / 5, 1 if k % 2 == 0 else .42) for k in range(11))], AMBER, .13)
        sheet(m, [(-7.0, 0), (4.2, 0), (4.2, .5), (-7.0, .5)], RUST, .9)
    moved(m, d, roll=-5, lean=4, y=-.2); props(m, (-1.8, 2.2), 11); sand(m, 2, .6, 3.4); sand(m, -5, .4, 2.6, .4)
@relic('hs_star', 15, 9, '#ffd080')
def star(m, far):
    """a great star that has come down with two of its points in the sand"""
    P = [((7.6 if k % 2 == 0 else 3.3) * math.sin(k * PI / 5), (7.6 if k % 2 == 0 else 3.3) * math.cos(k * PI / 5)) for k in range(10)]
    def d():
        sheet(m, P, '#24406c', .9); rim(m, P, AQUA, '#fff0c0', prog=GLIMMER); Q = [(x * .55, y * .55) for x, y in P]; m.tube([(x, y, -.14) for x, y in Q + Q[:1]], GOLD, .14, RUN, 0, .05); m.word('VEGAS', 0, -1.0, -.16, 1.9, '#fff0d8', 'swing', HOT, wide=6.2)
    moved(m, d, y=5.4, z=1.6, roll=16, lean=17); props(m, (-2.6, 2.6), 6.6, 5.4, 2.6); sand(m, -4.6, .8, 3.0); sand(m, 3.4, .6, 3.6, .6)
@relic('hs_arrow', 14, 8, '#ffb060')
def arrow(m, far):
    """an arrow of bulbs that once brought drivers in from the highway"""
    P = smooth([(6.4, 14.4), (6.4, 11.8), (1.8, 11.6), (-1.2, 9.6), (-2.0, 6.2), (.4, 6.2), (-3.6, 1.0), (-7.4, 6.2), (-5.0, 6.2), (-4.0, 10.8), (.4, 14.2)], .16)
    def d():
        sheet(m, P, '#c04a2c', .9); rim(m, P, AMBER, '#ffe6b0', inn=.55, gap=.62); sheet(m, [(-1.6, 5.4), (7.4, 5.4), (7.4, 9.4), (-1.6, 9.4)], '#1f4a54', .7, z=-.5); m.word('MOTEL', 2.9, 6.2, -.68, 2.3, '#fff0dc', 'round', AQUA, wide=7.8); rim(m, [(-1.6, 5.4), (7.4, 5.4), (7.4, 9.4), (-1.6, 9.4)], AQUA, None, z=-.62)
    moved(m, d, roll=6, lean=3, y=-.3); [_bar(m, (x, 0, 1.0), (x, 11.6, .8), .38, STEEL) for x in (1.4, 5.0)]; props(m, (1.4, 5.0), 9.6); sand(m, -3.6, .5, 2.6)
@relic('hs_rooms', 13, 8, '#ff90b8')
def rooms(m, far):
    """three cabinets off one mast, each gone its own way"""
    _bar(m, (0, 0, .8), (.5, 15.4, .8), .6, STEEL); props(m, (0,), 9)
    for y, w, h, t, c, e, r, f in ((11.4, 9.6, 3.0, 'BLUE MESA', '#1c3466', BLUE, -4, 'swing'), (7.0, 11.4, 3.2, 'VACANCY', '#5c1f48', HOT, 5, 'black'), (3.4, 7.4, 2.4, 'POOL  TV', '#1f5a4c', LIME, -9, 'round')):
        Q = smooth([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], .3); moved(m, lambda: (sheet(m, Q, c, .8), rim(m, Q, e, '#ffe6b0' if h > 2.5 else None, inn=.34, gap=.6, size=.13), m.word(t, 0, h * .24, -.14, h * .54, '#fff0dc', f, e, wide=w * .82)), x=.3, y=y, roll=r)
    m.tube([(.5 + .9 * math.sin(a) * q, 16.8 + .9 * q * math.cos(a) * 1.6, .4) for a, q in ((k * PI / 4, 1 if k % 2 == 0 else .35) for k in range(9))], GOLD, .13, GLIMMER)
@relic('hs_nevada', 34, 6, '#ffb878', 2600)
def nevada(m, far):
    """six letters off six roofs, standing in the sand"""
    for i, (ch, f, h, c, e, r, y, z) in enumerate(zip('NEVADA', ('black', 'round', 'poster', 'black', 'swing', 'poster'), (6.6, 5.4, 7.4, 5.8, 6.8, 6.0), ('#b03a30', '#1f5a6c', '#c88a34', '#5c2c6c', '#2c4a8c', '#a83c6c'), (AMBER, AQUA, RED, PINK, GOLD, HOT), (-5, 4, -9, 6, -3, 11), (0, -.3, -.5, 0, -.4, -.6), (0, .8, -.4, .6, 0, 1.0))):
        g, w = art.words(ch, h, f)
        def d():
            for q in art.parts(g.simplify(.04)): from shapely import affinity; S_ = affinity.scale(affinity.translate(q, -w / 2, 0), -1, 1, origin=(0, 0)); sheet_poly(m, S_, c, .9); m.tube([(a, b, -.12) for a, b in S_.exterior.coords], e, .10); m.bulbs([(a, b, -.12) for p in art.parts(S_.buffer(-.42)) for a, b in [*p.exterior.coords]] or [(0, 1, -.12), (0, 1.1, -.12)], '#ffe8b8', .7, .15, RUN if i % 2 else GLIMMER)
        moved(m, d, x=14.4 - 5.8 * i, y=y, z=z, roll=r, lean=5); _bar(m, (14.4 - 5.8 * i, h * .6, z + 1.2), (14.4 - 5.8 * i, 0, z + 3.6), .24, RUST); sand(m, 14.4 - 5.8 * i + 1, z + .4, 2.3, .45)
def sheet_poly(m, g, col, depth):
    for t in cdt(g).geoms:
        T = [(a, b) for a, b in t.exterior.coords[:3]]
        for zz, n, c, gl in ((0, -1, col, .12), (depth, 1, RUST2, 0)): V = [np.array((a, b, zz)) for a, b in T]; k = np.cross(V[1] - V[0], V[2] - V[0])[2]; m.add(V if k * n > 0 else V[::-1], [(0, 0, n)] * 3, rgb(c), [0, 1, 2], gl)
    for E in (g.exterior, *g.interiors):
        E = list(E.coords); [m.quad((a, b, 0), (c, d, 0), (c, d, depth), (a, b, depth), tint(col, .62), .04, both=True) for (a, b), (c, d) in zip(E, E[1:])]
@relic('hs_coffee', 11, 8, '#ffd0a0')
def coffee(m, far):
    """a coffee cup whose steam still rises"""
    C = smooth([(4.6, 8.4), (3.6, 2.6), (-2.6, 2.6), (-3.6, 8.4)], .4); H = Polygon(circle(-4.0, 5.8, 2.3)).difference(Polygon(circle(-4.0, 5.8, 1.2)))
    def d():
        sheet_poly(m, H, '#c8bca8', .7); sheet(m, C, '#e8dcc4', 1.0, glow=.2); rim(m, C, RED, None); sheet(m, circle(.4, 1.9, 5.4, 26, .7), '#a83c34', .9); rim(m, circle(.4, 1.9, 5.4, 26, .7), AMBER); m.word('COFFEE', .5, 5.6, -.16, 1.5, '#c03028', 'swing', RED, wide=6.4); m.word('ALL NIGHT', .5, 3.7, -.16, 1.0, '#a86a2c', 'black', None, wide=5.2)
        for i, x in enumerate((2.6, .4, -1.8)): m.tube([(x + .7 * math.sin(t * 5 + i), 9.2 + 6.4 * t, -.1) for t in np.linspace(0, 1, 12)], ('#fff0dc', AQUA, '#fff0dc')[i], .15, FILL, 0, .10)
    moved(m, d, roll=-8, lean=4, y=.2); props(m, (-1.4, 2.4), 6.8); [_bar(m, (x, 0, .9), (x, 3.4, .9), .34, STEEL) for x in (-1.2, 2.2)]
@relic('hs_sun', 22, 7, '#ff9a5a', 2600)
def sun(m, far):
    """a sun that never quite sets: half of it is in the ground"""
    P = [(0, 0)] ; D_ = [(6.2, 0)] + circle(0, 0, 6.2, 24, None, 0, PI) + [(-6.2, 0)]; sheet(m, D_, '#c8502c', 1.0, glow=.22); rim(m, D_, AMBER, '#ffe6b0'); m.word('SUNDOWN', 0, 1.2, -.16, 2.3, '#fff0d8', 'poster', GOLD, wide=9.6)
    for r, c in ((5.0, RED), (4.0, HOT)): m.tube([(x, y, -.15) for x, y in circle(0, 0, r, 22, None, .82, PI - .82)], c, .13, WAVE)
    for i in range(11):
        a = PI * (i + .5) / 11; L = 10.6 if i % 2 else 8.8; u, v = math.cos(a), math.sin(a); Q = [(6.9 * u - .55 * v, 6.9 * v + .55 * u), (L * u, L * v), (6.9 * u + .55 * v, 6.9 * v - .55 * u)]; sheet(m, Q, ('#e8a03c', '#d8662c')[i % 2], .6, glow=.2); m.tube([(x, y, -.12) for x, y in Q + Q[:1]], (GOLD, RED)[i % 2], .11, RUN, 0, .16)
    props(m, (-3.4, 3.4), 4.8); [sand(m, x, .3, 2.8, .6) for x in (-6.4, 0, 6.2)]
@relic('hs_heart', 12, 8, '#ff80b0')
def heart(m, far):
    """the heart of a wedding chapel"""
    P = [(.36 * 16 * math.sin(t) ** 3, 7.4 + .36 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 2 * PI, 41)[:-1]]
    def d(): sheet(m, P, '#a82850', 1.0, glow=.16); rim(m, P, HOT, '#ffe4ec', inn=.55); m.word('MARRY ME', 0, 8.6, -.16, 1.35, '#fff0f0', 'swing', PINK, wide=7.8); m.word('TONIGHT', 0, 6.3, -.16, 1.5, '#ffe0a8', 'poster', GOLD, wide=6.4); m.tube([(x * .74, 7.4 + (y - 7.4) * .74, -.14) for x, y in P + P[:1]], PINK, .09, BREATHE)
    moved(m, d, roll=9, lean=5, y=-.6); props(m, (-1.8, 1.8), 8.4); sand(m, .4, .6, 2.6, .8)
@relic('hs_shoe', 12, 8, '#8cf0e0')
def shoe(m, far):
    """a horseshoe, open end up, so that the luck stays in"""
    a = PI * .70; g = Polygon(circle(0, 7.4, 6.4, 30, 7.0, -PI / 2 - a, -PI / 2 + a) + circle(0, 7.8, 4.0, 26, 4.8, -PI / 2 - a, -PI / 2 + a)[::-1]).buffer(0)
    def d(): sheet_poly(m, g, '#1f5a5c', .9); m.tube([(x, y, -.12) for x, y in g.exterior.coords], AQUA, .12); m.bulbs([(x, y, -.13) for x, y in circle(0, 7.6, 5.2, 24, 5.9, -PI / 2 - a * .94, -PI / 2 + a * .94)], '#fff0c0', 1.5, .30, RUN, 0, .05); m.word('GOOD', 0, 8.2, .1, 1.9, '#fff0d8', 'black', GOLD, wide=5.6); m.word('NIGHT', 0, 5.8, .1, 1.7, '#fff0d8', 'black', GOLD, wide=5.6)
    moved(m, d, roll=-10, lean=6, y=-.4); m.tube([(-4, 9.9, .6), (4, 9.9, .6)], GOLD, .05); props(m, (-3.4, 3.4), 6); sand(m, 0, .5, 3.2, .7)
@relic('hs_moon', 13, 8, '#d0c0ff')
def moon(m, far):
    """a crescent moon with somebody's name on it"""
    g = max(art.parts(Polygon(circle(0, 7.6, 6.6, 36)).difference(Polygon(circle(-3.4, 9.0, 5.6, 32)))), key=lambda q: q.area)
    def d(): sheet_poly(m, g, '#d8b868', .9); m.tube([(x, y, -.12) for x, y in g.exterior.coords], '#ffe8b0', .13, STILL); [m.bulbs([(x, y, -.13) for x, y in q.exterior.coords], '#fff0c8', .8, .16, GLIMMER) for q in art.parts(g.buffer(-.6))]; m.word('MOONBEAM', -1.0, 6.6, -.3, 1.8, '#f0e8ff', 'swing', VIOLET, wide=10.4); [m.tube([(x + s * .9 * math.sin(k * PI / 4) * (1 if k % 2 == 0 else .35), y + s * .9 * math.cos(k * PI / 4) * (1 if k % 2 == 0 else .35), 0) for k in range(9)], c, .10, GLIMMER, k_) for x, y, s, c, k_ in ((-4.6, 12.2, 1.2, GOLD, .1), (-2.6, 14.4, .8, AQUA, .5), (-6.0, 9.4, .7, PINK, .8))]
    moved(m, d, roll=7, lean=4, y=-.3); props(m, (-1, 3.4), 7.4); sand(m, 1, .5, 3.2, .6); _bar(m, (-3.4, 0, .8), (-5.6, 13.4, .5), .2, RUST)
@relic('hs_hat', 17, 8, '#f0b070')
def hat(m, far):
    """a ten-gallon hat, tipped as if in greeting"""
    P = smooth([(8.4, 3.6), (6.0, 1.6), (0, .8), (-6.0, 1.6), (-8.4, 3.6), (-5.4, 3.2), (-4.0, 3.6), (-3.2, 8.4), (-1.6, 9.2), (0, 8.2), (1.6, 9.2), (3.2, 8.4), (4.0, 3.6), (5.4, 3.2)], .2)
    def d(): sheet(m, P, '#8a5a34', 1.2, glow=.14); rim(m, P, AMBER, '#ffe6b0', inn=.4, gap=.7); sheet(m, [(3.9, 3.6), (-3.9, 3.6), (-3.7, 4.9), (3.7, 4.9)], '#a83c30', .4, z=-.3, glow=.2); m.word('HOWDY', 0, 5.5, -.2, 1.9, '#fff0d8', 'poster', RED, wide=5.6)
    moved(m, d, roll=12, lean=8, y=.6); props(m, (-2.4, 2.4), 6.2); sand(m, -5.8, .4, 3.0, .5)
@relic('hs_cactus', 10, 7, '#90f0a0')
def cactus(m, far):
    """a green giant with its arms up, a motel's name at its foot"""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    g = unary_union([LineString([(0, 0), (0, 13.4)]).buffer(1.35), LineString([(0, 5.0), (3.4, 5.0), (3.8, 5.6), (3.8, 9.6)]).buffer(.95), LineString([(0, 6.8), (-3.2, 6.8), (-3.6, 7.4), (-3.6, 11.4)]).buffer(.95)]).intersection(Polygon([(-9, .1), (9, .1), (9, 20), (-9, 20)]))
    def d(): sheet_poly(m, g, '#2c6a44', .9); m.tube([(x, y, -.12) for x, y in g.simplify(.03).exterior.coords], LIME, .14, STILL); [m.tube([(x, y0, -.13), (x, y1, -.13)], '#c8ff9c', .06, WAVE) for x, y0, y1 in ((-.45, 1.4, 13.2), (.45, 1.4, 13.2), (3.8, 6.4, 9.6), (-3.6, 8.2, 11.4))]; m.tube([(.7 * math.cos(a), 15.4 + .7 * math.sin(a), -.1) for a in np.linspace(0, 2 * PI, 11)], HOT, .16, BREATHE); Q = smooth([(-5.2, 1.6), (5.2, 1.6), (5.2, 4.0), (-5.2, 4.0)], .3); sheet(m, Q, '#6c2440', .6, z=-.7); rim(m, Q, PINK, None, z=-.82); m.word('SLEEP HERE', 0, 2.2, -.86, 1.25, '#fff0dc', 'round', PINK, wide=8.8)
    moved(m, d, roll=-6, lean=3); props(m, (-.8, .8), 9.4); sand(m, 1.4, .4, 2.8, .5)
@relic('hs_atom', 12, 8, '#a0d0ff')
def atom(m, far):
    """the atom of a laundry that washed the fastest"""
    _bar(m, (0, 0, .7), (0, 11.2, .7), .5, STEEL)
    def d():
        for i, c in enumerate((AQUA, HOT, GOLD)): t = i * PI / 3; m.tube([(6.0 * math.cos(a) * math.cos(t) - 2.0 * math.sin(a) * math.sin(t), 9.4 + 6.0 * math.cos(a) * math.sin(t) + 2.0 * math.sin(a) * math.cos(t), -.1 + .05 * i) for a in np.linspace(0, 2 * PI, 33)], c, .16, RUN, i / 3, .03); m.ball(6.0 * math.cos(t + .4) * .8, 9.4 + 6.0 * math.sin(t + .4) * .8, -.2, .5, '#fff0d0', 6)
        sheet(m, circle(0, 9.4, 1.5, 18), '#d84c34', .8, glow=.5); Q = smooth([(-5.8, 1.6), (5.8, 1.6), (5.8, 4.6), (-5.8, 4.6)], .3); sheet(m, Q, '#1c3466', .7); rim(m, Q, BLUE, '#ffe6b0', inn=.3, gap=.6, size=.12); m.word('ATOMIC WASH', 0, 2.4, -.16, 1.4, '#e8f4ff', 'black', AQUA, wide=10.2)
    moved(m, d, roll=5, lean=4); props(m, (-3, 3), 3.6); sand(m, -2, .5, 2.6)
def _heap(i, T):
    @thing(f'hs_heap{i}', 11, 5, 700, glow=[9, '#ffc080', .6, 1])
    def f(far):
        """what is left over: letters, bent tubes and lamp boxes in a heap, a few of them still lit"""
        m = M(760 + i); R = np.random.default_rng(40 + i)
        for j, ch in enumerate(T):
            g, w = art.words(ch, 2.6, ('black', 'poster', 'round')[j % 3]); c = ('#a83c34', '#c89a44', '#2c6a74', '#6c3c7c', '#c8c0b0')[(i + j) % 5]; e = (HOT, AMBER, AQUA, VIOLET, GOLD)[(i * 2 + j) % 5]
            moved(m, lambda: [(sheet_poly(m, q, c, .5), j % 2 == 0 and m.tube([(a, b, -.1) for a, b in q.exterior.coords], e, .07, GLIMMER, j / 5)) for p in art.parts(g.simplify(.04)) for q in art.parts(__import__('shapely').affinity.scale(__import__('shapely').affinity.translate(p, -w / 2, 0), -1, 1, origin=(0, 0)))], x=4.2 - 2.1 * j + R.uniform(-.3, .3), z=R.uniform(0, 1.6), y=-.2, yaw=R.uniform(-30, 30), roll=R.uniform(-28, 28), lean=R.uniform(8, 46))
        for k in range(3): x = R.uniform(-4, 4); moved(m, lambda: m.box(0, 0, 0, 2.4, 1.1, .7, ('#7a4a34', '#c8bca8', '#3c5a64')[k]), x=x, z=2.0 + .4 * k, roll=R.uniform(-20, 20), yaw=R.uniform(-40, 40))
        sand(m, 0, 1.4, 5.0, .4, 11); return m
for i_, t_ in enumerate(('ROMA', 'HOTEL', 'NEON', 'CAFE', 'DUSK', 'LIDO', 'STAY')): _heap(i_, t_)
@thing('hs_string', 24, .6, 900)
def string(far):
    """a rope of warm bulbs between two poles"""
    m = M(780); [m.lathe(x, 0, 0, [(.10, 0), (.07, 5.4)], 5, RUST) for x in (-12, 12)]; m.bulbs([(x, 4.2 + 1.1 * (x / 12) ** 2, 0) for x in np.linspace(-12, 12, 13)], '#ffdca0', .95, .13, GLIMMER, 0, .37); return m
_arch('hs_gate', 'GARDEN OF OLD SIGNS', '#4a2c34', AMBER, AQUA)
ORDER = ['hs_nevada', 'hs_boot', 'hs_star', 'hs_heart', 'hs_arrow', 'hs_moon', 'hs_sun', 'hs_rooms', 'hs_coffee', 'hs_shoe', 'hs_cactus', 'hs_hat', 'hs_atom']


# ---- the lantern's outer rings, over the road: one rides through them
def _orbit(i, c1, c2, tip):
    @thing(f'gl_orbit{i}', 27, 4, 1800, glow=[20, c1, .8, 6])
    def f(far):
        """a ring as wide as a house front, standing round the road, tipped a little; light runs round it"""
        m = M(790 + i); r = 12.6; n = 20 if far else 40; Q = [(r * math.cos(a), 3.4 + r * math.sin(a), (r * math.sin(a)) * math.tan(math.radians(tip)) * .5) for a in np.linspace(-.27, PI + .27, n + 1)]
        for a, b in zip(Q, Q[1:]): _bar(m, a, b, .75, '#8a5a3c', .16)
        for k, (c, z) in enumerate(((c1, -.55), (c2, .55))): m.tube([(x * 1.0, y, zz + z) for x, y, zz in Q], c, .20, RUN, .5 * k, .03)
        m.bulbs([(x * .955, 3.4 + (y - 3.4) * .955, zz - .3) for x, y, zz in Q], '#ffe8b8', 1.3, .22, RUN, 0, .04)
        for s in (-1, 1): m.box(s * r * .97, 0, Q[0][2], 1.9, .8, 2.6, '#5c3c4c'); m.lathe(s * r * .97, .7, Q[0][2], [(.95, 0), (.7, .4), (.05, .7)], 8, '#ffcf8a', .8)
        return m
for i_, q_ in enumerate(((AMBER, HOT, 14), (VIOLET, AQUA, -16), (GOLD, VIOLET, 18))): _orbit(i_, *q_)
