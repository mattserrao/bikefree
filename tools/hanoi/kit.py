#!/usr/bin/env python3
"""[hanoi treatment, 23 Dec 2026] What stands in Hanoi's streets and in its lakes, as one street kit (js/world/toolbox/city/tokyo-street.js; helpers and format: tools/pittsburgh_kit.py).
Silk lanterns, lamps, scooters, tea stools, food stalls, flower sellers, the lakeside railing, swan boats, the mosaic wall of the dyke, and the sights, larger than life and lit for the evening: Turtle Tower,
the red bridge, Trấn Quốc's tower on its island, the flag tower, the north gate, the market hall. Cars and bicycles come from Tokyo's kit. Lettering is invented.
  python3 tools/hanoi/kit.py [-v]      → models/hanoi/street.json      a model's front is −z; y up; metres"""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, tbox, face, tint
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, GLOW, REACH, FOOT = {}, {}, {}, {}
IRON, RED, GOLD, WARM, STONE, WOOD, BRICK, LIME, TILE = '#2a302f', '#c22a22', '#e8b23a', '#ffd9a0', '#b9b0a0', '#7a4f32', '#9a5a42', '#d9c08a', '#9c4a34'
SILK = ['#ff5a2e', '#ffb52e', '#ff3d4a', '#ffd257', '#5fd0b0', '#ff8a3a', '#e86ad0', '#6aa8ff', '#ff6a3c']
def thing(name, reach=110, foot=.6, glow=None):
    def f(fn):
        EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot
        if glow: GLOW[name] = glow
        return fn
    return f


# ---------------------------------------------------------------------------------------------------------------- light
def silk(m, x, y, z, r, col, s, glow=.85):
    """a silk lantern: a ribbed onion on two small caps, a tassel"""
    m.lathe(x, y, z, [(.22 * r, -.98 * r), (.62 * r, -.72 * r), (.98 * r, -.12 * r), (.90 * r, .34 * r), (.45 * r, .82 * r), (.22 * r, .95 * r)], s, col, glow)
    if s > 5: m.lathe(x, y, z, [(.24 * r, .93 * r), (.24 * r, 1.08 * r), (.03, 1.12 * r)], s, '#5a2a1a'); m.lathe(x, y, z, [(.03, -1.12 * r), (.24 * r, -1.08 * r), (.24 * r, -.95 * r)], s, '#5a2a1a'); m.box(x, y - 1.95 * r, z, .10 * r, .9 * r, .10 * r, '#c22a22', glow=.25)
def rope(m, a, b, sag, n, r, col='#20201f', s=3):
    a, b = np.array(a, float), np.array(b, float); p = [a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, n + 1)]
    for u, v in zip(p, p[1:]): m.rod(u, v, r, r, s, col)
    return p
def garland(k):      # across the street: nine lanterns on a wire, from house to house
    def f(far):
        m = M(k); W = 7.4; p = rope(m, (-W, 7.0, 0), (W, 7.0, 0), 1.0, 12 if not far else 4, .012)
        for i in range(9): t = (i + .5) / 9; big = i % 2 == k % 2; silk(m, -W + 2 * W * t, 7.0 - 4 * t * (1 - t) - (.62 if big else .46), 0, .44 if big else .30, SILK[(i * 2 + k * 3) % 9], 9 if not far else 5)
        return m
    return f
for k in range(3): thing(f'denlong{k}', 230, 0, [13, '#ff9a5a', .75])(garland(k))
@thing('denchum', 120, 0, [7, '#ff9a50', .5])
def denchum(far):      # a cluster under an awning
    m = M(4); m.rod((0, 3.5, .4), (0, 3.5, -.7), .02, .02, 3, IRON)
    for i, (x, y, r) in enumerate(((-.5, 2.95, .26), (0, 2.75, .33), (.5, 3.0, .24))): m.rod((x, y + r, -.45), (x, 3.5, -.3), .008, .008, 3, IRON); silk(m, x, y, -.45, r, SILK[i * 2], 8 if not far else 4)
    return m
@thing('denpho', 260, .5, [16, '#ffd096', 1, 4.1])
def denpho(far):      # the old streets' lamp: cast iron, one hooded lantern on a bracket each side
    m = M(5); s = 9 if not far else 4; m.lathe(0, 0, 0, [(.22, 0), (.22, .14), (.15, .22), (.13, .8), (.08, .9), (.055, 1.1), (.045, 4.1), (.08, 4.2), (.02, 4.5)], s, IRON)
    for q in (-1, 1): m.rod((0, 4.0, 0), (q * .62, 4.32, 0), .025, .025, 4, IRON); m.lathe(q * .62, 3.72, 0, [(.09, 0), (.19, .42), (.24, .46), (.05, .66), (.02, .72)], s, WARM, .95)
    return m
@thing('dencao', 300, .5, [24, '#ffcf92', 1, 7.4])
def dencao(far):      # the avenues' lamp: a tall post, two arms
    m = M(6); s = 8 if not far else 4; m.lathe(0, 0, 0, [(.20, 0), (.20, .5), (.10, .62), (.065, 7.6)], s, '#3a4648')
    for q in (-1, 1): m.rod((0, 7.3, 0), (q * 1.5, 7.95, 0), .04, .035, 4, '#3a4648'); m.box(q * 1.75, 7.88, 0, .8, .09, .26, '#3a4648'); m.box(q * 1.75, 7.83, 0, .7, .05, .22, '#fff0d0', glow=1)
    return m
@thing('cotdien', 190, .4)
def cotdien(far):      # the poles of the old quarter and what hangs on them; the wires run 15 m to each side (z)
    m = M(7); s = 7 if not far else 4; m.lathe(0, 0, 0, [(.19, 0), (.13, 8.6)], s, '#a9a498')
    for y in (7.9, 7.2): m.box(0, y, 0, 1.5, .10, .10, '#6f6a60')
    m.box(-.28, 5.1, 0, .34, .62, .5, '#8f9290'); m.box(.26, 4.3, 0, .26, .4, .36, '#7c8682')
    if not far:
        for i in range(4): m.ring(.1 - .06 * i, 6.2 - i * .16, -.16, .34 - i * .03, .022, 12, '#1c1d1c', sides=3)
    for i, (x, y, g) in enumerate(((-.7, 8.0, .55), (0, 8.0, .7), (.7, 8.0, .5), (-.4, 7.3, .9), (.3, 7.3, 1.0), (.1, 6.4, .8), (-.1, 6.2, 1.1))):
        if far and i % 2: continue
        rope(m, (x, y, -15), (x, y, 0), g, 6 if not far else 3, .02 if i < 5 else .05, '#191a1a'); rope(m, (x, y, 0), (x, y, 15), g, 6 if not far else 3, .02 if i < 5 else .05, '#191a1a')
    return m


# ---------------------------------------------------------------------------------------------------------------- scooters and wheels
def wheel(m, x, y, z, r, s): m.lathe(x - .05, y, z, [(r * .55, 0), (r, .015), (r, .085), (r * .55, .10)], s, '#17181a', axis=(1, 0, 0)); m.lathe(x - .03, y, z, [(.02, 0), (r * .5, .03), (r * .5, .05), (.02, .07)], max(4, s - 2), '#9a9d9f', gloss=.4, axis=(1, 0, 0))
def moto(m, x, z, col, yaw, far, dark='#22262a'):
    """a step-through, nose along −z"""
    t = M(1); s = 9 if not far else 5; wheel(t, 0, .27, -.62, .27, s); wheel(t, 0, .27, .58, .27, s); d = tint(col, .8)
    def hull(prof, w, c, gloss=.5):      # a side shape given a width, its rim a little in
        n = len(prof); A = [(-w / 2, y, z_) for z_, y in prof]; B = [(w / 2, y, z_) for z_, y in prof]; cen = np.mean(prof, 0)
        t.add(A, [(-1, .1, 0)] * n, rgb(c), [k for j in range(1, n - 1) for k in (0, j, j + 1)], 0, gloss); t.add(B, [(1, .1, 0)] * n, rgb(c), [k for j in range(1, n - 1) for k in (0, j + 1, j)], 0, gloss)
        for j in range(n): a, b = prof[j], prof[(j + 1) % n]; e = np.array([0, b[0] - a[0], -(b[1] - a[1])]) * -1; e = e / (np.hypot(*e[1:]) + 1e-9); mid = np.array([(a[1] + b[1]) / 2 - cen[1], (a[0] + b[0]) / 2 - cen[0]]); e = e if e[1:] @ mid > 0 else -e; t.add([(-w / 2, a[1], a[0]), (w / 2, a[1], a[0]), (w / 2, b[1], b[0]), (-w / 2, b[1], b[0])], [e] * 4, rgb(c) * .95, [0, 1, 2, 0, 2, 3] if np.cross([w, 0, 0], [0, b[1] - a[1], b[0] - a[0]]) @ e > 0 else [0, 2, 1, 0, 3, 2], 0, gloss)
    hull([(-.42, .30), (-.52, .62), (-.44, 1.0), (-.36, 1.0), (-.30, .42), (-.12, .30)], .34, col); hull([(-.14, .24), (-.14, .34), (.12, .34), (.12, .24)], .30, dark, .1); hull([(.06, .32), (.10, .68), (.78, .78), (.82, .62), (.60, .40), (.30, .30)], .27, col); hull([(.04, .70), (.10, .80), (.74, .88), (.78, .79)], .25, '#1b1c1e', .2)
    t.rod((-.30, 1.02, -.36), (.30, 1.02, -.36), .02, .02, 4, '#26292b'); t.rod((0, .3, -.62), (0, 1.0, -.42), .035, .03, 4, '#8d9193'); t.box(0, .86, -.52, .17, .12, .06, '#fff3da', glow=.3); t.box(0, .68, .83, .16, .07, .03, '#ff3a28', glow=.45)
    if not far: [t.rod((q * .24, 1.02, -.37), (q * .30, 1.18, -.36), .008, .008, 3, IRON) for q in (-1, 1)]; [t.box(q * .31, 1.18, -.36, .10, .07, .02, '#26292b') for q in (-1, 1)]; t.box(0, .45, -.90, .15, .05, .34, d); t.rod((.13, .22, .3), (.15, .32, .86), .045, .05, 5, '#8d9193')
    ca, sa = math.cos(yaw), math.sin(yaw); k = len(m.V); R_ = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); m.V += list(np.array(t.V) @ R_.T + [x, 0, z]); m.N += list(np.array(t.N) @ R_.T); m.C += t.C; m.K += t.K; m.I += [k + i for i in t.I]
MOTO = ['#b3222a', '#e6e4dc', '#20304a', '#1f2224', '#5f7f8a', '#e9b93a', '#7a2f3a', '#2f6a5a', '#c9c6be']
def rank(k, n):      # a row of them, nose to the street
    def f(far):
        m = M(k)
        for i in range(n): moto(m, (i - (n - 1) / 2) * .74 + .05 * math.sin(i * 9 + k), .06 * math.sin(i * 5 + k), MOTO[(i * 4 + k * 2) % 9], .12 * math.sin(i * 7 + k) + .22, far)
        return m
    return f
thing('xemay5', 110)(rank(10, 5)); thing('xemay4', 110)(rank(11, 4)); thing('xemay3', 110)(rank(13, 3)); thing('xemay1', 90)(rank(12, 1))
BLOOM = ['#f2a6b8', '#f7e27a', '#e8443a', '#fff2e6', '#c78ae0', '#ff8a4a', '#f7c6d8']
def flowers(m, x, y, z, r, far, col, n=16):      # a bunch: leaves below, heads above
    m.lathe(x, y - .3, z, [(r * .35, 0), (r * .8, .28), (r * .5, .34)], 7 if not far else 4, '#3f7038'); R = m.R
    for i in range(n if not far else max(2, n // 4)): a, q = R.uniform(0, 6.28), r * math.sqrt(R.random()); m.ball(x + q * math.cos(a), y + .12 + (r - q) * .45, z + q * math.sin(a), .075 if not far else .13, tint(col, R.uniform(.88, 1.1)), 5, .06)
@thing('xehoa', 150)
def xehoa(far):      # the flower bicycle: two great baskets over its back wheel
    m = M(14); s = 11 if not far else 6
    for z in (-.55, .55): m.ring(0, .34, z, .32, .022, s * 2 if not far else 8, '#1d1e20', axis=(1, 0, 0), sides=3)
    for a, b in (((0, .34, -.55), (0, .92, -.42)), ((0, .80, -.45), (0, .36, 0)), ((0, .36, 0), (0, .86, .18)), ((0, .80, -.45), (0, .78, .16)), ((0, .36, 0), (0, .34, .55)), ((0, .78, .16), (0, .34, .55))): m.rod(a, b, .02, .02, 4, '#2f5f7a')
    m.rod((-.3, .95, -.40), (.3, .95, -.40), .018, .018, 4, '#8d9193'); m.box(0, .86, .2, .16, .06, .26, '#3a2a22')
    m.box(0, .62, .62, 1.5, .05, .42, WOOD)
    for q in (-1, 1): m.lathe(q * .52, .62, .62, [(.26, 0), (.36, .34)], s, '#c9a264')
    for i, (x, y, z, r) in enumerate(((-.62, 1.15, .62, .34), (-.22, 1.35, .6, .36), (.22, 1.32, .64, .36), (.62, 1.12, .6, .34), (0, 1.62, .62, .34), (-.42, 1.48, .75, .28), (.42, 1.5, .5, .28))): flowers(m, x, y, z, r, far, BLOOM[i % 7])
    return m


# ---------------------------------------------------------------------------------------------------------------- pavement life
def stool(m, x, z, col, h=.26): m.box(x, h - .05, z, .30, .05, .30, col); [m.box(x + a * .11, 0, z + b * .11, .05, h - .05, .05, tint(col, .85)) for a in (-1, 1) for b in (-1, 1)]
def low_table(m, x, z, col='#b9c4c8'): m.box(x, .44, z, .74, .04, .5, col, gloss=.4); [m.box(x + a * .3, 0, z + b * .18, .04, .44, .04, '#7f8a8e') for a in (-1, 1) for b in (-1, 1)]
def bowls(m, x, z, y=.48):
    for a, b in ((-.2, .06), (.16, -.08), (.02, .15)): m.lathe(x + a, y, z + b, [(.04, 0), (.085, .06)], 7, '#f2efe6')
@thing('trada', 100, .5, [6, '#ffc98a', .5])
def trada(far):      # tea on the pavement: a low table with the pot, glasses and jars, six plastic stools, one bulb
    m = M(20); low_table(m, 0, 0, WOOD)
    for i, (x, z) in enumerate(((-.75, .1), (.75, -.1), (-.45, -.65), (.35, -.7), (-1.15, -.5), (1.1, .5))): stool(m, x, z, ['#2f6fc0', '#c22a22', '#2f6fc0', '#e8b23a', '#c22a22', '#2f6fc0'][i])
    m.lathe(-.2, .48, 0, [(.11, 0), (.15, .1), (.10, .22), (.03, .27)], 8 if not far else 5, '#4f7a6a'); [m.lathe(.05 + .1 * i, .48, .1, [(.03, 0), (.035, .1)], 6, '#e6dcb8', .1) for i in range(3)]; [m.lathe(-.05 + .17 * i, .48, -.12, [(.055, 0), (.055, .17), (.03, .2)], 6, ['#c9743a', '#d9b04a', '#8a4a2a'][i]) for i in range(3)]
    m.rod((.42, 0, .34), (.42, 1.75, .34), .02, .015, 4, IRON); m.rod((.42, 1.75, .34), (.1, 1.72, .05), .012, .012, 3, IRON); m.ball(.1, 1.64, .05, .075, WARM, 6, 1)
    return m
@thing('quanpho', 150, .5, [10, '#ffc07a', .8])
def quanpho(far):      # a soup stall: the lit glass case, two great pots, a cloth roof, low tables with stools
    m = M(21); s = 10 if not far else 5; m.box(0, 0, .55, 2.6, .82, .7, '#a9b4b6', gloss=.5); m.box(-.7, .82, .55, 1.0, .06, .6, '#8f999b', gloss=.4); m.box(-.7, .88, .55, .96, .5, .5, '#ffe2b0', glow=.55); [m.box(-.7 + q * .5, .88, .55, .04, .54, .56, '#c9ced0') for q in (-1, 1)]
    for x in (.25, .85): m.lathe(x, .82, .55, [(.25, 0), (.25, .42), (.27, .44)], s, '#b9c0c2', 0, .6); m.lathe(x, 1.25, .55, [(.24, 0), (.02, .02)], s, '#8a5a36')
    for q in (-1, 1): m.rod((q * 1.5, 0, .95), (q * 1.5, 2.75, .95), .03, .03, 4, IRON); m.rod((q * 1.5, 0, -1.0), (q * 1.5, 2.45, -1.0), .03, .03, 4, IRON)
    for i in range(8): x0, x1 = -1.65 + i * .4125, -1.65 + (i + 1) * .4125; c = RED if i % 2 else '#f2e9d6'; m.quad((x1, 2.45, -1.2), (x0, 2.45, -1.2), (x0, 2.8, 1.0), (x1, 2.8, 1.0), c, .12, both=True); m.quad((x1, 2.2, -1.21), (x0, 2.2, -1.21), (x0, 2.45, -1.2), (x1, 2.45, -1.2), c, .12, both=True)
    m.box(0, 1.65, .92, 2.4, .42, .05, '#2a5a46', glow=.25); write(m, 'PHỞ · BÚN', 0, 1.72, .88, .26, '#ffe9b0', .9, 2.1); m.ball(0, 2.25, 0, .10, WARM, 6, 1)
    for x, z in ((-1.0, -.75), (.55, -.85)):
        low_table(m, x, z); bowls(m, x, z)
        for a, b in ((-.6, 0), (.6, .05), (0, -.5)): stool(m, x + a, z + b, ['#c22a22', '#2f6fc0', '#e8b23a'][int(a * 3 + b * 5) % 3])
    return m
@thing('hotoc', 110, .5, [6, '#ffe0b8', .5])
def hotoc(far):      # the pavement barber: a mirror on the wall, a chair, a parasol
    m = M(22); m.box(0, 1.05, .75, .8, 1.0, .05, WOOD); m.box(0, 1.1, .715, .68, .88, .02, '#a9c0c9', glow=.22, gloss=.9); m.box(0, .9, .6, .9, .05, .3, WOOD); [m.lathe(-.3 + i * .15, .95, .6, [(.03, 0), (.03, .13)], 5, ['#d9e4e6', '#c22a22', '#2f6fc0', '#e8b23a', '#f2efe6'][i]) for i in range(5)]
    m.box(0, .5, -.1, .55, .10, .5, '#7a2a24'); m.box(0, .6, -.36, .52, .6, .09, '#7a2a24'); m.lathe(0, 0, -.1, [(.28, 0), (.28, .04), (.05, .08), (.05, .5)], 8, '#9da2a4', 0, .5); [m.box(q * .32, .72, -.1, .07, .06, .45, '#9da2a4') for q in (-1, 1)]
    m.rod((-.95, 0, .2), (-.95, 2.5, .2), .03, .025, 5, IRON); m.lathe(-.35, 2.15, .1, [(1.5, 0), (.75, .34), (.03, .5)], 9 if not far else 6, '#2f5f8a'); m.lathe(-.35, 2.15, .1, [(.03, .49), (.75, .33), (1.5, -.01)], 9 if not far else 6, '#23496b'); m.rod((-.95, 2.5, .2), (-.35, 2.6, .1), .02, .02, 3, IRON); m.ball(.5, 2.05, .6, .07, WARM, 6, 1)
    return m
@thing('ganh', 90, .5)
def ganh(far):      # the shoulder pole set down: two flat baskets of fruit, a conical hat on top
    m = M(23); s = 11 if not far else 6
    for q, c in ((-1, '#e8862e'), (1, '#d9b83a')):
        m.lathe(q * .75, 0, 0, [(.22, 0), (.42, .20), (.43, .22), (.36, .20)], s, '#b98f56'); [m.ball(q * .75 + .24 * math.cos(i * 2.4) * (i % 5) / 4, .24 + .05 * (i % 3), .24 * math.sin(i * 2.4) * (i % 5) / 4, .075, c, 5) for i in range(14 if not far else 5)]
        for a in range(3): m.rod((q * .75 + .40 * math.cos(a * 2.1), .22, .40 * math.sin(a * 2.1)), (q * .75, .95, 0), .008, .008, 3, '#6b4a30')
    m.rod((-.95, .96, 0), (.95, .96, 0), .02, .02, 4, '#8a6238'); m.lathe(.2, .99, 0, [(.27, 0), (.02, .24)], s, '#e9dcb0')
    return m
@thing('cayhoa', 120, .6)
def cayhoa(far):      # a peach branch in blossom in a glazed pot, for the new year
    m = M(24); R = m.R; m.lathe(0, 0, 0, [(.24, 0), (.36, .3), (.30, .52), (.34, .58)], 9 if not far else 6, '#2f5f7a', 0, .5); m.rod((0, .5, 0), (.08, 1.1, 0), .06, .045, 5, '#4a342a')
    for i in range(9): a = i * 2.4; b = (.08 + .55 * math.cos(a), 1.5 + .07 * i, .55 * math.sin(a)); m.rod((.08, 1.0 + .03 * i, 0), b, .025, .01, 3, '#4a342a'); [m.ball(b[0] * (.45 + .15 * j) + R.uniform(-.13, .13), 1.0 + (b[1] - 1.0) * (.45 + .15 * j) + R.uniform(-.06, .16), b[2] * (.45 + .15 * j) + R.uniform(-.13, .13), .085 if not far else .16, ['#f08aa6', '#f7a9bf', '#e8708f'][(i + j) % 3], 5, .05) for j in range(5 if not far else 2)]
    return m
@thing('cayquat', 110, .6)
def cayquat(far):      # a kumquat bush in its pot
    m = M(25); R = m.R; m.lathe(0, 0, 0, [(.26, 0), (.38, .28), (.33, .46)], 9 if not far else 6, '#a8512e', 0, .3); m.lathe(0, .5, 0, [(.30, 0), (.52, .22), (.46, .62), (.24, 1.02), (.02, 1.22)], 11 if not far else 7, '#2f5f30')
    for i in range(38 if not far else 12): t = R.random(); a = i * 2.4; r = .05 + .5 * math.sin(math.pi * (.18 + .75 * t)); m.ball(r * math.cos(a), .58 + 1.05 * t, r * math.sin(a), .055 if not far else .085, '#ff9a2a', 5, .08)
    return m
def flowerstall(k):      # the night flower market: steps of buckets under a cloth, a row of bulbs
    def f(far):
        m = M(26 + k); c = ['#2f6a5a', '#8a3a3a', '#2f5080'][k]
        for i in range(3): m.box(0, 0, .5 - i * .55, 3.6, .75 - i * .27, .5, '#6b4a34')
        for i in range(3):
            for j in range(7 if not far else 4): n = 7 if not far else 4; x = -1.55 + j * 3.1 / (n - 1); m.lathe(x, .75 - i * .27, .5 - i * .55, [(.13, 0), (.17, .26)], 6 if not far else 4, ['#3a6a9a', '#c9c6be', '#8a8f92'][j % 3]); flowers(m, x, 1.2 - i * .27, .5 - i * .55, .22, far, BLOOM[(i * 3 + j + k) % 7], 6)
        for q in (-1, 1): m.rod((q * 1.9, 0, .8), (q * 1.9, 2.7, .8), .03, .03, 4, IRON); m.rod((q * 1.9, 0, -1.1), (q * 1.9, 2.35, -1.1), .03, .03, 4, IRON)
        m.quad((2.05, 2.32, -1.4), (-2.05, 2.32, -1.4), (-2.05, 2.75, .95), (2.05, 2.75, .95), c, .06, both=True); rope(m, (-1.9, 2.3, -1.0), (1.9, 2.3, -1.0), .18, 4, .008); [m.ball(-1.5 + i * .75, 2.14 - .1 * (1 - abs(i - 2) / 2), -1.0, .07, WARM, 5, 1) for i in range(5)]
        return m
    return f
for k in range(3): thing(f'hoa{k}', 170, .5, [10, '#ffd6a0', .85])(flowerstall(k))
@thing('caphe', 150, .5, [9, '#ffc88c', .7])
def caphe(far):      # a lakeside café's corner: three small tables looking out, a string of bulbs on bamboo, a parasol
    m = M(30); s = 9 if not far else 5
    for x, z in ((-1.7, 0), (0, -.35), (1.7, 0)):
        m.lathe(x, 0, z, [(.2, 0), (.03, .04), (.03, .52), (.32, .54), (.32, .57)], s, '#5a4030'); [m.lathe(x + a, .57, z + b, [(.03, 0), (.04, .11)], 5, '#4a2a18', .05) for a, b in ((-.12, 0), (.12, .08))]
        for a in (-.55, .55): m.box(x + a, .26, z + .1, .40, .05, .40, '#c9a264'); m.box(x + a * 1.33, .3, z + .1, .05, .42, .38, '#c9a264'); [m.box(x + a + c * .16, 0, z + .1 + d * .16, .04, .26, .04, '#a98448') for c in (-1, 1) for d in (-1, 1)]
    for q in (-1, 1): m.rod((q * 2.7, 0, .7), (q * 2.7, 2.9, .7), .035, .03, 5, '#b99a5a')
    p = rope(m, (-2.7, 2.85, .7), (2.7, 2.85, .7), .4, 9 if not far else 4, .01); [m.ball(*(q - [0, .1, 0]), .07, WARM, 5, 1) for q in p[1:-1]]
    return m
@thing('chau', 80, .6)
def chau(far):      # a pot of green by a door
    m = M(31); R = m.R; m.lathe(0, 0, 0, [(.18, 0), (.25, .34), (.22, .38)], 8 if not far else 5, '#a8583a')
    for i in range(12 if not far else 6): a = i * 2.4; u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]) * .07; h = .75 + .4 * R.random(); m.quad(u * .04 - v + [0, .35, 0], u * .04 + v + [0, .35, 0], u * .34 + v * .3 + [0, h, 0], u * .34 - v * .3 + [0, h, 0], tint('#4a8040', R.uniform(.8, 1.2)), both=True)
    return m


# ---------------------------------------------------------------------------------------------------------------- the lakes' edge
@thing('lancan', 210, 0)
def lancan(far):      # four metres of railing: stone posts with a ball, iron between, on a granite lip
    m = M(40); m.box(0, -.7, 0, 4.0, .82, .42, STONE); m.box(-2.0, .12, 0, .26, .95, .26, '#cfc7b6'); m.ball(-2.0, 1.2, 0, .15, '#cfc7b6', 8 if not far else 5)
    for y in (.32, .92): m.box(0, y, 0, 3.8, .05, .05, '#2f4a42')
    if not far: [m.box(-1.72 + i * .29, .34, 0, .028, .6, .028, '#2f4a42') for i in range(13)]
    else: [m.box(-1.6 + i * .8, .34, 0, .05, .6, .03, '#2f4a42') for i in range(5)]
    return m
@thing('thiennga', 320, 0, [7, '#ffe6c8', .5])
def thiennga(far):      # a swan pedal boat, lit along its side
    m = M(41); s = 12 if not far else 6; W = '#f4f1ea'; m.lathe(0, .42, .1, [(.02, -1.6), (.62, -1.25), (.98, -.4), (.98, .5), (.62, 1.3), (.02, 1.65)], s, W, .10, .4, axis=(0, 0, 1)); m.box(0, .75, .25, 1.35, .10, 1.5, '#2f6fa8')
    pts = [np.array([0, .55 + 1.75 * t, -1.25 - .5 * math.sin(t * 3.3) + .18 * t]) for t in np.linspace(0, 1, 7 if not far else 4)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])): m.rod(a, b, .27 - .13 * i / len(pts), .26 - .13 * (i + 1) / len(pts), s, W)
    h = pts[-1]; m.ball(h[0], h[1], h[2] - .08, .23, W, s, .12); m.lathe(h[0], h[1] - .02, h[2] - .26, [(.09, 0), (.015, .3)], 6, '#ff8a2a', .3, axis=(0, -.25, -1))
    for q in (-1, 1): m.rod((q * .62, .8, .9), (q * .62, 1.95, .9), .025, .025, 4, W); m.rod((q * .62, .8, -.4), (q * .62, 1.95, -.4), .025, .025, 4, W); [m.ball(q * (1.0 - .05 * abs(i)), .62, i * .34, .05, WARM, 4, 1) for i in range(-3, 4)]
    m.box(0, 1.95, .25, 1.55, .07, 1.7, '#c22a22'); return m
@thing('thuyen', 280, 0, [6, '#ff9a50', .6])
def thuyen(far):      # a sampan with a lantern at its bow
    m = M(42); n = 8 if not far else 4; Z = np.linspace(-2.6, 2.6, n + 1); w = lambda z: .55 * math.sqrt(max(.02, 1 - (z / 2.75) ** 2)); h = lambda z: .34 + .34 * (abs(z) / 2.6) ** 3
    for a, b in zip(Z, Z[1:]):
        for q in (-1, 1): m.quad((q * w(a), h(a), a), (q * w(b), h(b), b), (q * w(b) * .55, -.12, b), (q * w(a) * .55, -.12, a), '#5a3d28', both=True)
        m.quad((-w(a) * .8, .12, a), (-w(b) * .8, .12, b), (w(b) * .8, .12, b), (w(a) * .8, .12, a), '#7a5638', both=True)
    m.rod((0, .5, -2.2), (0, 1.5, -2.3), .02, .02, 4, IRON); silk(m, 0, 1.3, -2.45, .24, '#ff7a2e', 8 if not far else 5); m.box(0, .16, .8, .7, .06, .3, '#7a5638'); return m
@thing('rua', 300, 0)
def rua(far):      # the old turtle of Hoàn Kiếm, just come up
    m = M(43); s = 14 if not far else 8; m.lathe(0, -.12, 0, [(1.0, 0), (.98, .16), (.72, .42), (.36, .56), (.02, .6)], s, '#4a5638', 0, .7); m.ball(0, .24, -1.3, .24, '#5f6b48', 8, 0, .5); m.rod((0, .05, -.8), (0, .22, -1.2), .2, .17, 7, '#5f6b48')
    for a, b in ((-.95, -.6), (.95, -.6), (-.85, .65), (.85, .65)): m.ball(a, .0, b, .3, '#5f6b48', 6, sy=.35)
    if not far: [m.ring(0, .30 + .1 * i, 0, .84 - .26 * i, .02, 14, '#38422a', axis=(0, 1, 0), sides=3) for i in range(2)]
    return m
def mosaic(k):      # six metres of the dyke's wall in broken tiles: a river, hills, lotus, birds
    def f(far):
        m = M(50 + k); m.box(0, -1, .25, 6.0, 3.9, .5, '#9a9488'); m.box(0, 2.9, .25, 6.1, .16, .66, '#c9b08a'); nx, ny = (30, 14) if not far else (12, 6); W, H = 6.0 / nx, 2.7 / ny; R = m.R; PAL = [('#1f4f8a', '#2f7fb8', '#8ac4d8', '#f2e2b0', '#e8743a'), ('#2a6a4a', '#5a9a4a', '#c9d06a', '#f7ecd0', '#d94a3a'), ('#7a2a3a', '#c94a3a', '#f0a03a', '#f7dc8a', '#2f6a8a')][k % 3]
        for i in range(nx):
            for j in range(ny):
                u, v = (i + .5) / nx, (j + .5) / ny; a = v - .28 - .13 * math.sin(u * 6.283 + k) ; b = v - .60 - .10 * math.sin(u * 12.566 + k * 2)
                c = PAL[0] if a < -.12 else PAL[1] if a < 0 else PAL[2] if b < 0 else PAL[3]
                for q, (cx, cy, r) in enumerate(((.25 + .1 * k, .34, .10), (.72 - .08 * k, .42, .12), (.5, .84, .07))):
                    d = math.hypot((u - cx) * 2.2, v - cy); c = PAL[4] if d < r else '#f7ecd0' if d < r * 1.35 else c
                g = tint(c, R.uniform(.82, 1.12)); e = .012; face(m, -3 + i * W + e, -3 + (i + 1) * W - e, .12 + j * H + e, .12 + (j + 1) * H - e, -.006, g, .07, .5)
        return m
    return f
for k in range(3): thing(f'gomsu{k}', 260, 0)(mosaic(k))
@thing('denhat', 80, 0, [9, '#ffd8a4', .9])
def denhat(far): m = M(55); m.box(0, .02, 0, .5, .12, .2, IRON); m.box(0, .14, 0, .42, .03, .14, WARM, glow=1); return m      # a lamp in the ground before the wall


# ---------------------------------------------------------------------------------------------------------------- painted end walls, vines, the night market, the footbridge
def flat(m, pts, z, col, glow=.10):      # a shape on a wall, fan from its first corner; x is as the viewer sees it
    P = [(-x, y, z) for x, y in pts]; n = len(P); a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); o = [(0, j, j + 1) if a < 0 else (0, j + 1, j) for j in range(1, n - 1)]; m.add(P, [(0, 0, -1)] * n, rgb(col), [k for t in o for k in t], glow)
def disc(m, x, y, r, z, col, s=18, ry=None, a0=0, a1=2 * math.pi, glow=.10): flat(m, [(x, y)] * (a1 - a0 < 6.2) + [(x + r * math.cos(t), y + (ry or r) * math.sin(t)) for t in np.linspace(a0, a1, s + (a1 - a0 < 6.2), endpoint=a1 - a0 < 6.2)], z, col, glow)
def petal(m, x, y, L, w, a, z, col): u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); flat(m, [tuple(np.array([x, y]) + u * L * t + v * w * k) for t, k in ((0, 0), (.3, .8), (.6, 1), (.85, .5), (1, 0), (.85, -.5), (.6, -1), (.3, -.8))], z, col)
def mural(kind, W, H):      # a street painting on a house's end, its foot 1.1 m up; what it shows is invented
    def f(far):
        m = M(70 + kind); s = 18 if not far else 9; Y = 1.1; w = W / 2; B = [('#1f5f7a', '#2f7f94'), ('#e8b45a', '#d98a4a'), ('#24406a', '#3a5f8a'), ('#7fb0a0', '#5a9080')][kind]; face(m, -w - .14, w + .14, Y - .14, Y + H + .14, -.01, '#efe6d2', .10)
        n = 6 if not far else 2; [face(m, -w, w, Y + H * i / n, Y + H * (i + 1) / n, -.03, tuple(rgb(B[0]) * (1 - i / n) + rgb(B[1]) * (i / n)), .10) for i in range(n)]
        if kind == 0:      # lotus on a pond at night
            disc(m, w * .4, Y + H * .82, W * .13, -.05, '#f7ecc0', s, glow=.4)
            for x, y, r in ((-.55, .16, .30), (.35, .10, .36), (.0, .27, .24)): disc(m, x * w, Y + y * H, r * w * 1.2, -.05, '#2f7a4a', s, r * w * .45); disc(m, x * w, Y + y * H, r * w * .9, -.06, '#46965a', s, r * w * .3)
            for x, y, k in ((-.42, .52, 1), (.38, .42, .8), (.05, .68, .62)): flat(m, [(x * w - .05, Y + .12 * H), (x * w + .05, Y + .12 * H), (x * w + .04, Y + y * H), (x * w - .04, Y + y * H)], -.055, '#2f7a4a'); [petal(m, x * w, Y + y * H, W * .24 * k, W * .055 * k, math.pi / 2 + i * .46, -.07 - .004 * (3 - abs(i)), ['#fbd3dc', '#f2a0b8', '#e0718f', '#c9587a'][abs(i)]) for i in (-3, 3, -2, 2, -1, 1, 0)]
        elif kind == 1:      # the old street: roofs in rows, a bicycle seller's hat, the sun
            disc(m, -w * .35, Y + H * .74, W * .17, -.05, '#f2553a', s, glow=.25)
            for j, (y, c, d) in enumerate(((.50, '#a8573c', '#e8d3a0'), (.30, '#8a4030', '#d9b46a'), (.10, '#6b2f28', '#c98f52'))):
                k = 3 + j % 2
                for i in range(k): x0, x1 = -w + W * i / k, -w + W * (i + 1) / k; top = Y + (y + .06 * ((i + j) % 2)) * H; flat(m, [(x0, Y + (y - .10) * H), (x1, Y + (y - .10) * H), (x1, top), (x0, top)], -.06 - j * .012, d); flat(m, [(x0 - .02, top), (x1 + .02, top), (x1 - .12 * W / k, top + .10 * H), (x0 + .12 * W / k, top + .10 * H)], -.062 - j * .012, c); [flat(m, [(x0 + q * (x1 - x0) - .06 * W, top - .12 * H), (x0 + q * (x1 - x0) + .06 * W, top - .12 * H), (x0 + q * (x1 - x0) + .06 * W, top - .04 * H), (x0 + q * (x1 - x0) - .06 * W, top - .04 * H)], -.064 - j * .012, '#5a2f24' if (i + j) % 2 else '#ffd98a', .3) for q in ((.5,) if k > 3 else (.28, .72))]
        elif kind == 2:      # two carp in curling waves
            for j in range(4): [disc(m, -w + W * (i + .5 * (j % 2)) / 3, Y + H * (.04 + j * .085), W * .19 * (1 - q * .27), -.05 - .012 * (3 - j) - q * .003, ['#d9ece6', '#2f7f94', '#8ac4c8'][q], s, None, 0, math.pi) for i in range(4) if abs(-w + W * (i + .5 * (j % 2)) / 3) < w * .82 for q in range(3)]
            for x, y, a, c in ((-.18, .56, .9, '#f2743a'), (.24, .78, 2.5, '#f4efe0')):
                k = W * .30; petal(m, x * w, Y + y * H, k * 1.35, k * .30, a, -.12, c); [petal(m, x * w, Y + y * H, k * .5, k * .13, a + math.pi + q * .5, -.118, c) for q in (-1, 1)]; ex, ey = x * w + math.cos(a) * k * 1.08, Y + y * H + math.sin(a) * k * 1.08; disc(m, ex, ey, k * .06, -.125, '#1c1d20', 8); [disc(m, x * w + math.cos(a) * k * q, Y + y * H + math.sin(a) * k * q, k * .13, -.123, '#c9402e', 8) for q in (.42, .72)]
        else:      # herons over bamboo
            for x in (-.62, -.46, .5, .64): [flat(m, [(x * w - .06, Y + H * i / 6 + .02), (x * w + .06, Y + H * i / 6 + .02), (x * w + .06, Y + H * (i + 1) / 6 - .02), (x * w - .06, Y + H * (i + 1) / 6 - .02)], -.05, '#2f5f3a') for i in range(6)]; [petal(m, x * w, Y + H * (.35 + .13 * i), W * .15, W * .022, (2.7 if i % 2 else .5) - .5 * (i % 3), -.055, '#3f7a48') for i in range(5)]
            for x, y, k, q in ((-.05, .62, 1, 1), (.12, .36, .75, -1)): X, V, u = x * w, Y + y * H, W * .30 * k; flat(m, [(X - u * .5 * q, V), (X, V + u * .12), (X + u * .6 * q, V + u * .22), (X + u * .5 * q, V + u * .05), (X, V - u * .10)][::1], -.07, '#f7f3e8'); flat(m, [(X - u * .1 * q, V + u * .05), (X - u * .75 * q, V + u * .85), (X + u * .15 * q, V + u * .12)], -.072, '#f7f3e8'); flat(m, [(X + u * .1 * q, V + u * .08), (X + u * .35 * q, V + u * .95), (X + u * .32 * q, V + u * .15)], -.073, '#e0ddd0'); flat(m, [(X + u * .55 * q, V + u * .2), (X + u * .95 * q, V + u * .16), (X + u * .56 * q, V + u * .12)], -.074, '#e8743a')
        m.box(0, Y + H + .35, -.32, .7, .07, .16, IRON); m.box(0, Y + H + .32, -.32, .6, .04, .12, WARM, glow=1); return m
    return f
for k in range(4): thing(f'tranh{k}', 240, 0, [6, '#ffe0b0', .45])(mural(k, 5.0, 5.4)); thing(f'tranhh{k}', 240, 0, [5, '#ffe0b0', .4])(mural(k, 2.5, 5.0))
@thing('hoagiay', 200, 0)
def hoagiay(far):      # bougainvillea down a wall from the roof
    m = M(80); R = m.R; m.rod((.1, 0, -.12), (-.1, 6.6, -.15), .06, .04, 5, '#5a4636'); m.lathe(0, 0, -.35, [(.26, 0), (.34, .4), (.3, .44)], 8, '#a8583a')
    for i in range(130 if not far else 34): t = R.random() ** .7; y = 1.6 + 5.6 * t; x = R.normal() * (.25 + .55 * t); m.ball(max(-1.1, min(1.1, x)), y, -.16 - .22 * R.random(), (.15 if not far else .3) * R.uniform(.8, 1.25), ['#d9307a', '#e8559a', '#c22a6a', '#3f7038', '#4a8040'][int(R.integers(5))], 5, .06, sy=.8)
    return m
@thing('sapden', 190, .5, [11, '#ff9a5a', 1])
def sapden(far):      # the lantern maker's stall: a rack of them, all lit
    m = M(81); s = 9 if not far else 5; m.box(0, 0, .5, 3.4, .8, .8, WOOD)
    for q in (-1, 1): m.rod((q * 1.7, 0, .9), (q * 1.7, 3.2, .9), .04, .04, 4, '#6b4a30'); m.rod((q * 1.7, 0, -.4), (q * 1.7, 3.0, -.4), .04, .04, 4, '#6b4a30')
    for z, y in ((.9, 3.2), (-.4, 3.0)): m.rod((-1.7, y, z), (1.7, y, z), .03, .03, 4, '#6b4a30')
    for j, (y, z, k) in enumerate(((2.55, -.4, 6), (2.1, .85, 5), (1.5, .85, 6))): [silk(m, -1.4 + 2.8 * i / (k - 1), y - .12 * (i % 2), z, .24 if j else .28, SILK[(i * 2 + j * 3) % 9], s) for i in range(k)]
    return m
@thing('congcho', 420, 0, [16, '#ffb46a', 1])
def congcho(far):      # the night market's gate, right over the road
    m = M(82); W = 5.6
    for q in (-1, 1): m.box(q * W, 0, 0, .55, 6.6, .55, RED, glow=.12); m.box(q * W, 0, 0, .8, .7, .8, STONE); [silk(m, q * W, 5.6 - i * 1.15, -.55, .36, ['#ffb52e', '#ff5a2e', '#ffd257'][i], 9 if not far else 5) for i in range(3)]
    m.box(0, 5.9, 0, 2 * W + 1.2, 1.25, .4, '#7a1c1c', glow=.10); m.box(0, 7.15, 0, 2 * W + 1.8, .14, .8, GOLD, glow=.2); hiproof(m, 0, 7.25, 0, 2 * W + .8, .9, 1.0, TILE, .5, .5)
    write(m, 'CHỢ ĐÊM', 0, 6.18, -.22, .72, '#ffe08a', 1, 6); [m.ball(-W + .3 + i * (2 * W - .6) / 18, 5.82, -.24, .06, WARM, 5, 1) for i in range(19 if not far else 0)]; return m
@thing('cauvuot', 520, 0, [18, '#cfe4ff', .7])
def cauvuot(far):      # a steel footbridge over the avenue: stairs at both ends, flower boxes and a line of light along it
    m = M(83); L, H, C = 6.9, 5.9, '#3f6f8a'; m.box(0, H, 0, 2 * L + 1.9, .35, 2.4, '#8f9899'); m.box(0, H - .5, -1.1, 2 * L + 2, .5, .16, C, glow=.06); m.box(0, H - .5, 1.1, 2 * L + 2, .5, .16, C, glow=.06)
    for z in (-1.15, 1.15):
        m.box(0, H + 1.35, z, 2 * L + 2, .08, .08, C); m.box(0, H + .35, z, 2 * L + 1.6, .34, .3, '#6b4a34'); m.box(0, H - .56, z * 1.06, 2 * L + 1.8, .07, .08, '#ffe2b0', glow=1)
        for i in range(26 if not far else 9): n = 25 if not far else 8; x = -L + 2 * L * i / n; m.ball(x, H + .82, z, .26 if not far else .5, ['#d9307a', '#3f7038', '#e8559a', '#f2a03a'][i % 4], 5, .06, sy=.8); i % 3 or m.box(x, H + .35, z, .06, 1.0, .06, C)
    for q in (-1, 1):
        m.box(q * (L + .2), 0, 0, .5, H, .5, '#8f9899'); n = 12 if not far else 4
        for i in range(n): y = H * (1 - (i + 1) / n); m.box(q * (L + .4), y, 1.6 + 7.4 * (i + .5) / n, 1.1, H / n + .12, 7.4 / n + .05, '#8f9899')
        for e in (-.55, .55): m.quad((q * (L + .4) + e, H + 1.1, 1.3), (q * (L + .4) + e, H + .2, 1.3), (q * (L + .4) + e, .2, 9), (q * (L + .4) + e, 1.1, 9), C, .05, both=True)
    m.box(0, H - .32, -1.24, 7.4, .9, .08, '#1f4a7a', glow=.15); write(m, 'HỒ TÂY  →', 0, H - .12, -1.30, .5, '#f7f3e8', .9, 6.6); return m


# ---------------------------------------------------------------------------------------------------------------- the sights
def hiproof(m, x, y, z, w, d, h, col, over=.5, lift=.35, ridge=.45, glow=0):
    """a tiled roof with corners turned up"""
    W, D = w / 2 + over, d / 2 + over; r = max(0, w - d) / 2 + ridge * min(w, d) / 2 * .4; n = 4; top = [(x - r, y + h, z), (x + r, y + h, z)]
    def edge(a, b): return [np.array(a) + (np.array(b) - np.array(a)) * t + [0, lift * (abs(2 * t - 1) ** 3), 0] for t in np.linspace(0, 1, n + 1)]
    c = [(x - W, y, z - D), (x + W, y, z - D), (x + W, y, z + D), (x - W, y, z + D)]
    for i, (a, b, p, q) in enumerate(((c[0], c[1], top[0], top[1]), (c[1], c[2], top[1], top[1]), (c[2], c[3], top[1], top[0]), (c[3], c[0], top[0], top[0]))):
        E_ = edge(a, b); T_ = [np.array(p) + (np.array(q) - np.array(p)) * t for t in np.linspace(0, 1, n + 1)]
        for j in range(n): m.quad(E_[j + 1], E_[j], T_[j], T_[j + 1], tint(col, .95 + .1 * (j % 2)), glow, both=True)
    m.box(x, y + h - .06, z, 2 * r + .3, .16, .2, tint(col, .7))
def arch(m, x, y, z, w, h, col, glow, s=8):      # an arched opening on a face looking along −z
    r = w / 2; T = np.linspace(0, math.pi, s + 1); face(m, x - r, x + r, y, y + h - r, z, col, glow); m.add([(x, y + h - r, z)] + [(x + math.cos(t) * r, y + h - r + math.sin(t) * r, z) for t in T], [(0, 0, -1)] * (s + 2), rgb(col), [k for j in range(s) for k in (0, j + 2, j + 1)], glow)
def around(m, fn):      # the same on all four sides: fn(t) draws on t, facing −z
    for i in range(4):
        t = M(1); fn(t, i); a = i * math.pi / 2; ca, sa = math.cos(a), math.sin(a); R_ = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); k = len(m.V); m.V += list(np.array(t.V) @ R_.T); m.N += list(np.array(t.N) @ R_.T); m.C += t.C; m.K += t.K; m.I += [k + j for j in t.I]
def isle(m, r, h, s, col='#4f6a3a', edge='#8a8272', sx=1, sz=1):
    k = len(m.V); m.lathe(0, -1.6, 0, [(r * 1.05, 0), (r, 1.6 + h * .5), (r * .93, 1.6 + h * .62)], s, edge); m.lathe(0, -1.6, 0, [(r * .93, 1.6 + h * .62), (r * .5, 1.6 + h * .95), (.01, 1.6 + h)], s, col)
    for i in range(k, len(m.V)): m.V[i] = np.array(m.V[i]) * [sx, 1, sz]
@thing('thaprua', 1600, 0, [26, '#ffd08a', .9])
def thaprua(far):      # Turtle Tower: three floors of arches, each smaller, on its island; lit from below and within
    m = M(60); s = 22 if not far else 12; isle(m, 11, 1.0, s, sx=1.25); C = '#cdbb94'
    for (w, d, h, y, n) in ((9.4, 6.6, 3.9, .9, 3), (7.0, 4.8, 3.2, 5.1, 3), (4.8, 3.6, 2.8, 8.6, 1)):
        m.box(0, y, 0, w, h, d, C, glow=.16); m.box(0, y + h, 0, w + .5, .3, d + .5, tint(C, .8), glow=.12)
        def side(t, i, w=w, d=d, h=h, y=y, n=n):
            a, b = (w, d) if i % 2 == 0 else (d, w); k = n if i % 2 == 0 else max(1, n - 1)
            for q in range(k): arch(t, (q - (k - 1) / 2) * a / k, y + .35, -b / 2 - .02, a / k * .56, h * .74, '#ffb45a', .8, 8 if not far else 5)
        around(m, side)
    hiproof(m, 0, 11.7, 0, 4.9, 3.7, 1.7, '#7a4a3a', .5, .55); m.ball(0, 13.6, 0, .22, GOLD, 6, .4)
    for a, b in ((-10, 2), (9.5, -3), (-7.5, -5), (7.5, 5)): m.rod((a, .6, b), (a * 1.02, 2.6, b), .16, .1, 5, '#4a3a2c'); m.ball(a * 1.02, 3.8, b, 1.9, '#36562e', 8 if not far else 5, sy=.8)
    return m
def huc(L):      # the red bridge: L metres along z, its curve, piles, rails; lanterns on its posts
    def f(far):
        m = M(61); n = 16 if not far else 8; W = 1.7; y = lambda z: 1.3 + 1.5 * (1 - (2 * z / L) ** 2); Z = np.linspace(-L / 2, L / 2, n + 1); R_ = '#d8301f'
        for i, (a, b) in enumerate(zip(Z, Z[1:])):
            m.quad((W, y(a), a), (W, y(b), b), (-W, y(b), b), (-W, y(a), a), '#8a3a26', .05, both=True)
            for q in (-1, 1):
                m.quad((q * W, y(a) - .35, a), (q * W, y(b) - .35, b), (q * W, y(b) + .06, b), (q * W, y(a) + .06, a), R_, .22, both=True)
                for h, r in ((1.05, .07), (.6, .045)): m.rod((q * W, y(a) + h, a), (q * W, y(b) + h, b), r, r, 4, R_)
                m.box(q * W, y(a) - 3.2, a, .16, 4.45, .16, R_, glow=.12); m.ball(q * W, y(a) + 1.35, a, .13, '#ffc060', 5, .9)
                if not far: m.box(q * W, y((a + b) / 2) + .05, (a + b) / 2, .06, .6, .06, R_, glow=.15)
            m.box(0, y(a) - .5, a, W * 2 + .3, .16, .2, '#a8281c')
        return m
    return f
thing('thehuc', 900, 0, [16, '#ff8a5a', .8])(huc(34))
@thing('ngocson', 1000, 0, [18, '#ffc27a', .8])
def ngocson(far):      # the temple's island at the bridge's end: trees, a gate, two halls under turned-up roofs
    m = M(62); isle(m, 19, 1.3, 20 if not far else 12, sx=1.1)
    for x, z, w, d, h in ((0, 2, 11, 7, 3.4), (2, 11, 8, 6, 3.2)): m.box(x, 1.1, z, w, h, d, '#c9a870', glow=.08); [face(m, x - w / 2 + .5 + i * (w - 1) / 5 + .12, x - w / 2 + .5 + (i + 1) * (w - 1) / 5 - .12, 1.5, 1.0 + h, z - d / 2 - .02, '#ffb45a' if i % 2 == 0 else '#7a2a20', .75 if i % 2 == 0 else .1) for i in range(5)]; hiproof(m, x, 1.1 + h, z, w, d, 2.5, TILE, .9, .8)
    m.box(-1.4, 1.0, -9, .7, 4.2, .7, '#d9c9a4', glow=.1); m.box(1.4, 1.0, -9, .7, 4.2, .7, '#d9c9a4', glow=.1); hiproof(m, 0, 4.4, -9, 3.6, 1.2, 1.1, TILE, .5, .5)
    for i, (a, b, r) in enumerate(((-13, 3, 4.6), (13, -2, 4.2), (-9, -9, 3.6), (10, 11, 4.4), (-10, 13, 4.2), (9, -10, 3.4))): m.rod((a, .6, b), (a, 4.6, b), .32, .2, 6, '#4a3a2c'); m.ball(a, 6.6, b, r, ['#3a5f30', '#32562c', '#44683a'][i % 3], 10 if not far else 6, sy=.78)
    return m
@thing('tranquoc', 2600, 0, [40, '#ff9a6a', 1])
def tranquoc(far):      # Trấn Quốc: the red tower of eleven tiers on its island, halls and palms at its foot, a causeway
    m = M(63); isle(m, 30, 1.6, 26 if not far else 14, sx=1.2); s = 6; y = 1.5; A = [i / s * 6.283 for i in range(s)]
    m.lathe(0, y, 0, [(5.4, 0), (5.4, 1.1), (5.0, 1.15), (5.0, 1.5)], s, '#b9ab90', .06); y += 1.5
    for t in range(11):
        r = 3.9 * (1 - .062 * t); h = 2.75 * (1 - .035 * t); m.lathe(0, y, 0, [(r, 0), (r, h * .74)], s, '#c0432c', .30); m.lathe(0, y + h * .74, 0, [(r, 0), (r + .75, .10), (r + .78, .24), (r * .97, h * .26)], s, '#8a2c1e', .14)
        for i in range(s):      # each face its lit arch, a pale figure in it
            a = (i + .5) / s * 6.283; u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]); o = u * (r * math.cos(math.pi / s) + .04); w, hh = r * .30, h * .56; base = np.array([0, y + h * .10, 0]); pts = [o + base - v * w, o + base + v * w] + [o + base + [0, hh - w, 0] + v * w * math.cos(q) + np.array([0, w * math.sin(q), 0]) for q in np.linspace(0, math.pi, 5 if not far else 3)]
            k = len(pts); m.add(pts, [u] * k, rgb('#ffcf7a'), [q for j in range(1, k - 1) for q in (0, j + 1, j)], .95); m.add(pts, [u] * k, rgb('#ffcf7a'), [q for j in range(1, k - 1) for q in (0, j, j + 1)], .95)
            if not far: m.ball(*(o * 1.01 + base + [0, hh * .33, 0]), r * .10, '#fff6e0', 5, .5, sy=1.7)
        y += h
    m.lathe(0, y, 0, [(1.5, 0), (.9, .7), (.5, .9), (.42, 1.7), (.18, 2.0), (.12, 3.6), (.02, 4.4)], 8, GOLD, .45, .5)
    for x, z, w, d, h, a in ((-14, -4, 14, 8, 4, 0), (13, 6, 12, 8, 3.8, 0), (-10, 13, 10, 7, 3.6, 0)):
        m.box(x, 1.2, z, w, h, d, '#d0a860', glow=.08); n = 5; [face(m, x - w / 2 + .4 + i * (w - .8) / n + .15, x - w / 2 + .4 + (i + 1) * (w - .8) / n - .15, 1.7, .9 + h, z - d / 2 - .03, '#ffb45a' if i % 2 == 0 else '#6a2a1e', .75 if i % 2 == 0 else .1) for i in range(n)]; hiproof(m, x, 1.2 + h, z, w, d, 2.8, TILE, 1.0, .9)
        if not far: [m.quad((x + w / 2 * q, 1.7, z - 1.2), (x + w / 2 * q, 1.7, z + 1.2), (x + w / 2 * q, 4.2, z + 1.2), (x + w / 2 * q, 4.2, z - 1.2), '#ffb45a', .7, both=True) for q in (-1.004, 1.004)]
    m.box(-7, 1.2, -20, 1, 5.2, 1, '#e0cfa6', glow=.12); m.box(-3, 1.2, -20, 1, 5.2, 1, '#e0cfa6', glow=.12); hiproof(m, -5, 5.4, -20, 5, 1.6, 1.5, TILE, .6, .6)
    for i, (a, b, r) in enumerate(((-26, 2, 4.4), (24, -8, 4.6), (22, 16, 5), (-20, 18, 4.8), (4, 22, 5), (-24, -12, 3.8), (14, -17, 3.6))): m.rod((a, .8, b), (a, 5.2, b), .34, .2, 6, '#4a3a2c'); m.ball(a, 7.2, b, r, ['#3a5f30', '#32562c', '#44683a'][i % 3], 10 if not far else 6, sy=.78)
    for a, b, h in ((6, -14, 9), (-19, -16, 8), (-27, 9, 9.5)): palm(m, a, 1, b, h, far)
    return m
def palm(m, x, y, z, h, far):
    m.rod((x, y, z), (x + .3, y + h, z), .17, .11, 6, '#8a7a62')
    for i in range(9 if not far else 6):
        a = i * 2.4; u = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-u[2], 0, u[0]]) * .3; o = np.array([x + .3, y + h, z]); q = [(0, 0), (1.1, .5), (2.2, .2), (2.9, -.7)]
        for (r0, d0), (r1, d1) in zip(q, q[1:]): w0, w1 = 1 - r0 / 3.4, 1 - r1 / 3.4; m.quad(o + u * r0 + v * w0 + [0, d0, 0], o + u * r0 - v * w0 + [0, d0, 0], o + u * r1 - v * w1 + [0, d1, 0], o + u * r1 + v * w1 + [0, d1, 0], ['#4a7a3a', '#41703a'][i % 2], both=True)
thing('cau', 190, .4)(lambda far: (lambda m: (palm(m, 0, 0, 0, 7.2, far), m)[1])(M(64)))      # an areca palm
@thing('cotco', 1200, 0, [26, '#ffd296', .9])
def cotco(far):      # the flag tower: three stepped terraces, the eight-sided shaft, the great flag
    m = M(65); B = '#a8705a'
    for w, y, h in ((30, 0, 3.4), (21, 3.4, 4.2), (13.5, 7.6, 5.2)):
        m.box(0, y, 0, w, h, w, B, glow=.10); m.box(0, y + h - .3, 0, w + .4, .5, w + .4, tint(B, 1.15), glow=.10); around(m, lambda t, i, w=w, y=y, h=h: arch(t, 0, y + .1, -w / 2 - .03, 2.6, h * .72, '#ffb860', .7))
        if not far: around(m, lambda t, i, w=w, y=y, h=h: [tbox(t, -w / 2 + .6 + j * 1.5, y + h + .2, -w / 2 + .15, .8, .6, .3, tint(B, 1.1), .08) for j in range(int(w / 1.5))])
    m.lathe(0, 12.8, 0, [(3.0, 0), (2.5, 15.5), (2.9, 15.6), (2.9, 16.3)], 8, B, .16); m.lathe(0, 29.1, 0, [(2.3, 0), (2.3, 2.6), (2.9, 2.7), (.1, 4.2)], 8, tint(B, 1.1), .16)
    for i in range(8): a = (i + .5) * math.pi / 4; [m.ball(2.62 * math.cos(a) * (1 - .01 * j), 15 + j * 3.4, 2.62 * math.sin(a) * (1 - .01 * j), .26, '#ffcf7a', 5, 1) for j in range(4)]
    m.rod((0, 33, 0), (0, 41.5, 0), .13, .08, 6, '#c9ced0'); n = 8 if not far else 4; Y0, Y1 = 36.2, 41
    pt = lambda i, y: np.array([.1 + 7.2 * i / n, y - .35 * (i / n) ** 2, .5 * math.sin(i / n * 7) * i / n]); [m.quad(pt(i, Y0), pt(i + 1, Y0), pt(i + 1, Y1), pt(i, Y1), '#da251d', .42, both=True) for i in range(n)]
    S = [(3.7 + 1.25 * (1 if j % 2 == 0 else .4) * math.sin(j * math.pi / 5), 38.45 + 1.25 * (1 if j % 2 == 0 else .4) * math.cos(j * math.pi / 5)) for j in range(10)]
    for q in (-1, 1): m.add([(3.7, 38.45, .42 * q + .15)] + [(a, b, .42 * q + .15) for a, b in S], [(0, 0, q)] * 11, rgb('#ffdf2e'), [k for j in range(10) for k in ((0, 1 + j, 1 + (j + 1) % 10) if q < 0 else (0, 1 + (j + 1) % 10, 1 + j))], .55)
    return m
@thing('bacmon', 700, 0, [22, '#ffca8a', .9])
def bacmon(far):      # the citadel's north gate: brick over a stone foot, one deep arch, the watch house on top
    m = M(66); m.box(0, 0, 0, 30, 1.6, 9, STONE, glow=.06); m.box(0, 1.6, 0, 29.4, 7.0, 8.4, '#a8604a', glow=.10); m.box(0, 8.6, 0, 30.2, .5, 9.2, STONE, glow=.08); [m.box(-14.2 + i * 1.9, 9.1, -4.2, 1.1, .8, .5, '#a8604a', glow=.08) for i in range(16)]
    arch(m, 0, 0, -4.55, 6.0, 7.0, '#d9ccb0', .12, 12 if not far else 6); arch(m, 0, 0, -4.6, 4.7, 6.2, '#ffb35a', .6, 12 if not far else 6); m.box(0, 7.35, -4.6, 3.2, .8, .1, '#8a7a5a'); write(m, 'BẮC MÔN', 0, 7.55, -4.7, .42, '#ffe2a0', .8, 2.9)
    for w, d, y, h in ((13, 6, 9.1, 3.4), (8.5, 4.4, 14.0, 2.6)): m.box(0, y, 0, w, h, d, '#8a4a34', glow=.10); [face(m, -w / 2 + .3 + i * (w - .6) / 7 + .12, -w / 2 + .3 + (i + 1) * (w - .6) / 7 - .12, y + .3, y + h - .4, -d / 2 - .03, '#ffc070', .8 if i % 2 == 0 else .3) for i in range(7)]; hiproof(m, 0, y + h, 0, w, d, 1.9, TILE, 1.1, .8)
    return m
@thing('dongxuan', 500, 0, [22, '#ffcf94', 1])
def dongxuan(far):      # the market hall's front: five stepped gables with round arches
    m = M(67); C = '#e2d3a6'
    for i in range(5):
        x = (i - 2) * 9.2; mid = i == 2; h = 11.5 if mid else 9.6; m.box(x, 0, 2, 8.8, h - 2, 4, C, glow=.12); [m.box(x, h - 2 + j * .75, 2, 8.8 - (j + 1) * 1.7, .78, 4, C, glow=.12) for j in range(4)]; [m.box(x + q * 4.55, 0, 0, .8, h - .6, .9, tint(C, .86), glow=.10) for q in (-1, 1)]
        arch(m, x, 0, -.03, 6.2, 5.6, '#ffbf6e', .75, 10 if not far else 5); arch(m, x, 6.4, -.03, 3.0, 2.6, '#ffd596', .65, 8 if not far else 4)
        if not far: [m.box(x + q * 1.55, 0, -.06, .12, 5.0, .08, '#6a4a30') for q in (-1, 0, 1)]; m.box(x, 3.9, -.07, 6.0, .14, .08, '#6a4a30')
    m.box(0, 0, 22, 46, 7.4, 36, tint(C, .9), glow=.04); [m.quad((-23.5, 7.4, z0), (-23.5, 9.6, z0 + 6), (23.5, 9.6, z0 + 6), (23.5, 7.4, z0), '#7a4a3a', both=True) or m.quad((-23.5, 7.4, z0 + 12), (-23.5, 9.6, z0 + 6), (23.5, 9.6, z0 + 6), (23.5, 7.4, z0 + 12), '#6f4234', both=True) for z0 in (4, 16, 28)]      # (the halls behind it)
    m.box(0, 5.75, -.25, 12, .85, .2, '#7a2a20', glow=.1); write(m, 'CHỢ ĐỒNG XUÂN', 0, 5.92, -.37, .52, '#ffe2a0', .95, 11); return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: T['assets'][n] for n in ('sedan', 'taxi', 'bikes', 'shitsugaiki', 'suiso')}; A['parkbench'] = json.load(open(P('models/nyc/park-street.json')))['assets']['parkbench']
    for n, f in EXTRA.items(): A[n] = two(f)
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Hanoi: tools/hanoi/kit.py', 'sheet': T['sheet'], 'assets': A, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; b = json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode(); os.makedirs(P('models/hanoi'), exist_ok=True); open(P('models/hanoi/street.json'), 'wb').write(b)
    pack(P('models/hanoi/street.json')); b = open(P('models/hanoi/street.json'), 'rb').read()
    print(len(A), 'things,', len(b) // 1024, 'KB,', len(gzip.compress(b, 6, mtime=0)) // 1024, 'KB zipped')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
