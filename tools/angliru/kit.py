#!/usr/bin/env python3
"""[angliru treatment, 26 Dec 2026] What stands along the Angliru as one street kit (scene "roadKit"): the seven named stones of its ramps, a shepherd's hut under broom thatch with its cheeses, cider stalls and the man who pours from over his head, apple carts, limestone blocks, Asturias's blue flag with the yellow cross. Fronts look along −z. Two levels each.
   python3 tools/angliru/kit.py [-v]      → models/angliru/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from roubaix.forms import K, FONT
from linncove.kit import person, hue
import tourmalet.kit as TM
FONT.setdefault('Ñ', FONT['N'] + [[(.15, 1.16), (.38, 1.32), (.62, 1.18), (.85, 1.34)]]); FONT.setdefault(',', [[(.5, .06), (.35, -.16)]]); FONT.setdefault('%', [[(.1, 0), (.9, 1)], [(.05, .7), (.05, .95), (.3, .95), (.3, .7), (.05, .7)], [(.7, .05), (.7, .3), (.95, .3), (.95, .05), (.7, .05)]])
for c, L in {'0': [[(.2, 0), (0, .2), (0, .8), (.2, 1), (.8, 1), (1, .8), (1, .2), (.8, 0), (.2, 0)]], '1': [[(.15, .75), (.55, 1), (.55, 0)]], '2': [[(0, .8), (.2, 1), (.8, 1), (1, .8), (1, .6), (0, 0), (1, 0)]], '3': [[(0, .9), (.2, 1), (.8, 1), (1, .82), (.8, .54), (.4, .54)], [(.8, .54), (1, .3), (.8, 0), (.2, 0), (0, .12)]],
             '4': [[(.75, 0), (.75, 1), (0, .3), (1, .3)]], '5': [[(.95, 1), (.1, 1), (.05, .56), (.75, .6), (1, .4), (1, .2), (.75, 0), (.2, 0), (0, .12)]], '6': [[(.9, .95), (.3, 1), (0, .6), (0, .2), (.2, 0), (.8, 0), (1, .2), (1, .4), (.8, .56), (.05, .5)]], '7': [[(0, 1), (1, 1), (.35, 0)]], '8': [[(.25, .54), (.05, .75), (.25, 1), (.75, 1), (.95, .75), (.75, .54), (.25, .54), (0, .28), (.2, 0), (.8, 0), (1, .28), (.75, .54)]]}.items(): FONT.setdefault(c, L)
KIT, REACH, FOOT = {}, {}, {}
LIME, LIMEL, LIMED, WOOD, WOODD, WOODL, WHITE, BLUE, GOLD, GREEN, BROOM, IRON = '#b9b4a6', '#d6d1c3', '#8c877a', '#7a5638', '#4d3626', '#a68057', '#f1ede2', '#1f66b0', '#f2c418', '#4d6a30', '#8a7448', '#2b2f33'


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


# ---- the seven stones: a slab of limestone set upright, the ramp's name and what it climbs cut in blue
NAMES = [('LES CABANES', '22 %'), ('LLAGOS', '14,5 %'), ('LOS PICONES', '20 %'), ('COBAYOS', '21,5 %'), ('LES CABRES', '23,5 %'), ('EL AVIRU', '21,5 %'), ('PIEDRUSINES', '20 %')]
def stone(i):
    def f(far):
        m = K(400 + i); R = np.random.default_rng(40 + i); w, h, d = 1.75, 3.1 + R.uniform(-.15, .25), .42; big = i == 4; k = 1.25 if big else 1.; w, h = w * k, h * k
        P = [(-w, -.8), (w, -.8), (w * R.uniform(.92, 1.0), h * .55), (w * R.uniform(.80, .92), h * .88), (w * .35, h * R.uniform(.98, 1.05)), (-w * .45, h * R.uniform(.96, 1.02)), (-w * R.uniform(.88, .98), h * .80), (-w * 1.0, h * .4)]; n = len(P); c = (0, h * .4)
        for z, s in ((-d, -1), (d, 1)): [m.tri((*c, z), (*P[j], z), (*P[(j + 1) % n], z), hue(LIMEL, LIME, .25 + .3 * (j % 2)), (0, 0, s)) for j in range(n)]
        for j in range(n): (a, b), (e, g) = P[j], P[(j + 1) % n]; m.face((a, b, -d), (e, g, -d), (e, g, d), (a, b, d), hue(LIME, LIMED, .3 * (j % 2)), (a + e, b + g - h * .8, 0))
        s, p = NAMES[i]; m.word(s, 0, h * .60, -d - .03, min(.44 * k, 2.6 * w / len(s) / .84 * .62), BLUE, bold=.19); m.word(p, 0, h * .22, -d - .03, .78 * k, BLUE, bold=.19)
        if not far: TM.boulder(m, np.array((.7, .42, .55)), 60 + i, 2, at=(-w * .9, 0, -.5)); TM.boulder(m, np.array((.5, .3, .45)), 80 + i, 2, at=(w * .95, 0, -.35))
        return m
    return f
for i in range(7): thing(f'an_piedra{i}', 420, .3)(stone(i))


def flagpole(m, far, col, cross=None, h=6.2, L=3.6, H=2.4, seed=0):      # a great flag in the wind, on a pole a fan holds up; cross: Asturias's yellow one, its arms broad at their ends, in the middle of the blue and clear of the edges
    m.rod((0, 0, 0), (0, h, 0), .06, .04, 6, WOODL); n = 9 if not far else 3; X = np.linspace(0, L, n + 1); top = h - .1; P = lambda x, y, e=0.: (x, top - H + y - .1 * x, .30 * math.sin(x * 1.9 + seed) * min(1, x / .8) + e)
    for a, b in zip(X, X[1:]): m.quad(P(a, 0), P(b, 0), P(b, H), P(a, H), col, both=True)
    if cross:
        c, y, s = L * .46, H * .56, H / 2.4
        for e in (-.035, .035):
            for dx, dy, l in ((0, 1, .78), (0, -1, 1.12), (1, 0, .74), (-1, 0, .74)):
                k = 3 if dx and not far else 1; R = np.linspace(0, l * s, k + 1); w = lambda r: (.11 + .15 * (r / (l * s)) ** 2.2) * s
                for r0, r1 in zip(R, R[1:]): m.quad(*[P(c + dx * r + dy * q, y + dy * r + dx * q, e) for r, q in ((r0, -w(r0)), (r1, -w(r1)), (r1, w(r1)), (r0, w(r0)))], cross, both=True)
    return m
thing('an_bandera0', 420, .1)(lambda far: flagpole(K(420), far, BLUE, GOLD)); thing('an_bandera1', 420, .1)(lambda far: flagpole(K(421), far, GOLD, None, 5.4, 2.8, 1.7, 1)); thing('an_bandera2', 420, .1)(lambda far: flagpole(K(422), far, BLUE, None, 5.0, 2.6, 1.7, 2))


@thing('an_teito', 900)
def teito(far):      # a shepherd's hut of the high pastures: low walls of limestone laid dry, a steep roof thatched with broom down almost to the ground
    m = K(430); w, d, y = 6.6, 5.0, 1.75; m.box(0, -1.4, d / 2, w, 1.4 + y, d, hue(LIME, '#000000', .3) if not far else LIME); far or (TM.rubble(m, -w / 2, w / 2, -.6, y, 0, LIME), [TM.rubble(m, 0, d, -.6, y, s * w / 2, LIME, s, None, 1) for s in (-1, 1)])
    rise, over = 3.5, .55; n = 12 if not far else 2      # (the thatch: lapped courses, each a tone of its own, shaggy at the hem)
    for s in (-1, 1):
        zm = d / 2; q = lambda t: (y - .35 + (rise + .35) * t, zm + s * (d / 2 + over) * (1 - t))
        for i in range(n):
            (y0, z0), (y1, z1) = q(i / n), q((i + 1) / n + (.04 if i < n - 1 else 0)); e = .14 * (n - i) / n + .05; c = hue(BROOM, ('#6f5c36', '#94804f', '#7d6a42')[i % 3], .30); m.face((-w / 2 - .4, y0, z0 + s * e), (w / 2 + .4, y0, z0 + s * e), (w / 2 + .3, y1, z1 + s * .03), (-w / 2 - .3, y1, z1 + s * .03), c, (0, 1, s)); m.face((-w / 2 - .4, y0 - .16, z0 + s * (e - .06)), (w / 2 + .4, y0 - .16, z0 + s * (e - .06)), (w / 2 + .4, y0, z0 + s * e), (-w / 2 - .4, y0, z0 + s * e), hue(BROOM, '#000000', .35), (0, 0, s))
    for t in (-1, 1): x = t * (w / 2 + .32); m.tri((x, y - .35, -over), (x, y - .35, d + over), (x, y + rise, d / 2), hue(BROOM, '#000000', .28), (t, 0, 0)); m.tri((t * w / 2, y, .1), (t * w / 2, y, d - .1), (t * w / 2, y + rise * .9, d / 2), LIME, (t, 0, 0))
    m.box(0, y + rise - .08, d / 2, w + .8, .26, .5, '#6f5c36'); far or [m.rod((x, y + rise + .1, d / 2 - .5), (x + .1, y + rise - .5, d / 2 + .75), .05, .05, 4, WOODD) for x in np.linspace(-w / 2, w / 2, 8)]
    m.F(-.55, .55, 0, 1.72, -.05, WOODD); m.box(0, 1.72, -.05, 1.6, .2, .35, LIMEL); m.box(2.0, .95, -.03, .45, .45, .08, IRON); return m


@thing('an_quesos', 240)
def cheeses(far):      # his table outside: blue cheeses in the sun, milk cans, the shepherd and his stick
    m = K(431); m.box(0, .78, 0, 2.8, .08, .9, WOODL); [m.box(s * 1.2, 0, 0, .1, .78, .7, WOOD) for s in (-1, 1)]; n = 12 if not far else 6
    for i in range(10): m.lathe(-1.1 + .55 * (i % 5), .86 + (.19 if i > 6 else 0), -.2 + .42 * (i // 5), [(.21, 0), (.23, .03), (.23, .15), (.21, .18), (.01, .18)], n, ('#d9cfae', '#b9b48e', '#a9a98f')[i % 3])
    for x in (1.9, 2.4): m.lathe(x, 0, .1, [(.20, 0), (.20, .55), (.12, .68), (.12, .78), (.16, .80), (.01, .81)], n, '#b9bec2', gloss=.5)
    person(m, -2.1, .2, .5, far, '#3f5472', '#4a4238', '#2b2f33', arms=((-.35, 1.0, -.3), (.35, 1.15, -.35))); m.rod((-1.75, 0, -.25), (-1.72, 1.45, -.2), .025, .025, 4, WOODD); return m


@thing('an_escanciador', 260)
def pourer(far):      # the cider pourer: the bottle held up over his head, the glass low by his thigh, a thin arc of cider between them; crates and a tub behind him
    m = K(432); k = 1.35      # (larger than life, or nobody sees the stream)
    T = person(m, 0, 0, 0, far, WHITE, '#23262b', '#23262b', arms=((-.22, .74, -.34), (.30, 2.02, -.22))); m.box(0, .55, -.19, .42, .55, .04, '#2f6a44')
    m.rod(T((.30, 2.02, -.22)), T((.02, 2.10, -.30)), .045, .045, 7, '#2f5a34'); m.rod(T((.02, 2.10, -.30)), T((-.10, 2.08, -.33)), .02, .02, 5, '#2f5a34'); m.lathe(*T((-.22, .74, -.36)), [(.045, 0), (.06, .17), (.05, .17), (.04, .02)], 8, '#dfe8e4', gloss=.8)
    P = [(-.10 - .12 * t ** .8, 2.08 - 1.24 * t ** 1.5, -.33 - .03 * t) for t in np.linspace(0, 1, 7 if not far else 3)]; [m.rod(T(a), T(b), .016, .012, 5, '#f0c040') for a, b in zip(P, P[1:])]
    m.V = [np.array(v) * k for v in m.V]
    m.lathe(1.5, 0, .5, [(.42, 0), (.50, .35), (.50, .60), (.42, .95), (.01, .95)], 12 if not far else 7, WOOD); [m.lathe(1.5, y, .5, [(.505, 0), (.505, .07)], 12 if not far else 7, IRON) for y in (.22, .68)]
    for i in range(3): m.box(-1.5 - .05 * i, .36 * i, .6, .95, .32, .65, (WOODL, WOOD, WOODL)[i]); far or [m.lathe(-1.9 + .2 * j, 1.0, .5 + .2 * q, [(.045, 0), (.045, .16), (.018, .24), (.018, .30), (.005, .30)], 6, '#2f5a34', gloss=.6) for j in range(4) for q in range(2)] if i == 2 else None
    return m


def awning(name, cols, goods, text):
    @thing(name, 320)
    def f(far):      # a market stall under a striped canvas
        m = K(440 + len(text)); w, d = 3.8, 2.3; [m.rod((s * w / 2, 0, z), (s * w / 2, 2.5 if z > 0 else 2.15, z), .05, .05, 5, WOODD) for s in (-1, 1) for z in (-d / 2, d / 2)]; n = 8
        for i in range(n): a, b = -w / 2 - .15 + (w + .3) * i / n, -w / 2 - .15 + (w + .3) * (i + 1) / n; m.quad((b, 2.12, -d / 2 - .45), (a, 2.12, -d / 2 - .45), (a, 2.62, d / 2 + .1), (b, 2.62, d / 2 + .1), cols[i % 2], both=True); m.quad((b, 1.86, -d / 2 - .46), (a, 1.86, -d / 2 - .46), (a, 2.12, -d / 2 - .45), (b, 2.12, -d / 2 - .45), cols[i % 2], both=True)
        m.box(0, 0, -.25, w - .3, .92, .9, WOODL); m.F(-w / 2 + .2, w / 2 - .2, .12, .82, -.72, cols[0]); m.word(text, 0, .34, -.74, .32, cols[1], bold=.18); goods(m, far, w); person(m, .3, .75, 0, far, cols[0], '#4a4238', cols[1], arms=((-.3, 1.05, -.45), (.3, 1.05, -.45))); return m
def apples(m, far, w): [(m.box(x, .92, -.3, .82, .16, .7, WOOD), [m.ball(x - .28 + .19 * (i % 4), 1.12, -.52 + .20 * (i // 4), .10, ('#c43a2a', '#d9a53a', '#8fae3c')[(i + j) % 3], 6 if not far else 4) for i in range(16 if not far else 8)]) for j, x in enumerate((-1.25, -.35, .55, 1.35))]
def bottles(m, far, w): [m.lathe(-1.5 + .2 * i, .92, -.45 + .24 * j, [(.05, 0), (.05, .22), (.02, .31), (.02, .38), (.005, .38)], 6, '#2f5a34', gloss=.6) for i in range(16 if not far else 8) for j in range(2)]
def bread(m, far, w): [m.ball(-1.4 + .4 * i, 1.02, -.42 + .3 * j, .19, ('#c08a4a', '#a8703a')[(i + j) % 2], 8 if not far else 5, sy=.6) for i in range(8) for j in range(2)]
awning('an_puestu0', (BLUE, WHITE), bottles, 'SIDRA'); awning('an_puestu1', ('#a8342c', WHITE), apples, 'MAZANES'); awning('an_puestu2', (GREEN, WHITE), bread, 'PAN')


@thing('an_carru', 260)
def cart(far):      # an apple cart in the orchard, heaped red and yellow, ladders in the grass
    m = K(450); m.box(0, .72, 0, 2.9, .10, 1.5, WOOD); [m.box(0, .82, s * .74, 2.9, .5, .07, WOODL) for s in (-1, 1)]; [m.box(s * 1.42, .82, 0, .07, .5, 1.5, WOODL) for s in (-1, 1)]; n = 16 if not far else 8
    for s in (-1, 1): m.ring(.1, .62, s * .86, .58, .05, n, WOODD, (0, 0, 1), 4); far or [m.rod((.1, .62, s * .86), (.1 + .56 * math.cos(a), .62 + .56 * math.sin(a), s * .86), .03, .03, 4, WOODD) for a in np.arange(0, 6.28, .785)]
    [m.rod((-1.4, .75, s * .5), (-3.3, .30, s * .32), .05, .05, 5, WOODD) for s in (-1, 1)]; R = np.random.default_rng(7)
    for i in range(90 if not far else 26): x, z = R.uniform(-1.3, 1.3), R.uniform(-.64, .64); m.ball(x, 1.24 + .34 * (1 - (x / 1.4) ** 2) * (1 - (z / .75) ** 2) + R.uniform(-.04, .04), z, .115 if not far else .19, ('#c43a2a', '#b82f26', '#d9a53a', '#c94a30')[int(R.integers(4))], 6 if not far else 4)
    return m


# four metres of field wall: stones laid without mortar, flat ones along the top, all of one height, moss on them in the valley, bare and pale on the mountain; no stone stands proud
def fieldwall(seed, col, top, moss):
    def f(far):
        m = K(seed); h, d = .92, .54
        if far: m.box(0, -1.3, 0, 4.03, 1.3 + h, d, hue(col, '#000000', .10)); m.box(0, h, 0, 4.03, .12, d + .06, hue(top, moss, .5) if moss else top); return m
        m.box(0, -1.3, 0, 4.02, 1.3 + h, d - .10, hue(col, '#000000', .24)); [m.F(-2.0, 2.0, -1.3, h, s * (d / 2 - .06), hue(col, '#000000', .24)) for s in (-1,)]
        TM.rubble(m, -2.01, 2.01, -.5, h, -d / 2 + .03, col, -1, k=.72); TM.rubble(m, -2.01, 2.01, -.5, h, d / 2 - .03, col, 1, k=.72); x = -2.02
        while x < 1.98: w = m.R.uniform(.42, .78); w = 2.02 - x if 2.02 - x - w < .3 else w; m.box(x + w / 2, h - .02, 0, w - .02, .14 + m.R.uniform(0, .02), d + .08, hue(top, moss or '#cfcabb', m.R.uniform(.1, .5) if moss else m.R.uniform(0, .5))); x += w
        return m
    return f
for n, s, c, t, g in (('an_mura', 480, '#8b8878', '#8f8d7a', '#6a7a3a'), ('an_murb', 481, '#8b8878', '#8f8d7a', '#6a7a3a'), ('an_murc', 482, '#b4afa1', '#c9c4b5', None), ('an_murd', 483, '#b4afa1', '#c9c4b5', None)): thing(n, 420, 0)(fieldwall(s, c, t, g))


@thing('an_corripa', 420)
def corripa(far):      # the round pen of dry stone where chestnuts are stored in their husks; a heap of them inside, a basket and a rake
    m = K(484); r, n = 3.1, 22 if not far else 9
    for i in range(n):
        a = 6.283 * (i + .5) / n; w = 6.283 * r / n * 1.12
        if abs(a - 4.71) < .22: continue      # (its gap looks at the road)
        for j in range(4 if not far else 1): h = .30 if not far else 1.2; m.box(r * math.cos(a), -.6 * (j == 0) + .30 * j, r * math.sin(a), .58, h + .6 * (j == 0), w * (1 - .04 * (j % 2)), hue('#8b8878', ('#7a7668', '#a09c8c')[(i + j) % 2], .4), yaw=-math.degrees(a) if False else -a)
        far or m.box(r * math.cos(a), 1.2, r * math.sin(a), .64, .13, w, hue('#8f8d7a', '#6a7a3a', .35), yaw=-a)
    m.lathe(0, 0, 0, [(2.5, 0), (2.0, .55), (1.0, .95), (.01, 1.05)], n, '#7d6a3a'); R = np.random.default_rng(3)
    far or [m.ball(2.2 * q * math.cos(t), .55 + .5 * (1 - q), 2.2 * q * math.sin(t), .13, ('#8a5a2c', '#9aa04a', '#6b4424')[k % 3], 6) for k, (q, t) in enumerate(zip(R.uniform(.1, .95, 60), R.uniform(0, 6.28, 60)))]
    m.lathe(1.2, 0, -4.2, [(.30, 0), (.42, .4), (.40, .42), (.30, .3), (.01, .34)], 12 if not far else 6, WOODL); return m


@thing('an_cruceru', 420)
def wayside(far):      # a wayside cross of old limestone on three steps, flowers at its foot
    m = K(485); [m.box(0, -.4 + .32 * i, 0, 2.6 - .7 * i, .72 if i == 0 else .32, 2.6 - .7 * i, hue(LIME, LIMED, .3 * i)) for i in range(3)]; m.box(0, .8, 0, .34, 3.0, .34, LIME); m.box(0, 2.75, 0, 1.5, .34, .32, LIME); m.lathe(0, .72, 0, [(.42, 0), (.42, .2), (.22, .34)], 10, LIMED)
    far or [m.ball(-.8 + .16 * i, .42, -.95 + .05 * (i % 3), .11, ('#c3322c', '#d9a53a', '#e6e0f0')[i % 3], 6) for i in range(11)]; return m


# limestone blocks, pale and worn, turf on top
def block(i, sz):
    def f(far):
        m = K(460 + i); m.marks = False; TM.boulder(m, sz, 530 + i, 1 if far else 3); far or [TM.boulder(m, np.array(sz) * k, 550 + i * 5 + j, 2, at=(math.cos(a) * sz[0] * 1.2, 0, math.sin(a) * sz[2] * 1.2)) for j, (a, k) in enumerate(((.6, .30), (2.7, .24), (4.4, .36)))]; m.C = [np.clip(np.array(c) * (1.30, 1.28, 1.24), 0, 1.) if np.max(c) <= 1 else np.clip(np.array(c) * (1.30, 1.28, 1.24), 0, 235) for c in m.C]; return m
    return f
for i, sz in enumerate(((1.2, .95, 1.0), (1.9, 1.5, 1.5), (2.9, 2.4, 2.3), (4.2, 3.6, 3.2))): thing(f'an_roca{i}', (220, 260, 420, 700)[i])(block(i, sz))


@thing('an_sabana', 260, .1)
def sheet(far):      # a bed sheet on two sticks, painted by hand
    m = K(470); [m.rod((s * 2.3, 0, 0), (s * 2.3, 2.6, 0), .05, .04, 5, WOODL) for s in (-1, 1)]; m.quad((2.3, 1.0, 0), (-2.3, 1.0, 0), (-2.3, 2.5, 0), (2.3, 2.5, 0), WHITE, both=True); m.word('NUN PARES', 0, 1.45, -.03, .52, BLUE, bold=.2); return m


for n in ('tm_moulin', 'tm_chapelle', 'tm_tente', 'sv_wasserrad', 'sv_tisch', 'sv_fernrohr', 'sv_trog', 'sv_brunnen', 'sv_geier', 'tf_busteni'): KIT[n], REACH[n], FOOT[n] = TM.KIT[n], TM.REACH[n], TM.FOOT[n]


def main():
    from pack_kit import pack
    from pittsburgh_kit import two
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/angliru/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'The Angliru: tools/angliru/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
