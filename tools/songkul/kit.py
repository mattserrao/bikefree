#!/usr/bin/env python3
"""[songkul treatment, 26 Dec 2026] What stands along the road to Song-Kul as one street kit (scene "roadKit"), beside the yurts of models/nextregions/songkul.json: a six-pole swing, felt being rolled, a cauldron over its fire, rugs on a line, the line the foals are tied to, milking;
an eagle hunter on his rock, old standing stones, cranes, a boat and a landing stage, crags. Fronts look along −z. Two levels each.      python3 tools/songkul/kit.py [-v]      → models/songkul/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from roubaix.forms import K
from linncove.kit import person, hue
import transfagarasan.kit as TF
from tourmalet.kit import boulder as worn
KIT, REACH, FOOT = {}, {}, {}
POLE, POLED, ROPE, FELT, FELTD, IRON, RED, BLUE, GOLD, GREEN, STONE, STONED = '#8f6f4c', '#6a5038', '#b8a888', '#efece2', '#cfc9ba', '#2d2c2b', '#b5352a', '#2f5f86', '#d9a636', '#4f7a42', '#9a948a', '#75706a'
def boulder(m, *a, **k):      # Tourmalet's worn blocks in warmer, darker granite with paler beds
    i = len(m.C); worn(m, *a, **k); V = np.array(m.V[i:], float)
    for j, v in enumerate(V): m.C[i + j] = np.array(m.C[i + j], float) * np.array((1.02, 1.01, .97)) * (.93 + .09 * math.sin(v[1] * 5 + v[0] * 1.3) + .08 * math.sin(v[0] * 3.1 + v[2] * 4.3 + v[1] * 2))
def thing(name, reach=200, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f
def kalpak(m, x, y, z, n=8):      # the tall white felt hat with its dark turned-up brim
    m.lathe(x, y, z, [(.15, 0), (.175, .03), (.15, .09), (.145, .10)], n, '#2a2826'); m.lathe(x, y + .06, z, [(.14, 0), (.125, .14), (.07, .27), (.01, .31)], n, FELT)
def man(m, x, z, yaw, far, coat, legs, sit=0, y=0., arms=(), hat='kalpak', scarf=RED):
    m.marks = False; own = m.lathe; m.lathe = lambda x_, y_, z_, prof, *a, **k: None if prof[0] == (.25, 0) else own(x_, y_, z_, prof, *a, **k); T = person(m, x, z, yaw, 1 if far else 0, coat, legs, scarf, sit, y, arms); m.lathe = own; h = (.52 if sit else .92) + .80
    if hat == 'kalpak': p = T((0, h + .02, 0)); kalpak(m, *p)
    else: p = T((0, h - .02, .035)); m.ball(*p, .168, scarf, 9, sy=.98); q = T((0, h - .16, .10)); m.ball(*q, .11, scarf, 7, sy=1.1)      # (a headscarf, tied behind)
    return T


@thing('ks_altybakan', 420, 0)
def swing(far):      # three poles leaning together at each end, a beam across, a plank on ropes, two on it
    m = K(3); n = 7 if not far else 4; H = 5.2
    for s in (-1, 1):
        for dx, dz in ((.9, 0), (-.35, 1.7), (-.35, -1.7)): m.rod((s * (2.5 + dx), -.3, dz), (s * 2.34, H + .45, -dz * .07), .085, .06, n, POLE if dz else POLED)
        m.lathe(s * 2.36, H - .1, 0, [(.02, 0), (.19, .05), (.19, .30), (.02, .36)], 8, RED)
    m.rod((-2.7, H + .08, 0), (2.7, H + .08, 0), .075, .075, n, POLED); a = .30; z, y = -math.sin(a) * 4.4, H - math.cos(a) * 4.4
    for s in (-1, 1): [m.rod((s * .95, H + .08, d), (s * 1.0, y, z + d), .022, .022, 4, ROPE) for d in (-.12, .12)]
    m.box(0, y - .05, z, 2.3, .06, .42, '#a5764a'); man(m, -.5, z, 0, far, '#a83a4a', '#30303a', 0, y, ((-.45, 1.25, 0), (.3, 1.2, -.1)), 'scarf', GOLD); man(m, .5, z, math.pi, far, BLUE, '#3a342e', 0, y, ((-.45, 1.25, 0), (.3, 1.2, -.1))); return m


@thing('ks_kiyiz', 220, 0)
def felt(far):      # wool laid out on a reed mat, three women rolling it, the last roll beside
    m = K(4); m.marks = False; m.box(0, .03, 0, 6.4, .05, 2.6, '#c9b487')
    for i, c in enumerate((FELT, RED, FELT, BLUE, FELT, GOLD, FELT)): m.box(-2.6 + i * .56, .085, 0, .50, .05, 2.1, c)
    m.rod((1.75, .36, -1.25), (1.75, .36, 1.25), .30, .30, 14 if not far else 8, '#e4dfd0'); [m.rod((1.75, .36, d), (1.75, .36, d + .05), .312, .312, 14 if not far else 8, RED) for d in (-.8, 0, .75)]
    for i, (z, c, s) in enumerate(((-.85, '#7a3a5a', GOLD), (0, '#2f6a6a', RED), (.85, '#8a3a2a', '#e9e2d0'))): man(m, 2.42, z, -math.pi / 2 - math.pi, far, c, '#4a4038', 1, -.22, ((-.2, .42, -.45), (.2, .42, -.45)), 'scarf', s)
    m.rod((-4.2, .32, -.9), (-3.5, .32, 1.3), .30, .30, 10, FELTD); return m


@thing('ks_kazan', 220, 0)
def cauldron(far):      # a black pot on its iron ring over the fire, a woman with a ladle, wood
    m = K(5); m.marks = False; n = 14 if not far else 7; m.lathe(0, .02, 0, [(.75, 0), (.78, .10), (.6, .16), (.02, .10)], n, '#3a342f')
    for a in np.arange(0, 6.28, 2.09): m.rod((math.cos(a) * .72, 0, math.sin(a) * .72), (math.cos(a) * .5, .72, math.sin(a) * .5), .03, .03, 5, IRON)
    m.lathe(0, .42, 0, [(.02, 0), (.36, .06), (.60, .26), (.68, .46), (.72, .48), (.66, .49), (.58, .40), (.02, .36)], n, '#211f1e'); m.lathe(0, .80, 0, [(.59, 0), (.01, .02)], n, '#d8c08a')
    [m.rod((math.cos(a) * .1, .12, math.sin(a) * .1), (math.cos(a) * .85, .08, math.sin(a) * .85), .05, .045, 5, ('#4a3624', '#e07a2a')[i % 2]) for i, a in enumerate(np.arange(.3, 6.4, 1.2))]
    man(m, 0, 1.15, 0, far, '#a8432f', '#4a3a4a', 0, 0, ((-.28, 1.02, -.3), (.18, 1.15, -.55)), 'scarf', '#f0e8d8'); m.rod((.20, 1.22, .58), (.05, .72, .12), .02, .02, 4, '#8a6a44'); [m.rod((1.3 + .16 * (i % 4), .10 + .16 * (i // 4), -.5), (1.3 + .16 * (i % 4), .10 + .16 * (i // 4), .5), .08, .08, 6, ('#7a6248', '#665038')[i % 2]) for i in range(10)]; return m


@thing('ks_kilem', 360, 0)
def rugs(far):      # felt rugs in plain bold colours hung out on a line to air
    m = K(6); m.marks = False; X = (-5.4, -1.8, 1.8, 5.4)
    for x in X: m.rod((x, -.3, 0), (x, 2.55, 0), .06, .05, 6, POLED)
    for a, b in zip(X, X[1:]): m.rod((a, 2.42, 0), (b, 2.42, 0), .018, .018, 3, ROPE)
    for i, (c, d) in enumerate(((RED, '#2a2a30'), (GOLD, RED), (BLUE, FELT), (FELT, RED), ('#7a2f4a', GOLD), (GREEN, FELT))):
        x = -4.5 + i * 1.8; w = 1.44
        for s in (-1, 1):
            z = s * .035; m.face((x - w / 2, .52, z * 3), (x + w / 2, .52, z * 3), (x + w / 2, 2.44, z), (x - w / 2, 2.44, z), c, (0, 0, s))
            q = lambda u, v: (x - w / 2 + w * u, .52 + 1.92 * v, (z * 3 + (z - z * 3) * v) + s * .014)
            for v0, v1, e in ((.05, .11, d), (.89, .95, d), (.14, .165, FELT), (.835, .86, FELT)): m.face(q(.0, v0), q(1, v0), q(1, v1), q(0, v1), e, (0, 0, s))
            for v in (.31, .50, .69):
                for u in (.2, .5, .8): m.face(q(u - .13, v), q(u, v - .085), q(u + .13, v), q(u, v + .085), d if (round(u * 10) + round(v * 100)) % 2 else FELT, (0, 0, s))
            for k in range(0 if far else 12): m.rod(q((k + .5) / 12, 0), tuple(np.array(q((k + .5) / 12, 0)) - (0, .10, 0)), .008, .006, 3, FELTD)
    return m


@thing('ks_jele', 200, 0)
def foal_line(far):      # a rope pegged low along the grass, halters on it
    m = K(7); [m.rod((x, -.2, 0), (x, .55, 0), .05, .04, 5, POLED) for x in (-8, 0, 8)]; m.rod((-8, .45, 0), (8, .45, 0), .022, .022, 4, ROPE); [m.rod((x, .45, 0), (x + .1, .05, .5), .014, .014, 3, RED) for x in np.arange(-7, 8, 2)]; return m


@thing('ks_saan', 200, 0)
def milker(far):      # someone on one knee with a pail; two churns
    m = K(8); m.marks = False; man(m, 0, 0, 0, far, '#8a3a4a', '#4a4038', 1, -.16, ((-.14, .55, -.52), (.14, .55, -.52)), 'scarf', '#f0e8d8'); m.lathe(0, .02, -.62, [(.02, 0), (.17, .01), (.20, .34), (.17, .33), (.16, .22), (.01, .22)], 10, '#c7ccd0')
    for x in (.9, 1.35): m.lathe(x, 0, .3, [(.02, 0), (.21, .01), (.21, .46), (.13, .60), (.15, .68), (.02, .69)], 10, '#b9bfc4')
    return m


def eagle(m, x, y, z, far, k=1.):      # wings up, just come to the glove
    m.lathe(x, y, z, [(.02, 0), (.13 * k, .12 * k), (.16 * k, .30 * k), (.11 * k, .50 * k), (.02, .58 * k)], 8, '#4a3420'); m.ball(x, y + .60 * k, z - .04 * k, .085 * k, '#8a6438', 8); m.rod((x, y + .60 * k, z - .10 * k), (x, y + .55 * k, z - .20 * k), .03 * k, .005, 5, '#d9a636')
    for s in (-1, 1):
        a, b, c = np.array((x + s * .10 * k, y + .42 * k, z)), np.array((x + s * .72 * k, y + .92 * k, z + .05)), np.array((x + s * 1.30 * k, y + 1.18 * k, z + .12)); lo = np.array((0, -.50 * k, .10))
        for p, q, u, v, col in ((a, b, .62, 1., '#5a4026'), (b, c, 1., .55, '#3f2c1a')):
            for f in (-1, 1): m.face(tuple(p), tuple(q), tuple(q + lo * v), tuple(p + lo * u), col if f < 0 else hue(col, '#b89a6a', .35), (0, 0, f))
        if not far: [m.face(tuple(c + lo * t + np.array((-s * .02, 0, 0))), tuple(c + np.array((s * .34 * k, (.10 - t * .5) * k, .03))), tuple(c + np.array((s * .32 * k, (.04 - t * .5) * k, .03))), tuple(c + lo * (t + .16)), '#332415', (0, 0, f)) for t in (0, .18, .36) for f in (-1, 1)]
    [m.face((x - .13 * k, y + .05, z + .05), (x + .13 * k, y + .05, z + .05), (x + .17 * k, y - .28 * k, z + .22), (x - .17 * k, y - .28 * k, z + .22), '#6a4c2c', (0, 0, f)) for f in (-1, 1)]


@thing('ks_berkutchi', 420, 0)
def hunter(far):      # on a crag as tall as a man, his eagle on the raised glove
    m = K(9); m.marks = False; boulder(m, (2.5, 1.9, 1.9), 611, 1 if far else 3); boulder(m, (1.3, .8, 1.0), 612, 1 if far else 2, at=(2.6, 0, .5)); boulder(m, (.9, .6, .8), 613, 1 if far else 2, at=(-2.3, 0, -.7)); y = max(v[1] for v in m.V if abs(v[0]) < .5 and abs(v[2]) < .5) - .04; man(m, 0, 0, .35, far, '#3a4a66', '#4a3a2c', 0, y, ((-.62, 1.52, -.42), (.30, .85, -.12))); T = lambda p: (p[0] * math.cos(.35) - p[2] * math.sin(.35), y + p[1], p[0] * math.sin(.35) + p[2] * math.cos(.35)); g = T((-.62, 1.58, -.42)); eagle(m, *g, far, 1.25); m.lathe(0, y + .60, 0, [(.19, 0), (.215, .05), (.21, .14), (.18, .17)], 9, RED); return m


for i, (h, w, a) in enumerate(((2.3, .52, .05), (1.8, .46, -.09), (2.7, .60, .03))):
    def stone(far, i=i, h=h, w=w, a=a):      # an old standing stone, roughly hewn, a face only just to be seen
        m = K(30 + i); TF.crag(m, (w, h * .74, w * .52), 700 + i, 24 if far else 120, '#a09a8e'); 
        for j, v in enumerate(m.V): m.V[j] = np.array((v[0] + v[1] * a, v[1], v[2]))
        return m
    thing(f'ks_balbal{i}', 300)(stone)


def crane(m, x, z, yaw, far, down=0):
    c, s = math.cos(yaw), math.sin(yaw); T = lambda p: (x + p[0] * c - p[2] * s, p[1], z + p[0] * s + p[2] * c); G, D = '#a9b0b6', '#2f3236'
    [m.rod(T((q, 0, 0)), T((q * .7, .78, .02)), .022, .026, 5, D) for q in (-.07, .07)]; ax = (s * .96, .28, -c * .96); p = T((0, .80, .34)); m.lathe(*p, [(.02, 0), (.13, .12), (.19, .34), (.15, .58), (.06, .74), (.01, .78)], 8, G, axis=ax); p = T((0, .86, .28)); m.lathe(*p, [(.01, 0), (.09, .06), (.10, .2), (.02, .3)], 6, D, axis=(-s * .8, -.6, c * .8))
    N = [(0, 1.02, -.32), (0, 1.35, -.40), (0, 1.62, -.34), (0, 1.70, -.44)] if not down else [(0, 1.0, -.34), (0, .92, -.62), (0, .55, -.78), (0, .28, -.82)]
    for a, b in zip(N, N[1:]): m.rod(T(a), T(b), .045, .036, 6, D)
    e = N[-1]; m.ball(*T(e), .055, D, 7); d = (0, e[1] - (.02 if not down else .14), e[2] - (.18 if not down else .05)); m.rod(T(e), T(d), .022, .005, 4, '#b8a25a'); t = (0, e[1] - .02, e[2] + .22) if not down else (0, e[1] + .16, e[2] + .12); m.rod(T(e), T(t), .035, .004, 4, '#f4f4f0')
@thing('ks_turna', 260, 0)
def cranes(far):      # grey cranes by the water, some with their heads down
    m = K(12); m.marks = False; [crane(m, x, z, y, far, d) for x, z, y, d in ((0, 0, .3, 0), (1.5, .9, 1.9, 1), (-1.3, 1.2, -.8, 0), (2.6, -.6, -2.2, 0), (-2.5, -.4, 2.6, 1), (.6, 2.3, 3.0, 0), (4.0, 1.0, .9, 1))]; return m


@thing('ks_kayik', 260, 0)
def boat(far):      # a blue rowing boat drawn up on the grass
    m = K(13); m.marks = False; n = 9 if not far else 5; L = 2.2; P = []
    for i in range(n):
        t = i / (n - 1) * 2 - 1; w = .78 * (1 - abs(t) ** 2.6) + .02; k = .10 * t * t * 3; P.append([(t * L, .62 + k, -w), (t * L, .12 + k * .7, -w * .55), (t * L, .02 + k * .8, 0), (t * L, .12 + k * .7, w * .55), (t * L, .62 + k, w)])
    for A, B in zip(P, P[1:]):
        for j, to in enumerate(((0, 0, -1), (0, -1, -1), (0, -1, 1), (0, 0, 1))): m.face(A[j], B[j], B[j + 1], A[j + 1], '#2f6f9a' if j in (0, 3) else '#e6e0d0', to); m.face(A[j], B[j], B[j + 1], A[j + 1], '#b08a5a', tuple(-q for q in to))
        for j in (0, 4): m.rod(A[j], B[j], .035, .035, 4, '#e8e2d2')
    [m.box(x, .40, 0, .26, .05, 1.36, '#a5764a') for x in (-.9, .2, 1.1)]; [m.rod((-1.6, .66, s * .3), (1.7, .72, s * .5), .028, .028, 5, '#c9a878') for s in (-1, 1)]; return m


@thing('ks_prichal', 320, 0)
def stage(far):      # a landing stage: planks on posts, out over the water along −z
    m = K(14); n = 26 if not far else 6; [m.box(0, -.06, -(i + .5) * 13 / n, 1.8, .07, 13 / n * .9, ('#a58a68', '#927856', '#b29874')[i % 3]) for i in range(n)]
    for z in np.arange(-.6, -13.1, -3.05): [m.rod((s * .85, -4.5, z), (s * .85, .55 if z < -9 else .12, z), .09, .085, 6, POLED) for s in (-1, 1)]
    return m


for i, (sz, sd) in enumerate((((3.4, 3.0, 2.6), 41), ((4.6, 3.9, 3.0), 57), ((2.6, 4.6, 2.2), 73), ((5.6, 2.7, 3.4), 91))):
    def rock(far, i=i, sz=sz, sd=sd):      # a crag out of the turf with its broken pieces round it
        m = K(40 + i); boulder(m, sz, sd, 1 if far else 3); [boulder(m, np.array(sz) * k, sd + 7 + j, 1 if far else 2, at=(math.cos(a) * sz[0] * 1.02, 0, math.sin(a) * sz[2] * 1.15)) for j, (a, k) in enumerate(((.5, .42), (2.5, .30), (3.6, .50), (5.2, .24)))]; return m
    thing(f'ks_kesek{i}', 420)(rock)
for i, sz in enumerate(((1.1, .75, .9), (1.6, 1.05, 1.3), (2.3, 1.4, 1.8))):
    def small(far, i=i, sz=sz): m = K(60 + i); boulder(m, sz, 160 + i, 1 if far else 2); far or [boulder(m, np.array(sz) * k, 170 + i * 5 + j, 1, at=(math.cos(a) * sz[0] * 1.2, 0, math.sin(a) * sz[2] * 1.2)) for j, (a, k) in enumerate(((.6, .34), (3.1, .26)))]; return m
    thing(f'ks_tash{i}', 240)(small)
for n in ('tf_capita', 'tf_gard'): KIT[n], REACH[n], FOOT[n] = TF.KIT[n], TF.REACH[n], TF.FOOT[n]
KIT['sv_wimpel'], REACH['sv_wimpel'], FOOT['sv_wimpel'] = TF.KIT['sv_wimpel'], TF.REACH['sv_wimpel'], TF.FOOT['sv_wimpel']


@thing('ks_kamysh', 260, 0)
def reeds(far):      # a stand of reeds at the water's edge
    m = K(77); m.marks = False; R = np.random.default_rng(5)
    for i in range(26 if far else 70):
        x, z = R.normal(0, 1.7), R.normal(0, .7); h = R.uniform(.9, 1.7) * (1.15 if far else 1); a = R.uniform(0, 3.14); w = .075 if not far else .13; dx, dz = math.cos(a) * w, math.sin(a) * w; lx, lz = R.normal(.12, .10), R.normal(0, .10); c = ('#6f7a3a', '#87873f', '#a3975a', '#5f7034')[i % 4]
        for s in (1, -1): m.tri((x - dx, -.7, z - dz), (x + dx, -.7, z + dz), (x + lx, h, z + lz), c, (s * math.sin(a), 0, -s * math.cos(a)))
        if i % 3 == 0 and not far: m.rod((x + lx * .92, h * .86, z + lz * .92), (x + lx * 1.05, h * 1.06, z + lz * 1.05), .035, .022, 4, '#7a5a38')
    return m


def rocks():
    """the great rocks as placed models, so that the engine gives them its own stone (names ending in _stack: js/engine/adopt.js) → models/songkul/rocks.json"""
    import base64; b = lambda a: base64.b64encode(a.tobytes()).decode(); SC = 1000; A = {}
    for i in range(4):
        for tail, lv in (('', 0), ('-lod1', 1)):
            m = KIT[f'ks_kesek{i}'](lv); V = np.array(m.V, float)[m.I]; V[:, 1] -= .9; F = V.reshape(-1, 3, 3); fn = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); ok = np.linalg.norm(fn, axis=1) > 1e-7; N = np.array(m.N, float)[m.I]; C = np.array(m.C, float)[m.I]; keep = np.repeat(ok, 3); V, N, C = V[keep], N[keep], C[keep]
            A[f'ks_tor{i}_stack{tail}'] = {'position': b(np.round(V * SC).astype('<i2')), 'normal': b(np.clip(np.round(N * 127), -127, 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}; assert np.abs(V).max() * SC < 32767
    p = os.path.join(ROOT, 'models/songkul/rocks.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SC, 'note': 'Song-Kul: tools/songkul/kit.py rocks', 'assets': A}, open(p, 'w'), separators=(',', ':'), ensure_ascii=False); print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(p) // 1024, 'KB')


def main():
    rocks(); [KIT.pop(f'ks_kesek{i}') for i in range(4)]
    from pack_kit import pack
    from pittsburgh_kit import two
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/songkul/street.json'); os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({'format': T['format'], 'note': 'Song-Kul: tools/songkul/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items()})


if __name__ == '__main__': main()
