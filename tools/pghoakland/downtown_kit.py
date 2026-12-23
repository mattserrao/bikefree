#!/usr/bin/env python3
"""[pittsburgh showcase, 22 Dec 2026] Downtown's own things, a third street kit beside Pittsburgh's (tools/pittsburgh_kit.py: the same format, two levels each).
  sis_*  the Three Sisters: lamp standards, riveted girders, lattice railings, the towers' lights, bulbs along the chains · smi_* Smithfield Street's trusses in lights, its lamps
  ch_*   the courthouse on Grant Street: granite, round arches, a great tower; put together from bays (downtown.py COURT) · dt_* a church spire, plazas, planters, spheres and trees of light
  mk_*   the market: a Christmas pyramid that turns in its own candlelight, a round hut for hot drinks, standing tables, a gate
A thing on a wall or a bridge looks out along −z. python3 tools/pghoakland/downtown_kit.py      → models/pittsburgh/downtown.json"""
import base64, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from pittsburgh_kit import M, P, rgb, SNOW, IRON, GREEN, RED, GOLD
from pghoakland.oakland_kit import R, bx, slope, opening, pane, oct_
AZTEC, AZT2, AZT3 = '#e2a91f', '#b98412', '#f3c23c'      # the Sisters' gold, its shade, its lit edge
GRAN, GRAN2, GRAN3, SLATE = '#a79a8c', '#7f7367', '#c4b7a6', '#5b4038'      # pink-grey granite, its deep joints, dressed stone, red tile in the dusk
WARM, AMBER = '#ffd596', '#ffb45c'
STRINGS, GLOW, REACH, FOOT, ASSETS = {}, {}, {}, {}, {}
def keep(name, f, reach=300, foot=0, glow=None, strings=None):
    ASSETS[name] = [f(0).pack(), f(1).pack()]; REACH[name] = reach; FOOT[name] = foot
    if glow: GLOW[name] = glow
    if strings: STRINGS[name] = strings
r2 = lambda p: [round(float(q), 2) for q in p]
CIRC = lambda r, y, n=24, x=0, z=0: [r2((x + np.cos(a) * r, y, z + np.sin(a) * r)) for a in np.linspace(0, 6.283, n + 1)]
def flood(m, y0, y1, warm='#ffc98a', k=.5, top=.0, only=None):      # lamps at the foot of a wall: it glows from below, less and less towards y1
    w = rgb(warm)
    for i, v in enumerate(m.V):
        if m.K[i][0] > 40 or m.N[i][1] > .6: continue
        g = max(top, k * max(0, 1 - max(0, v[1] - y0) / (y1 - y0)) ** 1.5); m.K[i] = (max(m.K[i][0], round(255 * g)), 0, m.K[i][2], 0); m.C[i] = m.C[i] * (1 - .35 * g) + w * (m.C[i].mean() / 220) * .35 * g
    return m


# ---------------------------------------------------------------------------------------------------------------- the bridges
def lantern(m, x, y, z, s, r=.36, h=.95):      # eight-sided, its glass alight, a cap with snow
    oct_(m, x, z, r * .7, y - .08, y, IRON, 8); oct_(m, x, z, r * .82, y, y + h, '#ffe9bf', 8, r1=r, glow=1); m.lathe(x, y + h, z, [(r * 1.28, 0), (r * 1.22, .08), (r * .5, .34), (.05, .42), (.05, .6)], s, IRON); m.lathe(x, y + h + .09, z, [(r * 1.2, 0), (r * .52, .27)], s, SNOW)
def sis_lamp(far):      # a standard on the railing, its arm over the pavement: it holds the lantern the baked bridge left hanging in the air. Origin under the lantern, the post .9 m behind
    m = M(1); s = 9 if not far else 5; g = AZTEC; m.lathe(0, .1, .9, [(.26, 0), (.26, .3), (.17, .42), (.13, 1.0), (.17, 1.06), (.09, 1.2), (.07, 5.1), (.12, 5.15), (.06, 5.3), (.05, 6.5), (.01, 6.7)], s, g)
    A = [(0, 6.55 - .5 * abs(t) ** 3 * 0 + .42 * np.sin(np.pi * (.5 + t / 2)) - .28, .9 - .9 * t) for t in np.linspace(0, 1, 6 if not far else 3)]
    for a, b in zip(A, A[1:]): m.rod(a, b, .05, .045, 5 if not far else 3, g)
    m.rod((0, 5.5, .9), (0, 6.2, .3), .03, .03, 4, g); lantern(m, 0, 5.06, 0, s)
    m.ring(0, 3.6, .72, .42, .1, 16 if not far else 8, GREEN, lump=.3, sides=5 if not far else 3); m.bow(0, 3.26, .58, 1.35); return m
def sis_panel(far, L=6.6):      # the girder's face to the road: plates between angles, rows of rivets, snow on the flange
    m = M(2); R(m, -L / 2, L / 2, .02, 1.14, 0, AZT2, col1=AZTEC); bx(m, -L / 2, L / 2, .02, .2, -.07, 0, AZTEC); bx(m, -L / 2, L / 2, .98, 1.14, -.07, 0, AZT3); bx(m, -L / 2, L / 2, 1.29, 1.36, -.18, .68, SNOW)
    for k in range(3):
        x = -L / 2 + 1.1 + k * 2.2; bx(m, x - .13, x + .13, .2, .98, -.11, 0, AZT3, top=False)
        if not far: [stud(m, x + q, y, -.11) for q in (-.075, .075) for y in np.arange(.28, .95, .13)]
    if not far: [stud(m, x, y, -.07) for x in np.arange(-L / 2 + .11, L / 2, .22) for y in (.11, 1.06)]
    R(m, -L / 2, L / 2, .9, .955, -.03, '#ffd68a', .9); return m      # (a thin line of light under the flange, down on the snow and the road)
def stud(m, x, y, z, r=.034): p = [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)]; c = (x, y, z - r * .9); [m.add([p[i], c, p[(i + 1) % 4]], [(0, 0, -1)] * 3, rgb(AZT3), [0, 1, 2, 0, 2, 1]) for i in range(4)]
def sis_rail(far, L=6.6):      # the pavement's outer railing: lattice between posts, snow on the rail and trodden along the walk
    m = M(3); g = AZTEC; n = 6 if not far else 3
    for i in range(n):
        a, b = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n
        for p, q in (((a, .36, 0), (b, 1.08, 0)), ((a, 1.08, 0), (b, .36, 0))): m.rod(p, q, .026, .026, 3, g)
        if not far: m.ball((a + b) / 2, .72, 0, .07, AZT3, 5)
    m.box(0, 1.2, 0, L, .06, .2, SNOW); m.quad((-L / 2, .2, -.3), (L / 2, .2, -.3), (L / 2, .2, -.95), (-L / 2, .2, -.95), SNOW, both=True); m.quad((-L / 2, .205, -2.5), (L / 2, .205, -2.5), (L / 2, .205, -3.05), (-L / 2, .205, -3.05), SNOW, both=True); return m
def sis_tower(far):      # what dresses a tower: corner angles with rivets, collars, a wreath each way, light thrown up its faces
    m = M(4); W = lambda y: (2.3 - .8 * (y + 2.6) / 21.7) / 2 + .03; D = lambda y: (1.0 - .2 * (y + 2.6) / 21.7) / 2 + .03      # (half its length along the bridge: x; half across: z)
    Y = [2.9, 6.9, 10.3, 13.7, 17.1]
    for q in (-1, 1):
        for y0, y1 in zip([1.4] + [y + .35 for y in Y], Y + [18.6]):      # a sunk panel each stage, lit from below
            c0, c1 = rgb('#ffcf52'), rgb(AZT2); a = W((y0 + y1) / 2) - .26
            z = q * (D(y0) + .02); p = [(-a, y0, z), (a, y0, z), (a, y1, q * (D(y1) + .02)), (-a, y1, q * (D(y1) + .02))]; p = p if q < 0 else [p[1], p[0], p[3], p[2]]; m.add([p[1], p[0], p[3], p[2]], [(0, 0, q)] * 4, np.array([c0, c0, c1, c1]), [0, 1, 2, 0, 2, 3], .55)
        for s in (-1, 1):
            for z in (-1, 1): pass
            m.quad(*[(s * W(y) + o, y, q * D(y) + q * .03) for y, o in ((1.3, 0), (1.3, -s * .2), (19, -s * .17), (19, 0))], AZT3, both=True)
        if not far: [stud(m, s * (W(y) - .09), y, -D(y) - .03, .04) for s in (-1, 1) for y in np.arange(1.6, 18.8, .34)] if q < 0 else None
        x = q * (W(7.9) + .16); m.ring(x, 8.5, 0, .95, .2, 20 if not far else 10, GREEN, axis=(1, 0, 0), lump=.35, sides=5 if not far else 3)
        for i, a in enumerate(np.linspace(0, 6.28, 10)[:-1] if not far else ()): m.ball(x + q * .16, 8.5 + np.sin(a) * .95, np.cos(a) * .95, .1, [RED, GOLD][i % 2], 5, .2, .8)
        for s in (-1, 1): m.quad((x + q * .22, 7.62, 0), (x + q * .22, 7.95, s * .6), (x + q * .24, 7.4, s * .62), (x + q * .22, 7.5, 0), RED, both=True); m.quad((x + q * .22, 7.62, s * .02), (x + q * .22, 7.55, s * .18), (x + q * .22, 6.6, s * .5), (x + q * .22, 6.65, s * .22), '#96151f', both=True)
    for y in Y: m.box(0, y, 0, 2 * W(y) + .34, .3, 2 * D(y) + .34, AZT3, snow=.05)
    return m
def tower_strings():
    W = lambda y: (2.3 - .8 * (y + 2.6) / 21.7) / 2 + .14; D = lambda y: (1.0 - .2 * (y + 2.6) / 21.7) / 2 + .14; out = [{'pts': [r2((s * W(y), y, q * D(y))) for y in (1.6, 19.2)], 'every': .34, 'size': .11} for s in (-1, 1) for q in (-1, 1)]
    return out + [{'pts': [r2((a * (W(y) + .12), y, b * (D(y) + .12))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 'every': .3, 'size': .11} for y in (3.25, 7.2, 10.6, 14, 17.4, 20.2)]
def dot(far): m = M(5); m.box(0, -.1, 0, .05, .05, .05, AZTEC); return m
def chain(side, main, H=19.9):      # bulbs along the eyebar chain: down from one tower to the deck and up to the next (graph-bridges.js chainY), the origin mid-river
    f = lambda t: 1.6 + (19.5 - 1.6) * t - 6.4 * t * (1 - t); a = [r2((-main / 2 - side * (1 - t), f(t) + .4, 0)) for t in np.linspace(.03, 1, 13)]; b = [r2((x, 1.95 + 17.95 * (2 * x / main) ** 2, 0)) for x in np.linspace(-main / 2, main / 2, 25)]
    return [{'pts': a, 'every': .8, 'size': .15}, {'pts': b, 'every': .8, 'size': .15}, {'pts': [[-x, y, z] for x, y, z in a], 'every': .8, 'size': .15}]
def abut(far, L=4.0):      # a stone parapet where the bridge comes ashore, snow along its cope
    m = M(6); bx(m, -L / 2, L / 2, -1.2, .95, -.22, .22, GRAN); bx(m, -L / 2, L / 2, .82, 1.04, -.3, .3, GRAN3, snow=.09); m.quad((L / 2, -1.2, .22), (-L / 2, -1.2, .22), (-L / 2, .95, .22), (L / 2, .95, .22), GRAN)
    if not far: [bx(m, x - .72, x + .72, .16, .66, -.225, -.2, GRAN2, top=False, sides=False) for x in (-1, 1)]
    return m
def pylon(far):      # the end post: a stone pier, a lantern on it
    m = M(7); s = 9 if not far else 5; m.box(0, -1.2, 0, 1.25, 3.6, 1.25, GRAN); m.box(0, .3, 0, 1.45, .25, 1.45, GRAN3, snow=.04); m.box(0, 2.4, 0, 1.6, .3, 1.6, GRAN3, snow=.1); m.box(0, 2.7, 0, .8, .35, .8, GRAN); lantern(m, 0, 3.15, 0, s, .46, 1.1); m.ring(0, 1.55, -.68, .42, .11, 14 if not far else 8, GREEN, lump=.3); m.bow(0, 1.25, -.84, 1.3); return m
def smi_lamp(far):      # Smithfield Street: a tall blue standard at the railing, two lanterns across the road and the walk
    m = M(8); s = 9 if not far else 5; b = '#2c56b0'; m.lathe(0, -.3, 0, [(.28, 0), (.28, .5), (.17, .7), (.13, 1.3), (.09, 1.5), (.07, 5.6), (.13, 5.7), (.05, 5.9), (.01, 6.4)], s, b)
    for q in (-1, 1): m.rod((0, 5.3, 0), (0, 5.65, q * .85), .045, .04, 4, b); m.rod((0, 4.7, 0), (0, 5.5, q * .7), .03, .03, 4, GOLD); lantern(m, 0, 4.7, q * .85, s, .28, .75)
    m.ring(0, 3.2, -.16, .42, .1, 16 if not far else 8, GREEN, lump=.3); m.bow(0, 2.86, -.3, 1.3); return m
def lens(span, T, v=0): return [{'pts': [r2((x, 1.75 + T * np.sin(np.pi * (x / span + .5)), 0)) for x in np.linspace(-span / 2, span / 2, 19)], 'every': .6, 'size': .15}]


# ---------------------------------------------------------------------------------------------------------------- the courthouse (after the Romanesque of the 1880s: rock-faced granite, round arches, slit windows, towers)
CB_, CH = 5.0, 21.0      # a bay, the height of its cornice
def coursed(m, x0, x1, y0, y1, z, h, far, col=GRAN):      # rock-faced courses: each stone a shade of its own
    if far: R(m, x0, x1, y0, y1, z, col); return
    n = max(1, round((y1 - y0) / h)); w = (x1 - x0)
    for j in range(n):
        k = max(1, round(w / (h * 1.9))); o = (j % 2) * .5 / k; X = [x0] + [x0 + w * min(1, (i + 1 - o * k * .9) / k) for i in range(k - 1)] + [x1]
        for a, b in zip(X, X[1:]): R(m, a, b, y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n, z, np.clip(rgb(col) * m.R.uniform(.84, 1.1), 0, 255))
def ch_bay(door=False):
    def f(far):
        m = M(11 + door); w = CB_; n = 8 if not far else 4; lit = m.R.random
        coursed(m, -w / 2, w / 2, -3, .2, -.3, .8, far, GRAN2)      # (its foot goes into the ground)
        if door:      # a deep round arch, three steps up, doors alight behind
            opening(m, 0, 3.3, .2, 3.4, 6.2, -.55, .9, GRAN, False, n + 2, (WARM, AMBER), .85, w, .5); [R(m, x - .06, x + .06, .2, 3.6, .84, '#3a2418') for x in (-1.1, -.02, 1.1)]; R(m, -1.65, 1.65, 3.3, 3.5, .84, '#3a2418'); opening(m, 0, 3.9, .2, 3.4, 5.9, -.72, -.5, GRAN3, False, n + 2, (GRAN, GRAN), 0, 4.6)
            for k in range(3): bx(m, -2.3, 2.3, -.6, .2 - k * .2, -1.0 - k * .4, -.5, GRAN3, snow=.03)
            for q in (-1, 1): m.rod((q * 2.1, 2.6, -.8), (q * 2.1, 2.9, -1.15), .04, .04, 4, IRON); m.ball(q * 2.1, 3.05, -1.2, .22, '#fff0cc', 8, 1)
            m.ring(0, 5.55, -.86, .55, .13, 16 if not far else 8, GREEN, lump=.3); m.bow(0, 5.1, -1.0, 1.6)
        else:
            coursed(m, -w / 2, w / 2, .2, 1.4, -.3, .6, far); opening(m, -1.15, 1.15, 1.4, 3.6, 6.2, -.3, .35, GRAN, False, n, (WARM, AMBER), .9 if lit() < .7 else .35, w / 2 - .1, .3); opening(m, 1.15, 1.15, 1.4, 3.6, 6.2, -.3, .35, GRAN, False, n, (WARM, AMBER), .9 if lit() < .7 else .35, w / 2 - .1, .3); R(m, -.12, .12, 1.4, 6.2, -.3, GRAN); [R(m, s * 2.42 - .09, s * 2.42 + .09, 1.4, 6.2, -.3, GRAN) for s in (-1, 1)]
            [R(m, x - .04, x + .04, 1.4, 4.1, .3, IRON) for x in (-1.15, 1.15)]
        bx(m, -w / 2, w / 2, 6.2, 6.6, -.5, 0, GRAN3, snow=.05)
        # the great storey: one tall arch over two lights and a round eye, a slim shaft each side
        opening(m, 0, 2.9, 7.3, 11.9, 14.4, -.1, .75, GRAN, False, n + 3, ('#ffdca4', AMBER), .95, w, .42); coursed(m, -w / 2, w / 2, 6.6, 7.3, -.1, .7, far); R(m, -.11, .11, 7.3, 12.2, .55, GRAN3); [bx(m, a, b, 9.7, 9.95, .5, .75, GRAN3) for a, b in ((-1.45, -.1), (.1, 1.45))]
        for q in (-1, 1): m.lathe(q * 1.72, 7.3, -.24, [(.2, 0), (.13, .16), (.13, 4.2), (.22, 4.5), (.22, 4.7)], 7 if not far else 4, GRAN3)
        bx(m, -w / 2, w / 2, 14.4, 14.75, -.3, 0, GRAN3, snow=.05)
        for x in (-1.5, 0, 1.5): opening(m, x, .82, 15.4, 17.0, 18.3, -.1, .4, GRAN, False, n - 2, (WARM, AMBER), .9 if lit() < .65 else .3, 1.5 if x == 0 else 1.5)
        [R(m, s * 2.375 - .125, s * 2.375 + .125, 15.4, 18.3, -.1, GRAN) for s in (-1, 1)]; coursed(m, -w / 2, w / 2, 14.75, 15.4, -.1, .65, far); coursed(m, -w / 2, w / 2, 18.3, 19.4, -.1, .55, far)
        for k in range(7 if not far else 0): x = -w / 2 + .36 + k * .714; bx(m, x - .16, x + .16, 19.0, 19.5, -.55, -.1, GRAN3, under=True)      # corbels
        bx(m, -w / 2, w / 2, 19.4, 20.5, -.62, .2, GRAN, under=True); bx(m, -w / 2, w / 2, 20.5, 21, -.8, .6, GRAN3, snow=.12, under=True); return flood(m, -1, 15, k=.3, top=.04)
    return f
def cone(m, x, y, z, r, h, s, col=SLATE): m.lathe(x, y, z, [(r * 1.14, 0), (r * 1.08, .15), (r * .52, h * .5), (.05, h), (.05, h + 1.2)], s, col)
def ch_turret(far):      # a round turret at a corner, its cap a cone
    m = M(13); s = 16 if not far else 8; r = 2.5; m.lathe(0, -3, 0, [(r + .3, 0), (r + .3, 4.2), (r, 4.6), (r, 26)], s, GRAN)
    for y in (6.2, 14.4, 20.5): m.lathe(0, y, 0, [(r, 0), (r + .28, .1), (r + .28, .42), (r + .04, .5)], s, GRAN3)
    for y0, y1 in ((8, 11.6), (15.4, 17.6), (22.2, 24.6)):
        for i in range(8 if not far else 4): a = i / (8 if not far else 4) * 6.283; u = np.array([np.cos(a), 0, np.sin(a)]); v = np.array([-u[2], 0, u[0]]) * .34; p = u * (r + .03); m.quad(p + v + [0, y0, 0], p - v + [0, y0, 0], p - v + [0, y1, 0], p + v + [0, y1, 0], WARM, .9, both=True)
    m.lathe(0, 26, 0, [(r, 0), (r + .45, .5), (r + .45, 1.0)], s, GRAN3); flood(m, -1, 18, k=.3, top=.05); cone(m, 0, 27, 0, r + .3, 9, s); return m.snowtop(.75, .42)
def ch_tower(far, W=11.5, H=52.0):      # the great tower over the Grant Street doors
    m = M(14); h = W / 2; s = 12 if not far else 6
    for k in range(4):
        q = M(20 + k); coursed(q, -h, h, 20, 26, -h, 1.0, far)
        for x in (-2.6, 0, 2.6): opening(q, x, 1.1, 26, 34.2, 37, -h, -h + .6, GRAN, False, 6 if not far else 4, (WARM, AMBER), .9, 2.6)      # the long slits
        [R(q, e * (h + 3.9) / 2 - (h - 3.9) / 2, e * (h + 3.9) / 2 + (h - 3.9) / 2, 26, 37, -h, GRAN) for e in (-1, 1)]; bx(q, -h, h, 37, 37.6, -h - .35, -h + .1, GRAN3, snow=.05)
        for x in (-2.75, 2.75): opening(q, x, 3.5, 39, 44.6, 48.2, -h, -h + 1.1, GRAN, False, 8 if not far else 4, ('#ffcf86', '#ff9f4c'), 1, W / 2 - .02, .5)      # the belfry's two great arches, lamps within
        coursed(q, -h, h, 37.6, 39, -h, .7, far); coursed(q, -h, h, 48.2, 50, -h, .9, far); [bx(q, x - .22, x + .22, 49.4, 50.2, -h - .5, -h, GRAN3, under=True) for x in (np.linspace(-h + .5, h - .5, 9) if not far else ())]; bx(q, -h, h, 50, 50.9, -h - .6, -h + .4, GRAN3, snow=.1, under=True)
        q.quad((h + .5, 50.9, -h - .5), (-h - .5, 50.9, -h - .5), (-.08, H + 17, -.08), (.08, H + 17, -.08), SLATE); bx(q, -.95, .95, 51.2, 55.4, -h + .1, -h + 2.4, GRAN); opening(q, 0, 1.1, 52, 53.7, 55, -h + .05, -h + .5, GRAN, False, 5, (WARM, AMBER), .95, 1.9); q.quad((1.1, 55.4, -h), (-1.1, 55.4, -h), (0, 57.4, -h), (0, 57.4, -h), GRAN); [q.quad((e * 1.2, 55.3, -h - .1), (0, 57.6, -h - .1), (0, 57.6, -h + 2.6), (e * 1.2, 55.3, -h + 2.6), SNOW, both=True) for e in (-1, 1)]
        a = k * np.pi / 2; c, z = np.cos(a), np.sin(a); T = lambda p: [(x * c + zz * z, y, zz * c - x * z) for x, y, zz in p]; m.add(T(q.V), T(q.N), np.array(q.C), q.I); m.K[-len(q.V):] = q.K
    for x in (-1, 1):
        for z in (-1, 1): m.lathe(x * h, 20, z * h, [(1.25, 0), (1.25, 31), (1.55, 31.6), (1.55, 32.4)], s, GRAN); [m.lathe(x * h, y, z * h, [(1.25, 0), (1.45, .1), (1.45, .5), (1.25, .6)], s, GRAN3) for y in (37, 47.8)]; cone(m, x * h, 52.4, z * h, 1.45, 7.4, s)
    flood(m, 20, 38, k=.34, top=.12); m.lathe(0, H + 16.6, 0, [(.12, 0), (.1, 3), (.01, 3.4)], 5, IRON)
    for i, v in enumerate(m.V):      # the roof under snow, its ribs dark
        if v[1] > 51 and m.K[i][0] < 60: m.C[i] = m.C[i] * .55 + rgb(SNOW) * .45 * (1 if m.N[i][1] > .1 else .3)
    return m
def ch_roof(W, D):      # a steep hipped roof under snow, its ridge along x
    def f(far):
        m = M(15); w, d, y = W / 2 + .6, D / 2 + .6, 21.1; H = 9.5; r = max(1, w - d * .92); c = '#c9d1e0'; m.quad((w, y, -d), (-w, y, -d), (-r, y + H, 0), (r, y + H, 0), c); m.quad((-w, y, d), (w, y, d), (r, y + H, 0), (-r, y + H, 0), c)
        for q in (-1, 1): m.add([(q * w, y, d), (q * w, y, -d), (q * r, y + H, 0)], [(q * .7, .7, 0)] * 3, rgb(c), [0, 1, 2, 0, 2, 1])
        m.box(0, y + H - .15, 0, 2 * r + .4, .4, .5, SLATE); return m
    return f
def ch_gable(far):      # a stone gable standing in the eaves, three lights in it
    m = M(16); w = 7.6; n = 6 if not far else 4; [opening(m, x, 1.2, 21.6, 23.6 + (x == 0) * .8, 25.6, -.5, .2, GRAN, False, n, (WARM, AMBER), .95, w / 3) for x in (-w / 3, 0, w / 3)]; bx(m, -w / 2, w / 2, 20.8, 21.6, -.7, .4, GRAN3, snow=.05); V = [(w / 2, 25.6, -.5), (-w / 2, 25.6, -.5), (0, 30.2, -.5)]; m.add(V, [(0, 0, -1)] * 3, rgb(GRAN), [0, 1, 2]); m.lathe(0, 26.4, -.5, [(.75, 0), (.6, .1)], 12, GRAN3, axis=(0, 0, -1)); m.ball(0, 26.9, -.48, .5, '#ffcf86', 10, 1)
    for q in (-1, 1): m.quad((q * (w / 2 + .4), 25.3, -.8), (0, 30.6, -.8), (0, 30.6, 6), (q * (w / 2 + .4), 25.3, 6), SNOW, both=True); m.quad((q * (w / 2 + .4), 24.95, -.82), (q * (w / 2 + .4), 25.35, -.82), (0, 30.65, -.82), (0, 30.1, -.82), GRAN3, both=True); m.quad((q * w / 2, 21, -.5), (q * w / 2, 21, 5), (q * w / 2, 25.6, 5), (q * w / 2, 25.6, -.5), GRAN, both=True)
    return flood(m, 14, 30, k=.3, top=.08)


# ---------------------------------------------------------------------------------------------------------------- churches, plazas
def spire(far, W=6.4):      # a stone church's tower and spire, standing at the street: its door, a rose window, bells alight
    m = M(31); h = W / 2; st = '#8d8178'
    for k in range(4):
        q = M(40 + k); coursed(q, -h, h, -2, .2, -h, .8, far, st)
        if k == 0: opening(q, 0, 2.3, .2, 2.9, 7, -h, -h + .8, st, True, 8 if not far else 4, (WARM, AMBER), .8, W, .4); q.ring(0, 5.9, -h - .1, .5, .12, 14, GREEN, lump=.3)
        else: coursed(q, -h, h, .2, 7, -h, .8, far, st)
        opening(q, 0, 1.5, 8, 11.4, 15, -h, -h + .5, st, True, 8 if not far else 4, (WARM, '#ff9f6a'), .9, W, .3); coursed(q, -h, h, 7, 8, -h, 1, far, st); bx(q, -h, h, 15, 15.4, -h - .25, -h, GRAN3, snow=.05)
        [opening(q, x, 1.35, 16.6, 20.6, 23.6, -h, -h + .7, st, True, 6 if not far else 4, ('#ffcf86', '#ff9f4c'), 1, W / 2 - .01) for x in (-1.6, 1.6)]; coursed(q, -h, h, 15.4, 16.6, -h, .6, far, st); bx(q, -h, h, 23.6, 24.4, -h - .35, -h + .3, GRAN3, snow=.08, under=True)
        a = k * np.pi / 2; c, z = np.cos(a), np.sin(a); T = lambda p: [(x * c + zz * z, y, zz * c - x * z) for x, y, zz in p]; m.add(T(q.V), T(q.N), np.array(q.C), q.I); m.K[-len(q.V):] = q.K
    flood(m, -1, 22, k=.45, top=.08); oct_(m, 0, 0, h * 1.02, 24.4, 45, '#77808f', 8, r1=.06); [cone(m, x * (h - .4), 24.4, z * (h - .4), .55, 4.4, 6, '#8d8178') for x in (-1, 1) for z in (-1, 1)]; m.box(0, 45, 0, .12, 1.8, .12, GOLD, gloss=.6); m.box(0, 46, 0, .9, .12, .12, GOLD, gloss=.6); return m
def planter(far):      # a granite box of green, a small lit spruce in it, seats round
    m = M(32); m.box(0, 0, 0, 2.6, .52, 2.6, GRAN3, snow=.05); m.box(0, .5, 0, 2.1, .16, 2.1, '#2b4a31'); n = 5 if not far else 3
    for j in range(n): t = j / n; m.lathe(0, .75 + t * 2.9, 0, [(1.05 * (1 - t) + .16, 0), (.05, 1.25)], 10 if not far else 6, '#24482e')
    m.lathe(0, .5, 0, [(.1, 0), (.1, .4)], 5, '#4a3a30')
    if not far:
        for i in range(16): a = i * 2.4; t = i / 16; r = 1.06 * (1 - t) + .1; m.ball(np.cos(a) * r, .9 + t * 3, np.sin(a) * r, .09, [RED, GOLD, '#d9dfe8'][i % 3], 5, .2, .8)
    m.snowtop(.8, .35); [m.quad((np.cos(a) * .42, 4.25 + np.sin(a) * .42, 0), (np.cos(a + .3) * .14, 4.25 + np.sin(a + .3) * .14, 0), (0, 4.25, 0), (np.cos(a - .3) * .14, 4.25 + np.sin(a - .3) * .14, 0), '#ffe6a0', 1, both=True) for a in [np.pi / 2 + k * 1.2566 for k in range(5)]]; return m
def orb(far):      # a sphere of lights on the snow, hoops of wire
    m = M(33); m.lathe(0, 0, 0, [(.9, 0), (.7, .12), (.02, .16)], 12, SNOW); [m.ring(0, 1.55, 0, 1.5, .022, 24 if not far else 12, '#cfd3d8', axis=(np.cos(a), 0, np.sin(a)), sides=3) for a in (0, 1.05, 2.1)]; return m
def orb_strings(): return [{'pts': [r2((np.cos(p) * np.sin(t) * 1.5, 1.55 + np.cos(t) * 1.5, np.sin(p) * np.sin(t) * 1.5)) for t in np.linspace(.12, 3.0, 13)], 'every': .22, 'size': .085} for p in np.linspace(0, 6.283, 11)[:-1]]
def cone_tree(far): m = M(34); m.lathe(0, 0, 0, [(.12, 0), (.07, 9), (.02, 9.6)], 6, IRON); m.lathe(0, 0, 0, [(3.1, 0), (2.9, .3), (.1, .42)], 16, SNOW); return m      # a tree made only of light
def cone_strings(): return [{'pts': [[0, 9.6, 0], r2((np.cos(a) * 3, .5, np.sin(a) * 3))], 'every': .26, 'size': .09} for a in np.linspace(0, 6.283, 17)[:-1]] + [{'pts': CIRC(r, y), 'every': .24, 'size': .09} for r, y in ((3, .5), (2.05, 3.4), (1.1, 6.2))]
def lowwall(far):      # a plaza's edge: a granite seat, its underside lit
    m = M(35); bx(m, -1.98, 1.98, 0, .46, -.28, .28, GRAN3, snow=.07); m.quad((1.98, 0, .28), (-1.98, 0, .28), (-1.98, .46, .28), (1.98, .46, .28), GRAN3); R(m, -1.8, 1.8, .06, .16, -.29, '#ffd08a', 1); return m
def steelstar(far):      # a many-pointed star of steel and light, five metres high on its mast
    m = M(36); m.lathe(0, 0, 0, [(.5, 0), (.4, .3), (.12, .5), (.1, 3.6)], 8, '#4a5058'); Rn = np.random.default_rng(5); n = 26 if not far else 14
    for i in range(n): t = np.arccos(1 - 2 * (i + .5) / n); p = i * 2.39996; u = np.array([np.sin(t) * np.cos(p), np.cos(t), np.sin(t) * np.sin(p)]); L = 2.6 if i % 2 else 1.7; m.lathe(0, 5.4, 0, [(.26, .3), (.01, L)], 4, '#ffe2a6', .85, axis=u)
    return m


# ---------------------------------------------------------------------------------------------------------------- the market
def pyramid(far):      # a Christmas pyramid: four storeys that narrow, figures on each, candles round the foot, the great vanes on top
    m = M(51); s = 8; wd, dk, lt = '#a5713f', '#6b4526', '#d9a566'; oct_(m, 0, 0, 2.9, 0, 1.15, '#7a1c24', s); oct_(m, 0, 0, 3.05, 1.15, 1.3, dk, s, cap=True); L = [(2.6, 1.3, 2.5), (2.05, 3.95, 2.1), (1.55, 6.2, 1.8), (1.05, 8.15, 1.5)]
    for j, (r, y, h) in enumerate(L):
        for i in range(8): a = i / 8 * 6.283 + .39; m.lathe(np.cos(a) * r, y, np.sin(a) * r, [(.09, 0), (.06, .2), (.06, h - .25), (.11, h - .1)], 5 if not far else 3, lt)
        oct_(m, 0, 0, r + .34, y + h - .06, y + h + .1, wd, s, cap=False); m.lathe(0, y + h + .1, 0, [(r + .32, 0), (r + .1, .09), (.05, .1)], s, SNOW); m.lathe(0, y, 0, [(.28, 0), (.28, h)], 8, '#ffcf8a', .85)
        for i in range((9, 7, 5, 4)[j]):      # the figures
            a = i / (9, 7, 5, 4)[j] * 6.283 + j; x, z = np.cos(a) * r * .66, np.sin(a) * r * .66; c = ['#b3202a', '#1f5a38', '#2f4f8a', '#f0e6d0', '#c98a2f'][(i + j) % 5]; m.lathe(x, y + .02, z, [(.2, 0), (.15, .45), (.1, .74), (.05, .8)], 6 if not far else 4, c); m.ball(x, y + .93, z, .12, '#f0c8a4', 6 if not far else 4); m.lathe(x, y + 1.0, z, [(.13, 0), (.02, .24)], 6 if not far else 4, c)
    for i in range(8): a = i / 8 * 6.283; x, z = np.cos(a) * 2.75, np.sin(a) * 2.75; m.lathe(x, 1.3, z, [(.1, 0), (.09, .75)], 6, '#f4ead2'); m.lathe(x, 2.05, z, [(.07, 0), (.09, .1), (.01, .34)], 5, '#ffc05a', 1)
    m.lathe(0, 9.6, 0, [(.12, 0), (.08, 1.2)], 6, dk)
    for i in range(12): a = i / 12 * 6.283; u, v = np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)]); m.quad(u * .2 + [0, 10.6, 0], u * 2.7 + v * .42 + [0, 10.75, 0], u * 2.75 - v * .3 + [0, 11.05, 0], u * .2 + [0, 10.7, 0], lt, both=True)
    m.ball(0, 11, 0, .3, GOLD, 8, .3, .8); return m
def hut(far):      # a round hut for hot drinks: a counter all the way round, kettles, a pointed roof with snow and a big mug on it
    m = M(52); s = 12 if not far else 8; m.lathe(0, 0, 0, [(2.3, 0), (2.3, 1.05)], s, '#8a5a34'); m.lathe(0, 1.05, 0, [(2.6, 0), (2.6, .09), (2.2, .1)], s, '#5b3a22'); [bx(m, -.02, .02, 0, .01, 0, .01, IRON) for _ in ()]
    for i in range(6): a = i / 6 * 6.283; m.lathe(np.cos(a) * 2.2, 1.1, np.sin(a) * 2.2, [(.08, 0), (.08, 1.5)], 5, '#5b3a22')
    m.lathe(0, 1.1, 0, [(.9, 0), (.9, 1.5)], s, '#ffc27a', .8); [(m.lathe(np.cos(a) * 1.6, 1.15, np.sin(a) * 1.6, [(.24, 0), (.27, .3), (.2, .46), (.03, .52)], 8, '#c07a3a', 0, .8)) for a in (0, 1.57, 3.14, 4.71)]; m.lathe(0, 2.55, 0, [(3.0, 0), (3.0, .12), (.5, 2.3), (.1, 2.5)], s, '#7a1c24'); m.lathe(0, 2.66, 0, [(3.05, 0), (2.85, .14), (.9, 1.95)], s, SNOW)
    m.lathe(0, 4.7, 0, [(.55, 0), (.62, 1.1), (.52, 1.1), (.5, .95), (.02, .95)], 12 if not far else 7, '#1f4a7a', .15); m.ring(.75, 5.25, 0, .3, .07, 10, '#1f4a7a', sides=4); m.lathe(0, 5.62, 0, [(.5, 0), (.36, .24), (.02, .34)], 9, SNOW)
    if not far: [m.lathe(np.cos(a) * 2.42, 1.15, np.sin(a) * 2.42, [(.05, 0), (.055, .13)], 6, ['#1f4a7a', RED][i % 2]) for i, a in enumerate(np.linspace(0, 6.28, 22))]
    return m
def table(far):      # a standing table: a barrel, a cloth of fir, mugs, a lantern
    m = M(53); s = 10 if not far else 6; m.lathe(0, 0, 0, [(.28, 0), (.35, .3), (.36, .6), (.29, .98)], s, '#7a5232'); m.lathe(0, .3, 0, [(.36, 0), (.365, .07)], s, IRON); m.lathe(0, .98, 0, [(.5, 0), (.5, .06), (.01, .07)], s, '#5b3a22'); m.lathe(0, 1.05, 0, [(.09, 0), (.11, .24), (.02, .34)], 6, '#ffd08a', 1)
    if not far: [m.lathe(np.cos(a) * .33, 1.05, np.sin(a) * .33, [(.045, 0), (.05, .12)], 6, ['#1f4a7a', RED, '#f0e6d0'][i % 3]) for i, a in enumerate((.3, 1.9, 3.3, 4.8))]; m.ring(0, 1.05, 0, .19, .05, 10, GREEN, axis=(0, 1, 0), lump=.3, sides=4)
    return m
def gate(far):      # the market's own gate: two timber towers with snow on their roofs, a sign's beam, stars
    m = M(54); w = 7.4; wd, dk = '#8a5a34', '#4f321e'
    for q in (-1, 1):
        x = q * w; m.box(x, 0, 0, 1.5, 4.6, 1.5, wd); [m.box(x + a * .68, 0, b * .68, .2, 4.7, .2, dk) for a in (-1, 1) for b in (-1, 1)]; m.box(x, 4.6, 0, 1.8, .2, 1.8, dk)
        for z in (-.77, .77): m.quad((x - .35, 2.4, z), (x + .35, 2.4, z), (x + .35, 3.8, z), (x - .35, 3.8, z), WARM, .95, both=True); m.box(x, 3.06, z, .72, .07, .05, dk); m.box(x, 2.4, z, .06, 1.4, .05, dk)
        m.lathe(x, 4.8, 0, [(1.5, 0), (.06, 2.5)], 4, SNOW); m.ball(x, 7.4, 0, .22, GOLD, 8, .3, .8); m.ring(x, 1.45, -.85, .5, .12, 14, GREEN, lump=.3); m.bow(x, 1.1, -1.0, 1.4)
    m.box(0, 5.35, 0, 2 * w - 1.4, .5, .4, dk); m.box(0, 6.9, 0, 2 * w * .62, .3, .34, dk); [m.box(x, 5.8, 0, .22, 1.2, .24, dk) for x in np.linspace(-w * .6, w * .6, 7)]; m.box(0, 5.85, -.02, 6.4, 1.05, .3, '#7a1c24'); [m.box(x, 6.18, -.2, .9, .4, .05, '#ffe2a0', glow=.9) for x in (-2.2, -1.1, 0, 1.1, 2.2)]
    n = 44 if not far else 22; [m.ball(x, 5.28 + .05 * np.sin(i * 2.1), -.05, .26, GREEN if i % 2 else '#24482e', 6 if not far else 4) for i, x in enumerate(np.linspace(-w + .8, w - .8, n))]; m.box(0, 7.2, 0, 2 * w * .64, .1, .5, SNOW); return m.snowtop(.6, .6)
GATE = [{'pts': [[-6.6, 5.1, -.34], [6.6, 5.1, -.34]], 'every': .16, 'size': .08, 'sag': .12}, {'pts': [[-3.3, 7.0, -.3], [3.3, 7.0, -.3], [3.3, 5.8, -.3], [-3.3, 5.8, -.3], [-3.3, 7.0, -.3]], 'every': .16, 'size': .07}] + [{'pts': [[q * 7.4 + a, 4.8, b], [q * 7.4, 7.2, 0]], 'every': .2, 'size': .07} for q in (-1, 1) for a in (-1.05, 1.05) for b in (-1.05, 1.05)]
def canopy(far): m = M(55); [m.lathe(q * 8.4, 0, 0, [(.13, 0), (.07, .4), (.06, 8.0), (.1, 8.05)], 6, IRON) for q in (-1, 1)]; [m.ring(q * 8.4, 3, 0, .3, .1, 10, GREEN, lump=.3, axis=(1, 0, 0)) for q in (-1, 1)]; return m
def canopy_strings(L=10):      # a roof of lights over the way, a crown at its middle
    out = [];
    for z in np.linspace(-L / 2, L / 2, 5): out += [{'pts': [r2((q * 8.4, 7.9, z * .3)), r2((q * 4, 7.3, z)), r2((0, 8.7, z * .5))], 'every': .3, 'size': .095} for q in (-1, 1)]
    return out + [{'pts': CIRC(r, y), 'every': .2, 'size': .1} for r, y in ((1.5, 7.6), (1.05, 7.05), (.55, 6.6))] + [{'pts': [r2((np.cos(a) * 1.5, 7.6, np.sin(a) * 1.5)), [0, 9, 0]], 'every': .25, 'size': .08} for a in np.linspace(0, 6.283, 7)[:-1]]


def main():
    keep('sis_lamp', sis_lamp, 340, 0, [17, '#ffd9a2', 1.25]); keep('sis_panel', sis_panel, 190); keep('sis_rail', sis_rail, 170); keep('sis_tower', sis_tower, 400, 0, [15, '#ffc86a', .9], tower_strings()); keep('sis_chain1', dot, 400, 0, None, chain(73.2, 139.2)); keep('sis_chain2', dot, 400, 0, None, chain(70.2, 133.3))
    keep('abut', abut, 220); keep('pylon', pylon, 300, 0, [13, '#ffd9a2', 1]); keep('smi_lamp', smi_lamp, 340, 0, [17, '#ffd9a2', 1.25]); keep('smi_lens', dot, 400, 0, None, lens(79.9, 79.9 * .15))
    keep('ch_bay', ch_bay(), 900); keep('ch_door', ch_bay(True), 900, 0, [12, '#ffcf8c', 1]); keep('ch_turret', ch_turret, 900); keep('ch_tower', ch_tower, 1600); keep('ch_roof', ch_roof(60, 90) if 0 else ch_roof(90, 24), 1200); keep('ch_roofs', ch_roof(38, 24), 1200); keep('ch_gable', ch_gable, 900)
    keep('dt_spire', spire, 700, 0, [11, '#ffcf8c', .9]); keep('dt_planter', planter, 190, .5, [6, '#ffd9a0', .8], [{'pts': [r2((np.cos(i * .5) * (1.12 * (1 - i / 44) + .14), .85 + i / 44 * 3.1, np.sin(i * .5) * (1.12 * (1 - i / 44) + .14))) for i in range(45)], 'every': .2, 'size': .06}])
    keep('dt_orb', orb, 260, 0, [9, '#ffd9a0', 1], orb_strings()); keep('dt_cone', cone_tree, 400, 0, [13, '#ffe0b0', 1.1], cone_strings()); keep('dt_wall', lowwall, 170, .2, [5, '#ffcf8c', .7]); keep('dt_star', steelstar, 300, 0, [13, '#ffe2b0', 1.1])
    keep('mk_pyramid', pyramid, 420, 0, [15, '#ffc06a', 1.3], [{'pts': CIRC(r + .36, y + h + .02), 'every': .24, 'size': .075} for r, y, h in ((2.6, 1.3, 2.5), (2.05, 3.95, 2.1), (1.55, 6.2, 1.8), (1.05, 8.15, 1.5))]); keep('mk_hut', hut, 280, .5, [11, '#ffb868', 1.3], [{'pts': CIRC(3.05, 2.6), 'every': .2, 'size': .08}] + [{'pts': [r2((np.cos(a) * 3.0, 2.75, np.sin(a) * 3.0)), r2((np.cos(a) * .55, 4.85, np.sin(a) * .55))], 'every': .24, 'size': .07} for a in np.linspace(0, 6.283, 9)[:-1]])
    keep('mk_table', table, 110, .8, [3.5, '#ffc88a', .8]); keep('mk_gate', gate, 340, 0, [14, '#ffcf8a', 1], GATE); keep('mk_canopy', canopy, 300, 0, [13, '#ffcf8c', .9], canopy_strings())
    out = P('models/pittsburgh/downtown.json'); json.dump({'format': 'street-kit-2', 'note': 'Downtown: tools/pghoakland/downtown_kit.py', 'assets': ASSETS, 'strings': STRINGS, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, L in ASSETS.items(): print(f'{n:12}', *[len(base64.b64decode(q['i'])) // 6 for q in L], 'triangles')
    print(len(ASSETS), 'things,', os.path.getsize(out) // 1024, 'KB,', len(gzip.compress(open(out, 'rb').read(), mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
