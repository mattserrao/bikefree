#!/usr/bin/env python3
"""[tichka treatment, 24 Dec 2026] What stands beside the road over the High Atlas, as one street kit (js/world/toolbox/city/tokyo-street.js: every thing in one draw; helpers: tools/pittsburgh_kit.py): Berber houses of rammed earth on
stone feet, a kasbah with four leaning towers, shops and stalls with fossils, crystals, pots and rugs, tea tables, a kiln, a mule train, goats in a tree, a tent of goat hair, terrace walls, beehives, a mill, the great ammonite, the pass's
stone. Lettering is invented or a plain word; no real firm's.      python3 tools/tichka/street_kit.py [-v]      → models/tichka/street.json
A model's front is −z; y up; metres; a house's front wall stands on its own origin and it runs back from there, its foot going 3 m into the ground so that it can stand on a slope."""
import gzip, json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from pittsburgh_kit import M, two, rgb
from paris.street_kit import write, face, tint
from hunza.small import person as figure
from hunza.street_kit import EXTRA as HUNZA
P = lambda *a: os.path.join(ROOT, *a)
EXTRA, REACH, FOOT = {}, {}, {}
EARTHS = ('#b9805a', '#a96c4c', '#c39069', '#b4754f', '#9f6a50', '#c79b74'); STONE, STONE2, BEAM, ROOFC, LIME, DARK, PANE = '#937c67', '#826c5b', '#5a4330', '#b48f6c', '#efe4d0', '#2a221c', '#38434a'
BLUE, GREEN, WOOD = '#2f6a92', '#3c7a58', '#7a5230'
N = lambda far, a, b: b if far else a


def thing(name, reach=120, foot=.6):
    def f(fn): EXTRA[name] = fn; REACH[name] = reach; FOOT[name] = foot; return fn
    return f


def person(m, far, *a, **k): m.l = 2 if far else 1; figure(m, *a, **k)


def pise(m, x, y, z, w, d, h, col, far, lean=0., seed=0, lift=.95):
    """four walls of rammed earth round (x, z), h high, leaning in by `lean` of a metre at the top; built in lifts, each its own tone"""
    R = np.random.default_rng(seed + 5); n = 1 if far else max(1, round(h / lift)); c = rgb(col); q = lambda t: (w / 2 - lean * t, d / 2 - lean * t)
    for i in range(n):
        a, b = i / n, (i + 1) / n; (w0, d0), (w1, d1) = q(a), q(b); ya, yb = y + h * a, y + h * b; k = 1. if n == 1 else R.uniform(.95, 1.05) * (.86 if i == 0 else 1)
        for s, (p0, p1, r0, r1) in zip((1., .93, .90, .95), (((w0, -d0), (-w0, -d0), (w1, -d1), (-w1, -d1)), ((w0, d0), (w0, -d0), (w1, d1), (w1, -d1)), ((-w0, d0), (w0, d0), (-w1, d1), (w1, d1)), ((-w0, -d0), (-w0, d0), (-w1, -d1), (-w1, d1)))):
            v = [(x + p0[0], ya, z + p0[1]), (x + p1[0], ya, z + p1[1]), (x + r1[0], yb, z + r1[1]), (x + r0[0], yb, z + r0[1])]; e = np.cross(np.subtract(v[1], v[0]), np.subtract(v[3], v[0])); o = (v[0][0] - x + v[1][0] - x, 0, v[0][2] - z + v[1][2] - z)
            if np.dot(e, o) < 0: v = [v[1], v[0], v[3], v[2]]
            m.quad(*v, c * k * s)


def hole(m, side, x, y, z, w, h, frame, pane, far, deep=.05):
    """a window or door on a wall: side 'f' front (−z), 'b' back, 'l' (−x), 'r' (+x)"""
    a, b = (w + .26, h + .22), (w, h)
    for (p, q), col, o in ((a, frame, deep), (b, pane, deep + .03)):
        if col is None: continue
        y0 = y - (.11 if q > h else 0)
        if side in 'fb': m.box(x, y0, z, p, q, 2 * o, col)
        else: m.box(x, y0, z, 2 * o, q, p, col)


def flat(m, x, y, z, w, d, far, edge=.42, col=ROOFC, beams=True):
    """a flat roof of earth: a low parapet, beam ends under it at the front"""
    m.box(x, y, z, w + .34, .20, d + .34, tint(BEAM, 1.15)); pise(m, x, y + .20, z, w + .16, d + .16, edge, tint(col, .97), True); m.quad((x - w / 2, y + .30, z - d / 2), (x - w / 2, y + .30, z + d / 2), (x + w / 2, y + .30, z + d / 2), (x + w / 2, y + .30, z - d / 2), tint(col, 1.06))
    if beams and not far: [m.box(q, y - .16, z - d / 2 - .20, .13, .13, .44, BEAM) for q in np.arange(x - w / 2 + .4, x + w / 2 - .2, .95)]


def foot(m, w, d, y=.0, deep=3., col=STONE2): m.box(0, -deep, d / 2, w + .3, deep + y + .55, d + .3, col)


def drying(m, w, d, y, far, k):
    """what lies on a roof: maize, peppers, a rug over the edge, hay"""
    R = np.random.default_rng(k + 50); y += .33
    if k % 4 == 0: m.box(-w * .2, y, d * .45, w * .34, .05, d * .4, '#d9a53a'); m.box(w * .22, y, d * .5, w * .26, .05, d * .3, '#b8402a')
    if k % 4 == 1: rug(m, w * .16, y + .12, -.26, .95, 1.9, k)
    if k % 4 == 2: [m.ball(-w * .2 + R.uniform(-.8, .8), y + .3, d * .6 + R.uniform(-.7, .7), R.uniform(.55, .8), tint('#c9a95a', R.uniform(.9, 1.08)), N(far, 8, 5), sy=.7) for _ in range(N(far, 5, 2))]


RUGS = (('#b23a2c', '#f0dfc0', '#2c4a72'), ('#d08a2e', '#7a2c22', '#f0dfc0'), ('#f0e6d2', '#2a2522', '#b23a2c'), ('#2c5a78', '#f0dfc0', '#c8552f'), ('#7a2c3a', '#d9a53a', '#f0dfc0'), ('#c8552f', '#2a2522', '#e8c98a'))
def rug(m, x, y, z, w, h, k, far=False):
    """a rug hung flat, its top at y, looking along −z: plain broad stripes and a border"""
    a, b, c = RUGS[k % 6]; m.quad((x + w / 2, y - h, z), (x - w / 2, y - h, z), (x - w / 2, y, z), (x + w / 2, y, z), a, both=True); z -= .012
    if far: face(m, x - w * .32, x + w * .32, y - h * .8, y - h * .2, z, b); return
    for i, (u, v, q) in enumerate(((.05, .10, b), (.16, .19, c), (.26, .44, b), (.31, .39, c), (.56, .74, b), (.61, .69, c), (.81, .84, c), (.90, .95, b))): face(m, x - w * .46, x + w * .46, y - h * v, y - h * u, z - .002 * i, q)


# ---------------------------------------------------------------------------------------------------------------- houses
def dar(k):
    #  w, d, storeys, earth, frame, wood, what: d door in the middle, s side door, t a tower at a corner, g a roofed gallery on top, h half a storey more
    w, d, st, col, frame, wood, what = ((8.2, 7.0, 2, 0, LIME, BLUE, 'd'), (6.6, 6.4, 1, 2, None, WOOD, 's'), (9.6, 7.4, 2, 1, LIME, GREEN, 'dt'), (7.4, 6.8, 2, 3, None, WOOD, 'dh'), (10.4, 7.0, 1, 5, LIME, BLUE, 'dh'), (7.0, 7.0, 2, 4, LIME, WOOD, 'st'), (8.8, 6.6, 2, 2, LIME, GREEN, 'sh'), (6.0, 6.0, 1, 1, None, GREEN, 'd'))[k]; E = EARTHS[col]
    def f(far):
        m = M(30 + k); foot(m, w, d); H = 2.95; z = d / 2
        for s in range(st):
            y = .55 + s * H; lw = w - .22 * s; pise(m, 0, y, z, lw, d - .22 * s, H, E, far, .07, k * 3 + s); fz = .11 * s
            if s == 0:
                dx = 0 if what[0] == 'd' else -w * .28; hole(m, 'f', dx, .55, fz, 1.15, 2.05, frame or tint(E, .72), wood, far)
                if not far: m.box(dx, .10, -.45, 1.7, .30, .9, STONE); [m.box(dx + q, 1.0, -.10, .05, 1.35, .03, tint(wood, .7)) for q in (-.28, 0, .28)]
            for x in ((-w * .33, w * .33) if s == 0 and what[0] == 'd' else (0., w * .32) if s == 0 else (-w * .32, 0., w * .32)): hole(m, 'f', x, y + 1.05 - .1 * s, fz + .03, .62, .86, frame, PANE, far)
            for sd, x in (('l', -lw / 2), ('r', lw / 2)):
                for q in ((.26, .52, .78) if s else (.34, .70)): hole(m, sd, x, y + 1.15, d * q, .55, .72, frame, PANE, far)
            hole(m, 'b', w * .15, y + 1.2, d - fz, .55, .7, None, PANE, far)
        y = .55 + st * H; tw = w - .22 * (st - 1); flat(m, 0, y, z, tw, d - .2, far)
        if 'h' in what: hw = w * .46; pise(m, -w * .24, y + .2, z + .3, hw, d * .7, 2.3, tint(E, 1.05), far, .05, k); hole(m, 'f', -w * .24, y + 1.0, z + .3 - d * .35, .6, .8, frame, PANE, far); hole(m, 'r', -w * .24 + hw / 2, y + .5, z + .3, .8, 1.6, None, wood, far); flat(m, -w * .24, y + 2.5, z + .3, hw, d * .7, far, .3)
        if 'g' in what:
            for x in np.linspace(-tw / 2 + .3, tw / 2 - .3, N(far, 5, 3)): m.box(x, y + .3, .6, .16, 2.1, .16, BEAM)
            m.box(0, y + 2.4, d * .30, tw - .2, .22, d * .56, tint(ROOFC, .92)); pise(m, 0, y + .25, d * .58, tw - .3, .3, 2.15, tint(E, .95), True)
        if 't' in what: pise(m, w * .30, y, z + d * .2, 2.7, 2.7, 3.4, tint(E, 1.03), far, .22, k); hole(m, 'f', w * .30, y + 1.7, z + d * .2 - 1.24, .45, .75, LIME, PANE, far); [m.box(w * .30 + a, y + 3.3, z + d * .2 + b, .5, .65, .5, tint(E, 1.06)) for a in (-.9, .9) for b in (-.9, .9)]
        if 'g' not in what and 'h' not in what: drying(m, w, d, y, far, k)
        return m
    return f
for k in range(8): thing(f'dar{k}', 900, .3)(dar(k))


@thing('kasbah', 2600, .3)
def kasbah(far):      # a lord's house: four leaning towers round a high block, small windows, stepped corners; 20 m
    m = M(60); E = EARTHS[3]; w = 17.; m.box(0, -5, w / 2, w + 1.4, 6.2, w + 1.4, STONE2); pise(m, 0, 1.0, w / 2, w, w, 8.8, E, far, .3, 1, 1.1); m.quad((-w / 2 + .5, 9.3, .5), (-w / 2 + .5, 9.3, w - .5), (w / 2 - .5, 9.3, w - .5), (w / 2 - .5, 9.3, .5), ROOFC)
    for i, x in enumerate(np.linspace(-w / 2 + 3.4, w / 2 - 3.4, N(far, 7, 4))): m.box(x, 9.7, .35, .75, .8, .5, tint(E, 1.05)); m.box(x, 9.7, w - .35, .75, .8, .5, tint(E, .98))
    hole(m, 'f', 0, 1.0, .05, 2.3, 3.4, LIME, WOOD, far, .12)
    for y in (4.6, 7.0):
        for x in (-4.2, -1.6, 1.6, 4.2): hole(m, 'f', x, y, .16 + .02 * y, .6, .95, LIME if y > 5 else None, PANE, far, .1)
        for s in 'lr':
            for q in (.3, .5, .7): hole(m, s, (-1 if s == 'l' else 1) * (w / 2 - .12 - .02 * y), y, w * q, .6, .95, None, PANE, far, .1)
    if not far:      # brickwork in relief: a band under the parapet, blind niches between the windows, beams over the gate, piers at its sides
        for sd in 'flr':
            for u in np.arange(-6.2, 6.3, .62):
                q = (u, .30) if sd == 'f' else ((-1 if sd == 'l' else 1) * (w / 2 - .30), w / 2 + u); hole(m, sd, q[0], 8.75, q[1], .22, .62, None, tint(E, .55), far, .05)
            for y in (8.45, 9.5): (m.box(0, y, .24, w - .5, .16, .20, tint(E, 1.12)) if sd == 'f' else m.box((-1 if sd == 'l' else 1) * (w / 2 - .24), y, w / 2, .20, .16, w - .5, tint(E, 1.12)))
        for x in (-5.6, -2.9, 2.9, 5.6): m.box(x, 1.0, -.02, .42, 7.3, .34, tint(E, .90))
        m.box(0, 4.5, -.12, 3.3, .24, .36, BEAM); [m.box(q * 1.55, 1.0, -.16, .42, 3.5, .5, tint(E, .82)) for q in (-1, 1)]; [m.box(q, 1.05, -.09, .07, 3.2, .06, tint(WOOD, .6)) for q in (-.75, -.38, 0, .38, .75)]
        for x in np.arange(-7.4, 7.5, 1.06): m.box(x, 8.15, .02, .15, .15, .62, BEAM)
    for i, (x, z) in enumerate(((-w / 2, 0), (w / 2, 0), (-w / 2, w), (w / 2, w))):
        t = 4.6; h = 14.2 + (.0, .8, 1.3, .4)[i]; pise(m, x, .6, z, t, t, h, tint(E, 1.03 + .02 * i), far, .75, 7 + i, 1.15); q = t / 2 - .75
        for a in (-1, 1):
            for b in (-1, 1): m.box(x + a * (q - .22), .6 + h, z + b * (q - .22), .55, 1.05, .55, tint(E, 1.1)); m.box(x + a * (q - .22), 1.65 + h, z + b * (q - .22), .30, .42, .30, tint(E, 1.1))
        m.box(x, .3 + h, z, 2 * q - .1, .35, 2 * q - .1, tint(E, .9))
        for y in (6.0, 8.8, 11.4):
            o = t / 2 - .75 * (y - .2) / h; [hole(m, s, x + (0 if s in 'fb' else (-o if s == 'l' else o)), y, z + (0 if s in 'lr' else (-o if s == 'f' else o)), .42, .8, LIME if y > 9 else None, PANE, far, .06) for s in ('f', 'l', 'r', 'b')[:N(far, 4, 3)]]
        if not far:
            for y in (4.6, 10.1, 12.6): o = t / 2 - .75 * (y - .5) / h; m.box(x, y, z, 2 * o + .10, .15, 2 * o + .10, tint(E, 1.12))      # (string courses round each tower)
            for s, a in (('f', 0), ('l', 1), ('r', 1)):      # plain slots near the top, in shade
                o = t / 2 - .75 * 12.9 / h
                for u in (-.8, -.4, 0, .4, .8): hole(m, s, x + (u if s == 'f' else (-o if s == 'l' else o)), 13.0, z + (-o if s == 'f' else u), .18, .75, None, tint(E, .55), far, .03)
    return m


# ---------------------------------------------------------------------------------------------------------------- shops and stalls
CR = ('#8a5ab0', '#c98ad0', '#e6dcd0', '#d8632f', '#4aa08a', '#e2b23c', '#6a4a9a', '#f0eee8')
def crystals(m, x, y, z, w, far, seed, big=1.):
    R = np.random.default_rng(seed)
    for u in np.arange(-w / 2 + .15, w / 2 - .1, N(far, .30, .7)):
        c = CR[R.integers(8)]; r = R.uniform(.09, .15) * big; t = R.integers(3)
        if t == 0: m.lathe(x + u, y, z, [(r * 1.1, 0), (r * 1.2, r * .7), (.01, r * 1.1)], 6, '#5a4a44'); m.lathe(x + u, y + r * .55, z - r * .5, [(r * .7, 0), (.01, r * .8)], 5, c, gloss=.6)      # (a geode, broken open)
        else: m.lathe(x + u, y, z, [(r, 0), (r * .8, r * 1.4), (.01, r * 2.2)], 5, c, gloss=.6)


def spiral(m, x, y, z, R_, col, col2, far, yaw=0.):
    """an ammonite standing on edge, its flat side to −z"""
    n = N(far, 54, 26); turns = 2.6; c, s = math.cos(yaw), math.sin(yaw)
    for i in range(n):
        a = i / n; t = a * turns * 6.2832; r = R_ * (1 - a) ** 1.15 * .72 + .02 * R_; q = R_ * (.27 * (1 - a) ** 1.05 + .02); u, v = math.cos(t) * r, math.sin(t) * r; m.ball(x + u * c, y + v, z + u * s, q, col if i % 2 else col2, N(far, 8, 5), gloss=.25)


def slab_table(m, x, z, w, d, h, col, far): m.box(x, h - .07, z, w, .07, d, col); [m.box(x + a * (w / 2 - .08), 0, z + b * (d / 2 - .08), .08, h - .07, .08, BEAM) for a in (-1, 1) for b in (-1, 1)]


POTS = ('#b5633a', '#c97a48', '#a4522f', '#2f6a92', '#d9a53a', '#3c7a58', '#efe4d0', '#c8552f')
def pot(m, x, y, z, k, h, col, far, kind=0):
    s = N(far, 9, 5); pr = (((.16, 0), (.30, .28), (.33, .50), (.22, .78), (.17, .86), (.21, .95)), ((.20, 0), (.38, .20), (.40, .34), (.30, .50), (.34, .56)), ((.12, 0), (.20, .30), (.26, .62), (.12, .84), (.10, .98), (.15, 1.05)), ((.34, 0), (.38, .12), (.22, .48), (.06, .78), (.08, .84), (.01, .90)))[kind % 4]
    m.lathe(x, y, z, [(r * k, v * h) for r, v in pr], s, col, gloss=.2)


def awning(m, x0, x1, y, a, b, far, out=2.0):
    n = N(far, max(2, round((x1 - x0) / .55)), 1)
    for i in range(n): p, q = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; m.quad((p, y, 0), (p, y - .5, -out), (q, y - .5, -out), (q, y, 0), a if i % 2 == 0 else b, both=True)
    for x in (x0 + .06, x1 - .06): m.rod((x, 0, -out + .06), (x, y - .5, -out + .06), .04, .04, N(far, 6, 4), BEAM)


def sign(m, t, x, y, z, w, col, ink, far, h=.6): m.box(x, y, z + .04, w, h, .1, col); (not far) and write(m, t, x, y + h * .2, z - .03, h * .58, ink, most=w * .86)


def shelves(m, x0, x1, y0, y1, z, far, what, seed):
    face(m, x0, x1, y0, y1, z, DARK)
    for r in range(N(far, 3, 2)):
        y = y0 + .15 + r * (y1 - y0 - .2) / N(far, 3, 2); m.box((x0 + x1) / 2, y - .05, z - .18, x1 - x0, .05, .36, WOOD)
        if what == 'x': crystals(m, (x0 + x1) / 2, y, z - .2, x1 - x0 - .2, far, seed + r)
        elif what == 'p': [pot(m, u, y, z - .2, .50, .52, POTS[(i * 3 + r + seed) % 8], far, i + r) for i, u in enumerate(np.arange(x0 + .25, x1 - .15, N(far, .42, .9)))]
        else: [m.lathe(u, y, z - .2, [(.11, 0), (.12, .2), (.09, .3), (.001, .34)], N(far, 7, 4), ('#d9a53a', '#c8552f', '#8a9a4a', '#b23a2c')[(i + r) % 4]) for i, u in enumerate(np.arange(x0 + .2, x1 - .1, N(far, .32, .8)))]


def hanut(k):
    """a shop of one storey with an open front: fossils, pots, rugs, tea, grills, honey"""
    w, d, col, what, text, board, ink, cl = ((7.6, 5.4, 2, 'x', 'FOSSILES', '#2f6a92', '#f4ead6', ('#2f6a92', '#f0e6d2')), (7.0, 5.2, 0, 'p', 'POTERIE', '#a4522f', '#f8ecd4', ('#c8552f', '#f0e6d2')), (8.4, 5.6, 5, 'r', 'TAPIS', '#7a2c3a', '#f4e2b8', None), (9.2, 6.0, 1, 't', 'THÉ À LA MENTHE', '#3c7a58', '#f8f0dc', ('#3c7a58', '#f0e6d2')),
                                          (7.2, 5.4, 3, 'g', 'GRILLADES', '#c8452e', '#f8f0dc', ('#c8452e', '#f0e6d2')), (6.4, 5.0, 2, 'm', 'MIEL ET NOIX', '#d9a53a', '#3a2a1c', ('#d9a53a', '#f0e6d2')), (7.8, 5.4, 4, 'x', 'CRISTAUX', '#6a4a9a', '#f4ead6', ('#6a4a9a', '#f0e6d2')))[k]; E = EARTHS[col]
    def f(far):
        m = M(80 + k); foot(m, w, d, -.45); pise(m, 0, .1, d / 2, w, d, 3.1, E, far, .05, k); flat(m, 0, 3.2, d / 2, w, d, far, .5); x0, x1 = -w / 2 + .5, w / 2 - 1.9
        for s in 'lr': hole(m, s, (-1 if s == 'l' else 1) * w / 2, 1.3, d * .5, .6, .8, LIME, PANE, far)
        hole(m, 'f', w / 2 - 1.0, .1, 0, .95, 2.1, LIME, tint(board, .9), far)
        if what == 'r':
            for i in range(N(far, 4, 3)): rug(m, x0 + .7 + i * (x1 - x0 - .9) / N(far, 3, 2), 2.7, -.10, 1.25, 2.3, i + k, far)
            m.rod((x0, 2.72, -.12), (x1, 2.72, -.12), .03, .03, 4, BEAM)
        else: shelves(m, x0, x1, .85, 2.45, -.03, far, what if what in 'xp' else 'm', k); m.box((x0 + x1) / 2, .1, -.40, x1 - x0, .75, .7, tint(E, .88)); m.box((x0 + x1) / 2, .85, -.40, x1 - x0 + .1, .06, .8, WOOD)
        if what == 'x': crystals(m, (x0 + x1) / 2, .91, -.45, x1 - x0, far, k + 9, 1.4)
        if what == 'p': [pot(m, x0 + .3 + i * .75, 0, -1.5 - .3 * (i % 2), 1.0, .9, POTS[(i * 5 + 1) % 8], far, i) for i in range(N(far, 6, 3))]
        if what == 't': [(slab_table(m, x, -1.9, .8, .8, .72, tint(BLUE, 1.1), far), m.lathe(x, .72, -1.9, [(.16, 0), (.16, .02)], 8, '#d8d8d4', gloss=.8), m.lathe(x, .74, -1.9, [(.06, 0), (.09, .08), (.05, .17), (.01, .24)], N(far, 8, 5), '#d8d8d4', gloss=.8), [m.box(x + q, 0, -1.9, .36, .45, .36, WOOD) for q in (-.75, .75)]) for x in (-3.0, -.6, 1.8)]
        if what == 'g': m.box(-.6, 0, -2.5, 1.7, .8, .5, '#3a3634'); m.box(-.6, .8, -2.5, 1.6, .05, .42, '#c8552f', glow=.35); [m.lathe(x0 + .4 + i * .55, .91, -.5, [(.20, 0), (.21, .05), (.12, .22), (.03, .33), (.04, .37), (.001, .4)], N(far, 8, 5), ('#b5633a', '#a4522f')[i % 2]) for i in range(N(far, 6, 3))]
        if cl: awning(m, x0 - .3, x1 + .3, 2.95, *cl, far)
        sign(m, text, 0, 3.32, -.30, w * .62, board, ink, far); return m
    return f
for k in range(7): thing(f'hanut{k}', 620, .3)(hanut(k))


def stall(k):
    """a table of planks by the road under a cloth on poles"""
    what, cloth = (('x', '#2f6a92'), ('p', '#c8552f'), ('x', '#d9a53a'), ('m', '#3c7a58'))[k]
    def f(far):
        m = M(100 + k)
        for i, (z, h) in enumerate(((-.5, .72), (.25, 1.02), (.95, 1.32))):
            m.box(0, h - .06, z, 4.6, .07, .72, WOOD); m.box(0, 0, z + .28, 4.5, h - .06, .06, tint(cloth, .8))
            if what == 'x': crystals(m, 0, h, z, 4.4, far, k * 7 + i, 1.5)
            elif what == 'p': [pot(m, u, h, z, .62, .58, POTS[(j * 3 + i + k) % 8], far, j + i) for j, u in enumerate(np.arange(-2.05, 2.1, N(far, .52, 1.0)))]
            else: [m.lathe(u, h, z, [(.10, 0), (.11, .2), (.08, .27), (.001, .3)], N(far, 7, 4), ('#d9a53a', '#c98a2e', '#a4622a')[j % 3], gloss=.6) for j, u in enumerate(np.arange(-2.05, 2.1, N(far, .3, .7)))]
        for x in (-2.5, 2.5):
            for z, h in ((-1.3, 2.5), (1.5, 2.9)): m.rod((x, 0, z), (x, h, z), .045, .04, N(far, 6, 4), BEAM)
        for i in range(N(far, 5, 1)): n = N(far, 5, 1); a, b = -2.7 + 5.4 * i / n, -2.7 + 5.4 * (i + 1) / n; m.quad((a, 2.9, 1.6), (a, 2.45, -1.5), (b, 2.45, -1.5), (b, 2.9, 1.6), cloth if i % 2 == 0 else '#f0e6d2', both=True)
        if what == 'x': spiral(m, 1.75, .62, -1.35, .55, '#8a7462', '#6a5848', far)
        return m
    return f
for k in range(4): thing(f'stall{k}', 420, .5)(stall(k))


@thing('ammonite', 900, 1.)
def ammonite(far): m = M(111); m.box(0, -.6, 0, 3.4, 1.0, 1.5, STONE2); m.rod((0, 1.95, -.22), (0, 1.95, .22), .75, .75, N(far, 14, 8), '#6d5a4c'); spiral(m, 0, 1.95, 0, 2.0, '#9a8470', '#735f50', far); return m      # a giant of its kind, on a block of stone


@thing('potrow', 300, .4)
def potrow(far):      # 4 m of pots set out in ranks on a low step of earth
    m = M(112); m.box(0, -.3, .55, 4.0, .65, .8, EARTHS[1]); R = np.random.default_rng(4)
    for i, u in enumerate(np.arange(-1.75, 1.9, N(far, .58, 1.1))): pot(m, u, .35, .5, .95, .95, POTS[(i * 3) % 8], far, i); pot(m, u + .2, 0, -.25, .8, .7, POTS[(i * 5 + 2) % 8], far, i + 1)
    return m


@thing('four', 420, .6)
def kiln(far):      # a potter's kiln: a round tower of earth with a fire hole, soot over it, pots waiting
    m = M(113); s = N(far, 18, 9); m.lathe(0, -.6, 1.9, [(2.0, 0, STONE2), (1.95, 1.0, EARTHS[1]), (1.75, 2.2, EARTHS[3]), (1.45, 3.1, EARTHS[0]), (1.15, 3.5, '#4a3a32'), (.9, 3.5, '#2a221c'), (.001, 3.3, '#2a221c')], s, EARTHS[3]); m.box(0, 0, .02, .95, .95, .5, '#2a1a14'); m.box(0, .06, -.24, .6, .4, .1, '#ff8a3a', glow=.7)
    for i in range(N(far, 10, 4)): pot(m, -3.6 + (i % 5) * .62, 0, .4 + (i // 5) * .7, .9, .85, POTS[i % 3], far, i)
    [m.rod((2.6, .1 + .16 * i, -.3), (3.9, .1 + .16 * i, .2), .08, .08, 5, BEAM) for i in range(3)]; return m


@thing('ligne', 360, 0)
def rugline(far):      # rugs hung on a line between poles, 7 m
    m = M(114); [m.rod((x, 0, 0), (x, 2.7, 0), .06, .05, N(far, 6, 4), BEAM) for x in (-3.6, 0, 3.6)]; m.rod((-3.6, 2.6, 0), (3.6, 2.6, 0), .02, .02, 3, '#d8cbb0')
    for i in range(5): rug(m, -2.9 + i * 1.42, 2.55, -.02, 1.25, 1.9 + .25 * (i % 2), i, far)
    return m


@thing('laine', 300, 0)
def rugwall(far):      # washed rugs over a low wall
    m = M(115); wall(m, 6.2, .95, far, 3); [m.quad((-2.5 + i * 1.6, .98, -.30), (-2.5 + i * 1.6, .98, .30), (-1.35 + i * 1.6, .98, .30), (-1.35 + i * 1.6, .98, -.30), RUGS[(i + 2) % 6][0]) or rug(m, -1.92 + i * 1.6, .98, -.31, 1.15, .80, i + 2, far) for i in range(4)]; return m


@thing('the', 160, .5)
def tea(far):      # a low round table with a tray, a pot and glasses, cushions and a rug under it
    m = M(116); m.box(0, .0, 0, 2.6, .03, 2.0, '#b23a2c'); m.box(0, .03, 0, 2.2, .01, 1.6, '#e8c98a'); m.lathe(0, 0, 0, [(.10, 0), (.10, .38), (.46, .40), (.46, .45), (.001, .46)], N(far, 14, 7), WOOD); m.lathe(0, .46, 0, [(.34, 0), (.35, .03), (.001, .035)], N(far, 14, 7), '#dcdcd6', gloss=.9); m.lathe(0, .5, 0, [(.07, 0), (.11, .10), (.06, .20), (.012, .30)], N(far, 9, 5), '#e4e4de', gloss=.9)
    if not far: [m.lathe(math.cos(a) * .23, .5, math.sin(a) * .23, [(.03, 0), (.035, .09)], 6, '#7a9a3a', gloss=.7) for a in np.arange(0, 6.2, 1.05)]
    for i, (x, z) in enumerate(((-.95, -.3), (.95, -.2), (0, .85), (-.6, .7))): m.box(x, .03, z, .55, .18, .5, RUGS[i][0])
    return m


@thing('banc', 160, .5)
def cafe(far):      # a table and four stools of a roadside café under a parasol
    m = M(117); slab_table(m, 0, 0, .85, .85, .74, tint(BLUE, 1.2), far); [m.box(a, 0, b, .36, .45, .36, WOOD) for a, b in ((-.8, 0), (.8, 0), (0, .8), (0, -.8))]; m.rod((0, 0, 0), (0, 2.5, 0), .03, .03, 5, '#e8e0d0'); m.lathe(0, 2.15, 0, [(1.45, 0), (.001, .5)], N(far, 10, 6), '#c8552f'); m.lathe(0, 2.14, 0, [(.001, .48), (1.45, 0)], N(far, 10, 6), '#8a3a22'); m.lathe(0, .74, 0, [(.07, 0), (.1, .09), (.04, .2)], 7, '#e4e4de', gloss=.9); return m


# ---------------------------------------------------------------------------------------------------------------- walls, fields, work
def wall(m, L, h, far, seed, thick=.52, col=STONE, deep=.6):
    R = np.random.default_rng(seed); rows = N(far, max(2, round((h + deep) / .24)), 2); hh = (h + deep) / rows
    for r in range(rows):
        x = -L / 2 - (0 if far else R.uniform(0, .3)); y = -deep + r * hh
        while x < L / 2: w = L if far else R.uniform(.26, .74); a, b = max(-L / 2, x), min(L / 2, x + w); (b - a > .05) and m.box((a + b) / 2, y, 0, b - a - (0 if far else .015), hh, thick - .02 * (r % 2) + (0 if far else R.uniform(-.03, .03)), tint(col, R.uniform(.88, 1.09))); x += w


for k, (h, L) in enumerate(((.85, 4.0), (1.5, 4.0), (2.3, 4.0))): thing(('mur', 'murhaut', 'soutien')[k], 420, 0)((lambda h, L, k: lambda far: (lambda m: (wall(m, L, h, far, 20 + k), m)[1])(M(120 + k)))(h, L, k))


@thing('orge', 260, 0)
def barley(far):      # a bed of young barley, 4 by 5 m: rows of thin blades of uneven height, the earth between them
    m = M(125); R = np.random.default_rng(3); m.quad((-2, .02, -2.5), (-2, .02, 2.5), (2, .02, 2.5), (2, .02, -2.5), '#6f6a40')
    for i, z in enumerate(np.arange(-2.35, 2.45, N(far, .31, .8))):
        x = -2.
        while x < 2.: w = R.uniform(.10, .24) * N(far, 1, 2.6); h = R.uniform(.24, .50); d = R.uniform(-.07, .07); o = R.uniform(-.05, .05); c = tint('#7a8450', R.uniform(.74, 1.18)); m.quad((x, 0, z + o), (x + w * .8, 0, z + o + d), (x + w * .62, h, z + o + d + .08), (x + w * .22, h * R.uniform(.7, 1.), z + o + .08), c, both=True); x += w * R.uniform(.9, 1.35)
    return m


@thing('ruche', 220, .5)
def hives(far):      # beehives painted in plain colours, on stones
    m = M(126)
    for i in range(7): x = -4.2 + i * 1.4; c = ('#e8dcc0', '#2f6a92', '#d9a53a', '#c8552f', '#3c7a58', '#e8dcc0', '#7a2c3a')[i]; m.box(x, 0, 0, .7, .2, .6, STONE2); m.box(x, .2, 0, .6, .62, .55, c); m.box(x, .82, 0, .68, .08, .64, '#d8d4c8'); m.box(x, .27, -.29, .34, .05, .06, DARK)
    return m


@thing('moulin', 520, .3)
def mill(far):      # a small water mill of rough stone: a wooden channel on trestles, a wheel, water falling from it
    m = M(127); foot(m, 5.4, 4.6, -.4, 3, STONE2); m.box(0, 0, 2.3, 5.2, 2.7, 4.4, STONE); hole(m, 'f', -.9, .0, .1, 1.0, 1.9, BEAM, WOOD, far); hole(m, 'f', 1.1, 1.1, .1, .6, .6, BEAM, PANE, far); flat(m, 0, 2.7, 2.3, 5.2, 4.4, far, .3); x = 3.35; s = N(far, 14, 8)
    for q in (0, .7): m.ring(x + q, 1.55, 1.2, 1.55, .08, s, BEAM, axis=(1, 0, 0), sides=4)
    for i in range(s): a = i / s * 6.283; m.box(x + .35, 1.55 + math.sin(a) * 1.5 - .06, 1.2 + math.cos(a) * 1.5, .72, .12, .34, tint(WOOD, .9 + .2 * (i % 2)))
    m.box(x + .35, 3.12, 4.9, .7, .10, 8.0, WOOD); [m.box(x + .35 + a, 3.2, 4.9, .08, .28, 8.0, WOOD) for a in (-.33, .33)]; m.box(x + .35, 3.24, 4.9, .55, .05, 8.0, '#a8c8c8', gloss=.8); [m.rod((x + .35 + a, 0, z), (x + .35, 3.15, z), .07, .06, 5, BEAM) for z in (3.4, 6, 8.6) for a in (-.6, .6)]
    m.quad((x + .1, 0, -.62), (x + .6, 0, -.62), (x + .6, 3.2, .85), (x + .1, 3.2, .85), '#dbe8e8', gloss=.4, both=True); m.lathe(x + .35, -.1, -.7, [(1.3, 0), (1.2, .12), (.001, .14)], N(far, 12, 7), '#8fb4b4', gloss=.8); return m


@thing('aire', 320, .3)
def threshing(far):      # a round floor of flat stones, a heap of straw, a fork, two mules tied to the post in its middle
    m = M(128); m.lathe(0, -.5, 0, [(5.6, 0), (5.6, .62), (.001, .66)], N(far, 26, 12), '#c0a888'); m.rod((0, 0, 0), (0, 1.9, 0), .07, .06, 5, BEAM); R = np.random.default_rng(8); [m.ball(R.uniform(-2.2, 2.2), .25, R.uniform(-2.2, 2.2), R.uniform(.5, .9), '#d9b45a', N(far, 7, 5), sy=.32) for _ in range(N(far, 12, 4))]; m.ball(3.0, .5, 3.2, 1.7, '#cfa64c', N(far, 10, 6), sy=.8); return m


@thing('puits', 220, .6)
def well(far):
    m = M(129); s = N(far, 14, 8); m.lathe(0, -.5, 0, [(1.0, 0), (1.0, 1.3), (.78, 1.32), (.76, .7), (.001, .68)], s, STONE); [m.box(q * 1.0, 0, 0, .3, 2.3, .3, EARTHS[0]) for q in (-1, 1)]; m.rod((-1.1, 2.2, 0), (1.1, 2.2, 0), .08, .08, 6, BEAM); m.rod((0, 2.2, 0), (0, 1.0, 0), .015, .015, 3, '#d8cbb0'); m.lathe(0, .75, 0, [(.13, 0), (.16, .28)], 8, '#4a4a46'); return m


# ---------------------------------------------------------------------------------------------------------------- animals and people
def beast(m, x, z, k, col, far, load=None, head=0., yaw=0.):
    """a mule (k about 1), its front −z; load: 'p' panniers, 'r' a rolled carpet, 's' sacks"""
    n = N(far, 8, 5); c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c - d * s) * k, b * k, z + (a * s + d * c) * k); rod = lambda a, b, r0, r1, q=col: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, q)
    rod((0, 1.02, -.62), (0, 1.0, .62), .27, .29); m.ball(*w(0, 1.02, -.6), .28 * k, col, n); m.ball(*w(0, 1.02, .6), .30 * k, col, n); rod((0, 1.12, -.72), (0, 1.58 - head * .7, -1.12 - head * .2), .19, .13); hy = 1.60 - head * .75; rod((0, hy + .03, -1.05 - head * .2), (0, hy - .20, -1.52 - head * .1), .135, .075, tint(col, .95)); rod((0, hy - .17, -1.46 - head * .1), (0, hy - .24, -1.60 - head * .1), .08, .06, '#d8ccba')
    for q in (-1, 1):
        rod((q * .07, hy + .10, -1.06 - head * .2), (q * .12, hy + .40, -1.02 - head * .2), .045, .012)
        for d in (-.52, .55): rod((q * .15, .95, d), (q * .15, .48, d + .04), .10, .055); rod((q * .15, .48, d + .04), (q * .15, .0, d), .055, .05, tint(col, .72))
    rod((0, 1.1, .86), (0, .55, .98), .035, .06, tint(col, .55)); (not far) and rod((0, 1.36, -.66), (0, 1.80 - head * .7, -1.02 - head * .2), .05, .05, tint(col, .5))
    if load: m.quad(w(-.34, 1.34, -.34), w(-.34, 1.34, .40), w(.34, 1.34, .40), w(.34, 1.34, -.34), '#b23a2c', both=True); [m.quad(w(q * .34, 1.34, -.34), w(q * .36, .92, -.34), w(q * .36, .92, .40), w(q * .34, 1.34, .40), '#b23a2c', both=True) for q in (-1, 1)]
    if load == 'p':
        for q in (-1, 1): m.lathe(*w(q * .56, .74, .02), [(.20 * k, 0), (.30 * k, .5 * k), (.27 * k, .54 * k)], n, '#c9a262'); m.ball(*w(q * .56, 1.26, .02), .27 * k, ('#7f9c3e', '#d9a53a')[q > 0], n, sy=.6)
    if load == 'r': rod((0, 1.52, -.95), (0, 1.52, .95), .24, .24, '#c8452e'); [rod((0, 1.52, d), (0, 1.52, d + .10), .25, .25, q) for d, q in ((-.90, '#f0dfc0'), (-.55, '#2c4a72'), (-.05, '#f0dfc0'), (.42, '#2c4a72'), (.80, '#f0dfc0'))]
    if load == 's': [m.ball(*w(q * .42, 1.28, d), .30 * k, '#d8cbb0', n, sy=.8) for q in (-1, 1) for d in (-.18, .3)]


MULES = ('#6a4e3c', '#8a7462', '#4a3a32', '#9a8a78', '#7a5a42')
for k, (ld, hd) in enumerate((('p', 0), ('r', 0), ('s', .1), (None, .9), ('p', .05))): thing(f'mule{k}', 260, .7)((lambda k, ld, hd: lambda far: (lambda m: (beast(m, 0, 0, 1., MULES[k], far, ld, hd), m)[1])(M(130 + k)))(k, ld, hd))


GOATS = ('#3a302a', '#6a4a36', '#e6dccb', '#8a6a4e', '#2a2624')
def goat(m, x, y, z, k, col, far, yaw=0., down=0.):
    n = N(far, 6, 4); c, s = math.cos(yaw), math.sin(yaw); w = lambda a, b, d: (x + (a * c - d * s) * k, y + b * k, z + (a * s + d * c) * k); rod = lambda a, b, r0, r1, q=col: m.rod(w(*a), w(*b), r0 * k, r1 * k, n, q)
    rod((0, .58, -.36), (0, .60, .38), .17, .19); m.ball(*w(0, .59, .36), .19 * k, col, n); m.ball(*w(0, .58, -.34), .175 * k, col, n); h = .92 - down * .6; rod((0, .66, -.40), (0, h, -.60), .11, .08); rod((0, h + .03, -.55), (0, h - .10, -.84), .085, .045)
    for q in (-1, 1): rod((q * .035, h + .08, -.57), (q * .07, h + .32, -.44), .022, .008, '#c9b896'); [rod((q * .10, .50, d), (q * .10, 0, d), .045, .032, tint(col, .8)) for d in (-.32, .34)]
for k in range(5): thing(f'chevre{k}', 200, .5)((lambda k: lambda far: (lambda m: (goat(m, 0, 0, 0, 1.15, GOATS[k], far, 0, .9 if k % 2 else 0), m)[1])(M(140 + k)))(k))


def sheep(k):
    def f(far):
        m = M(150 + k); n = N(far, 8, 5); c = ('#e2d6c2', '#d4c6b0', '#8a7462')[k]; m.ball(0, .62, .02, .36, c, n, sy=.86); m.ball(0, .60, .32, .33, c, n, sy=.88); m.ball(0, .60, -.24, .30, c, n, sy=.88); d = .35 if k == 1 else 0; m.rod((0, .72 - d, -.48), (0, .60 - d, -.80), .12, .06, n, ('#3a302a', '#4a3e36', '#2a2624')[k]); [m.rod((q * .15, .42, z), (q * .15, 0, z), .05, .04, 4, '#4a3e36') for q in (-1, 1) for z in (-.22, .32)]; return m
    return f
for k in range(3): thing(f'mouton{k}', 240, .5)(sheep(k))


@thing('arganier', 520, .8)
def goat_tree(far):      # an old thorny tree with goats standing on its boughs
    m = M(160); R = np.random.default_rng(5); T = '#7a6450'; s = N(far, 8, 5); m.lathe(0, -.4, 0, [(.75, 0), (.46, .5), (.38, 1.2)], s, T); P_ = []
    for i in range(6): a = i / 6 * 6.283 + R.uniform(-.2, .2); L = R.uniform(2.6, 3.6); b = (math.cos(a) * L * .5, 2.0 + R.uniform(0, .4), math.sin(a) * L * .5); e = (math.cos(a) * L, 2.75 + R.uniform(0, 1.1), math.sin(a) * L); m.rod((0, .8, 0), b, .30, .19, s, T); m.rod(b, e, .19, .09, s, T); P_.append((b, e, a)); up = (b[0] * .6, 4.3 + R.uniform(0, .6), b[2] * .6); m.rod(b, up, .13, .06, 5, T)
    m.rod((0, .8, 0), (.2, 4.6, .1), .3, .1, s, T)
    for b, e, a in P_ + [((0, 4, 0), (0, 5.0, 0), 0)]:
        for j in range(N(far, 7, 3)): q = np.array(e) * (1.22, 1.0, 1.22) + R.normal(0, .55, 3) * (1, .40, 1) + (0, .1, 0); m.ball(*q, R.uniform(.42, .72), tint('#6b7a38', R.uniform(.8, 1.2)), N(far, 6, 5), sy=.62)
    for i, (b, e, a) in enumerate(P_): t = .72; p = np.array(b) + (np.array(e) - b) * t; goat(m, p[0], p[1] + .12, p[2], 1.25, ('#efe6d6', '#c08a5e', '#e6dccb')[i % 3], far, a + 1.4 * (i % 2))
    goat(m, .1, 5.25, .1, 1.25, '#f2eadc', far, .7); goat(m, 2.0, 0, -2.6, 1.05, GOATS[0], far, 2.2, .8); goat(m, -2.6, 0, -1.6, 1.05, GOATS[1], far, .4); return m


WEAR = (('#d9c9a8', '#efe4d0', 0), ('#7a5a42', '#d8c8a8', 0), ('#2c4a72', '#efe4d0', 0), ('#b23a2c', '#d9a53a', 1), ('#5f7a4a', '#f0dfc0', 1), ('#8a8478', '#6a4a36', 0), ('#c8552f', '#2c5a78', 1), ('#efe4d0', '#c8552f', 0))
for k, (c, h, sk) in enumerate(WEAR): thing(f'gens{k}', 150, .6)((lambda k, c, h, sk: lambda far: (lambda m: (person(m, far, 0, 0, 0, 0, c, '#5a4a40', h, 1.04, (.0, .75, .15, .0, .4, .1, .55, .3)[k], bool(sk)), (k in (1, 5)) and m.rod((.42, 0, -.25), (.42, 1.55, -.22), .02, .02, 4, BEAM), m)[2])(M(170 + k)))(k, c, h, sk))


@thing('assis', 150, .5)
def sitting(far):      # three men on cushions round their tea
    m = M(181)
    for x, z, y, c, h in ((-1.0, 0, 1.57, '#d9c9a8', '#efe4d0'), (1.0, .1, -1.57, '#7a5a42', '#d9a53a'), (.05, 1.0, 0, '#2c4a72', '#efe4d0')):
        n = N(far, 8, 5); m.lathe(x, .1, z, [(.46, 0), (.44, .18), (.24, .34), (.22, .80), (.08, .90)], n, c); m.ball(x, 1.06, z, .125, '#b98a68', n, sy=1.15); m.lathe(x, 1.10, z, [(.135, 0), (.135, .08), (.05, .18), (.001, .19)], n, h)
    return m


# ---------------------------------------------------------------------------------------------------------------- the heights
@thing('khaima', 620, .5)
def tent(far):      # a nomads' long low tent of dark goat hair, open in front, rugs and pots inside
    m = M(190); n = N(far, 10, 4); L = 9.5; ridge = lambda u: 2.35 + .35 * math.cos(u * 6.283 * 2.2) - 1.0 * abs(u * 2) ** 3; C = ('#3c302a', '#4a3a32', '#5a463a')
    for i in range(n):
        a, b = -.5 + i / n, -.5 + (i + 1) / n; c = C[i % 3]
        for (z0, k0), (z1, k1) in (((-1.9, .72), (0, 1.)), ((0, 1.), (2.4, .28))): m.quad((a * L, ridge(a) * k0, z0), (a * L, ridge(a) * k1, z1), (b * L, ridge(b) * k1, z1), (b * L, ridge(b) * k0, z0), c, both=True)
    for u in (-.36, -.12, .12, .36): m.rod((u * L, 0, -1.9), (u * L, ridge(u) * .74, -1.9), .05, .045, 5, BEAM); (not far) and m.rod((u * L, ridge(u) * .72, -1.9), (u * L * 1.05, 0, -4.0), .012, .012, 3, '#d8cbb0')
    m.box(0, .02, .2, 6.4, .04, 2.6, '#b23a2c'); m.box(-1.6, .05, .2, 1.6, .03, 2.2, '#e8c98a'); m.box(1.8, .05, .3, 1.4, .03, 2.2, '#2c4a72'); [m.box(-3.0 + i * .9, .05, 1.2, .75, .4, .5, RUGS[i % 6][0]) for i in range(7)]; pot(m, 2.6, .05, -.8, .8, .7, POTS[0], far, 1); return m


@thing('enclos', 420, 0)
def fold(far):      # 3.6 m of a shepherds' round of dry stone, thorn laid along its top
    m = M(191); wall(m, 3.7, 1.15, far, 31, .7, STONE2, .8); R = np.random.default_rng(6); [m.quad((x - .3, 1.1, -.1), (x + .3, 1.12, .1), (x + .35, 1.45, .15), (x - .25, 1.4, -.05), tint('#7a6a48', R.uniform(.8, 1.2)), both=True) for x in np.arange(-1.7, 1.8, N(far, .3, .9))]; return m


@thing('azib', 520, .3)
def hut(far):      # a shepherd's hut, low, of the hill's own stone, its flat roof of earth and turf
    m = M(192); w, d = 6.4, 4.4; m.box(0, -2.5, d / 2, w + .1, 2.6, d + .1, STONE2); R = np.random.default_rng(9)
    for r in range(N(far, 7, 1)): h = 2.1 / N(far, 7, 1); m.box(R.uniform(-.04, .04), .1 + r * h, d / 2, w - .02 * r, h, d - .02 * r, tint(STONE, R.uniform(.86, 1.08)))
    hole(m, 'f', -.8, .1, .1, .95, 1.6, BEAM, WOOD, far); hole(m, 'f', 1.5, 1.0, .1, .45, .45, None, DARK, far); m.box(0, 2.2, d / 2, w + .6, .28, d + .6, '#8a7450'); [m.box(x, 2.05, -.22, .14, .14, .5, BEAM) for x in np.arange(-w / 2 + .3, w / 2, .8)]; m.box(2.2, 2.48, 3.0, .5, .6, .5, STONE); return m


@thing('cairn', 420, .6)
def cairn(far):
    m = M(193); R = np.random.default_rng(12); y = -.2
    for i in range(N(far, 9, 5)): r = 1.05 * (1 - i / N(far, 9, 5)) + .16; h = .36 if not far else .6; m.lathe(R.uniform(-.07, .07), y, R.uniform(-.07, .07), [(r * .9, 0), (r, h * .4), (r * .86, h)], N(far, 7, 5), tint(STONE, R.uniform(.82, 1.12))); y += h * .92
    return m


@thing('borne', 1200, .4)
def colstone(far):      # the pass's own stone: a tall tapered block with a rounded head, painted white and red as the road's old milestones are, on a plinth of three steps
    m = M(194); [m.box(0, -.8 + .35 * i if i else -1.2, 0, 7.2 - 1.5 * i, 1.55 if i == 0 else .35, 5.4 - 1.3 * i, tint(STONE, .92 + .06 * i)) for i in range(3)]; y = .25; w, d = 3.0, 1.35
    m.box(0, y, 0, w, 3.2, d, '#f2ece0'); n = N(far, 16, 8); A = [(math.cos(t) * w / 2, y + 3.2 + math.sin(t) * w / 2) for t in np.linspace(0, math.pi, n + 1)]
    for (a, b), (c, e) in zip(A, A[1:]): m.quad((a, b, -d / 2), (a, b, d / 2), (c, e, d / 2), (c, e, -d / 2), '#c8302a', both=True); m.add([(0, y + 3.2, -d / 2), (a, b, -d / 2), (c, e, -d / 2)], [(0, 0, -1)] * 3, rgb('#c8302a'), [0, 1, 2]); m.add([(0, y + 3.2, d / 2), (a, b, d / 2), (c, e, d / 2)], [(0, 0, 1)] * 3, rgb('#c8302a'), [0, 2, 1])
    for q in (-1, 1):
        z = -d / 2 - .02
        if q > 0: break
        if not far: write(m, 'TIZI N’TICHKA', 0, y + 2.35, z - .03, .40, '#1f2a30', most=2.7); write(m, '2205 m', 0, y + 1.25, z - .03, .78, '#1f2a30', most=2.6); write(m, 'HAUT ATLAS', 0, y + .60, z - .03, .30, '#1f2a30', most=2.4)
        else: face(m, -1.2, 1.2, y + 1.3, y + 1.9, z, '#4a5258')
    return m


@thing('auberge', 1400, .3)
def inn(far):      # the tea house on the pass: two storeys, a terrace on posts, a row of arched openings below, a small tower
    m = M(195); w, d = 17., 8.; E = EARTHS[0]; foot(m, w, d, -.45); pise(m, 0, .1, d / 2, w, d, 3.5, E, far, .05, 3); 
    for i in range(5): x = -6.4 + i * 3.2; m.box(x, .1, 0, 2.2, 2.75, .16, LIME); m.box(x, .1, -.03, 1.86, 2.55, .16, (DARK, BLUE, DARK, DARK, BLUE)[i]); (i in (0, 2, 3)) and shelves(m, x - .8, x + .8, .7, 2.2, -.14, far, ('m', '', 'x', 'p')[i], i)
    m.box(0, 3.6, d / 2 - .9, w + .3, .28, d + 2.1, tint(BEAM, 1.1)); [m.box(x, .1, -1.75, .22, 3.5, .22, BEAM) for x in np.linspace(-w / 2 + .3, w / 2 - .3, 6)]; pise(m, 2.2, 3.88, d / 2 + .4, w - 4.8, d - .8, 3.0, tint(E, 1.05), far, .05, 5); [hole(m, 'f', x, 4.9, .82, .8, 1.15, LIME, PANE, far) for x in (-2.6, -.4, 1.8, 4.0, 6.2)]; flat(m, 2.2, 6.88, d / 2 + .4, w - 4.8, d - .8, far)
    m.box(0, 4.75, -1.85, w, .1, .1, BLUE); (not far) and [m.box(x, 3.88, -1.85, .06, .9, .06, BLUE) for x in np.arange(-w / 2 + .1, w / 2, .42)]; pise(m, -w / 2 + 2.1, 3.88, d / 2 + .6, 3.6, 3.6, 5.4, tint(E, .96), far, .28, 8); [m.box(-w / 2 + 2.1 + a, 9.2, d / 2 + .6 + b, .6, .7, .6, tint(E, 1.04)) for a in (-1.15, 1.15) for b in (-1.15, 1.15)]; hole(m, 'f', -w / 2 + 2.1, 6.9, d / 2 - 1.06, .6, 1., LIME, PANE, far)
    sign(m, 'CAFÉ DU COL', 1.0, 3.05, -1.90, 6.6, '#3c7a58', '#f8f0dc', far, .82)
    for x, c in ((-3.8, '#c8552f'), (3.6, '#d9a53a')): m.rod((x, 3.88, -.9), (x, 6.2, -.9), .03, .03, 4, '#e8e0d0'); m.lathe(x, 5.9, -.9, [(1.25, 0), (.001, .45)], N(far, 9, 6), c); m.lathe(x, 5.89, -.9, [(.001, .44), (1.25, 0)], N(far, 9, 6), tint(c, .7))
    return m


@thing('arche', 1200, 0)
def gate(far):      # the way on to the pass: two piers of earth and stone beside the road, stepped heads, a lamp on each
    m = M(196); E = EARTHS[3]; m.box(0, -1.2, 0, 3.4, 2.2, 3.4, STONE2); pise(m, 0, 1.0, 0, 2.9, 2.9, 6.2, E, far, .35, 3); m.box(0, 7.1, 0, 2.5, .3, 2.5, tint(E, .85)); [m.box(a, 7.4, b, .55, .8, .55, tint(E, 1.08)) for a in (-.85, .85) for b in (-.85, .85)]; [hole(m, s, *((0, 4.6, -1.24) if s == 'f' else (0, 4.6, 1.24) if s == 'b' else (1.24 * (1 if s == 'r' else -1), 4.6, 0)), .5, 1.0, LIME, PANE, far) for s in 'fblr']; return m


for k in range(3):      # drapeaux: plain cloths in the race's colours on tall poles
    thing(f'fanion{k}', 520, 0)((lambda k: lambda far: (lambda m: (m.rod((0, 0, 0), (0, 7.2, 0), .06, .04, 5, '#e8e0d0'), [m.quad((0, 7.1 - .0 * i, 0), (0, 5.6, 0), (0 + .02, 5.5, 1.9), (.02, 6.9, 2.0), ('#c8302a', '#3c7a58', '#d9a53a')[k], both=True) for i in range(1)], m)[2])(M(197 + k)))(k))


def rock(k):
    """a shelf of the hill's own rock worn out of the slope: a few beds with rounded noses, each stepped back over the one below, the soft seams between them dark; it swells in the middle, runs out into the earth at both ends and
    rolls over at the back, so that it sits on flat ground as well as on a steep bank (one skin with soft normals: no loose slabs)"""
    L, n, th, tilt = ((11., 3, .95, .10), (17., 4, 1.0, .07), (8., 2, .95, .12), (23., 4, 1.15, .06))[k]
    def f(far):
        m = M(200 + k); R = np.random.default_rng(40 + k); nx = N(far, round(L / .8), 7); X = np.linspace(-L / 2, L / 2, nx + 1); C = [rgb(c) for c in ('#775647', '#836251', '#6e5040', '#8a6957')]; soil = rgb('#8c6d55')
        wave = lambda a, *l: a * sum(np.sin(X * 2 * np.pi / w + R.uniform(0, 6.28)) / (i + 1) for i, w in enumerate(l)); arch = np.clip(1 - np.abs(2 * X / L) ** 2.4, 0, 1) ** .8 * (1 + wave(.10, L / 2.3, L / 5.1)); bow = 2.4 * (1 - arch) + wave(.30, 6.1, 2.7)
        crack = [X[j] for j in R.choice(np.arange(2, nx - 1), min(3, nx - 3), replace=False)] if not far else []; notch = sum((np.exp(-((X - c) / .45) ** 2) for c in crack), np.zeros(nx + 1)); rows = []; h0 = 0.; z0 = 0.
        for b_ in range(n):
            t = th * R.uniform(.8, 1.2) * (1 + wave(.10, 5.3, 2.2)); w = wave(.16, 3.9, 1.9); c = C[(b_ + k) % 4]
            for y, z, s_ in ((0, .20, .66), (.22, -.02, .95), (.72, .02, 1.05), (1., .34, 1.10)) if not far else ((0, .15, .8), (.9, .12, 1.08)): rows.append((h0 + t * y, z0 + z + w * (y > 0) + .30 * notch, c * s_))
            h0 = h0 + t; z0 += .34 + R.uniform(.35, .8)
        top = h0
        for y, z in ((1.03, 1.1), (.92, 2.4), (.55, 4.0), (-.1, 5.4)): rows.append((top * y, z0 + z + wave(.2, 4.7), C[(n + k) % 4] * 1.04))
        P_, K_ = [], []
        for y, z, c in rows: P_.append(np.c_[X, y * arch - 1.25 + X * tilt * arch, bow + z]); q = np.clip(arch * 1.5 - .15, 0, 1)[:, None]; g = np.clip((np.broadcast_to(y, X.shape) * arch - .75) / .7, .25, 1)[:, None]; K_.append(soil + (c * (1 + wave(.05, 2.9, 1.3))[:, None] * (1 - .28 * notch[:, None]) - soil) * q * g)
        P_, K_ = np.array(P_), np.array(K_); r_, c_ = P_.shape[:2]; V = P_.reshape(-1, 3); I = np.array([t for i in range(r_ - 1) for j in range(c_ - 1) for a in (i * c_ + j,) for t in ((a, a + c_, a + 1), (a + 1, a + c_, a + c_ + 1))])
        fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); nn = np.zeros_like(V); [np.add.at(nn, I[:, i], fn) for i in range(3)]; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
        if nn[:, 1].mean() < 0: I, nn = I[:, ::-1], -nn
        m.add(V, nn, K_.reshape(-1, 3), [int(j) for j in I.ravel()])
        return m
    return f
for k in range(4): thing(f'banc_roche{k}', 700, .3)(rock(k))


def boulder(k):
    """a block of the hill's rock with broken faces, half in the ground (the hull of a few points)"""
    def f(far):
        from scipy.spatial import ConvexHull
        m = M(210 + k); R = np.random.default_rng(70 + k); n = N(far, 22, 12); v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v = v * R.uniform(.82, 1.08, n)[:, None] * ((1.25, .78, .95), (1.0, 1.0, .85), (1.45, .66, 1.0))[k] + (0, .25, 0); v[:, 1] += v[:, 0] * (.18, -.12, .1)[k]; h = ConvexHull(v); C = ('#97705e', '#a5806a', '#8a6554')[k]
        for q, e in zip(h.simplices, h.equations): p = v[q]; o = e[:3]; p = p if np.dot(np.cross(p[1] - p[0], p[2] - p[0]), o) > 0 else p[::-1]; m.add(list(p), [tuple(o)] * 3, rgb(C) * (.86 + .22 * max(0, o[1])) * R.uniform(.93, 1.07), [0, 1, 2])
        return m
    return f
for k in range(3): thing(f'bloc{k}', 260, .4)(boulder(k))


@thing('but', 260, 0)
def goal(far): m = M(220); [m.rod((q * 2.4, 0, 0), (q * 2.4, 2.1, 0), .06, .06, 5, '#f0ece2') for q in (-1, 1)]; m.rod((-2.4, 2.1, 0), (2.4, 2.1, 0), .06, .06, 5, '#f0ece2'); return m


@thing('terrain', 420, 0)
def pitch(far):      # a village's football field: beaten earth, chalk lines, 34 by 20 m
    m = M(222); m.quad((-17.5, .04, -10.5), (-17.5, .04, 10.5), (17.5, .04, 10.5), (17.5, .04, -10.5), '#c9a67c'); W_ = '#f4efe2'; q = lambda x0, z0, x1, z1: m.quad((x0, .06, z0), (x0, .06, z1), (x1, .06, z1), (x1, .06, z0), W_)
    for z in (-10, 9.8): q(-17, z, 17, z + .2)
    for x in (-17, -.1, 16.8): q(x, -10, x + .2, 10)
    for e in (-1, 1): a, b = sorted((e * 17, e * 12.5)); q(a, -5, b, -4.8); q(a, 4.8, b, 5); q(e * 12.5 - .1, -5, e * 12.5 + .1, 5)
    n = N(far, 28, 14); [m.quad(*[(math.cos(t) * r, .06, math.sin(t) * r) for t, r in ((i / n * 6.283, 2.9), (i / n * 6.283, 3.1), ((i + 1) / n * 6.283, 3.1), ((i + 1) / n * 6.283, 2.9))], W_, both=True) for i in range(n)]
    return m


def player(k):      # a boy or girl in a bright shirt, running or kicking
    def f(far):
        m = M(223 + k); n = N(far, 7, 4); C = ('#d8342c', '#2f6fb8', '#f0c230', '#d8342c', '#2f6fb8', '#f4f0e6')[k]; S_ = '#b98a68'; r = lambda a, b, r0, r1, c: m.rod(a, b, r0, r1, n, c); kick = k % 3 == 1
        r((-.09, .72, 0), (-.12, .36, .10 if kick else .24), .08, .06, '#38342f'); r((-.12, .36, .10 if kick else .24), (-.12, .02, .16 if kick else .52), .055, .045, S_); r((.09, .72, 0), (.14, .46, -.30), .08, .06, '#38342f'); r((.14, .46, -.30), (.16, .28 if kick else .06, -.66 if kick else -.40), .055, .045, S_)
        r((0, .68, .02), (0, 1.16, -.06), .15, .17, C); m.ball(0, 1.15, -.06, .175, C, n, sy=.45); m.rod((0, 1.15, -.06), (0, 1.32, -.08), .055, .05, 5, S_); m.ball(0, 1.36, -.08, .115, S_, n, sy=1.12); m.lathe(0, 1.38, -.07, [(.122, 0), (.118, .06), (.05, .12), (.001, .125)], n, '#241c18')
        for q in (-1, 1): r((q * .17, 1.12, -.05), (q * .32, .92, -.10 * q), .05, .045, C); r((q * .32, .92, -.10 * q), (q * .28, .82, -.34 * q), .04, .035, S_)
        return m
    return f
for k in range(6): thing(f'joueur{k}', 240, .6)(player(k))


@thing('ballon', 160, 0)
def ball_(far): m = M(221); m.ball(0, .17, 0, .17, '#f2ece0', N(far, 10, 6)); return m


def main():
    T = json.load(open(P('models/nippon/tokyo-street.json'))); A = {n: two(f) for n, f in EXTRA.items()}
    from pack_kit import pack
    d = {'format': T['format'], 'note': 'Tizi n’Tichka: tools/tichka/street_kit.py', 'sheet': T['sheet'], 'assets': A, 'reach': REACH, 'foot': FOOT}; os.makedirs(P('models/tichka'), exist_ok=True); f = P('models/tichka/street.json'); open(f, 'w').write(json.dumps(d, separators=(',', ':'))); pack(f); print(len(A), 'things')
    if '-v' in sys.argv: print({n: [len(f(q).I) // 3 for q in (0, 1)] for n, f in EXTRA.items()})


if __name__ == '__main__': main()
