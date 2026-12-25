#!/usr/bin/env python3
"""[hellsgate treatment, 25 Dec 2026] What stands beside the dirt road through Hell's Gate, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): the park's gate of stone and
thatch, the ranger's post with bikes for hire, painted wooden signs, thatched shelters, a leopard on a thorn's bough, dead trees with vultures, termite mounds, a buffalo's skull, hyrax on their rocks, warm mud and crusted ground round the
vents, water holes, the rim's board and its telescope. Lettering is plain place names; no real firm's.      python3 tools/hellsgate/kit.py [-v]      → models/hellsgate/street.json
A model's front is −z; y up; metres. The savanna's own things (thorn boughs, termite mounds, shelters, water holes, dead trees) are made to be used by Iten too: load this kit in its scene's "roadKit"."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
STONE, STONE2, WOOD, WOOD2, THATCH, THATCH2, GREEN, CREAM, DARK, BARK = '#8a5a44', '#6e4636', '#7a5638', '#5c4029', '#a88a52', '#86693a', '#38523a', '#f0e6cc', '#241c17', '#8a7a64'
SKIN = ('#5a3b2a', '#6b4632', '#4a3023')
N = lambda far, a, b: b if far else a


def thing(name, reach=160, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def hull(m, x, y, z, sx, sy, sz, col, seed, n=20, spread=.10):
    """a stone with broken faces: the hull of a few points"""
    from scipy.spatial import ConvexHull
    R = np.random.default_rng(seed); v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v = v * R.uniform(1 - spread * 1.8, 1 + spread * .6, n)[:, None] * (sx, sy, sz) + (x, y, z); h = ConvexHull(v)
    for q, e in zip(h.simplices, h.equations): p = v[q]; o = e[:3]; p = p if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), o) > 0 else p[::-1]; m.add(list(p), [tuple(o)] * 3, rgb(col) * (.82 + .24 * max(0, o[1])) * R.uniform(.92, 1.08), [0, 1, 2])


def thatch(m, x, y, z, r, h, far, seed=1, eave=.35):
    """a round roof of grass in four worn layers, ragged at the eaves"""
    n = N(far, 18, 9); R = np.random.default_rng(seed); L = N(far, 4, 1)
    for i in range(L):
        a, b = i / L, (i + 1) / L; r0, r1 = r * (1 - a) + .05, r * (1 - b) + .05; c = tint((THATCH, THATCH2)[i % 2], R.uniform(.95, 1.08)); m.lathe(x, y + h * a - eave * (i == 0), z, [(r0 + .10, 0), (r0 + .08, .10), (r1, h * (b - a) + eave * (i == 0))], n, c)
    m.lathe(x, y - eave + .01, z, [(.05, h * .55), (r + .08, 0)], n, tint(THATCH2, .55)); m.lathe(x, y + h - .12, z, [(.22, 0), (.18, .32), (.02, .42)], 8, THATCH2)


def person(m, far, x, y, z, yaw=0., shirt='#5f6b45', legs='#4a4a36', hat='#5f6b45', skin=0, k=1.04, arm=0., wide=True):
    """a man or woman standing; no face, as all small figures"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 7, 4); cone = lambda a, b, r0, r1, col: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, col); sk = SKIN[skin % 3]
    for q in (-1, 1): cone((q * .10, 0, .03 * q), (q * .09, .84, 0), .062, .092, legs); m.box(*w(q * .10, 0, -.05), .10 * k, .08 * k, .27 * k, '#2a2018', yaw)
    cone((0, .82, 0), (0, 1.40, 0), .165, .195, shirt); cone((0, 1.40, 0), (0, 1.49, 0), .19, .065, shirt)
    for q in (-1, 1): up = arm if q > 0 else 0; cone((q * .22, 1.39, 0), (q * (.29 + .08 * up), 1.13 + .30 * up, -.06), .062, .055, shirt); cone((q * (.29 + .08 * up), 1.13 + .30 * up, -.06), (q * (.26 + .12 * up), .90 + .82 * up, -.14), .045, .04, sk)
    m.ball(*w(0, 1.62, 0), .112 * k, sk, n, sy=1.15)
    if hat: m.lathe(*w(0, 1.68, 0), [(.21 * k if wide else .125 * k, 0), (.12 * k, .03 * k), (.115 * k, .11 * k), (.001, .13 * k)], n, hat)


def bike(m, x, y, z, yaw, col, far, lean=0.):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d=0.: (x + a * c + (d + lean * b) * s, y + b, z - a * s + (d + lean * b) * c); n = N(far, 5, 3); r = lambda a, b, t=.022, q=col: m.rod(w(*a), w(*b), t, t, n, q)
    for a in (-.54, .54):
        k = N(far, 16, 8); pts = [w(a + .34 * math.cos(t), .35 + .34 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, k + 1)]; [m.rod(p, q, .024, .024, N(far, 4, 3), '#1c1a18') for p, q in zip(pts, pts[1:])]
        if not far: [m.rod(w(a, .35), w(a + .33 * math.cos(t), .35 + .33 * math.sin(t)), .004, .004, 3, '#b8b4aa') for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
    r((.54, .35), (.42, .92)); r((.44, .82), (-.12, .78)); r((.46, .70), (-.05, .32)); r((-.05, .32), (-.16, .90)); r((-.54, .35), (-.05, .32), .016); r((-.54, .35), (-.13, .78), .014); r((.42, .92, -.26), (.42, .92, .26), .016, '#1c1a18'); m.box(*w(-.17, .90), .26, .05, .12, '#1c1a18', yaw)


# -------------------------------------------------------------------------------------------------------------- the gate
@thing('gate', 1400, .4)
def gate(far):      # Elsa Gate over the road: two round towers of red stone under thatch, a great lintel of trunks between them, the park's name on it both ways
    m = M(1); n = N(far, 16, 8); R = np.random.default_rng(3); X = 9.3
    for q in (-1, 1):
        m.lathe(q * X, -1.5, 0, [(2.35, 0), (2.25, 1.8), (2.0, 5.6), (1.95, 6.1)], n, STONE)
        if not far:
            for i in range(120): a = R.uniform(0, 6.283); y = R.uniform(-.1, 5.6); r = 2.25 - .055 * y; hull(m, q * X + math.cos(a) * r, y, math.sin(a) * r, .30, .22, .30, ('#9a6a50', '#7c4e3c', '#a87a5c', '#8a5a44')[i % 4], 100 + i, 9)
        thatch(m, q * X, 4.75, 0, 3.1, 2.7, far, 5 + q); m.box(q * X, 0, -2.18, 1.05, 2.1, .3, WOOD2); m.box(q * X, 2.9, -2.02, .8, .7, .3, DARK)
        for z in (-.75, .75): m.rod((q * 6.6, -.8, z), (q * 6.6, 5.9, z), .24, .20, N(far, 8, 5), WOOD)
    for z in (-.75, .75): m.rod((-8.2, 5.75, z), (8.2, 5.75, z), .26, .26, N(far, 9, 5), WOOD); m.rod((-7.6, 7.45, z), (7.6, 7.45, z), .20, .20, N(far, 8, 5), WOOD2)
    [m.rod((x, 5.75, z), (x * .96, 7.45, z), .12, .12, 6, WOOD2) for x in (-6.6, -3.3, 0, 3.3, 6.6) for z in (-.75, .75)]
    for k in range(N(far, 7, 3)): a = k / N(far, 7, 3); L = 8.6 - .3 * a; [m.quad((-L, 7.5 + a * 1.1, q * (1.7 - 1.55 * a)), (L, 7.5 + a * 1.1, q * (1.7 - 1.55 * a)), (L, 7.5 + (a + 1 / N(far, 7, 3)) * 1.1, q * (1.7 - 1.55 * (a + 1 / N(far, 7, 3)))), (-L, 7.5 + (a + 1 / N(far, 7, 3)) * 1.1, q * (1.7 - 1.55 * (a + 1 / N(far, 7, 3)))), tint((THATCH, THATCH2)[k % 2], 1.02), both=True) for q in (-1, 1)]
    m.box(0, 5.95, -.98, 9.6, 1.35, .12, GREEN); m.box(0, 5.95, .98, 9.6, 1.35, .12, GREEN); [m.box(0, y, z, 9.9, .10, .2, WOOD2) for y in (5.88, 7.28) for z in (-.98, .98)]
    if not far:
        write(m, 'HELL’S GATE', 0, 6.28, -1.06, .70, CREAM, most=8.6); b = M(2); write(b, 'HELL’S GATE', 0, 6.28, -1.06, .70, CREAM, most=8.6); m.add([(-v[0], v[1], -v[2]) for v in b.V], [(-v[0], v[1], -v[2]) for v in b.N], np.array(b.C), b.I)
    for q in (-1, 1): m.rod((q * 6.0, 0, -1.6), (q * 6.0, 1.1, -1.6), .16, .16, 8, '#c8c0ae'); m.rod((q * 6.0, 1.0, -1.6), (q * 6.3, 5.0, -1.6), .06, .05, 6, '#d8d2c2'); [m.rod((q * (6.0 + .07 * k), 1.0 + k * .92, -1.6), (q * (6.0 + .07 * (k + .5)), 1.0 + (k + .5) * .92, -1.6), .066, .064, 6, '#b8322a') for k in range(4)]      # (its two booms, raised)
    return m


@thing('drywall', 420, .2)
def drywall(far):      # 4 m of low red stone wall beside the gate
    m = M(4); R = np.random.default_rng(8); m.box(0, -.8, 0, 4.1, 1.75, .55, STONE2)
    for i in range(N(far, 34, 8)): hull(m, R.uniform(-1.95, 1.95), R.uniform(.0, .95), R.uniform(-.2, .2), R.uniform(.24, .42), R.uniform(.16, .26), .34, ('#9a6a50', '#7c4e3c', '#a87a5c', '#8a5a44')[i % 4], 300 + i, N(far, 12, 8))
    return m


@thing('post', 700, .3)
def post(far):      # the ranger's post: a round hut and a long veranda of poles under thatch, bikes for hire along it
    m = M(5); n = N(far, 16, 8); m.lathe(-3.6, -1.2, 3.2, [(2.7, 0), (2.7, 3.7)], n, '#b98a62'); m.lathe(-3.6, 0, 3.2, [(2.73, 0), (2.73, .7)], n, '#7c4e3c'); thatch(m, -3.6, 2.6, 3.2, 3.6, 2.5, far, 11); m.box(-3.6, 0, .52, 1.0, 2.0, .2, WOOD2); m.box(-5.2, 1.1, 1.05, .8, .7, .3, DARK, .6)
    [m.rod((x, -.4, z), (x, 2.5 + .35 * (z > 2), z), .09, .08, 6, WOOD) for x in (0, 2.4, 4.8, 7.2) for z in (.4, 3.6)]
    for q in range(N(far, 5, 2)): a, b = q / N(far, 5, 2), (q + 1) / N(far, 5, 2); [m.quad((-.7, 2.3 + 1.7 * a, 2 + s * (2.5 - 2.4 * a)), (7.9, 2.3 + 1.7 * a, 2 + s * (2.5 - 2.4 * a)), (7.8, 2.3 + 1.7 * b, 2 + s * (2.5 - 2.4 * b)), (-.6, 2.3 + 1.7 * b, 2 + s * (2.5 - 2.4 * b)), tint((THATCH, THATCH2)[q % 2], 1), both=True) for s in (-1, 1)]
    m.box(3.6, 0, 3.7, 8.0, 1.0, .12, WOOD); [bike(m, .5 + i * 1.15, .0, 2.4, 1.35, c, far, .12) for i, c in enumerate(('#b8322a', '#2f6a92', '#d9a53a', '#3c7a58', '#c8552f', '#2f6a92'))]
    m.box(3.6, 2.35, -.35, 4.6, .62, .08, GREEN); (not far) and write(m, 'BIKES FOR HIRE', 3.6, 2.51, -.41, .32, CREAM, most=4.2); person(m, far, 6.6, 0, -.5, .3, skin=1); person(m, far, -1.4, 0, -.7, -.5, '#c8a878', '#5a4a3a', '#e8dcc0', 2); return m


def arrow(m, y, text, side, far, w=2.7, col=GREEN):
    m.box(side * .28, y, 0, w, .40, .07, col); x = side * (w / 2 + .28); m.add([(x, y, -.035), (x, y + .40, -.035), (x + side * .30, y + .20, -.035)], [(0, 0, -1)] * 3, rgb(col), [0, 1, 2] if side < 0 else [0, 2, 1]); m.add([(x, y, .035), (x, y + .40, .035), (x + side * .30, y + .20, .035)], [(0, 0, 1)] * 3, rgb(col), [0, 2, 1] if side < 0 else [0, 1, 2]); (not far) and write(m, text, side * .28, y + .10, -.075, .22, CREAM, most=w * .92)


def signpost(name, rows):
    @thing(name, 260, .5)
    def f(far):
        m = M(20); m.rod((0, -.6, 0), (0, .55 + .5 * len(rows) + .5, 0), .10, .085, N(far, 8, 5), WOOD); hull(m, .15, .05, .1, .42, .28, .4, STONE, 21, 12); hull(m, -.3, .02, -.1, .3, .22, .3, '#9a6a50', 22, 12); [arrow(m, .75 + .5 * i, t, s, far) for i, (t, s) in enumerate(rows[::-1])]; return m
signpost('sign_a', (('FISCHER’S TOWER', -1), ('CENTRAL TOWER', 1), ('THE GORGE', 1)))
signpost('sign_b', (('CENTRAL TOWER', 1), ('THE GORGE', -1), ('BUFFALO CIRCUIT', 1)))
signpost('sign_c', (('ELSA GATE', 1), ('BUFFALO CIRCUIT', -1)))


def board(name, big, small, w=3.4):
    @thing(name, 300, .5)
    def f(far):
        m = M(24); [m.rod((q * w * .42, -.6, 0), (q * w * .42, 2.1, 0), .09, .08, N(far, 7, 5), WOOD) for q in (-1, 1)]; m.box(0, .85, 0, w, 1.15, .09, GREEN); m.box(0, 2.0, 0, w + .3, .10, .20, WOOD2)
        if not far: write(m, big, 0, 1.42, -.075, .36, CREAM, most=w * .9); write(m, small, 0, 1.02, -.075, .22, '#e0c890', most=w * .9)
        return m
    return f
board('board_animals', 'ANIMALS HAVE', 'RIGHT OF WAY'); board('board_rim', 'BUFFALO CIRCUIT', 'THE RIM  2,213 m', 3.8); board('board_steam', 'HOT GROUND', 'STAY ON THE ROAD')


@thing('banda', 520, .5)
def banda(far):      # a thatched shelter with a table under it
    m = M(27); [m.rod((math.cos(a) * 2.2, -.5, math.sin(a) * 2.2), (math.cos(a) * 2.1, 2.45, math.sin(a) * 2.1), .10, .09, N(far, 7, 5), WOOD) for a in np.linspace(0, 6.283, 7)[:-1]]; thatch(m, 0, 2.5, 0, 3.0, 2.0, far, 28); m.box(0, .72, 0, 1.9, .08, .9, WOOD); [m.box(q * .7, 0, 0, .12, .72, .6, WOOD2) for q in (-1, 1)]; [m.box(0, .42, q * .85, 1.9, .07, .32, WOOD) for q in (-1, 1)]; [m.box(p * .7, 0, q * .85, .1, .42, .25, WOOD2) for q in (-1, 1) for p in (-1, 1)]; return m


# -------------------------------------------------------------------------------------------------------------- trees that carry something
def bough(m, pts, r, n, col=BARK):
    for i, (a, b) in enumerate(zip(pts, pts[1:])): k = len(pts) - 1; q = r * (1 - .75 * i / k); m.rod(a, b, q, r * (1 - .75 * (i + 1) / k), n, col); m.ball(*a, q * 1.0, col, n)      # (a knot at every joint, so that none stands open)


def leopard(m, x, y, z, yaw, k, far):
    """lying along a bough, chin on it, paws and tail hanging"""
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 10, 6); C, L, D = '#c08a4c', '#e6d3ae', '#2a1c12'; rod = lambda a, b, r0, r1, q=C: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, q)
    rod((0, .20, -.42), (0, .22, .42), .17, .19); m.ball(*w(0, .22, .44), .20 * k, C, n); m.ball(*w(0, .22, -.42), .185 * k, C, n); rod((0, .26, -.50), (0, .33, -.76), .13, .11); m.ball(*w(0, .36, -.86), .135 * k, C, n, sy=.95); m.ball(*w(0, .31, -.98), .072 * k, L, n); m.ball(*w(0, .33, -1.045), .022 * k, D, 5)
    for q in (-1, 1): m.ball(*w(q * .085, .47, -.82), .042 * k, C, 6); m.ball(*w(q * .055, .385, -.985), .017 * k, D, 5); rod((q * .15, .16, -.36), (q * .20, -.28, -.42), .070, .052); m.ball(*w(q * .20, -.31, -.44), .062 * k, L, 6); rod((q * .16, .16, .40), (q * .24, -.26, .34), .085, .055); m.ball(*w(q * .24, -.29, .32), .064 * k, L, 6)
    T = [(0, .20, .62), (.05, .06, .80), (.08, -.28, .88), (.06, -.62, .86), (.10, -.80, .74)]; [rod(a, b, .045, .040, (C, C, C, D)[i]) for i, (a, b) in enumerate(zip(T, T[1:]))]
    if not far:
        R = np.random.default_rng(9)
        for i in range(170):
            t = R.uniform(-.55, .60); a = R.uniform(-1.9, 1.9); r = .19 - .03 * abs(t); p = w(math.sin(a) * r * 1.02, .215 + math.cos(a) * r * 1.02, t); m.ball(*p, R.uniform(.014, .024) * k, D, 5)
        for i in range(16): a = R.uniform(-1.6, 1.6); m.ball(*w(math.sin(a) * .13, .37 + math.cos(a) * .125, -.86 + R.uniform(-.05, .09)), .012 * k, D, 4)


@thing('leopardtree', 700, .8)
def leopardtree(far):      # an old thorn half bare: a stout trunk that parts low down, one great level bough along the road, the leopard asleep on it, side on to the rider
    m = M(30); n = N(far, 12, 6); R = np.random.default_rng(31); m.lathe(0, -.6, 0, [(.92, 0), (.62, .7), (.50, 1.5), (.45, 2.2), (.40, 2.75)], n, BARK)
    B = ([(0, 2.3, 0), (1.1, 3.05, -.5), (2.6, 3.35, -.8), (4.6, 3.45, -1.0), (6.4, 3.9, -1.1), (7.8, 4.9, -1.0)], [(0, 2.3, 0), (-.5, 3.9, .3), (-1.6, 5.5, .7), (-3.1, 6.5, .9), (-4.6, 7.0, .8)], [(0, 2.4, 0), (.25, 4.2, .6), (.9, 6.0, 1.4), (1.9, 7.1, 2.1)], [(-.3, 3.4, .1), (-.7, 5.0, -.9), (-1.0, 6.6, -1.7), (-1.5, 7.4, -2.2)], [(4.6, 3.45, -1.0), (5.0, 4.7, -.4), (5.9, 5.9, 0)])
    for k, p in enumerate(B): bough(m, p, (.42, .34, .28, .24, .15)[k], n)
    from skaneateles.kit import leafs
    for cx, cy, cz, r in ((-4.0, 7.1, .8, 3.0), (1.6, 7.35, 1.9, 2.8), (-1.4, 7.65, -2.0, 2.6), (6.0, 6.05, .1, 1.9), (7.7, 5.1, -1.0, 1.3)):      # flat crowns of small leaf, open to the light
        for i in range(N(far, 9, 4)): a = i * 2.4 + R.uniform(0, .6); d = r * .82 * math.sqrt((i + .4) / N(far, 9, 4)); leafs(m, cx + math.cos(a) * d, cy + R.uniform(-.10, .16) - .045 * d, cz + math.sin(a) * d, r * .40, r * .13, r * .36, 46, far, ('#6b7a3a', '#5c6c32', '#80893f')[i % 3], .17, core=.62)
        [m.rod((cx * .82, cy - .9, cz * .8), (cx + math.cos(a) * r * .7, cy - .06, cz + math.sin(a) * r * .7), .055, .02, 4, BARK) for a in np.linspace(0, 6.283, N(far, 8, 4))[:-1]]
    leopard(m, 3.65, 3.62, -.93, math.radians(-86), 1.9, far); return m


def vulture(m, x, y, z, yaw, k, far, spread=False):
    c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c + d * s) * k, y + b * k, z + (-a * s + d * c) * k); n = N(far, 8, 5); B, G = '#4a392c', '#d8c8ae'
    m.rod(w(0, .16, .10), w(0, .58, -.04), .15 * k, .17 * k, n, B); m.ball(*w(0, .60, -.03), .17 * k, B, n); m.lathe(*w(0, .70, -.06), [(.13 * k, 0), (.10 * k, .08 * k)], n, G); m.rod(w(0, .72, -.08), w(0, .86, -.20), .045 * k, .04 * k, 5, '#b8907c'); m.ball(*w(0, .87, -.22), .06 * k, '#b8907c', 6); m.rod(w(0, .86, -.26), w(0, .81, -.35), .025 * k, .012 * k, 4, DARK); m.rod(w(0, .16, .16), w(0, -.12, .30), .09 * k, .05 * k, 5, '#33261d'); [m.rod(w(q * .06, .18, .02), w(q * .07, 0, 0), .02 * k, .02 * k, 4, '#8a7a64') for q in (-1, 1)]
    for q in (-1, 1):
        if spread: [m.quad(w(q * (.12 + .32 * i), .64 + .10 * math.sin(i * .8), .02), w(q * (.12 + .32 * i), .28 + .06 * i, .10), w(q * (.44 + .32 * i), .32 + .06 * i, .10), w(q * (.44 + .32 * i), .64 + .10 * math.sin((i + 1) * .8), .02), (B, '#3c2e23', '#241b14')[i], both=True) for i in range(3)]
        else: m.rod(w(q * .13, .62, .0), w(q * .10, .10, .22), .09 * k, .05 * k, 5, '#3c2e23')


def deadtree(name, seed, birds):
    @thing(name, 620, .6)
    def f(far):      # a dead thorn, silver, vultures on its arms
        m = M(seed); R = np.random.default_rng(seed); n = N(far, 8, 5); C = '#a3968a'; m.lathe(0, -.5, 0, [(.55, 0), (.34, .6), (.27, 2.4)], n, C); T = []
        for i in range(5): a = i / 5 * 6.283 + R.uniform(-.4, .4); L = R.uniform(1.8, 3.2); h = 1.8 + i * .45; b = (math.cos(a) * L * .5, h + .9, math.sin(a) * L * .5); e = (math.cos(a) * L, h + R.uniform(1.3, 2.2), math.sin(a) * L); bough(m, [(0, h - .2, 0), b, e], .17, n, C); T += [b, e]; [m.rod(e, (e[0] + R.uniform(-.7, .7), e[1] + R.uniform(.2, .9), e[2] + R.uniform(-.7, .7)), .035, .008, 4, C) for _ in range(N(far, 3, 1))]
        bough(m, [(0, 1.9, 0), (.12, 4.0, .1), (-.1, 5.4, 0)], .25, n, C); T.append((-.1, 5.4, 0))
        for i in range(birds): p = T[(i * 2 + 1) % len(T)]; vulture(m, p[0], p[1] - .02, p[2], R.uniform(-.6, .6), 1.35, far, i == 1)
        return m
deadtree('deadtree0', 41, 4); deadtree('deadtree1', 43, 0); deadtree('deadtree2', 47, 2)


# -------------------------------------------------------------------------------------------------------------- small finds and ground
def mound(name, seed, h, r):
    @thing(name, 420, .7)
    def f(far):      # a termites' castle of red earth: one skin over a few leaning chimneys
        m = M(seed); R = np.random.default_rng(seed); n = N(far, 22, 10); L = N(far, 14, 6); S = [(0, 0, 1., 1.)] + [(R.uniform(-.55, .55) * r, R.uniform(-.55, .55) * r, R.uniform(.45, .78), R.uniform(.5, .7)) for _ in range(3)]
        for sx, sz, k, w in S:
            V, C, I = [], [], []; ph = R.uniform(0, 6.28, 4); lx, lz = R.uniform(-.12, .12, 2)
            for j in range(L + 1):
                t = j / L; y = h * k * t - .4 * (1 - t); q = r * w * ((1 - t) ** .75 * .82 + .16 * (1 - t ** 3)) * (1 + .10 * math.sin(t * 17 + ph[3]))
                for i in range(n): a = i / n * 6.283; e = q * (1 + .16 * math.sin(3 * a + ph[0] + t * 2) + .10 * math.sin(5 * a + ph[1] - t * 3)); V.append((sx + math.cos(a) * e + lx * y, y, sz + math.sin(a) * e + lz * y)); C.append(rgb('#9c5636') * (.80 + .28 * t + .08 * math.sin(7 * a + t * 9 + ph[2])))
            for j in range(L):
                for i in range(n): a, b = j * n + i, j * n + (i + 1) % n; I += [a, a + n, b, b, a + n, b + n]
            V = np.array(V); T = np.array(I).reshape(-1, 3); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); nn = np.zeros_like(V); [np.add.at(nn, T[:, q], fn) for q in range(3)]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; m.add(V, nn, np.array(C), I)
        return m
mound('mound0', 51, 3.4, 1.3); mound('mound1', 53, 2.2, 1.0); mound('mound2', 57, 4.6, 1.5)


@thing('skull', 90, .4)
def skull(far):      # a buffalo's skull on a stone, larger than life
    m = M(60); hull(m, 0, .15, 0, .75, .42, .6, STONE, 61, 18); W = '#eadfc6'; n = N(far, 9, 5); m.rod((0, .72, .16), (0, .50, -.62), .24, .13, n, W); m.ball(0, .76, .16, .26, W, n, sy=.85); m.lathe(0, .84, .12, [(.27, 0), (.30, .06), (.20, .13)], n, '#6a6054'); [m.ball(q * .19, .70, -.10, .065, DARK, 6) for q in (-1, 1)]; [m.ball(q * .06, .50, -.70, .045, DARK, 5) for q in (-1, 1)]
    for q in (-1, 1): bough(m, [(q * .16, .92, .16), (q * .52, .84, .20), (q * .92, .74, .16), (q * 1.12, .92, .08), (q * 1.02, 1.22, .02)], .17, n, '#4a4238')
    return m


@thing('hyrax', 110, .5)
def hyrax(far):      # a family of rock hyrax warming themselves on a boulder
    m = M(63); hull(m, 0, .35, 0, 1.7, .85, 1.15, STONE, 64, 26); hull(m, 1.5, .1, .5, .9, .55, .8, '#7c4e3c', 65, 20); R = np.random.default_rng(66)
    for x, y, z, a in ((-.55, 1.02, -.15, .3), (.05, 1.12, .05, -.5), (.55, 1.02, -.3, .1), (1.45, .58, .35, .9), (-.05, 1.10, -.55, 0)):
        c, s = math.cos(a), math.sin(a); w = lambda p, q, r: (x + p * c + r * s, y + q, z - p * s + r * c); n = N(far, 8, 5); m.rod(w(0, .15, .20), w(0, .20, -.12), .15, .13, n, '#7d6246'); m.ball(*w(0, .16, .22), .155, '#7d6246', n); m.ball(*w(0, .30, -.22), .105, '#8a6e50', n); m.ball(*w(0, .275, -.31), .055, '#5c4836', 6); [m.ball(*w(q * .075, .385, -.18), .032, '#5c4836', 5) for q in (-1, 1)]; [m.ball(*w(q * .055, .32, -.295), .014, DARK, 4) for q in (-1, 1)]
    return m


def pool(name, r, kind):
    @thing(name, 520, 0)
    def f(far):      # a round of warm mud, a crust round a vent, or a water hole, lying on the ground: rings with a ragged edge
        m = M(70 + len(name)); n = N(far, 40, 16); R = np.random.default_rng(71 + int(r * 10)); ph = R.uniform(0, 6.28, 5); e = lambda a: 1 + .11 * math.sin(2 * a + ph[0]) + .08 * math.sin(3 * a + ph[1]) + .05 * math.sin(7 * a + ph[2]) + .03 * math.sin(13 * a + ph[3])
        K = {'mud': (('#8f5a3c', 1.28, .02, 0), ('#6a4532', 1.06, .06, 0), ('#4d3428', .97, -.02, .35), ('#5a4032', .60, .00, .45), ('#6b4d3c', .28, .03, .4)), 'crust': (('#a5623c', 1.3, .01, 0), ('#c9a06a', 1.0, .05, 0), ('#e2cf9a', .72, .09, 0), ('#d8b84e', .46, .13, 0), ('#efe6cc', .26, .17, 0), ('#5a4438', .11, .06, 0)), 'water': (('#7d5238', 1.30, .03, 0), ('#5f4231', 1.10, .02, .1), ('#4a5a52', .98, -.05, .9), ('#5f7a80', .72, -.05, 1.), ('#7b98a4', .40, -.05, 1.))}[kind]
        V, C, G = [], [], []
        for col, k, y, g in K:
            for i in range(n): a = i / n * 6.283; q = r * k * (e(a) if k > .2 else 1); V.append((math.cos(a) * q, y + .02, math.sin(a) * q)); C.append(rgb(col) * R.uniform(.96, 1.04)); G.append(g)
        V.append((0, K[-1][2] + (-.25 if kind == 'crust' else 0) + .02, 0)); C.append(rgb(K[-1][0])); L = len(K)
        for j in range(L - 1):
            I = [t for i in range(n) for t in (j * n + i, (j + 1) * n + i, j * n + (i + 1) % n, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n)]; ids = sorted(set(I)); at = {v: q for q, v in enumerate(ids)}; m.add([V[v] for v in ids], [(0, 1, 0)] * len(ids), np.array([C[v] for v in ids]), [at[v] for v in I], gloss=(K[j][3] + K[j + 1][3]) / 2)
        m.add([V[(L - 1) * n + i] for i in range(n)] + [V[-1]], [(0, 1, 0)] * (n + 1), np.array([C[(L - 1) * n + i] for i in range(n)] + [C[-1]]), [t for i in range(n) for t in (i, n, (i + 1) % n)], gloss=K[-1][3])
        if kind != 'crust': [hull(m, math.cos(a) * r * 1.18, .1, math.sin(a) * r * 1.18, R.uniform(.25, .7), R.uniform(.2, .4), R.uniform(.25, .6), STONE, 80 + i, 12) for i, a in enumerate(R.uniform(0, 6.283, N(far, 9, 4)))]
        else: [hull(m, math.cos(a) * r * q, .06, math.sin(a) * r * q, R.uniform(.12, .4), R.uniform(.1, .26), R.uniform(.12, .4), ('#c9a06a', '#9a5a3a', '#e2cf9a')[i % 3], 120 + i, 10) for i, (a, q) in enumerate(zip(R.uniform(0, 6.283, N(far, 16, 5)), R.uniform(.3, 1.2, 16)))]
        return m
pool('mudhole', 7.5, 'mud'); pool('waterhole', 11., 'water')


def disc(m, s, x, z, prof, n, cols, y=.45):
    """a wheel lying on its axle, its outer face on the side s; prof [(radius, out)]"""
    A = np.linspace(0, 6.283, n + 1)
    for (r0, o0), (r1, o1), c in zip(prof, prof[1:], cols):
        for a, b in zip(A, A[1:]): v = lambda r, o, t: (s * (x + o), y + r * math.sin(t), z + r * math.cos(t)); m.quad(v(r0, o0, a), v(r0, o0, b), v(r1, o1, b), v(r1, o1, a), c, both=True)


def safari(k, col, trim):
    def f(far):      # an open game-drive car, long wheelbase: a canvas roof on hoops, three rows, people standing up to look
        m = M(130 + k); n = N(far, 14, 8); W = .86; m.box(0, .62, .15, 1.74, .56, 3.5, col); m.box(0, .62, -1.98, 1.62, .50, .80, col); m.box(0, 1.10, -1.95, 1.50, .10, .86, trim); m.box(0, .50, .1, 1.30, .16, 4.0, DARK); m.box(0, .52, -2.46, 1.72, .17, .13, DARK); m.box(0, .54, 1.96, 1.66, .13, .10, DARK); m.box(0, 1.13, .15, 1.80, .07, 3.54, trim); m.box(0, .74, -2.40, 1.0, .30, .06, DARK)
        for s in (-1, 1):
            m.ball(s * .60, .90, -2.41, .115, CREAM, 8); m.box(s * .80, .78, -1.95, .20, .12, .95, trim)
            for z in (-1.62, 1.18): disc(m, s, .64, z, [(0, 0), (.38, 0), (.45, .05), (.45, .21), (.39, .26), (.25, .27), (.24, .24), (.12, .24), (.10, .29), (0, .29)], n, ['#1c1a19'] * 5 + ['#9a968a'] * 5); m.rod((s * .872, .45, z - .56), (s * .872, .98, z - .34), .05, .05, 4, DARK); m.rod((s * .872, .98, z - .34), (s * .872, .98, z + .34), .05, .05, 4, DARK); m.rod((s * .872, .98, z + .34), (s * .872, .45, z + .56), .05, .05, 4, DARK); m.box(s * .868, .62, z, .02, .36, .86, '#15120f')
            for z in (-1.42, -.25, .85, 1.86): m.rod((s * W, 1.15, z), (s * W, 2.28, z), .028, .028, 5, DARK)
            m.rod((s * W, 1.55, -1.42), (s * W, 1.55, 1.86), .022, .022, 5, DARK)
        m.quad((-W, 1.18, -1.44), (W, 1.18, -1.44), (W, 1.72, -1.34), (-W, 1.72, -1.34), '#9fb4b8', both=True); m.box(0, 2.28, .22, 1.92, .09, 3.5, '#c9b88f'); m.box(0, 2.36, .22, 1.70, .05, 3.3, '#d8c9a2')
        for z in (-.62, .42, 1.42): m.box(0, 1.12, z, 1.5, .16, .42, '#4a4338'); m.box(0, 1.2, z + .24, 1.5, .42, .10, '#4a4338')
        for x, z, a, sh, ht in ((-.42, -.72, 0, '#8a8560', '#38523a'), (.40, .30, 40, '#d9d2bd', '#c8a262'), (-.38, .38, 70, '#2f6a92', None), (.42, 1.32, 60, '#c8552f', '#e8dcc0')): person(m, far, x, .62, z, a, sh, '#4a4338', ht, k, arm=.5)
        return m
    return f


thing('safari0', 240, .5)(safari(0, '#7d7a55', '#8f8c66')); thing('safari1', 240, .5)(safari(1, '#c9bd98', '#d6cbaa'))


@thing('ranger', 220, .5)
def ranger(far):      # a ranger who has stopped with his bicycle to look
    m = M(95); person(m, far, .55, 0, .15, .5, arm=.75, skin=0); bike(m, -.35, 0, 0, .15, '#38523a', far, .06); m.rod((.55, 0, .7), (.62, 1.5, .55), .02, .02, 4, WOOD); return m


@thing('scope', 200, .4)
def scope(far):      # the rim's telescope on its stone
    m = M(97); hull(m, 0, .3, 0, .55, .6, .5, STONE, 98, 18); m.rod((0, .7, 0), (0, 1.3, 0), .05, .05, 6, '#4a4a46'); m.rod((0, 1.36, .30), (0, 1.46, -.42), .075, .10, N(far, 10, 6), '#4a5a50'); return m


for k, (sh, lg, ht) in enumerate((('#c8552f', '#3a4a5a', None), ('#d9a53a', '#5a4a3a', '#e8dcc0'), ('#2f6a92', '#4a4036', None), ('#efe6d2', '#38523a', '#c8a262'))):      # walkers and picnickers
    thing(f'walker{k}', 180, .5)((lambda k, sh, lg, ht: lambda far: (lambda m: (person(m, far, 0, 0, 0, 0, sh, lg, ht, k, arm=(0, .8, 0, .5)[k]), m.box(.0, .95, .20, .30, .42, .18, ('#38523a', '#7a3a2a', '#3a3a3a', '#8a6a3a')[k]), m)[2])(M(110 + k)))(k, sh, lg, ht))


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Hell’s Gate: tools/hellsgate/kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/hellsgate'), exist_ok=True); f = P('models/hellsgate/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
