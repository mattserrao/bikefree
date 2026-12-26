#!/usr/bin/env python3
"""[stelvio treatment, 25 Dec 2026] The small things of a South Tyrol pass road as one street kit (scene "roadKit"): flower troughs, a fountain, a maypole, lamps, larch fences, a footbridge, a water wheel, boulders dry and under snow, the 48 number stones, a baker's stall, an old roller half buried in snow, parasols, deck chairs, a bearded vulture. Fronts face −z. Two levels each.
  python3 tools/stelvio/street_kit.py [-v]      → models/stelvio/street.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import lump, person, hue
from pittsburgh_kit import M, two, rgb
KIT, REACH, FOOT = {}, {}, {}
LARCH, LARCHD, LARCHL, STONE, STONED, STONEL, IRON, WHITE, RED, PINK, GREEN, SNOW, WATER, GOLD = '#8a5a34', '#5d3b22', '#b07c4c', '#8c8a84', '#63615c', '#b4b1a8', '#2a2e31', '#f2efe6', '#c3232f', '#e0578f', '#3f6a2c', '#eaf0f7', '#7fb0b6', '#d9a63c'


def thing(name, reach=150, foot=.5):
    def f(fn): KIT[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def blooms(m, x, y, z, w, d, n, far, cols=(RED, PINK, WHITE), k=1.):      # a bank of geraniums: leaves below, heads above
    R = m.R; m.box(x, y - .04, z, w, .16 * k, d, GREEN)
    for i in range(n // (3 if far else 1)):
        a, b, r = x + R.uniform(-.5, .5) * w, z + R.uniform(-.55, .55) * d, R.uniform(.07, .12) * k * (1.5 if far else 1); m.ball(a, y + .10 * k + R.uniform(0, .20) * k, b, r, cols[i % len(cols)] if R.random() < .72 else GREEN, 4 if far else 5)


@thing('sv_trog', 170)
def trough(far):
    m = M(3); m.box(0, 0, 0, 2.0, .10, .5, LARCHD); m.box(0, .10, 0, 2.2, .44, .56, LARCH)
    if not far: [m.box(0, .10 + y, -.29, 2.24, .03, .03, LARCHD) for y in (.13, .29)]; [m.box(sx * 1.06, .06, 0, .08, .52, .62, LARCHL) for sx in (-1, 1)]
    blooms(m, 0, .56, 0, 2.1, .5, 34, far, k=1.25); return m


@thing('sv_kuebel', 120)
def tub(far): m = M(4); m.lathe(0, 0, 0, [(.30, 0), (.40, .52), (.36, .54), (.01, .50)], 10 if not far else 6, LARCH); blooms(m, 0, .54, 0, .7, .7, 16, far, (PINK, WHITE, RED)); return m


@thing('sv_brunnen', 200)
def fountain(far):
    m = M(5); s = 14 if not far else 8; m.box(0, 0, 0, 4.4, .16, 2.4, STONED); m.box(0, .16, -.85, 4.0, .74, .22, STONE); m.box(0, .16, .85, 4.0, .74, .22, STONE); [m.box(sx * 1.89, .16, 0, .22, .74, 1.5, STONE) for sx in (-1, 1)]
    [m.box(0, .90, z, 4.2, .10, .32, STONEL) for z in (-.85, .85)]; [m.box(sx * 1.89, .90, 0, .32, .10, 1.4, STONEL) for sx in (-1, 1)]; m.quad((-1.8, .78, -.76), (-1.8, .78, .76), (1.8, .78, .76), (1.8, .78, -.76), WATER, gloss=.9)
    m.box(0, .7, .55, .52, 1.5, .52, STONE); m.lathe(0, 2.2, .55, [(.36, 0), (.36, .12), (.20, .2), (.15, .7), (.22, .8), (.30, .92), (.22, 1.12), (.02, 1.22)], s, STONEL); m.rod((0, 1.75, .3), (0, 1.62, -.25), .035, .03, 5, IRON); m.rod((0, 1.62, -.25), (0, .78, -.36), .03, .05, 5, '#d8eaf0')
    for sx in (-1, 1): m.box(sx * 1.35, 1.0, .85, .9, .26, .30, LARCH); blooms(m, sx * 1.35, 1.28, .85, .9, .34, 12, far)
    return m


@thing('sv_maibaum', 420)
def maypole(far):
    m = M(6); s = 8 if not far else 5; H = 17
    for i in range(17): m.rod((0, i, 0), (0, i + 1, 0), .20 - .006 * i, .194 - .006 * i, s, WHITE if i % 2 else '#4f7fb4')
    for y, r in ((11.2, 1.35), (13.0, 1.0), (14.6, .7)): m.ring(0, y, 0, r, .16, 18 if not far else 9, GREEN, (0, 1, 0), 5 if not far else 3, .3); [m.rod((0, y + .9, 0), (math.cos(a) * r, y + .1, math.sin(a) * r), .015, .015, 3, GOLD) for a in np.arange(4) * 1.571]
    for k in range(5): m.lathe(0, 16.4 + k * .62, 0, [(1.05 - .19 * k, 0), (.05, 1.0)], s, GREEN)
    for y in (4.5, 6.2, 7.9): m.box(0, y, 0, 2.4 - .1 * y, .10, .10, LARCHD); [m.box(sx * (1.0 - .05 * y), y + .1, 0, .5, .62, .06, c) for sx, c in ((-1, RED), (1, GOLD))]
    m.box(0, 0, 0, 1.1, 1.0, 1.1, STONE); return m


@thing('sv_laterne', 260)
def lamp(far):
    m = M(7); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.18, 0), (.18, .3), (.07, .42), (.055, 3.1)], s, IRON); m.rod((0, 3.0, 0), (0, 3.25, -.55), .03, .03, 5, IRON); m.lathe(0, 2.62, -.6, [(.10, 0, IRON), (.17, .08), (.20, .44), (.02, .46)], 6, '#ffdca0', glow=1); m.lathe(0, 3.05, -.6, [(.25, 0), (.03, .2)], 6, IRON)
    if not far: m.box(0, 1.7, 0, .7, .26, .26, LARCH); blooms(m, 0, 1.98, 0, .74, .32, 12, far, k=.9)
    return m


@thing('sv_zaun', 190, 0)
def fence(far):      # 4 m of the valley's fence: split larch rails through leaning stakes
    m = M(8)
    for x in (-1.35, 0, 1.35): m.rod((x - .06, -.4, -.09), (x + .05, 1.32, -.05), .05, .035, 4, LARCHD); m.rod((x + .10, -.4, .10), (x - .02, 1.25, .05), .05, .035, 4, LARCH)
    for y, t in ((.34, .02), (.68, -.03), (1.02, .02)): m.box(0, y + t, 0, 4.15, .10, .05, (LARCH, LARCHL, LARCHD)[int(y * 3) % 3], yaw=t * .4)
    return m


@thing('sv_steg', 260, 0)
def footbridge(far):      # a plank bridge over the stream, 14 m along x, a hump in the middle
    m = M(9); n = 14 if not far else 6; f = lambda x: .9 * (1 - (x / 7) ** 2)
    for i in range(n): x0, x1 = -7 + 14 * i / n, -7 + 14 * (i + 1) / n; [m.quad((x0, f(x0) + dy, -.85), (x0, f(x0) + dy, .85), (x1, f(x1) + dy, .85), (x1, f(x1) + dy, -.85), c, both=True) for dy, c in ((0, LARCHL), (-.28, LARCHD))]; [m.quad((x0, f(x0) - .28, z), (x1, f(x1) - .28, z), (x1, f(x1) + .02, z), (x0, f(x0) + .02, z), LARCHD, both=True) for z in (-.87, .87)]
    for z in (-.8, .8):
        for i in range(9): x = -6.8 + 1.7 * i; m.box(x, f(x), z, .10, 1.1, .10, LARCH)
        for y in (.55, 1.05): [m.rod((-6.8 + 1.7 * i, f(-6.8 + 1.7 * i) + y, z), (-5.1 + 1.7 * i, f(-5.1 + 1.7 * i) + y, z), .045, .045, 4, LARCHL) for i in range(8)]
    [m.box(sx * 6.8, -2.6, 0, 1.2, 2.7, 2.2, STONE) for sx in (-1, 1)]; return m


@thing('sv_wasserrad', 260, 0)
def wheel(far):      # an overshot wheel, its hub at the origin; it turns in the plane it faces
    m = M(10); n = 16 if not far else 10; r = 2.7
    for z in (-.55, .55): m.ring(0, 0, z, r, .13, n * 2, LARCHD, (0, 0, 1), 4); [m.rod((0, 0, z), (math.cos(a) * r, math.sin(a) * r, z), .07, .07, 4, LARCH) for a in np.arange(8) * .7854]
    for i in range(n): a = i / n * 6.2832; c, s = math.cos(a), math.sin(a); p = lambda q, z: (c * q, s * q, z); m.quad(p(r - .35, -.55), p(r - .35, .55), p(r + .30, .55), p(r + .30, -.55), hue(LARCH, '#3a3a34', .5 + .4 * m.R.random()), both=True)
    m.rod((0, 0, -.9), (0, 0, .9), .20, .20, 8, IRON); return m


def boulder(seed, size, snow=0, wet=0):
    def f(far):
        m = M(seed); R = m.R; base = hue('#7f7c76', '#5f5d59', R.random())
        for k in range(1 if far else 3): lump(m, (0, .30 * size[1], 0) if k == 0 else (R.uniform(-1, 1) * size[0], .12 * size[1], R.uniform(-1, 1) * size[2]), np.array(size) * (1 if k == 0 else R.uniform(.22, .42)), seed + 30 + k * 7, 9 if far else 14 if k == 0 else 8, base, rough=.20)
        C = np.array(m.C); V = np.array(m.V); N = np.array(m.N)
        for i in range(len(V)):
            if wet: C[i] = C[i] * (.5 + .5 * min(1, max(0, V[i][1] / (.35 * size[1]))))
            t = min(1, max(0, (N[i][1] - .25) / .35)) * snow; C[i] = C[i] + (rgb(SNOW) - C[i]) * t
        m.C = list(C); return m
    return f
for i, (sz) in enumerate(((1.1, .8, .9), (1.7, 1.2, 1.3), (2.6, 1.9, 2.0))): thing(f'sv_fels{i}', 260)(boulder(20 + i, sz)); thing(f'sv_bachfels{i}', 220, 0)(boulder(24 + i, (sz[0], sz[1] * 1.1, sz[2]), wet=1)); thing(f'sv_schneefels{i}', 300)(boulder(28 + i, sz, snow=1))


def stone(n):
    def f(far):      # a hewn block with the bend's number painted on it, white on a dark field
        from glockner.kit import glyphs
        m = M(100 + n); m.box(0, -.5, 0, 1.75, .85, .80, STONED); m.box(0, .30, 0, 1.55, 1.85, .55, hue(STONE, STONEL, .3)); m.box(0, 2.15, 0, 1.68, .16, .68, STONEL); m.quad((.66, .62, -.29), (-.66, .62, -.29), (-.66, 1.98, -.29), (.66, 1.98, -.29), '#2d3134')
        if not far or n:
            P = glyphs(str(n), 1.02); w = P[..., 0].max() - P[..., 0].min(); k = min(1, 1.14 / w)
            for t in P: q = [(-c[0] * k, .79 + c[1], -.335) for c in t]; a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); q = q if a[2] < 0 else q[::-1]; m.add(q, [(0, 0, -1)] * 3, rgb('#f7f5ee'), [0, 1, 2])
        return m
    return f
for n in range(1, 49): thing(f'sv_nr{n:02d}', 330)(stone(n))


@thing('sv_baecker', 260)
def baker(far):      # a little wagon with a striped awning, its counter full of loaves and pretzels
    m = M(11); m.box(0, .45, .3, 3.2, 1.0, 1.7, '#c8553a'); m.box(0, 1.45, 1.05, 3.2, 1.3, .2, '#d8c49a'); m.box(0, 1.45, .1, 3.4, .10, 2.3, LARCHL); [m.box(sx * 1.55, 1.5, -.9, .09, 1.35, .09, LARCHD) for sx in (-1, 1)]
    for i in range(8): x0, x1 = -1.8 + .45 * i, -1.35 + .45 * i; m.quad((x1, 2.62, -1.5), (x0, 2.62, -1.5), (x0, 3.15, 1.1), (x1, 3.15, 1.1), WHITE if i % 2 else '#c8553a', both=True); m.quad((x0, 2.62, -1.5), (x1, 2.62, -1.5), (x1, 2.38, -1.52), (x0, 2.38, -1.52), WHITE if i % 2 else '#c8553a', both=True)
    for i in range(12 if not far else 5): m.ball(-1.4 + 2.8 * m.R.random(), 1.62, -.7 + .8 * m.R.random(), .17, '#b9783a', 6 if not far else 4, sy=.6)
    if not far: [m.ring(-1.2 + .48 * i, 2.18, -.92, .16, .045, 10, '#9c5a26', (0, 0, 1), 4) for i in range(6)]
    [m.ring(sx * 1.1, .42, -.62, .36, .07, 12 if not far else 7, IRON, (0, 0, 1), 4) for sx in (-1, 1)]; person(m, -.4, .5, .75, far, '#f2efe6', '#3b4250', '#f2efe6', arms=((-.5, 1.2, -.3), (.5, 1.2, -.3))); return m


@thing('sv_walze', 260, 0)
def roller(far):      # the road menders' old steam roller, left where the winter caught it: up to its axles in snow
    m = M(12); s = 16 if not far else 9; G, B = '#37563f', '#1f2325'
    m.lathe(-.72, .9, -2.0, [(.02, 0), (.98, .01), (.98, 1.43), (.02, 1.44)], s, '#6f655a', axis=(1, 0, 0)); [m.lathe(sx * 1.05 - .2, 1.05, 1.2, [(.02, 0), (1.15, .01), (1.15, .40), (.02, .41)], s, '#6f655a', axis=(1, 0, 0)) for sx in (-1, 1)]
    m.lathe(0, 1.75, -1.9, [(.55, 0), (.56, 2.3), (.6, 2.32), (.02, 2.4)], s, G, axis=(0, 0, 1)); m.lathe(0, 2.2, -1.75, [(.17, 0), (.15, 1.5), (.24, 1.6), (.24, 1.75)], 8, B); m.box(0, 1.3, 1.3, 1.5, 1.1, 1.5, G); [m.box(sx * .8, 1.3, z, .07, 2.2, .07, B) for sx in (-1, 1) for z in (.55, 2.0)]; m.box(0, 3.5, 1.25, 2.1, .12, 2.1, '#5b4a3a', snow=.32); m.lathe(.62, 1.9, .3, [(.02, 0), (.42, .02), (.42, .1), (.02, .12)], 12, '#a8402c', axis=(1, 0, 0)); m.ring(0, 1.75, -1.0, .57, .03, s, GOLD, (0, 0, 1), 4); m.ring(0, 1.75, -.2, .57, .03, s, GOLD, (0, 0, 1), 4)
    for x, z, r, h in ((-1.4, -1.6, 1.7, 1.0), (1.3, .4, 1.9, .9), (0, 2.4, 2.0, 1.3), (.6, -2.9, 1.5, .8)): m.lathe(x, -.4, z, [(r, 0), (r * .82, h * .55), (r * .45, h * .92), (.02, h)], 12 if not far else 7, SNOW)
    m.lathe(0, 2.30, -1.0, [(.30, 0), (.22, .10), (.02, .14)], 8, SNOW); return m


@thing('sv_tisch', 220)
def table(far, col='#e9dfc6'):
    m = M(13); m.box(0, .68, 0, 1.7, .07, .8, LARCHL); [m.box(sx * .7, 0, 0, .08, .7, .7, LARCHD) for sx in (-1, 1)]; [m.box(0, .42, sz * .78, 1.7, .06, .32, LARCHL) for sz in (-1, 1)]; [m.box(sx * .7, 0, sz * .78, .07, .42, .28, LARCHD) for sx in (-1, 1) for sz in (-1, 1)]; m.rod((0, 0, 0), (0, 2.6, 0), .03, .03, 5, LARCHD)
    for i in range(8): a, b = i * .7854, (i + 1) * .7854; p = lambda t, r, y: (math.cos(t) * r, y, math.sin(t) * r); m.quad(p(a, 1.6, 2.2), p(b, 1.6, 2.2), p(b, .02, 2.75), p(a, .02, 2.75), col if i % 2 else hue(col, '#c8553a', .8), both=True)
    if not far: [m.lathe(x, .75, z, [(.05, 0), (.055, .16), (.01, .15)], 6, '#d9a63c') for x, z in ((-.5, .1), (.2, -.15), (.6, .2))]
    return m


@thing('sv_liege', 170)
def deckchair(far):
    m = M(14); [m.box(sx * .33, .1, .1, .05, .42, .05, LARCH) for sx in (-1, 1)]; n = 5
    for i in range(n): z0, z1 = -.7 + 1.3 * i / n, -.7 + 1.3 * (i + 1) / n; y = lambda z: .34 + .75 * max(0, (z + .1) / .7) ** 1.3; m.quad((-.32, y(z0), z0), (.32, y(z0), z0), (.32, y(z1), z1), (-.32, y(z1), z1), '#3d76a8' if i % 2 else WHITE, both=True)
    return m


@thing('sv_wimpel', 260, 0)
def pennants(far):      # 8 m of pennants on two larch poles, along x
    m = M(15); [m.rod((sx * 4, -.6, 0), (sx * 4, 4.0, 0), .06, .05, 5, LARCHD) for sx in (-1, 1)]; f = lambda x: 3.85 - .55 * (1 - (x / 4) ** 2); cols = ('#d8437c', '#f0a03c', WHITE, '#3f8f8a', '#f0c83c')
    for i in range(16): x0, x1 = -4 + .5 * i, -3.5 + .5 * i; m.rod((x0, f(x0), 0), (x1, f(x1), 0), .012, .012, 3, IRON); c = cols[i % 5]; a, b, d = (x0 + .04, f(x0 + .04), 0), (x1 - .04, f(x1 - .04), 0), ((x0 + x1) / 2, f(x0) - .52, .05); m.quad(a, b, d, d, c, both=True)
    return m


@thing('sv_stange', 260, 0)
def pole(far): m = M(16); [m.rod((0, -.8 + i * .62, 0), (0, -.18 + i * .62, 0), .05, .05, 5, '#e2611c' if i % 2 else '#22262a') for i in range(7)]; return m


@thing('sv_fernrohr', 130)
def telescope(far): m = M(17); m.lathe(0, 0, 0, [(.22, 0), (.10, .1), (.07, 1.15)], 7, IRON); m.lathe(0, 1.35, .35, [(.07, 0), (.09, .3), (.12, .8), (.02, .81)], 8, '#5d6b72', axis=(0, .12, -1)); return m


@thing('sv_schnee', 220, 0)
def heap(far):      # what the blower left: a heap of old snow in lumps
    m = M(18); R = m.R
    for k in range(7 if not far else 3): x, z, r = R.uniform(-1.6, 1.6), R.uniform(-.9, .9), R.uniform(.5, 1.05); lump(m, (x, .12, z), np.array((r, r * .7, r)), 60 + k, 9 if not far else 6, hue(SNOW, '#cfdae6', R.random() * .8), rough=.16)
    return m


@thing('sv_geier', 1400, 0)
def vulture(far):      # a bearded vulture, larger than life, circling: it hangs 34 m out from the hub, banked into its turn, wings 7 m across
    m = M(19); D, L_, B = '#2b2a2c', '#4a4744', '#c98a4a'; T = lambda x, y, z: (34 + x * .94 + y * .34, y * .94 - x * .34, z); q = lambda a, b, c, d, col: m.quad(T(*a), T(*b), T(*c), T(*d), col, both=True)
    for i in range(6): z0, z1 = -1.1 + .36 * i, -.74 + .36 * i; w = lambda z: .30 * math.sqrt(max(.02, 1 - ((z + .05) / 1.15) ** 2)); [q((sx * w(z0), 0, z0), (0, sy * w(z0), z0), (0, sy * w(z1), z1), (sx * w(z1), 0, z1), B if sy < 0 or i == 0 else L_) for sx in (-1, 1) for sy in (-1, 1)]
    for sx in (-1, 1):
        P = [(0.2, .05, -.55, .75), (1.2, .28, -.80, .55), (2.3, .34, -.62, .45), (3.2, .22, -.18, .62), (3.75, .12, .32, .55)]
        for a, b in zip(P, P[1:]): q((sx * a[0], a[1], a[2]), (sx * b[0], b[1], b[2]), (sx * b[0], b[1] - .02, b[3]), (sx * a[0], a[1] - .02, a[3]), D); q((sx * a[0], a[1] + .01, a[2]), (sx * b[0], b[1] + .01, b[2]), (sx * b[0], b[1] + .01, b[2] + .22), (sx * a[0], a[1] + .01, a[2] + .28), L_)
    q((-.2, 0, .95), (.2, 0, .95), (.42, 0, 1.9), (-.42, 0, 1.9), D); q((-.42, 0, 1.9), (.42, 0, 1.9), (0, 0, 2.35), (0, 0, 2.35), D); return m


def main():
    from pack_kit import pack
    A = {n: two(f) for n, f in KIT.items()}; T = json.load(open(os.path.join(ROOT, 'models/nippon/tokyo-street.json'))); out = os.path.join(ROOT, 'models/stelvio/street.json')
    json.dump({'format': T['format'], 'note': 'The Stelvio: tools/stelvio/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': {}, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'), ensure_ascii=False); pack(out)
    import gzip; print(os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in KIT.items() if not n.startswith('sv_nr') or n == 'sv_nr48'})


if __name__ == '__main__': main()
