"""The burning mountain: its fountains, smoke, the river beside the last kilometres, the arm under the road, where the lava runs into the sea."""
import numpy as np
from timanfaya import land, plan, way as W
from timanfaya.plan import ll


def line(P, every=2): Q = list(P[::every]) + [P[-1]]; return [[round(float(v), 6) for v in ll(x, y)] + [round(float(h), 1), round(float(z), 2)] for x, y, h, z in Q]


def apply(S, api):
    R = land.road_line(); at = lambda x, y: [round(float(v), 6) for v in ll(x, y)]; vx, vy = plan.VENT; y0 = float(land.river(R)[0][3])
    S['lavaFire'] = {'rivers': [{'line': line(land.river(R)), 'hot': .5}, {'line': line(land.arm(R), 1), 'hot': .7}],
        'fountains': [{'at': at(vx, vy), 'y': y0 - 4, 'highM': 800, 'wideM': 170, 'clots': 2600, 'lean': [90, 70], 'fromM': 13600, 'fullM': 17400}, {'at': at(vx + 95, vy - 70), 'y': y0 + 2, 'highM': 560, 'wideM': 120, 'clots': 1000, 'lean': [30, 24], 'fromM': 15600, 'fullM': 18200, 'part': .37}, {'at': at(vx - 120, vy + 46), 'y': y0 - 6, 'highM': 430, 'wideM': 90, 'clots': 520, 'lean': [18, 12], 'fromM': 16800, 'fullM': 18800, 'part': .71}],
        'smoke': {'at': at(vx + 20, vy + 20), 'y': y0 + 60, 'highM': 1150, 'wideM': 250, 'puffs': 150, 'wind': [520, 380]},
        'steam': [{'at': at(-5250, 5705), 'y': 0, 'highM': 150, 'wideM': 46, 'puffs': 60}],
        'nightM': [14300, 16200], 'sparks': [17000, 20200, 420]}

    # the lava tube, its lake, its gutters of lava
    from timanfaya import stretches as M
    S['lavaTube'] = {'fromM': M.TUBE, 'toM': M.TUBE_END, 'halfM': 7.0, 'highM': 7.6, 'seed': 3, 'lake': {'fromM': 10706, 'toM': 10900, 'side': 'left', 'wideM': 36, 'highM': 18, 'level': round(W.ele(10800) - 1.0, 2), 'shoreM': 8.6},
        'gutters': [{'fromM': 10440, 'toM': 10640, 'side': 'right', 'lat': 5.95, 'halfM': .85}, {'fromM': 10950, 'toM': 11060, 'side': 'left', 'lat': 5.95, 'halfM': .8}], 'lampM': 32, 'glow': [[10430, 10680, 1], [10920, 11080, 1], [10680, 10920, .25]]}
