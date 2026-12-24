#!/usr/bin/env python3
"""Alto de Letras's own models, in numpy: farmers in their ruanas, a mule train under coffee sacks, the drying floor, sacks and milk churns, a hydrangea house, a potato field at harvest, a spectacled bear,
a digger at a landslip, the moor's thatched refuge, a look-out deck, a stone bridge's parapets, a tarn. Three levels each, in the placed models' format; front −z, looking at the road.
  python3 tools/letras/kit.py      → models/letras/road.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from falls.kit import lump, pack, hexed, mix, SCALE
S3 = lambda far, a, b, c: (a, b, c)[far]
WHITE, RED, GREEN, BLUE, YEL, WOOD, WOODD, TILE, SACK, SACKD, EARTH, STONE, STONED, DARK, GUADUA, SKIN = '#f1ece0', '#b23a30', '#2f6b4a', '#2f6494', '#dfa92e', '#8a6746', '#5e452f', '#a8583c', '#cdb58a', '#a98f64', '#7b5c40', '#8d887d', '#6d695f', '#2a2622', '#c2b062', '#a87452'


def soft(m, far, at, size, col, seed=3, rough=.05, top=None): lump(m, at, size, seed, S3(far, 14, 9, 6), col, top, rough)
def sacks(m, far, x, z, n=(4, 3, 2), y=0, yaw=0):      # fique sacks laid crosswise, layer on layer
    ca, sa = math.cos(yaw), math.sin(yaw)
    for j in range(n[2]):
        for i in range(n[0] - j):
            for k in range(1 if far == 2 else max(1, n[1] - j)):
                u, v = (i - (n[0] - j - 1) / 2) * .62, (k - (max(1, n[1] - j) - 1) / 2) * .92; soft(m, far, (x + u * ca + v * sa, y + .17 + j * .30, z - u * sa + v * ca), (.33, .19, .47), hexed(mix(SACK, SACKD, ((i * 37 + k * 53 + j * 71) % 10) / 14)), 3 + i, .04)


def farmer(m, far, x, z, yaw=0, ruana='#7a4a32', hat='#e3d5ae', arm=0, y=0):      # a ruana, a straw hat, rubber boots
    s = S3(far, 12, 8, 5); ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, b, c: (x + a * ca + c * sa, y + b, z - a * sa + c * ca)
    for q in (-.10, .10): m.rod(T(q, 0, 0), T(q, .84, 0), .075, .085, S3(far, 7, 5, 4), '#33404e'); m.rod(T(q, 0, 0), T(q, .34, 0), .092, .092, S3(far, 7, 5, 4), '#26282a'); m.box(*T(q, 0, -.06), .13, .09, .27, '#26282a', yaw)
    m.lathe(*T(0, 0, 0), [(.40, .74, hexed(mix(ruana, DARK, .25))), (.38, .80), (.33, 1.06), (.27, 1.30), (.17, 1.46), (.08, 1.53)], s, ruana)
    if far < 2: m.lathe(*T(0, 0, 0), [(.392, .83, '#b7a27c'), (.372, .89, '#b7a27c')], s, '#b7a27c')
    m.ball(*T(0, 1.63, -.02), .108, SKIN, s); m.lathe(*T(0, 0, 0), [(.235, 1.685), (.225, 1.71), (.115, 1.715), (.105, 1.81), (.05, 1.845), (.001, 1.85)], s, hat); m.lathe(*T(0, 0, 0), [(.118, 1.716, DARK), (.113, 1.745, DARK)], s, DARK)
    if arm: a = T(.24, 1.24, -.06); b = T(.40, 1.50, -.26); c = T(.38, 1.86, -.30); m.rod(a, b, .06, .05, 6, ruana); m.rod(b, c, .042, .036, 6, SKIN); m.ball(*c, .055, SKIN, 6)
    else: m.rod(T(.24, 1.02, -.20), T(.20, .84, -.36), .045, .038, 5, SKIN); m.rod(T(-.24, 1.02, -.20), T(-.20, .84, -.36), .045, .038, 5, SKIN)


def beast(m, far, x, z, yaw, col, load='sacks', head=0, long_=1.0):      # a mule: barrel, legs, neck, long ears
    ca, sa = math.cos(yaw), math.sin(yaw); T = lambda a, b, c: (x + a * ca + c * sa, b, z - a * sa + c * ca); n = S3(far, 10, 7, 5); D = hexed(mix(col, DARK, .55)); P = hexed(mix(col, '#d8c8b0', .55))
    R = lambda a, b, r0, r1, c=col: m.rod(T(*a), T(*b), r0, r1, n, c); R((0, .98, .52), (0, 1.0, -.50), .285, .29); m.ball(*T(0, .99, .55), .295, col, n + 2); m.ball(*T(0, 1.0, -.52), .30, col, n + 2)
    for a in (-.15, .15):
        for c, k in ((-.56, 1), (.58, -1)): R((a, .92, c), (a, .47, c + .03 * k), .125, .062); R((a, .48, c + .03 * k), (a, .06, c), .055, .042, D); R((a, .07, c), (a, 0, c - .02), .062, .07, DARK)
    R((0, 1.10, -.66), (0, 1.52 - head * .5, -1.06), .20, .125); q = (0, 1.56 - head * .5, -1.06); R(q, (0, q[1] - .30, q[2] - .36), .125, .075); m.ball(*T(0, q[1] - .30, q[2] - .37), .085, P, n)
    for a in (-.06, .06): R((a, q[1] + .05, q[2] + .03), (a * 1.9, q[1] + .33, q[2] + .08), .042, .012, D)
    R((0, 1.22, -.70), (0, 1.62 - head * .5, -1.00), .055, .05, D); R((0, 1.12, .80), (0, .55, .93), .05, .03, D)
    if load:
        m.box(*T(0, 1.24, .02), .56, .07, .92, '#8d3b2c', yaw); m.box(*T(0, 1.30, .02), .40, .05, .74, '#d9c48f', yaw)
        for a in (-.42, .42):
            if load == 'sacks': soft(m, far, T(a, 1.12, .02), (.20 + abs(sa) * .27, .28, .47 - abs(sa) * .27), SACK if a > 0 else hexed(mix(SACK, SACKD, .5)), 5, .04)
            else: m.lathe(*T(a, .82, -.2), [(.001, 0), (.15, .01), (.15, .42), (.08, .52), (.09, .60)], n, '#b9bec0', gloss=.4); m.lathe(*T(a, .82, .2), [(.001, 0), (.15, .01), (.15, .42), (.08, .52), (.09, .60)], n, '#b9bec0', gloss=.4)
        if load == 'sacks': soft(m, far, T(0, 1.46, .02), (.24, .16, .42), hexed(mix(SACK, SACKD, .25)), 8, .04)


def mulas(far):      # along x: four mules in a row, a muleteer before and one behind
    m = M(5)
    for k, (c, l) in enumerate((('#5d4433', 'sacks'), ('#8a7358', 'sacks'), ('#3f3029', 'cans'), ('#75563f', 'sacks'))): beast(m, far, -4.2 + 2.9 * k, .12 * math.sin(k * 2.3), math.pi / 2, c, l, .1 * (k % 2))
    farmer(m, far, -7.0, -.3, math.pi / 2, '#6e3b2c', arm=1); farmer(m, far, 7.0, .4, math.pi / 2, '#3d5266'); return m


def patio(far):      # the drying floor: coffee raked in long rows, a sliding roof, sacks, two at work
    m = M(6); m.box(0, -.8, 0, 13, .92, 8, '#cfc7b6')
    for z in (-4, 4): m.box(0, .12, z, 13, .16, .22, WHITE)
    for x in (-6.5, 6.5): m.box(x, .12, 0, .22, .16, 8.2, WHITE)
    rows = S3(far, 15, 9, 1); V = 7.2 / rows
    for k in range(rows):
        z = -3.6 + (k + .5) * V; c = hexed(mix('#b98d4e', '#8f5f34', ((k * 31) % 7) / 8)); m.quad((-6.1, .15, z - V * .46), (-6.1, .27, z), (2.2, .27, z), (2.2, .15, z - V * .46), c); m.quad((-6.1, .27, z), (-6.1, .15, z + V * .46), (2.2, .15, z + V * .46), (2.2, .27, z), hexed(mix(c, DARK, .16)))
    for z in (-3.7, 0, 3.7): m.box(4.4, .12, z, 3.6, .10, .10, WOODD)      # the roof that slides over it when it rains
    for x in (2.8, 6.0): [m.box(x, .1, z, .12, 1.3, .12, WOOD) for z in (-3.7, 3.7)]
    n = S3(far, 12, 6, 1)
    for k in range(n): a = 2.55 + k * 3.7 / n; m.quad((a, 1.42, -4.1), (a, 2.0, 0), (a + 3.7 / n, 2.0 + .03 * (k % 2), 0), (a + 3.7 / n, 1.42, -4.1), hexed(mix('#b4b9b8', '#8d6a55', (k * 3 % 5) / 7)), both=True); m.quad((a, 2.0, 0), (a, 1.42, 4.1), (a + 3.7 / n, 1.42, 4.1), (a + 3.7 / n, 2.0, 0), hexed(mix('#a4a9a8', '#8d6a55', (k * 3 % 5) / 7)), both=True)
    sacks(m, far, 4.4, .4, (4, 2, 3), .14); farmer(m, far, -2.6, -1.2, 2.4, '#8b5a38', y=.14); m.rod((-2.75, 1.0, -1.55), (-3.9, .25, -2.4), .02, .02, 5, WOOD); m.box(-3.95, .2, -2.45, .7, .09, .05, WOOD, .6)
    farmer(m, far, 1.2, 2.2, -.6, '#4b5a3a', y=.14); return m


def puesto(far):      # a roadside stall of guadua: sacks of coffee, plantains hung from the beam, a scale
    m = M(7); n = S3(far, 8, 6, 4)
    for x in (-2.1, 2.1):
        for z, h in ((-1.3, 2.75), (1.3, 2.35)): m.rod((x, -.4, z), (x, h, z), .075, .065, n, GUADUA); [m.lathe(x, y, z, [(.083, 0, '#8d7c3c'), (.083, .035, '#8d7c3c')], n, '#8d7c3c') for y in (.5, 1.1, 1.7) if far == 0]
    q = S3(far, 13, 7, 1)
    for k in range(q): a = -2.6 + 5.2 * k / q; b = a + 5.2 / q; c = hexed(mix('#8b6b45', '#b69a63', (k * 5 % 7) / 7)); [m.quad((a, 2.50, s * 2.1), (a, 3.45, 0), (b, 3.45 + .03 * (k % 2), 0), (b, 2.50 + .03 * (k % 2), s * 2.1), c, both=True) for s in (-1, 1)]
    for x in (-2.6, 2.6): m.quad((x, 2.50, -2.0), (x, 2.50, 2.0), (x, 3.40, .02), (x, 3.40, -.02), '#8a7448', both=True)
    m.box(0, 2.36, -2.06, 5.3, .16, .07, RED); m.box(0, 2.62, -2.10, 2.6, .52, .05, '#f1ece0')
    m.rod((-2.2, 2.62, -1.3), (2.2, 2.62, -1.3), .05, .05, n, GUADUA); m.box(0, .0, -.95, 3.5, .08, .7, WOOD); m.box(0, .78, -.95, 3.7, .08, .8, WOOD); [m.box(x, 0, -.95, .08, .8, .6, WOODD) for x in (-1.6, 1.6)]
    for k in range(S3(far, 5, 4, 3)):
        x = -1.6 + 3.2 * k / S3(far, 4, 3, 2); y = 2.0 + .1 * (k % 2); m.rod((x, 2.62, -1.3), (x, y - .35, -1.3), .025, .03, 4, '#5d6d2c')
        for j in range(S3(far, 9, 5, 3)): a = j * 2.4; m.rod((x + .06 * math.cos(a), y - .06 * j, -1.3 + .06 * math.sin(a)), (x + .20 * math.cos(a), y + .12 - .06 * j, -1.3 + .20 * math.sin(a)), .035, .018, 5, '#8fa838' if k % 2 else '#d8b338')
    for x, c in ((-1.2, '#b03a2c'), (-.55, '#e0862c'), (.1, '#8fa838'), (.75, '#d9b53a')):
        m.box(x, .86, -.95, .56, .14, .5, WOODD); [m.ball(x + dx, 1.03, -.95 + dz, .09, c, S3(far, 7, 5, 4)) for dx in (-.16, 0, .16) for dz in (-.13, .13)]
    sacks(m, far, 1.5, .5, (3, 2, 2)); farmer(m, far, -.5, .1, 0, '#2f5a6a', arm=1); return m


def cantinas(far):      # milk churns on their stand, more on the ground, a dog that waits with them
    m = M(8); n = S3(far, 12, 8, 6); m.box(0, .55, 0, 2.7, .09, .85, WOOD); [m.box(x, -.3, z, .11, .86, .11, WOODD) for x in (-1.2, 1.2) for z in (-.32, .32)]
    P = [(.001, 0), (.20, .01), (.205, .50), (.20, .53), (.115, .66), (.115, .72), (.15, .73), (.15, .78), (.001, .80)]
    for x, y, z in ((-.95, .64, 0), (-.48, .64, .06), (0, .64, -.05), (.48, .64, .04), (.95, .64, 0), (-1.75, 0, -.2), (1.75, 0, .1)): m.lathe(x, y, z, P, n, '#c3c8ca' if (x * 7) % 2 > .6 else '#aab1b4', gloss=.45); m.ring(x, y + .60, z, .19, .012, 8, '#8e9699', axis=(0, 1, 0), sides=3) if far == 0 else None
    c = '#a8783f'; soft(m, far, (2.6, .30, -.5), (.13, .15, .26), c); m.rod((2.6, .42, -.68), (2.6, .60, -.80), .07, .06, 6, c); m.ball(2.6, .64, -.86, .085, c, 7); m.rod((2.6, .62, -.90), (2.6, .58, -1.02), .045, .03, 5, '#e2d4bc'); [m.rod((2.6 + a, 0, b), (2.6 + a, .28, b), .025, .035, 4, c) for a in (-.08, .08) for b in (-.70, -.32)]; [m.rod((2.6 + a, .70, -.82), (2.6 + a * 1.5, .80, -.80), .03, .008, 4, '#5e4326') for a in (-.05, .05)]; return m


def hortensias(far):      # a long flower house of plastic on guadua, rows of hydrangeas before it, buckets of cut ones
    m = M(9); L = 17; n = S3(far, 9, 5, 2); seg = S3(far, 10, 6, 4); arc = [(math.cos(math.pi * i / seg) * 3.6, 1.3 + math.sin(math.pi * i / seg) * 1.9) for i in range(seg + 1)]
    for k in range(n):
        x0, x1 = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n
        for i in range(seg): (z0, y0), (z1, y1) = arc[i], arc[i + 1]; c = hexed(mix('#e9efec', '#c3d2cc', .5 + .5 * math.sin(k * 2.1 + i))); m.quad((x0, y0, 3 + z0), (x0, y1, 3 + z1), (x1, y1, 3 + z1), (x1, y0, 3 + z0), c, gloss=.35, both=True)
        for z in (-.6, 6.6): m.rod((x0, -.6, z), (x0, 1.3, z), .06, .06, 5, GUADUA)
    for x in (-L / 2, L / 2): m.quad((x, 1.3, -.6), (x, 1.3, 6.6), (x, 3.0, 4.2), (x, 3.0, 1.8), '#dfe8e4', both=True)
    C = ('#6f86c9', '#93a8dc', '#c77fae', '#e6dfe6', '#7a6cc0')
    for r in range(2 if far == 2 else 3):
        for k in range(S3(far, 15, 11, 7)):
            x = -L / 2 + (k + .5) * L / S3(far, 15, 11, 7); z = -1.7 - r * 1.35; soft(m, far, (x, .38, z), (.52, .48, .52), hexed(mix('#3f6b2e', '#5b8a3a', (k * 3 % 5) / 5)), 4 + k % 5, .12)
            for j in range(S3(far, 6, 3, 2)): a = j * 2.4 + k; m.ball(x + .32 * math.cos(a), .68 + .10 * math.sin(j * 1.7), z + .32 * math.sin(a), .17, C[(k // 3 + r) % 5], S3(far, 7, 5, 4))
    farmer(m, far, 3.4, -2.35, 1.2, '#94503a'); return m


def papa(far):      # a potato field at harvest: dark ridges, the haulm still green on half of them, sacks standing full
    m = M(10); W, D = 24, 15; n = S3(far, 13, 9, 5)
    for k in range(n):
        z = -D / 2 + (k + .5) * D / n; h = D / n * .5; c = hexed(mix('#4a3527', '#5f4532', (k * 3 % 5) / 5)); m.quad((-W / 2, -.1, z - h), (-W / 2, .34, z), (W / 2, .34, z), (W / 2, -.1, z - h), c); m.quad((-W / 2, .34, z), (-W / 2, -.1, z + h), (W / 2, -.1, z + h), (W / 2, .34, z), hexed(mix(c, DARK, .25)))
        if k > n * .42:
            q = S3(far, 22, 11, 5); [soft(m, max(1, far), (-W / 2 + (i + .5) * W / q + .15 * math.sin(i * 5 + k), .50, z), (.44 * (1 if far < 2 else 1.8), .27, .36), hexed(mix('#3f5f2c', '#6b8a40', ((i * 7 + k * 5) % 9) / 9)), 4 + (i + k) % 6, .16) for i in range(q)]
    m.box(0, -1.2, 0, W, 1.12, D, '#4a3527'); r = np.random.default_rng(4)
    for i in range(S3(far, 11, 8, 5)): x, z = -W / 2 + 2 + i * 1.9, -D / 2 + 1.0 + 1.1 * (i % 3); soft(m, far, (x, .72, z), (.29, .48, .27), hexed(mix(SACK, '#b8562f', .25 * (i % 3))), 6 + i % 4, .05); m.ball(x, 1.2, z, .10, SACKD, 6)
    farmer(m, far, -3, 0, .4, '#6a4a7a', y=.3); farmer(m, far, 2.4, -1.4, 2.8, '#7d4a2c', y=.3); m.rod((2.9, 1.1, -1.2), (3.3, .3, -.5), .022, .022, 5, WOOD); return m


def oso(far):      # the spectacled bear, sitting up over a bromeliad, looking at who comes
    m = M(12); s = S3(far, 18, 11, 7); F, F2, CR = '#1e1b19', '#2d2824', '#e3d2ab'; L = lambda at, size, c=F, k=4, r=.05: lump(m, at, size, k, s, c, F2 if c == F else None, r, topfrom=.55)
    L((0, .52, .12), (.44, .56, .42)); L((0, .98, -.02), (.34, .36, .31), F, 6); m.ball(0, 1.38, -.12, .235, F, s, sy=.95); m.ball(0, 1.32, -.31, .115, CR, s, sy=.82); m.ball(0, 1.355, -.415, .042, '#120f0d', 7)
    for a in (-1, 1): m.ball(a * .175, 1.56, -.05, .075, F, 8); m.rod((a * .30, 1.10, -.08), (a * .36, .72, -.38), .125, .095, S3(far, 9, 7, 5), F); m.ball(a * .36, .68, -.42, .10, F2, 8); L((a * .34, .24, -.30), (.19, .22, .36), F, 5); m.ball(a * .36, .17, -.63, .12, '#3a322b', 8); m.ring(a * .092, 1.415, -.315, .056, .021, S3(far, 12, 8, 6), CR, axis=(a * .32, .22, -1), sides=4); m.ball(a * .092, 1.415, -.335, .020, '#0c0a09', 6, gloss=.7)
    lump(m, (0, 1.12, -.29), (.13, .17, .07), 5, max(6, s // 2), CR, None, .1)
    for k in range(S3(far, 14, 9, 6)): a = k * 2.4; m.rod((.1, .55, -.48), (.1 + .42 * math.cos(a), .72 + .22 * math.sin(k * 1.3), -.5 + .30 * math.sin(a)), .035, .005, 4, '#7d9a3e' if k % 3 else '#b3472f')
    return m


def derrumbe(far):      # a slip being cleared: a small yellow digger, its driver, cones, a striped barrier, the heap
    m = M(13); Y, n = '#e0a21c', S3(far, 10, 7, 5)
    for z in (-.75, .75): m.box(0, 0, z, 2.7, .62, .42, '#2b2c2d'); [m.lathe(x, .31, z - .23, [(.001, 0), (.25, .001), (.25, .46), (.001, .461)], n, '#55585a', axis=(0, 0, 1)) for x in (-1.1, 0, 1.1)]
    m.box(0, .62, 0, 1.0, .18, 1.2, '#3a3b3c'); m.box(.35, .80, 0, 2.0, .75, 1.5, Y); m.box(.95, 1.55, .0, .8, .30, 1.4, '#c48a14'); m.box(-.35, 1.0, .42, .95, 1.35, .75, Y); m.box(-.38, 1.55, .42, 1.0, .72, .78, '#223038', gloss=.6); m.box(-.35, 2.34, .42, 1.05, .08, .85, Y)
    m.rod((-.5, 1.1, -.35), (-2.2, 2.38, -.35), .16, .13, 6, Y); m.rod((-2.2, 2.38, -.35), (-3.5, 1.4, -.35), .13, .10, 6, Y); m.rod((-.9, 1.0, -.35), (-1.7, 1.85, -.35), .06, .05, 6, '#c9cdd0'); m.box(-3.65, .85, -.35, .55, .65, .75, '#4a4c4e')
    for k in range(S3(far, 15, 9, 4)): a = k * 2.4; q = math.sqrt((k + .3) / 15); lump(m, (-5.2 + 2.6 * q * math.cos(a), .55 * (1 - q) + .10, .6 + 2.1 * q * math.sin(a)), (1.15 - .45 * q, .85 - .45 * q, 1.0 - .4 * q), 23 + k, S3(far, 10, 7, 5), hexed(mix(EARTH, '#5d4430', (k * 3 % 5) / 6)), '#8b6a4a', .38)
    [lump(m, (-5.2 + 3.1 * math.cos(k * 1.7), .22, .3 + 2.3 * math.sin(k * 2.1)), (.34 + .14 * (k % 3), .30, .36), 40 + k, S3(far, 9, 6, 5), STONED if k % 2 else STONE, None, .3) for k in range(S3(far, 12, 7, 3))]
    for k in range(4): x = -6.8 + 4.2 * k; m.box(x, 0, -3.0, .38, .05, .38, '#2c2c2c'); m.lathe(x, .05, -3.0, [(.15, 0, '#e2571e'), (.105, .24, '#e2571e'), (.10, .25, '#f2f0ea'), (.07, .40, '#f2f0ea'), (.065, .41, '#e2571e'), (.025, .62, '#e2571e')], S3(far, 9, 6, 5), '#e2571e')
    for k in range(8): m.box(2.2 + k * .3, .72, -2.95, .30, .26, .05, '#e2571e' if k % 2 else '#f2f0ea')
    [m.box(x, 0, -2.95, .07, .85, .4, '#4a4c4e') for x in (2.3, 4.2)]; farmer(m, far, 1.0, -2.6, .3, '#e2571e', '#f0c62a', arm=1); return m


def refugio(far):      # the moor's refuge: thick lime-washed walls, a deep roof of tussock straw, a door and window painted blue
    m = M(14); W, D, H, R = 8.4, 5.6, 2.25, 2.5; m.box(0, -1.6, 0, W + .3, 1.72, D + .3, STONE); m.box(0, 0, 0, W, H, D, '#ece5d6'); m.box(0, .02, 0, W + .05, .55, D + .05, '#6d8a9e')
    for x in (-W / 2, W / 2): [m.quad((x, H, -D / 2), (x, H, D / 2), (x, H + R * .92, .03), (x, H + R * .92, -.03), '#e2dac9', both=True)]
    n = S3(far, 6, 4, 1); ex = .85
    for sd in (-1, 1):
        for k in range(n):      # courses of straw, each lapping the one below
            t0, t1 = k / n, (k + 1) / n; z0, z1 = sd * (D / 2 + .85) * (1 - t0), sd * (D / 2 + .85) * (1 - t1); y0, y1 = H - .42 + (R + .42) * t0, H - .42 + (R + .42) * t1; c = hexed(mix('#9a8350', '#c2a86c', .3 + .5 * ((k * 3) % 5) / 5)); q = S3(far, 14, 7, 1)
            for i in range(q): a, b = -W / 2 - ex + (W + 2 * ex) * i / q, -W / 2 - ex + (W + 2 * ex) * (i + 1) / q; j = .06 * math.sin(i * 2.7 + k * 1.9); cc = hexed(mix(c, '#7a6640', .35 * ((i * 5 + k * 3) % 4) / 4)); P = [(a, y0 + .20 + j, z0), (b, y0 + .20 - j, z0), (b, y1 + .20, z1), (a, y1 + .20, z1)]; P = P if sd < 0 else [P[1], P[0], P[3], P[2]]; m.quad(P[0], P[3], P[2], P[1], cc); E = [(a, y0 - .04, z0 * .985), (b, y0 - .04, z0 * .985), (b, y0 + .20 - j, z0), (a, y0 + .20 + j, z0)]; E = E if sd < 0 else [E[1], E[0], E[3], E[2]]; m.quad(E[0], E[3], E[2], E[1], hexed(mix(cc, DARK, .3)))
        for x in (-W / 2 - ex, W / 2 + ex): m.quad((x, H - .46, sd * (D / 2 + .85)), (x, H - .22, sd * (D / 2 + .85)), (x, H + R + .20, 0), (x, H + R - .06, 0), '#7a6640', both=True)
    m.rod((-W / 2 - ex, H + R + .22, 0), (W / 2 + ex, H + R + .22, 0), .17, .17, S3(far, 8, 6, 4), '#8a7448')
    m.box(-.2, .1, -D / 2 - .05, 1.1, 1.95, .10, BLUE); m.box(-.2, .1, -D / 2 - .03, 1.34, 2.08, .08, '#e8dfcc')
    for x in (-2.7, 2.4): m.box(x, .95, -D / 2 - .04, 1.15, .95, .08, WHITE); m.box(x, 1.02, -D / 2 - .06, .95, .80, .08, '#26343c', gloss=.6); m.box(x, 1.02, -D / 2 - .09, .05, .8, .05, BLUE); [m.box(x + s * .82, .95, -D / 2 - .08, .46, .95, .06, BLUE) for s in (-1, 1)]
    m.box(W / 2 - .9, H + .4, .9, .75, 2.7, .75, STONE); m.box(2.3, 0, -D / 2 - .75, 1.9, .42, .38, WOOD)
    for k in range(S3(far, 16, 8, 0)): m.rod((-W / 2 + .5 + .19 * (k % 8), .12 + .18 * (k // 8), -D / 2 - .05), (-W / 2 + .5 + .19 * (k % 8), .12 + .18 * (k // 8), -D / 2 - .62), .085, .085, 6, hexed(mix('#a08058', WOODD, (k * 3 % 5) / 6)))
    farmer(m, far, 1.0, -D / 2 - 1.3, .2, '#5a3f5e', arm=1); return m


def mirador(far):      # a deck of planks over the drop, a rail, a bench, a board; open to the view (its back, +z)
    m = M(15); W, D = 9, 5; n = S3(far, 18, 9, 1)
    for k in range(n): x = -W / 2 + (k + .5) * W / n; m.box(x, .10, 0, W / n * .93, .08, D, hexed(mix(WOOD, '#a98a64', (k * 7 % 5) / 5)))
    m.box(0, -.05, -D / 2 + .2, W, .16, .16, WOODD); m.box(0, -.05, D / 2 - .2, W, .16, .16, WOODD)
    for x in (-W / 2 + .1, -W / 4, 0, W / 4, W / 2 - .1): m.rod((x, -4.2, D / 2 - .25), (x, 1.25, D / 2 - .1), .09, .07, S3(far, 7, 5, 4), GUADUA)
    for y in (.52, .85, 1.18): m.rod((-W / 2, y, D / 2 - .12), (W / 2, y, D / 2 - .12), .045, .045, 5, GUADUA); [m.rod((x, y, -D / 2 + .8), (x, y, D / 2 - .12), .045, .045, 5, GUADUA) for x in (-W / 2 + .06, W / 2 - .06)]
    for x in (-W / 2 + .06, W / 2 - .06): m.rod((x, -.8, -D / 2 + .8), (x, 1.25, -D / 2 + .8), .07, .07, 6, GUADUA)
    m.box(-2.2, .18, .6, 2.0, .40, .42, WOODD); m.box(-2.2, .56, .6, 2.2, .07, .52, WOOD); m.box(2.9, .18, 1.3, .1, .95, .1, WOODD); m.quad((2.2, 1.0, 1.05), (2.2, 1.35, 1.6), (3.6, 1.35, 1.6), (3.6, 1.0, 1.05), '#2f6b4a', both=True)
    farmer(m, far, .7, 1.7, math.pi, '#355a78', arm=1, y=.18); farmer(m, far, 1.5, 1.6, math.pi - .3, '#7a5a34', y=.18); return m


def pretil(far):      # 5 m of a bridge's parapet, along x: coursed stone under a coping, a pier at one end; laid end to end round the bend
    m = M(16); L = 5.4; n = S3(far, 7, 4, 1); rows = S3(far, 3, 2, 1)
    for j in range(rows):
        for k in range(n): w = L / n; m.box(-L / 2 + (k + .5) * w, -.4 + j * 1.1 / rows, 0, w * .97, 1.1 / rows * .97, .42 + .03 * ((k * 3 + j) % 3), hexed(mix(STONE, STONED, ((k * 37 + j * 53) % 10) / 10)))
    m.box(0, -2.4, 0, L, 2.0, .5, STONED); m.box(0, .70, 0, L + .1, .13, .58, '#a5a095'); m.box(-L / 2, -2.4, 0, .62, 3.35, .62, STONE); m.box(-L / 2, .95, 0, .76, .12, .76, '#a5a095'); return m


def laguna(far):      # a tarn of the moor: dark still water, moss and stones round it, tufts in its shallows
    m = M(17); n = S3(far, 40, 24, 14); R = lambda a: 1 + .16 * math.sin(a * 2 + 1) + .09 * math.sin(a * 3 + 2) + .05 * math.sin(a * 5); E = [(math.cos(2 * math.pi * k / n) * 15 * R(2 * math.pi * k / n), math.sin(2 * math.pi * k / n) * 9 * R(2 * math.pi * k / n)) for k in range(n)]
    m.add([(0, .16, 0)] + [(x, .16, z) for x, z in E], [(0, 1, 0)] * (n + 1), np.array([rgb('#27404a')] + [rgb('#4b6a70') * (1 + .12 * math.sin(k * 1.9)) for k in range(n)]), [i for k in range(n) for i in (0, 1 + (k + 1) % n, 1 + k)], gloss=.95)
    ring = lambda q, y: [(x * q, y, z * q) for x, z in E]      # (its shore: wet moss, then a low bank that goes under the ground's own grass)
    for (q0, y0, c0), (q1, y1, c1) in (((.97, .14, '#3a3f2a'), (1.02, .24, '#57602f')), ((1.02, .24, '#57602f'), (1.07, .20, '#8a7f4a')), ((1.07, .20, '#8a7f4a'), (1.16, -.7, '#8a7f4a'))):
        m.add(ring(q0, y0) + ring(q1, y1), [(0, 1, 0)] * (2 * n), np.array([rgb(c0) * (.88 + .2 * math.sin(k * 2.3)) for k in range(n)] + [rgb(c1) * (.88 + .2 * math.sin(k * 2.3)) for k in range(n)]), [i for k in range(n) for i in (k, (k + 1) % n, n + k, (k + 1) % n, n + (k + 1) % n, n + k)])
    for k in range(S3(far, 96, 52, 26)):      # (tussocks of the moor's own grass all round, so that no bare rim shows)
        i = int(k * 17.7) % n; q = 1.05 + .10 * abs(math.sin(k * 5.3)); u = (k * .37) % 1; x, z = (E[i][0] * (1 - u) + E[(i + 1) % n][0] * u) * q, (E[i][1] * (1 - u) + E[(i + 1) % n][1] * u) * q; tall = .55 + .3 * math.sin(k * 2.1)
        for j in range(S3(far, 9, 6, 4)): b = j * 2.4 + k; m.rod((x + .1 * math.cos(b), -.15, z + .1 * math.sin(b)), (x + .38 * math.cos(b), .15 + tall * (.8 + .2 * math.sin(j)), z + .38 * math.sin(b)), .05, .004, 3, hexed(mix('#8a7a42', '#cdbb80', ((j + k) % 5) / 5)))
    for k in range(S3(far, 26, 14, 7)):
        a = k * 2.4; q = 1.02 + .05 * math.sin(k * 3.1); i = int(a / 6.283 * n) % n; x, z = E[i][0] * q, E[i][1] * q
        if k % 3: soft(m, far, (x, .22, z), (.42 + .3 * (k % 2), .26, .36), STONE if k % 2 else STONED, 20 + k % 7, .16, '#7d8a4a')
        else:
            for j in range(S3(far, 12, 7, 4)): b = j * 2.4; m.rod((x, .1, z), (x + .42 * math.cos(b), 1.0 + .25 * math.sin(j), z + .42 * math.sin(b)), .035, .004, 3, hexed(mix('#a8924e', '#c9b77a', (j % 4) / 4)))
    return m


def venados(far):      # two white-tailed deer of the moor, one with its head up
    m = M(18); n = S3(far, 10, 7, 5)
    for x, z, y, h in ((-1.1, 0, .5, 0), (1.3, .7, -.7, 1)):
        ca, sa = math.cos(y), math.sin(y); T = lambda a, b, c: (x + a * ca + c * sa, b, z - a * sa + c * ca); C, P = '#8f6b4a', '#e8dcc6'; m.rod(T(0, .80, .40), T(0, .82, -.36), .17, .18, n, C); m.ball(*T(0, .81, .42), .185, C, n); m.ball(*T(0, .82, -.38), .185, C, n); m.ball(*T(0, .86, .60), .075, P, 6)
        for a in (-.09, .09): [m.rod(T(a, .76, c), T(a, 0, c + .03), .062, .022, 5, C) for c in (-.40, .42)]
        e = (0, 1.32, -.66) if not h else (0, .42, -.92); m.rod(T(0, .92, -.46), T(*e), .11, .065, n, C); q = (0, e[1] - (.05 if not h else .20), e[2] - .22); m.rod(T(*e), T(*q), .075, .04, n, C); m.ball(*T(0, q[1], q[2] - .01), .04, DARK, 6); [m.rod(T(a, e[1] + .04, e[2] + .02), T(a * 2.6, e[1] + .19, e[2] + .05), .035, .01, 4, C) for a in (-.05, .05)]
        if not h: [m.rod(T(a, e[1] + .06, e[2]), T(a * 3.2, e[1] + .38, e[2] - .04), .016, .007, 4, '#c8b697') for a in (-.04, .04)]
    return m


def seto(far):      # 6 m of a hydrangea hedge, along x, as they line the farms' gates and the road
    m = M(19); C = ('#6f86c9', '#93a8dc', '#8f7fc6', '#c98fb8', '#e9e4ea'); n = S3(far, 5, 4, 3)
    for k in range(n):
        x = -3 + (k + .5) * 6 / n; h = .62 + .10 * math.sin(k * 2.3); soft(m, far, (x, h * .75, .1 * math.sin(k * 1.7)), (3.9 / n, h, .62), hexed(mix('#35602a', '#4f8036', (k * 3 % 5) / 5)), 4 + k % 5, .13)
        for j in range(S3(far, 9, 5, 3)): a = j * 2.4 + k; e = .35 + .55 * ((j * 5 + k) % 7) / 7; m.ball(x + .62 * math.cos(a) * (1 - .4 * e), h * .75 + h * e * .95, -.50 * abs(math.sin(a)) * (1.15 - .6 * e) if j % 3 else .4 * math.sin(a), S3(far, .15, .19, .27), C[(k * 2 + j) % 5], S3(far, 6, 5, 4))
    return m


def paradero(far):      # a country bus stop: three painted walls, a tin roof, a bench, two who wait and a hen
    m = M(20); m.box(0, -.9, 0, 4.6, 1.0, 2.5, '#b9b2a4'); m.box(0, .1, 1.05, 4.2, 2.15, .16, '#efe8d8'); m.box(0, .1, .95, 4.2, .75, .06, GREEN)
    for x in (-2.05, 2.05): m.box(x, .1, .35, .16, 2.15, 1.5, '#efe8d8'); m.box(x, .1, .35, .19, .75, 1.52, GREEN); m.rod((x, .1, -.95), (x, 2.3, -.95), .06, .06, 6, WOODD)
    n = S3(far, 14, 7, 1)
    for k in range(n): a = -2.5 + 5.0 * k / n; m.quad((a, 2.32, -1.4), (a, 2.56, 1.4), (a + 5.0 / n, 2.56 + .03 * (k % 2), 1.4), (a + 5.0 / n, 2.32 + .03 * (k % 2), -1.4), hexed(mix('#a8553c', '#c0714c', (k * 5 % 7) / 7)), both=True)
    m.box(0, 2.2, -1.38, 5.0, .16, .06, RED); m.box(0, .52, .62, 3.6, .08, .42, WOOD); [m.box(x, .1, .62, .1, .42, .38, WOODD) for x in (-1.5, 1.5)]
    farmer(m, far, -1.0, -.55, .3, '#6d5138', y=.1); farmer(m, far, 1.35, -.2, -.4, '#355a78', y=.1); sacks(m, far, .3, -.5, (2, 1, 1), .1)
    c = '#a4532e'; soft(m, far, (2.9, .24, -.7), (.10, .12, .17), c, 3, .03); m.rod((2.9, .28, -.82), (2.9, .42, -.88), .045, .035, 5, c); m.ball(2.9, .45, -.89, .042, c, 6); m.rod((2.9, .47, -.89), (2.9, .52, -.87), .022, .01, 4, '#c0281e'); m.rod((2.9, .26, -.56), (2.9, .42, -.46), .05, .02, 5, '#3a2a22'); [m.rod((2.9 + a, 0, -.7), (2.9 + a, .16, -.7), .012, .012, 4, '#d8a03a') for a in (-.04, .04)]; return m


KIT = {'lt_seto': seto, 'lt_paradero': paradero, 'lt_mulas': mulas, 'lt_patio': patio, 'lt_puesto': puesto, 'lt_cantinas': cantinas, 'lt_hortensias': hortensias, 'lt_papa': papa, 'lt_oso': oso, 'lt_derrumbe': derrumbe, 'lt_refugio': refugio, 'lt_mirador': mirador, 'lt_pretil': pretil, 'lt_laguna': laguna, 'lt_venados': venados}
for _k, _c, _a in (('a', '#6d5138', 0), ('b', '#355a78', 1), ('c', '#4d4a3a', 0)): KIT['lt_campesino' + _k] = (lambda c, a: lambda far: (lambda m: (farmer(m, far, 0, 0, 0, c, arm=a), m)[1])(M(1)))(_c, _a)

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'letras', 'road.json'); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/falls/bush.json')))['format'], 'positionScale': SCALE, 'note': 'Alto de Letras: what stands beside the road — tools/letras/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print(os.path.getsize(p) // 1024, 'kB', len(gzip.compress(open(p, 'rb').read(), 9, mtime=0)) // 1024, 'kB zipped', {k: v['triangles'] for k, v in A.items()})
