"""Chicago's lights, a colour to each chapter: tubes along the railway and round its posts' frames, bulbs over the streets north of the river, along the river's rail and round the fountain, big signs on roofs and corners. -> models/chicago/lights.json (js/world/toolbox/city/show-lights.js), scene signWave. [chicago polish, 29 Dec 2026]"""
import gzip, json, math, os, random
import numpy as np
from shapely.geometry import Point
from . import land, plan, rd, road, ways
from .rd import *
from .rd import way
STROKES, COL = [], []
def colour(c): c in COL or COL.append(c); return COL.index(c)
def stroke(kind, col, P, on, w=.09, gap=.6, prog=0, ph=0., phm=0., pw=1.):
    """P: places on the map with their height over the lake"""
    STROKES.append((kind, colour(col), prog, ph, phm, on, w, gap, pw, [(*(q := rd.xz(x, y))[:1], h, q[1]) for x, y, h in P]))
TINT = {'loop': '#3df0b0', 'vanburen': '#ff4a4a', 'wabash': '#ffc24a', 'lakest': '#3df0b0', 'river': '#ff9a4a', 'north': '#b07aff', 'michigan': '#6fa4ff', 'fountain': '#ff7ab8'}


def railway():
    """under the tracks: a tube along either edge, a frame of light round every other pair of posts"""
    C = ways.TRACK; dec = lambda s: road.chapter(rd.find(*C.at(s), LTRACKS - 60, RAMP))[2]
    s0, s1 = ways.T_IN, ways.T_OUT; F = np.arange(s0, s1, 30)
    for a in F:
        b = min(s1, a + 30); m = rd.find(*C.at((a + b) / 2), LTRACKS - 60, RAMP); k = dec((a + b) / 2)
        if k not in TINT: k = 'loop'
        for d in (-3.15, 3.15): stroke(0, TINT[k], [(*C.off(s, d), C.h(s) - .05) for s in np.linspace(a, b, 5)], m, .045, prog=1 if k == 'vanburen' else 0, phm=.02, pw=.9)
    n = 0
    for i, s in enumerate(np.arange(s0 - 330 + 4 if False else max(6, ways.T_IN - 330) + 4, min(C.len - 6, ways.T_OUT + 640) - 4, 12.4)):      # (the bents stand where ways.railway has them)
        if not s0 < s < s1 or ways.T_BR0 - 1 < s < ways.T_BR1 + 1: continue
        k = dec(s); k = k if k in TINT else 'loop'; m = rd.find(*C.at(s), LTRACKS - 60, RAMP); u = C.way(s) * (-1 if (C.way(s) @ way(m)) > 0 else 1); g = height(m) + ways.QTOP; D = []
        for sd in (-1, 1):
            for e in np.arange(5.1, 11, .3):
                if ways.free(C.off(s, sd * e)): D.append(sd * e); break
        if len(D) < 2: continue
        q = lambda d, h: (*(C.off(s, d) + u * .36), h); top = C.h(s) - .42; x0, x1 = D[0] + .3, D[1] - .3
        if k == 'wabash': stroke(1, '#ffe0a0', [q(x0, g + 1.2), q(x0, top), q(x1, top), q(x1, g + 1.2)], m, .11, .62, prog=1, ph=i * .13, phm=.05, pw=1.1)
        elif i % 2 == 0 or k == 'vanburen': stroke(0, TINT[k], [q(x0, g + 1.1), q(x0, top), q(x1, top), q(x1, g + 1.1)], m, .05, pw=1.0)
        n += 1
    print('  frames of light', n)


def strings():
    """over the streets north of the river: bulbs from house to house, zigzag, two colours by turns; over Michigan Avenue a gate of light now and then"""
    f = lambda m, sd: sd * (ways.half(m) + ways.walk(m, sd) - .2)
    def swag(m0, d0, m1, d1, y, col, sag=1.1, gap=.75, prog=4, on=None, w=.12):
        P = []
        for t in np.linspace(0, 1, 9): m = m0 + (m1 - m0) * t; P.append((*off(m, d0 + (d1 - d0) * t), height(m) + y - sag * 4 * t * (1 - t)))
        stroke(1, col, P, on or m0, w, gap, prog=prog, ph=m0 * .37, phm=.11, pw=1.1)
    i = 0
    for a, b, cs in ((KINZIE + 24, STATE2 - 20, ('#ffd9a0', '#b07aff')), (STATE2 + 16, OHIO - 18, ('#ffd9a0', '#ff7ab8')), (OHIO + 16, MICH - 24, ('#ffd9a0', '#7ab0ff'))):
        for m in np.arange(a, b, 15.0): swag(m, f(m, -1), m + 7.5, f(m, 1), 7.6, cs[0]); swag(m + 7.5, f(m, 1), m + 15, f(m, -1), 7.6, cs[1]); i += 1
    for m in np.arange(14830, 16080, 62.0):      # Michigan Avenue: a wide bow of blue and gold over the road
        if 15560 > m > 15440 and False: continue
        w = ways.half(m) + ways.walk(m, 1) - 1.0
        for k, (r, c) in enumerate(((0, '#ffd27a'), (.55, '#6fa4ff'), (1.1, '#ffd27a'))): stroke(1 if k != 1 else 0, c, [(*off(m, (w - r * .4) * math.cos(t)), height(m) + 3.4 + (5.4 - r) * math.sin(t)) for t in np.linspace(0, math.pi, 17)], m, .12 if k != 1 else .07, .5, prog=1 if k != 1 else 0, phm=.05)
        for sd in (-1, 1): stroke(0, '#6fa4ff', [(*off(m, sd * (w - .2)), height(m) + .2), (*off(m, sd * (w - .2)), height(m) + 3.4)], m, .08)
    # the river: its rail, the coping across the water, both mirrored in it
    a, b = STATE1 + 34, WACKER2 - 20
    for m in np.arange(a, b, 24): stroke(1, '#ffc98a', [(*off(q, ways.bank(q) - .15 if ways.bank(q) < 14 else 9.6), height(q) + 1.28) for q in np.linspace(m, min(b, m + 24), 4)], m - 200, .10, .9, prog=2, phm=.02)
    N = [(-470, 336.5), (-700, 335.5), (-970, 334.5)]
    for (x0, y0), (x1, y1) in zip(N, N[1:]):
        for t in np.arange(0, 1, .1): P = lambda e: (x0 + (x1 - x0) * e, y0 + (y1 - y0) * e); stroke(0, '#ff9a4a', [(*P(t), 7.0), (*P(t + .1), 7.0)], 11900, .16, pw=.8)
    print('  strings', i)


def fountain():
    fx, fy = plan.FOUNTAIN
    for r, y, c, on, kd in ((44.6, 6.3, '#ff7ab8', 15900, 0), (31, 8.0, '#ffd27a', 15950, 1), (62, 5.9, '#ffb0d0', 16000, 1)):
        for k in range(12): stroke(kd, c, [(fx + r * math.cos(a), fy + r * math.sin(a), y) for a in np.linspace(k * math.tau / 12, (k + 1) * math.tau / 12, 7)], on, .12, .9, prog=1, ph=k * .3, phm=.03)
    for m in np.arange(16190, END - 14, 36.0):      # bows of rose and gold over the last drive
        w = ways.half(m) + ways.walk(m, 1) - .7
        for r, c, kd in ((0, '#ff7ab8', 0), (.5, '#ffe0a8', 1)): stroke(kd, c, [(*off(m, (w - r * .4) * math.cos(t)), height(m) + 2.2 + (5.6 - r) * math.sin(t)) for t in np.linspace(0, math.pi, 17)], m, .07 if not kd else .12, .5, prog=0 if not kd else 1, phm=.05)
        for sd in (-1, 1): stroke(0, '#ff7ab8', [(*off(m, sd * w), height(m) + .15), (*off(m, sd * w), height(m) + 2.2)], m, .08)


SIGNS = []
def signs():
    """(metre, side, word, look, what is under it, height of its foot, w, h, colours)"""
    R = random.Random(3); f = lambda m, sd: ways.half(m) + ways.walk(m, sd)
    A = lambda m, sd, t, look, y, w, h, c, c2, e=-1.15, **o: SIGNS.append({'atM': float(m), 'side': 'left' if sd < 0 else 'right', 'lat_': round(f(m, sd) + e, 2), 'y': y, 'w': w, 'h': h, 'text': t, 'look': look, 'color': c, 'color2': c2, 'face': 'back', 'both': True, **o})
    B = [('HOTEL', '#ff5a4a'), ('BALLROOM', '#ffc24a'), ('RADIO', '#5ad0ff'), ('PALACE', '#ff7ab8'), ('DANCING', '#b07aff'), ('LIBERTY', '#ffd27a'), ('ORPHEA', '#3df0b0'), ('BILLIARDS', '#8ae05a'), ('GRILL', '#ff8a4a'), ('MUSIC', '#ff5a9a'), ('REGAL', '#ffc24a'), ('OYSTERS', '#7ae0f0')]
    M = [(6420, 1), (6760, -1), (7170, 1), (7380, -1), (7620, 1), (7850, -1), (12990, 1), (13110, -1), (13215, 1), (13330, -1), (13440, 1), (13560, -1), (13690, 1), (13800, -1), (13900, 1), (14040, -1), (14150, 1), (14240, -1), (14880, 1), (15000, -1), (15180, 1), (15330, 1), (15620, 1), (15790, 1), (15950, 1), (16060, 1)]
    for i, (m, sd) in enumerate(M):
        t, c = B[i % len(B)]; h = 1.35 * len(t) + 1.0; A(m, sd, t, 'blade', 8.6, 1.9, h, c, '#fff0c8')
    # over the roofs, where a street runs straight at them
    for m, sd, t, c, y, w in ((6960, 1, 'MERIDIAN TEA', '#ff8a4a', 21.5, 17), (7560, -1, 'NORTH STAR LINE', '#7ae0f0', 27, 21), (12240, -1, 'GRAND PACIFICA', '#ffb04a', 52, 25), (13290, 1, 'LAKE SHORE MILLS', '#b07aff', 30, 21), (13850, -1, 'CORONA HOTEL', '#ff7ab8', 29, 18), (15080, 1, 'THE METROPOLE', '#6fa4ff', 49, 22), (15860, 1, 'BLACKHAWK HALL', '#ffd27a', 49, 22)): A(m, sd, t, 'letters', y, w, 3.8, c, '#fff0c8', e=2 + w / 2)
    return SIGNS


def apply(S, api):
    railway(); strings(); fountain(); signs()
    P = np.array([p for s in STROKES for p in s[9]]); o = [round(float(v)) for v in (P.min(0) + P.max(0)) / 2]; K = 12
    out = [[k, c, g, round(a % 1, 3), round(b, 4), round(on), round(w, 3), round(gap, 3), pw, [int(round((v - o[i]) * K)) for q in pts for i, v in enumerate(q)]] for k, c, g, a, b, on, w, gap, pw, pts in STROKES]
    fn = os.path.join(plan.ROOT, 'models/chicago/lights.json'); json.dump({'format': 'bikefree-show-lights-1', 'note': "Chicago's lights: tools/chicago/neon.py", 'o': o, 's': K, 'colors': COL, 'strokes': out}, open(fn, 'w'), separators=(',', ':'))
    print('  strokes', len(out), 'zipped KB', len(gzip.compress(open(fn, 'rb').read(), mtime=0)) // 1024)
    S['showLights'] = {'file': 'models/chicago/lights.json', 'leadM': 240, 'moveM': [round(api['m'](WABASH) - 60), round(api['m'](WABASH))], 'off': .06, 'power': .85}
    S['signWave'] = {'leadM': 170, 'fromM': 0, 'off': .14, 'items': SIGNS}
