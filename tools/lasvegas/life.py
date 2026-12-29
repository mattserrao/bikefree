"""Who is out tonight, and what moves: crowds, the monorail, the lake's wave, the lights in the sky, the shower, the fireworks. [lasvegas, 28 Dec 2026]"""
import math
import numpy as np
from italy_scenes import race
from . import plan, rd
from .city import LAKE, PLAZA
from .rd import END, height, off
LL = lambda p: [round(float(v), 7) for v in plan.ll(*p)]


def figures():
    """bicycle, saguaro, hummingbird, star, lantern: lines in a square, y up"""
    ring = lambda x, y, r, n=20: [v for a in np.linspace(0, 2 * math.pi, n + 1) for v in (round(x + r * math.cos(a), 3), round(y + r * math.sin(a), 3))]
    bike = [ring(.2, .32, .19), ring(.8, .32, .19), [.2, .32, .36, .62, .68, .62, .8, .32], [.36, .62, .46, .32, .68, .62], [.2, .32, .46, .32], [.36, .62, .33, .72], [.27, .72, .40, .72], [.68, .62, .66, .76, .76, .78, .80, .72]]
    cactus = [[.42, .02, .42, .8, .46, .9, .54, .9, .58, .8, .58, .02], [.42, .36, .26, .36, .22, .42, .22, .62, .28, .66, .33, .62, .33, .47, .42, .47], [.58, .28, .74, .28, .79, .35, .79, .7, .73, .74, .68, .7, .68, .4, .58, .4], [.1, .02, .9, .02], ring(.86, .86, .08, 12)]
    bird = [[.02, .60, .28, .62, .36, .70, .46, .69, .54, .60, .66, .46, .84, .22, .98, .12, .82, .34, .70, .56, .58, .66], [.28, .62, .36, .54, .48, .42, .64, .40, .84, .22], [.46, .66, .42, .86, .60, .99, .66, .80, .58, .66], [.50, .64, .70, .88, .92, .90, .78, .70, .60, .62]]
    star = [[v for i in range(17) for a in (math.pi / 2 + i * math.pi / 8,) for r in ((.5, .16, .30, .16)[i % 4],) for v in (round(.5 + r * math.cos(a), 3), round(.5 + r * math.sin(a), 3))]]
    lantern = [[.5, .04, .5, .12], ring(.5, .5, .06, 8), [.38, .14, .62, .14], [.40, .88, .60, .88], [.5, .88, .5, .99]] + [[v for t in np.linspace(0, 1, 13) for v in (round(.5 + k * (.10 + .30 * math.sin(math.pi * (.04 + .92 * t))), 3), round(.14 + .74 * t, 3))] for k in (-1, -.5, 0, .5, 1)]
    return dict(bike=bike, cactus=cactus, bird=bird, star=star, lantern=lantern)


def apply(S, api):
    E = api['END']; T = S['street']
    C = [(4, 118, .8, 3, 1, 'Start'), (300, 344, .6, 2, 1, 'First bends'), (1168, 1200, .7, 2, 1, 'Chapel'), (1440, 1548, .5, 2, 1, 'The lantern'), (1796, 1876, .7, 2, 1, 'The lantern'), (1950, 2064, .7, 2, 1, 'The lantern'), (2690, 2806, .4, 1, 1, 'Sands Avenue'), (3060, 3330, .8, 3, 1, 'The Strip'), (3340, 3640, .72, 3, 1, 'The Strip'), (3680, 3990, .7, 3, 1, 'The Strip'), (4030, 4180, .75, 3, 1, 'The lake'), (4200, 4480, .72, 3, 1, 'The lake'), (4500, 4720, .7, 3, 1, 'The Strip'), (4740, 5020, .72, 2, 1, 'The corner'), (5040, 5150, .8, 3, 1, 'The corner'), (5206, 5262, .6, 2, 1, 'Harmon Avenue'), (5390, 5440, .5, 1, 1, 'Harmon Avenue'), (5590, 5630, .5, 1, 1, 'Harmon Avenue'), (5780, 5830, .5, 1, 1, 'Harmon Avenue'), (6096, 6194, .72, 3, 1, 'Finish')]
    S['raceDay'] = {**race(20, E, C, flags=[['h', '#e8743c', '#f6ecdc'], ['h', '#46b8b0', '#f6ecdc'], ['h', '#c83c78', '#f0c04c']], words=['VEGAS', 'GO GO GO'], seed=1955, heli=True), 'barriers': [], 'kmToGo': [], 'flammeRouge': False, 'poleGaps': [[0, 120], [3040, 5030]], 'banners': False, 'startM': None, 'paint': [], 'spray': False, 'fanShirts': ['#f2ece0', '#e8743c', '#46b8b0', '#c83c78', '#f0c04c', '#4a6cb0'], 'ownLook': True, 'ownArch': 'all', 'labels': {'finish': 'START · FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, 'cheers': ['GO GO GO!', 'ALL THE WAY!', 'LOOKING GOOD!', 'KEEP IT UP!']}
    for c in S['raceDay']['crowd']: c.update(barrier=False, lat=[6.9, 6.9])
    S['company'] = 4
    # ---- the monorail: along Backstage, and over the road at Sands Avenue
    M = T['movers']; ln = lambda P, y, cars, v, **o: M.append({'kind': 'line', 'cars': cars, 'gapM': 14.2, 'path': [LL(p) for p in P], 'y': round(y, 2), 'speed': v, 'restM': 60, **o})
    ln([off(m, -15.4) for m in np.arange(560, 1412, 40)], 634.1 + 10.7, ['bk_train'] * 4, 11); ln([off(m, -15.4) for m in np.arange(1410, 558, -40)], 634.1 + 10.7, ['bk_train'] * 4, 11, offsetM=460) if False else None
    ln([off(2640, 84), off(2640, 0), off(2640, -84)], height(2640) + 10.5, ['bk_train'] * 4, 9)
    # ---- the lake
    a, b, d0, d1 = LAKE; mid = (d0 + d1) / 2
    S['jetWave'] = {'path': [[*LL(off(m, mid)), round(float(m), 1), round(height(m) + .30, 2)] for m in np.linspace(a, b, 34)], 'yM': round(height((a + b) / 2) + .32, 2), 'wideM': d1 - d0, 'everyM': 5, 'lengthM': round(E, 1), 'laps': [.55, .78, 1], 'rows': [{'off': 0, 'high': 25, 'colors': ['#46e8e0', '#c070ff']}, {'off': -9, 'high': 13, 'colors': ['#ffd070', '#ff70b0']}, {'off': 9, 'high': 16, 'colors': ['#ff80c0', '#6090ff']}, {'off': -17, 'arch': -26.3, 'high': 11.5, 'betweenM': [4240, 4500], 'rideM': [round(E + 4120), round(E + 4600)], 'colors': ['#b8f4ff', '#8cd8ff']}]}      # (the last row: on the second lap the water leaps over the road)
    # ---- the end of the second lap brings a shower, the third the lights in the sky and the fireworks
    S['passingShower'] = {'fromM': round(E + 4350), 'toM': round(2 * E + 900), 'easeM': 260, 'strength': 1}
    F = figures(); L3 = 2 * E; at = lambda m, dist, turn, y: (lambda u: [*LL(rd.at(m) + dist * np.array((u[0] * math.cos(turn) + u[1] * math.sin(turn), -u[0] * math.sin(turn) + u[1] * math.cos(turn)))), y])(rd.way(m)); deg = lambda m, turn=0: round((math.degrees(math.atan2(*rd.way(m))) + math.degrees(turn)) % 360, 1)
    J = [('lantern', 5180, 5560, 620, 0, 760, 100, '#ffc060', '#ff7a48'), ('cactus', 5480, 5800, 560, 0, 755, 100, '#7cf08c', '#ffd070'), ('bird', 5690, 5930, 520, 0, 750, 104, '#46f0e0', '#ff70c0'), ('bike', 5900, 6100, 560, -.12, 752, 118, '#ffc850', '#ff5a8c')]
    S['skyFigures'] = {'count': 520, 'size': 1.5, 'moveM': 90, 'toM': round(3 * E + 900), 'figures': [{'fromM': round(L3 + f), 'at': at(m, dist, t, y), 'faceDeg': deg(m, t), 'highM': h, 'lines': F[k], 'color': c, 'color2': c2} for k, f, m, dist, t, y, h, c, c2 in J]}
    br = lambda deg, r: off(60, 0) + r * np.array((math.sin(math.radians(deg)), math.cos(math.radians(deg)))); P = [br(*q) for q in ((306, 430), (315, 520), (321, 640), (343, 640), (350, 520), (357, 430), (312, 700), (338, 700))]
    S['fireworks'] = {'atM': 20, 'side': 'left', 'lat': 0, 'reachM': 60, 'seconds': 40, 'from': [[*LL(p), 634] for p in P], 'high': [80, 170], 'sizeK': 2.6, 'salvo': 2, 'sparkK': 1.4, 'duringRide': [round(L3 + 5975), round(3 * E)], 'more': [{'from': [[*LL(off(m, d)), h] for m, d, h in ((3180, 90, 760), (3300, -90, 750), (3420, 110, 765), (3540, -85, 750), (3680, 95, 770), (3800, 90, 750), (3880, -90, 755), (4000, 90, 760))], 'duringRide': [round(L3 + 3046), round(L3 + 3700)]}]}
    S['streetPeople'] = {'seed': 1955, 'smooth': True, 'kerbM': 1.4, 'look': {'shirts': ['#f2ece0', '#e8743c', '#46b8b0', '#c83c78', '#f0c04c', '#4a6cb0'], 'pants': ['#2c3446', '#8b7a5c', '#e4dccb', '#4a5060'], 'sleeves': .2, 'skirts': .35, 'jackets': 0, 'caps': .25, 'packs': .05}, 'zones': [], 'here': PLAZA}
