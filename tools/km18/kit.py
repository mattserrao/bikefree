#!/usr/bin/env python3
"""KM18's own things, in numpy, three levels each, in the placed models' format: a painted chiva, a tinto cart, a domino table, a music corner, a street goal, an arepa grill, a garden of
hummingbird feeders, a sloth on a yarumo. Who stands or sits at them is said beside the model ("people": [x, y, z, degrees, 's' standing | 'c' seated]) and drawn as the game's own figures.
  python3 tools/km18/kit.py      → models/km18/valle.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, rgb
from falls.kit import pack, cards, SCALE
RED, YEL, BLU, GRN, ORA, CREAM, WOOD, WOODD, IRON, TIRE, STEEL = '#c5302b', '#f0b62c', '#24569c', '#2a8580', '#e27a2c', '#f0e4c8', '#a8713f', '#6d472a', '#2b2e31', '#1e1f21', '#b9bcbc'
PEOPLE = {'kv_tinto': [[.95, 0, .35, -120, 's'], [-1.25, 0, -.5, 70, 's'], [-.9, 0, -1.35, 30, 's']], 'kv_domino': [[0, 0, -.95, 0, 'c'], [0, 0, .95, 180, 'c'], [-.95, 0, 0, 90, 'c'], [.95, 0, 0, -90, 'c'], [1.35, 0, 1.2, -130, 's']],
          'kv_musica': [[-1.5, 0, -1.4, 60, 's'], [-.5, 0, -1.9, -110, 's'], [1.5, 0, -.5, 200, 's']], 'kv_orquideas': [[2.35, 0, -.3, 200, 's'], [-.6, 0, -1.75, 10, 's']], 'kv_arepas': [[.2, 0, .75, 180, 's'], [-.7, 0, -1.3, 10, 's'], [.6, 0, -1.4, -15, 's']], 'kv_colibri': [[-1.5, 0, -2.2, 20, 's'], [1.2, 0, 1.55, 180, 'c'], [1.9, 0, 1.55, 180, 'c']]}


def wheel(m, x, z, r, far, w=.26):
    s = 1 if z > 0 else -1; m.lathe(x, r, z - s * w / 2, [(.02, 0, TIRE), (r, 0, TIRE), (r, w, TIRE), (r * .6, w, TIRE), (r * .55, w * .9, YEL), (.02, w * .95, RED)], 14 if far == 0 else 8, TIRE, axis=(0, 0, s))


def bands(m, x0, x1, y0, y1, z, far, seed=0):      # the painted flank: stripes, lozenges and suns, nobody's own pattern
    s = 1 if z > 0 else -1; q = lambda a, b, c, d, col, out=.04: m.quad(*((((a, c, z + s * out), (a, d, z + s * out), (b, d, z + s * out), (b, c, z + s * out)) if s < 0 else ((a, c, z + s * out), (b, c, z + s * out), (b, d, z + s * out), (a, d, z + s * out)))), col, both=True)
    H = y1 - y0; q(x0, x1, y0, y0 + H * .20, BLU); q(x0, x1, y0 + H * .20, y0 + H * .27, YEL); q(x0, x1, y0 + H * .27, y0 + H * .80, RED); q(x0, x1, y0 + H * .80, y0 + H * .87, YEL); q(x0, x1, y0 + H * .87, y1, GRN)
    if far == 2: return
    n = max(1, round((x1 - x0) / .62)); w = (x1 - x0) / n; cy = y0 + H * .535
    for i in range(n):
        cx = x0 + (i + .5) * w; h = H * .23; a = [(cx, cy - h), (cx + w * .42, cy), (cx, cy + h), (cx - w * .42, cy)]
        for k, (c, o) in enumerate(((YEL, .06), (BLU if i % 2 else GRN, .08), (CREAM, .10))[:3 if far == 0 else 2]): f = 1 - k * .33; m.quad(*[(cx + (u - cx) * f, cy + (v - cy) * f, z + s * o) for u, v in a], c, both=True)


def chiva(far):      # a mountain bus with open benches, its long side the front (−z); 8.6 m
    m = M(5); L, W = 8.6, 2.36; x0 = -L / 2
    m.box(-.1, .52, 0, L - .5, .26, W - .5, IRON); m.box(.55, .78, 0, 6.6, .16, W, WOODD)
    for x in (-2.75, 2.35):
        for z in (-W / 2 + .05, W / 2 - .05): wheel(m, x, z, .50, far)
    # the nose: bonnet, wings, lamps, a cream grille
    m.box(-3.62, .78, 0, 1.25, .78, 1.5, RED); m.box(-3.62, 1.56, 0, 1.15, .10, 1.25, YEL); m.box(-4.27, .86, 0, .06, .60, 1.1, CREAM); m.box(-4.38, .55, 0, .16, .20, W - .1, STEEL)
    for z in (-.86, .86): m.box(-2.95, 1.02, z * 1.15, 1.35, .12, .42, BLU)
    if far < 2: [m.ball(-4.28, 1.30, z, .15, '#fff3cf', 8) for z in (-.68, .68)]; [m.box(-4.31, .90 + .12 * i, 0, .03, .04, 1.05, RED) for i in range(5)]
    # the flanks below the benches, the cab's screen, the posts, the roof
    for z in (-W / 2, W / 2): m.box(.55, .78, z * .985, 6.6, .74, .06, RED); bands(m, -2.75, 3.85, .80, 1.52, z + (.03 if z > 0 else -.03) * .5, far)
    m.box(-2.86, .94, 0, .08, .62, W, RED); m.quad((-2.88, 1.56, -W / 2), (-2.72, 2.52, -W / 2), (-2.72, 2.52, W / 2), (-2.88, 1.56, W / 2), '#3c4a52', both=True); m.box(3.83, .94, 0, .08, 1.62, W, RED)
    if far < 2: m.quad((3.88, 1.1, -.95), (3.88, 1.1, .95), (3.88, 2.4, .95), (3.88, 2.4, -.95), YEL, both=True); m.quad((3.90, 1.45, -.3), (3.90, 1.45, .3), (3.90, 2.05, .3), (3.90, 2.05, -.3), BLU, both=True)
    rows = [-2.05, -1.15, -.25, .65, 1.55, 2.45, 3.3]
    for i, x in enumerate(rows if far < 2 else rows[::3]):
        m.box(x, 1.20, 0, .42, .10, W - .16, WOOD); m.box(x + .24, 1.28, 0, .06, .62, W - .16, (YEL, GRN, ORA)[i % 3])
        for z in (-W / 2 + .04, W / 2 - .04): m.box(x + .24, .94, z, .08, 1.62, .08, (YEL, CREAM)[i % 2])
    m.box(.52, 2.54, 0, 7.0, .10, W + .24, RED); m.box(.52, 2.64, 0, 6.9, .05, W + .1, CREAM)
    for z in (-W / 2 - .13, W / 2 + .13): m.box(.52, 2.42, z, 7.0, .24, .03, YEL); [m.box(-2.75 + (i + .5) * 7 / 14, 2.44, z * 1.012, .24, .20, .02, (BLU, RED, GRN)[i % 3]) for i in range(14 if far == 0 else 0)]
    # the roof rack and what goes up the mountain: plantains, sacks, crates, a spare wheel
    for z in (-1.05, 1.05): m.box(.6, 2.98, z, 6.4, .05, .05, IRON); [m.box(x, 2.68, z, .05, .32, .05, IRON) for x in (-2.5, -.9, .7, 2.3, 3.7)]
    r = np.random.default_rng(8)
    for i in range(11 if far == 0 else 5):
        x, z = -2.2 + i * (.55 if far == 0 else 1.2), r.uniform(-.6, .6)
        if i % 3 == 0: [m.ball(x + r.uniform(-.25, .25), 2.86 + .12 * k, z + r.uniform(-.2, .2), .22, ('#5d8a2c', '#86a83a')[k % 2], 6, sy=.7) for k in range(3)]
        elif i % 3 == 1: m.ball(x, 2.95, z, .38, '#d8c79a', 8, sy=.72)
        else: m.box(x, 2.69, z, .55, .34, .42, WOOD); [m.ball(x + u, 3.06, z + v, .12, c, 6) for u, v, c in ((-.14, -.08, ORA), (.1, .06, YEL), (.02, -.1, RED))]
    if far < 2:      # the ladder at the back
        for z in (-.28, .28): m.box(4.02, .9, z, .05, 1.9, .05, CREAM)
        for k in range(6): m.box(4.02, 1.0 + k * .31, 0, .04, .04, .56, CREAM)
    return m


def parasol(m, x, z, h, r, cols, far):
    m.box(x, 0, z, .05, h, .05, CREAM); n = 8 if far < 2 else 6; P = lambda i, k, y: (x + math.cos(i / n * math.tau) * r * k, y, z + math.sin(i / n * math.tau) * r * k)
    for i in range(n): c = cols[i % len(cols)]; m.quad(P(i, .02, h + .34), P(i + 1, .02, h + .34), P(i + 1, 1, h), P(i, 1, h), c, both=True); m.quad(P(i, 1, h), P(i + 1, 1, h), P(i + 1, 1, h - .16), P(i, 1, h - .16), cols[(i + 1) % len(cols)], both=True)


def tinto(far):      # the coffee man's cart: thermos flasks in a crate, a tray of little cups, a parasol
    m = M(6); m.box(0, .42, 0, 1.15, .42, .62, BLU); m.box(0, .84, 0, 1.25, .05, .72, CREAM); bands(m, -.57, .57, .44, .82, -.31, far); parasol(m, .1, .1, 2.15, 1.15, (RED, CREAM), far)
    for x in (-.38, .38): wheel(m, x, -.30, .24, far, .06); wheel(m, x, .30, .24, far, .06)
    for i in range(5 if far < 2 else 2): m.lathe(-.42 + i * .19, .89, .12, [(.07, 0), (.07, .30), (.05, .33), (.05, .38), (.01, .39)], 8, (RED, GRN, BLU, ORA, STEEL)[i])
    if far == 0: m.box(.2, .89, -.18, .5, .03, .26, STEEL); [m.lathe(.02 + (i % 4) * .12, .92, -.24 + (i // 4) * .12, [(.025, 0), (.035, .07)], 6, CREAM) for i in range(8)]
    m.rod((.55, .78, .2), (.95, .95, .2), .02, .02, 5, IRON); return m


def chair(m, x, z, a, c):      # a plastic chair, its back away from the table
    ca, sa = math.cos(a), math.sin(a); T = lambda u, v: (x + u * ca + v * sa, z - u * sa + v * ca)
    for u in (-.2, .2):
        for v in (-.2, .2): p = T(u, v); m.box(p[0], 0, p[1], .04, .43, .04, c, a)
    m.box(x, .42, z, .46, .04, .46, c, a); p = T(0, .22); m.box(p[0], .46, p[1], .44, .42, .04, c, a)


def domino(far):      # a table on the pavement on a Sunday, four players, one who knows better
    m = M(7); m.box(0, .70, 0, .92, .05, .92, WOOD); [m.box(x, 0, z, .05, .70, .05, WOODD) for x in (-.4, .4) for z in (-.4, .4)]
    for x, z, a in ((0, -.95, math.pi), (0, .95, 0), (-.95, 0, -math.pi / 2), (.95, 0, math.pi / 2)): chair(m, x, z, a, '#f2f0ea' if x else RED)
    if far == 0:
        r = np.random.default_rng(3); x, z = -.28, -.1
        for i in range(9): m.box(x, .75, z, .10, .015, .05, '#f6f2e6', 0 if i % 4 else 1.57); x += .085 if i < 6 else 0; z += .02 if i < 6 else .09
        for x, z in ((.3, .3), (-.3, .32)): m.lathe(x, .75, z, [(.03, 0), (.03, .16), (.012, .2), (.012, .25)], 6, '#6b3d1c')
    return m


def musica(far):      # two tall loudspeakers painted by hand, a stool with the radio
    m = M(8)
    for x, c, d in ((-.55, YEL, BLU), (.55, ORA, GRN)):
        m.box(x, 0, 0, .92, 1.75, .6, c); m.box(x, .05, -.305, .84, 1.65, .02, d)
        for y, r in ((.45, .31), (1.08, .25), (1.50, .12)): m.lathe(x, y, -.32, [(r, 0, CREAM), (r, .05, CREAM), (r * .86, .05, IRON), (r * .3, -.02 if far == 0 else .02, '#3a3d40'), (.01, .03, STEEL)], 14 if far == 0 else 8, IRON, axis=(0, 0, -1))
    m.box(1.35, 0, .05, .4, .55, .4, WOOD); m.box(1.35, .55, .05, .42, .24, .16, RED); return m


def goal(far):      # a street goal of iron pipe, its net
    m = M(9); W, H, D = 2.6, 1.75, .8
    for x in (-W / 2, W / 2): m.rod((x, 0, 0), (x, H, 0), .04, .04, 6, '#f4f2ea'); m.rod((x, H, 0), (x, 0, D), .025, .025, 5, '#f4f2ea'); m.rod((x, .03, 0), (x, .03, D), .025, .025, 5, '#f4f2ea')
    m.rod((-W / 2, H, 0), (W / 2, H, 0), .04, .04, 6, '#f4f2ea')
    if far < 2:
        n = 13 if far == 0 else 7
        for i in range(n + 1): x = -W / 2 + W * i / n; m.box(x, 0, 0, .001, .001, .001, CREAM); m.quad((x - .012, H, 0), (x + .012, H, 0), (x + .012, 0, D), (x - .012, 0, D), '#d9d9d2', both=True)
        for j in range(1, 9 if far == 0 else 4): k = j / (9 if far == 0 else 4); m.quad((-W / 2, H * k, D * (1 - k)), (W / 2, H * k, D * (1 - k)), (W / 2, H * k + .022, D * (1 - k) - .01), (-W / 2, H * k + .022, D * (1 - k) - .01), '#d9d9d2', both=True)
    return m


def arepas(far):      # a drum cut open for a grill, corn cakes on it, a table under a striped cloth
    m = M(10); m.box(0, .72, 0, 1.7, .06, .72, WOOD); parasol(m, .9, .4, 2.3, 1.35, (GRN, CREAM), far)
    m.quad((-.85, .78, -.37), (.85, .78, -.37), (.85, .30, -.38), (-.85, .30, -.38), RED, both=True); [m.quad((-.85 + i * .34, .775, -.385), (-.68 + i * .34, .775, -.385), (-.68 + i * .34, .30, -.39), (-.85 + i * .34, .30, -.39), CREAM, both=True) for i in range(5 if far < 2 else 0)]
    m.box(-.45, .78, 0, .75, .10, .55, IRON); m.box(-.45, .88, 0, .72, .015, .52, '#c8541c')
    if far < 2: [m.lathe(-.72 + (i % 4) * .18, .90, -.16 + (i // 4) * .16, [(.01, 0), (.075, .005), (.075, .025), (.01, .03)], 8, ('#f0cf7a', '#e0ae54')[i % 2]) for i in range(12)]; [m.lathe(.25 + i * .22, .78, .1, [(.09, 0), (.09, .16), (.02, .17)], 8, c) for i, c in enumerate((YEL, STEEL, ORA))]
    for x in (-.78, .78): [m.box(x, 0, z, .05, .72, .05, WOODD) for z in (-.3, .3)]
    return m


def flowers(m, x, z, r, n, cols, seed, far):
    q = np.random.default_rng(seed)
    for i in range(n if far == 0 else n // 2):
        a, d, h = q.uniform(0, 6.28), r * math.sqrt(q.random()), q.uniform(.5, 1.25); px, pz = x + math.cos(a) * d, z + math.sin(a) * d
        for k in range(3 if far == 0 else 2): b = a + k * 2.1; cards(m, [(px, 0, pz), (px + math.cos(b) * .16, h * .6, pz + math.sin(b) * .16), (px + math.cos(b) * .42, h * .82, pz + math.sin(b) * .42)], [.05, .10, .01], ['#2f6a34', '#4a8a3c', '#6fa04a'], normal=(math.cos(b), .4, math.sin(b)))
        if i % 2 == 0: [m.box(px + (j % 2 - .5) * .09, h * .75 + j * .10, pz, .12, .07, .07, cols[(i // 2 + j) % len(cols)], a) for j in range(4 if far == 0 else 2)]


def colibri(far):      # a garden where feeders hang for the hummingbirds: a bent guadua frame, red bottles, heliconias, a bench, the birds at the glass
    m = M(11); G = '#b9a55a'
    for x in (-2.1, 0, 2.1): m.rod((x, 0, 0), (x, 2.35, 0), .055, .05, 7, G); [m.lathe(x, y, 0, [(.066, 0), (.066, .03)], 7, '#8a7a3c') for y in ((.5, 1.0, 1.5, 2.0) if far == 0 else ())]
    m.rod((-2.35, 2.33, 0), (2.35, 2.33, 0), .05, .05, 7, G); r = np.random.default_rng(4)
    for i, x in enumerate((-1.6, -1.0, -.45, .5, 1.1, 1.65)):
        y = 1.62 + .1 * (i % 2); m.box(x, y + .26, 0, .012, 2.33 - y - .26, .012, IRON); m.lathe(x, y, 0, [(.10, 0, RED), (.11, .03, RED), (.06, .06, '#e8534a'), (.075, .10, '#e8534a'), (.085, .24, '#f3a59c'), (.03, .27, RED)], 9 if far == 0 else 6, RED)
        if far < 2:      # two at each: a green back, a pale throat, wings held out, the bill to the glass
            for s in ((-1, 1) if i % 2 else (1,)):
                bx, by, c, B = x + s * .42, y + .10 + .05 * s, ('#1f9a86', '#1b7fd0', '#8a3fc0')[(i + s) % 3], 2.3; m.rod((bx + s * .09 * B, by - .05 * B, 0), (bx - s * .03 * B, by + .035 * B, 0), .02, .07, 6, c); m.ball(bx - s * .045 * B, by + .055 * B, 0, .065, c, 7); m.ball(bx - s * .02 * B, by + .02 * B, -.045, .045, '#f2efe6', 6); m.rod((bx - s * .07 * B, by + .05 * B, 0), (bx - s * .13 * B, by + .02 * B, 0), .013, .005, 4, IRON); m.quad((bx, by + .03, .02), (bx + s * .06 * B, by + .10 * B, .15 * B), (bx + s * .11 * B, by + .07 * B, .13 * B), (bx + s * .04 * B, by + .01 * B, .02 * B), '#a9d8d0', both=True); m.quad((bx, by + .03, -.02), (bx + s * .06 * B, by + .10 * B, -.15 * B), (bx + s * .11 * B, by + .07 * B, -.13 * B), (bx + s * .04 * B, by + .01 * B, -.02 * B), '#a9d8d0', both=True)
    for x, z, n, s in ((-2.5, .5, 9, 1), (2.6, .4, 9, 2), (0, .9, 7, 3)): flowers(m, x, z, .75, n, (RED, ORA, YEL), s, far)
    m.box(1.55, .40, 1.62, 1.5, .06, .4, WOOD); m.box(1.55, .5, 1.84, 1.5, .4, .05, WOOD); [m.box(x, 0, 1.62, .07, .4, .36, WOODD) for x in (.95, 2.15)]; return m


def perezoso(far):      # front −z: a sloth hanging under a yarumo's bough, his pale masked face to whoever comes up the road; +x reaches over the verge
    m = M(12); bark, FUR, FURD, FACE = '#a39c8a', '#8a6b45', '#5d452b', '#ecd9b0'; m.rod((0, -.6, 0), (.10, 6.4, .05), .17, .11, 10 if far == 0 else 6, bark)
    if far < 2: [m.lathe(.10 * y / 6.4, y, .05 * y / 6.4, [(.178 - .008 * y, 0), (.178 - .008 * y, .03)], 10, '#857f70') for y in np.arange(.4, 6.2, .42)]
    m.rod((.05, 3.75, .02), (1.3, 4.05, 0), .085, .07, 8, bark); m.rod((1.3, 4.05, 0), (2.5, 4.5, .05), .07, .045, 7, bark); m.rod((.09, 5.6, .04), (-1.2, 6.5, .3), .07, .04, 7, bark); m.rod((.10, 6.2, .05), (.5, 7.3, .2), .08, .04, 7, bark)
    for cx, cy, cz, s in ((2.6, 4.65, .05, 1), (-1.25, 6.65, .3, 2), (.5, 7.45, .2, 3), (.0, 7.1, .4, 4)):      # the leaves: open hands on long stalks
        for k in range(3 if far < 2 else 2):
            a = k * 2.1 + s; hx, hz, hy = cx + math.cos(a) * .55, cz + math.sin(a) * .55, cy + .18; m.rod((cx, cy - .05, cz), (hx, hy, hz), .02, .012, 4, '#8a6a4a')
            for j in range(8 if far == 0 else 5): b = j / (8 if far == 0 else 5) * 6.283; cards(m, [(hx, hy, hz), (hx + math.cos(b) * .34, hy + .05, hz + math.sin(b) * .34), (hx + math.cos(b) * .62, hy - .16, hz + math.sin(b) * .62)], [.03, .11, .03], ['#4d7a3a', '#6b9a4a', '#7fa85a'])
    S = 12 if far == 0 else 8; k = np.linspace(0, 1, 7 if far == 0 else 4)      # his body a hammock between four long arms
    for i, u in enumerate(k): m.ball(.55 + 1.05 * u, 3.30 - .16 * math.sin(u * math.pi), -.02, .23 + .09 * math.sin(u * math.pi), (FUR, FURD)[i % 2 if far == 0 else 0], S, sy=.95)
    for x, z, X in ((.62, -.12, .42), (.70, .14, .60), (1.42, -.14, 1.30), (1.52, .14, 1.66)): y = 3.78 + .24 * (X - .05); m.rod((x, 3.36, z), ((x + X) / 2 + .05, 3.68, z * 1.5), .085, .075, 7, FUR); m.rod(((x + X) / 2 + .05, 3.68, z * 1.5), (X, y + .10, z * .3), .075, .05, 7, FURD)
    hx, hy, hz = 1.80, 3.22, -.18; m.ball(hx, hy, hz, .235, FUR, S); m.ball(hx, hy - .01, hz - .10, .185, FACE, S)      # the head, let hang, turned to the road below
    for s in (-1, 1): m.ball(hx + s * .085, hy + .03, hz - .245, .062, FURD, 7, sy=.7); m.ball(hx + s * .078, hy + .035, hz - .292, .026, '#15100b', 6)
    m.ball(hx, hy - .045, hz - .285, .045, '#33241a', 7); m.quad((hx - .075, hy - .105, hz - .272), (hx + .075, hy - .105, hz - .272), (hx + .05, hy - .128, hz - .268), (hx - .05, hy - .128, hz - .268), '#5d452b', both=True)
    return m


def guadua(far):      # a clump of guadua by the road (front −z), its culms bowing over it: they cross the verge above 5.5 m and meet the other side's at 9
    m = M(17); r = np.random.default_rng(21); G, G2, NODE = '#6e6a2c', '#7d763a', '#b9b388'; N = 8 if far == 0 else 6 if far == 1 else 4
    for i in range(N):
        x, z, lean, top, side = r.uniform(-1.3, 1.3), r.uniform(-.2, 1.3), r.uniform(4.6, 6.4), r.uniform(8.8, 10.4), r.uniform(-1.1, 1.1); P = lambda u: np.array([x + side * u * u, -1.4 + (top + 1.4) * (1 - (1 - u) ** 1.55), z - lean * u ** 2.6]); k = 9 if far == 0 else 5 if far == 1 else 3; q = [P(j / k) for j in range(k + 1)]; c = (G, G2)[i % 2]
        for j in range(k): m.rod(tuple(q[j]), tuple(q[j + 1]), .085 * (1 - .7 * j / k), .085 * (1 - .7 * (j + 1) / k), 6 if far == 0 else 4, c)
        if far == 0: [m.box(*(P(u) - [0, .02, 0]), .195 - .11 * u, .04, .195 - .11 * u, NODE) for u in np.linspace(.12, .62, 7)]
        for j in range(16 if far == 0 else 8 if far == 1 else 4):      # sprays of narrow leaves along the upper half
            u = .50 + .5 * (j + r.random()) / (16 if far == 0 else 8 if far == 1 else 4); p = P(min(u, 1)); a = r.uniform(0, 6.28)
            for f in range(4 if far == 0 else 3): b = a + f * 1.45; L = r.uniform(.55, .95) * (1 if far == 0 else 1.5); d = np.array([math.cos(b), 0, math.sin(b)]); cards(m, [tuple(p), tuple(p + d * L * .5 + [0, .06, 0]), tuple(p + d * L + [0, -.22, 0])], [.05, .13 if far == 0 else .24, .01], ['#4f7a30', '#6c9a3c', '#8ab04c'], normal=(d[0] * .3, 1, d[2] * .3))
    return m


def heliconia(far):      # a stand of heliconias as tall as a man and a half: broad upright leaves, hanging chains of red and yellow bracts
    m = M(19); r = np.random.default_rng(31)
    for i in range(22 if far == 0 else 13 if far == 1 else 7):
        a, d, h = r.uniform(0, 6.28), 1.5 * math.sqrt(r.random()), r.uniform(1.5, 2.7); x, z, b = math.cos(a) * d, math.sin(a) * d * .8, r.uniform(0, 6.28); o = np.array([math.cos(b), 0, math.sin(b)]) * r.uniform(.35, .9); k = 1 if far == 0 else 1.35
        cards(m, [(x, -.3, z), (x + o[0] * .25, h * .45, z + o[2] * .25), (x + o[0] * .6, h * .8, z + o[2] * .6), (x + o[0], h, z + o[2]), (x + o[0] * 1.5, h * .93, z + o[2] * 1.5)], [.03, .05, .24 * k, .20 * k, .02], ['#3f7a34', '#3f7a34', '#4f9040', '#6aa84c', '#86bd5a'], normal=(o[0] + .01, .5, o[2]))
    for i in range(9 if far == 0 else 6 if far == 1 else 4):
        a, d, h = r.uniform(0, 6.28), 1.5 * math.sqrt(r.random()), r.uniform(1.5, 2.3); x, z = math.cos(a) * d, math.sin(a) * d * .8 - .2; m.rod((x, 0, z), (x, h, z), .025, .02, 4, '#6b5a2c')
        for j in range(6 if far == 0 else 3): s = 1 if j % 2 else -1; q = .30 - .035 * j; m.rod((x, h - .13 * j * (1 if far == 0 else 2), z), (x + s * q, h - .13 * j * (1 if far == 0 else 2) + .10, z - .05), .075, .012, 4, RED if j % 3 else YEL)
    return m


def orquideas(far):      # a flower seller's stand by the road: three steps of pots, orchids in white, violet, pink and yellow, a cane roof
    m = M(18); COLS = ['#f4eef2', '#a04fb8', '#e06aa6', '#f0c23c', '#c9307a']; r = np.random.default_rng(6)
    for x in (-1.9, 1.9): [m.rod((x, 0, z), (x, h, z), .055, .05, 6, '#b9a55a') for z, h in ((-.8, 2.35), (.9, 2.75))]
    m.quad((-2.3, 2.28, -1.25), (2.3, 2.28, -1.25), (2.3, 2.85, 1.2), (-2.3, 2.85, 1.2), '#b88f4a', both=True)
    if far < 2: [m.quad((-2.3 + i * .46, 2.31, -1.25), (-2.14 + i * .46, 2.31, -1.25), (-2.14 + i * .46, 2.88, 1.2), (-2.3 + i * .46, 2.88, 1.2), '#94703a', both=True) for i in range(10)]
    for i, (y, z) in enumerate(((.35, -.75), (.75, -.2), (1.15, .35))):
        m.box(0, 0, z, 3.7, y, .5, WOOD if i % 2 else WOODD)
        for k in range(9 if far == 0 else 7 if far == 1 else 4):
            n = 9 if far == 0 else 7 if far == 1 else 4; x = -1.65 + 3.3 * k / (n - 1); c = COLS[(k * 2 + i) % 5]; m.lathe(x, y, z, [(.09, 0), (.13, .2)], 6, '#b5613c')
            for s in range(3 if far == 0 else 1):
                a = r.uniform(0, 6.28); hx, hy, hz = x + math.cos(a) * .10, y + .62 + s * .08, z + math.sin(a) * .08 - .05
                if far < 2: m.rod((x, y + .2, z), (hx, hy, hz), .012, .008, 4, '#4c7a34')
                for j in range(3 if far == 0 else 2): m.ball(hx + (j - 1) * .09, hy - .05 * j, hz - .06, .075 if far == 0 else .12, c, 5, sy=.8)
    return m


def arch(m, x, y0, w, h, z, col, far, out=.05, rim=None):      # an arched opening on a wall that faces −z
    n = 8 if far == 0 else 4
    if rim: arch(m, x, y0 - .02, w + .5, h + .25, z, rim, far, out * .5)
    pts = [(x - w / 2, y0), (x - w / 2, y0 + h - w / 2)] + [(x - math.cos(i / n * math.pi) * w / 2, y0 + h - w / 2 + math.sin(i / n * math.pi) * w / 2) for i in range(1, n)] + [(x + w / 2, y0 + h - w / 2), (x + w / 2, y0)]
    for i in range(1, len(pts) - 1): m.quad(*[(u, v, z - out) for u, v in (pts[0], pts[i], pts[i + 1], pts[i + 1])], col, both=True)


def gable(m, x0, x1, y, h, z0, z1, wall):      # the triangle over a front and over a back
    for z in (z0, z1): m.quad((x0, y, z), ((x0 + x1) / 2, y + h, z), (x1, y, z), (x1, y, z), wall, both=True)


def iglesia(far):      # the barrio's church: limewash, ochre round every opening, a stepped gable with its cross, a bell tower at the corner; front −z
    m = M(13); LIME, OCH, BLUE, TILE, STONE = '#f1e8d3', '#d39a35', '#2f6795', '#b0573a', '#a59d8d'; W, z0, z1, H = 12.4, -13.0, 14.5, 7.4
    m.box(0, -2.5, (z0 + z1) / 2, W, 2.5 + H, z1 - z0, LIME); m.box(0, -2.5, (z0 + z1) / 2, W + .16, 3.3, z1 - z0 + .16, STONE)
    gable(m, -W / 2, W / 2, H, 3.5, z0 + .4, z1, LIME)
    n = 26 if far == 0 else 9 if far == 1 else 1      # the roof, in courses of tile
    for s in (-1, 1):
        m.quad((s * (W / 2 + .5), H - .37, z0 + .2), (0, H + 3.42, z0 + .2), (0, H + 3.42, z1 + .4), (s * (W / 2 + .5), H - .37, z1 + .4), rgb(TILE) * .7, both=True)
        for i in range(n): u0, u1 = i / n, (i + 1) / n; X = lambda u: s * (W / 2 + .6) * (1 - u); Y = lambda u: H - .33 + 3.85 * u; m.quad((X(u0), Y(u0) + .06, z0 + .2), (X(u1), Y(u1), z0 + .2), (X(u1), Y(u1), z1 + .5), (X(u0), Y(u0) + .06, z1 + .5), rgb(TILE) * (.86 + .22 * ((i * 7) % 5) / 5), both=True)
    # the front: a flat screen wall with steps and scrolls, ochre pilasters, the door, a rose, two niches
    m.box(0, 0, z0 - .1, W + .2, 8.0, .7, LIME); m.box(0, 8.0, z0 - .1, W * .66, 1.7, .7, LIME); m.box(0, 9.7, z0 - .1, W * .34, 1.5, .7, LIME); m.box(0, 11.2, z0 - .1, 1.0, .5, .7, OCH)
    for x, y, w in ((0, 7.85, W + .5), (0, 9.62, W * .66 + .3), (0, 11.12, W * .34 + .3)): m.box(x, y, z0 - .1, w, .2, 1.0, OCH)
    m.box(0, 11.7, z0 - .1, .12, 1.7, .12, IRON); m.box(0, 12.65, z0 - .1, .95, .12, .12, IRON)
    for x in (-5.75, -2.75, 2.75, 5.75): m.box(x, 0, z0 - .5, .62, 7.85, .22, OCH); m.box(x, 0, z0 - .52, .85, .7, .34, STONE)
    f = z0 - .46; arch(m, 0, 0, 2.7, 4.3, f, WOODD, far, .08, OCH)
    if far < 2: [m.box(x, .1, f - .10, .10, 3.6, .04, WOOD) for x in (-1.0, -.5, 0, .5, 1.0)]; [m.box(0, y, f - .10, 2.5, .10, .04, WOOD) for y in (.6, 1.7, 2.8)]
    k = 14 if far == 0 else 8; m.lathe(0, 6.35, f - .02, [(1.05, 0, OCH), (1.05, .08, OCH), (.82, .08, BLUE), (.01, .08, '#6fb0cf')], k, BLUE, axis=(0, 0, -1))
    if far == 0: [m.box(0, 6.35 - .8, f - .14, .07, 1.6, .05, OCH), m.box(0, 6.31, f - .14, 1.6, .07, .05, OCH)]
    for x in (-4.25, 4.25): arch(m, x, 2.0, 1.15, 2.3, f, BLUE, far, .06, OCH); m.lathe(x, 2.02, f - .12, [(.2, 0), (.16, .9), (.07, 1.05), (.12, 1.2), (.01, 1.4)], 7, '#efe9da')
    for i in range(4): m.box(0, -2.5, z0 - 1.0 - i * .38, 5.4 + i * .5, 2.5 - i * .16, .42, STONE)
    # the long sides: tall blue windows with an ochre band, buttresses
    for s in (-1, 1):
        x = s * W / 2
        for i in range(6):
            z = z0 + 3.4 + i * 4.3; m.box(x + s * .12, 0, z - 2.15, .5, 6.2, .7, LIME); m.box(x + s * .02, 2.0, z, .10, 3.7, 1.35, OCH); m.box(x + s * .05, 2.15, z, .10, 3.35, 1.0, BLUE)
            if far == 0: m.box(x + s * .08, 3.6, z, .10, .08, 1.0, LIME); m.box(x + s * .08, 2.15, z, .10, 3.35, .08, LIME)
        m.box(x + s * .03, 6.7, (z0 + z1) / 2, .12, .3, z1 - z0, OCH)
    # the tower
    tx, tz, w = -8.0, z0 + 2.0, 3.6; m.box(tx, -2.5, tz, w, 14.7, w, LIME); m.box(tx, -2.5, tz, w + .16, 3.3, w + .16, STONE)
    for y in (4.6, 8.6, 12.1): m.box(tx, y, tz, w + .35, .24, w + .35, OCH)
    for a in range(4):      # an arch with its bell to every side
        ca, sa = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2); q = M(1); arch(q, 0, 9.1, 1.5, 2.6, -w / 2, '#2a2420', far, .05, OCH); q.lathe(0, 10.1, -w / 2 - .12, [(.42, 0), (.34, .16), (.24, .55), (.1, .68), (.01, .7)], 9 if far == 0 else 6, '#b98a3a'); arch(q, 0, 5.6, .8, 2.0, -w / 2, BLUE, far, .05, OCH)
        for l in (q.V, q.N): l[:] = [np.array([v[0] * ca + v[2] * sa, v[1], -v[0] * sa + v[2] * ca]) for v in l]
        m.add([v + [tx, 0, tz] for v in q.V], q.N, np.array(q.C), q.I)
    P = [(tx - w / 2 - .25, tz - w / 2 - .25), (tx + w / 2 + .25, tz - w / 2 - .25), (tx + w / 2 + .25, tz + w / 2 + .25), (tx - w / 2 - .25, tz + w / 2 + .25)]
    for i in range(4): a, b = P[i], P[(i + 1) % 4]; m.quad((a[0], 12.3, a[1]), (b[0], 12.3, b[1]), (tx, 15.6, tz), (tx, 15.6, tz), rgb(TILE) * (.9 + .1 * (i % 2)), both=True)
    m.box(tx, 15.5, tz, .1, 1.3, .1, IRON); m.box(tx, 16.2, tz, .7, .1, .1, IRON); return m


def escuela(far):      # the school on the road: two floors of classrooms behind an open gallery, every bay in its own paint, a flag, the name of nobody; front −z
    m = M(14); L, F0, F1, D = 34.0, 0.0, 3.35, 7.2; WALL, BAYS = '#efe4c8', ['#e0a63a', '#2f7fa8', '#d9604a', '#3f8a88']; n = 8; b = L / n
    m.box(0, -3.2, 1.0, L + .4, 3.2, D + 2.4, '#a59d8d'); m.box(0, 0, 1.6, L, 6.7, D - 1.8, WALL)
    m.box(0, F1 - .16, -1.4 - .9, L + .3, .22, 2.4, '#b7b0a2'); m.box(0, 6.62, .6, L + 1.1, .16, D + 1.9, '#8f9698'); m.box(0, 6.78, .6, L + .7, .10, D + 1.4, '#a4abab')
    f = 1.6 - (D - 1.8) / 2
    for i in range(n + 1): x = -L / 2 + i * b; [m.box(x, y, -3.35, .32, h, .32, WALL) for y, h in ((F0, F1), (F1, 3.3))]
    for i in range(n):
        x = -L / 2 + (i + .5) * b
        for k, y in enumerate((F0, F1)):
            c = BAYS[(i + k * 2) % 4]; m.box(x, y + .06, f - .02, b - .3, 1.05, .10, c); m.box(x + b * .16, y + 1.2, f - .02, b * .52, 1.25, .10, '#2f3e48'); m.box(x - b * .33, y + .06, f - .05, .95, 2.35, .10, c)
            if far == 0: m.box(x + b * .16, y + 1.2, f - .08, .06, 1.25, .04, WALL); m.box(x + b * .16, y + 1.8, f - .08, b * .52, .06, .04, WALL)
        if far < 2: [m.box(x, F1 + h, -3.4, b - .3, .06, .06, '#2f7fa8') for h in (1.0, .55)]; [m.box(x + (j - 3) * b / 7, F1 + .1, -3.4, .04, .9, .04, '#2f7fa8') for j in range(7 if far == 0 else 0)]
        else: m.box(x, F1 + .1, -3.4, b - .3, .9, .04, '#7fa9bd')
        c = BAYS[(i + 1) % 4]; m.box(x, F1 - .20, -3.52, b - .3, .46, .06, c)
    m.box(L / 2 - 3, 0, -4.6, .09, 8.6, .09, CREAM); [m.quad((L / 2 - 2.95, 7.1 + y, -4.6), (L / 2 - 1.0, 7.0 + y, -4.5), (L / 2 - 1.0, 7.0 + y + h, -4.5), (L / 2 - 2.95, 7.1 + y + h, -4.6), c, both=True) for y, h, c in ((.62, .62, YEL), (.31, .31, BLU), (0, .31, RED))]
    return m


def talud(far):      # grass over the footbridge's bank, which is bare concrete-grey: its four slopes and its top, a hand thicker, tufts and heliconias on it; in the bridge's own metres
    m = M(15); r = np.random.default_rng(5); o = .14; T = [(-20.8, -1.6, -11.2), (-8.6, -1.6, -11.2), (-8.6, -1.6, 11.2), (-20.8, -1.6, 11.2)]; U = [(-13.9, 4.62, -3.3), (-8.75, 4.62, -3.3), (-8.75, 4.62, 3.3), (-13.9, 4.62, 3.3)]; n = 8 if far == 0 else 4 if far == 1 else 1
    cols = ['#5f7a38', '#6d8742', '#546f33', '#78904a']
    for i in (0, 2, 3):
        a, b, c, d = (np.array(v, float) for v in (T[i], T[(i + 1) % 4], U[(i + 1) % 4], U[i])); N = np.cross(b - a, d - a); N /= np.linalg.norm(N); N *= 1 if N[1] > 0 else -1; g = [[(a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v + N * (o + (.12 * r.random() if 0 < u < 1 and 0 < v < 1 else 0)) for u in np.linspace(0, 1, n + 1)] for v in np.linspace(0, 1, n + 1)]
        for p in range(n):
            for q in range(n): m.quad(g[p][q], g[p + 1][q], g[p + 1][q + 1], g[p][q + 1], cols[(p * 3 + q * 5 + i) % 4], both=True)
    # the face at the road, a battered retaining wall: ochre over a blue foot; its two flanks go under the grass too
    S = [(-6.32, -1.5, 3.24, 6.7), (-6.32, 1.2, 3.24, 3.3), (-7.86, 2.98, 3.24, 3.3), (-8.82, 4.7, 3.24, 3.3)]; q = lambda i, w0, i1, w1, c: m.quad((S[i][0], S[i][1], w0), (S[i][0], S[i][1], -w0), (S[i1][0], S[i1][1], -w1), (S[i1][0], S[i1][1], w1), c, both=True)
    q(0, 3.24, 1, 3.24, '#24569c'); q(1, 3.24, 2, 3.24, '#e0a63a'); q(2, 3.24, 3, 3.24, '#e0a63a'); m.box(-6.3, 1.12, 0, .1, .2, 6.5, '#c5302b')
    for s in (-1, 1):
        L = [(-6.30, -1.5, 6.72), (-7.84, -1.5, 8.86), (-8.80, -1.5, 11.0)]; H = [(-6.30, 1.26, 3.26), (-7.84, 3.0, 3.26), (-8.80, 4.72, 3.26)]; g = lambda p: (p[0], p[1], s * p[2]); m.quad(g((-6.30, -1.5, 3.2)), g(L[0]), g(H[0]), g(H[0]), cols[0], both=True)
        for i in (0, 1): m.quad(g(L[i]), g(L[i + 1]), g(H[i + 1]), g(H[i]), cols[i + 1], both=True)
    if far < 2:
        for i in (0, 2, 3):
            for _ in range(9 if far == 0 else 4):
                u, v = r.uniform(.12, .88), r.uniform(.08, .85); a, b, c, d = (np.array(k, float) for k in (T[i], T[(i + 1) % 4], U[(i + 1) % 4], U[i])); p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; k = len(m.V); flowers(m, p[0], p[2], .5, 5, (RED, ORA, YEL), int(r.integers(99)), far); [m.V.__setitem__(j, np.array(m.V[j]) + [0, p[1] + .05, 0]) for j in range(k, len(m.V))]
    return m


KIT = {'kv_heliconia': heliconia, 'kv_guadua': guadua, 'kv_orquideas': orquideas, 'kv_talud': talud, 'kv_iglesia': iglesia, 'kv_escuela': escuela, 'kv_chiva': chiva, 'kv_tinto': tinto, 'kv_domino': domino, 'kv_musica': musica, 'kv_porteria': goal, 'kv_arepas': arepas, 'kv_colibri': colibri, 'kv_perezoso': perezoso}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
        if k in PEOPLE: A[k]['people'] = PEOPLE[k]
    p = os.path.join(ROOT, 'models', 'km18', 'valle.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'KM18: the Valle del Cauca’s own things — tools/km18/kit.py', 'assets': A}, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p) // 1024, 'kB', {k: v['triangles'] for k, v in A.items()})
