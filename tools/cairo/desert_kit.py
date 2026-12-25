"""[cairo, 25 Dec 2026] The desert's things: tents and fires, the half-buried king, the Step Pyramid's wall and chapels, a dig, canyon torches, the arch of rock, tufts and stones."""
from .models import *
from .town_kit import CLOTH
from . import statues
from .sculpt import ball, box, cut, limb, melt, mirror, skin, stone
K = 'desert'


@thing('ds_tent', K, 9, 7, 700, glow=[11, '#ffb060', .8, 2])
def tent(far):      # a long low tent of dark wool in broad stripes, open to the road, lamplight inside
    m = V(400); c = ['#3a2c28', '#3a2c28', '#e0cfa8', '#7a3a2a']; X = (-4.6, -1.5, 1.5, 4.6); R0 = [(x, 2.75 + .15 * (abs(x) < 2), 0) for x in X]
    for a, b in zip(R0, R0[1:]): [cloth(m, (*(((b[0], 2.05, -3.0), (a[0], 2.05, -3.0), a, b) if s < 0 else (b, a, (a[0], .5, 3.2), (b[0], .5, 3.2))),), 3 if far else 6, 1 if far else 3, c, .12) for s in (-1, 1)]
    [m.rod((x, 0, z), (x, h, z), .06, .05, 4, WOOD) for x in X for z, h in ((-3.0, 2.05), (0, 2.8))]; [m.quad((s * 4.6, 0, 3.2), (s * 4.6, 0, -2.6), (s * 4.6, 2.0, -2.6), (s * 4.6, .5, 3.2), c[0], both=True) for s in (-1, 1)]; m.quad((4.6, 0, 3.15), (-4.6, 0, 3.15), (-4.6, 2.4, .6), (4.6, 2.4, .6), '#c9803a', .30, both=True)
    m.quad((4.2, .04, -2.6), (-4.2, .04, -2.6), (-4.2, .04, 2.8), (4.2, .04, 2.8), '#a8322a', .10, both=True); [m.quad((4.0, .06, z), (-4.0, .06, z), (-4.0, .06, z + .5), (4.0, .06, z + .5), k, .1, both=True) for z, k in ((-2.2, '#e0b050'), (-.6, '#2f5f7a'), (1.0, '#e0b050'))]
    [m.box(x, .06, 1.6, 1.2, .35, .7, k) for x, k in ((-3, '#d9942c'), (-1.2, '#2f6f8a'), (.8, '#c8452f'), (2.8, '#e8d4a8'))]; lantern(m, -1.5, 2.6, -.2, 1.0, far, '#ffb050'); lantern(m, 1.8, 2.6, -.2, 1.0, far, '#ffb050'); return m
@thing('ds_fire', K, reach=900, glow=[14, '#ff9a4a', 1.2, 1])
def campfire(far): m = V(401); [m.ball(.75 * math.cos(a), .05, .75 * math.sin(a), .2, tint('#8a6a50', .8 + .1 * (i % 4)), 5) for i, a in enumerate(np.linspace(0, 6.28, 10)[:-1])]; [m.rod((.5 * math.cos(a), .05, .5 * math.sin(a)), (-.1 * math.cos(a), .5, -.1 * math.sin(a)), .07, .05, 4, '#3a2618') for a in np.linspace(0, 6.28, 6)[:-1]]; fire(m, 0, .15, 0, .55, 1.6, far); return m
@thing('ds_torch', K, reach=900, glow=[14, '#ffa050', 1.1, 2.4], foot=.4)
def torch(far): m = V(402); [m.rod((.42 * math.cos(a), 0, .42 * math.sin(a)), (.12 * math.cos(a), 1.7, .12 * math.sin(a)), .045, .04, 4, DARK) for a in (0, 2.09, 4.19)]; m.lathe(0, 1.55, 0, [(.10, 0), (.40, .22), (.46, .5), (.38, .5)], 7 if far else 12, '#5a3a22'); fire(m, 0, 1.95, 0, .42, 1.35, far); return m
@thing('ds_king', K, 14, 14, 2000)
def king(far):
    """a fallen giant: a king's stone head and one hand, up to the chin in sand"""
    m = V(405); k = 1.25; f = lambda p: np.minimum.reduce(statues.king(mirror(p), p)); st = stone('#d8b088', .12, 7, 1.7)
    def col(V_, N): C = statues.kingcol(V_, 1, '#d0a078', 1); return .30 * C + .70 * st(V_, N)
    skin(f, (-6.2, -1.2, -4.4), (6.2, 8.6, 4.8), .3 if far else .16, 1500 if far else 7000, col, m, ao=(.35, 4), scale=k, at=(0, .2, 0), yaw=-24, floor=False)
    def hand(p): return melt(box(p, (0, 0, 0), (1.5, .45, 1.6), .35), *[limb(p, (x, .1, -1.4), (x * 1.05, -.1, -3.6 + abs(x - .2) * .5), .36, .28) for x in (-1.05, -.35, .35, 1.05)], limb(p, (1.5, 0, .4), (2.4, -.1, -1.2), .36, .28), k=.2)
    skin(hand, (-2.4, -1, -4.4), (3.2, 1.2, 2.2), .3 if far else .14, 300 if far else 1100, st, m, ao=(.2, 3), scale=1.35, at=(-9, .5, -5), yaw=30); return m
@thing('ds_dig', K, 10, 8, 600, glow=[8, '#ffd08a', .7, 2])
def dig(far):      # a dig: a string grid, a trench, a sieve, a table of finds
    m = V(406); m.box(0, .0, 0, 6, .06, 4.4, '#b88a58'); [m.box(x, .05, 0, .12, .12, 4.4, '#e8dcc0') for x in (-3, -1, 1, 3)]; [m.box(0, .05, z, 6, .12, .12, '#e8dcc0') for z in (-2.2, 0, 2.2)]; m.lathe(-2, .1, 1, [(.05, 0), (.4, .3), (.35, .7), (.16, .9), (.24, 1.0)], 7 if far else 14, '#c8743a'); m.lathe(2, .1, -1, [(.05, 0), (.3, .2), (.3, .5), (.1, .7)], 7 if far else 12, '#d98a4a')
    m.box(5, .75, 0, 2.6, .08, 1.2, WOOD); [m.rod((5 + a, 0, b), (5 + a, .75, b), .05, .05, 4, WOOD) for a in (-1.2, 1.2) for b in (-.5, .5)]; [m.box(4.2 + .5 * i, .83, .1 * (i % 3) - .1, .3, .14, .22, ['#c8743a', '#3a7a8a', '#e0b050', '#d8d0c0'][i % 4]) for i in range(4)]; lantern(m, 5.9, 1.45, .3, .9, far, '#ffc060')
    [m.rod((5 + a, 0, 1.4 + b), (5 + a, 2.7, 1.4 + b), .05, .05, 4, WOOD) for a in (-1.7, 1.7) for b in (-2.6, .3)]; cloth(m, ((7, 2.7, -1.5), (3, 2.7, -1.5), (3, 2.9, 2.0), (7, 2.9, 2.0)), 8, 2, ['#f0e6d0', '#f0e6d0'], .2); return m
@thing('sq_wall', K, 12, 2.5, 2600)
def niche(far):      # twelve metres of the Step Pyramid's enclosure: pale stone, deep niches
    m = V(410); C = '#e4cda2'; m.box(0, -2, 1.4, 12.02, 10.4, 1.6, tint(C, .86)); [m.box(-6 + (i + .5) * 12 / 6, -2, .45, 1.15, 10.2, .9, C) for i in range(6)]; m.box(0, 8.2, .9, 12.02, .5, 2.6, C); far or [m.box(-6 + (i + .5) * 12 / 6, y, .44, 1.17, .07, .92, tint(C, .72)) for i in range(6) for y in np.arange(.8, 8, 1.2)]; return m
@thing('sq_gate', K, 16, 6, 2600, glow=[14, '#ffb868', .8, 3])
def sgate(far): m = V(411); C = '#ecd6ac'; [m.box(q * 5.4, -2, 2.2, 5.2, 13.5, 4.4, C) for q in (-1, 1)]; m.box(0, 6.4, 2.2, 5.8, 4.4, 4.2, tint(C, .96)); m.F(-2.8, 2.8, -.5, 6.4, 3.0, '#5a3a22', .25); far or [m.box(q * 5.4 + x, -2, -.12, .9, 13.2, .3, tint(C, 1.05)) for q in (-1, 1) for x in (-1.7, 0, 1.7)]; m.box(0, 11.5, 2.2, 16.2, .5, 4.8, C); return m
@thing('sq_chapel', K, 8, 7, 1600)
def chapel(far): m = V(412); C = '#e6cfa4'; m.box(0, -1, 3.5, 7.6, 6.4, 6.6, C); P = [(-4.2, 5.4)] + [(4.2 * -math.cos(t), 5.4 + 1.9 * math.sin(t)) for t in np.linspace(0, math.pi, 9)][1:-1] + [(4.2, 5.4)]; m.poly(P, .1, C); [m.quad((*a, .1), (*a, 7), (*b, 7), (*b, .1), tint(C, 1.05), both=True) for a, b in zip(P, P[1:])]; [m.lathe(x, -1, -.05, [(.42, 0), (.36, 6.2)], 6 if far else 12, tint(C, 1.05)) for x in (-3, -1, 1, 3)]; m.F(-.6, .6, 0, 2.6, .17, '#4a3020'); return m
@thing('cn_arch', K, 40, 16, 2600)
def rockarch(far):
    """a bridge of red sandstone over the canyon road, wind-worn: 13 m of air under it"""
    m = V(420)
    def f(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; w = np.sin(x * .33 + 1) * .9 + np.sin(y * .5 + z * .4) * .5; q = p + np.stack([0 * x, 0 * x, w * .8], -1); b = box(q, (0, 12, 0), (22, 15, 4.8), 2.5); b = b + 1.0 * np.exp(-((y - 21 - .05 * x) / 1.2) ** 2) + .16 * np.sign(np.sin(y * 1.55 + .12 * x)) + .25 * np.sin(x * .8) * np.sin(y * .9 + z * .7)
        top = y - (24.5 + 1.6 * np.sin(x * .21 + .6) - .010 * x * x); hole = np.sqrt((x / 9.6) ** 2 + (np.maximum(y - 1.5, 0) / 12.8) ** 2) - 1; hole = np.where(y < 1.5, np.abs(x) / 9.6 - 1, hole) * 8.5; return np.maximum(np.maximum(b, top), -hole)
    def col(V_, N): y = V_[:, 1] + .06 * V_[:, 0]; t = .5 + .5 * np.sin(y * 1.55); c = rgb('#b85c3e')[None] * (1 - t)[:, None] + rgb('#8e4030')[None] * t[:, None]; band = np.exp(-((y % 7.3 - 3) / .5) ** 2); return c + (rgb('#d99a70') - c) * .7 * band[:, None]
    skin(f, (-25, -2, -8.5), (25, 28.5, 8.5), .95 if far else .55, 900 if far else 5200, col, m, ao=(1.2, 4), floor=False); return m
for k in range(3):
    @thing(f'cn_boulder{k}', K, reach=520, foot=1.5)
    def boulder(far, k=k):
        m = V(425 + k); R = np.random.default_rng(50 + k); D = R.normal(size=(13, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; O = R.uniform(.95, 1.35, 13); S = np.array(((1.5, 1.0, 1.2), (1.1, 1.5, 1.0), (2.0, .8, 1.3))[k]); f = lambda p: np.max((p - np.array((0, .55 * S[1], 0))) / S @ D.T - O, -1) * S.min() * .9
        skin(f, (-3, -.4, -2.2), (3, 3.0, 2.2), .24 if far else .15, 70 if far else 260, lambda V_, N: rgb('#d07a52')[None] * (.90 + .10 * np.sin(V_[:, 1] * 5))[:, None], m, ao=(.2, 1), dark=.7); return m
for k in range(2):
    @thing(f'ds_tuft{k}', K, reach=170)
    def tuft(far, k=k):
        m = V(430 + k); R = m.R; c = ['#9a9a5a', '#b59a58'][k]
        for i in range(12 if far else 30): a, l = R.uniform(0, 6.28), R.uniform(.35, .85); d = np.array((math.cos(a) * .55, 1, math.sin(a) * .55)); p = np.array((R.uniform(-.2, .2), -.05, R.uniform(-.2, .2))); s = np.array((-math.sin(a), 0, math.cos(a))) * .018; m.quad(p - s, p + s, p + d * l + s * .3, p + d * l - s * .3, tint(c, R.uniform(.75, 1.25)), both=True)
        return m
@thing('ds_crate', K, reach=260, foot=.7)
def baggage(far): m = V(433); [m.box(x, y, z, w, h, d, c) for x, y, z, w, h, d, c in ((-.6, 0, 0, .9, .6, .6, '#8a5a34'), (.35, 0, .1, .8, .5, .7, '#a8703a'), (-.1, .55, .05, .8, .5, .5, '#6a4428'))]; [m.lathe(x, 0, z, [(.1, 0), (.26, .3), (.2, .62), (.1, .7)], 7, '#c07a4a') for x, z in ((1.2, -.2), (1.5, .4))]; m.lathe(-1.5, .2, .1, [(.2, -.6), (.2, .6)], 8, '#a8322a', axis=(0, 0, 1)); return m
