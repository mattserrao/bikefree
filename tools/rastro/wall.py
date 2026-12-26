"""Km 16.3 to 22.3: the road folded up the green wall. Pale concrete, a coped wall under every leg, wet jungle rock over it, and a lamp every 36 m, so that from below and from above it reads as one stack of light."""
import json, math, os
import numpy as np
from . import plan as P, way as W
from .base import adder, people, sg
FOOT, TOP = 16330, 22260
LAMP = 36.


def inner(T, side): return [[m - 11, m + 11] for m in T if (W.turn(m) > 0) == (side == 'right')]


def lamps():
    """(metre, side) of every lamp: on the outer edge, over the wall, none within the inside of a bend's tip"""
    out, m = [], FOOT + 20
    while m < W.END - 22:
        sd = 'left' if W.uphill(m, 13) == 'right' else 'right'
        if m > TOP - 40: sd = 'right' if m < W.END - 125 else 'left'
        t = W.turn(m, 9)
        if abs(t) > 42 and (t > 0) == (sd == 'right'): sd = 'left' if sd == 'right' else 'right'      # (round a tip on its outside)
        x, y = W.pos(m, sg(sd) * 5.1)
        if float(W.near([x], [y])[0][0]) > 4.4 and not 17212 < m < 17268 and not 21972 < m < 22010: out.append((m, sd))
        m += LAMP
    return out


def fans():
    """small groups by the road where there is level ground for them: no parapet, no rock, no other leg right behind"""
    out = []
    for want, n in ((18420, 6), (18830, 5), (19100, 5), (19730, 6), (20640, 7), (21150, 5), (21690, 5), (21905, 6)):
        best = None
        for m in range(want - 130, want + 131, 5):
            for sd in ('left', 'right'):
                h = [W.beside(m + a, sg(sd) * r) for a in (-6, 0, 6) for r in (5, 6.5, 8)]; x, y = W.pos(m, sg(sd) * 6.5)
                if min(h) > -.7 and max(h) < 1.6 and float(W.near([x], [y])[0][0]) > 6 and abs(m - 18262) > 30 and (best is None or abs(m - want) < abs(best[0] - want)): best = (m, sd, n)
        if best and all(abs(best[0] - q[0]) > 40 for q in out): out.append(best)
    return out


FANS = fans()


def behind(reach=17.):
    """where the next leg's wall stands right over the road there is no room for rock: the wall itself is seen"""
    out = []
    for m in range(FOOT, TOP, 4):
        x, y = W.pos(m); q = np.arange(FOOT, TOP, 4); q = q[np.abs(q - m) > 45]; X = np.array([W.pos(a) for a in q]); d = np.hypot(X[:, 0] - x, X[:, 1] - y); i = int(d.argmin())
        if d[i] < reach and W.ele(q[i]) > W.ele(m) + 3:
            if out and m - out[-1][1] <= 14: out[-1][1] = m + 4
            else: out.append([m - 4, m + 4])
    return out


def apply(S, api):
    it = adder(S); T = P.TIPS; wall = {'color': '#a69c84', 'cope': '#ded3b8', 'verge': '#6f6d60', 'offM': 4.3, 'parapetM': .74, 'leanM': .24, 'maxM': 18, 'pierM': 0, 'minDropM': 1.0, 'blunt': True, 'leastM': 26, 'nearM': 4.1}
    S['terraceWalls'] = [{**wall, 'side': sd, 'fromM': FOOT, 'toM': TOP, 'gaps': inner(T, sd)} for sd in ('left', 'right')]; S['mountainRoad']['guardwalls'] = []; S['mountainRoad']['chevrons'] = {'fromM': FOOT, 'chevronDeg': 70}
    cut = [FOOT + 6, *[m for m in T if FOOT + 26 < m < TOP - 26], TOP - 6]; S['groundMesh'] = {'fineCells': 48, 'fineRoad': True, 'wallFeet': True, 'easeM': [6.6, 22], 'terraces': [[p + (17 if i else 0), q - (17 if i < len(cut) - 2 else 0)] for i, (p, q) in enumerate(zip(cut, cut[1:])) if q - p > 42]}
    S['hairpinWalls'] = {'skip': [[FOOT, TOP]]}; S['switchbacks'] = False
    # the land right behind each wall, dug down to its foot (tools/sacalobra/snake.py)
    pits = []
    for m in np.arange(FOOT + 4, TOP - 4, 12.):
        c, e = m + 6, m + 12; t = W.turn(c, 9)
        for low in ('left', 'right'):
            s = sg(low)
            if abs(t) > 40 and (t > 0) == (s > 0) or any(p < m + 18 and q > m - 6 for p, q in inner(T, low)): continue
            d = -min(W.beside(c, r * s) for r in (7, 9, 11, 13))
            if d > 1.6: pits.append({'fromM': round(float(m - 6), 1), 'toM': round(float(e + 6), 1), 'side': low, 'startM': 3.6, 'outM': 11, 'pitM': round(min(d + 1.2, 9.5), 1)})
    # (one depth along a wall: a step from pit to pit stands up as a tooth of rock before the wall)
    deep = [max(q['pitM'] for q in pits if q['side'] == p['side'] and abs(q['fromM'] - p['fromM']) < 30) for p in pits]
    for p, d in zip(pits, deep): p['pitM'] = d
    S['sunkLanes'] = pits
    # the living rock on the hill's side: thick and green at the foot, black and bare in the middle, golden moss at the top; bromeliads in flower
    S['ledgeRock'] = {'spans': [*P.ROCK, [FOOT + 30, TOP - 60]], 'footM': 4.9, 'edgeM': 60, 'maxM': 9, 'minM': 1.5, 'deepM': 0, 'level': [[11000, TOP]], 'color': '#34382f', 'color2': '#565a4c', 'green': ['#1f3312', '#465f26'], 'plants': 1, 'seed': 12, 'tall': [[17380, 17560, 16], [18420, 18700, 15], [20560, 20720, 16]], 'gaps': [[m - 9, m + 9] for m in T] + [[m - 9, m + 9] for m, _, _ in FANS] + behind(),
                      'chapters': [[13000, {'tint': '#a9b4a0', 'grow': -.04, 'plants': 1.4, 'vines': .36}], [FOOT, {'tint': '#b7c0a8', 'grow': -.06, 'plants': .5, 'vines': .34}], [18300, {'tint': '#a2a8a2', 'grow': -.16, 'plants': .35, 'vines': .26, 'red': .25}], [20400, {'tint': '#b9b39c', 'grow': -.12, 'plants': .3, 'vines': .15, 'red': .5}]]}
    S['ledgeFalls'] = [{'name': 'Fio de água', 'atM': m, 'side': W.uphill(m), 'wideM': w, 'fromLat': 5.2, 'highM': 8, 'toLat': 5.0, 'edgeM': 5.2, 'downM': 0, 'thick': .5, 'spray': .5} for m, w in ()]
    # ---- the lamps: posts, the light at their heads that comes on leg by leg, the pools under them
    L = lamps(); [it('poste', m, sd, 4.02 if m < TOP else 5.15, foot=False, **({'y': round(W.ele(m), 2)} if m < TOP else {})) for m, sd in L]; pts = [[*W.at(m, sg(sd) * (1.92 if m < TOP else 3.05)), 8.6] for m, sd in L]; first = [p for p, (m, _) in zip(pts, L) if m >= 17780]; near = [p for p, (m, _) in zip(pts, L) if m < 17780]
    S['lampRise'] = {'lamps': {'fromM': 17715, 'fullM': 17822, 'points': first, 'colors': ['#ffc878', '#ffbd68', '#ffd692'], 'sizeM': .62, 'k': 1.25}}
    S['coastLights'] = {'fromM': 16200, 'fullM': 16420, 'points': near, 'colors': ['#ffc878', '#ffd692'], 'sizeM': .5, 'k': 1.1}
    # (the pools of light on the road itself: road.poured in js/engine/routes.js, a lamp every 36 m from km 16.35)
    # ---- green over every wall's foot, where land and concrete meet, and over the walls' ends
    r = np.random.default_rng(5); Q = np.arange(FOOT - 60, TOP + 60, 6.); QX = np.array([W.pos(a) for a in Q])
    def clear(m, l):      # (well off every other leg)
        x, y = W.pos(m, l); k = np.abs(Q - m) > 40; return float(np.hypot(QX[k, 0] - x, QX[k, 1] - y).min()) > 9.5
    for p in pits:
        for m in np.arange(p['fromM'] + 6, p['toM'] - 6, 2.6):
            l = sg(p['side']) * (6.4 + r.uniform(-.2, .9))
            if clear(m, l): it('moita', m, p['side'], abs(l), foot=False, rot=int(r.integers(360)), scale=round(float(r.uniform(.8, 1.45)), 2))
    for t in T:
        sd = 'right' if W.turn(t) > 0 else 'left'
        for a in (-15, -13, -11, 11, 13, 15): clear(t + a, sg(sd) * 5.6) and abs(W.beside(t + a, sg(sd) * 5.6)) < .8 and it('moita', t + a, sd, 5.3 + float(r.uniform(0, .7)), foot=False, rot=int(r.integers(360)), scale=round(float(r.uniform(.42, .68)), 2))
    # ---- small finds and people at some bends
    up = W.uphill(18262, 12); it('caminhao', 18262, up, 6.6, face='along', rot=0); S['groundSteam'] = {'vents': [{'atM': 18265.6, 'side': up, 'lat': 6.6, 'highM': 5, 'wideM': 2.4, 'thick': .7, 'puffs': 16, 'upM': 1.9}], 'color': '#dfe3ea'}
    people(S, *[(m, sd, [4.9, 6.0], 9, n, 'cheer', 'road') for m, sd, n in FANS])
    D = json.load(open(os.path.join(W.HERE, 'accept.json'))) if os.path.exists(os.path.join(W.HERE, 'accept.json')) else []
    S['qcAccept'] = S.get('qcAccept', []) + [{'check': c, 'fromM': a, 'toM': b, 'why': 'the outer edge of a leg stands on a coped wall (scene "terraceWalls"): the land drops right behind it (looked at from above, from below and from the saddle)'} for c, a, b in D]
