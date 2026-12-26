#!/usr/bin/env python3
"""[dades treatment, 26 Dec 2026] What belongs to the Dadès alone, as a street kit beside Tichka's (houses, shops, stalls, animals and people come from models/tichka/street.json): kasbahs of red earth in five shapes, storks on a tower,
a village mosque, a footbridge of trunks, women washing at the river, a boy fishing, a donkey under a tower of barley, great carpets hung down the rock, rose hedges, a stone channel, the café over the hairpins and its terrace.
   python3 tools/dades/street_kit.py [-v]      → models/dades/street.json
A model's front is −z; y up; metres; a house's front stands on its own origin and it runs back from there."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import tichka.street_kit as K
from tichka.street_kit import M, two, rgb, tint, pise, hole, flat, beast, person, sign, N, EARTHS, STONE, STONE2, BEAM, ROOFC, LIME, PANE, BLUE, GREEN, WOOD
from athens.kit import leaves
P = lambda *a: os.path.join(ROOT, *a); EXTRA, REACH, FOOT = {}, {}, {}
RED, RED2, RED3 = '#b07d5c', '#a56f52', '#bf9169'


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def crown(m, x, y, z, w, d, col, far, n=None):
    """stepped corner horns and a row of merlons on a wall's head"""
    for a in (-1, 1):
        for b in (-1, 1): X, Z = x + a * (w / 2 - .32), z + b * (d / 2 - .32); m.box(X, y, Z, .72, .8, .72, tint(col, 1.08)); m.box(X, y + .8, Z, .46, .55, .46, tint(col, 1.1)); m.box(X, y + 1.35, Z, .22, .4, .22, tint(col, 1.1))
    if far: return
    k = n or max(1, int(w / 1.3))
    for i in range(1, k): q = -w / 2 + w * i / k; [m.box(x + q, y, z + b * (d / 2 - .22), .42, .5, .34, tint(col, 1.05)) for b in (-1, 1)]
    k = max(1, int(d / 1.3))
    for i in range(1, k): q = -d / 2 + d * i / k; [m.box(x + a * (w / 2 - .22), y, z + q, .34, .5, .42, tint(col, 1.0)) for a in (-1, 1)]


def tower(m, x, z, w, h, col, far, seed, lean=.7, y=0.):
    """a tapering tower: plain below, windows framed in lime, bands of brick relief near its head"""
    pise(m, x, y - 1., z, w, w, h + 1., col, far, lean, seed, 1.15); top = w - 2 * lean; crown(m, x, y + h, z, top, top, col, far, 4); o = lambda q: w / 2 - lean * (q + 1) / (h + 1)
    for i, q in enumerate(np.arange(h * .36, h - 2.6, 2.9)):
        for s in 'flrb'[:N(far, 4, 3)]: e = o(q) - .02; hole(m, s, x + (0 if s in 'fb' else (-e if s == 'l' else e)), y + q, z + (0 if s in 'lr' else (-e if s == 'f' else e)), .5, .95, LIME if i else None, PANE, far, .07)
    e = o(h - 1.4)
    for q, t in ((h - 2.35, 1.1), (h - .75, 1.1)): m.box(x, y + q, z, 2 * e + .16, .16, 2 * e + .16, tint(col, t))
    if not far:
        for s in 'flr':
            for u in np.linspace(-e + .5, e - .5, 6): hole(m, s, x + (u if s == 'f' else (-e if s == 'l' else e)), y + h - 1.95, z + (-e if s == 'f' else u), .2, .9, None, tint(col, .55), far, .03)


def block(m, x, z, w, d, h, col, far, seed, door=True, rows=2, y=0.):
    """a kasbah's body: high blank walls, windows small and only in the upper floors, a painted gate"""
    pise(m, x, y - 1., z, w, d, h + 1., col, far, .3, seed, 1.1); m.quad((x - w / 2 + .5, y + h - .15, z - d / 2 + .5), (x - w / 2 + .5, y + h - .15, z + d / 2 - .5), (x + w / 2 - .5, y + h - .15, z + d / 2 - .5), (x + w / 2 - .5, y + h - .15, z - d / 2 + .5), ROOFC); crown(m, x, y + h, z, w - .5, d - .5, col, far)
    for r in range(rows):
        q = h - 2.5 - 2.9 * r; e = .3 * (q + 1) / (h + 1)
        if q < 2.6: break
        for u in np.linspace(-w / 2 + 1.8, w / 2 - 1.8, max(2, int(w / 3))): hole(m, 'f', x + u, y + q, z - d / 2 + e - .02, .62, 1.0, LIME if r == 0 else None, PANE, far, .08)
        for s in 'lr': [hole(m, s, x + (-1 if s == 'l' else 1) * (w / 2 - e + .02), y + q, z + u, .6, .95, None, PANE, far, .08) for u in np.linspace(-d / 2 + 2, d / 2 - 2, max(2, int(d / 4)))]
    if door:
        hole(m, 'f', x, y, z - d / 2 - .02, 2.1, 3.1, LIME, WOOD, far, .14); m.box(x, y + 3.25, z - d / 2 - .1, 3., .24, .4, BEAM)
        if not far: [m.box(x + q, y + .05, z - d / 2 - .19, .07, 2.95, .05, tint(WOOD, .6)) for q in (-.7, -.35, 0, .35, .7)]
    if not far: [m.box(x + q, y + h - 1.0, z - d / 2 + .1, .14, .14, .6, BEAM) for q in np.arange(-w / 2 + 1, w / 2 - .8, 1.05)]


def base(m, x, z, w, d, deep=6.): m.box(x, -deep, z, w + 1.2, deep + .5, d + 1.2, STONE2)


@thing('kasa', 3200, .3)
def kasa(far): m = M(400); base(m, 0, 8, 16, 16); block(m, 0, 8, 14, 14, 9.6, RED, far, 1); [tower(m, x, z, 4.9, h, tint(RED, t), far, 3 + i) for i, (x, z, h, t) in enumerate(((-7, 1.2, 15.5, 1.03), (7, 1.2, 17.2, 1.06), (-7, 14.8, 14.6, .98), (7, 14.8, 16, 1.0)))]; return m


@thing('kasb', 3200, .3)
def kasb(far):      # a long house: a high keep, a lower wing, a walled yard
    m = M(401); base(m, 2, 7, 30, 14); block(m, -5, 7, 12, 12, 11.5, RED2, far, 5); block(m, 8, 7.5, 14, 10, 6.6, tint(RED2, 1.06), far, 9, False, 1)
    for i, (x, z, w, h) in enumerate(((-11, 1.2, 4.6, 18.5), (1, 1.2, 4.6, 16.6), (-11, 12.8, 4.4, 15.4), (15, 2.4, 4.0, 10.8), (15, 12.4, 4.0, 10))): tower(m, x, z, w, h, tint(RED2, 1.02 + .02 * (i % 3)), far, 11 + i)
    pise(m, 8, -1, 1.2, 12, .7, 3.6, RED3, far, .04, 3); hole(m, 'f', 8, 0, .84, 1.8, 2.4, LIME, BLUE, far, .08); return m


@thing('kasc', 3200, .3)
def kasc(far):      # two slender towers and a gate between
    m = M(402); base(m, 0, 5.5, 13, 11); block(m, 0, 5.5, 10, 9.4, 12.6, RED3, far, 15, rows=3); tower(m, -5.4, 1.4, 4.3, 19.5, tint(RED3, 1.04), far, 21, .75); tower(m, 5.4, 1.4, 4.3, 18, tint(RED3, 1.0), far, 22, .75); return m


@thing('kasruine', 2400, .3)
def ruine(far):      # rain has eaten it: towers worn to stumps, one still whole, its walls broken
    m = M(403); R = np.random.default_rng(8); base(m, 0, 7, 18, 14); C = tint(RED3, .98); tower(m, 6.6, 1.5, 4.6, 13.8, C, far, 31)
    for x, z, w, h, l in ((-7, 1.4, 4.6, 8.4, 1.3), (-7, 12.8, 4.4, 5.6, 1.5), (6.8, 12.8, 4.4, 9.4, 1.4)): pise(m, x, -1, z, w, w, h, tint(C, R.uniform(.92, 1.02)), far, l, int(h * 7)); m.lathe(x, h - 1.05, z, [((w - 2 * l) * .66, 0), ((w - 2 * l) * .42, .8), (.05, 1.3)], N(far, 7, 5), tint(C, 1.05))
    for a, b, z in ((-5, 4.6, .8), (-5, 4.8, 13.4)):
        n = N(far, 11, 4); hs = 3.4 + 2.8 * np.abs(np.sin(np.linspace(.3, 4.6, n + 1) + z)) + R.uniform(-.5, .5, n + 1); X = np.linspace(a, b, n + 1)
        for i in range(n):
            for q, s in ((-.36, 1), (.36, .8)): m.quad((X[i], -1, z + q), (X[i + 1], -1, z + q), (X[i + 1], hs[i + 1], z + q * .5), (X[i], hs[i], z + q * .5), tint(C, s * R.uniform(.95, 1.04)), both=True)
            m.quad((X[i], hs[i], z - .18), (X[i + 1], hs[i + 1], z - .18), (X[i + 1], hs[i + 1], z + .18), (X[i], hs[i], z + .18), tint(C, 1.08), both=True)
    for i in range(N(far, 9, 3)): m.ball(R.uniform(-6, 5), .1, R.uniform(-2.5, 10), R.uniform(.5, 1.2), tint(C, R.uniform(.9, 1.05)), 6, sy=.5)
    return m


def stork(m, x, y, z, q, far, up=0):
    s = N(far, 8, 5); m.rod((x, y, z), (x, y + .95, z), .045, .045, 4, '#d8502a'); m.lathe(x, y + .95, z + .34 * q, [(.03, 0), (.25, .2), (.27, .5), (.05, .95)], s, '#f4f1e8', axis=(0, .25, -q)); m.rod((x, y + 1.15, z + .45 * q), (x, y + 1.0, z + .85 * q), .19, .03, s, '#24201e'); m.rod((x, y + 1.3, z - .36 * q), (x, y + 1.95 + up * .3, z - .62 * q), .09, .065, s, '#f4f1e8'); m.ball(x, y + 2.02 + up * .3, z - .66 * q, .12, '#f4f1e8', s); m.rod((x, y + 2.02 + up * .3, z - .72 * q), (x, y + 1.9 + up * .9, z - 1.28 * q), .045, .01, 4, '#d8502a')


@thing('cigognes', 1600, .3)
def cigognes(far):      # a tower by itself, a stork's nest as wide as a cart on its head, two birds in it, one coming in
    m = M(404); base(m, 0, 2.6, 5, 5); tower(m, 0, 2.6, 5.2, 12.6, RED, far, 41, .8); y = 13.6; R = np.random.default_rng(3); m.lathe(0, y - 1., 2.6, [(.8, 0), (1.5, .7), (1.95, 1.3), (1.95, 1.65), (1.5, 1.5), (.05, 1.45)], N(far, 13, 7), '#6f5a42')
    for i in range(N(far, 34, 10)): a = R.uniform(0, 6.28); r = R.uniform(1.4, 1.95); m.rod((math.cos(a) * r, y - .1 + R.uniform(0, .8), 2.6 + math.sin(a) * r), (math.cos(a + .8) * r * 1.12, y + .1 + R.uniform(0, .8), 2.6 + math.sin(a + .8) * r * 1.12), .05, .035, 3, tint('#7a6448', R.uniform(.7, 1.2)))
    stork(m, -.55, y + .45, 2.4, 1, far, 1); stork(m, .7, y + .45, 2.9, -1, far); return m


@thing('tour', 1800, .3)
def tour(far): m = M(415); base(m, 0, 2.6, 5, 5); tower(m, 0, 2.6, 5.4, 11.4, RED2, far, 44, .75); pise(m, 5.6, -1, 1.6, 6.4, .6, 3.2, RED3, far, .04, 45); return m


@thing('mosquee', 1800, .3)
def mosquee(far):      # a village mosque of earth: a low hall behind a row of plain arches, a square tower with a smaller one on it; no writing, no signs
    m = M(405); E = RED3; base(m, 0, 5, 13, 10); block(m, 0, 5, 12, 9, 4.6, E, far, 51, False, 0); w = 3.5; pise(m, 5.4, -1, 1.7, w, w, 13.4, tint(E, 1.05), far, .22, 53); m.box(5.4, 12.3, 1.7, 3.3, .35, 3.3, tint(E, .9)); crown(m, 5.4, 12.6, 1.7, 3.0, 3.0, E, far, 3); pise(m, 5.4, 12.4, 1.7, 1.5, 1.5, 2.6, tint(E, 1.05), far, .1, 55); m.lathe(5.4, 15, 1.7, [(.85, 0), (.8, .35), (.45, .8), (.02, 1.05)], N(far, 10, 6), LIME)
    for x in (-4.2, -1.9, .4, 2.7): m.box(x, 0, .42, 1.5, 2.7, .16, LIME); m.box(x, 0, .36, 1.16, 2.45, .16, '#3a2c24')
    for q in (4.4, 7.2, 10): [hole(m, s, 5.4 + (0 if s == 'f' else (-1.58 if s == 'l' else 1.58)), q, 1.7 + (-1.58 if s == 'f' else 0), .5, 1.1, LIME, PANE, far, .06) for s in 'flr']
    return m


@thing('passerelle', 900, 0)
def passerelle(far):      # a footbridge of poplar trunks on three stone piers, 30 m, somebody halfway over; its length lies along x, its deck at y 0
    m = M(406); R = np.random.default_rng(9); L = 15.
    for x in (-10.5, -3.5, 3.5, 10.5): m.box(x, -3.4, 0, 1.5, 3.1, 2.4, STONE); m.box(x, -.34, 0, 1.7, .16, 2.6, tint(STONE, 1.12))
    for z in (-.7, 0, .7): [m.rod((a, -.16, z), (a + 7.2, -.16, z + .05), .17, .14, N(far, 7, 4), '#8a6c4c') for a in (-14.5, -7.4, -.2, 7.2)]
    for x in np.arange(-L, L, N(far, .42, 1.6)): m.box(x, 0, R.uniform(-.05, .05), N(far, .34, 1.5), .08, 2.0 + R.uniform(-.12, .15), tint('#a58560', R.uniform(.82, 1.12)))
    for z in (-1, 1): [m.rod((x, 0, z), (x, 1.1, z * 1.06), .05, .04, 4, '#7a5e42') for x in np.arange(-L + .4, L, 3.0)]; m.rod((-L, 1.05, z * 1.05), (L, 1.05, z * 1.05), .035, .035, 4, '#8a6c4c')
    person(m, far, 1.5, .08, .1, 1.57, '#b23a2c', '#5a4a40', '#d9a53a', 1.1, .6, True); person(m, far, .2, .08, -.2, 1.57, '#2c5a78', '#5a4a40', '#efe4d0', .72, .2); return m


@thing('laveuses', 420, .4)
def laveuses(far):      # three women washing at the water's edge, cloths spread on the stones
    m = M(407); R = np.random.default_rng(4)
    for x, c, h in ((-1.9, '#b23a2c', '#d9a53a'), (.1, '#2f6a92', '#efe4d0'), (2.0, '#d08a2e', '#b23a2c')): n = N(far, 9, 5); m.lathe(x, 0, 0, [(.62, 0), (.58, .22), (.34, .5), (.30, 1.0), (.10, 1.12)], n, c); m.ball(x, 1.27, -.10, .15, '#b98a68', n, sy=1.1); m.lathe(x, 1.24, -.04, [(.2, -.08), (.21, .12), (.12, .24), (.001, .27)], n, h); [m.rod((x + q * .3, .92, -.05), (x + q * .12, .42, -.72), .075, .055, 5, c) for q in (-1, 1)]; m.lathe(x + .1, .02, -.95, [(.42, 0), (.5, .22), (.46, .22), (.4, .06)], n, ('#c9a262', '#4a7a9a', '#c8552f')[int(x + 2) % 3])
    for i in range(N(far, 9, 5)): x, z = -4.4 + 1.1 * i, 1.5 + R.uniform(-.3, .9); m.ball(x, .05, z, .5, tint(STONE, R.uniform(.95, 1.2)), 7, sy=.5); m.box(x, .30, z, .95, .05, .75, ('#efe4d0', '#c8302a', '#2c5a78', '#d9a53a', '#e8a0a8', '#f4f0e6')[i % 6], R.uniform(-.4, .4))
    m.rod((-3.4, 0, 2.9), (-3.4, 2.1, 2.9), .05, .05, 4, BEAM); m.rod((3.4, 0, 2.9), (3.4, 2.1, 2.9), .05, .05, 4, BEAM); [m.quad((x, 2.05, 2.9), (x + 1.2, 2.05, 2.9), (x + 1.15, .9, 2.95), (x + .05, .85, 2.95), c, both=True) for x, c in ((-3.1, '#f4f0e6'), (-1.6, '#c8302a'), (0, '#d9a53a'), (1.6, '#2f6a92'))]; return m


@thing('pecheur', 420, .5)
def pecheur(far):      # a boy on a great stone, a cane over the water, his straw hat, a tin beside him; larger than life
    m = M(408); n = N(far, 9, 5); m.ball(0, .35, .1, 1.35, tint(STONE, 1.15), n, sy=.62); y = 1.12; m.lathe(0, y, 0, [(.33, 0), (.30, .3), (.27, .75), (.09, .9)], n, '#e8c13a'); m.ball(0, y + 1.08, 0, .19, '#a87a58', n, sy=1.1); m.lathe(0, y + 1.16, 0, [(.52, 0), (.2, .07), (.17, .24), (.01, .27)], n, '#e2c98e')
    for q in (-1, 1): m.rod((q * .15, y + .08, -.1), (q * .19, y - .02, -.78), .12, .09, 6, '#2c4a72'); m.rod((q * .19, y - .02, -.78), (q * .2, y - .72, -.95), .085, .06, 6, '#a87a58'); m.rod((q * .28, y + .72, 0), (q * .08, y + .42, -.55), .075, .055, 5, '#e8c13a')
    m.rod((0, y + .36, -.4), (.4, y + 2.7, -4.6), .035, .015, 4, '#c9a24a'); m.rod((.4, y + 2.7, -4.6), (.42, -.4, -5.1), .008, .008, 3, '#f4f0e6'); m.lathe(.9, .75, .3, [(.16, 0), (.18, .34), (.16, .34), (.15, .05)], n, '#5a86a0'); return m


@thing('ane', 420, .7)
def ane(far):      # a donkey one hardly sees under a tower of green barley, an old man before it
    m = M(409); beast(m, 0, 0, 1.05, '#8a7a6a', far, None, .25); R = np.random.default_rng(6)
    for i in range(N(far, 44, 12)): a = R.uniform(0, 6.28); h = R.uniform(0, 1); r = 1.05 * (1 - .55 * h) * R.uniform(.55, 1); m.ball(math.cos(a) * r * .95, 1.35 + h * 1.75, .1 + math.sin(a) * r * 1.15, R.uniform(.24, .36), tint('#66743a', R.uniform(.75, 1.25)), N(far, 6, 4), sy=1.15)
    for i in range(N(far, 130, 0)): a = R.uniform(0, 6.28); h = R.uniform(0, 1); r = 1.3 * (1 - .5 * h); x, y, z = math.cos(a) * r, 1.3 + h * 1.9, .1 + math.sin(a) * r * 1.15; m.quad((x - .05, y, z), (x + .05, y, z), (x + math.cos(a) * .25 + .02, y + .42, z + math.sin(a) * .25), (x + math.cos(a) * .25 - .02, y + .42, z + math.sin(a) * .25), tint('#8a944c', R.uniform(.8, 1.15)), both=True)
    m.rod((-.8, 1.7, .1), (.8, 1.7, .1), .03, .03, 4, '#c9b896'); m.rod((0, 1.4, -1.35), (.1, 1.15, -2.3), .012, .012, 3, '#d8cbb0'); person(m, far, .1, 0, -2.5, 0, '#d9c9a8', '#5a4a40', '#efe4d0', 1.06, .35); return m


@thing('tapis', 900, 0)
def tapis(far):      # great carpets hung down a rock to air, 4 of them, 3 by 7 m, over a pole
    m = M(410); C = (('#b23a2c', '#f0dfc0', '#22405e'), ('#d08a2e', '#7a2c22', '#f0dfc0'), ('#22506a', '#f0dfc0', '#c8552f'), ('#8a2c3a', '#d9a53a', '#f0dfc0')); m.rod((-7.4, 7.6, 0), (7.4, 7.6, 0), .09, .09, 6, BEAM)
    for i, (a, b, c) in enumerate(C):
        x0, x1 = -7.0 + i * 3.6, -7.0 + i * 3.6 + 3.1; H = 6.6 + .5 * (i % 2); F = lambda t: -.10 - .10 * math.sin(t * 5 + i); n = N(far, 6, 2)
        for j in range(n): t0, t1 = j / n, (j + 1) / n; m.quad((x1, 7.6 - H * t0, F(t0)), (x0, 7.6 - H * t0, F(t0)), (x0, 7.6 - H * t1, F(t1)), (x1, 7.6 - H * t1, F(t1)), a, both=True)
        for t0, t1, q, k in ((.04, .07, b, .08), (.93, .96, b, .08), (.12, .30, c, .10), (.70, .88, c, .10), (.36, .64, b, .10), (.40, .60, a, .2), (.45, .55, c, .3)): k0, k1 = x0 + 3.1 * k, x1 - 3.1 * k; z = min(F(t0), F(t1), F((t0 + t1) / 2)) - .03 - .02 * (k > .15) - .02 * (k > .25); m.quad((k1, 7.6 - H * t0, z), (k0, 7.6 - H * t0, z), (k0, 7.6 - H * t1, z), (k1, 7.6 - H * t1, z), q)
    return m


@thing('roses', 260, 0)
def roses(far):      # 4 m of a hedge of roses, as they grow round every field here: grey-green, full of small pink flowers
    m = M(411); R = np.random.default_rng(12); n = N(far, 46, 9)
    for i in range(n): x = -1.95 + 3.9 * (i + .5) / n; m.ball(x, .5 + R.uniform(-.22, .42), R.uniform(-.3, .3), R.uniform(.26, .40) if not far else .55, tint('#47592f', R.uniform(.7, 1.25)), N(far, 6, 5), sy=1.05)
    for i in range(N(far, 64, 16)): a = R.uniform(0, 6.28); y = R.uniform(.35, 1.25); r = .66 * math.sqrt(max(.05, 1 - ((y - .6) / .8) ** 2)); x = R.uniform(-2, 2); m.ball(x, y, math.sin(a) * r, N(far, .075, .14), ('#e8708c', '#f29ab0', '#d84a70', '#f6bccb')[i % 4], 4, .03)
    return m


@thing('murette', 420, 0)
def murette(far): m = M(416); pise(m, 0, -.8, 0, 4.04, .5, 2.0, RED3, far, .04, 47); m.box(0, 1.2, 0, 4.08, .14, .62, tint(RED3, 1.12)); return m      # 4 m of a garden wall of earth


@thing('seguia', 260, 0)
def seguia(far):      # 4 m of a channel of laid stone, clear water in it
    m = M(412); R = np.random.default_rng(13); m.box(0, -.4, 0, 4.02, .62, .62, '#5f8f92', gloss=1)
    for z in (-.48, .48): x = -2.; 
    for z in (-.48, .48):
        x = -2.0
        while x < 1.98: w = min(R.uniform(.35, .8), 2.0 - x); m.box(x + w / 2, -.4, z, w - .02, .74 + R.uniform(-.05, .05), .36, tint(STONE, R.uniform(.85, 1.2))); x += w if not far else 1.4
    return m


@thing('cafe', 1600, .3)
def cafe(far):      # the café over the hairpins: two storeys of red earth, arches, a roof terrace with parasols
    m = M(413); w, d = 19., 9.; E = RED; m.box(0, -6, d / 2, w + .8, 6.4, d + .8, STONE2); pise(m, 0, .1, d / 2, w, d, 3.7, E, far, .05, 61)
    for i in range(5): x = -7.4 + i * 3.7; m.box(x, .1, -.02, 2.5, 2.9, .16, LIME); m.box(x, .1, -.06, 2.1, 2.65, .16, ('#2a221c', BLUE, '#2a221c', '#2a221c', BLUE)[i])
    m.box(0, 3.8, d / 2, w + .4, .3, d + .4, tint(BEAM, 1.1)); pise(m, -5.2, 4.1, d / 2, 8.4, d - .4, 3.3, tint(E, 1.05), far, .05, 63); [hole(m, 'f', x, 5.2, .22, .9, 1.25, LIME, PANE, far) for x in (-8.1, -6.2, -4.2, -2.3)]; flat(m, -5.2, 7.4, d / 2, 8.4, d - .4, far); tower(m, -9.2, 7.6, 3.6, 12.4, tint(E, 1.03), far, 65, .4)
    for x in np.arange(-.6, 9.4, N(far, .5, 2)): m.box(x, 4.1, .12, .07, .95, .07, BLUE)
    m.box(4.4, 5.02, .12, 10.2, .1, .12, BLUE); sign(m, 'CAFÉ DES LACETS', 4.3, 3.02, -.14, 8.6, '#22506a', '#f8f0dc', far, .74)
    for x, z, c in ((1.4, 2.4, '#c8552f'), (4.9, 2.6, '#efe4d0'), (8.0, 2.4, '#d9a53a'), (3.2, 6.2, '#efe4d0'), (6.8, 6.2, '#c8552f')): m.rod((x, 4.1, z), (x, 6.5, z), .04, .04, 4, '#e8e0d0'); m.lathe(x, 6.15, z, [(1.45, 0), (.001, .5)], N(far, 9, 6), c); m.lathe(x, 6.14, z, [(.001, .49), (1.45, 0)], N(far, 9, 6), tint(c, .7)); m.lathe(x, 4.1, z, [(.3, 0), (.05, .05), (.05, .7), (.55, .72), (.001, .74)], N(far, 9, 5), '#b98a5a')
    if not far: [person(m, far, x, 4.1, z, y, c, '#5a4a40', h, 1.0, a, False) for x, z, y, c, h, a in ((.4, 1.0, 0, '#d9c9a8', '#efe4d0', .1), (2.6, .9, 0, '#b23a2c', '#d9a53a', .8), (6.2, .9, 0, '#2c5a78', '#efe4d0', .2), (9.0, 1.2, 0, '#5f7a4a', '#efe4d0', .6))]
    return m


@thing('terrasse', 700, 0)
def terrasse(far):      # 6 m of a terrace's edge: flagstones, a low coped wall to lean on over the drop (at −z), a table under a parasol, two people looking down
    m = M(414); m.box(0, -4., 1.6, 6.02, 4.02, 4.2, STONE2); R = np.random.default_rng(15)
    for i in range(N(far, 6, 1)): [m.box(-2.5 + i, .02, z, .95, .05, .98, tint('#c99a72', R.uniform(.9, 1.1))) for z in (.4, 1.4, 2.4, 3.3)] if not far else m.box(0, .02, 1.7, 6, .05, 3.9, '#c99a72')
    m.box(0, 0, -.34, 6.02, .78, .4, tint(RED3, 1.0)); m.box(0, .78, -.34, 6.02, .12, .52, tint(RED3, 1.2)); return m


def block_(k):
    def f(far): m = M(430 + k); from_ = K.EXTRA[f'bloc{k}'](far); m.V, m.N, m.C, m.K, m.I = from_.V, from_.N, [np.asarray(c, float) * np.array([1.16, .92, .80]) for c in from_.C], from_.K, from_.I; return m
    return f
for _k in range(3): thing(f'roc{_k}', 420, .8)(block_(_k))


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'The Dadès Gorge: tools/dades/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; f = P('models/dades/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things', os.path.getsize(f) // 1024, 'KB')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
