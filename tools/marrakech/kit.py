#!/usr/bin/env python3
"""[marrakech treatment, 25 Dec 2026] What stands in Marrakech's streets, gardens and squares, a street kit (js/world/toolbox/city/tokyo-street.js; helpers: tools/athens/kit.py, tools/kigali/kit.py, tools/pittsburgh_kit.py). All look out along −z.
  mk_tower the Koutoubia, mk_pavilion the green-roofed pavilion, mk_rim 6 m of the pool's stone edge · mk_lamp the street lantern, mk_torch a fire basket, mk_string lanterns across the road (12 m), mk_bulbs 9 m of bulbs on poles, mk_flag, mk_pennants 12 m ·
  the square: mk_food0–2 kitchens with smoke hoods and benches, mk_juice oranges, mk_lampsell lanterns on the ground, mk_rugs, mk_tagines, mk_basketsell, mk_olives, mk_dates, mk_mint, mk_band drummers, mk_tale a storyteller and his ring, mk_water the water seller, mk_tumble acrobats ·
  gates: mk_oranges, mk_flowers, mk_doors, mk_brass, mk_wallrugs 6 m of carpets hung on a wall, mk_hides, mk_vats0–2 the tanners' vats, mk_wool dyed skeins on lines, mk_kiln, mk_pots rows of drying pots, mk_potstack ·
  gardens: mk_roses, mk_hedge 4 m, mk_rill 6 m of water in tiles, mk_basin a star fountain, mk_bench, mk_tub an orange tree in a pot, mk_cactus0–2, mk_agave, mk_bamboo, mk_lily, mk_bluepots, mk_olivebank ·
  mk_cart a donkey and his cart, mk_moped, mk_caleche, mk_kar, mk_taxi, mk_marabout, mk_mosque, mk_tent, mk_goal, mk_parapet 5 m · finds: mk_cat on the spices, mk_nest storks, mk_carpetline a carpet out on a roof line in the wind      python3 tools/marrakech/kit.py → models/marrakech/street.json"""
import base64, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import kigali.kit as G
import athens.kit as A
from athens.kit import blooms, fire, leaves, parasol, pot, tint, wheel
from pittsburgh_kit import M, two, rgb
P = lambda *a: os.path.join(ROOT, *a)
A.EXTRA.clear(); A.REACH.clear(); A.FOOT.clear(); A.GLOW.clear(); EXTRA, REACH, FOOT, GLOW, thing = A.EXTRA, A.REACH, A.FOOT, A.GLOW, A.thing
G.SKINS[:] = ['#a8744e', '#8f5f3e', '#c08a62', '#6f4a33']; person = G.person
LIT = '#ffb050'
WARM, CREAM, TURQ, DEEP, SAF, RED, COB, YEL, WOOD, DARK, EARTH, CLAY, REED, BRASS, WHITE, LEAF = '#ffd089', '#efe2c8', '#2f9a92', '#1f5f6a', '#d99a2b', '#a8322a', '#1f3fae', '#f0c02a', '#8a5a36', '#2a2320', '#b8704e', '#b5653a', '#a88a56', '#d9a441', '#f2ece0', '#4f7038'
ROBES = ['#efe6d2', '#8a6a4a', '#3a4a6a', '#6b7a5a', '#b08a5a', '#5a3a3a', '#d8c8a8', '#2f5f5a']; tau = 6.2832
def robe(m, x, z, yaw, far, i=0, **o): c = ROBES[i % 8]; person(m, x, z, yaw, c, c, far, skirt=1, skin=i, hat=o.pop('hat', (RED, WHITE, None, CREAM)[i % 4]), **o)
def scat(m, n, far): return range(n if not far else max(3, n // 3))


# ---------------------------------------------------------------------------------------------------------------- the sights
@thing('mk_tower', 9000, 0)
def tower(far):      # rose stone, each face with a pattern of its own, a band of turquoise tile, merlons, the lantern and its three golden globes; its glow is the floodlight's (scene lampRise)
    m = M(1); w, C, D, L = 6.4, '#c98a66', '#8f5a40', '#e2b48c'; K = .55; pic = lambda *a, **k: m.quad(*a, **k)
    def side(k):      # (u along the face, y up, o out of it)
        c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][k]; return lambda u, y, o=0: (u * c + (w + o) * s, y, u * s - (w + o) * c)
    def arch(f, u, y, wd, h, col, o, k=8, glow=K):      # a filled horseshoe arch
        r = wd / 2; k = k if not far else 4; m.quad(f(u - r, y, o), f(u + r, y, o), f(u + r, y + h - r, o), f(u - r, y + h - r, o), col, glow, both=True); q = [f(u + math.cos(a) * r * 1.06, y + h - r + math.sin(a) * r, o) for a in np.linspace(0, math.pi, k + 1)]
        for a, b in zip(q, q[1:]): m.quad(f(u, y + h - r, o), a, b, b, col, glow, both=True)
    for j in range(14 if not far else 5):      # the shaft in courses, a little paler upwards
        n = 14 if not far else 5; m.box(0, -3 + 61 * j / n, 0, 2 * w, 61 / n + .01, 2 * w, tint(C, .94 + .10 * j / n + (.03 if j % 2 else 0)), glow=K)
    for k in range(4):
        f = side(k); m.quad(f(-w, 50.6, .16), f(w, 50.6, .16), f(w, 55.4, .16), f(-w, 55.4, .16), TURQ, .55, both=True)
        for e in (50.2, 55.4): m.quad(f(-w, e, .3), f(w, e, .3), f(w, e + .5, .3), f(-w, e + .5, .3), L, K, both=True)
        if not far:
            for i in range(15): u = -5.95 + .85 * i; m.quad(f(u, 51.4, .2), f(u + .36, 53, .2), f(u, 54.6, .2), f(u - .36, 53, .2), '#f1e8d2', .6, both=True)
        for y0, y1, n in ((7, 15.5, 2), (18, 28, 3), (31, 39, 2)):
            m.quad(f(-5, y0, .14), f(5, y0, .14), f(5, y1, .14), f(-5, y1, .14), L, K, both=True)
            for i in range(n): u = -5 + 10 * (i + .5) / n; W = 10 / n * .72; arch(f, u, y0 + .6, W, (y1 - y0) * .82, D, .2, glow=.25); arch(f, u, y0 + 1.0, W * .55, (y1 - y0) * .55, '#ffcf8a' if (i + k) % 2 == 0 else '#3a2018', .26, glow=.8 if (i + k) % 2 == 0 else 0)
        # a net of interlaced lozenges
        for i in range(-4, 5):
            for j in range(5 if not far else 0):
                u, y = i * 1.12 + (j % 2) * .56, 41.6 + j * 1.5
                if abs(u) < 5: [m.quad(f(u + a, y + b, .15), f(u + c, y + d, .15), f(u + c * .72, y + d * .72 if d else 0 + y, .15), f(u + a * .72 if a else u, y + b * .72 if b else y, .15), L, K, both=True) for a, b, c, d in ((.5, 0, 0, .7), (0, .7, -.5, 0), (-.5, 0, 0, -.7), (0, -.7, .5, 0))]
        for i in range(9): u = -5.7 + 1.42 * i; p = f(u, 58, -.4); m.box(p[0], 58, p[2], .95, 1.5, .95, L, glow=K); m.box(p[0], 59.5, p[2], .5, .8, .5, L, glow=K)
    m.box(0, 57.8, 0, 6.8, 12, 6.8, C, glow=K); w = 3.4
    for k in range(4): f = side(k); m.quad(f(-3.4, 66, .1), f(3.4, 66, .1), f(3.4, 68, .1), f(-3.4, 68, .1), TURQ, .55, both=True); [arch(f, u, 60, 1.5, 4.6, D, .12, glow=.2) for u in (-1.7, 1.7)]; [m.box(f(u, 0, -.3)[0], 69.8, f(u, 0, -.3)[2], .6, 1.1, .6, L, glow=K) for u in (-2.9, -1.45, 0, 1.45, 2.9)]
    m.lathe(0, 69.8, 0, [(3.0, 0), (3.0, .6), (2.7, 2.2), (1.7, 3.6), (.1, 4.3)], 12 if not far else 8, L, K); m.rod((0, 73.6, 0), (0, 80.5, 0), .16, .08, 5, BRASS); [m.ball(0, y, 0, r, '#ffd36a', 10 if not far else 6, .8, .8) for y, r in ((75.2, .95), (77.3, .68), (79, .45))]
    # its prayer hall: long, low, white-lined, ridges of green tiles
    m.box(-34, -2, 26, 58, 9.2, 46, '#bf7a58', glow=.16); [m.box(-60.5 + 5.3 * i, 7.2, z, 2.6, 2.6, .8, L, glow=.2) for i in range(11) for z in (3, 49)]
    for i in range(7): x = -60 + 8.4 * i; [m.quad((x - 3.9, 7.4, 3.6), (x - 3.9, 7.4, 48.4), (x, 10.4, 48.4), (x, 10.4, 3.6), '#2f7a58', .1, .3, both=True), m.quad((x + 3.9, 7.4, 48.4), (x + 3.9, 7.4, 3.6), (x, 10.4, 3.6), (x, 10.4, 48.4), '#2f7a58', .1, .3, both=True)]
    for i in range(8): x = -58 + 6.9 * i; m.quad((x - 1.6, .2, 2.92), (x + 1.6, .2, 2.92), (x + 1.6, 4.4, 2.92), (x - 1.6, 4.4, 2.92), '#ffcf8a', .5, both=True); m.box(x, 4.4, 2.9, 3.9, .3, .3, L, glow=.3)
    return m
@thing('mk_pavilion', 1600, 0, [26, '#ffca80', 1.0, 5])
def pavilion(far):      # two floors of rose plaster, three arches and a balcony over the water, a tall roof of green tiles
    m = M(2); C = '#d59a76'; H = 9.6; m.box(0, -1.4, 0, 22, 1.8, 18, '#c08a6a'); m.box(0, .4, 0, 13, H, 10, C, glow=.12)
    for q in (-1, 1):
        for x in (-4.2, 0, 4.2):
            z = q * 5.03; m.quad((x - 1.2, .5, z), (x + 1.2, .5, z), (x + 1.2, 3.4, z), (x - 1.2, 3.4, z), '#ffcf8a', .85, both=True); [m.quad((x, 3.4, z), (x + math.cos(a) * 1.2, 3.4 + math.sin(a) * 1.2, z), (x + math.cos(b) * 1.2, 3.4 + math.sin(b) * 1.2, z), (x + math.cos(b) * 1.2, 3.4 + math.sin(b) * 1.2, z), '#ffcf8a', .85, both=True) for a, b in zip(np.linspace(0, 3.1416, 9)[:-1], np.linspace(0, 3.1416, 9)[1:])]
            m.box(x, 5.7, z, 1.5, 2.9, .12, '#7a4e32'); m.box(x, 5.9, z * 1.004, 1.1, 2.4, .12, '#ffc878', glow=.8)
        m.box(0, 5.2, q * 5.7, 9.6, .22, 1.5, CREAM); [m.rod((-4.6 + .46 * i, 5.4, q * 6.35), (-4.6 + .46 * i, 6.3, q * 6.35), .04, .04, 3, '#2f7a58') for i in scat(m, 21, far)]; m.box(0, 6.3, q * 6.35, 9.6, .08, .1, '#2f7a58')
    m.box(0, 9.5, 0, 14.2, .8, 11.2, CREAM, glow=.1); T = '#2f8a5c'
    for a, b in (((-7.9, -6.4), (7.9, -6.4)), ((7.9, -6.4), (7.9, 6.4)), ((7.9, 6.4), (-7.9, 6.4)), ((-7.9, 6.4), (-7.9, -6.4))): m.quad((a[0], 10.2, a[1]), (b[0], 10.2, b[1]), (np.sign(b[0]) * .5, 15.4, 0), (np.sign(a[0]) * .5, 15.4, 0), T, .06, .35, both=True)
    if not far: [m.rod((-7.9 + .6 * i, 10.26, q * 6.4), ((-7.9 + .6 * i) * .063, 15.4, 0), .07, .05, 3, tint(T, .8)) for i in range(27) for q in (-1, 1)]
    m.rod((0, 15.2, 0), (0, 17.4, 0), .08, .05, 5, BRASS); [m.ball(0, y, 0, r, '#ffd36a', 8, .4, .8) for y, r in ((15.9, .36), (16.6, .26), (17.2, .16))]; return m
@thing('mk_rim', 620, 0)
def rim(far):      # a quay of tiles fourteen metres deep; the water is on the −z side
    m = M(3); m.box(0, -2.4, 7, 6.04, 2.4, 14, '#c9967a'); m.box(0, 0, .35, 6.04, .22, .9, '#ecd3b4'); m.box(0, -.02, 13.8, 6.04, .16, .5, '#ecd3b4'); [m.box(0, .0, z, 6.04, .025, .28, '#2f8a7a') for z in (1.6, 5.4)]; far or [m.box(-2 + 2 * i, 0, 3.5, 1.0, .03, 1.0, ('#2f8a7a', '#e8d8bc', '#2f6a9a')[i], yaw=45) for i in range(3)]; return m


# ---------------------------------------------------------------------------------------------------------------- light
def lantern(m, x, y, z, r, h, far, col=LIT):
    s = 6 if not far else 4; m.lathe(x, y, z, [(r * .7, 0), (r, h * .8)], s, col, .62); m.lathe(x, y + h * .8, z, [(r * 1.15, 0), (r * .5, h * .18), (.02, h * .4)], s, '#6b4a26'); m.lathe(x, y - h * .08, z, [(.02, 0), (r * .75, h * .08)], s, '#6b4a26')
    if not far: [m.rod((x + math.cos(i / s * tau) * r * .72, y, z + math.sin(i / s * tau) * r * .72), (x + math.cos(i / s * tau) * r * 1.02, y + h * .8, z + math.sin(i / s * tau) * r * 1.02), .012, .012, 3, '#6b4a26') for i in range(s)]
@thing('mk_lamp', 420, .4, [17, WARM, 1.0, 4.4])
def lamp(far): m = M(10); s = 8 if not far else 5; m.lathe(0, 0, 0, [(.26, 0), (.26, .16), (.18, .24), (.13, .9), (.07, 1.0), (.055, 4.0), (.10, 4.06), (.05, 4.16)], s, '#3a2a20'); m.lathe(0, 1.0, 0, [(.1, 0), (.1, .1)], s, '#2f7a58'); lantern(m, 0, 4.2, 0, .25, .72, far); return m
@thing('mk_torch', 420, .5, [14, '#ffb070', .7, 1.5])
def torch(far): m = M(11); [m.rod((math.cos(a) * .34, 0, math.sin(a) * .34), (math.cos(a) * .1, .8, math.sin(a) * .1), .03, .03, 4, DARK) for a in (0, 2.09, 4.19)]; m.lathe(0, .72, 0, [(.08, 0), (.30, .14), (.38, .34), (.33, .33)], 9 if not far else 5, '#4a3a30'); fire(m, 0, .96, 0, .3, .72, far); return m
@thing('mk_string', 300, 0, [13, WARM, .75, 0])
def string(far):      # across the lane, 12 m: seven lanterns on two sagging wires
    m = M(12); y = lambda x: 5.5 - 1.0 * (1 - (x / 6) ** 2); [m.rod((x0, y(x0) + d, d * .6), (x1, y(x1) + d, d * .6), .012, .012, 3, DARK) for d in (0, .35) for x0, x1 in zip(np.linspace(-6, 6, 13)[:-1], np.linspace(-6, 6, 13)[1:])]
    for i, x in enumerate(np.linspace(-4.8, 4.8, 7)): lantern(m, x, y(x) - .85, 0, .2 + .05 * (i % 2), .6 + .1 * (i % 2), far, ('#ffc45a', '#ff9a5a', '#ffe0a0', '#ff7a5a', '#ffc45a', '#7ad0c0', '#ffd98a')[i])
    return m
@thing('mk_bulbs', 420, 0, [9, WARM, .6, 3.0])
def bulbs(far): m = M(13); [m.rod((x, 0, 0), (x, 3.6, 0), .05, .04, 4, WOOD) for x in (-4.5, 4.5)]; [m.ball(x, 3.5 - .55 * (1 - (x / 4.5) ** 2), 0, .085 if not far else .12, '#ffe6b0', 5, 1) for x in np.linspace(-4.3, 4.3, 17 if not far else 9)]; return m
@thing('mk_flag', 420, .3)
def flag(far): m = M(14); m.rod((0, 0, 0), (0, 9, 0), .06, .04, 5, '#d8d8d2'); [m.quad((.05 + .55 * i, 7.0 + .08 * math.sin(i * 1.3), .16 * math.sin(i * 1.5)), (.6 + .55 * i, 7.0 + .08 * math.sin(i * 1.3 + 1.3), .16 * math.sin(i * 1.5 + 1.5)), (.6 + .55 * i, 8.8, .16 * math.sin(i * 1.5 + 1.5)), (.05 + .55 * i, 8.8, .16 * math.sin(i * 1.5)), '#c1272d', both=True) for i in range(5)]; return m
@thing('mk_pennants', 300, 0)
def pennants(far): m = M(15); y = lambda x: 8.2 - 1.1 * (1 - (x / 8) ** 2); X = np.linspace(-8, 8, 25 if not far else 13); [(m.rod((a, y(a), 0), (b, y(b), 0), .012, .012, 3, DARK), m.quad((a + .06, y(a), 0), (b - .06, y(b), 0), ((a + b) / 2, y((a + b) / 2) - .75, .1), ((a + b) / 2, y((a + b) / 2) - .75, .1), (RED, SAF, TURQ, CREAM)[i % 4], .06, both=True)) for i, (a, b) in enumerate(zip(X, X[1:]))]; return m


# ---------------------------------------------------------------------------------------------------------------- the great square
def heap(m, x, y, z, r, col, far, n=26, b=.07):
    m.lathe(x, y, z, [(r, 0), (r * .62, r * .5), (.02, r * .92)], 8 if not far else 5, tint(col, .8))
    for i in scat(m, n, far): a, t = i * 2.4, (i + .5) / n; q = r * t ** .5; m.ball(x + math.cos(a) * q, y + r * .92 * (1 - q / r) + .01, z + math.sin(a) * q, b, tint(col, m.R.uniform(.85, 1.15)), 5 if not far else 4)
def awn(m, W, D, h, col, far, lit=.16):      # a kitchen's white canopy on four posts, lit from below, a row of bulbs along its front
    [m.rod((q * W / 2, 0, z), (q * W / 2, h, z), .045, .045, 4, '#c8c8c0') for q in (-1, 1) for z in (-D / 2, D / 2)]; e = .3
    for s in (-1, 1): m.quad((-W / 2 - e, h, s * (D / 2 + e)), (W / 2 + e, h, s * (D / 2 + e)), (W / 2 + e, h + .8, 0), (-W / 2 - e, h + .8, 0), col, lit, both=True)
    for s in (-1, 1): m.quad((-W / 2 - e, h - .35, s * (D / 2 + e)), (W / 2 + e, h - .35, s * (D / 2 + e)), (W / 2 + e, h, s * (D / 2 + e)), (-W / 2 - e, h, s * (D / 2 + e)), tint(col, .94), lit * .8, both=True)
    [m.ball(x, h - .5, z, .1 if not far else .16, '#fff0c8', 6 if not far else 4, 1) for x in np.linspace(-W / 2 + .3, W / 2 - .3, 7 if not far else 4) for z in (-D / 2, D * .2)]
def food(k):
    def f(far):
        m = M(20 + k); W, D = 6.4, 5.6; awn(m, W, D, 2.9, ('#ead8b8', '#e8c896', '#e6d2c0')[k], far); R = m.R
        m.box(0, 0, .9, 4.4, .92, .9, (RED, TURQ, '#2f5f9a')[k]); m.box(0, .92, .9, 4.6, .06, 1.1, '#d8d4c8'); [m.quad((-2.0 + .55 * i, .3, .44), (-1.72 + .55 * i, .58, .44), (-2.0 + .55 * i, .86, .44), (-2.28 + .55 * i, .58, .44), CREAM, both=True) for i in range(8)] if not far else None
        for i in scat(m, 14, far): x = -2.0 + 4.0 * i / 14; m.lathe(x, .98, .62 + .3 * (i % 2), [(.14, 0), (.19, .05), (.01, .2)], 6, ('#d9742a', '#8a3a1e', '#e0b03a', '#6a8a3a', '#c8401e', '#f0e0c0')[i % 6])
        m.box(1.5, .98, 1.3, 1.5, .16, .42, '#3a3230'); m.box(1.5, 1.14, 1.3, 1.4, .02, .36, '#ff7a2a', glow=1); [m.rod((.9 + .17 * i, 1.2, 1.06), (.9 + .17 * i, 1.2, 1.5), .035, .035, 4, '#7a3a1e') for i in range(8)] if not far else None; m.box(1.5, 2.1, 1.35, 1.7, .5, .6, '#b8b4a8')
        [person(m, x, 1.75, 180 + a, WHITE, '#3a3a40', far, skin=i, hat=WHITE, arms='fwd') for i, (x, a) in enumerate(((-1.2, 12), (.5, -10), (1.6, 0)))]
        for q in (-1, 1): z = -1.3 + (.0 if q < 0 else 0); m.box(q * 1.65, .7, z, 2.6, .05, .8, WHITE); m.box(q * 1.65, 0, z, 2.2, .7, .1, WOOD); [m.box(q * 1.65, .4, z + s * .75, 2.6, .05, .3, WOOD) or m.box(q * 1.65, 0, z + s * .75, 2.2, .4, .08, tint(WOOD, .7)) for s in (-1, 1)]; [m.lathe(q * 1.65 - 1.0 + .5 * i, .75, z + .1 * (-1) ** i, [(.12, 0), (.15, .03), (.02, .12)], 6, ('#e0b03a', '#c8401e', '#efe0c0')[i % 3]) for i in scat(m, 5, far)]
        for i, (x, z, a) in enumerate(((-2.3, -.55, 0), (-1.4, -.55, 5), (-.9, -2.05, 180), (-2.0, -2.05, 175), (1.0, -.55, 0), (1.9, -.55, -6), (2.4, -2.05, 180), (1.3, -2.05, 185))): (i % 4 != 3 or k) and person(m, x, z, a, ROBES[(i * 3 + k) % 8], ('#3a4048', '#6b5a4a')[i % 2], far, sit=1, skin=i + k, arms='fwd')
        return m
    return f
for k in range(3): thing(f'mk_food{k}', 330, .8, [11, '#ffd9a0', 1.15, 2.4])(food(k))
@thing('mk_juice', 260, .7, [7, WARM, .9, 2.2])
def juice(far):      # a painted cart heaped with oranges
    m = M(24); m.box(0, .5, 0, 2.6, .55, 1.0, '#2f7a4a'); m.box(0, .62, -.52, 2.3, .3, .02, YEL); [m.lathe(q * 1.0, .5, z, [(.01, 0), (.5, 0), (.5, .07), (.01, .07)], 12 if not far else 7, WOOD, axis=(1, 0, 0)) for q in (-1, 1) for z in (0,)]
    for j in range(4 if not far else 2):
        for i in range(11 - j if not far else 5): [m.ball(-1.15 + .23 * j * .5 + (.22 if not far else .5) * i, 1.14 + .17 * j, -.35 + .22 * q + .1 * j, .11 if not far else .2, ('#f08a1e', '#f29a2a', '#e87a16')[(i + j + q) % 3], 6 if not far else 4, .08) for q in range(4 - j if not far else 1)]
    [m.rod((q * 1.25, 1.0, .45), (q * 1.25, 2.7, .45), .035, .035, 4, WOOD) for q in (-1, 1)]; m.quad((-1.6, 2.5, -.9), (1.6, 2.5, -.9), (1.6, 2.95, .6), (-1.6, 2.95, .6), '#f2e2b8', .25, both=True); m.ball(0, 2.35, 0, .12, '#fff0c8', 6, 1); robe(m, .2, .95, 175, far, 3, arms='fwd'); return m
@thing('mk_lampsell', 260, 0, [8, '#ffb860', 1.0, .7])
def lampsell(far):      # a seller's lanterns on a rug, brass and coloured glass, all lit
    m = M(25); m.box(0, 0, 0, 4.2, .03, 3.0, '#7a2a2a'); R = m.R; C = ('#ffc45a', '#ff9a4a', '#ffe0a0', '#ff6a4a', '#6ad0c0', '#8a9aff', '#ffd98a')
    for i in scat(m, 22, far): x, z = -1.8 + .72 * (i % 6) + .2 * ((i // 6) % 2), -1.15 + .72 * (i // 6); h = .32 + .12 * (i // 6) + R.uniform(0, .2); lantern(m, x, .1, z, .15 + .03 * (i % 3), h, far or i % 3 > 0, C[i % 7])
    [m.rod((q * 2.0, 0, 1.35), (q * 2.0, 2.5, 1.35), .035, .035, 4, WOOD) for q in (-1, 1)]; m.rod((-2, 2.5, 1.35), (2, 2.5, 1.35), .03, .03, 4, WOOD); [lantern(m, -1.7 + .57 * i, 1.7 - .2 * (i % 2), 1.35, .16, .46, far, C[(i * 2) % 7]) for i in scat(m, 7, far)]; robe(m, 1.6, 1.75, 170, far, 5); return m
@thing('mk_rugs', 260, 0, [5, WARM, .4, 1.5])
def rugs(far):      # carpets on a frame and in piles
    m = M(26); [m.rod((x, 0, .6), (x, 2.7, .6), .04, .04, 4, WOOD) for x in (-2.6, 0, 2.6)]; m.rod((-2.7, 2.6, .6), (2.7, 2.6, .6), .04, .04, 4, WOOD); C = ((RED, CREAM), ('#c9672f', '#2a3a5a'), ('#2a4a7a', SAF), ('#7a2a4a', '#e0b060'), (SAF, '#7a2a22'))
    for i, (a, b) in enumerate(C):
        x = -2.05 + 1.03 * i; m.box(x, .35, .55, .94, 2.22, .04, a)
        if not far: [m.box(x, y, .52, .78, .1, .01, b) for y in (.55, .85, 1.95, 2.25)]; [m.quad((x + d, 1.2, .515), (x + d + .16, 1.4, .515), (x + d, 1.6, .515), (x + d - .16, 1.4, .515), b, both=True) for d in (-.24, 0, .24)]
    for i in range(3): [m.box(-1.7 + 1.7 * i, .11 * j, -.45, 1.35, .1, .85, C[(i * 2 + j) % 5][j % 2]) for j in range(5 + i % 2)]
    return m
@thing('mk_tagines', 220, 0)
def tagines(far):
    m = M(27); [m.box(0, 0, .5 - .45 * j, 3.4, .75 - .32 * j, .45, tint(WOOD, 1 - .1 * j)) for j in range(3)]
    for j in range(3):
        for i in range(8 if not far else 4): x = -1.5 + 3 * i / (7 if not far else 3); c = ('#2f6f9a', CLAY, '#2f7a5a', '#e9e0cc', SAF, '#8a3a2a', TURQ)[(i * 3 + j) % 7]; m.lathe(x, .76 - .32 * j, .5 - .45 * j, [(.13, 0), (.18, .08), (.15, .1), (.08, .22), (.03, .32), (.045, .36), (.01, .38)], 8 if not far else 5, c, gloss=.5)
    return m
@thing('mk_basketsell', 220, 0)
def basketsell(far):
    m = M(28); R = m.R
    for i in scat(m, 15, far): x, z = -1.7 + .7 * (i % 6), -.6 + .6 * (i // 6); m.lathe(x, 0, z, [(.2, 0), (.27, .34), (.24, .34)], 9 if not far else 5, ('#c9a45a', '#a8803a', '#d9bc7a')[i % 3]); i % 2 and heap(m, x, .3, z, .22, ('#7a8a3a', '#5a2e1a', '#e0c070', '#a8322a')[i % 4], far, 9, .05)
    robe(m, .4, 1.3, 185, far, 6, sit=1); return m
@thing('mk_olives', 220, 0, [5, WARM, .5, 2.0])
def olives(far):
    m = M(29); [m.box(0, 0, .55 - .5 * j, 3.2, .85 - .3 * j, .5, '#2f6a4a') for j in range(2)]
    for j in range(2): [heap(m, -1.3 + .52 * i, .86 - .3 * j, .55 - .5 * j, .24, ('#7a8a3a', '#3a2a3a', '#b5482a', '#c8a040', '#5a6a2a', '#e0b03a')[(i + j * 2) % 6], far, 16, .045) for i in range(6)]
    [m.rod((q * 1.6, 0, .8), (q * 1.6, 3.0, .8), .035, .035, 4, WOOD) for q in (-1, 1)]; m.quad((-1.8, 2.3, -.8), (1.8, 2.3, -.8), (1.8, 3.1, 1.0), (-1.8, 3.1, 1.0), '#c8502e', .1, both=True); [m.quad((-1.8 + .4 * i, 2.06, -.82), (-1.4 + .4 * i, 2.06, -.82), (-1.4 + .4 * i, 2.31, -.8), (-1.8 + .4 * i, 2.31, -.8), (CREAM, '#c8502e')[i % 2], .1, both=True) for i in range(9)]; m.ball(0, 2.1, 0, .1, '#fff0c8', 6, 1); robe(m, .3, 1.2, 180, far, 1, arms='fwd'); return m
@thing('mk_vine', 330, 0)
def vine(far):      # bougainvillea spilling over a garden wall, five metres of it (the wall's face at z = 0, its top at 4.4 m)
    m = M(61); C = ('#c8246a', '#d8387e', '#b01e5a', '#e0559a', '#c8246a', '#3f7a3a')
    for i in range(150 if not far else 46):
        x = m.R.uniform(-2.7, 2.7); drop = (1 - abs(x) / 2.9) ** .6 * (2.2 + .9 * math.sin(x * 2.3)); y = 4.75 - drop * m.R.random() ** 1.15; r = (.26 if not far else .46) * m.R.uniform(.8, 1.25); a = m.R.uniform(0, 6.28); z = -.10 - .22 * m.R.random() * min(1, (4.9 - y))
        p = [(x + r * math.cos(a + t), y + r * .8 * math.sin(a + t), z + (.10 if k % 2 else -.06)) for k, t in enumerate((0, 1.7, 3.2, 4.8))]; m.quad(*p, tint(C[i % 6], m.R.uniform(.85, 1.15)), .04, both=True)
    return m
@thing('mk_mint', 200, 0)
def mint(far): m = M(30); m.box(0, .35, 0, 2.0, .3, 1.1, WOOD); [m.lathe(q * .8, .32, 0, [(.01, 0), (.32, 0), (.32, .06), (.01, .06)], 10 if not far else 6, DARK, axis=(1, 0, 0)) for q in (-1, 1)]; [leaves(m, -.7 + .47 * (i % 4), .66, -.28 + .5 * (i // 4), .28, ('#4f8a3a', '#5f9a42')[i % 2], far, 5, sy=.7) for i in range(8)]; robe(m, 1.5, .2, 90, far, 4); return m
@thing('mk_band', 240, .6, [8, '#ffb060', .8, 1.0])
def band(far):      # drummers in white and red round a lamp, tassels on their caps
    m = M(31); m.box(0, 0, .2, 4.4, .03, 2.8, '#7a2a3a')
    for i, a in enumerate((-64, -32, 0, 32, 64)): x, z = math.sin(math.radians(a)) * 1.7, math.cos(math.radians(a)) * 1.3; person(m, x, z, -a, (WHITE, '#c8322a')[i % 2], WHITE, far, skirt=1, sit=i in (1, 3), skin=3, hat='#c8322a', arms='fwd' if i % 2 == 0 else 'up'); m.lathe(x * .86, .75 if i not in (1, 3) else .5, z - .42, [(.2, 0), (.22, .16), (.01, .165)], 9 if not far else 5, '#c98a4a')
    lantern(m, 0, .06, -.4, .2, .5, far); return m
@thing('mk_tale', 240, .4, [9, '#ffb060', .9, 1.0])
def tale(far):      # a storyteller in blue in the middle of his ring
    m = M(32); person(m, 0, 0, 10, '#2f4f9a', '#2f4f9a', far, skirt=1, skin=1, hat=WHITE, arms='up'); lantern(m, .8, .05, -.2, .2, .55, far); m.lathe(0, .02, 0, [(1.0, 0), (.01, .01)], 14, '#a8322a')
    for i in range(17): a = .5 + i * (5.3 / 16); q = 2.3 + .7 * (i % 2); (not far or i % 2) and person(m, math.sin(a) * q, -math.cos(a) * q * -1, math.degrees(math.pi - a) + 180, ROBES[(i * 5) % 8], ('#3a4048', ROBES[(i * 3) % 8])[i % 2], far, skirt=i % 2, sit=i % 2 == 0, skin=i, k=.72 if i % 5 == 0 else 1)
    return m
@thing('mk_water', 220, .7)
def waterman(far):      # the water seller: red, brass cups, the great fringed hat
    m = M(33)
    for x, z, a in ((-1.35, 0, 15), (1.35, .25, -20)):
        person(m, x, z, a, '#c8202a', '#c8202a', far, skirt=1, skin=1, arms='fwd'); m.lathe(x, 1.68, z, [(.62, 0), (.6, .04), (.2, .16), (.13, .5), (.01, .56)], 12 if not far else 7, '#d8a83a'); [m.ball(x + math.cos(i * tau / 10) * .62, 1.64, z + math.sin(i * tau / 10) * .62, .05, ('#c8202a', '#2f7a4a', YEL)[i % 3], 5) for i in scat(m, 10, far)]
        [m.lathe(x - .16 + .08 * i, 1.0 + .05 * (i % 2), z - .22, [(.05, 0), (.06, .06), (.01, .07)], 6, BRASS, .2, .8) for i in range(5)]; m.ball(x + .3, .95, z + .12, .24, '#5a3a24', 8, sy=1.3)
    return m
@thing('mk_tumble', 240, .7)
def tumble(far):      # six acrobats, three on two on one
    m = M(34)
    for x, y, i in ((-.62, 0, 0), (0, 0, 1), (.62, 0, 2), (-.31, 1.38, 3), (.31, 1.38, 4), (0, 2.76, 5)): person(m, x, 0, 0, ('#c8322a', '#2f7a4a')[i % 2], ('#2f7a4a', '#c8322a')[i % 2], far, y=y, skin=i, arms='up' if i == 5 else 'down')
    return m


# ---------------------------------------------------------------------------------------------------------------- the gates and the trades
@thing('mk_oranges', 260, 0)
def oranges(far): m = M(40); R = m.R; [m.box(x, 0, z, 1.1, .35, .8, tint(WOOD, R.uniform(.8, 1.2))) or heap(m, x, .33, z, .46, ('#f08a1e', '#f2b02a', '#e8761a')[(i + j) % 3], far, 30, .085) for i, x in enumerate((-2.4, -1.2, 0, 1.2, 2.4)) for j, z in enumerate((-.5, .5))]; robe(m, .6, 1.4, 180, far, 0); robe(m, -1.6, 1.5, 160, far, 2); return m
@thing('mk_flowers', 260, 0)
def flowers(far):
    m = M(41)
    for i in range(15 if not far else 8): x, z = -2.2 + 1.1 * (i % 5), -.6 + .62 * (i // 5); m.lathe(x, .16 * (i // 5), z, [(.16, 0), (.22, .42)], 8 if not far else 5, ('#5a8aa0', CLAY, '#c8c8c0')[i % 3]); leaves(m, x, .4 + .16 * (i // 5), z, .3, LEAF, far, 4); blooms(m, x, .66 + .16 * (i // 5), z, .3, (('#e0405a', '#f08aa0'), ('#f2c230', '#f0802a'), (WHITE, '#f0c8d8'), ('#a84ac0', '#d080e0'))[i % 4], 16, far)
    robe(m, 1.6, 1.4, 190, far, 7); return m
@thing('mk_doors', 260, 0)
def doors(far):      # old studded doors for sale, leaning in a row
    m = M(42)
    for i, (c, w) in enumerate((('#2f5a72', 1.1), ('#7a4a2a', 1.4), ('#2f6a4a', 1.0), ('#a8623a', 1.3), ('#6b3a2a', 1.1))):
        x = -2.7 + 1.35 * i; h = 2.3 + .25 * (i % 3); m.quad((x - w / 2, 0, 0), (x + w / 2, 0, 0), (x + w / 2, h, .45), (x - w / 2, h, .45), c, both=True); m.quad((x - w / 2, 0, .1), (x + w / 2, 0, .1), (x + w / 2, h, .55), (x - w / 2, h, .55), tint(c, .7), both=True)
        for j in range(4): y = .25 + j * (h - .5) / 3; m.quad((x - w * .42, y, .195 * y - .02), (x + w * .42, y, .195 * y - .02), (x + w * .42, y + .06, .195 * y - .01), (x - w * .42, y + .06, .195 * y - .01), BRASS, both=True)
    return m
@thing('mk_brass', 220, 0, [5, WARM, .5, 1.6])
def brass(far):
    m = M(43); m.box(0, 0, .3, 3.0, .7, 1.0, '#7a2a2a'); [m.lathe(-1.2 + .48 * i, .72, .1 + .35 * (i % 2), [(.1, 0), (.19, .12), (.12, .28), (.03, .34), (.04, .4)], 9 if not far else 5, BRASS, .15, .85) for i in range(6)]; [m.lathe(-1.3 + .87 * i, 1.75, .75, [(.01, 0), (.4, 0), (.42, .03)], 14 if not far else 7, '#e0b050', .15, .85, axis=(0, .15, -1)) for i in range(4)]; m.box(0, 1.25, .82, 3.6, .06, .06, WOOD); [m.rod((q * 1.7, 0, .82), (q * 1.7, 2.3, .82), .035, .035, 4, WOOD) for q in (-1, 1)]; robe(m, 0, 1.4, 180, far, 1); return m
@thing('mk_wallrugs', 330, 0)
def wallrugs(far):      # six metres of great carpets over a wall's edge
    m = M(44); C = ((RED, CREAM, '#2a3a5a'), ('#2a4a8a', SAF, CREAM), ('#c9672f', CREAM, '#5a2a2a'), ('#7a2a4a', '#e0b060', TURQ))
    for i, (a, b, c) in enumerate(C[:3]):
        x, h = -2.0 + 2.0 * i, 4.6 - .5 * (i % 2); m.box(x, 6.2 - h, 0, 1.8, h, .06, a); m.box(x, 6.2 - h - .15, 0, 1.8, .15, .03, CREAM)
        if not far: [m.box(x, 6.2 - h * t, -.04, 1.5, .16, .02, b) for t in (.1, .2, .82, .92)]; [m.quad((x, 6.2 - h * t - .5, -.045), (x + .55, 6.2 - h * t, -.045), (x, 6.2 - h * t + .5, -.045), (x - .55, 6.2 - h * t, -.045), c, both=True) or m.quad((x, 6.2 - h * t - .26, -.055), (x + .28, 6.2 - h * t, -.055), (x, 6.2 - h * t + .26, -.055), (x - .28, 6.2 - h * t, -.055), b, both=True) for t in (.38, .64)]
    return m
def vats(k):      # (low, so that the colours show from a saddle)
    def f(far):      # the tanners' vats: a honeycomb of clay rims brim-full of colour, a man at work in one
        m = M(45 + k); C = (('#e8b01e', '#f0c840', '#d8902a'), ('#b8301e', '#d8502a', '#8a1e1a'), ('#1f4f9a', '#e8e0d0', '#2f7a6a'))[k]; [m.box(0, 0, -2.7 + 1.75 * j + (.1 if j == 3 else 0), 9.6, .28 + .10 * j, 1.76 + (.2 if j == 3 else 0), '#c79678') for j in range(4)]; not far and [m.box(-4.2 + 1.2 * i, .04, -3.6, .5 + .3 * (i % 2), .22, .03, C[i % 3]) for i in range(8)]
        for j in range(4):
            for i in range(5 - j % 2): x, z = -3.7 + 1.85 * i + .92 * (j % 2), -2.7 + 1.75 * j; y = .28 + .10 * j; m.lathe(x, y - .02, z, [(.90, 0), (.90, .16), (.80, .17), (.79, .1)], 14 if not far else 7, '#c79a7e'); m.lathe(x, y + .13, z, [(.80, 0), (.01, .02)], 14 if not far else 7, C[(i * 2 + j) % 3], .22, .35)
        person(m, .1, -.9, 200, '#8a4a2a', '#3a3a40', far, y=.38, skin=1, arms='fwd'); k != 1 and person(m, -2.8, 2.55, 30, WHITE, '#5a4a3a', far, y=.58, skin=0, arms='fwd'); m.V[:] = [np.array([v[0], v[1] + max(0., (v[2] + 3.6) * .17), v[2]]) for v in m.V]; return m
    return f
for k in range(3): thing(f'mk_vats{k}', 330, 0)(vats(k))
@thing('mk_hides', 300, 0)
def hides(far):      # skins drying on poles
    m = M(48); [m.rod((x, 0, 0), (x, 3.2, 0), .05, .05, 4, WOOD) for x in (-3, 0, 3)]; [m.rod((-3.1, y, 0), (3.1, y, 0), .035, .035, 4, WOOD) for y in (1.75, 3.15)]
    for j, y in enumerate((3.15, 1.75)): [m.quad((-2.8 + .8 * i, y, -.04), (-2.12 + .8 * i, y, -.04), (-2.2 + .8 * i, y - 1.15, -.12), (-2.7 + .8 * i, y - 1.05, -.12), ('#e8b83a', '#c8502a', '#d89a5a', '#a8321e', '#e8d0a0', '#8a4a2a')[(i * 2 + j) % 6], both=True) for i in range(8)]
    return m
@thing('mk_wool', 330, 0)
def wool(far):      # skeins of dyed wool on lines, ten metres of colour
    m = M(49); [m.rod((x, 0, z), (x, 3.7, z), .06, .05, 4, WOOD) for x in (-5, 0, 5) for z in (0, 1.6)]; C = ('#d8202a', '#e8602a', '#f0b01e', '#f0d85a', '#3a9a4a', '#1f8a9a', '#1f4fb0', '#6a3aa8', '#c83a8a')
    for j, z in enumerate((0, 1.6)):
        m.rod((-5, 3.6, z), (5, 3.6, z), .02, .02, 3, DARK)
        for i in range(26 if not far else 13): n = 26 if not far else 13; x = -4.75 + 9.5 * i / (n - 1); c = C[int(i / n * 9 + j * 4) % 9]; m.lathe(x, 2.0 + .15 * (i % 3), z, [(.02, 0), (.15 if not far else .28, .2), (.12 if not far else .24, 1.1), (.04, 1.55)], 6 if not far else 4, tint(c, m.R.uniform(.9, 1.1)))
    robe(m, 1.2, -.9, 20, far, 2, arms='up'); return m
@thing('mk_kiln', 420, .5, [8, '#ff8a3a', .9, .8])
def kiln(far):      # a potter's kiln: a bottle of brick and mud, its mouth red
    m = M(50); s = 14 if not far else 7; m.lathe(0, 0, 0, [(2.3, 0), (2.35, 1.2), (2.0, 2.6), (1.2, 3.6), (.6, 4.2), (.55, 4.9), (.45, 4.85)], s, '#a5705a'); m.box(0, 0, -2.25, 1.5, 1.5, .5, '#a05a3a'); m.box(0, .1, -2.52, .95, 1.1, .04, '#ff8a2a', glow=1); [m.rod((2.6 + .2 * (i % 3), .12 + .2 * (i // 3), -1.4), (2.6 + .2 * (i % 3), .12 + .2 * (i // 3), .4), .09, .09, 5, '#7a5a3a') for i in range(6)]; robe(m, 1.5, -3.0, 40, far, 1, arms='fwd'); return m
@thing('mk_pots', 260, 0)
def pots(far):      # rows of raw and fired pots drying in the sun
    m = M(51)
    for j in range(5):
        for i in range(10 if not far else 5): x, z = -3.6 + .8 * i * (1 if not far else 2.2), -1.6 + .8 * j; c = ('#c87a4e', '#d89a6a', '#b5653a', '#e0b088', '#2f6f9a')[(j + (i // 3)) % 5]; m.lathe(x, 0, z, [((.15, 0), (.27, .25), (.22, .5), (.12, .58), (.16, .66)), ((.13, 0), (.22, .3), (.26, .4)), ((.2, 0), (.3, .12), (.1, .5), (.05, .6))][j % 3], 9 if not far else 5, c)
    return m
@thing('mk_potstack', 260, .6)
def potstack(far): m = M(52); [m.lathe((i - (3 - j) / 2) * .62, .56 * j, 0, [(.2, 0), (.3, .28), (.24, .52), (.27, .56)], 10 if not far else 6, ('#c87a4e', '#2f6f9a', '#d89a6a', SAF, '#2f7a5a')[(i * 2 + j) % 5], gloss=.25) for j in range(4) for i in range(4 - j)]; return m


# ---------------------------------------------------------------------------------------------------------------- gardens
@thing('mk_roses', 240, 0)
def roses(far): m = M(60); m.box(0, 0, 0, 5.8, .18, 1.9, '#c79a7a'); m.box(0, .1, 0, 5.5, .12, 1.6, '#6b4030'); [leaves(m, -2.3 + 1.15 * i, .18, .3 * (-1) ** i, .58, '#4a6a34', far, 7, sy=.75) or blooms(m, -2.3 + 1.15 * i, .48, .3 * (-1) ** i, .52, (('#e8506a', '#f090a0'), ('#d8283a', '#e85a4a'), ('#f6e6d8', '#f0b8b0'))[i % 3], 20, far) for i in range(5)]; return m
@thing('mk_hedge', 240, 0)
def hedge(far):
    m = M(61); m.box(0, 0, 0, 3.95, .72, .72, '#3a5a2c'); R = m.R
    for i in range(130 if not far else 26): t = R.random(); x = R.uniform(-1.97, 1.97); y, z, n = ((.74, R.uniform(-.36, .36), (0, 1, 0)), (R.uniform(.05, .72), -.38, (0, .3, -1)), (R.uniform(.05, .72), .38, (0, .3, 1)))[int(t * 3) % 3]; w = .11 if not far else .22; c = rgb(tint('#4a6e36', R.uniform(.75, 1.3))); u = (w, 0, 0); v = (0, 0, w) if n[1] == 1 else (0, w, 0); m.add([(x - w, y, z), (x, y + v[1], z + v[2]), (x + w, y, z), (x, y - v[1], z - v[2])], [n] * 4, c, [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])
    return m
@thing('mk_rill', 260, 0)
def rill(far): m = M(62); m.box(0, 0, 0, 6.02, .16, 1.7, '#c99a7c'); [m.box(-2.85 + .38 * i, .161, q * .62, .34, .012, .3, (TURQ, WHITE, DEEP)[i % 3], gloss=.6) for i in range(16) for q in (-1, 1)] if not far else [m.box(0, .161, q * .62, 6, .012, .3, TURQ) for q in (-1, 1)]; m.box(0, .15, 0, 6.02, .02, .8, '#2f7a86', .06, 0, 1); [m.lathe(x, .16, 0, [(.03, 0), (.02, .5), (.10, .56), (.03, .3), (.12, .05)], 6, '#dff0f0', .12) for x in (-1.5, 1.5)]; return m
@thing('mk_basin', 330, 0, [6, '#ffe0b0', .5, .8])
def basin(far):      # a star of eight points in glazed tile, three bowls, falling water
    m = M(63); s = 16
    for q, h, c in ((3.3, .55, '#c99a7c'), (3.05, .60, TURQ)): pr = [(q * (1 if i % 2 == 0 else .84)) for i in range(s)]; pts = [(math.cos(i / s * tau) * pr[i], math.sin(i / s * tau) * pr[i]) for i in range(s)]; [m.quad((*pts[i][:1], 0, pts[i][1]), (pts[(i + 1) % s][0], 0, pts[(i + 1) % s][1]), (pts[(i + 1) % s][0], h, pts[(i + 1) % s][1]), (pts[i][0], h, pts[i][1]), c, 0, .4, both=True) for i in range(s)]; [m.quad((0, h, 0), (pts[i][0], h, pts[i][1]), (pts[(i + 1) % s][0], h, pts[(i + 1) % s][1]), (pts[(i + 1) % s][0], h, pts[(i + 1) % s][1]), c if q > 3.2 else '#2f8a94', 0, .5, both=True) for i in range(s)]
    m.lathe(0, .6, 0, [(.4, 0), (.24, .5), (.2, 1.0), (1.35, 1.35), (1.4, 1.42), (.2, 1.4), (.16, 2.0), (.7, 2.25), (.73, 2.3), (.05, 2.3)], 14 if not far else 7, WHITE, .05, .3); m.lathe(0, 2.9, 0, [(.04, 0), (.05, .7), (.22, .82), (.5, .5), (.68, 0)], 10 if not far else 6, '#e6f4f4', .18); [m.rod((math.cos(a) * 1.38, 1.98, math.sin(a) * 1.38), (math.cos(a) * 1.75, .62, math.sin(a) * 1.75), .03, .05, 3, '#e6f4f4') for a in np.arange(0, 6.28, .52 if not far else 1.05)]; return m
@thing('mk_bench', 160, .8)
def bench(far): m = M(64); m.box(0, 0, 0, 2.2, .44, .55, '#c99a7c'); m.box(0, .44, 0, 2.3, .06, .62, CREAM); m.box(0, .5, .26, 2.3, .5, .12, '#c99a7c'); [m.box(-1.0 + .25 * i, .1, -.281, .2, .24, .012, (TURQ, WHITE, SAF, COB)[i % 4], gloss=.5) for i in range(9)] if not far else None; return m
@thing('mk_tub', 240, .7)
def tub(far): m = M(65); pot(m, 0, 0, .46, .7, far, '#c87a4e'); m.rod((0, .6, 0), (0, 1.7, 0), .06, .05, 5, '#6b4a30'); leaves(m, 0, 1.9, 0, .78, '#3f6a30', far, 10); [m.ball(math.cos(i * 2.4) * .68, 2.0 + .5 * math.sin(i * 1.7), math.sin(i * 2.4) * .68, .075, '#f08a1e', 5, .06) for i in scat(m, 12, far)]; return m
def column(m, x, z, h, r, far, arms=0, col='#4f7a4a'):
    s = 9 if not far else 5; m.lathe(x, 0, z, [(r * .9, 0), (r, h * .5), (r * .9, h * .9), (r * .5, h), (.01, h + r * .3)], s, col)
    for i in range(s if not far else 0): a = i / s * tau; m.rod((x + math.cos(a) * r * .98, .05, z + math.sin(a) * r * .98), (x + math.cos(a) * r * .9, h * .92, z + math.sin(a) * r * .9), r * .12, r * .1, 3, tint(col, 1.3))
    for i in range(arms): a = i * 2.6 + .4; y = h * (.42 + .16 * i); e = (x + math.cos(a) * r * 2.8, y + .25, z + math.sin(a) * r * 2.8); m.rod((x, y, z), e, r * .62, r * .62, 7 if not far else 4, col); m.lathe(*e, [(r * .62, -.1), (r * .66, h * .22), (r * .3, h * .34), (.01, h * .36)], 7 if not far else 4, col)
def barrelc(m, x, z, r, far): s = 12 if not far else 6; m.lathe(x, 0, z, [(r * .7, 0), (r, r * .7), (r * .86, r * 1.3), (r * .3, r * 1.55), (.01, r * 1.5)], s, '#6a8a4a'); [m.rod((x + math.cos(i / s * tau) * r * .72, .1, z + math.sin(i / s * tau) * r * .72), (x + math.cos(i / s * tau) * r * .4, r * 1.52, z + math.sin(i / s * tau) * r * .4), .02, .02, 3, '#e0d080') for i in range(s if not far else 0)]
@thing('mk_cactus0', 330, 0)
def cactus0(far): m = M(66); [column(m, x, z, h, .24, far, a) for x, z, h, a in ((-1.4, .3, 5.2, 2), (-.4, .8, 3.6, 0), (.7, .1, 6.0, 1), (1.7, .7, 4.2, 2))]; [barrelc(m, x, z, r, far) for x, z, r in ((-1.9, -.9, .42), (-.7, -.8, .55), (.5, -1.0, .38), (1.5, -.7, .5))]; m.box(0, -.05, 0, 5.4, .16, 3.0, '#c8684a'); return m
@thing('mk_cactus1', 300, 0)
def cactus1(far):      # prickly pears: a stem in the ground, each flat pad growing out of the rim of the one below, red fruit
    m = M(67); R = m.R
    def pad(x, y, z, r, a, lean, left):      # x, y, z: where it grows from; a: which way its face looks; lean: how far it leans in its own plane
        cx, cy = x + math.cos(a) * math.sin(lean) * r * .92, y + math.cos(lean) * r * .92; cz = z - math.sin(a) * math.sin(lean) * r * .92
        m.lathe(cx, cy, cz, [(.01, -.07), (r * .8, -.05), (r, 0), (r * .8, .05), (.01, .07)], 10 if not far else 6, tint('#5f8a50', R.uniform(.85, 1.15)), axis=(math.sin(a), 0, math.cos(a)))
        if not left: [m.ball(cx + math.cos(a) * math.sin(b) * r, cy + math.cos(b) * r, cz - math.sin(a) * math.sin(b) * r, .055, '#d8304a', 5) for b in ((-.5, .1, .6) if not far else (0,))]; return
        for q in (-1, 1): b = lean * .5 + q * R.uniform(.45, .75); pad(cx + math.cos(a) * math.sin(b) * r * .9, cy + math.cos(b) * r * .9, cz - math.sin(a) * math.sin(b) * r * .9, r * .84, a + R.uniform(-.3, .3), b, left - 1)
    for x, z in ((-1.3, 0), (.2, .5), (1.4, -.1)): a = R.uniform(-.6, .6); m.lathe(x, -.1, z, [(.16, 0), (.12, .3)], 6, '#6f7a4a'); pad(x, .1, z, .42, a, R.uniform(-.2, .2), 2 if not far else 1)
    return m
@thing('mk_agave', 220, 0)
def agave(far):
    m = M(68)
    for x, z, r in ((0, 0, 1.0), (1.5, .5, .7), (-1.4, .4, .8)):
        n = 18 if not far else 9
        for i in range(n): a = i * 2.39996; e = .25 + 1.0 * i / n; d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); u = np.array([-math.sin(a), 0, math.cos(a)]) * r * .11; b = np.array([x, .1, z]); c = rgb(tint('#7a9a80', .85 + .3 * (i % 3) / 2)); m.add([b - u * .7, b + d * r * .5 - u, b + d * r, b + d * r * .5 + u, b + u * .7], [d * .2 + [0, 1, 0]] * 5, c, [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 2, 1, 0, 3, 2, 0, 4, 3])
    return m
@thing('mk_bamboo', 330, 0)
def bamboo(far):
    m = M(69); R = m.R
    for i in range(16 if not far else 8):
        x, z = R.uniform(-1.9, 1.9), R.uniform(-.8, .8); h = R.uniform(5.5, 8.5); t = (x + R.uniform(-.7, .7), h, z + R.uniform(-.5, .5)); m.rod((x, 0, z), t, .055, .03, 5 if not far else 3, ('#7a9a3a', '#9aa84a', '#5f8a3a')[i % 3])
        for j in range(20 if not far else 6): q = .3 + .7 * j / (20 if not far else 6); c = np.array([x + (t[0] - x) * q, h * q, z + (t[2] - z) * q]); a = R.uniform(0, 6.28); d = np.array([math.cos(a), -.35, math.sin(a)]) * (.75 if not far else 1.3); w = np.array([-math.sin(a), 0, math.cos(a)]) * (.09 if not far else .2); m.quad(c, c + d * .5 + w, c + d, c + d * .5 - w, tint('#6f9a3e', R.uniform(.75, 1.25)), both=True)
    return m
@thing('mk_lily', 330, 0)
def lily(far): m = M(70); m.box(0, 0, 0, 8.2, .42, 4.2, COB); m.box(0, .40, 0, 7.6, .04, 3.6, '#2f6a6a', gloss=1); [m.lathe(-3.2 + .74 * (i % 9) + .2 * (i // 9 % 2), .445, -1.3 + .85 * (i // 9) + .16 * (i % 3), [(.30, 0), (.01, .012)], 9 if not far else 5, ('#4f8a3a', '#6a9a42')[i % 2]) for i in scat(m, 32, far)]; [m.ball(-2.8 + 1.0 * i, .55, -1.0 + .55 * (i % 4), .13, ('#f6c8d8', WHITE)[i % 2], 7, .05) for i in scat(m, 7, far)]; [pot(m, x, z, .3, .5, far, YEL) for x in (-4.4, 4.4) for z in (-1.8, 1.8)]; return m
@thing('mk_bluepots', 220, 0)
def bluepots(far): m = M(71); [pot(m, x, z, r, h, far, c) or leaves(m, x, h - .05, z, r * 1.25, ('#4f8a4a', '#6a9a4a')[i % 2], far, 6, sy=1.1, dark=.5) for i, (x, z, r, h, c) in enumerate(((-1.5, 0, .38, .6, YEL), (-.5, .3, .3, .5, COB), (.4, -.1, .42, .7, '#e88a2a'), (1.4, .2, .34, .55, YEL)))]; return m
@thing('mk_olivebank', 300, 0)
def olivebank(far): m = M(72); R = m.R; m.lathe(0, -.1, 0, [(1.7, 0), (1.55, .32), (1.3, .34), (1.2, .16), (.01, .15)], 14 if not far else 7, '#a86a4a'); m.lathe(0, .06, 0, [(1.25, 0), (.01, .012)], 10, '#6b4a38'); return m


# ---------------------------------------------------------------------------------------------------------------- on the road's edge, and the finds
@thing('mk_cart', 260, .7)
def cart(far):      # a grey donkey in his shafts, a load of mint and melons, the driver on the edge
    m = M(80); C = '#8f8478'; m.lathe(0, .82, -1.0, [(.05, 0), (.27, .1), (.30, .5), (.26, 1.0), (.05, 1.15)], 9 if not far else 5, C, axis=(0, 0, -1)); m.rod((0, 1.0, -2.0), (0, 1.42, -2.35), .15, .1, 6, C); m.lathe(0, 1.5, -2.25, [(.03, 0), (.12, .08), (.09, .38), (.03, .44)], 7, C, axis=(0, -.5, -1)); [m.rod((q * .06, 1.52, -2.25), (q * .13, 1.86, -2.2), .035, .01, 4, C) for q in (-1, 1)]; [m.rod((q * .15, .75, z), (q * .15, 0, z), .06, .045, 5, C) for q in (-1, 1) for z in (-1.2, -1.95)]
    [m.rod((q * .42, .78, -2.0), (q * .42, .78, .1), .03, .03, 4, WOOD) for q in (-1, 1)]; m.box(0, .72, .95, 1.3, .1, 1.9, WOOD); [m.box(q * .65, .8, .95, .05, .3, 1.9, '#2f7a5a') for q in (-1, 1)]; [m.lathe(q * .72, .52, .95, [(.01, 0), (.5, 0), (.5, .08), (.01, .08)], 12 if not far else 7, DARK, axis=(1, 0, 0)) for q in (-1, 1)]; [heap(m, -.3 + .6 * (i % 2), .82, .6 + .6 * (i // 2), .38, ('#5f9a42', '#d8b02a')[i % 2], far, 14, .11) for i in range(4)]; robe(m, .1, .05, 0, far, 1, sit=1, y=.42, arms='fwd'); return m
@thing('mk_moped', 200, .7)
def moped(far):      # a red step-through: frame, fork, leg shield, long seat, a rack with a basket
    m = M(81); S = 12 if not far else 6; R_, G = '#a8322a', '#9a9d9c'
    for z in (-.66, .58): m.lathe(-.045, .3, z, [(.17, 0), (.30, 0), (.30, .09), (.17, .09), (.17, 0)], S, DARK, axis=(1, 0, 0)); m.lathe(-.03, .3, z, [(.01, 0), (.18, 0), (.18, .06), (.01, .06)], S, G, axis=(1, 0, 0))
    for q in (-1, 1): m.rod((q * .07, .3, -.66), (q * .06, .98, -.42), .028, .028, 5, G); m.rod((q * .1, .3, .58), (q * .1, .7, .5), .025, .025, 4, G); m.rod((q * .08, .34, .58), (q * .08, .36, .05), .03, .03, 4, G)
    m.rod((0, .95, -.44), (0, .38, -.12), .075, .085, 6, R_); m.rod((0, .38, -.14), (0, .42, .3), .085, .1, 6, R_); m.box(0, .3, .1, .22, .22, .3, G); m.box(0, .46, .33, .26, .26, .62, R_, gloss=.6); m.box(0, .72, .3, .25, .1, .78, '#1f1a18'); m.box(0, .4, -.3, .42, .46, .035, R_, gloss=.6); m.box(0, .62, -.66, .13, .035, .4, R_)
    m.rod((-.33, 1.06, -.36), (.33, 1.06, -.36), .022, .022, 4, DARK); m.lathe(0, .93, -.5, [(.09, 0), (.1, .07), (.01, .1)], 8, '#e8e0c8', gloss=.5, axis=(0, 0, -1)); m.box(0, .8, .78, .34, .24, .3, '#b98a50'); return m
@thing('mk_tent', 900, 0, [13, WARM, .9, 2.6])
def tent(far):      # a white feast tent with dark blue shapes along its skirt, rugs and cushions in it
    m = M(82); W, D, h = 9., 6., 2.5; m.box(0, 0, 0, W - .4, .04, D - .4, '#8a2f2a')
    for a, b in (((-W / 2, -D / 2), (W / 2, -D / 2)), ((W / 2, -D / 2), (W / 2, D / 2)), ((W / 2, D / 2), (-W / 2, D / 2)), ((-W / 2, D / 2), (-W / 2, -D / 2))): m.quad((a[0], h, a[1]), (b[0], h, b[1]), (np.sign(b[0]) * 1.6, 4.6, 0), (np.sign(a[0]) * 1.6, 4.6, 0), WHITE, .22, both=True); m.quad((a[0], h - .55, a[1]), (b[0], h - .55, b[1]), (b[0], h, b[1]), (a[0], h, a[1]), WHITE, .16, both=True)
    m.quad((-W / 2, 0, D / 2), (W / 2, 0, D / 2), (W / 2, h, D / 2), (-W / 2, h, D / 2), '#f0e2c8', .3, both=True); [m.quad((q * W / 2, 0, -D / 2 + 2), (q * W / 2, 0, D / 2), (q * W / 2, h, D / 2), (q * W / 2, h, -D / 2 + 2), '#f0e2c8', .25, both=True) for q in (-1, 1)]
    for i in range(12): x = -W / 2 + .4 + i * .74; m.quad((x, h - .5, -D / 2 - .02), (x + .26, h - .22, -D / 2 - .02), (x, h - .02, -D / 2 - .02), (x - .26, h - .22, -D / 2 - .02), '#1f2f5a', both=True)
    [m.rod((x, 0, -D / 2), (x, h, -D / 2), .05, .05, 5, SAF) for x in (-W / 2, -1.5, 1.5, W / 2)]; [m.box(-3.4 + 1.35 * i, .04, 1.9, 1.2, .4, .8, (RED, SAF, TURQ, '#7a2a4a')[i % 4]) for i in range(6)]; m.lathe(0, .3, 0, [(.02, 0), (.6, 0), (.6, .05), (.01, .06)], 12, BRASS, .2, .8); lantern(m, 0, 2.7, 0, .3, .8, far); [robe(m, x, 1.6, 0, far, i, sit=1) for i, x in enumerate((-2.4, -1.0, 1.4))]; return m
@thing('mk_goal', 300, 0)
def goal(far):
    m = M(83); [m.rod((q * 2.6, 0, 0), (q * 2.6, 2.5, 0), .08, .08, 5, WHITE) for q in (-1, 1)]; m.rod((-2.6, 2.5, 0), (2.6, 2.5, 0), .08, .08, 5, WHITE); N = '#cfc6b4'
    if not far: [m.rod((-2.6 + .52 * i, 2.5, 0), (-2.6 + .52 * i, 0, 1.4), .014, .014, 3, N) for i in range(11)]; [m.rod((-2.6, 2.5 - .42 * i, .235 * i), (2.6, 2.5 - .42 * i, .235 * i), .014, .014, 3, N) for i in range(1, 6)]
    m.ball(.4, .16, -2.6, .16, WHITE, 8); return m
@thing('mk_pitch', 420, 0)
def pitch(far):      # beaten earth and chalk, 60 m by 28; it follows the ground, which rises 22 cm away from the road (the road is on the −z side)
    m = M(90); y = lambda z: (.0 if z < -2 else .11 * (z + 2) / 4 if z < 2 else .11 + .11 * (z - 2) / 4 if z < 6 else .22); Z = [-14, -2, 2, 6, 14]
    for a, b in zip(Z, Z[1:]): m.quad((-30, y(a), a), (-30, y(b), b), (30, y(b), b), (30, y(a), a), '#c99467', both=True)
    def line(x0, z0, x1, z1, w=.16):
        n = max(1, int(abs(z1 - z0) / 2)); P = [(x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n) for k in range(n + 1)]; L = math.hypot(x1 - x0, z1 - z0); u, v = -(z1 - z0) / L * w, (x1 - x0) / L * w
        for (a, b), (c, d) in zip(P, P[1:]): m.quad((a - u, y(b) + .035, b - v), (a + u, y(b) + .035, b + v), (c + u, y(d) + .035, d + v), (c - u, y(d) + .035, d - v), '#f6efe0', .06, both=True)
    line(-29, -13, 29, -13); line(-29, 13, 29, 13); line(0, -13, 0, 13)
    for q in (-1, 1): line(q * 29, -13, q * 29, 13); line(q * 29, -6, q * 21, -6); line(q * 29, 6, q * 21, 6); line(q * 21, -6, q * 21, 6)
    C = [(5 * math.cos(i / 20 * tau), 5 * math.sin(i / 20 * tau)) for i in range(21)]; [line(*a, *b) for a, b in zip(C, C[1:])]; return m
@thing('mk_noria', 700, 0)
def noria(far):      # a great wooden water wheel, turning about its z axis: 12 m across, buckets on its rim
    m = M(91); n = 24 if not far else 12; r = 6.; W_ = '#7a5236'; p = lambda q, a, z: (q * math.cos(a), q * math.sin(a), z)
    for i in range(n):
        a, b = i / n * tau, (i + 1) / n * tau
        for z in (-.55, .55): m.rod(p(r, a, z), p(r, b, z), .13, .13, 4, W_); m.rod(p(r * .62, a, z), p(r * .62, b, z), .07, .07, 3, W_)
        if i % 2 == 0: [m.rod(p(.3, a, z), p(r, a, z), .10, .08, 4, tint(W_, .9)) for z in (-.55, .55)]
        m.rod(p(r, a, -.55), p(r, a, .55), .07, .07, 3, W_); c = p(r + .1, a, 0); m.box(c[0], c[1] - .25, 0, .42, .5, .95, '#a8693e')
    m.lathe(0, 0, -.9, [(.02, 0), (.42, .05), (.42, 1.75), (.02, 1.8)], 10, '#5a3a26', axis=(0, 0, 1)); return m
@thing('mk_noriabase', 700, 0, [16, WARM, .8, 5])
def noriabase(far):      # its piers, its basin, and an aqueduct of four arches that carries the water off to the gardens (to +x)
    m = M(92); C = '#c98564'; [m.box(0, -.5, q * 1.7, 2.2, 7.3, 1.1, C) for q in (-1, 1)]; [m.box(0, 6.8, q * 1.7, 2.6, .3, 1.4, CREAM) for q in (-1, 1)]
    for a in ((0, -4.2, 17, .5), (0, 4.2, 17, .5)): m.box(a[0], -.3, a[1], a[2], 1.15, a[3], '#d9a486')
    for q in (-1, 1): m.box(q * 8.4, -.3, 0, .5, 1.15, 8.6, '#d9a486')
    m.quad((-8.2, .6, -4), (-8.2, .6, 4), (8.2, .6, 4), (8.2, .6, -4), '#4aa6b0', .12, .9, both=True); m.quad((5.4, 10.4, -.5), (5.4, 10.4, .5), (6.2, 12.2, .4), (6.2, 12.2, -.4), '#cfeaf0', .3, both=True)
    for i in range(5): m.box(8.4 + 5.2 * i, -.5, 0, 1.4, 9.6, 1.5, C)
    for i in range(4):
        x0, x1 = 9.1 + 5.2 * i, 12.9 + 5.2 * i; n = 8 if not far else 4; A = [((x0 + x1) / 2 + 1.9 * math.cos(math.pi * k / n), 6.6 + 1.9 * math.sin(math.pi * k / n)) for k in range(n + 1)]
        for z in (-.75, .75): [m.quad((a[0], a[1], z), (b[0], b[1], z), (b[0], 9.1, z), (a[0], 9.1, z), C, both=True) for a, b in zip(A, A[1:])]
        [m.quad((a[0], a[1], -.75), (b[0], b[1], -.75), (b[0], b[1], .75), (a[0], a[1], .75), tint(C, .85), both=True) for a, b in zip(A, A[1:])]
    m.box(17.5, 9.1, 0, 21.5, .5, 1.9, CREAM); [m.box(17.5, 9.6, q * .8, 21.5, .5, .25, CREAM) for q in (-1, 1)]
    [leaves(m, -8 + 2.7 * i, 0, -4.9, .5, ('#4f8a3a', '#5f9a42')[i % 2], far, 7) for i in range(7)]; return m
@thing('mk_builders', 520, 0, [13, WARM, .5, 3])
def builders(far):      # men mending the rampart: 18 m of poles and planks up its face, fresh pale clay, ladders, a heap of red earth
    m = M(93); X = np.linspace(-9, 9, 7); P_ = '#9a7248'
    m.box(0, 0, 1.55, 17, 7.4, .1, '#e0a07a'); m.box(-3, 7.4, 1.55, 9, .7, .1, '#e8b08c')
    for x in X: m.rod((x, 0, -.5), (x + .1, 8.6, -.5), .075, .06, 5, P_); [m.rod((x, h, -.9), (x, h, 1.5), .05, .05, 4, P_) for h in (2.3, 4.6, 6.9)]
    for h in (2.3, 4.6, 6.9): m.rod((-9.5, h - .1, -.5), (9.5, h - .1, -.5), .06, .06, 4, P_); m.box(0, h, .45, 18.6, .09, 1.6, '#b98a5a'); m.rod((-9.5, h + 1.0, -.5), (9.5, h + 1.0, -.5), .045, .045, 4, P_)
    if not far: [m.rod((X[i], h, -.52), (X[i + 1], h + 2.3, -.52), .04, .04, 3, P_) for i, h in ((0, 0), (5, 0), (1, 2.3), (4, 2.3), (2, 4.6))]
    for x, h in ((-6, 0), (2.4, 2.3), (-1.6, 4.6)): [m.rod((x + q * .25, h, -1.35), (x + q * .25, h + 2.9, -.62), .04, .04, 4, WOOD) for q in (-1, 1)]; [m.rod((x - .25, h + .35 * k, -1.35 + .09 * k), (x + .25, h + .35 * k, -1.35 + .09 * k), .03, .03, 3, WOOD) for k in range(1, 8)]
    for x, h, k in ((-7, 6.99, 0), (-3.2, 6.99, 1), (3.4, 4.69, 3), (6.6, 4.69, 0), (-5.2, 2.39, 5), (.6, 2.39, 1), (7.4, 2.39, 4)): person(m, x, .5, 180, ('#c8402a', '#e0b030', '#3a6aa0', '#e8e0d0', '#5a8a4a', '#d8803a')[k], '#4a4038', far, y=h, skin=k, hat=(CREAM, WHITE, RED)[k % 3], arms='up' if k % 2 else 'fwd')
    heap_ = [(1.9, 0), (1.5, .55), (.7, 1.05), (.02, 1.25)]; m.lathe(5.6, 0, -2.6, heap_, 12 if not far else 6, '#b85a34'); m.lathe(-1.5, 0, -2.7, [(1.2, 0), (.8, .5), (.02, .75)], 10 if not far else 6, '#d9b48a'); person(m, 3.4, -2.6, 250, '#e8e0d0', '#4a5a6a', far, skin=1, arms='fwd'); person(m, .4, -2.7, 90, '#c8402a', '#4a4038', far, skin=2, arms='fwd')
    [m.lathe(x, 0, -2.2, [(.2, 0), (.32, .3), (.26, .3)], 8, '#d8a860') for x in (-4.4, -3.7, 7.8)]; return m
@thing('mk_parapet', 420, 0)
def parapet(far): m = M(84); m.box(0, -2.2, 0, 5.05, 3.15, .5, '#c0805f'); m.box(0, .95, 0, 5.05, .16, .68, '#e0bd9c'); [m.box(-1.6 + 1.6 * i, .25, -.26, .8, .45, .04, '#9a5a40') for i in range(3)]; return m
@thing('mk_cat', 200, 0)
def cat(far):      # asleep no longer: a ginger cat upright among the cones
    m = M(85); m.box(0, 0, .2, 2.6, .7, 1.1, '#8a5a36'); [m.lathe(x, .7, z, [(.24, 0), (.01, .5)], 10 if not far else 6, c) for x, z, c in ((-1.0, 0, '#c8401e'), (-.45, .3, '#e0962a'), (.5, .3, '#d9b82a'), (1.05, 0, '#7a2a22'), (1.0, .5, '#7a8a3a'), (-1.0, .5, '#8a5a2a'))]
    C = '#d8842e'; m.lathe(.02, .7, 0, [(.17, 0), (.19, .14), (.13, .36), (.09, .46)], 9, C); m.ball(.02, 1.26, -.06, .13, C, 9); [m.lathe(.02 + q * .075, 1.34, -.05, [(.045, 0), (.001, .10)], 4, C) for q in (-1, 1)]; [m.ball(.02 + q * .05, 1.28, -.175, .02, '#e8f07a', 5, .5) for q in (-1, 1)]; [m.rod((.02 + q * .07, .7, -.13), (.02 + q * .06, .95, -.1), .035, .04, 5, tint(C, 1.15)) for q in (-1, 1)]; m.rod((.16, .74, .1), (.36, .82, -.1), .035, .025, 5, C); return m
@thing('mk_wallend', 520, 0)
def wallend(far): m = M(94); C = '#b9725a'; m.box(0, -.4, .4, 5.4, 4.9, .8, C); m.box(0, -.4, -.02, 5.4, 1.5, .1, '#a8604a'); [m.box(-2.3 + .92 * i, 4.5, .4, .5, .55, .6, C) for i in range(6)]; return m      # five metres of garden wall, to close a gap
@thing('mk_nest', 420, 0)
def nest(far):
    m = M(86); [m.rod((math.cos(a) * .7, .1 + .05 * (i % 4), math.sin(a) * .7), (math.cos(a + .9) * .75, .16 + .05 * (i % 5), math.sin(a + .9) * .75), .04, .03, 3, '#6b5640') for i, a in enumerate(np.linspace(0, 12.5, 26 if not far else 10))]; m.lathe(0, -.9, 0, [(.35, 0), (.62, .5), (.84, .9), (.88, 1.2), (.62, 1.18), (.02, 1.12)], 12 if not far else 7, '#7a6248')
    for x, q in ((-.2, 1), (.35, -1)): m.rod((x, .3, 0), (x, .95, 0), .02, .02, 3, '#d8502a'); m.lathe(x, 1.0, .22 * q, [(.02, 0), (.17, .14), (.18, .36), (.03, .62)], 7, WHITE, axis=(0, .25, -q)); m.rod((x, 1.12, .3 * q), (x, 1.02, .52 * q), .13, .02, 5, DARK); m.rod((x, 1.2, -.24 * q), (x, 1.62, -.42 * q), .06, .045, 5, WHITE); m.ball(x, 1.68, -.46 * q, .08, WHITE, 6); m.rod((x, 1.68, -.5 * q), (x, 1.62, -.88 * q), .03, .006, 4, '#d8502a')
    return m
@thing('mk_carpetline', 330, 0)
def carpetline(far):      # over the lane from roof to roof, 12 m: three carpets on a line, one lifted by the wind
    m = M(87); y = lambda x: 6.6 - .5 * (1 - (x / 6) ** 2); [m.rod((a, y(a), 0), (b, y(b), 0), .014, .014, 3, DARK) for a, b in zip(np.linspace(-6, 6, 9)[:-1], np.linspace(-6, 6, 9)[1:])]
    for x, c, d, lift in ((-3.0, RED, CREAM, .1), (.2, '#2a4a8a', SAF, 1.0), (3.2, '#c9672f', CREAM, .25)):
        for i in range(5): t0, t1 = i / 5, (i + 1) / 5; p = lambda t: (y(x) - 1.5 * t * (1 - lift * t * .75), 1.5 * lift * t * t + .12 * lift * math.sin(t * 7)); a, b = p(t0), p(t1); m.quad((x - .8, a[0], a[1]), (x + .8, a[0], a[1]), (x + .8, b[0], b[1]), (x - .8, b[0], b[1]), d if i in (0, 4) else c, both=True); i == 2 and m.quad((x, a[0], a[1] - .02), (x + .4, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .02), (x, b[0], b[1] - .02), (x - .4, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - .02), d, both=True)
    return m


def taken(name, d):      # one of the older Moroccan kit's models (models/maghreb/marrakech.json), into the batch
    out = []
    for k in ('', '-lod1'):
        a = d['assets'].get(name + k) or d['assets'][name]; u = lambda q, t: np.frombuffer(base64.b64decode(a[q]), t); p = u('position', np.int16).reshape(-1, 3) / d['positionScale']; n = u('normal', np.int8).reshape(len(p), -1)[:, :3]; c = u('color', np.uint8).reshape(len(p), -1)[:, :3]
        i = np.arange(len(p)) if not a.get('index') else u('index', np.uint32 if len(base64.b64decode(a['index'])) // 4 == a['triangles'] * 3 else np.uint16); p, n, c = p[i], n[i], c[i]
        g = np.round(np.c_[p * 50, n / 32, c]).astype(int); _, f, inv = np.unique(g, axis=0, return_index=True, return_inverse=True); m = M(1); m.V = list(p[f]); m.N = list(n[f] / 127.); m.C = list(c[f].astype(float)); m.K = [(0, 0, 0, 0)] * len(f); m.I = list(np.ravel(inv)); out.append(m.pack())
    return out


def main():
    from pack_kit import pack
    T = json.load(open(P('models/nippon/tokyo-street.json'))); D = json.load(open(P('models/maghreb/marrakech.json'))); K = {}
    for n, f in EXTRA.items(): K[n] = two(f)
    for n, r in (('caleche', 260), ('kar', 230), ('taxi', 230), ('marabout', 420), ('mosque', 900)): K['mk_' + n] = taken('ma_' + n, D); REACH['mk_' + n] = r; FOOT['mk_' + n] = .8 if n in ('caleche', 'kar', 'taxi') else 0
    d = {'format': T['format'], 'note': 'Marrakech: tools/marrakech/kit.py', 'sheet': T['sheet'], 'assets': K, 'glow': GLOW, 'reach': REACH, 'foot': FOOT}; f = P('models/marrakech/street.json'); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); pack(f); print({n: [len(base64.b64decode(q['j' if 'j' in q else 'i'])) // 6 for q in L] for n, L in K.items()})


if __name__ == '__main__': main()
