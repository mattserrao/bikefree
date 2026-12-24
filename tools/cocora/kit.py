#!/usr/bin/env python3
"""Valle de Cocora's own small models, in numpy: a muleteer with two loaded mules, a milk stop, a lookout of guadua cane, the gate of a
footpath, walkers, and a nursery of young wax palms. Front −z, y up, three levels each, in the placed models' format.
  python3 tools/cocora/kit.py      → models/cocora/roadside.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M
from falls.kit import pack, SCALE
SKIN, CREAM, BLACK, CANE, CANED, THATCH, THATCHD, SACK, WOOD, STEEL = '#a87350', '#efe6cf', '#2a2522', '#c2a860', '#9a8348', '#a8925e', '#85714a', '#c8ad7c', '#7d5b3c', '#c3c8ca'


def person(m, x, z, far, shirt='#f0eadc', legs='#3d4652', hat=CREAM, ruana=None, face=0, arms=((.36, .86, -.10), (-.36, .86, -.10)), pack_=None, y=0, sit=False):
    """Someone about 1.7 m tall at (x, z), looking to −z turned by face (radians); arms: where the hands are, seen from the front, for a person looking to −z."""
    s = (12, 8, 5)[far]; ca, sa = math.cos(face), math.sin(face); T = lambda a, b, c: (x + a * ca + c * sa, y + b, z - a * sa + c * ca)
    if sit:
        for q in (-.1, .1): m.rod(T(q, .46, 0), T(q, .46, -.42), .085, .075, s // 2 + 2, legs); m.rod(T(q, .46, -.42), T(q, .02, -.46), .07, .055, s // 2 + 2, legs)
        o = -.42
    else:
        o = 0
        for q in (-.1, .1): m.rod(T(q, .06, .03 * np.sign(q)), T(q * .9, .86, 0), .065, .095, s // 2 + 2, legs); m.box(*T(q, 0, -.04), .11, .09, .27, BLACK, face)
    b = T(0, .82 + o, 0); m.lathe(*b, [(.15, 0), (.17, .08), (.185, .34), (.20, .50), (.13, .60), (.06, .64)], s, shirt)
    for h, q in zip(arms, (1, -1)): sh = T(q * .20, 1.36 + o, 0); el = T(q * .29, (1.36 + h[1]) / 2 - .06 + o, h[2] * .3); hd = T(h[0], h[1] + o, h[2]); m.rod(sh, el, .062, .052, s // 2 + 2, shirt); m.rod(el, hd, .048, .038, s // 2 + 2, SKIN); m.ball(*hd, .05, SKIN, s // 2 + 2)
    if ruana: m.lathe(*T(0, .92 + o, 0), [(.35, 0, ruana[0]), (.345, .06, ruana[1]), (.325, .12, ruana[0]), (.27, .38, ruana[0]), (.16, .52, ruana[0]), (.075, .56, ruana[1])], s, ruana[0])
    m.rod(T(0, 1.42 + o, 0), T(0, 1.52 + o, 0), .05, .05, s // 2 + 2, SKIN); m.ball(*T(0, 1.62 + o, 0), .115, SKIN, s, sy=1.15); 
    if far < 2: m.ball(*T(0, 1.665 + o, .03), .118, '#2c211b', s, sy=.95)
    if hat: m.lathe(*T(0, 1.70 + o, 0), [(.235, .0), (.24, .015), (.125, .03), (.12, .035, BLACK), (.118, .07, BLACK), (.115, .075), (.09, .14), (.01, .15)], s, hat)
    if pack_: m.box(*T(0, .98 + o, .24), .32, .46, .2, pack_, face); m.box(*T(0, 1.02 + o, .36), .22, .2, .07, BLACK, face)
    return T


def mule(m, x, z, far, coat, load, step=0):
    """A mule in profile, walking to +x."""
    s = (14, 9, 6)[far]; D = '#3a2b22'
    m.lathe(x - .62, 1.08, z, [(.02, -.06), (.17, -.03), (.255, .12), (.265, .45), (.25, .8), (.235, 1.08), (.13, 1.26), (.02, 1.3)], s, coat, axis=(1, 0, 0))
    m.rod((x + .54, 1.14, z), (x + .92, 1.62, z), .175, .105, s, coat); m.rod((x + .86, 1.64, z), (x + 1.24, 1.38, z), .115, .068, s, coat); m.ball(x + 1.24, 1.375, z, .074, '#cbb59b', s // 2 + 2); m.ball(x + .9, 1.63, z, .115, coat, s)
    for q in (-1, 1):
        m.rod((x + .87, 1.7, z + q * .06), (x + .83, 1.99, z + q * .11), .042, .012, 5, coat)
        for k, (lx, sw) in enumerate(((.42, .14), (-.5, -.12))): w = sw * q * (1 if step else -1); m.rod((x + lx, 1.0, z + q * .13), (x + lx + w * .45, .52, z + q * .13), .105, .058, s // 2 + 2, coat); m.rod((x + lx + w * .45, .52, z + q * .13), (x + lx + w, .06, z + q * .13), .05, .042, s // 2 + 2, D); m.lathe(x + lx + w, 0, z + q * .13, [(.062, 0), (.05, .08)], 6, BLACK)
    m.rod((x - .66, 1.18, z), (x - .80, .62, z), .035, .05, 5, D)
    if far < 2: m.rod((x + .52, 1.34, z), (x + .86, 1.76, z), .035, .03, 5, D); m.rod((x + .98, 1.66, z + .1), (x + 1.06, 1.42, z + .1), .012, .012, 4, BLACK); m.rod((x + .98, 1.66, z - .1), (x + 1.06, 1.42, z - .1), .012, .012, 4, BLACK)
    m.box(x - .08, 1.32, z, .62, .07, .56, '#8e3b34')      # (the blanket under the saddle)
    for q in (-1, 1):
        if load == 'sacks': m.lathe(x - .44, 1.17, z + q * .40, [(.02, 0), (.17, .05), (.205, .3), (.2, .5), (.16, .7), (.02, .74)], s, SACK, axis=(1, 0, 0)); m.lathe(x - .38, 1.47, z + q * .20, [(.02, 0), (.15, .05), (.17, .3), (.14, .6), (.02, .64)], s, '#d9c08e', axis=(1, 0, 0))
        else: m.lathe(x + .1, .92, z + q * .42, [(.15, 0), (.15, .4), (.09, .5), (.09, .58), (.105, .6)], s, STEEL, gloss=.4); m.lathe(x - .26, .92, z + q * .42, [(.15, 0), (.15, .4), (.09, .5), (.09, .58), (.105, .6)], s, STEEL, gloss=.4)
    m.rod((x - .06, 1.42, z - .5), (x - .06, 1.42, z + .5), .018, .018, 4, WOOD)


def arriero(far):      # two mules on one rope, their man in front with his ruana, hat and stick
    m = M(1); mule(m, -.2, .1, far, '#6d4a34', 'sacks', 1); mule(m, -3.0, -.1, far, '#4e4038', 'cans')
    person(m, 1.75, .1, far, legs='#4a4438', ruana=('#8c4a3a', '#e2d3ae'), face=-1.35, arms=((.34, .98, -.26), (-.34, 1.02, .18)))
    m.rod((2.05, .0, -.32), (2.0, 1.35, -.26), .016, .02, 5, WOOD); a = [(1.0, 1.36, .1), (1.25, 1.02, .1), (1.62, .98, .3)]
    for p, q in zip(a, a[1:]): m.rod(p, q, .012, .012, 4, SACK)
    a = [(-1.86, 1.36, -.1), (-1.5, .95, 0), (-.98, 1.12, .1)]
    for p, q in zip(a, a[1:]): m.rod(p, q, .012, .012, 4, SACK)
    return m


def can(m, x, y, z, s): m.lathe(x, y, z, [(.16, 0), (.165, .04), (.165, .42), (.10, .53), (.095, .62), (.12, .64), (.12, .68), (.02, .70)], s, STEEL, gloss=.45)


def lechero(far):      # the milk stop at a farm gate: a stand of planks under a little tin roof, six cans, two people waiting for the jeep
    m = M(2); s = (14, 9, 6)[far]
    for x in (-1.25, 1.25):
        for z in (-.42, .5): m.rod((x, -.6, z), (x, 2.15 if z < 0 else 2.45, z), .06, .055, s // 2 + 1, CANE)
    m.box(0, .62, .04, 2.7, .07, 1.1, WOOD); m.box(0, .3, .5, 2.6, .06, .06, CANED); n = (16, 8, 1)[far]
    for k in range(n): w = 3.1 / n; x = -1.55 + k * w; c = ('#a65a42', '#97503c')[k % 2]; m.quad((x, 2.1, -.85), (x, 2.6, .85), (x + w, 2.6, .85), (x + w, 2.1, -.85), c, both=True)
    for k, (x, z) in enumerate(((-1.0, 0), (-.62, .12), (-.24, -.04), (.14, .12))): can(m, x, .69, z, s)
    can(m, 1.55, 0, -.55, s); can(m, 1.95, 0, -.3, s)
    person(m, 2.5, -.5, far, shirt='#4f7fa8', legs='#39404a', face=.35, arms=((.34, .86, -.12), (-.30, .72, -.12))); person(m, .78, .1, far, shirt='#e6dcc4', legs='#5a5040', ruana=('#e6dcc2', '#7a4a34'), sit=True, y=.24, face=.1, arms=((.18, .92, -.3), (-.18, .92, -.3)))
    return m


def mirador(far):      # a lookout: a deck of guadua on posts, a thatched hat of a roof, a bench, nobody on it but a couple looking up the valley
    m = M(3); s = (12, 8, 5)[far]; W, D, y = 4.6, 3.2, .35
    for x in (-W / 2 + .15, W / 2 - .15):
        for z in (-D / 2 + .15, D / 2 - .15): m.rod((x, -2.6, z), (x, 2.75, z), .075, .065, s // 2 + 2, CANE)
    n = (18, 9, 1)[far]
    for k in range(n): w = W / n; m.box(-W / 2 + (k + .5) * w, y - .1, 0, w * .92, .1, D, CANE if k % 2 else CANED)
    for z in (D / 2 - .15,):
        for h in (.5, .95): m.rod((-W / 2, y + h, z), (W / 2, y + h, z), .045, .045, s // 2 + 1, CANE)
    for x in (-W / 2 + .15, W / 2 - .15):
        for h in (.5, .95): m.rod((x, y + h, -D / 2 + .15), (x, y + h, D / 2 - .15), .045, .045, s // 2 + 1, CANE)
    e, r = .75, 1.35; A, B, C, D4 = (-W / 2 - e, 2.55, -D / 2 - e), (W / 2 + e, 2.55, -D / 2 - e), (W / 2 + e, 2.55, D / 2 + e), (-W / 2 - e, 2.55, D / 2 + e); L, R = (-.8, 2.55 + r, 0), (.8, 2.55 + r, 0); rows = (5, 3, 1)[far]
    for p, q, u, v in ((A, B, R, L), (C, D4, L, R), (B, C, R, R), (D4, A, L, L)):
        p, q, u, v = (np.array(t, float) for t in (p, q, u, v))
        for k in range(rows): a, b = k / rows, (k + 1) / rows; lift = np.array([0, .05, 0]); m.quad(p + (v - p) * a + lift, p + (v - p) * b, q + (u - q) * b, q + (u - q) * a + lift, THATCH if k % 2 == 0 else THATCHD, both=True)
    m.box(-.9, y + .42, -.35, 1.7, .07, .36, WOOD); [m.box(x, y, -.35, .08, .42, .3, WOOD) for x in (-1.6, -.2)]
    for k in range(3): m.box(1.55, y - .3 - .22 * k, -D / 2 - .18 - .3 * k, 1.1, .12, .32, CANED)
    person(m, .55, .85, far, shirt='#d8674a', legs='#3b4a63', hat=CREAM, face=math.pi, y=y, arms=((.42, 1.05, -.42), (-.34, .9, -.1))); person(m, 1.15, .9, far, shirt='#7fae6a', legs='#4a3f38', hat=None, face=math.pi - .25, y=y)
    return m


def sendero(far):      # where the footpath to the falls leaves: two canes and a crossbar with a plank, a low rail each side, a rack of walking sticks
    m = M(4); s = (10, 7, 5)[far]
    for x in (-1.35, 1.35): m.rod((x, -.6, 0), (x, 2.75, 0), .085, .075, s, CANE); m.rod((x * .94, -.6, .16), (x * .94, 2.5, .16), .06, .055, s, CANED)
    for y in (2.52, 2.7): m.rod((-1.75, y, .02), (1.75, y, .02), .065, .065, s, CANE)
    m.box(0, 2.02, -.02, 1.9, .40, .06, WOOD); m.box(0, 2.08, -.06, 1.72, .28, .02, '#e4d6b0'); [m.rod((x, 2.42, 0), (x, 2.55, 0), .014, .014, 4, SACK) for x in (-.7, .7)]
    for q in (-1, 1): m.rod((q * 1.35, .85, 0), (q * 3.4, .85, .3), .05, .05, s, CANE); m.rod((q * 1.35, .42, 0), (q * 3.4, .42, .3), .05, .05, s, CANED); m.rod((q * 3.4, -.5, .3), (q * 3.4, 1.1, .3), .06, .055, s, CANE)
    if far < 2: [m.rod((1.75 + .16 * k, 0, -.28), (1.78 + .16 * k, 1.15 + .06 * (k % 3), .08), .015, .015, 4, WOOD) for k in range(7)]
    return m


def caminantes(far):      # two walkers with their packs, one pointing up at the palms
    m = M(5); person(m, -.5, 0, far, shirt='#e0b13c', legs='#4c5a48', hat=CREAM, pack_='#b3402f', face=.25, arms=((.34, .9, -.12), (-.60, 1.76, -.36))); person(m, .55, .15, far, shirt='#5f93b5', legs='#50463c', hat='#7a8a5a', pack_='#3f5f7f', face=-.35, arms=((.32, .92, -.2), (-.32, .92, -.2)))
    m.rod((.78, 0, -.12), (.76, 1.2, -.1), .014, .016, 5, WOOD); return m


def foto(far):      # a mother taking a picture of the palms, her child on tiptoe beside her
    m = M(7); person(m, -.3, 0, far, shirt='#d9566b', legs='#3a4560', hat=CREAM, face=math.pi - .5, arms=((.12, 1.58, -.36), (-.12, 1.58, -.36))); k = len(m.V); person(m, .62, .1, far, shirt='#f0c63c', legs='#4d7a55', hat='#d8584a', face=math.pi + .3, arms=((.34, 1.9, -.16), (-.30, .9, -.1)))
    for i in range(k, len(m.V)): m.V[i] = np.array([.62 + (m.V[i][0] - .62) * .68, m.V[i][1] * .68, .1 + (m.V[i][2] - .1) * .68])
    return m


def tinto(far):      # two farmers at a small table with their coffee, a third with his mule at the rail
    m = M(8); s = (12, 8, 5)[far]; m.lathe(0, 0, 0, [(.22, 0), (.05, .04), (.05, .68), (.42, .70), (.42, .74), (.01, .745)], s, '#c8452f'); [m.lathe(x, .745, z, [(.045, 0), (.05, .08), (.03, .085)], 6, '#f4efe2') for x, z in ((-.18, -.05), (.17, .1))]
    for x, f, c, r in ((-.95, -1.5, '#e8e0cc', ('#7c5a3a', '#dccb9e')), (.95, 1.5, '#8fb0c8', None)): m.box(x, 0, 0, .42, .45, .42, WOOD); person(m, x, 0, far, shirt=c, legs='#4a4438', ruana=r, sit=True, face=f, arms=((.2, 1.18, -.4), (-.22, .92, -.3)))
    m.rod((2.0, 0, .3), (2.0, 1.1, .3), .05, .05, s // 2 + 1, CANE); m.rod((3.6, 0, .3), (3.6, 1.1, .3), .05, .05, s // 2 + 1, CANE); m.rod((1.8, 1.05, .3), (3.8, 1.05, .3), .045, .045, s // 2 + 1, CANE); mule(m, 3.1, 1.0, far, '#7a553c', 'sacks'); return m


def vivero(far):      # a nursery: young wax palms in rows under a strip of shade cloth, a woman watering them
    m = M(6); s = (8, 6, 4)[far]; R = np.random.default_rng(6); W, D = 7.2, 4.2
    for x in (-W / 2, 0, W / 2):
        for z in (-D / 2, D / 2): m.rod((x, -.7, z), (x, 2.3, z), .05, .045, s, CANE)
    for z in (-D / 2, D / 2): m.rod((-W / 2, 2.3, z), (W / 2, 2.3, z), .035, .035, s, CANE)
    n = (12, 6, 2)[far]
    for k in range(n): a, b = k / n, (k + 1) / n; f = lambda t: 2.3 - .22 * math.sin(math.pi * ((t * 2) % 1 if t < 1 else 1)); m.quad((-W / 2 + W * a, f(a), -D / 2), (-W / 2 + W * a, f(a), D / 2 - 1.2), (-W / 2 + W * b, f(b), D / 2 - 1.2), (-W / 2 + W * b, f(b), -D / 2), '#39503f', both=True)
    for i in range(9):
        for j in range(4):
            if far == 2 and (i + j) % 2: continue
            x, z = -3.1 + i * .78, -1.5 + j * .95; h = R.uniform(.55, 1.15); m.lathe(x, -.05, z, [(.13, 0), (.15, .3), (.14, .31)], s, BLACK); L = (7, 5, 3)[far]
            for k in range(L):
                a = k * 2.39996 + R.uniform(0, .5); d = np.array([math.cos(a), 0, math.sin(a)]); w = np.array([-d[2], 0, d[0]]); P = [np.array([x, .3, z]) + d * h * .55 * t + np.array([0, h * (1.15 * t - .55 * t * t), 0]) for t in (0, .5, 1)]; g = ('#5d8a3e', '#6f9c48', '#4f7a38')[k % 3]
                for (p, a0), (q, a1) in zip(zip(P, (.015, .075, .01)), list(zip(P, (.015, .075, .01)))[1:]): m.quad(p - w * a0, p + w * a0, q + w * a1, q - w * a1, g, both=True)
    person(m, 2.3, -2.45, far, shirt='#c9536a', legs='#3f4c66', face=2.7, arms=((.30, 1.0, -.38), (-.32, .9, -.1))); m.lathe(1.98, .84, -2.0, [(.11, 0), (.11, .22), (.05, .24)], s, '#4d9a6a'); m.rod((1.98, .92, -1.92), (1.92, 1.1, -1.62), .02, .015, 5, '#4d9a6a')
    return m


KIT = {'cc_arriero': arriero, 'cc_lechero': lechero, 'cc_mirador': mirador, 'cc_sendero': sendero, 'cc_caminantes': caminantes, 'cc_foto': foto, 'cc_tinto': tinto, 'cc_vivero': vivero}

if __name__ == '__main__':
    A = {}
    for k, f in KIT.items():
        for l, tail in enumerate(('', '-lod1', '-lod2')): q = f(l).shade(1.2, .72); A[k + tail] = pack(q); print(k + tail, len(q.I) // 3)
    p = os.path.join(ROOT, 'models', 'cocora', 'roadside.json')
    with open(p, 'w') as o: json.dump({'format': json.load(open(os.path.join(ROOT, 'models/colombia/cocora.json')))['format'], 'positionScale': SCALE, 'note': 'Valle de Cocora: what stands beside the road — tools/cocora/kit.py', 'assets': A}, o, separators=(',', ':'))
    print(os.path.getsize(p) // 1024, 'KB')
