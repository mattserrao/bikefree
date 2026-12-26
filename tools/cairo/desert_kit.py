"""[cairo, 25 Dec 2026] The desert's things: tents and fires, the half-buried king, the Step Pyramid's wall and chapels, a dig, canyon torches, the arch of rock, tufts and stones."""
from .models import *
from .town_kit import CLOTH
from . import statues
from .sculpt import ball, box, cut, limb, melt, mirror, skin, stone
K = 'desert'
def flat(m):      # broken rock: every face its own plane
    I = list(m.I); V, C, Q = [m.V[i] for i in I], [m.C[i] for i in I], [m.K[i] for i in I]; N = []
    for k in range(0, len(V), 3): n = np.cross(np.subtract(V[k + 1], V[k]), np.subtract(V[k + 2], V[k])); n = n / (np.linalg.norm(n) + 1e-9); N += [n] * 3; c = np.mean(C[k:k + 3], 0) * (.93 + .14 * ((k * 7) % 5) / 4); C[k] = C[k + 1] = C[k + 2] = c
    m.V, m.N, m.C, m.K, m.I = V, N, C, Q, list(range(len(V))); return m


@thing('ds_tent', K, 9, 7, 700, glow=[11, '#ffb060', .8, 2])
def tent(far):      # a long low tent of dark wool in broad stripes, open to the road, lamplight inside
    m = V(400); c = ['#3a2c28', '#3a2c28', '#e0cfa8', '#7a3a2a']; X = (-4.6, -1.5, 1.5, 4.6); R0 = [(x, 2.75 + .15 * (abs(x) < 2), 0) for x in X]
    for a, b in zip(R0, R0[1:]): [cloth(m, (*(((b[0], 2.05, -3.0), (a[0], 2.05, -3.0), a, b) if s < 0 else (b, a, (a[0], .5, 3.2), (b[0], .5, 3.2))),), 3 if far else 6, 1 if far else 3, c, .12) for s in (-1, 1)]
    [m.rod((x, 0, z), (x, h, z), .06, .05, 4, WOOD) for x in X for z, h in ((-3.0, 2.05), (0, 2.8))]; [m.quad((s * 4.6, 0, 3.2), (s * 4.6, 0, -2.6), (s * 4.6, 2.0, -2.6), (s * 4.6, .5, 3.2), c[0], both=True) for s in (-1, 1)]; m.quad((4.6, 0, 3.15), (-4.6, 0, 3.15), (-4.6, 2.4, .6), (4.6, 2.4, .6), '#c9803a', .30, both=True)
    m.quad((4.2, .04, -2.6), (-4.2, .04, -2.6), (-4.2, .04, 2.8), (4.2, .04, 2.8), '#a8322a', .10, both=True); [m.quad((4.0, .06, z), (-4.0, .06, z), (-4.0, .06, z + .5), (4.0, .06, z + .5), k, .1, both=True) for z, k in ((-2.2, '#e0b050'), (-.6, '#2f5f7a'), (1.0, '#e0b050'))]
    [m.box(x, .06, 1.6, 1.2, .35, .7, k) for x, k in ((-3, '#d9942c'), (-1.2, '#2f6f8a'), (.8, '#c8452f'), (2.8, '#e8d4a8'))]; lantern(m, -1.5, 2.6, -.2, 1.0, far, '#ffb050'); lantern(m, 1.8, 2.6, -.2, 1.0, far, '#ffb050'); return m
@thing('ds_fire', K, reach=900, glow=[13, '#ffb878', .9, 1])
def campfire(far): m = V(401); [m.ball(.75 * math.cos(a), .05, .75 * math.sin(a), .2, tint('#8a6a50', .8 + .1 * (i % 4)), 5) for i, a in enumerate(np.linspace(0, 6.28, 10)[:-1])]; [m.rod((.5 * math.cos(a), .05, .5 * math.sin(a)), (-.1 * math.cos(a), .5, -.1 * math.sin(a)), .07, .05, 4, '#3a2618') for a in np.linspace(0, 6.28, 6)[:-1]]; fire(m, 0, .15, 0, .55, 1.6, far); return m
@thing('ds_torch', K, reach=900, glow=[12, '#ffc488', .72, 2.4], foot=.4)
def torch(far): m = V(402); [m.rod((.42 * math.cos(a), 0, .42 * math.sin(a)), (.12 * math.cos(a), 1.7, .12 * math.sin(a)), .045, .04, 4, DARK) for a in (0, 2.09, 4.19)]; m.lathe(0, 1.55, 0, [(.10, 0), (.40, .22), (.46, .5), (.38, .5)], 7 if far else 12, '#5a3a22'); fire(m, 0, 1.95, 0, .42, 1.35, far); return m
@thing('ds_king', K, 14, 14, 2000)
def king(far):
    """a fallen giant: a king's stone head and one hand, up to the chin in sand"""
    m = V(405); k = 1.25; f = lambda p: np.minimum.reduce(statues.king(mirror(p), p)); st = stone('#d8b088', .12, 7, 1.7)
    def col(V_, N): C = statues.kingcol(V_, 1, '#d0a078', 1); return .30 * C + .70 * st(V_, N)
    skin(f, (-6.2, -1.2, -4.4), (6.2, 8.6, 4.8), .3 if far else .16, 1200 if far else 4700, col, m, ao=(.35, 4), scale=k, at=(0, .2, 0), yaw=-24, floor=False)
    def hand(p): return melt(box(p, (0, 0, 0), (1.5, .45, 1.6), .35), *[limb(p, (x, .1, -1.4), (x * 1.05, -.1, -3.6 + abs(x - .2) * .5), .36, .28) for x in (-1.05, -.35, .35, 1.05)], limb(p, (1.5, 0, .4), (2.4, -.1, -1.2), .36, .28), k=.2)
    skin(hand, (-2.4, -1, -4.4), (3.2, 1.2, 2.2), .3 if far else .14, 300 if far else 900, st, m, ao=(.2, 3), scale=1.35, at=(-9, .5, -5), yaw=30); return m
@thing('ds_dig', K, 10, 8, 600, glow=[8, '#ffd08a', .7, 2])
def dig(far):      # a dig: a string grid, a trench, a sieve, a table of finds
    m = V(406); m.box(0, .0, 0, 6, .06, 4.4, '#b88a58'); [m.box(x, .05, 0, .12, .12, 4.4, '#e8dcc0') for x in (-3, -1, 1, 3)]; [m.box(0, .05, z, 6, .12, .12, '#e8dcc0') for z in (-2.2, 0, 2.2)]; m.lathe(-2, .1, 1, [(.05, 0), (.4, .3), (.35, .7), (.16, .9), (.24, 1.0)], 7 if far else 14, '#c8743a'); m.lathe(2, .1, -1, [(.05, 0), (.3, .2), (.3, .5), (.1, .7)], 7 if far else 12, '#d98a4a')
    m.box(5, .75, 0, 2.6, .08, 1.2, WOOD); [m.rod((5 + a, 0, b), (5 + a, .75, b), .05, .05, 4, WOOD) for a in (-1.2, 1.2) for b in (-.5, .5)]; [m.box(4.2 + .5 * i, .83, .1 * (i % 3) - .1, .3, .14, .22, ['#c8743a', '#3a7a8a', '#e0b050', '#d8d0c0'][i % 4]) for i in range(4)]; lantern(m, 5.9, 1.45, .3, .9, far, '#ffc060')
    [m.rod((5 + a, 0, 1.4 + b), (5 + a, 2.7, 1.4 + b), .05, .05, 4, WOOD) for a in (-1.7, 1.7) for b in (-2.6, .3)]; cloth(m, ((7, 2.7, -1.5), (3, 2.7, -1.5), (3, 2.9, 2.0), (7, 2.9, 2.0)), 8, 2, ['#f0e6d0', '#f0e6d0'], .2); return m
@thing('ds_feet', K, 14, 14, 2600)
def feet(far):      # two vast legs of stone, and nothing above the knee
    m = V(440)
    def f(p):
        q = mirror(p); return melt(limb(q, (2.3, 1.2, .8), (2.1, 9.6, 1.0), 1.55, 1.75), box(q, (2.3, 1.7, -1.6), (1.25, .9, 2.9), .7), k=.5)
    toes = lambda p: np.minimum.reduce([limb(mirror(p), (1.25 + .70 * i, 1.38, -3.6), (1.22 + .72 * i, 1.22, -5.2 + .22 * i), .36 - .03 * i, .34 - .03 * i) for i in range(4)])
    def g(p): d = np.minimum(f(p), toes(p)); x, y, z = p[..., 0], p[..., 1], p[..., 2]; top = y - np.where(x > 0, 8.6 + .5 * np.sin(x * 2.1 + z * 1.4), 6.3 + .7 * np.sin(x * 1.7 - z * 1.9)); return np.maximum(np.maximum(d, top), .3 - y)
    skin(g, (-5.4, -1.3, -6.6), (5.4, 9.8, 4.2), .32 if far else .17, 700 if far else 4200, stone('#a97c55', .30, 5, 1.1), m, ao=(.4, 4), scale=1.45, floor=False)      # (on a plinth of great blocks)
    [m.box(1.45 * (-3.68 + 2.45 * i), 1.45 * (-1.2 + 1.0 * k), 1.45 * (-5.0 + 2.5 * j), 3.50, 1.42, 3.57, tint('#b98a5e', .78 + .30 * ((i * 7 + j * 5 + k * 3) % 5) / 4)) for i in range(4) for j in range(4) for k in range(2)]; return m
@thing('ds_whale', K, 24, 6, 700)
def whale(far):      # the bones of a whale: there was a sea here once
    m = V(441); C = '#f0e4c8'; n = 7 if far else 15; s = 4 if far else 7; at = lambda t: (-11 + 22 * t, .55 + .35 * math.sin(t * 5), .9 * math.sin(t * 3.4))
    for i in range(26): t = i / 25; x, y, z = at(t); r = .42 * (1 - .75 * abs(t - .3) ** .9); m.lathe(x, y, z, [(r, -.28), (r * .8, 0), (r, .28)], s, tint(C, .94 + .08 * (i % 2)), axis=(1, 0, 0)); far or m.rod((x, y, z), (x, y + r * 2.1, z), .07, .04, 4, C)
    for i in range(12):
        t = .16 + .035 * i; x, y, z = at(t); h = 2.5 * math.sin(math.pi * (.18 + .064 * i)) + .5
        for q in (-1, 1): P = [(x + .25 * a, y + h * math.sin(a * 1.9) * .92, z + q * (.2 + 1.9 * (1 - math.cos(a * 1.25)))) for a in np.linspace(0, 1.72, 4 if far else 7)]; [m.rod(a, b, .10, .09, 4, C) for a, b in zip(P, P[1:])]
    x, y, z = at(0); [m.rod((x, .55, z + q * .5), (x - 4.6, .35, z + q * .12), .42, .14, s, C) for q in (-1, 1)]; m.ball(x - .4, .75, z, .95, C, s + 2, sy=.75); [m.rod((x - .2, .15, z + q * .9), (x - 4.4, .10, z + q * .5), .20, .10, s, tint(C, .92)) for q in (-1, 1)]; return m
@thing('ds_boat', K, 26, 7, 1500)
def ship(far):      # a king's boat of cedar, its planks gone, its ribs standing out of the dune
    m = V(442); n = 15; W = 2.7; T = np.linspace(-1, 1, n); C = '#7a4a2c'; up = lambda t: .4 + 3.6 * abs(t) ** 3.2; b = lambda t: W * (1 - abs(t) ** 2.6) ** .7; X = 12.5
    for a, c in zip(T, T[1:]): m.rod((X * a, up(a) - .5, 0), (X * c, up(c) - .5, 0), .26, .26, 5, C); [m.rod((X * a, up(a) + 1.35, q * b(a)), (X * c, up(c) + 1.35, q * b(c)), .13, .13, 4, tint(C, 1.12)) for q in (-1, 1) if not (q > 0 and .1 < a < .5)]
    for i, t in enumerate(T[1:-1]):
        for q in (-1, 1): h = 1 if (i * 3 + q) % 5 else .6; P = [(X * t, up(t) - .4 + 1.75 * h * math.sin(k) ** 1.4, q * b(t) * math.sin(k * .5 + .02) * 1.41 * h ** .5) for k in np.linspace(0, 1.55, 3 if far else 6)]; [m.rod(a, c, .13, .11, 4, tint(C, .86 + .06 * (i % 4))) for a, c in zip(P, P[1:])]
    for q in (-1, 1): m.rod((X * q, 3.4, 0), (X * q * 1.05, 6.6, 0), .28, .20, 6, C); m.ball(X * q * 1.05, 6.8, 0, .55, '#c98a3a', 6 if far else 10)
    for j, (y, k0, k1) in enumerate(((.05, 1, 13), (.35, 1, 13), (.65, 1, 8), (.95, 2, 5), (.65, 9, 12))): [m.quad((X * T[k], y + up(T[k]) - .4, -b(T[k]) * .92), (X * T[k + 1], y + up(T[k + 1]) - .4, -b(T[k + 1]) * .92), (X * T[k + 1], y + .32 + up(T[k + 1]) - .4, -b(T[k + 1]) * .99), (X * T[k], y + .32 + up(T[k]) - .4, -b(T[k]) * .99), tint(C, 1.05 + .06 * j), both=True) for k in range(k0, k1)]
    return m
@thing('ds_pool', K, 26, 18, 900)
def pool(far):      # an oasis' water between green banks
    m = V(443); n = 14 if far else 30; A = np.linspace(0, 6.2832, n + 1); r = lambda a: 1 + .14 * math.sin(a * 2 + 1) + .08 * math.sin(a * 3); P = lambda a, k, y: (12 * k * r(a) * math.cos(a), y, 7.5 * k * r(a) * math.sin(a))
    for a, b in zip(A, A[1:]): m.poly([(0, 0)], 0, '#2f6a72') if 0 else m.add([(0, .1, 0), P(b, 1, .1), P(a, 1, .1)], [(0, 1, 0)] * 3, rgb('#2f6a72'), [0, 1, 2], 0, .95); m.quad(P(a, 1, .1), P(b, 1, .1), P(b, 1.12, .42), P(a, 1.12, .42), '#6a7a3a', both=True); m.quad(P(a, 1.12, .42), P(b, 1.12, .42), P(b, 1.5, -.5), P(a, 1.5, -.5), '#8a9444', both=True)
    return m
@thing('ds_cairn', K, reach=520, foot=1)
def cairn(far):      # a way mark: stones piled up, a pole, a rag of colour
    m = V(446); R = m.R
    for y, r, n in ((0, .75, 6), (.42, .52, 5), (.82, .32, 3), (1.12, .1, 1)): [m.ball(r * math.cos(a), y + .2, r * math.sin(a), R.uniform(.28, .38), tint('#b88a62', R.uniform(.82, 1.12)), 4 if far else 6, sy=.72) for a in np.linspace(0, 6.28, n + 1)[:-1] + y]
    m.rod((0, 0, 0), (.1, 3.3, .1), .05, .035, 4, WOOD); m.quad((.1, 3.2, .1), (.1, 2.7, .1), (1.3, 2.62, .35), (1.25, 2.95, .3), '#c8452f', .04, both=True); return m
@thing('ds_jars', K, reach=420, foot=1)
def jars(far):      # great store jars, to their shoulders in sand
    m = V(447); s = 7 if far else 14
    for i, (x, z, k, a) in enumerate(((0, 0, 1.3, 0), (1.5, .3, 1.0, .1), (-1.3, .5, 1.1, -.15), (.5, -1.4, .9, .9))): m.lathe(x, -.5 * k, z, [(.3 * k, 0), (.72 * k, .55 * k), (.74 * k, .95 * k), (.42 * k, 1.45 * k), (.30 * k, 1.62 * k), (.40 * k, 1.78 * k), (.30 * k, 1.78 * k), (.24 * k, 1.5 * k)], s, ['#c0703f', '#b06238', '#cc8250', '#b86a3c'][i], axis=(math.sin(a), math.cos(a), 0))
    return m
@thing('ds_ruin', K, reach=700)
def ruin(far):      # a corner of a mud-brick watch house, worn to steps by the wind
    m = V(448); R = m.R
    for i in range(9): h = max(.6, 3.9 - .42 * i + R.uniform(-.3, .3)); m.box(-3.2 + i * .82, -.6, 0, .83, h + .6, .7, tint('#b98a5a', R.uniform(.92, 1.06)))
    for i in range(6): h = max(.5, 3.5 - .55 * i + R.uniform(-.2, .3)); m.box(-3.25, -.6, .75 + i * .8, .7, h + .6, .81, tint('#b08252', R.uniform(.92, 1.06)))
    far or [m.box(-3.2 + i * .82, y, -.36, .76, .04, .03, '#8a6038') for i in range(6) for y in np.arange(.3, max(.6, 3.4 - .42 * i), .42)]; m.F(-1.35, -.75, .9, 1.9, -.365, '#4a3222'); return m
@thing('cn_tomb', K, 18, 10, 1600, glow=[17, '#ffb060', 1.0, 4])
def rocktomb(far):      # a hall cut into the canyon wall: columns, a doorway full of lamplight, a crown of steps
    m = V(449); A, B, E = '#c26a48', '#d98a62', '#8e4532'; m.box(0, -2, 5.0, 19, 20, 8, tint(A, .92)); m.box(0, -2, .7, 17.4, 2.4, 2.4, B); m.box(0, 11.0, .6, 17.4, 1.2, 2.2, B); m.box(0, 12.2, .8, 16.4, .7, 1.8, tint(A, .85)); m.box(0, 12.9, .5, 17.8, .8, 2.4, B)
    for q in (-1, 1): [m.box(q * (8.2 - 1.05 * j), 13.7, 1.0, 1.06, 4.6 - 1.05 * j, 1.8, tint(B, .97 + .02 * (j % 2))) for j in range(5)]
    m.lathe(0, 13.6, 1.0, [(1.7, 0), (1.7, 1.9), (2.1, 2.1), (2.1, 2.5), (.2, 4.1), (.35, 4.4), (.02, 5.0)], 8 if far else 18, B); [m.lathe(x, .4, .5, [(1.0, 0), (1.0, .4), (.76, .7), (.66, 8.9), (.8, 9.1), (1.12, 10.1), (1.12, 10.6)], 8 if far else 18, B) for x in (-7.4, -3.9, 3.9, 7.4)]
    m.F(-8.4, 8.4, .4, 11, .98, E, .12); m.box(0, .4, .75, 5.4, 8.4, .5, B); m.F(-1.75, 1.75, .4, 7.3, .48, '#a8553a', .3); m.F(-1.35, 1.35, .4, 6.6, .46, '#ffb45a', .9)
    for q in (-1, 1): m.box(q * 5.65, 3.2, .8, 1.7, 4.4, .3, B); m.F(q * 5.65 - .55, q * 5.65 + .55, 3.7, 6.9, .63, '#ffa648', .55)
    if not far: [m.box(0, 11.35 + .22 * k, -.52, 17.44, .06, .04, tint(A, .7)) for k in range(3)]; [m.box(x, 12.35, -.12, .5, .45, .05, tint(B, 1.1)) for x in np.arange(-7.6, 7.7, 1.1)]
    [m.box(0, -.6 + .3 * j, -1.6 - .55 * (2 - j), 7.0 - .7 * j, .3, 2.0, tint(B, .94)) for j in range(3)]; return m
@thing('cn_glyph', K, reach=400)
def oldrider(far):      # a smooth red rock with very old drawings: goats, and somebody on two wheels
    from .giza_kit import wheelman
    m = V(450); A = '#a8553a'; T = [(-5.4, -1), (-5.0, 3.2), (-3.2, 5.0), (.6, 5.6), (4.0, 4.7), (5.6, 2.2), (5.2, -1)]; m.poly(T, 0, A); [m.quad((*a, 0), (a[0] * .8, a[1] * .9, 3.4), (b[0] * .8, b[1] * .9, 3.4), (*b, 0), tint(A, .9), both=True) for a, b in zip(T, T[1:])]
    if far: m.F(-2.4, 2.4, 1, 3, -.03, '#e0b088'); return m
    wheelman(m, 1.5, 1.0, -.04, 1.15, '#f0c8a0', True)
    for x, y, k in ((-3.6, 2.5, .9), (-2.2, 1.2, 1.0), (-3.9, .7, .7), (-1.4, 3.6, .8)): [m.rod((x + a * k, y + b * k, -.05), (x + c * k, y + d * k, -.05), .045, .04, 4, '#eec39a') for a, b, c, d in ((-.5, .4, .5, .4), (-.4, .4, -.45, 0), (-.25, .4, -.2, 0), (.3, .4, .25, 0), (.45, .4, .5, 0), (.5, .4, .75, .7), (.75, .7, .5, 1.05), (.5, 1.05, .2, 1.0))]
    return m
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
    # bed upon bed: every layer of the stone is cut out by itself, the hard ones standing a hand further out, each with its own colour
    from skimage.measure import find_contours, approximate_polygon
    import mapbox_earcut as ec
    R = np.random.default_rng(20); y = -2.0; ax, az = np.arange(-26, 26.01, .4), np.arange(-9, 9.01, .4); X, Z = np.meshgrid(ax, az, indexing='ij'); BED = ['#cf7a55', '#b9603f', '#dc946c', '#c26a47', '#a8533a', '#d58560']; n = 0
    while y < 28:
        h = R.uniform(.5, 1.35) * (2.2 if far else 1); D = f(np.stack([X, 0 * X + y + h / 2, Z], -1)) - (.34 if n % 3 == 1 else 0) + .22 * np.sin(X * 1.3 + n * 2.1) * np.sin(Z * 1.7 + n); D[0] = D[-1] = 1; D[:, 0] = D[:, -1] = 1; base = BED[int(R.integers(0, 6))]; n += 1
        for c in find_contours(D, 0):
            P_ = approximate_polygon(c, .9 if far else .42)[:-1] * .4 + (-26, -9)
            if len(P_) < 4: continue
            if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P_, np.roll(P_, -1, 0))) < 0: P_ = P_[::-1]
            for k, (a, b) in enumerate(zip(P_, np.roll(P_, -1, 0))): cc = tint(base, R.uniform(.965, 1.03)); m.quad((b[0], y, b[1]), (a[0], y, a[1]), (a[0], y + h, a[1]), (b[0], y + h, b[1]), cc)
            T = ec.triangulate_float64(P_, np.array([len(P_)], np.uint32)).reshape(-1, 3)
            for yy, up in ((y + h, 1), (y, -1)): V_ = np.c_[P_[:, 0], np.full(len(P_), yy), P_[:, 1]]; q = np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]])[:, 1] * up; m.add(V_, [(0, up, 0)] * len(V_), rgb(tint(base, 1.06 if up > 0 else .72)), np.where(q[:, None] > 0, T, T[:, ::-1]).ravel().tolist())
        y += h
    return m
for k in range(3):
    @thing(f'cn_boulder{k}', K, reach=520, foot=1.5)
    def boulder(far, k=k):
        m = V(425 + k); R = np.random.default_rng(50 + k); D = R.normal(size=(13, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; O = R.uniform(.95, 1.35, 13); S = np.array(((1.5, 1.0, 1.2), (1.1, 1.5, 1.0), (2.0, .8, 1.3))[k]); f = lambda p: np.max((p - np.array((0, .55 * S[1], 0))) / S @ D.T - O, -1) * S.min() * .9
        skin(f, (-3, -.4, -2.2), (3, 3.0, 2.2), .24 if far else .15, 70 if far else 260, lambda V_, N: rgb('#d07a52')[None] * (.90 + .10 * np.sin(V_[:, 1] * 5))[:, None], m, ao=(.2, 1), dark=.7); return flat(m)
for k in range(2):
    @thing(f'ds_tuft{k}', K, reach=170)
    def tuft(far, k=k):
        m = V(430 + k); R = m.R; c = ['#9a9a5a', '#b59a58'][k]
        for i in range(12 if far else 30): a, l = R.uniform(0, 6.28), R.uniform(.35, .85); d = np.array((math.cos(a) * .55, 1, math.sin(a) * .55)); p = np.array((R.uniform(-.2, .2), -.05, R.uniform(-.2, .2))); s = np.array((-math.sin(a), 0, math.cos(a))) * .018; m.quad(p - s, p + s, p + d * l + s * .3, p + d * l - s * .3, tint(c, R.uniform(.75, 1.25)), both=True)
        return m
@thing('ds_crate', K, reach=260, foot=.7)
def baggage(far): m = V(433); [m.box(x, y, z, w, h, d, c) for x, y, z, w, h, d, c in ((-.6, 0, 0, .9, .6, .6, '#8a5a34'), (.35, 0, .1, .8, .5, .7, '#a8703a'), (-.1, .55, .05, .8, .5, .5, '#6a4428'))]; [m.lathe(x, 0, z, [(.1, 0), (.26, .3), (.2, .62), (.1, .7)], 7, '#c07a4a') for x, z in ((1.2, -.2), (1.5, .4))]; m.lathe(-1.5, .2, .1, [(.2, -.6), (.2, .6)], 8, '#a8322a', axis=(0, 0, 1)); return m
