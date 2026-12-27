#!/usr/bin/env python3
"""Writes Olympus's roadside models: models/olympus/town.json (what mortals built) and gods.json (statues, marble, the forge, Atlas, the split rock, the Titan).      python3 tools/olympus/kit.py [names …: only checks those]
Needs scikit-image, fast-simplification, mapbox_earcut here; the scene doesn't."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from cairo.sculpt import ball, beds, box, limb, melt, cut, skin, stone, ln
from olympus import build as B, figures as F
from olympus.palace_kit import MARBLE, WARM, SHADE, GOLD, GOLD2
from olympus.figures import STONE, statue, spear, shield
THINGS, KIT, REACH, FOOT, GLOW = {}, {}, {}, {}, {}
A = lambda *v: np.array(v, float); ROCK = ['#a89d8a', '#968b79', '#b8ad99', '#8a806f', '#aea28e']; DARKROCK2 = ['#7d766b', '#6c665c', '#8a8275', '#747064']; DARKROCK = ['#5d5650', '#4c4641', '#6a625a', '#57504a']


def thing(name, kit, reach=400, foot=1, glow=None):
    def f(fn): THINGS[name] = fn; KIT[name] = kit; REACH[name] = reach; FOOT[name] = foot; glow and GLOW.__setitem__(name, glow); return fn
    return f


# ================================================================ what mortals built
for k_ in range(6): thing(f'oikia{k_}', 'town', 900)(lambda far, k=k_: B.house(k, far))
thing('stoa', 'town', 900)(B.stoa); thing('stoab', 'town', 900)(lambda far: B.stoa(far, 5)); thing('naiskos', 'town', 1400)(B.naos); thing('pyr', 'town', 500)(B.brazier)


@thing('pagkos', 'town', 300)
def pagkos(far):      # a stall under a striped cloth
    m = M(5); [m.box(x, 0, z, .10, 2.3 + (.3 if z > 0 else 0), .10, B.WOOD) for x in (-1.5, 1.5) for z in (-.9, .9)]; n = 8
    for k in range(n): a, b = -1.8 + 3.6 * k / n, -1.8 + 3.6 * (k + 1) / n; m.quad((b, 2.2, -1.35), (a, 2.2, -1.35), (a, 2.75, 1.1), (b, 2.75, 1.1), B.LIME if k % 2 else B.RED, both=True)
    m.box(0, .75, -.5, 3.0, .10, 1.1, B.WOOD); m.box(0, 0, -.5, 2.8, .75, .9, B.tint(B.WOOD, .8))
    if not far: [m.ball(-1.2 + .27 * (i % 10), .95, -.85 + .28 * (i // 10), .125, ['#7a2f4a', '#d9a23a', '#8a9a3c', '#c8562e'][(i % 10) // 3 % 4], 6) for i in range(30)]; B.amphora(m, 1.9, 0, -.3, .9); B.amphora(m, -1.95, 0, .1, .75, '#c98a55')
    return m


@thing('krini', 'town', 300)
def krini(far):      # a spring house: a lion's mouth, a basin
    m = M(6); m.box(0, 0, 1.0, 5.0, 3.4, .8, B.HONEY); m.box(0, 3.4, .9, 5.5, .35, 1.3, B.LIME); m.box(0, 0, -.4, 4.4, .75, 2.0, B.OLD); m.box(0, .55, -.4, 3.8, .16, 1.5, '#4f93a4', gloss=.9); [B.drum(m, x, 0, -.0, .22, 3.0, 12 if not far else 6, B.LIME, B.RED, order='doric') for x in (-2.2, 2.2)]
    for x in (-1, 1): m.ball(x, 1.9, .55, .34, B.OLD, 8); m.lathe(x, 1.85, .2, [(.07, 0), (.05, -1.15)], 5, '#bfe0e6', gloss=.6)
    roof_ = B.roof(m, 0, 3.75, .7, 5.3, 2.0, .9, B.TILE, far, .3, 'x', B.LIME); return m


@thing('amforeis', 'town', 220)
def amforeis(far): m = M(7); [B.amphora(m, x, 0, z, k, c, 9 if not far else 6) for x, z, k, c in ((0, 0, 1.2, '#b5683f'), (.75, .1, 1.0, '#c98a55'), (-.7, -.1, .9, '#a3552f'), (.35, -.65, .75, '#b5683f'), (-.4, .6, 1.1, '#c98a55'))]; return m


@thing('amaxa', 'town', 260)
def amaxa(far):      # a two-wheeled cart of grapes
    m = M(8); m.box(0, .85, 0, 1.5, .10, 2.4, B.WOOD); [m.box(e * .74, .95, 0, .06, .55, 2.4, B.tint(B.WOOD, 1.2)) for e in (-1, 1)]; [m.box(0, .95, e * 1.18, 1.5, .55, .06, B.tint(B.WOOD, 1.2)) for e in (-1, 1)]; [m.rod((e * .45, .85, -1.2), (e * .35, .55, -3.0), .05, .04, 5, B.WOOD) for e in (-1, 1)]
    for e in (-1, 1): m.ring(e * .92, .72, .1, .66, .07, 14 if not far else 8, '#4a3222', axis=(1, 0, 0), sides=4); [m.rod((e * .92, .72, .1), (e * .92, .72 + .62 * math.sin(a), .1 + .62 * math.cos(a)), .03, .03, 4, B.WOOD) for a in np.arange(6) / 6 * 6.283]
    R = np.random.default_rng(1); [m.ball(R.uniform(-.6, .6), 1.45 + R.uniform(0, .12), R.uniform(-1.0, 1.0), .19, ['#5a2f52', '#6d3a5e', '#49284a'][i % 3], 6) for i in range(36 if not far else 10)]; return m


@thing('toichos', 'town', 420, 0)
def toichos(far):      # 4 m of field wall
    m = M(9); R = np.random.default_rng(4); y = 0
    for c in range(3 if not far else 1):
        x = -2.0; hh = .30 if not far else .9
        while x < 1.98: w = min(R.uniform(.35, .75) if not far else 4, 2.0 - x); m.box(x + w / 2, y, R.uniform(-.03, .03), w - .02, hh, .52 - .05 * c, B.tint(B.OLD, R.uniform(.82, 1.08))); x += w
        y += hh
    return m


@thing('ampeli', 'town', 260, 0)
def ampeli(far):      # 6 m of old vine on its stakes
    m = M(10); R = np.random.default_rng(6)
    for k in range(3): x = -2 + 2 * k; m.rod((x, 0, 0), (x + .1, 1.0, .05), .075, .05, 5, '#5a4232'); m.rod((x + .5, 0, .1), (x + .5, 1.65, .1), .035, .03, 4, B.WOOD)
    for i in range(150 if not far else 30):
        x, y, z, s = R.uniform(-3, 3), R.uniform(.62, 1.55), R.uniform(-.34, .34), R.uniform(.11, .20) * (2.3 if far else 1); a, b = R.uniform(0, 3.14), R.uniform(-.5, .5); u = A(math.cos(a), b * .4, math.sin(a)) * s; v = A(-math.sin(a) * .3, 1, math.cos(a) * .3) * s; c = ['#5d7a30', '#6f8a38', '#4c6a28', '#7f8f3a', '#5a7430', '#a8803a'][int(R.integers(0, 6))]; m.quad(A(x, y, z) - u, A(x, y, z) + v * -.9, A(x, y, z) + u, A(x, y, z) + v, c, both=True)
    if not far: [m.lathe(R.uniform(-2.8, 2.8), R.uniform(.55, .95), R.uniform(-.22, .22), [(.01, -.20), (.07, -.10), (.09, 0), (.02, .07)], 5, '#4f2a4c') for _ in range(16)]
    return m


@thing('trapezi', 'town', 280)
def trapezi(far):      # the feast: a long table under a vine
    m = M(11); L = 8.; m.box(0, .72, 0, L, .08, 1.1, B.WOOD); [m.box(x, 0, 0, .12, .72, .9, B.tint(B.WOOD, .8)) for x in (-3.4, 0, 3.4)]; [m.box(0, .40, e * 1.05, L, .07, .36, B.tint(B.WOOD, 1.1)) for e in (-1, 1)]; [m.box(x, 0, e * 1.05, .1, .4, .3, B.tint(B.WOOD, .8)) for x in (-3.4, 0, 3.4) for e in (-1, 1)]; m.box(0, .80, 0, L * .96, .015, .5, B.LIME)
    for x in (-4.4, 0, 4.4): [m.rod((x, 0, z), (x, 2.75, z), .07, .06, 5, B.WOOD) for z in (-1.9, 1.9)]; m.rod((x, 2.7, -2.1), (x, 2.7, 2.1), .05, .05, 4, B.WOOD)
    [m.rod((-4.8, 2.75, z), (4.8, 2.75, z), .05, .05, 4, B.WOOD) for z in (-1.9, -.6, .6, 1.9)]; R = np.random.default_rng(2)
    for i in range(130 if not far else 40): x, z, s = R.uniform(-4.7, 4.7), R.uniform(-2, 2), R.uniform(.22, .42) * (1.5 if far else 1); a = R.uniform(0, 6.28); u = A(math.cos(a), .15, math.sin(a)) * s; v = A(-math.sin(a), -.15, math.cos(a)) * s; c = A(x, 2.85 + R.uniform(-.1, .12), z); m.quad(c - u, c - v, c + u, c + v, ['#6f8a34', '#84983e', '#5b7a2c', '#a39a3c'][i % 4], both=True)
    if not far:
        [m.lathe(R.uniform(-4, 4), 2.45, R.uniform(-1.6, 1.6), [(.01, -.22), (.08, -.1), (.1, 0), (.02, .1)], 5, '#4f2a4c') for _ in range(18)]
        for i in range(14): x = -3.6 + .55 * i; m.lathe(x, .81, .25 * (-1) ** i, [(.16, 0), (.19, .05)], 8, '#c98a55') if i % 3 else B.amphora(m, x, .8, 0, .32); m.ball(x + .2, .90, -.2 * (-1) ** i, .07, ['#7a2f4a', '#d9a23a', '#8a9a3c'][i % 3], 5)
    return m


@thing('erma', 'town', 220)
def erma(far): m = M(12); m.box(0, 0, 0, .5, .25, .5, B.OLD); m.box(0, .25, 0, .34, 1.35, .30, B.LIME); far or skin(lambda p: F.head(p, 'curls', True, at=(0, 0, 0)), (-.2, -.2, -.2), (.2, .2, .2), .014, 900, F.tone(B.LIME, foot=.01), m, ao=(.02, 3), scale=1.7, at=(0, 1.86, 0), floor=False); far and m.ball(0, 1.86, 0, .17, B.LIME, 6); return m


@thing('sfigga', 'town', 700)
def sfigga(far):      # a votive column with a painted sphinx: the town's own landmark
    m = M(13); y = B.drum(m, 0, .9, 0, .62, 9, 18 if not far else 8, B.LIME, B.GOLD); [m.box(0, .3 * k, 0, 3.0 - .6 * k, .3, 3.0 - .6 * k, B.OLD) for k in range(3)]
    def f(p):
        q = p.copy(); q[..., 0] = np.abs(q[..., 0]); b = melt(limb(q, (0, .62, .55), (0, 1.05, -.35), .26, .25), ball(q, (.17, .42, .62), (.17, .34, .34)), k=.12); b = melt(b, limb(q, (.15, .95, -.42), (.15, .06, -.52), .11, .07), limb(q, (.15, .06, -.5), (.15, .05, -.72), .075, .06), limb(q, (0, 1.05, -.38), (0, 1.38, -.42), .15, .10), k=.08); w = np.maximum(ball(q, (.24, 1.42, .28), (.055, .62, .52)), .85 - p[..., 1]) + .02 * np.sin((p[..., 1] * 1.6 - p[..., 2]) * 26); return np.minimum(melt(b, w, k=.05), ball(p, (0, 1.58, -.45), (.17, .22, .18)))
    skin(f, (-.6, 0, -.85), (.6, 2.15, 1.05), .045 if not far else .09, 3200 if not far else 500, F.tone(B.LIME, foot=.1, gold=lambda V: (np.abs(V[:, 0]) > .20) & (V[:, 1] > 1.0)), m, ao=(.08, 3), at=(0, y, 0), scale=1.25); return m


@thing('pyli', 'town', 900, 0)
def pyli(far):      # the town's gate over the road: two square towers, a lintel, a red and blue frieze
    m = M(14)
    for e in (-1, 1): m.box(e * 7.6, 0, 0, 4.6, 9.6, 5.0, B.HONEY); m.box(e * 7.6, 0, 0, 4.75, 1.2, 5.15, B.tint(B.OLD, .9)); m.box(e * 7.6, 9.6, 0, 5.1, .5, 5.5, B.LIME); [m.box(e * 7.6 + x, 10.1, z, .8, .8, .8, B.HONEY) for x in (-1.9, 0, 1.9) for z in (-2.1, 2.1)]; [m.box(e * 7.6, y, -2.5, .5, 1.3, .2, B.DARK) for y in (3.4, 6.4)]
    m.box(0, 7.0, 0, 10.8, 1.5, 3.2, B.LIME); m.box(0, 7.35, 0, 10.7, .75, 3.35, B.BLUE); far or [m.box(-5 + 1. * k, 7.40, s * 1.68, .42, .65, .10, B.RED if k % 2 else B.GOLD) for k in range(11) for s in (-1, 1)]; m.box(0, 8.5, 0, 11.4, .35, 3.8, B.LIME); return m


# ================================================================ the gods' own
@thing('kraspedo', 'gods', 170, 0)
def kraspedo(far):      # 2 m of low marble kerb: the gods' road ends clean
    m = M(68); m.box(0, -.25, 0, 2.03, .40, .34, WARM); return m


@thing('lekani', 'gods', 700)
def lekani(far):      # a wide marble bowl on a foot, fire-coloured flowers in it
    m = M(69); g = 10 if far else 20; m.lathe(0, 0, 0, [(.95, 0), (.95, .22), (.42, .34), (.34, .95), (.62, 1.15), (1.35, 1.62), (1.42, 1.78), (1.26, 1.80), (1.05, 1.66)], g, MARBLE); m.lathe(0, 1.60, 0, [(1.38, 0), (1.44, .03), (1.44, .12), (1.38, .15)], g, GOLD2); R = np.random.default_rng(6)
    for k in range(14 if far else 46): a, r = R.uniform(0, 6.283), 1.12 * R.uniform(0, 1) ** .5; h = 1.80 + .42 * (1 - (r / 1.2) ** 2) + R.uniform(-.05, .1); s = .17 if far else .115; m.lathe(math.cos(a) * r, h, math.sin(a) * r, [(.02, -.10), (s, .02), (s * .7, .10), (.01, .13)], 5, ('#d8452e', '#f0b03a', '#f4ead8', '#5f7a3a')[int(R.integers(0, 4))])
    return m


@thing('pylonas_l', 'gods', 1500, 0)
def pylonas(far, e=-1):      # where the gods' own road begins: a marble pier with a sun on it, fire on top, a wall running out from it (e: which way)
    m = M(60); m.box(0, -1.2, 0, 4.6, 1.5, 4.6, WARM); m.box(0, .3, 0, 4.0, .5, 4.0, MARBLE); m.box(0, .8, 0, 3.3, 8.0, 3.3, MARBLE); m.box(0, 1.5, 0, 3.4, .22, 3.4, GOLD2); m.box(0, 8.8, 0, 3.8, .5, 3.8, GOLD2); m.box(0, 9.3, 0, 4.2, .5, 4.2, MARBLE); m.box(0, 9.8, 0, 3.0, .6, 3.0, WARM)
    for s in (-1, 1): m.lathe(0, 5.6, s * 1.66, [(1.12, 0), (1.12, .10), (.9, .14), (.01, .16)], 24 if not far else 12, GOLD, axis=(0, 0, s), gloss=.5)
    m.lathe(0, 10.4, 0, [(.5, 0), (.35, .3), (1.0, .85), (1.3, 1.15), (1.1, 1.18)], 14 if not far else 7, GOLD2, gloss=.5); B.flames(m, 0, 11.45, 0, 2.0, 2.8, 5)
    m.box(e * 7.4, -2.6, 0, 11.6, 4.0, .9, MARBLE); m.box(e * 7.4, 1.4, 0, 11.8, .28, 1.2, WARM); m.box(e * 7.4, .75, 0, 11.62, .14, .94, GOLD2); return m
thing('pylonas_r', 'gods', 1500, 0)(lambda far: pylonas(far, 1))


@thing('aetos', 'gods', 1500, 0)
def aetos(far):      # the eagle of Zeus, wings lifted, a bolt under its claws
    m = M(61); m.box(0, -1.5, 0, 6.4, 2.0, 6.4, WARM); m.box(0, .5, 0, 5.4, 3.6, 5.4, MARBLE); m.box(0, 4.1, 0, 6.0, .5, 6.0, GOLD2); y0 = 4.6; g = F.tone('#efe7d8', .06, foot=.01)
    def f(p): b = melt(ball(p, (0, 2.7, .15), (1.05, 1.75, 1.0)), ball(p, (0, 4.3, -.25), (.62, .85, .66)), ball(p, (0, 5.15, -.62), (.50, .48, .56)), k=.45); legs = np.minimum(limb(p, (-.5, 1.7, -.1), (-.55, .25, -.35), .46, .20), limb(p, (.5, 1.7, -.1), (.55, .25, -.35), .46, .20)); tail = box(p, (0, .95, 1.15), (.72, .85, .12), .1, pitch=-32); return melt(b, legs, tail, k=.25)
    skin(f, (-2, 0, -2.2), (2, 6, 2.6), .11 if not far else .24, 5200 if not far else 1100, g, m, at=(0, y0, 0), ao=(.4, 4), floor=False, dark=.5)
    beak = '#e3ab35'; m.rod((0, y0 + 5.12, -1.05), (0, y0 + 5.02, -1.50), .24, .13, 7, beak); m.rod((0, y0 + 5.02, -1.50), (0, y0 + 4.72, -1.60), .13, .02, 6, beak); [m.ball(e * .34, y0 + 5.28, -1.0, .08, '#6a4a16', 5) for e in (-1, 1)]; [m.rod((e * .55 + d, y0 + .22, -.4), (e * .55 + d * 1.6, y0 + .06, -.95), .11, .04, 5, beak) for e in (-1, 1) for d in (-.18, 0, .18)]
    m.rod((-2.6, y0 + .12, -.55), (2.6, y0 + .12, -.55), .16, .16, 6, GOLD); [m.rod((e * 2.4, y0 + .12, -.55), (e * 3.6, y0 + .12 + q, -.55), .13, .02, 5, GOLD) for e in (-1, 1) for q in (-.35, 0, .35)]
    for e in (-1, 1):      # long flight feathers from an arm that lifts, two rows of coverts over them
        S_, E_, T_ = A(e * .8, y0 + 3.6, .2), A(e * 2.9, y0 + 5.6, .55), A(e * 4.7, y0 + 7.6, .45); arm = lambda u: S_ + (E_ - S_) * min(1, u * 2) + (T_ - E_) * max(0, u * 2 - 1); [m.rod(arm(k / 6), arm((k + 1) / 6), .42 * (1 - .11 * k), .42 * (1 - .11 * (k + 1)), 7, '#efe7d8') for k in range(6)]
        for n, L0, L1, w, z, c, tip in ((13, 2.7, 4.6, .60, .0, '#efe7d8', GOLD), (12, 1.6, 2.4, .54, -.13, '#e2d8c5', '#efe7d8'), (11, .85, 1.2, .48, -.24, '#f4eee2', GOLD2)):
            n = n if not far else n // 2; w = w if not far else w * 1.9
            for k in range(n):
                u = k / (n - 1); q = arm(u) + A(0, .1, z); an = math.radians(-78 + 128 * u ** 1.25); d = A(e * math.cos(an), math.sin(an), .16); sd = A(-e * math.sin(an), math.cos(an), 0); L = L0 + (L1 - L0) * u; pts = [(0, .55), (.45, 1.), (.82, .85), (1., .12)]
                for (a_, wa), (b_, wb) in zip(pts, pts[1:]): m.quad(q + d * L * a_ - sd * w * wa / 2, q + d * L * b_ - sd * w * wb / 2, q + d * L * b_ + sd * w * wb / 2, q + d * L * a_ + sd * w * wa / 2, tip if a_ > .8 else c, both=True)
    return m


@thing('tholos', 'gods', 1500, 0)
def tholos(far):      # the hearth of the gods: a ring of columns, a roof of gold, the fire that never goes out
    m = M(62); s = 32 if not far else 14; [m.lathe(0, -1.6 + .32 * k, 0, [(6.6 - .55 * k, 0), (6.6 - .55 * k, 1.62), (0.01, 1.62)], s, (WARM, MARBLE)[k % 2]) for k in range(3)]; y = .66
    for k in range(12): a = 6.2832 * k / 12; B.drum(m, math.sin(a) * 4.7, y, math.cos(a) * 4.7, .36, 6.2, 12 if not far else 6)
    m.lathe(0, y + 6.2, 0, [(4.1, 0), (5.3, 0), (5.3, .55), (5.4, .55, GOLD2), (5.4, .95, GOLD2), (5.7, .95), (5.7, 1.2)], s, MARBLE); m.lathe(0, y + 7.4, 0, [(5.8, 0), (4.4, .75, GOLD2), (2.9, 1.45), (1.4, 2.05, GOLD2), (.35, 2.4), (.5, 2.7), (.02, 3.6)], s, GOLD, gloss=.5); m.lathe(0, y + 6.2, 0, [(4.1, 0), (2.4, .7), (.01, 1.0)], s, '#3f5a8a')
    m.lathe(0, y, 0, [(1.5, 0), (1.5, .3), (.95, .45), (.85, 1.1), (1.35, 1.5), (1.45, 1.75), (1.2, 1.7)], 18 if not far else 9, MARBLE); B.flames(m, 0, y + 1.6, 0, 2.1, 2.6, 9); return m


@thing('exedra', 'gods', 900, 0)
def exedra(far):      # past the line: a wide marble floor with a gold sun let in, three steps down on every side, a rail round its far end (the rider comes in at z 0 and looks along −z)
    m = M(65); w, d = 34., 22.
    for k in range(6): e = .75 * (5 - k); m.box(0, -1.9 - .18 * (5 - k), -d / 2, w + 2 * e, 1.92, d + 2 * e, (WARM, MARBLE)[k % 2])
    y = .085; n = 24; cz = -d / 2; P = lambda a, r: (math.cos(a) * r, y, cz + math.sin(a) * r); a = [k / n * 6.2832 for k in range(n + 1)]
    for k in range(n): u = (a[k] + a[k + 1]) / 2; m.quad(P(a[k + 1], 8.2), P(a[k], 8.2), P(a[k], 7.7), P(a[k + 1], 7.7), GOLD2); m.quad(P(a[k + 1], 2.6), P(a[k], 2.6), (0, y, cz), (0, y, cz), GOLD2); k % 2 or m.quad(P(a[k + 1], 2.9), P(u, 7.2), P(a[k], 2.9), P(u, 2.8), '#8f6a3a')
    for x in range(-8, 9, 1 if not far else 2):
        X = x * 2.; m.lathe(X, .02, -d + .8, [(.16, 0), (.24, .3), (.13, .62), (.17, .95)], 9 if not far else 5, MARBLE)
    m.box(0, .97, -d + .8, w - 1, .2, .5, MARBLE); 
    for e in (-1, 1):
        X, Z_ = e * (w / 2 - 1.2), -d + 1.6; m.box(X, .02, Z_, 1.9, 1.5, 1.9, MARBLE); m.lathe(X, 1.52, Z_, [(.5, 0), (.34, .3), (.95, .85), (1.25, 1.15), (1.05, 1.18)], 14 if not far else 8, GOLD2)
        B.flames(m, X, 2.6, Z_, 2.0, 2.7, 7)
    return m


@thing('katofli', 'town', 300, 0)
def katofli(far):      # the threshold the ride starts from: a floor of pebble mosaic behind the line, a sun in its middle, a key pattern round it (it runs back from z 0 to −15)
    m = M(66); W_, L_ = 8.6, 15.; m.box(0, -.9, -L_ / 2, W_, .9, L_, '#a89d8a'); y = .012; Q = lambda x0, x1, z0, z1, c, h=y: m.quad((x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1), c)
    Q(-W_ / 2, W_ / 2, 0, -L_, '#cfc4ae'); Q(-W_ / 2 + .5, W_ / 2 - .5, -.5, -L_ + .5, '#3a4a66', y + .004); Q(-W_ / 2 + 1.35, W_ / 2 - 1.35, -1.35, -L_ + 1.35, '#d9cfba', y + .008); Q(-W_ / 2, W_ / 2, .28, -.14, '#e9e2d2', y + .012)
    if far: return m
    u = .121; key = ('1111110', '0000010', '0111010', '0101010', '0100010', '0111110')      # (one turn of the key, 7 long)
    def run(x, z, dx, dz, n):
        for k in range(n):
            for r, row in enumerate(key):
                for c, v in enumerate(row):
                    if v == '1': s = (k * 7 + c) * u; px, pz = x + dx * s - dz * r * u, z + dz * s + dx * r * u; Q(px - u / 2, px + u / 2, pz + u / 2, pz - u / 2, '#e6dcc6', y + .012)
    run(-W_ / 2 + .62, -1.23, 1, 0, 8); run(-W_ / 2 + .62, -L_ + .62, 1, 0, 8); run(-W_ / 2 + 1.23, -1.6, 0, -1, 14); run(W_ / 2 - .62, -1.6, 0, -1, 14)
    n = 16; cz = -L_ / 2 + 1.5; P = lambda a, r: (math.cos(a) * r, y + .016, cz + math.sin(a) * r); a = [k / n * 6.2832 for k in range(n + 1)]
    for k in range(n): m.quad(P(a[k + 1], .95), P(a[k], .95), (0, y + .016, cz), (0, y + .016, cz), '#c9962e'); mid = (a[k] + a[k + 1]) / 2; m.quad(P(a[k + 1], 1.02), P(mid, 2.35), P(a[k], 1.02), P(mid, 1.0), ('#b5583a', '#3a4a66')[k % 2])
    return m


def plinth(m, w, h, y=0): m.box(0, y, 0, w, h * .18, w, WARM); m.box(0, y + h * .18, 0, w * .90, h * .64, w * .90, MARBLE); m.box(0, y + h * .82, 0, w * .98, h * .18, w * .98, GOLD2)
trim_ = lambda V: (np.abs(V[:, 1] - 1.075) < .035) & (np.hypot(V[:, 0], V[:, 2]) < .19)      # the belt
edge_ = lambda V: trim_(V) | ((V[:, 1] < .075) & (np.hypot(V[:, 0], V[:, 2]) > .15))      # belt and hem


def guardian(far, e):      # 40 m: a robed watcher with spear and shield, one on each side of the road
    m = M(20 + e); s = 19.; J = dict(r=[(.20, 1.43, 0), (.33, 1.20, -.02), (.40, 1.22, -.24)], l=[(-.20, 1.43, 0), (-.29, 1.14, .02), (-.30, .90, -.12)])
    if e < 0: J = dict(l=[(-.20, 1.43, 0), (-.33, 1.20, -.02), (-.40, 1.22, -.24)], r=[(.20, 1.43, 0), (.29, 1.14, .02), (.30, .90, -.12)])
    m.box(0, 0, 0, 17, 1.6, 17, WARM); m.box(0, 1.6, 0, 15, 3.6, 15, MARBLE); m.box(0, 5.2, 0, 16, .8, 16, GOLD2); far or [m.box(x, 1.9, z, 1.6, 3.0, .3, GOLD2) for x in (-4.5, 0, 4.5) for z in (-7.55, 7.55)]
    statue(m, J, 11000 if not far else 2600, .014 if not far else .026, scale=s, at=(0, 6, 0), gold=edge_, hair=None, helmet=True, gold_head=lambda V: (np.abs(V[:, 0]) < .017) & (V[:, 1] > 1.74)); at = (0, 6, 0); x = .40 * (1 if e > 0 else -1); spear(m, x, -.27, 2.05, .016, s, at); shield(m, (-x * .86, .74, -.235), .30, s, at); return m
thing('fylax_l', 'gods', 9000)(lambda far: guardian(far, 1)); thing('fylax_r', 'gods', 9000)(lambda far: guardian(far, -1))


@thing('dionysos', 'gods', 1500)
def dionysos(far):      # the wine god over his vines, a cup held out
    m = M(22); plinth(m, 4.6, 2.4); J = dict(r=[(.20, 1.43, 0), (.36, 1.24, -.10), (.38, 1.36, -.36)], l=[(-.20, 1.43, 0), (-.36, 1.18, .02), (-.44, 1.10, -.16)]); s = 5.; statue(m, J, 6500 if not far else 1300, .016 if not far else .034, scale=s, at=(0, 2.4, 0), gold=edge_, gold_head=lambda V: V[:, 1] > 1.715)
    X, Y, Z = .38 * s, 2.4 + 1.42 * s, -.42 * s; m.lathe(X, Y, Z, [(.05 * s, 0), (.015 * s, .02 * s), (.02 * s, .06 * s), (.085 * s, .10 * s), (.09 * s, .13 * s), (.07 * s, .12 * s)], 12, GOLD, gloss=.5); m.lathe(-.47 * s, 2.4, -.19 * s, [(.014 * s, 0), (.014 * s, 1.78 * s)], 6, GOLD); m.ball(-.47 * s, 2.4 + 1.83 * s, -.19 * s, .075 * s, GOLD, 8, sy=1.4); return m


@thing('nymfi', 'gods', 500)
def nymfi(far):      # a nymph who pours the spring from her jar into a round basin
    m = M(23); n = 24 if not far else 12; m.lathe(0, 0, -1.6, [(3.3, 0), (3.3, .55), (3.05, .62), (2.9, .50), (0.01, .50)], n, WARM); m.lathe(0, .47, -1.6, [(2.92, 0), (.01, 0.005)], n, '#4f9aa8', gloss=.95); m.box(0, 0, 2.0, 2.4, 1.5, 2.0, MARBLE)
    J = dict(r=[(.19, 1.42, 0), (.26, 1.20, -.12), (.10, 1.12, -.30)], l=[(-.19, 1.42, 0), (-.26, 1.18, -.12), (-.08, 1.02, -.28)]); statue(m, J, 5500 if not far else 1100, .016 if not far else .036, cloak=False, scale=1.7, at=(0, 1.5, 1.8), hair='bun', gold=trim_); m.lathe(0, 1.5 + 1.02 * 1.7, 1.8 - .36 * 1.7, [(.10, -.35), (.27, -.12), (.20, .18), (.12, .28), (.19, .36)], 10, GOLD, axis=(0, .35, -1), gloss=.4); m.rod((0, 1.5 + 1.10 * 1.7, .72), (0, .5, -.2), .07, .13, 6, '#cfe9ee'); return m


POSES = [dict(r=[(.20, 1.43, 0), (.44, 1.44, .06), (.36, 1.70, -.02)], l=[(-.20, 1.43, 0), (-.36, 1.22, -.14), (-.22, 1.18, -.36)], kl=[(-.09, .93, 0), (-.12, .56, -.26), (-.12, .08, -.24)], kr=[(.09, .93, 0), (.12, .50, .10), (.14, .10, .32)]),
         dict(r=[(.20, 1.43, 0), (.30, 1.16, -.10), (.16, 1.34, -.30)], l=[(-.20, 1.43, 0), (-.34, 1.30, -.20), (-.20, 1.56, -.26)], kl=[(-.09, .93, 0), (-.16, .52, .02), (-.22, .07, .16)], kr=[(.09, .93, 0), (.16, .52, -.16), (.18, .07, -.14)]),
         dict(r=[(.20, 1.43, 0), (.36, 1.18, .10), (.44, 1.00, -.10)], l=[(-.20, 1.43, 0), (-.40, 1.34, -.10), (-.52, 1.50, -.26)], kl=[(-.09, .93, 0), (-.13, .50, .06), (-.16, .08, .26)], kr=[(.09, .93, 0), (.12, .55, -.24), (.12, .07, -.30)]),
         dict(r=[(.20, 1.43, 0), (.32, 1.20, -.12), (.28, 1.02, -.34)], l=[(-.20, 1.43, 0), (-.30, 1.18, -.12), (-.18, 1.10, -.36)])]


def warrior(far, k):      # one of Medusa's: turned to stone in mid-step
    m = M(30 + k); c = [STONE, '#9a978e', '#84837f', '#94908a'][k]; s = 1.55; statue(m, POSES[k], 4200 if not far else 800, .018 if not far else .038, robe='skirt', cloak=False, col=c, scale=s, hair=None, helmet=k != 3) if k != 3 else statue(m, POSES[k], 4200 if not far else 800, .018 if not far else .038, robe='skirt', cloak=False, col=c, scale=s, beard=True)
    if k in (0, 2): j = POSES[k]['r'][2]; d = A(0, .10, -1) if k == 0 else A(.15, .9, -.5); d /= np.linalg.norm(d); p = A(*j) * s; m.rod(p - d * 1.1, p + d * 1.4, .026, .026, 5, B.tint(c, .8)); m.lathe(*(p + d * 1.4), [(.05, 0), (.001, .28)], 4, B.tint(c, .8), axis=d)
    j = POSES[k]['l'][2]; m.lathe(j[0] * s, j[1] * s - .1, j[2] * s - .12, [(.50, -.03), (.50, .01), (.42, .03), (.12, .13), (.001, .15)], 16 if not far else 8, B.tint(c, .92), axis=(-.15, .05, -1)); m.lathe(0, -1.0, 0, [(1.02, 0), (.86, .80), (.72, 1.03), (.01, 1.05)], 7, B.tint(c, .8)); return m
for k_ in range(4): thing(f'polemistis{k_}', 'gods', 500)(lambda far, k=k_: warrior(far, k))


@thing('gorgo', 'gods', 1800, 0)
def gorgo(far):      # Medusa's own face, five metres high, carved in a broken wall: her hair is snakes
    m = M(35); R = np.random.default_rng(5); m.box(0, 0, 1.75, 19.6, .7, 2.6, '#7f796d')
    for r in range(8):      # great squared blocks, course on course, broken off towards the ends
        half = 9.6 - .15 * r - max(0, r - 2) * R.uniform(.55, 1.0); x = -half + (r % 2) * .6
        while x < half - .5:
            w = min(half - x, R.uniform(1.5, 2.9)); m.box(x + w / 2, .7 + 1.12 * r, 1.7 + R.uniform(-.07, .07), w - .05, 1.09, 2.0, B.tint(('#8f897c', '#9a9385', '#837d71')[int(R.integers(0, 3))], R.uniform(.92, 1.06))); x += w
    [m.box(x, 0, z, w, h, d, '#8a8477', yaw=y_) for x, z, w, h, d, y_ in ((-8.4, -1.2, 1.7, .9, 1.2, 25), (8.1, -1.6, 1.4, .8, 1.5, -40), (6.6, -2.4, 1.1, .7, .9, 10), (-6.5, -2.1, .9, .6, 1.0, 55))]
    skin(lambda p: F.head(p, None, at=(0, 0, 0)), (-.13, -.16, -.14), (.13, .14, .10), .0062 if not far else .016, 7000 if not far else 1300, F.tone('#a29d90', foot=.01), m, ao=(.02, 4), scale=26, at=(0, 5.2, .5), floor=False, dark=.38)
    for k in range(17 if not far else 11):      # her hair: snakes that taper to the neck and lift their heads
        n = 17 if not far else 11; a = math.radians(-122 + 244 * k / (n - 1)); long = 5.0 + .8 * math.sin(k * 2.3); N_ = 15 if not far else 7; ph = k * 1.7
        def at(u): r_ = 1.6 + (long - 1.6) * u; w = .62 * math.sin(u * 7.5 + ph) * (.35 + .65 * u); return A(math.sin(a) * r_ + w * math.cos(a), 5.8 + math.cos(a) * r_ - w * math.sin(a), .25 - 1.0 * math.sin(u * 3.0) - .5 * u * u)
        P = [at(u) for u in np.linspace(0, 1, N_)]; rad = lambda u: .40 * (1 - u) ** .8 + .13
        for i, (p, q) in enumerate(zip(P, P[1:])): u = i / (N_ - 1); m.rod(p, q, rad(u), rad((i + 1) / (N_ - 1)), 8 if not far else 5, B.tint(('#8d9182', '#7c8272')[i % 2], 1)); i and m.ball(*p, rad(u) * .99, '#868b7b', 6 if not far else 4)
        h = P[-1]; d_ = P[-1] - P[-2]; d_ = d_ / np.linalg.norm(d_); d_ = d_ * .6 + A(0, 0, -.8); d_ /= np.linalg.norm(d_); m.rod(h - d_ * .1, h + d_ * .34, .17, .29, 7, '#8d9182'); m.rod(h + d_ * .34, h + d_ * .80, .29, .10, 7, '#989d8b'); far or [m.ball(*(h + d_ * .42 + A(e * .20, .16, 0)), .07, '#d8c04a', 5, glow=.6) for e in (-1, 1)]
    return m


ATTR = ['zeus', 'hera', 'poseidon', 'demeter', 'athena', 'apollon', 'artemis', 'ares', 'afroditi', 'ifaistos', 'ermis', 'estia']
def theos(far, k):      # one of the twelve, 11 m with the plinth; each holds what is theirs
    m = M(50 + k); n = ATTR[k]; s = 4.7; plinth(m, 4.2, 2.6); at = (0, 2.6, 0); man = n in ('zeus', 'poseidon', 'ares', 'ifaistos', 'ermis', 'apollon'); up = [(.20, 1.43, 0), (.40, 1.36, -.04), (.44, 1.62, -.10)]; out = [(.20, 1.43, 0), (.31, 1.17, -.06), (.34, 1.16, -.32)]; J = dict(r=up if n in ('zeus', 'poseidon', 'athena', 'ares', 'artemis') else out)
    if n in ('hera', 'demeter', 'estia', 'afroditi'): J['l'] = [(-.20, 1.43, 0), (-.30, 1.16, -.04), (-.16, 1.06, -.28)]
    statue(m, J, 4600 if not far else 900, .018 if not far else .038, robe='skirt' if n in ('ares', 'ermis', 'artemis', 'ifaistos') else 'long', cloak=n not in ('afroditi', 'artemis'), scale=s, at=at, gold=edge_, hair=None if n in ('athena', 'ares') else 'curls' if man else 'bun', helmet=n in ('athena', 'ares'), beard=n in ('zeus', 'poseidon', 'ifaistos'), gold_head=(lambda V: (np.abs(V[:, 1] - 1.735) < .013)) if n not in ('athena', 'ares') else (lambda V: (np.abs(V[:, 0]) < .017) & (V[:, 1] > 1.74)))
    P = lambda x, y, z: (x * s, 2.6 + y * s, z * s); hx, hy, hz = J['r'][2]; hz -= .05
    if n in ('poseidon', 'athena', 'ares'): spear(m, hx, hz, 2.0, .013, s, at); n == 'poseidon' and [m.rod(P(hx + e * .10, 1.86, hz), P(hx + e * .10, 2.16, hz), .012 * s, .004 * s, 5, GOLD) for e in (-1, 1)] + [m.rod(P(hx - .10, 1.86, hz), P(hx + .10, 1.86, hz), .012 * s, .012 * s, 5, GOLD)]; n != 'poseidon' and shield(m, (-.30, .72, -.20), .27, s, at)
    elif n == 'zeus': pts = [(hx, hy - .02, hz - .30), (hx + .05, hy + .06, hz - .10), (hx - .04, hy + .02, hz - .02), (hx + .02, hy + .10, hz + .18), (hx - .05, hy + .06, hz + .24), (hx, hy + .16, hz + .50)]; [m.rod(P(*a), P(*b), (.012 + .018 * (i in (1, 2, 3))) * s, .020 * s if i < 4 else .002, 5, GOLD) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    elif n == 'artemis': c = [(hx + .16 * math.cos(t) - .16, hy + .42 * math.sin(t), hz) for t in np.linspace(-1.3, 1.3, 9)]; [m.rod(P(*a), P(*b), .013 * s, .013 * s, 5, GOLD) for a, b in zip(c, c[1:])]; m.rod(P(*c[0]), P(*c[-1]), .003 * s, .003 * s, 3, WARM)
    elif n == 'apollon': c = [(hx - .10 - .02 * i, hy + .06 * i, hz) for i in range(6)]; [m.rod(P(hx + e * (.05 + .02 * i), hy + .06 * i, hz), P(hx + e * (.05 + .02 * (i + 1)), hy + .06 * (i + 1), hz), .012 * s, .012 * s, 5, GOLD) for e in (-1, 1) for i in range(5)]; m.rod(P(hx - .15, hy + .29, hz), P(hx + .15, hy + .29, hz), .010 * s, .010 * s, 5, GOLD); [m.rod(P(hx + .03 * i, hy, hz), P(hx + .03 * i, hy + .29, hz), .003 * s, .003 * s, 3, GOLD) for i in (-1, 0, 1)]
    elif n == 'ifaistos': m.rod(P(hx, hy - .16, hz), P(hx, hy + .22, hz), .016 * s, .016 * s, 6, B.WOOD); m.box(hx * s, 2.6 + (hy + .20) * s, hz * s, .24 * s, .10 * s, .10 * s, GOLD)
    elif n == 'ermis': m.rod(P(hx, hy - .20, hz), P(hx, hy + .36, hz), .010 * s, .010 * s, 5, GOLD); [m.ring(hx * s, 2.6 + (hy + .20 + .08 * i) * s, hz * s, .045 * s, .008 * s, 10, GOLD) for i in range(2)]; [m.quad(P(hx, hy + .34, hz), P(hx + e * .16, hy + .42, hz), P(hx + e * .14, hy + .34, hz), P(hx + e * .02, hy + .30, hz), GOLD, both=True) for e in (-1, 1)]
    elif n in ('hera', 'demeter'): spear(m, hx, hz, 1.75, .011, s, at); n == 'demeter' and [m.lathe(-.16 * s + .03 * i * s, 2.6 + 1.05 * s, -.33 * s, [(.004 * s, 0), (.005 * s, .20 * s), (.018 * s, .26 * s), (.001, .34 * s)], 5, GOLD, axis=(.12 * i, 1, -.1)) for i in (-1, 0, 1)]
    elif n == 'estia': m.lathe(*P(-.02, 1.06, -.36), [(.02 * s, -.04 * s), (.09 * s, .02 * s), (.09 * s, .04 * s)], 10, GOLD); m.lathe(*P(-.02, 1.10, -.36), [(.06 * s, 0), (.05 * s, .05 * s), (.001, .17 * s)], 7, '#ffb040', glow=1)
    else: m.ball(*P(hx, hy + .06, hz), .05 * s, GOLD, 9)
    return m
for k_ in range(12): thing(f'theos{k_}', 'gods', 1500)(lambda far, k=k_: theos(far, k))


@thing('kion', 'gods', 1500)
def kion(far): m = M(70); [m.box(0, .3 * k, 0, 3.0 - .5 * k, .3, 3.0 - .5 * k, WARM) for k in range(2)]; y = B.drum(m, 0, .6, 0, .72, 9.6, 18 if not far else 8); m.lathe(0, y, 0, [(.5, 0), (.75, .5), (1.05, .8), (.9, .75)], 12 if not far else 6, GOLD, gloss=.5); m.lathe(0, y + .7, 0, [(.75, 0), (.80, .3, '#ffb23a'), (.42, 1.1, '#ffd35a'), (.01, 1.9, '#fff0a0')], 7, '#ff8420', glow=1); return m
def broken(far, b): m = M(71); m.box(0, 0, 0, 2.6, .35, 2.6, WARM); B.drum(m, 0, .35, 0, .70, 8.6, 18 if not far else 8, B.tint(WARM, .97), WARM, broken=b); R = np.random.default_rng(int(b * 100)); [m.lathe(R.uniform(-2.6, 2.6), .55, R.uniform(1.4, 3.4), [(.01, -.6), (.62, -.6), (.60, R.uniform(.3, .9)), (.01, .91)], 12 if not far else 7, B.tint(WARM, R.uniform(.85, 1)), axis=(R.uniform(-1, 1), 0, R.uniform(-1, 1))) for _ in range(2 if b else 0)]; return m
thing('kionas0', 'gods', 900)(lambda far: broken(far, 0)); thing('kionas1', 'gods', 700)(lambda far: broken(far, .38)); thing('kionas2', 'gods', 600)(lambda far: broken(far, .68)); thing('fotia', 'gods', 700)(lambda far: B.brazier(far, True))
thing('ereipio', 'gods', 2600)(lambda far: B.naos(far, w=17, d=31, h=10.5, n=6, k=10, paint=False, ruin=1, col=WARM, cap=WARM, seg=16))


@thing('kagkelo', 'gods', 420, 0)
def kagkelo(far):      # 4 m of marble rail
    m = M(72); m.box(0, 0, 0, 4.02, .22, .5, WARM); m.box(0, .92, 0, 4.02, .20, .46, MARBLE); m.box(-1.9, .22, 0, .36, .70, .40, MARBLE); [m.lathe(-1.42 + .47 * k, .22, 0, [(.10, 0), (.15, .22), (.08, .45), (.11, .70)], 8 if not far else 5, MARBLE) for k in range(7)]; return m


@thing('propylo', 'gods', 3000, 0)
def propylo(far):      # the gods' gate at the end of the road: three tall columns each side, a gold beam, wings of light
    m = M(73); seg = 20 if not far else 8
    for e in (-1, 1):
        m.box(e * 11.4, 0, 0, 11, .8, 9.5, WARM); m.box(e * 11.4, .8, 0, 10, .6, 8.5, MARBLE)
        for x in (7.9, 11.4, 14.9): B.drum(m, e * x, 1.4, -2.7, 1.0, 15, seg); B.drum(m, e * x, 1.4, 2.7, 1.0, 15, max(8, seg - 8))
    m.box(0, 17.5, 0, 35, 1.8, 8.2, MARBLE); m.box(0, 19.3, 0, 35.2, 1.5, 8.4, GOLD2); far or [m.box(-16.6 + 1.66 * k, 19.42, s * 4.24, .8, 1.25, .12, MARBLE) for k in range(21) for s in (-1, 1)]; m.box(0, 20.8, 0, 36.6, .7, 9.6, MARBLE)
    for x0, x1, z0, z1, y, c in ((-17.5, 17.5, -4.1, 4.1, 17.5, WARM), (-18.3, 18.3, -4.8, -4.1, 20.8, MARBLE), (-18.3, 18.3, 4.1, 4.8, 20.8, MARBLE)): m.quad((x0, y, z1), (x0, y, z0), (x1, y, z0), (x1, y, z1), c, both=True)
    for k in range(9 if not far else 0): x = -5.6 + 1.4 * k; [m.quad((x - .5, 17.47, z + .9), (x - .5, 17.47, z - .9), (x + .5, 17.47, z - .9), (x + .5, 17.47, z + .9), ('#3f5a8a', GOLD2)[(k + q) % 2], both=True) for q, z in enumerate((-2.2, 0, 2.2))]      # (a painted ceiling, seen from under it)
    for s in (-1, 1): z = s * 4.6; P = [(-18.2, 21.5, z), (0, 27.6, z), (18.2, 21.5, z)]; P = P if s < 0 else P[::-1]; m.add(P, [(0, 0, s)] * 3, rgb(WARM), [0, 1, 2]); m.lathe(0, 23.9, z + s * .1, [(2.0, 0), (2.0, .35), (1.6, .45), (.01, .5)], 26 if not far else 12, GOLD, axis=(0, 0, s), glow=.25, gloss=.5); [m.rod((math.cos(a) * 2.2, 23.9 + math.sin(a) * 2.2, z + s * .3), (math.cos(a) * r_, 23.9 + math.sin(a) * r_ * .75, z + s * .3), .16, .02, 4, GOLD) for a, r_ in [(math.pi * k / 10, 3.6 + 2.6 * abs(math.cos(math.pi * k / 10))) for k in range(11)]]
    m.quad((18.6, 21.5, -5.0), (0, 27.9, -5.0), (0, 27.9, 5.0), (18.6, 21.5, 5.0), GOLD, both=True); m.quad((0, 27.9, -5.0), (-18.6, 21.5, -5.0), (-18.6, 21.5, 5.0), (0, 27.9, 5.0), GOLD, both=True); [m.lathe(x, y, 0, [(.7, 0), (1.0, 1.2), (.01, 3.4)], 8, GOLD, gloss=.5) for x, y in ((0, 27.8), (-18.4, 21.5), (18.4, 21.5))]; return m


# ---------------------------------------------------------------- rock
def crag(m, f, lo, hi, cols, far, thick=(.9, 2.2), step=.55, seed=20, scale=1., out=.35):
    skin(lambda p: f(p) + max(.30, out * 1.1), lo, hi, max(.5, (hi[0] - lo[0]) / 34), 1500, lambda V, N: np.tile(rgb(cols[1]) * .62, (len(V), 1)), m, dark=1., floor=False)      # (a dark core, or light shows between the beds)
    beds(f, lo, hi, m, cols, (thick[0] * (1.8 if far else 1), thick[1] * (1.8 if far else 1)), step * (1.9 if far else 1), .75 if far else .45, scale, seed, out); return m
def under(m, f, lo, hi, cols, thick, step, seed, out=.35):
    """the undersides of overhanging beds: the same rock built upside down, only its level faces kept"""
    q = M(1); beds(lambda p: f(p * A(1, -1, 1)), (lo[0], -hi[1], lo[2]), (hi[0], -lo[1], hi[2]), q, cols, thick, step, .45, 1., seed, out); V, N, C, I = np.array(q.V), np.array(q.N), np.array(q.C), np.array(q.I).reshape(-1, 3); I = I[(N[I][:, :, 1] > .9).all(1)]; u, j = np.unique(I, return_inverse=True); m.add(V[u] * A(1, -1, 1), np.tile([0, -1, 0], (len(u), 1)), np.minimum(C[u] * 1.45, 235), j.reshape(-1, 3)[:, ::-1].ravel().tolist())
def wave(p, k, a, s=0): return a * (np.sin(p[..., 0] / k + s) * np.sin(p[..., 2] / k * 1.3 + s * 2) + .5 * np.sin(p[..., 0] / k * 2.3 - p[..., 1] / k * .8 + s) * np.sin(p[..., 2] / k * 1.9 + s))


@thing('sidirourgeio', 'gods', 1500, 0)
def sidirourgeio(far):      # the smith god's door in the rock: a glowing cave between two bronze-shod pillars, an anvil as big as a cart
    m = M(80)
    def f(p): y = p[..., 1]; r = box(p, (0, 9, 11), (19 - .35 * 9, 13, 9.5), 4) + wave(p, 5.2, 1.5, 1) + np.clip(y - 13, 0, 9) * .55 - 1.2; cave = melt(box(p, (0, 3.4, 4), (4.4, 4.0, 9), 1.5), ball(p, (0, 6.4, 4), (4.6, 3.6, 9)), k=1.2); return np.maximum(r, -cave)
    if far is None: return crag(m, f, (-23, -4, -3), (23, 22, 24), DARKROCK, False, (1.8, 4.0), .6, 3, out=.5)
    m.quad((5.2, .1, 7.5), (-5.2, .1, 7.5), (-5.2, 9.8, 7.5), (5.2, 9.8, 7.5), '#5a1c0c', glow=.5); Q_ = np.random.default_rng(5)
    for z_, c_, n_, h_ in ((7.0, '#a8330f', 9, 7.2), (6.2, '#e0601a', 8, 5.6), (5.4, '#ff9a30', 7, 4.0), (4.6, '#ffd27a', 5, 2.4)):      # tongues of fire, each row paler and lower than the one behind
        for k in range(n_): x = -4.4 + 8.8 * (k + .5) / n_ + Q_.uniform(-.3, .3); h = h_ * Q_.uniform(.7, 1.1); w_ = 8.8 / n_ * .85; s_ = Q_.uniform(-.5, .5); P_ = [(x - w_, .1), (x - w_ * .8, h * .34), (x - w_ * .2 + s_ * .4, h * .66), (x + s_, h), (x + w_ * .45 + s_ * .4, h * .60), (x + w_ * .85, h * .30), (x + w_, .1)]; [m.quad((P_[6 - i][0], P_[6 - i][1], z_), (P_[i][0], P_[i][1], z_), (P_[i + 1][0], P_[i + 1][1], z_), (P_[5 - i][0] + (.02 if i == 2 else 0), P_[5 - i][1], z_), c_, glow=1) for i in range(3)]
    m.quad((4.6, .12, 7.4), (4.6, .12, -1), (-4.6, .12, -1), (-4.6, .12, 7.4), '#c8501a', glow=.7, both=True)
    for e in (-1, 1): B.drum(m, e * 5.6, 0, -1.6, .85, 8.2, 16 if not far else 8, '#6a5a50', '#b57a34', order='doric')
    R_ = np.random.default_rng(12)      # the fire inside shows through the rock: cracks that glow, on the sides one rides past
    def out_(d_, z_, y_):      # how far out the rock's face lies on that side
        q = np.linspace(27, 8, 120); P_ = np.stack([d_ * q, np.full(120, y_), np.full(120, z_)], 1); k = int(np.argmax(f(P_) < 0)); return d_ * (q[k] + .16)
    for d_ in (-1, 1):
        for k in range(6 if not far else 4):
            z_, y_ = R_.uniform(3, 19), R_.uniform(.3, 2.5); wd = R_.uniform(.12, .22)
            for i in range(9 if not far else 5):
                q = 1 if not far else 2; z2, y2 = z_ + R_.uniform(-1.3, 1.3), y_ + R_.uniform(.7, 1.6) * q
                if y2 > 15: break
                n_ = len(m.V); m.rod((out_(d_, z_, y_), y_, z_), (out_(d_, z2, y2), y2, z2), wd * (1 - i / 10), wd * (1 - (i + 1) / 10), 4, '#ff7a22'); m.K[n_:] = [(255, 0, 0, 0)] * (len(m.V) - n_); z_, y_ = z2, y2
    m.box(0, 9.0, -1.6, 14, 1.4, 2.4, '#6a5a50'); m.box(0, 9.25, -1.6, 14.1, .8, 2.5, '#b57a34'); m.box(0, 0, -4.6, 2.4, 1.0, 1.5, '#4a3f38'); m.box(0, 1.0, -4.6, 1.3, .7, .9, '#3a3633'); m.box(0, 1.7, -4.6, 3.0, .7, 1.2, '#57524e', gloss=.5); m.lathe(1.5, 2.05, -4.6, [(.34, 0), (.01, 1.2)], 6, '#57524e', axis=(1, 0, 0)); m.box(-.3, 2.4, -4.6, .9, .18, .3, '#ffb050', glow=1); m.rod((2.3, .2, -5.4), (1.0, 2.9, -4.9), .10, .10, 6, B.WOOD); m.box(.9, 2.7, -4.9, 1.1, .6, .6, '#6a6560', gloss=.4)
    [m.lathe(x, 0, z, [(.6, 0), (.8, .5), (.7, .55), (.3, .75, '#ffcf5a')], 8, '#ff6a18', glow=1) for x, z in ((-3.4, -4.2), (3.9, -3.4))]; return m


@thing('atlas', 'gods', 2200, 0)
def atlas(far):      # Atlas: his feet beside the road, his hands under a slab of the mountain that hangs over it (the road runs along x at z −11 … −3: the model stands on its left edge, the cliff on the right)
    m = M(81); s = 9.2; J = dict(r=[(.21, 1.45, 0), (.40, 1.62, -.04), (.27, 1.92, -.08)], l=[(-.21, 1.45, 0), (-.40, 1.62, -.04), (-.27, 1.92, -.08)], kl=[(-.10, .93, 0), (-.20, .52, -.16), (-.22, .07, .02)], kr=[(.10, .93, 0), (.20, .52, -.10), (.24, .07, .12)]); c = '#a59a88'
    if far is not None: statue(m, J, 12000 if not far else 2400, .013 if not far else .028, robe='skirt', cloak=False, col=c, scale=s, at=(0, 0, 0), beard=True, lean=.10); m.box(0, -2.0, 0, 8.5, 2.1, 7, '#8f8676')
    def f(p): y = p[..., 1]; slab = box(p, (0, 24.0, -13), (15, 5.6, 17), 3.5) + wave(p, 6, 1.3, 2) + np.clip(19.2 - y, 0, 3) * .8; wall = box(p, (0, 10, -29), (17, 17, 8.5), 4) + wave(p, 5, 1.4, 5); notch = box(p, (0, 8, -8.5), (40, 9.6, 11.6), 2); return np.maximum(np.minimum(slab, wall), -notch)
    if far is None: m = M(81); under(m, f, (-19, 14, -39), (19, 31, 6), ROCK, (.9, 2.2), .6, 9, .45); return crag(m, f, (-19, -4, -39), (19, 31, 6), ROCK, False, (.9, 2.2), .6, 5, out=.45)
    return m


def cleft(far, e):      # one half of the rock that Zeus split: its inner face black and fused, veins of light still in it
    m = M(82 + e)
    def f(p): x = p[..., 0] * e; y = p[..., 1]; top = 41 + 3.5 * np.sin(p[..., 2] * .21 + e) + 2.2 * np.sin(x * .33 + e) - .84 * np.maximum(0, x - 6); face = 0.9 * np.sin(y * .55 + 1.2 * np.sin(p[..., 2] * .4)) + .7 * np.sin(p[..., 2] * .8 + y * .3); r = box(p, (e * 27, 15, 0), (26.5, 30, 15), 6) + wave(p, 7.5, 2.4, e) + np.clip(y - 6, 0, 40) * .10 + np.clip(np.abs(p[..., 2]) - 9 + .22 * np.clip(y, 0, 40), 0, 20) * .35 + np.maximum(y - top, 0); return np.maximum(r, (.4 + .10 * y * 0 + face * .5) - x)
    if far is None: return crag(m, f, (.2 if e > 0 else -58, -14, -19), (58 if e > 0 else -.2, 49, 19), ROCK, False, (1.6, 4.2), .8, 8 + e, out=.6)
    R = np.random.default_rng(3 + e)
    skin_x = lambda y, z: e * (.10 + .5 * (.9 * math.sin(y * .55 + 1.2 * math.sin(z * .4)) + .7 * math.sin(z * .8 + y * .3)))
    for k in range(7 if not far else 4):      # the bolt's veins: thin, jagged, running up the fused face, forking
        z, y = -9 + 18 * (k + .5) / 7 + R.uniform(-1, 1), R.uniform(.8, 3.5); r_ = R.uniform(.045, .085)
        for i in range(17 if not far else 8):
            q = 1 if not far else 2; z1, y1 = z + R.uniform(.25, 1.0) * (1 if i % 2 else -1) * q ** .5 + R.uniform(-.2, .2), y + R.uniform(.7, 1.5) * q; n_ = len(m.V); m.rod((skin_x(y, z), y, z), (skin_x(y1, z1), y1, z1), r_ * (1 - i / 26), r_ * (1 - (i + 1) / 26), 4, '#d8efff')
            if i in (5, 9) and not far: m.rod((skin_x(y1, z1), y1, z1), (skin_x(y1 + 1.4, z1 + 1.1), y1 + 1.4, z1 + 1.1 * (1 if k % 2 else -1)), r_ * .6, .01, 4, '#d8efff')
            m.K[n_:] = [(255, 0, 0, 0)] * (len(m.V) - n_); z, y = z1, y1
    return m
thing('schisma_l', 'gods', 2600, 0)(lambda far: cleft(far, 1)); thing('schisma_r', 'gods', 2600, 0)(lambda far: cleft(far, -1))


def tooth(k):      # a crag that leans out of the storm slope, 9 to 13 m of it over the ground
    m = M(90 + k); w, h, d, e = ((4.2, 12.5, 3.0, .34), (6.4, 8.5, 3.6, -.22), (3.2, 10.5, 4.4, .16))[k]
    def f(p): y = p[..., 1]; q = p.copy(); q[..., 0] = p[..., 0] - e * np.clip(y, 0, 99); top = h * (.80 + .20 * np.sin(q[..., 0] * .9 + k * 2) + .10 * np.sin(p[..., 2] * 1.4 + k)); r = box(q, (0, h * .3, 0), (w * .8, h * .85, d * .8), 1.4) + wave(p, 2.4, .8, k) + np.clip(y, 0, 40) * .16; r2 = box(q, (w * 1.15 * (1 if e < 0 else -1), h * .05, .6), (w * .55, h * .5, d * .7), 1.0, yaw=20) + wave(p, 2., .6, k + 3) + np.clip(y, 0, 40) * .10; return np.maximum(np.minimum(r, r2), y - top)
    return crag(m, f, (-13, -4, -8), (13, 15, 8), DARKROCK2, False, (.6, 1.5), .42, 30 + k, out=.35)


def keravnos(far, k):      # a pine that lightning struck: split, black, a little fire still in the split
    m = M(95 + k); R = np.random.default_rng(40 + k); g = 6 if far else 9; h = (7.5, 5.2, 9.0)[k]; lean = np.array(((.10, 0, .05), (-.16, 0, .03), (.05, 0, -.08))[k]); P = lambda y, s=0, o=0: A(lean[0] * y + s * (.10 + .10 * max(0, y - h * .30) ** 1.15) + o, y, lean[2] * y); C = ['#2b2623', '#39322d', '#201c1a']
    m.lathe(0, -.5, 0, [(.95, 0), (.62, .6), (.46, 1.3)], g, C[0])
    for s in (-1, 1):
        ys = np.linspace(.5, h * (1 if s > 0 else .74), 7); [m.rod(P(a_, s), P(b_, s), .34 * (1 - .75 * a_ / h), .34 * (1 - .75 * b_ / h), g - 3, C[(j + (s > 0)) % 3]) for j, (a_, b_) in enumerate(zip(ys, ys[1:]))]
        for q in range(4 if not far else 2):
            y = R.uniform(.42, .92) * ys[-1]; a_ = R.uniform(0, 6.283); L = R.uniform(1.0, 2.2) * (1.15 - y / h); b = P(y, s); e = b + A(math.cos(a_) * L, L * R.uniform(-.1, .5), math.sin(a_) * L); m.rod(b, e, .10, .05, 5, C[1]); far or m.rod(e, e + A(math.cos(a_ + .8) * L * .5, L * .35, math.sin(a_ + .8) * L * .5), .05, .015, 4, C[2])
    n = len(m.V); [m.rod(P(y), P(y + .62), .11, .07, 5, '#ff7a26') for y in (1.1, 1.7, 2.3)]; m.K[n:] = [(255, 0, 0, 0)] * (len(m.V) - n)
    return m
for k_ in range(3): thing(f'keravnos{k_}', 'gods', 700)(lambda far, k=k_: keravnos(far, k))


def titanas():      # the Titan who sleeps in the mountainside: brow, nose, lips and beard of rock, 50 m high
    m = M(84); s = 205.; hd = lambda p: F.head(p, None, True, at=(0, 0, 0))
    def f(p): y = p[..., 1]; back = ball(p, (0, -.02, .085), (.19, .20, .115)) + .008 * np.sin(p[..., 0] * 60 + 2 * np.sin(y * 30)) * np.sin(y * 50); return melt(hd(p) + .0020 * np.sin(y * 190 + 3 * np.sin(p[..., 0] * 40)), back, k=.022)
    def col(V, N): y = V[:, 1]; b = np.sin(y * 170 + 2.5 * np.sin(V[:, 0] * 30)) * .5 + .5; C = rgb('#978c7a') + (rgb('#b3a893') - rgb('#978c7a')) * b[:, None]; return np.where((N[:, 1] > .68)[:, None], rgb('#6d7246'), C)
    skin(f, (-.20, -.23, -.14), (.20, .19, .16), .0042, 17000, col, m, ao=(.012, 4), scale=s, at=(0, 24, 0), floor=False, dark=.34); return m


def poseidon():      # the sea god, waist-deep in the bay, five hundred metres over the water
    m = M(85); s = 640.; J = dict(r=[(.20, 1.43, 0), (.38, 1.33, -.06), (.44, 1.58, -.14)], l=[(-.20, 1.43, 0), (-.36, 1.20, -.10), (-.34, 1.10, -.36)]); hue = '#8fb3ae'; at = (0, -.93 * s, 0)
    carve = F.carve; hi = F.HI(J); carve(m, lambda p: np.maximum(F.body(p, J, None, True), .80 - p[..., 1]), lambda p: F.head(p, 'curls', True), 15000, .013, hue, (-hi[0], .78, -.62), hi, s, at, 0, gold_head=lambda V: np.abs(V[:, 1] - 1.735) < .014)
    P = lambda x, y, z: (x * s, at[1] + y * s, z * s); m.rod(P(.44, .60, -.18), P(.44, 1.98, -.18), .017 * s, .015 * s, 8, GOLD); m.rod(P(.31, 1.98, -.18), P(.57, 1.98, -.18), .016 * s, .016 * s, 6, GOLD); [m.rod(P(.44 + e * .13, 1.98, -.18), P(.44 + e * .13, 2.22 + .06 * (e == 0), -.18), .016 * s, .003 * s, 6, GOLD) for e in (-1, 0, 1)]
    R = np.random.default_rng(4)      # white water round him
    for r_, h, c in ((.46, 20, '#e8f2f1'), (.72, 11, '#cfe3e4'), (1.05, 6, '#b7d3d8')):
        n = 60; a = np.arange(n) / n * 6.283; q = 1 + .10 * np.sin(a * 5 + r_ * 9) + .06 * np.sin(a * 11 + 2); y = h * (.55 + .45 * np.sin(a * 7 + r_ * 5) ** 2)
        for k in range(n):
            j = (k + 1) % n; u = lambda i, w, hh: (math.sin(a[i]) * r_ * q[i] * w * s, hh, math.cos(a[i]) * r_ * q[i] * w * s * .8); m.quad(u(k, .86, 1), u(j, .86, 1), u(j, 1, y[j]), u(k, 1, y[k]), c, both=True); m.quad(u(k, 1, y[k]), u(j, 1, y[j]), u(j, 1.12, 1), u(k, 1.12, 1), c, both=True)
    return m


# ================================================================
def write(name, only=None):
    from pack_kit import pack
    from olympus.squeeze import squeeze
    sheet = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json')))['sheet']; fmt = json.load(open(os.path.join(ROOT, 'models/tokyo/oldtown.json')))['format']; out = os.path.join(ROOT, f'models/olympus/{name}.json'); L = [n for n in THINGS if KIT[n] == name]; Q = {}
    for n in L: a, b = THINGS[n](False), THINGS[n](True); Q[n] = [a.pack(), b.pack()]; print(f'  {n:14s} {len(a.I) // 3:6d} {len(b.I) // 3:6d}')
    json.dump({'format': fmt, 'note': f"Olympus's models ({name}): tools/olympus/kit.py", 'sheet': sheet, 'assets': Q, 'glow': {n: GLOW[n] for n in L if n in GLOW}, 'reach': {n: REACH[n] for n in L}, 'foot': {n: FOOT[n] for n in L}}, open(out, 'w'), separators=(',', ':')); pack(out); squeeze(out)


if __name__ == '__main__': [write(k) for k in (sys.argv[1:] or ['town', 'gods'])]
