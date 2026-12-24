#!/usr/bin/env python3
"""Milford Road's own models, in numpy: the swing bridge at the Tūtoko, a kiwi, the hut at the tunnel's mouth, a stone cairn. Three levels each, in the placed models' format.
  python3 tools/milford/kit.py      → models/milford/road.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'falls'))
from pittsburgh_kit import M
from kit import lump, cards, pack, hexed, mix, SCALE, LICH      # Falls Creek's helpers (tools/falls/kit.py)

STEEL, WOOD, WOODD, CONC, ROCK, MOSS = '#7d8482', '#8d7b61', '#5f5140', '#94958c', '#6f726c', '#55702f'


def swing(far, L=54, W=1.25):      # a footbridge hung from two cables: timber towers, a sagging deck of planks, wire at its sides; along x, its deck ends at y 0
    m = M(3); n = (54, 20, 8)[far]; sag = lambda x: -.9 * (1 - (2 * x / L) ** 2); cab = lambda x: 4.6 - 3.9 * (1 - (2 * x / L) ** 2); s = (6, 4, 3)[far]
    for k in range(n): x = -L / 2 + (k + .5) * L / n; m.box(x, sag(x) - .07, 0, L / n * (.86 if not far else 1), .07, W, hexed(mix(WOOD, WOODD, (k * 37 % 10) / 11)))
    for z in (-W / 2 - .06, W / 2 + .06):
        P = [-L / 2 + L * k / (n // 2) for k in range(n // 2 + 1)]
        for a, b in zip(P, P[1:]): m.rod((a, cab(a), z), (b, cab(b), z), .035, .035, s, STEEL); m.rod((a, sag(a) - .12, z), (b, sag(b) - .12, z), .05, .05, s, STEEL); m.rod((a, sag(a) + .95, z), (b, sag(b) + .95, z), .018, .018, 3, STEEL)
        if far < 2:
            for x in P[1:-1]: m.rod((x, sag(x) - .1, z), (x, max(sag(x) + .95, cab(x)), z), .014, .014, 3, STEEL)
        for e in (-1, 1): m.rod((e * L / 2, 4.6, z), (e * (L / 2 + 6), -.6, z), .035, .035, s, STEEL)
    for e in (-1, 1):
        for z in (-W / 2 - .18, W / 2 + .18): m.box(e * L / 2, -3.2, z, .34, 8.0, .30, WOODD)
        m.box(e * L / 2, 4.35, 0, .3, .34, W + 1.1, WOODD); m.box(e * L / 2, 2.75, 0, .2, .22, W + .6, WOODD); m.box(e * (L / 2 + 1.6), -2.4, 0, 3.4, 2.36, W + .5, CONC)
    return m


def kiwi(far):      # front −z: a round brown bird, head down, its long bill in the leaves
    m = M(8); s = (16, 10, 6)[far]; F, D = '#4f3c2c', '#35281e'; lump(m, (0, .33, .06), (.155, .16, .23), 3, s, F, '#604a37', .05, topfrom=.4); lump(m, (0, .37, -.17), (.075, .08, .12), 5, s, F, None, .04); m.ball(0, .34, -.28, .062, '#57432f', s // 2 + 3)
    m.rod((0, .33, -.33), (0, .10, -.52), .014, .006, 5, '#d8c9a8')
    for x in (-.07, .07):
        m.rod((x, .22, .06), (x, .10, .02), .028, .018, 5, D); m.rod((x, .10, .02), (x, .015, -.0), .014, .012, 5, '#9a8468')
        for a in (-.5, 0, .5): m.rod((x, .015, 0), (x + math.sin(a) * .08, .008, -math.cos(a) * .09), .010, .006, 4, '#9a8468')
        if not far: m.ball(x * .75, .365, -.315, .010, '#15110d', 5, gloss=.7)
    return m


def cairn(far):
    m = M(5); s = (12, 8, 5)[far]; y = 0
    for k, r in enumerate((.62, .52, .44, .34, .25, .16)): lump(m, (.05 * math.sin(k * 2), y + r * .38, .05 * math.cos(k * 3)), (r, r * .42, r * .86), 30 + k, s, hexed(mix(ROCK, '#8d918a', (k % 3) / 3)), MOSS if k < 2 else None, .10, topfrom=.6); y += r * .70
    return m


def cutlog(far, L=15, r=1.85):      # a fallen giant sawn through to let the road pass: moss and seedlings on its back, the rings of its cut end; front -z, lying away from the road
    m = M(11); seg, n = (22, 13, 8)[far], (12, 7, 3)[far]; V, N, C, I = [], [], [], []
    for j in range(n + 1):
        z = -L / 2 + L * j / n; k = r * (1 - .16 * j / n)
        for i in range(seg):
            a = 2 * math.pi * i / seg; b = k * (1 + .035 * math.sin(a * 6 + z) + .04 * math.sin(z * 1.3 + a * 2)); V.append((math.cos(a) * b, r * .80 + math.sin(a) * b, z)); N.append((math.cos(a), math.sin(a), 0))
            w = float(np.clip((math.sin(a) - .02) * 2.1 + .5 * math.sin(z * 1.1 + a) * .6, 0, 1)); C.append(mix('#6a5846', '#8a7a62', .3 + .2 * math.sin(a * 9 + z)) * (.5 + .28 * (math.sin(a) + 1)) * (1 - w) + mix(MOSS, '#7f9a42', .5 + .5 * math.sin(z * 2.3 + a * 3)) * w)
    for j in range(n):
        for i in range(seg): a, b, c, d = j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg; I += [a, b, c, b, d, c]
    m.add(V, N, np.array(C), I); R = (.0, .12, .26, .40, .53, .66, .78, .90, 1.0) if far < 2 else (0, .9, 1)
    for k, (u, v) in enumerate(zip(R, R[1:])):
        c = '#5b4937' if v == 1.0 else hexed(mix('#a07a50', '#7b5636', (k % 2) * .55 + u * .2)); V, I = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg; e = 1 + .035 * math.sin(a * 6 - L / 2) + .04 * math.sin(-L * .65 + a * 2); V += [(math.cos(a) * r * u * e, r * .80 + math.sin(a) * r * u * e, -L / 2 - .01), (math.cos(a) * r * v * e, r * .80 + math.sin(a) * r * v * e, -L / 2 - .01)]
        for i in range(seg): a, b, c2, d = 2 * i, 2 * i + 1, 2 * ((i + 1) % seg), 2 * ((i + 1) % seg) + 1; I += [a, c2, b, b, c2, d]
        m.add(V, [(0, 0, -1)] * len(V), np.tile(__import__('pittsburgh_kit').rgb(c), (len(V), 1)), I)
    if far < 2:
        for k in range(16 if not far else 7):      # young ferns rooted on it
            z = -L / 2 + 1.0 + (L - 1.6) * ((k * .618) % 1); x = .55 * math.sin(k * 2.4); y = r * .80 + math.sqrt(max(.1, 1 - (x / r) ** 2)) * r * .93
            for j in range(7): a = j * .898 + k; P = [(x + math.cos(a) * .52 * t, y + .42 * t - .46 * t * t, z + math.sin(a) * .52 * t) for t in (0, .35, .7, 1)]; cards(m, P, [.05, .10, .08, .015], hexed(mix('#4d7a2c', '#86a848', (j % 3) / 3)))
    return m


def rock(far, seed=4):      # fallen from the walls: one block as big as a van, and what broke off it
    m = M(seed); s = (22, 13, 8)[far]; lump(m, (0, 1.75, 0), (3.1, 2.35, 2.3), seed, s, ROCK, LICH, .24, topfrom=.6); lump(m, (3.3, .55, .7), (1.35, .95, 1.1), seed + 3, s, ROCK, LICH, .24, topfrom=.6); lump(m, (-2.9, .35, -1.2), (1.0, .7, .9), seed + 6, s, ROCK, LICH, .24, topfrom=.6)
    return m


def rockb(far):      # a tall slab leaning on a lower one
    m = M(9); s = (22, 13, 8)[far]; lump(m, (0, 1.2, 0), (2.5, 1.7, 2.0), 7, s, ROCK, LICH, .26, topfrom=.6); lump(m, (1.5, 2.5, .3), (1.5, 2.7, 1.35), 11, s, hexed(mix(ROCK, '#8d918a', .4)), LICH, .22, topfrom=.6); lump(m, (-2.7, .3, 1.0), (1.1, .75, .9), 13, s, ROCK, LICH, .24, topfrom=.6)
    return m


def mossblock(far, seed=5):      # a boulder as high as a rider, under a coat of moss, ferns rooted in its cracks
    m = M(seed); s = (22, 13, 8)[far]; lump(m, (0, 1.55, 0), (2.7, 2.1, 2.1), seed, s, ROCK, MOSS, .22, topfrom=.12); lump(m, (2.7, .5, .8), (1.3, .95, 1.1), 33, s, ROCK, '#7f9a42', .18, topfrom=.2); lump(m, (-2.5, .35, -.9), (1.0, .7, .9), 36, s, ROCK, MOSS, .18, topfrom=.2)
    if far < 2:
        for k in range(9 if not far else 4):
            a0 = k * 2.4; x, z = math.cos(a0) * (.5 + .22 * k % 1.6), math.sin(a0) * (.4 + .17 * k % 1.3); y = 1.55 + 2.1 * math.sqrt(max(.1, 1 - (x / 2.7) ** 2 - (z / 2.1) ** 2)) * .93
            for j in range(7): a = j * .898 + k; P = [(x + math.cos(a) * .6 * t, y + .5 * t - .55 * t * t, z + math.sin(a) * .6 * t) for t in (0, .35, .7, 1)]; cards(m, P, [.05, .11, .09, .015], hexed(mix('#4d7a2c', '#86a848', (j % 3) / 3)))
    return m


def kea(far):      # front -z: the mountain parrot, olive green, standing with his head up, a grey hooked bill
    m = M(6); s = (16, 10, 6)[far]; G, D = '#6b663a', '#464428'; lump(m, (0, .27, .02), (.095, .12, .155), 3, s, G, '#85804e', .03, topfrom=.5); lump(m, (0, .37, -.07), (.075, .10, .085), 5, s, G, None, .02); m.ball(0, .465, -.115, .066, '#77723f', s // 2 + 3)
    m.rod((0, .468, -.17), (0, .455, -.225), .024, .016, 6, '#4a4c4c'); m.rod((0, .455, -.225), (0, .412, -.238), .016, .004, 5, '#3c3e3e')
    for x in (-1, 1):
        cards(m, [(x * .098, .35, -.04), (x * .112, .27, .06), (x * .075, .19, .20), (x * .03, .15, .29)], [.05, .075, .055, .015], [D, G, '#4f6468', D], (x, .25, 0)); m.rod((x * .045, .17, .0), (x * .05, .02, -.01), .017, .012, 5, '#4a4338')
        for a in (-.45, .15): m.rod((x * .05, .015, -.01), (x * .05 + math.sin(a) * .05, .008, -.065), .009, .006, 4, '#4a4338')
        if not far: m.ball(x * .052, .478, -.140, .010, '#15110d', 5, gloss=.7)
    cards(m, [(0, .22, .14), (0, .165, .27), (0, .13, .38)], [.045, .05, .035], [G, D, '#4f6468'], (0, 1, .3)); return m


KIT = {'mf_mossrock': mossblock, 'mf_kea': kea, 'mf_rock': rock, 'mf_rockb': rockb, 'mf_cutlog': cutlog, 'mf_swing': swing, 'mf_kiwi': kiwi, 'mf_cairn': cairn}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[k + tail] = pack(f(l))
    p = os.path.join(ROOT, 'models', 'milford', 'road.json'); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Milford Road: its swing bridge, a kiwi, a cairn — tools/milford/kit.py', 'assets': A}, open(p, 'w'), separators=(',', ':')); print(os.path.getsize(p))
