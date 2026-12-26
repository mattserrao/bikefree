"""The burning mountain: its fountains, smoke, the river beside the last kilometres, the arm under the road, where the lava runs into the sea."""
import math, random
import numpy as np
from timanfaya import land, plan, way as W
from timanfaya.plan import ll


def line(P, every=2): Q = list(P[::every]) + [P[-1]]; return [[round(float(v), 6) for v in ll(x, y)] + [round(float(h), 1), round(float(z), 2)] for x, y, h, z in Q]


def apply(S, api):
    R = land.road_line(); at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]; vx, vy = plan.VENT; y0 = round(float(land.river(R)[0][3]), 1)
    # where the ground opens before the great river: narrow cracks right of the road, small fountains at their hornitos
    bumps = lambda m, k: .5 * math.sin(m / 17 + k) + .5 * math.sin(m / 41 + k * 2.3)
    jag = random.Random(77)
    crack = lambda a, b, side, lat, half, k: {'line': [[*W.at(m, (1 if side == 'right' else -1) * (lat + 2.4 * bumps(m, k) + jag.uniform(-1, 1) * .8 * half)), round(max(.12, half * min(1, (m - a) / 30 + .1, (b - m) / 30 + .1) * (.15 if bumps(m * 1.7, k + 9) < -.45 else jag.uniform(.25, 1.35))), 2)] for m in range(a, b + 1, 4)], 'hot': .6, 'speed': .35, 'lamp': True, 'rag': .5, 'bank': .42}
    CR = [crack(15060, 15250, 'right', 13, 2.4, 1), crack(15420, 15640, 'left', 12, 1.9, 2), crack(15800, 16060, 'right', 12, 2.3, 3), crack(16180, 16480, 'left', 12.5, 2.6, 4), crack(16420, 16700, 'right', 13, 2.4, 5), crack(14560, 14800, 'right', 13, 2.3, 7), crack(16770, 17010, 'left', 12.5, 2.6, 8), crack(14850, 15045, 'left', 13, 2.2, 9), crack(18960, 19240, 'right', 14, 2.2, 6)]
    # two old craters wake as well: a thin red stream down the side that the road looks at
    CO = {c[0]: c for c in plan.cones()}
    def flow(name, m, half, k, off=0, long=1.12, start=.92):
        _, cx, cy, H, foot, rc, *_r = CO[name]; la, lo = W.at(m); tx, ty = plan.xy(la, lo); a0 = math.atan2(tx - cx, ty - cy); n = 26; out = []; big = name == 'Caldera del Fuego'
        for i in range(n + 1): t = i / n; rr = rc * start + (foot * long - rc * start) * t; a = a0 + off * t ** .6 + .10 * math.sin(t * 4 + k) + .035 * math.sin(t * 15 + k * 3); out.append([*at(cx + math.sin(a) * rr, cy + math.cos(a) * rr), round(half * (.55 + .8 * t ** 2 + .25 * math.sin(i * 2.1 + k)), 2)])
        return {'line': out, 'hot': .7, 'speed': 1.4, 'liftM': 7 if big else 1.8, 'rag': .5, 'bank': 1.6}
    CR += [flow('Montaña Quemada', 15900, 3.0, 1), flow('Montaña de Halcones', 16900, 3.0, 2), flow('Montaña de Halcones', 17250, 2.0, 5), flow('Timanfaya', 18150, 3.2, 3), flow('Pedro Perico', 19050, 2.6, 4), flow('Caldera del Fuego', 19300, 9, 7, .55, .92, 1.0), flow('Caldera del Fuego', 19300, 8, 9, -.62, .80, 1.0), flow('Caldera del Fuego', 19300, 6, 12, -.30, .62, 1.0)]
    S['hornitos'] = [{'atM': m, 'side': s, 'lat': l, 'highM': h, 'wideM': w, 'n': n, 'glow': g, 'red': rd} for m, s, l, h, w, n, g, rd in (
        (7330, 'right', 13, 6.5, 6, 2, 0, .8), (7490, 'left', 12, 4.5, 5, 3, 0, .9), (7760, 'right', 15, 8, 7, 2, 0, 1), (7985, 'left', 13, 5.5, 5.5, 2, 0, .9), (8655, 'left', 13, 6.5, 6, 2, 0, 1), (9290, 'left', 14, 8.5, 7, 2, 0, 1), (9520, 'right', 13, 6, 6, 3, 0, .8), (9745, 'left', 13, 7, 6, 1, 0, 1), (9930, 'right', 14, 9, 7.5, 2, 0, .7), (10130, 'left', 13, 6, 6, 3, 0, .6),
        (14815, 'right', 15, 6.5, 6, 2, 1, .4), (15070, 'right', 16, 4.5, 4.5, 1, .8, .4), (15262, 'right', 14, 7, 6.5, 2, 1, .4), (15410, 'left', 15, 5.5, 5.5, 3, .9, .4), (15655, 'left', 14, 8, 7, 1, 1, .4), (15790, 'right', 15, 5, 5, 2, .9, .4), (16075, 'right', 14, 8.5, 7.5, 2, 1, .4), (16170, 'left', 15, 6, 6, 2, .9, .4), (16500, 'left', 15, 9, 8, 2, 1, .4), (16716, 'right', 15, 7.5, 7, 3, 1, .4), (18950, 'right', 17, 6, 6, 2, 1, .4), (19255, 'right', 17, 8.5, 7.5, 2, 1, .4))]
    lit = [q for q in S['hornitos'] if q['glow'] == 1]; small = [{'at': list(W.at(q['atM'], (1 if q['side'] == 'right' else -1) * q['lat'])), 'y': round(W.ele(q['atM']) + q['highM'] - .8, 1), 'highM': round(7 + 1.1 * q['highM']), 'wideM': 2.4, 'clots': 130, 'lean': [1.2, .8], 'fromM': q['atM'] - 900, 'fullM': q['atM'] - 250, 'part': round(k * .37 % 1, 2), 'seenM': 1100} for k, q in enumerate(lit)]
    S['lavaFire'] = {'rivers': [{'line': line(land.river(R)), 'hot': .5, 'rag': .30}, {'line': line(land.arm(R), 1), 'hot': .7, 'rag': .15, 'lamp': True}, *CR],
        'fountains': [{'at': at(vx, vy), 'y': y0 - 4, 'highM': 800, 'wideM': 170, 'clots': 2600, 'lean': [90, 70], 'fromM': 13600, 'fullM': 17400}, {'at': at(vx + 95, vy - 70), 'y': y0 + 2, 'highM': 560, 'wideM': 120, 'clots': 1000, 'lean': [30, 24], 'fromM': 15600, 'fullM': 18200, 'part': .37}, {'at': at(vx - 120, vy + 46), 'y': y0 - 6, 'highM': 430, 'wideM': 90, 'clots': 520, 'lean': [18, 12], 'fromM': 16800, 'fullM': 18800, 'part': .71}, *small],
        'smoke': {'at': at(vx + 20, vy + 20), 'y': y0 + 60, 'highM': 1150, 'wideM': 250, 'puffs': 150, 'wind': [520, 380]},
        'steam': [{'at': at(-5250, 5705), 'y': 0, 'highM': 340, 'wideM': 120, 'puffs': 110}],
        'nightM': [14300, 16200], 'sparks': [17000, 20200, 420]}

    # the lava tube, its lake, its gutters of lava
    from timanfaya import stretches as M
    S['lavaTube'] = {'fromM': M.TUBE, 'toM': M.TUBE_END, 'halfM': 7.0, 'highM': 7.6, 'seed': 3, 'lake': {'fromM': 10706, 'toM': 10900, 'side': 'left', 'wideM': 36, 'highM': 18, 'level': round(W.ele(10800) - 1.0, 2), 'shoreM': 8.6},
        'gutters': [{'fromM': 10440, 'toM': 10640, 'side': 'right', 'lat': 5.95, 'halfM': .85}, {'fromM': 10950, 'toM': 11060, 'side': 'left', 'lat': 5.95, 'halfM': .8}], 'lampM': 32, 'glow': [[10430, 10680, 1], [10920, 11080, 1], [10680, 10920, .25]]}
