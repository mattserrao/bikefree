#!/usr/bin/env python3
"""[madrid treatment, 24 Dec 2026] What one rides towards in Madrid, a street kit (format and helpers: tools/pittsburgh_kit.py, tools/paris/champs_kit.py, tools/london/kit.py; placed by tools/madrid/sights.py). All look out along −z, y 0 the ground.
  mm_palacio the white palace behind the fountain, larger than life · mm_cibeles the goddess, her chariot and two lions on their rock in a round basin · mm_neptuno the sea god's · mm_colon a column in a pool · mm_museo the museum's long front, mm_biblioteca the library with its steps ·
  mm_estacion the station's hall of iron and glass · mm_glorieta the monument in its garden · mm_proa the round-fronted tower at Callao, mm_cine a domed cinema, mm_ladrillo a brick tower · mm_verde the wall of plants · mm_invernadero the garden's glasshouse
Everything carries its own evening light ("glow"), which follows the evening (cityBlocks.live). The water that moves is toolbox/effects/fountain-jets.js; words are toolbox/city/sign-wave.js. No sculptor's work here is copied: figures are our own and plain.
  python3 tools/madrid/sights_kit.py      → models/madrid/sights.json"""
import base64, gzip, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import london.kit as L
from london.kit import LITW, M, P, face, flood, keep, lx, pane, pinnacle, pyramid, rgb, turn
from paris.champs_kit import archface, archring, fig, flagcloth, light
for d in (L.ASSETS, L.REACH, L.FOOT, L.GLOW): d.clear()
W0, W1, W2, SH = '#dacdb2', '#cabc9e', '#b0a183', '#8c7e66'; LEAD, GILT, IRON, GLASS, BRICK, BRICK2, GRAN = '#59636b', '#d9a83e', '#22282b', '#2c3a42', '#a4573d', '#8c4632', '#9c968c'; GOLD = '#ffd9a0'


_light = light
def light(m, f, *a, **o): _light(m, lambda x, y, z: f(x, y, z) * .5, *a, **o)      # (floodlight, not a lamp: by day it is hardly there)
def ring(m, r, y, seg, col, h=.4, w=.5): m.lathe(0, y, 0, [(r, 0), (r + w * .2, h * .3), (r + w * .2, h), (r - w, h), (r - w, 0)], seg, col)
def arcade(m, x0, x1, y, h, n, z, far, col=W1, glow=.5, deep=SH, w=.62):      # n round-headed windows in frames, on a wall that looks along −z
    s = (x1 - x0) / n
    for i in range(n):
        x = x0 + s * (i + .5); W = s * w; pane(m, x, y, W, h, z - .05, LITW if (i * 7 + int(y)) % 5 != 2 else deep, glow if (i * 7 + int(y)) % 5 != 2 else .03, arch=1)
        if far: continue
        lx(m, x - W / 2 - .22, x - W / 2, y, y + h - W / 2, z - .22, z, col); lx(m, x + W / 2, x + W / 2 + .22, y, y + h - W / 2, z - .22, z, col); k = len(m.V); archring(m, W / 2, .24, 0, -.22, 0, col, 6); turn(m, k, 0, x, y + h - W / 2, z); lx(m, x - W / 2 - .3, x + W / 2 + .3, y - .22, y, z - .32, z, col); W > 1.6 and lx(m, x - .05, x + .05, y, y + h - .2, z - .12, z - .05, col)
def rail(m, x0, x1, y, z, far, col=W1):
    lx(m, x0, x1, y + .85, y + 1.05, z - .2, z + .2, col); lx(m, x0, x1, y, y + .18, z - .2, z + .2, col)
    if not far: [m.rod((x, y + .18, z), (x, y + .85, z), .1, .07, 4, col) for x in np.arange(x0 + .3, x1, .62)]
    else: lx(m, x0, x1, y + .2, y + .85, z - .05, z + .05, W2)
def turret(m, x, y, z, r, h, far, col=W0, cap=4.4, seg=8):      # an eight-sided tower top: slits, a crown of small pinnacles, a stone spire
    s = seg if not far else 6; m.lathe(x, y, z, [(r * 1.12, 0), (r * 1.12, .5), (r, .6), (r, h), (r * 1.16, h + .15), (r * 1.16, h + .7), (r * .95, h + .7)], s, col); m.lathe(x, y + h + .7, z, [(r * .92, 0), (r * .5, cap * .42), (r * .16, cap * .86), (.04, cap * 1.12)], s, W1); m.ball(x, y + h + .7 + cap * 1.12, z, .22, GILT, 5, .4)
    if far: return
    for i in range(s):
        a = (i + .5) / s * 6.28318; c, d = math.cos(a), math.sin(a); k = len(m.V); pane(m, 0, 0, r * .42, h * .62, 0, LITW, .55, arch=1); turn(m, k, -90 - math.degrees(a), x + c * r * .945, y + h * .22, z + d * r * .945); a = i / s * 6.28318; pinnacle(m, x + math.cos(a) * r * 1.08, y + h + .6, z + math.sin(a) * r * 1.08, .34, 1.9, W1)


# ---------------------------------------------------------------------------------------------------------------- Cibeles
def palacio(far):
    m = M(1)
    def wing(w, h, n, end):      # a front w long: arches, two floors in one tall order, a gallery under the roof, pinnacles
        lx(m, -w / 2, w / 2, -2, h, 0, 12, W0); lx(m, -w / 2, w / 2, -2, 1.2, -.5, 0, W2); arcade(m, -w / 2 + 1, w / 2 - 1, 1.6, 5.0, n, 0, far); lx(m, -w / 2, w / 2, 7.3, 7.9, -.6, 0, W1); arcade(m, -w / 2 + 1, w / 2 - 1, 8.8, 7.6, n, 0, far, glow=.62); lx(m, -w / 2, w / 2, 17.2, 17.8, -.5, 0, W1)
        arcade(m, -w / 2 + .6, w / 2 - .6, 18.6, 3.0, n * 2, 0, far, glow=.45); lx(m, -w / 2, w / 2, h - 1.0, h, -.8, 0, W1); rail(m, -w / 2, w / 2, h, -.4, far)
        for i in range(n + 1): x = -w / 2 + w * i / n; lx(m, x - .38, x + .38, 0, h, -.55, 0, W1); pinnacle(m, x, h, -.3, .8, 4.6, W1)
        pyramid(m, 0, h, 6.5, w - 1, 10, 3.4, w - 9, 1, LEAD)
        for q in (-1, 1, 0):      # its two ends and its back
            wd, off = (12, w / 2) if q else (w, 0)
            def plain(): u = max(3, round(wd / 5)); arcade(m, -wd / 2 + 1, wd / 2 - 1, 1.6, 5.0, u, 0, far); arcade(m, -wd / 2 + 1, wd / 2 - 1, 8.8, 7.6, u, 0, far, glow=.5); arcade(m, -wd / 2 + .8, wd / 2 - .8, 18.6, 3.0, u * 2, 0, far, glow=.4); lx(m, -wd / 2, wd / 2, 7.3, 7.9, -.5, 0, W1); lx(m, -wd / 2, wd / 2, 17.2, 17.8, -.4, 0, W1); lx(m, -wd / 2, wd / 2, h - 1, h, -.6, 0, W1); rail(m, -wd / 2, wd / 2, h, -.3, far); [pinnacle(m, -wd / 2 + wd * i / u, h, -.2, .8, 4.2, W1) for i in range(u + 1)]
            face(m, wd, 90 if q < 0 else -90 if q > 0 else 180, q * w / 2, 6 if q else 12, plain)
    H = 24.5; k = len(m.V); wing(34, H + 3, 5, 0)
    # the great doors under a deep porch
    for x in (-6.8, 0, 6.8): lx(m, x - 2.7, x + 2.7, -.5, 9.6, -1.7, 0, W1); pane(m, x, 0, 3.8, 8.4, -1.75, '#ffd48e', .55, arch=1); far or [lx(m, x + q * 1.0 - .07, x + q * 1.0 + .07, 0, 6.6, -1.84, -1.74, '#5a3f26') for q in (-1, 0, 1)]; lx(m, x - 3.0, x + 3.0, 9.6, 10.2, -2.0, 0, W0)
    for q in (-1, 1):
        k = len(m.V); wing(33, H, 6, 1); turn(m, k, q * 33, q * 30.6, 0, 9.4)
        for x, z, h, r in ((q * 17.2, .8, 38, 3.7), (q * 45.4, 19.4, 33, 3.9)): m.lathe(x, -2, z, [(r * 1.12, 0), (r * 1.12, 3.2), (r, 3.4), (r, h - 7), (r * 1.1, h - 6.8), (r * 1.1, h - 6.2)], 8 if not far else 6, W0); turret(m, x, h - 8.2, z, r * .94, 6.4, far, cap=7.0)
    # the clock tower: a square shaft with buttresses, an eight-sided lantern in two stages, its crown
    Z = 11.0; lx(m, -9, 9, 0, 41, Z - 9, Z + 9, W0)
    for q in range(4):
        def side():
            arcade(m, -6.6, 6.6, 29.4, 8.4, 3, 0, far, glow=.7); lx(m, -9.4, 9.4, 40.2, 41.4, -.7, 0, W1); lx(m, -9.3, 9.3, 28.0, 28.7, -.5, 0, W1); rail(m, -9, 9, 41.4, -.3, far)
        face(m, 18, q * 90, -math.sin(math.radians(q * 90)) * 9, Z - math.cos(math.radians(q * 90)) * 9, side)
    for i in (-1, 1):
        for j in (-1, 1): m.lathe(i * 9, 20, Z + j * 9, [(2.0, 0), (2.0, 24), (2.25, 24.2), (2.25, 25)], 8 if not far else 5, W0); pinnacle(m, i * 9, 45, Z + j * 9, 2.4, 9.5, W1, 8 if not far else 4)
    s = 8; m.lathe(0, 41, Z, [(7.6, 0), (7.6, 14), (8.3, 14.3), (8.3, 15.4), (6.0, 15.4)], s, W0); m.lathe(0, 56.4, Z, [(5.4, 0), (5.4, 8.6), (6.0, 8.9), (6.0, 9.8), (4.6, 9.8), (3.2, 13.6), (1.2, 17.6), (.16, 22.4)], s, W1)
    for i in range(8):
        a = i * 45 + 22.5; r = math.radians(a); c, d = math.cos(r), math.sin(r)
        for y, R_, w, h in ((44.2, 7.02, 3.0, 9.2), (57.6, 4.99, 1.9, 6.0)): k = len(m.V); pane(m, 0, 0, w, h, 0, LITW, .78, arch=1); far or [lx(m, -w * .5 - .2, -w * .5, 0, h * .8, -.2, .0, W1), lx(m, w * .5, w * .5 + .2, 0, h * .8, -.2, 0, W1), lx(m, -.07, .07, 0, h, -.12, 0, W1)]; turn(m, k, -90 - a, c * (R_ + .02), y, Z + d * (R_ + .02))
        a = math.radians(i * 45); pinnacle(m, math.cos(a) * 7.9, 56, Z + math.sin(a) * 7.9, .9, 5.4, W1); pinnacle(m, math.cos(a) * 5.6, 65.6, Z + math.sin(a) * 5.6, .6, 3.8, W1)
    k = len(m.V); m.lathe(0, 0, 0, [(2.9, 0), (2.9, .4), (2.6, .4)], 20 if not far else 12, GILT, .4, axis=(0, 0, -1)); m.lathe(0, 0, -.42, [(2.55, 0), (.02, .02)], 20 if not far else 12, '#fff3d2', 1, axis=(0, 0, -1)); far or (m.rod((0, 0, -.5), (0, 2.0, -.5), .1, .07, 4, '#22262b'), m.rod((0, 0, -.5), (1.2, .7, -.5), .13, .09, 4, '#22262b')); turn(m, k, 0, 0, 24.2, 1.6); lx(m, -3.6, 3.6, 20.6, 28.0, 1.7, 3, W1)
    m.rod((0, 78, Z), (0, 86, Z), .1, .06, 4, IRON); flagcloth(m, 0, 85.6, Z, 4.6, 3.0, 8 if not far else 3, ['#b3262a', '#e9b33a', '#b3262a'][:1] + ['#e9b33a'] + ['#b3262a'], glow=.3)
    light(m, lambda x, y, z: .30 - .10 * min(1, y / 60) + (.08 if y > 41 else 0), tint=.30, warm='#ffbf74', high=80); return m


def lion_(m, x, z, far, k=1.0, deg=0):
    n = len(m.V); s = 8 if not far else 5; B = '#efe6d2'; m.lathe(0, 1.35, 1.5, [(.1, 0), (.55, .3), (.6, 1.2), (.52, 2.2), (.66, 2.9), (.4, 3.4)], s, B, axis=(0, .10, -1)); m.lathe(0, 1.75, -1.5, [(.2, 0), (.95, .3), (.92, .95), (.5, 1.35)], s, W1, axis=(0, .3, -1)); m.ball(0, 2.3, -2.5, .55, B, s); m.box(0, 1.95, -3.1, .42, .4, .5, B)
    for q, a in ((-1, .5), (1, -.35)): m.rod((q * .4, 1.5, -1.4), (q * .42, .1, -1.9 - a), .24, .2, 5, B); m.rod((q * .42, 1.4, 1.2), (q * .44, .1, 1.5 + a), .3, .2, 5, B); m.ball(q * .36, 2.75, -2.35, .16, B, 4)
    m.rod((0, 1.6, 1.6), (.5, .9, 2.8), .1, .06, 4, B); m.ball(.5, .9, 2.85, .18, W1, 4); turn(m, n, deg, x, 0, z, (k, k, k))
def cibeles(far):      # the basin, a round pool in a stone kerb with a second one inside; the rock, the chariot, the goddess with key and sceptre, a crown of towers
    m = M(2); s = 48 if not far else 22; ring(m, 14.6, -.6, s, W2, 1.35, .9); ring(m, 14.0, .5, s, W1, .28, .5); m.lathe(0, .35, 0, [(14.0, 0, '#3b7f8c'), (9.5, .01, '#58a7ae'), (6.4, .02, '#a8dcd2')], s, W0, .5, .9); ring(m, 8.8, -.2, s // 2 * 2, W2, 1.1, .6); m.lathe(0, .72, 0, [(8.3, 0, '#6fb9bb'), (5.6, .02, '#f0e6b8')], s, W0, .6, .8)
    R = np.random.default_rng(4); n = len(m.V)
    for i in range(26 if not far else 12): a = R.uniform(0, 6.28); r = R.uniform(1.2, 4.6); m.ball(math.cos(a) * r * .85, .5 + (4.8 - r) * .2, math.sin(a) * r * 1.25 - .8, R.uniform(.9, 1.7), (W2, SH, W1)[i % 3], 6, sy=.62)
    lx(m, -3.4, 3.4, .6, 2.9, -8.8, 5.4, W2); lx(m, -3.1, 3.1, 2.9, 3.3, -8.5, 5.1, W1); Y = 3.3
    k = len(m.V); lx(m, -1.5, 1.5, .8, 1.15, -1.6, 2.6, W0); lx(m, -1.6, 1.6, 1.15, 2.5, 2.2, 2.6, W0); [lx(m, q * 1.5 - .12, q * 1.5 + .12, 1.1, 2.1, -.6, 2.6, W0) for q in (-1, 1)]
    for q in (-1, 1): m.lathe(q * 1.75, 1.15, 1.2, [(1.15, -.1), (1.28, -.1), (1.28, .1), (1.15, .1), (1.15, -.1)], 14 if not far else 8, W0, axis=(q, 0, 0)); [m.rod((q * 1.75, 1.15, 1.2), (q * 1.75, 1.15 + math.sin(a) * 1.15, 1.2 + math.cos(a) * 1.15), .08, .06, 4, W0) for a in np.arange(0, 6.28, .785)]; m.ball(q * 1.86, 1.15, 1.2, .28, W1, 6)
    lx(m, -.95, .95, 1.1, 2.0, .3, 1.9, W1); lx(m, -.95, .95, 2.0, 3.9, 1.7, 2.0, W0)      # the throne
    m.lathe(0, 1.9, .9, [(.95, 0), (.85, .5), (.62, 1.0), (.5, 1.4), (.66, 2.1), (.6, 2.45), (.2, 2.75)], 10 if not far else 6, W0); m.lathe(0, 1.1, -.2, [(.8, 0), (.62, .7), (.72, 1.05)], 9 if not far else 6, W0); m.ball(0, 4.95, .85, .42, W0, 8 if not far else 5, sy=1.15); m.lathe(0, 5.2, .85, [(.44, 0), (.42, .3), (.5, .34), (.5, .62), (.36, .62)], 8, GILT, .3)
    m.rod((-.6, 4.1, .8), (-1.15, 3.2, .1), .18, .13, 5, W0); m.rod((-1.15, 3.2, .1), (-1.25, 3.5, -.9), .13, .1, 5, W0); m.rod((-1.25, 2.4, -.95), (-1.25, 6.1, -.75), .06, .05, 5, GILT); m.ball(-1.25, 6.15, -.75, .16, GILT, 5, .4); m.rod((.6, 4.1, .8), (1.1, 3.1, .0), .18, .12, 5, W0); m.rod((1.1, 3.1, .0), (.9, 3.0, -.8), .12, .1, 5, W0)
    lion_(m, -1.05, -4.0, far, 1.0, 4); lion_(m, 1.05, -4.0, far, 1.0, -4); [m.rod((q * 1.05, 1.7, -3.2), (q * .9, 1.4, -.9), .05, .05, 4, GILT) for q in (-1, 1)]; turn(m, k, 0, 0, Y - .2, 0, (1.5, 1.5, 1.5))
    light(m, lambda x, y, z: .36 - .012 * y, n, warm='#ffca7e', tint=.25, high=9); light(m, lambda x, y, z: .2, 0, tint=.2, high=9)
    for i in range(16 if not far else 8): a = i / (16 if not far else 8) * 6.283; m.ball(math.cos(a) * 9.4, .5, math.sin(a) * 9.4, .16, '#fff0c8', 4, 1)
    return m


def neptuno(far):      # the sea god on his shell, two sea-horses before him, a round pool
    m = M(3); s = 40 if not far else 18; ring(m, 11.4, -.6, s, W2, 1.3, .8); m.lathe(0, .4, 0, [(10.9, 0, '#3b7f8c'), (6, .01, '#69b2b4'), (3.4, .02, '#d9e6c0')], s, W0, .5, .9); n = len(m.V); m.lathe(0, .2, 0, [(3.4, 0), (3.2, 1.0), (2.5, 1.5), (2.4, 2.2)], 12 if not far else 7, W2)
    m.lathe(0, 2.2, 0, [(1.0, 0), (2.0, .5), (2.7, 1.2), (2.75, 1.4), (2.2, 1.0), (.4, .7)], 14 if not far else 8, W1); fig(m, 0, 3.0, .2, 4.4, W0, ((-.36, .52, -.12), (.22, .1, -.16)), 0, (0, 1, 0), 9 if not far else 5); m.rod((-1.75, 3.4, -.5), (-1.75, 8.9, -.4), .07, .06, 5, GILT); [m.rod((-1.75, 8.2, -.42), (-1.75 + q * .36, 8.9, -.4), .05, .03, 4, GILT) for q in (-1, 1)]
    for q in (-1, 1):
        k = len(m.V); g = 8 if not far else 5; m.lathe(0, .5, .8, [(.2, 0), (.62, .5), (.6, 1.6), (.42, 2.6), (.3, 3.3)], g, W0, axis=(0, .62, -1)); m.lathe(0, 2.5, -1.6, [(.3, 0), (.3, .5), (.16, 1.05)], g, W0, axis=(0, -.3, -1)); [m.rod((r * .3, 1.4, -1.0), (r * .4, 1.7, -2.4), .15, .1, 4, W0) for r in (-1, 1)]; m.lathe(0, .5, .9, [(.5, 0), (.3, 1.0), (.1, 1.9)], g, W1, axis=(0, .4, 1)); m.quad((-.7, 1.5, 2.9), (0, 1.1, 2.5), (.7, 1.5, 2.9), (0, 1.9, 3.1), W1, both=True); turn(m, k, -q * 14, q * 2.4, .5, -2.4, (1.15, 1.15, 1.15))
    light(m, lambda x, y, z: .36 - .012 * y, n, warm='#ffca7e', tint=.25, high=9); light(m, lambda x, y, z: .2, 0, tint=.2, high=9); return m


def colon(far):      # a slim column in a square pool, a sailor with a banner at the top
    m = M(4); lx(m, -8, 8, -.6, .7, -8, 8, W2); lx(m, -7.4, 7.4, .7, .78, -7.4, 7.4, '#4b949c', .4); n = len(m.V); lx(m, -2.4, 2.4, .6, 4.8, -2.4, 2.4, W1); lx(m, -2.8, 2.8, 4.8, 5.3, -2.8, 2.8, W0); lx(m, -2.8, 2.8, .7, 1.4, -2.8, 2.8, W2)
    for q in range(4):
        def side(): pane(m, 0, 1.8, 2.2, 2.4, -.06, SH, .1, arch=2); lx(m, -1.6, -1.3, 1.6, 4.4, -.25, 0, W0); lx(m, 1.3, 1.6, 1.6, 4.4, -.25, 0, W0)
        face(m, 5, q * 90, -math.sin(math.radians(q * 90)) * 2.4, -math.cos(math.radians(q * 90)) * 2.4, side)
    [pinnacle(m, a * 2.4, 5.3, b * 2.4, .7, 3.4, W1) for a in (-1, 1) for b in (-1, 1)]; m.lathe(0, 5.3, 0, [(1.7, 0), (1.5, 1.2), (.95, 1.6), (.8, 13.5), (1.2, 14.0), (1.7, 15.0), (1.7, 15.6), (.9, 15.6)], 10 if not far else 6, W0); far or [m.lathe(0, 5.3 + y, 0, [(1.05, 0), (1.15, .2), (1.05, .4)], 10, W1) for y in (5, 9)]
    fig(m, 0, 20.9, 0, 3.6, W0, ((-.34, .5, -.1), (.3, .2, -.1)), 0, (0, 1, 0), 9 if not far else 5); m.rod((-1.2, 21.2, -.4), (-1.2, 26.4, -.3), .06, .05, 4, GILT); m.ball(-1.2, 26.5, -.3, .2, GILT, 5, .4); light(m, lambda x, y, z: .32, n, warm='#ffca7e', tint=.25, high=26); return m


# ---------------------------------------------------------------------------------------------------------------- the museum, the library
def col_(m, x, y, z, r, h, far, col=W0): m.lathe(x, y, z, [(r * 1.3, 0), (r * 1.25, r * .5), (r, r * .8), (r * .84, h - r * 1.6), (r * 1.25, h - r * .7), (r * 1.35, h)], 12 if not far else 6, col)
def museo(far):      # brick and granite: a porch of six columns with a carved attic, long galleries of tall niches, a pavilion at each end
    m = M(5); PL_ = '#e6d5b4'
    def wing(x0, x1, n):
        lx(m, x0, x1, -1.5, 15.2, 0, 18, BRICK); lx(m, x0, x1, -1.5, 1.6, -.35, 0, GRAN); lx(m, x0, x1, 8.6, 9.3, -.4, 0, PL_); lx(m, x0, x1, 14.2, 15.4, -.8, 0, PL_); s = (x1 - x0) / n
        for i in range(n):
            x = x0 + s * (i + .5); lx(m, x - 1.5, x + 1.5, 1.6, 6.6, -.12, 0, PL_); pane(m, x, 2.2, 1.9, 5.6, -.18, LITW, .55, arch=1); far or lx(m, x - .06, x + .06, 2.2, 7.4, -.26, -.16, PL_)
        for i in range(n * 2 + 1):      # the upper gallery's slender columns
            x = x0 + (x1 - x0) * i / (n * 2); (col_(m, x, 9.3, -.35, .28, 4.9, far, PL_) if not far else lx(m, x - .25, x + .25, 9.3, 14.2, -.5, 0, PL_)); i < n * 2 and pane(m, x + s / 4, 9.8, 1.35, 3.6, -.04, LITW, .42)
        pyramid(m, (x0 + x1) / 2, 15.4, 9, x1 - x0, 18, 3.6, x1 - x0 - 6, 2, '#8d6a58')
    wing(-58, -13, 9); wing(13, 58, 9)
    lx(m, -13, 13, -1.5, 18, 0, 20, PL_); [col_(m, x, 1.2, -4.2, 1.0, 13.2, far, W1) for x in (-10.5, -6.3, -2.1, 2.1, 6.3, 10.5)]; lx(m, -12.4, 12.4, -1.5, 1.2, -5.8, 0, GRAN); [lx(m, -12.9, 12.9, -1.5, .9 - i * .3, -6.2 - i * .4, -5.8, GRAN) for i in range(4)]; lx(m, -12.2, 12.2, 14.4, 16.4, -5.4, 0, PL_); lx(m, -12.7, 12.7, 16.4, 17.0, -5.9, 0, W1); lx(m, -10, 10, 17.0, 21.4, -4.6, 6, PL_); lx(m, -10.6, 10.6, 21.4, 22.1, -5.2, 6.5, W1)
    [pane(m, x, 1.4, 2.6, 7.4, -.06, '#ffd48e', .55, arch=1) for x in (-8.4, -4.2, 0, 4.2, 8.4)]; [far or fig(m, x, 17.6, -4.9, 3.2, W0, ((-.2, .4, -.1), (.2, .2, -.1)), 0, (0, 1, 0), 5) for x in np.linspace(-8.4, 8.4, 11)]
    for q in (-1, 1): lx(m, q * 58, q * 76, -1.5, 18.5, -4, 22, BRICK); X = q * 67; lx(m, X - 9.3, X + 9.3, -1.5, 1.8, -4.4, -4, GRAN); lx(m, X - 9.4, X + 9.4, 17.4, 18.9, -4.9, 22.4, PL_); [col_(m, X + x, 1.8, -5.0, .62, 14.8, far, W1) for x in (-6.6, -2.4, 2.4, 6.6)]; lx(m, X - 8, X + 8, 16.4, 17.4, -5.9, -4, PL_); [pane(m, X + x, 2.4, 2.2, 6.2, -4.06, LITW, .6, arch=1) for x in (-4.5, 0, 4.5)]; [pane(m, X + x, 10.6, 1.8, 3.6, -4.06, LITW, .45) for x in (-4.5, 0, 4.5)]; m.lathe(X, 18.9, 9, [(7, 0), (7, 1.6), (6.2, 1.8), (5.4, 4.2), (3.2, 6.0), (.3, 6.8)], 16 if not far else 8, '#8d6a58')
    for q in (-1, 1):      # the pavilions' outer walls
        def outer(): arcade(m, -12, 12, 2.4, 6.0, 5, 0, far, PL_, .6); arcade(m, -12, 12, 10.6, 3.8, 5, 0, far, PL_, .45); lx(m, -13, 13, 8.8, 9.5, -.4, 0, PL_); lx(m, -13, 13, -1.5, 1.8, -.35, 0, GRAN); lx(m, -13, 13, 17.4, 18.9, -.5, 0, PL_); [lx(m, x - .5, x + .5, 1.8, 17.4, -.3, 0, PL_) for x in np.linspace(-12.4, 12.4, 6)]
        face(m, 26, 90 if q < 0 else -90, q * 76, 9, outer)
    light(m, lambda x, y, z: .28 - .004 * y, warm='#ffbe78', tint=.28, high=22); return m


def biblioteca(far):      # the library: a wide stair between seated figures, a porch of eight columns two floors up, a gable, long wings
    m = M(6); lx(m, -48, 48, -1.5, 19, 0, 22, W0); lx(m, -48, 48, -1.5, 5.4, -.7, 0, W2); lx(m, -48, 48, 5.4, 6.0, -1.0, 0, W1); lx(m, -48.4, 48.4, 18, 19.6, -1.1, 0, W1); rail(m, -48, -16, 19.6, -.6, far); rail(m, 16, 48, 19.6, -.6, far)
    for a, b in ((-47, -17), (17, 47)): arcade(m, a, b, 1.2, 3.6, 8, -.7, far, glow=.55); arcade(m, a, b, 7.4, 5.0, 8, 0, far, glow=.6); arcade(m, a, b, 13.8, 2.9, 8, 0, far, glow=.42)
    for q in (-1, 1):
        def end(): arcade(m, -10, 10, 1.2, 3.6, 5, 0, far, glow=.5); arcade(m, -10, 10, 7.4, 5.0, 5, 0, far, glow=.55); arcade(m, -10, 10, 13.8, 2.9, 5, 0, far, glow=.42); lx(m, -11, 11, 5.4, 6.0, -.6, 0, W1); lx(m, -11, 11, 18, 19.6, -.8, 0, W1); rail(m, -11, 11, 19.6, -.4, far)
        face(m, 22, 90 if q < 0 else -90, q * 48, 11, end)
    lx(m, -16, 16, -1.5, 6.2, -7, 0, W1); [lx(m, -13 , 13, -1.5, 5.4 - i * .6, -8 - i * .9, -7, W2) for i in range(9)]; [col_(m, x, 6.2, -5.4, .85, 10.8, far) for x in np.linspace(-14, 14, 8)]; lx(m, -15.6, 15.6, 17, 19.6, -6.6, 0, W1); m.add([(-16.4, 19.6, -6.8), (16.4, 19.6, -6.8), (0, 25.4, -6.8)], [(0, 0, -1)] * 3, rgb(W0), [1, 0, 2]); [m.quad((q * 16.8, 19.5, -7.4), (0, 25.9, -7.4), (0, 25.9, 2), (q * 16.8, 19.5, 2), W1, both=True) for q in (-1, 1)]
    [pane(m, x, 6.6, 2.6, 8.2, -.06, '#ffd48e', .55, arch=1) for x in (-9, -3, 3, 9)]; [far or fig(m, x, 19.9, -7.1, 1.5 + 3.0 * (1 - abs(x) / 13), W1, ((-.2, .4, -.1), (.2, .3, -.1)), 0, (0, 1, 0), 5) for x in np.linspace(-11, 11, 11)]
    for q in (-1, 1): lx(m, q * 14.4 - 1.3, q * 14.4 + 1.3, -1.5, 2.6, -15.4, -11.4, W1); fig(m, q * 14.4, 2.6, -13.2, 4.2, W0, ((-.22, .2, -.2), (.24, .1, -.25)), 0, (0, 1, 0), 8 if not far else 5)
    light(m, lambda x, y, z: .28 - .004 * y, warm='#ffc27e', tint=.26, high=24); return m


# ---------------------------------------------------------------------------------------------------------------- Atocha
def estacion(far):      # the end of a vault of iron and glass between two brick towers, low brick halls beside it, a clock
    m = M(7); R_, H, D = 25.0, 27.0, 74.0; n = 22 if not far else 11; A = np.linspace(0, np.pi, n + 1); C = lambda a, k=1.0: (-math.cos(a) * R_ * k, 6.2 + math.sin(a) ** .82 * (H - 6.2) * k)
    zs = np.linspace(1.0, D, 9 if not far else 4)
    for i in range(n):
        (x0, y0), (x1, y1) = C(A[i]), C(A[i + 1])
        for a, b in zip(zs, zs[1:]): m.quad((x0, y0, a), (x1, y1, a), (x1, y1, b), (x0, y0, b), '#e8c98c' if n * .3 < i < n * .7 else '#6f7a7c', .42 if n * .3 < i < n * .7 else .03, .5, both=True)
        m.quad((x1, 6.2, .4), (x0, 6.2, .4), (x0, y0, .4), (x1, y1, .4), '#ffe0a4' if i % 2 else '#f6cf8c', .72, .3)
    for k, w in ((1.0, .55), (.78, .22)):      # the arch's ribs and the fan
        for i in range(n): (x0, y0), (x1, y1) = C(A[i], k), C(A[i + 1], k); m.rod((x0, y0 if k == 1 else 6.2 + (y0 - 6.2), 0), (x1, y1 if k == 1 else 6.2 + (y1 - 6.2), 0), w, w, 4, '#8a3f30' if k == 1 else IRON)
    for i in range(1, n): x, y = C(A[i]); m.rod((x, 6.2, .1), (x, y, .1), .13, .1, 4, IRON)
    [m.rod((-R_, y, .05), (R_, y, .05), .16, .16, 4, IRON) if y < 13 else m.rod((-R_ * math.sqrt(max(0, 1 - ((y - 6.2) / (H - 6.2)) ** 2)), y, .05), (R_ * math.sqrt(max(0, 1 - ((y - 6.2) / (H - 6.2)) ** 2)), y, .05), .14, .14, 4, IRON) for y in (6.2, 11.4, 16.6, 21.6)]
    lx(m, -R_, R_, -1.5, 6.2, .2, 3, BRICK); lx(m, -R_, R_, 5.6, 6.4, -.6, .2, '#e2cfa8'); arcade(m, -R_ + 1, R_ - 1, .2, 4.8, 9, .2, far, '#e2cfa8', .8)
    for q in (-1, 1):
        x = q * (R_ + 4); lx(m, x - 4, x + 4, -1.5, 24, -2.5, 8, BRICK); lx(m, x - 4.3, x + 4.3, 23.2, 24.6, -2.9, 8.4, '#e2cfa8'); [lx(m, x - 4.15, x + 4.15, y, y + .5, -2.7, 8.1, '#e2cfa8') for y in (6, 12.5, 18.6)]; [pane(m, x, y, 2.4, 4.2, -2.56, LITW, .6, arch=1) for y in (1.2, 7.4, 13.8)]; [lx(m, x + p * 3.6 - .5, x + p * 3.6 + .5, -1.5, 23.2, -2.8, -2.5, BRICK2) for p in (-1, 1)]; pyramid(m, x, 24.6, 2.75, 8.6, 11, 5.4, 1.2, 2.6, LEAD); m.rod((x, 30, 2.7), (x, 33, 2.7), .1, .04, 4, IRON)
        X = q * (R_ + 25); lx(m, X - 17, X + 17, -1.5, 11.6, 0, 16, BRICK); lx(m, X - 17.3, X + 17.3, 10.8, 12.2, -.6, 16, '#e2cfa8'); lx(m, X - 17, X + 17, -1.5, 1.0, -.3, 0, GRAN); arcade(m, X - 16, X + 16, 1.4, 6.6, 8, 0, far, '#e2cfa8', .66); pyramid(m, X, 12.2, 8, 34, 16, 3.6, 26, 2, LEAD); far or [pinnacle(m, X - 17 + i * 34 / 8, 12.2, -.2, .7, 2.0, '#e2cfa8') for i in range(9)]
    k = len(m.V); m.lathe(0, 0, 0, [(2.7, 0), (2.7, .5), (2.3, .5)], 20 if not far else 12, GILT, .4, axis=(0, 0, -1)); m.lathe(0, 0, -.5, [(2.3, 0), (.02, .02)], 20 if not far else 12, '#fff3d2', 1, axis=(0, 0, -1)); far or (m.rod((0, 0, -.6), (0, 1.8, -.6), .1, .06, 4, IRON), m.rod((0, 0, -.6), (-1.1, .5, -.6), .13, .08, 4, IRON)); turn(m, k, 0, 0, H + 1.6, -.4); lx(m, -4, 4, H - .8, H + .2, -.6, 1, '#8a3f30'); [fig(m, q * 5.4, H - 1.2, .2, 3.8, GILT, ((-.3, .5, -.1), (.3, .5, -.1)), .5, (0, 1, 0), 6 if not far else 4) for q in (-1, 1)]
    light(m, lambda x, y, z: .26 if z < 1 else .12, warm='#ffbe78', tint=.28, high=28); return m
def rondel(far):      # a round floor of pale flags in a granite edge, a ring of flowers and clipped box cut by four ways in: what stands in the middle is put there by the scene
    m = M(17); s = 48 if not far else 20; R = 17.4
    m.lathe(0, 0, 0, [(R, -1.6), (R, .36), (R - .6, .36), (R - .6, .28)], s, W2); m.lathe(0, 0, 0, [(R - .6, .28), (15.9, .28)], s, '#c9bda6'); m.lathe(0, 0, 0, [(12.9, .28), (6, .29), (.1, .29)], s, '#cfc4ae')
    n = 10 if not far else 4; at = lambda r, a, y: (math.sin(a) * r, y, math.cos(a) * r); C = ('#c8374a', '#e8b93c', '#e9e2d6', '#a94f9b')
    for q in range(4):
        a0, a1 = math.radians(q * 90 + 11), math.radians(q * 90 + 79)
        for i in range(n):
            u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            for r0, r1, y, col in ((12.9, 13.4, .85, '#3f6a35'), (13.4, 15.4, .62, C[(q + i // 2) % 4]), (15.4, 15.9, .85, '#3f6a35')):
                m.quad(at(r0, u, y), at(r1, u, y), at(r1, v, y), at(r0, v, y), col)
                m.quad(at(r0, v, .2), at(r0, u, .2), at(r0, u, y), at(r0, v, y), col); m.quad(at(r1, u, .2), at(r1, v, .2), at(r1, v, y), at(r1, u, y), col)
        u, v = a1, a0 + math.pi / 2; m.quad(at(12.9, u, .28), at(15.9, u, .28), at(15.9, v, .28), at(12.9, v, .28), '#c9bda6')
    return m


def glorieta(far):      # in the roundabout: a stepped plinth in a ring of water, a tall shaft of rose granite, a winged figure of gilded bronze
    m = M(8); s = 36 if not far else 16; ring(m, 9.6, -.5, s, W2, 1.1, .7); m.lathe(0, .3, 0, [(9.1, 0, '#3b7f8c'), (5, .01, '#7cc0be')], s, W0, .5, .9); n = len(m.V); [lx(m, -a, a, y, y + .7, -a, a, W1) for a, y in ((4.2, .2), (3.4, .9), (2.7, 1.6))]; lx(m, -2.0, 2.0, 2.3, 6.6, -2.0, 2.0, W0); lx(m, -2.4, 2.4, 6.6, 7.2, -2.4, 2.4, W1); m.lathe(0, 7.2, 0, [(1.45, 0), (1.3, .6), (1.1, .9), (.92, 12.8), (1.3, 13.3), (1.7, 14.2), (1.7, 14.8), (.8, 14.8)], 12 if not far else 7, '#c79a8c')
    for q in range(4): a = math.radians(q * 90 + 45); fig(m, math.sin(a) * 3.5, 1.6, math.cos(a) * 3.5, 2.9, '#6f7f6a', ((-.25, .3, -.1), (.25, .35, -.1)), 0, (0, 1, 0), 7 if not far else 4)
    fig(m, 0, 22.0, 0, 4.0, GILT, ((-.3, .6, -.12), (.34, .3, -.1)), .75, (0, 1, 0), 9 if not far else 5); light(m, lambda x, y, z: .34, n, warm='#ffca7e', tint=.2, high=26); return m


# ---------------------------------------------------------------------------------------------------------------- Callao
def proa(far):      # a ship's bow of flats and a cinema, 14 floors: a rounded front in bands of pale stone and long lit windows, a stepped tower over it
    m = M(9); s = 14 if not far else 7; A = np.linspace(-math.pi / 2, math.pi / 2, s + 1); R_ = 11.0; D = 26.0
    def hull(r, y0, y1, col, glow=0, gloss=0, d=D):
        p = [(math.sin(a) * r, -math.cos(a) * r) for a in A]; p = [(-r, d)] + p + [(r, d)]
        for (a, b), (c, e) in zip(p, p[1:]): m.quad((c, y0, e), (a, y0, b), (a, y1, b), (c, y1, e), col, glow, gloss)
    def lid(r, y, col, d=D): p = [(math.sin(a) * r, -math.cos(a) * r) for a in A]; [m.quad((a, y, b), (a, y, max(b, d)), (c, y, max(e, d)), (c, y, e), col) for (a, b), (c, e) in zip(p, p[1:])]; [m.quad((a, y, d), (a, y, b), (c, y, e), (c, y, d), col) for (a, b), (c, e) in zip(p, p[1:])]
    hull(R_ + .1, -1.5, 5.4, '#3a2c28', 0, .4); hull(R_ + .16, .6, 4.4, '#ffdfa0', .75, .4); hull(R_ + 1.6, 5.4, 6.5, '#7a1f24', .2); hull(R_ + 1.62, 5.7, 6.2, '#ffe9b8', .9); lid(R_ + 1.6, 6.5, W1); lid(R_ + 1.6, 5.4, '#ffe0a0')
    for f in range(11): y = 6.5 + f * 3.3; hull(R_, y, y + 1.5, W0); hull(R_ - .35, y + 1.5, y + 3.3, '#f3c98a' if f % 3 != 1 else '#33424a', .48 if f % 3 != 1 else .06, .5); hull(R_ + .28, y + 1.36, y + 1.56, W1); far or [m.box(math.sin(a) * (R_ - .15), y + 1.5, -math.cos(a) * (R_ - .15), .28, 1.8, .28, W1, yaw=-a) for a in A[1:-1:2]]
    y = 42.8; hull(R_ + .5, y, y + 1.4, W1); lid(R_ + .5, y + 1.4, W1); r = 6.0
    for h, k in ((9.6, 1), (6.0, .7), (4.4, .42)):
        hull(r * k, y + 1.4, y + 1.4 + h, W0, d=12); far or [m.box(math.sin(a) * r * k, y + 1.4, -math.cos(a) * r * k, .5 * k + .15, h + .7, .5, W1, yaw=-a) for a in A[::2]]; [pane(m, 0, y + 2.4 + j * 3, 1.5 * k + .3, 2.0, -r * k - .3, LITW, .7) for j in range(int(h // 3))]; y += h; lid(r * k, y + 1.4, W1, 12)
    m.lathe(0, y + 1.4, 2, [(1.3, 0), (1.2, 2.6)], 8, '#ffe2a6', .9); m.rod((0, y + 4, 2), (0, y + 11, 2), .12, .04, 4, IRON); light(m, lambda x, y, z: .22, warm='#ffc27e', tint=.24, high=60); return m
def cine(far):      # a corner cinema: a domed drum over the doors, a painted cloth, wings with tall windows
    m = M(10); s = 16 if not far else 9; lx(m, -20, 20, -1.5, 23, 6, 24, W0); lx(m, -20, 20, 22, 23.4, 5.2, 24.4, W1); rail(m, -20, 20, 23.4, 5.8, far); m.lathe(0, -1.5, 8, [(9, 0), (9, 26), (9.7, 26.3), (9.7, 27.4), (8.2, 27.4), (8.2, 30.6), (8.6, 30.8)], s, W0); m.lathe(0, 29.3, 8, [(8.2, 0), (7.7, 2.2), (6.1, 4.6), (3.6, 6.4), (1.2, 7.2), (1.2, 9.0), (.2, 11.4)], s, LEAD); m.ball(0, 41, 8, .5, GILT, 6, .5)
    for i in range(s):
        a = i / s * 360; r = math.radians(a); 
        if math.sin(r) > .35: continue
        k = len(m.V); pane(m, 0, 0, 2.2, 9.2, 0, '#ffe0a4', .7, arch=1); far or (lx(m, -1.4, -1.1, 0, 9, -.3, 0, W1), lx(m, 1.1, 1.4, 0, 9, -.3, 0, W1)); turn(m, k, -90 - a, math.cos(r) * 9.06, 11.4, 8 + math.sin(r) * 9.06); k = len(m.V); pane(m, 0, 0, 1.3, 2.0, 0, LITW, .8, arch=1); turn(m, k, -90 - a, math.cos(r) * 8.26, 27.9, 8 + math.sin(r) * 8.26)
    m.lathe(0, 4.6, 7.4, [(12.2, 0), (12.2, 1.3), (11.6, 1.3)], s, '#7a1f24', .15); m.lathe(0, 4.62, 7.4, [(12.1, 0), (.1, 0)], s, '#ffe0a0', .9); m.lathe(0, 4.95, 7.4, [(12.3, 0), (12.3, .6)], s, '#ffeab8', .95); [pane(m, x, 0, 2.2, 3.7, -1.1 - .06 + abs(x) * .32, '#ffe0a4', .9) for x in (-5, -2.5, 0, 2.5, 5)]
    for q in (-1, 1): arcade(m, q * 14.6 - 5, q * 14.6 + 5, 1, 3.6, 3, 6, far, glow=.85); lx(m, q * 14.6 - 5.4, q * 14.6 + 5.4, 5.4, 6, 5.2, 6, W1); arcade(m, q * 14.6 - 4.8, q * 14.6 + 4.8, 7.2, 5.4, 3, 6, far, glow=.6); arcade(m, q * 14.6 - 4.8, q * 14.6 + 4.8, 14.6, 5.0, 3, 6, far, glow=.5)
    light(m, lambda x, y, z: .24, warm='#ffc27e', tint=.24, high=36); return m
def ladrillo(far):      # a tower of brick and pale stone, sixteen floors, a square crown with arches
    m = M(11); lx(m, -12, 12, -1.5, 32, 0, 22, BRICK); lx(m, -12.2, 12.2, -1.5, 5.8, -.3, 0, W2); arcade(m, -11.4, 11.4, .3, 4.6, 5, -.3, far, glow=.85); lx(m, -12.5, 12.5, 5.8, 6.5, -.9, 0, W1)
    for f in range(7): y = 7.6 + f * 3.5; [(pane(m, x, y, 1.4, 2.3, -.05, LITW if (f * 5 + i * 3) % 7 < 4 else GLASS, .55 if (f * 5 + i * 3) % 7 < 4 else .03), far or lx(m, x - 1.0, x + 1.0, y + 2.3, y + 2.65, -.25, 0, W1), far or lx(m, x - 1.0, x + 1.0, y - .25, y, -.35, 0, W1)) for i, x in enumerate((-9.6, -5.8, -2, 2, 5.8, 9.6))]
    lx(m, -12.7, 12.7, 31, 32.6, -1, 22, W1); [pinnacle(m, x, 32.6, .6, 1.2, 4.4, W1) for x in (-11.8, 11.8)]; lx(m, -7, 7, 32, 50, 1, 14, BRICK); [lx(m, x - .5, x + .5, 32, 51, .6, 1, W1) for x in (-6.6, -2.2, 2.2, 6.6)]
    for f in range(4): [pane(m, x, 34 + f * 3.6, 1.6, 2.4, .94, LITW, .5) for x in (-4.4, 0, 4.4)]
    lx(m, -7.6, 7.6, 49.6, 50.8, .2, 14.6, W1); arcade(m, -6.6, 6.6, 51.4, 5.0, 3, .98, far, glow=.85); lx(m, -7, 7, 50.8, 57.6, 1, 14, BRICK); lx(m, -7.8, 7.8, 57.6, 58.6, .1, 14.8, W1); pyramid(m, 0, 58.6, 7.5, 14.6, 13.6, 6.4, 1.2, 1.2, '#7a5146'); m.rod((0, 65, 7.5), (0, 71, 7.5), .12, .04, 4, IRON); light(m, lambda x, y, z: .26, warm='#ffb870', tint=.24, high=60); return m


# ---------------------------------------------------------------------------------------------------------------- the garden side
def verde(far):      # a house wall grown over with plants, 24 m wide: patches of fern, moss, flowers
    m = M(12); lx(m, -12, 12, -1, 21.5, .2, 12, '#a58d74'); R = np.random.default_rng(12); K = [(R.uniform(-12, 12), R.uniform(0, 21), c) for c in ('#3f6a2c', '#5a8a35', '#2f5a34', '#7fa03e', '#486f3a', '#8fae58', '#a8456a', '#d9c04a', '#6f9a5a') for _ in range(5)]; nx, ny = (40, 34) if not far else (14, 12)
    for i in range(nx):
        for j in range(ny):
            x, y = -12 + 24 * (i + .5) / nx, 21.2 * (j + .5) / ny; c = min(K, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2 * 1.4)[2]; w = 24 / nx * R.uniform(.55, .85); h = 21.2 / ny * R.uniform(.55, .95); d = R.uniform(.15, .7); q = R.uniform(-.35, .35)
            m.quad((x + w, y - h + q * .3, .1), (x - w, y - h - q * .3, .1), (x - w * .8, y + h * .2, -d), (x + w * .8, y + h * .2, -d), rgb(c) * R.uniform(.7, 1.15)); m.quad((x + w * .8, y + h * .2, -d), (x - w * .8, y + h * .2, -d), (x - w * .5, y + h, .1), (x + w * .5, y + h, .1), rgb(c) * R.uniform(.9, 1.25))
    lx(m, -12.2, 12.2, -1, .5, -1.2, .2, W2); light(m, lambda x, y, z: .30 - .008 * y, warm='#ffe0a8', tint=.05, high=22); return m
def invernadero(far):      # a glasshouse in the botanic garden, lit from inside, palms against the glass
    m = M(13); n = 12 if not far else 6; A = np.linspace(0, np.pi, n + 1); lx(m, -16, 16, -.8, 1.2, -5.2, 5.2, W2)
    for i in range(n):
        a, b = A[i], A[i + 1]; f = lambda t: (1.2 + math.sin(t) * 6.4, -math.cos(t) * 5.0); (y0, z0), (y1, z1) = f(a), f(b); m.quad((16, y0, z0), (-16, y0, z0), (-16, y1, z1), (16, y1, z1), '#e9d79c' if i % 2 else '#b9cf96', .5, .4, both=True)
        if not far: [m.rod((x, y0, z0), (x, y1, z1), .09, .09, 4, '#e8efe6') for x in np.linspace(-16, 16, 9)]; m.rod((-16, y0, z0), (16, y0, z0), .06, .06, 4, '#e8efe6')
        for q in (-1, 1): m.add([(q * 16, y0, z0), (q * 16, y1, z1), (q * 16, 1.2, 0)], [(q, 0, 0)] * 3, rgb('#f0d998'), [0, 1, 2, 0, 2, 1], .55)
    lx(m, -2.2, 2.2, 0, 5.4, -6.8, -4, '#e8efe6'); pane(m, 0, .2, 2.8, 4.6, -6.86, '#ffd48e', .55, arch=1); R = np.random.default_rng(3); [m.ball(R.uniform(-14, 14), 1.2 + R.uniform(.8, 3.2), R.uniform(-2.6, 2.6), R.uniform(.8, 1.5), '#4f7a3a', 5, .1) for _ in range(12 if not far else 5)]; return m


def main():
    keep('mm_palacio', palacio, 5200, [60, GOLD, 1.0]); keep('mm_cibeles', cibeles, 1500, [30, GOLD, 1.2, 4]); keep('mm_neptuno', neptuno, 1200, [24, GOLD, 1.1, 4]); keep('mm_colon', colon, 1600, [20, GOLD, 1.0, 6]); keep('mm_museo', museo, 1600, [60, GOLD, .9]); keep('mm_biblioteca', biblioteca, 1600, [50, GOLD, .9])
    keep('mm_estacion', estacion, 2400, [55, GOLD, 1.0]); keep('mm_glorieta', glorieta, 1800, [24, GOLD, 1.1, 5]); keep('mm_rondel', rondel, 900); keep('mm_proa', proa, 4200, [40, GOLD, 1.0]); keep('mm_cine', cine, 2400, [40, GOLD, 1.1]); keep('mm_ladrillo', ladrillo, 3200, [34, GOLD, .9]); keep('mm_verde', verde, 700, [18, '#ffe6b8', .7]); keep('mm_invernadero', invernadero, 900, [22, '#ffe6b8', .8])
    os.makedirs(P('models/madrid'), exist_ok=True); out = P('models/madrid/sights.json'); json.dump({'format': 'street-kit-2', 'note': 'Madrid, the landmarks: tools/madrid/sights_kit.py', 'assets': L.ASSETS, 'glow': L.GLOW, 'reach': L.REACH, 'foot': L.FOOT}, open(out, 'w'), separators=(',', ':'))
    for n, q in L.ASSETS.items(): print(f'{n:15}', *[len(base64.b64decode(w['i'])) // 6 for w in q], 'triangles', len(gzip.compress(json.dumps(q).encode(), mtime=0)) // 1024, 'KB')
    from pack_kit import pack; pack(out)
    # the four older landmarks the route keeps, in a small file of their own: the rest of that kit is not drawn here any more
    from madrid.sights import KEEP
    d = json.load(open(P('models/espana/madrid.json'))); d['assets'] = {k: v for k, v in d['assets'].items() if k.split('-')[0] in KEEP}; d['note'] = 'Madrid: four landmarks out of models/espana/madrid.json (tools/madrid/sights_kit.py)'; json.dump(d, open(P('models/madrid/older.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
