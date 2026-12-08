"""Long Valley — the Landes des Brumes' placements (7 Dec 2026). Built by js/world/toolbox/landmarks/longvalley/moor.js
(lv_moor): granite tors on the rises, a row of standing stones, a ruined chapel, boulders along the moor road.
The moor's heather is the ground shader's (materials/graph-ground.js MOOR: profile.moor). Heights at run time."""
import math
import moor as M


def placements(road, ll, offset_line, LY):
    tors = [(6050, 2420, 1.3), (4150, 650, 1.0), (5650, 1700, 0.8), (4600, -900, 0.9), (6700, 1400, 1.2), (3950, 1900, 0.7)]
    stones = [(5250 + k * 14, -2300 + k * 6) for k in range(9)]   # (a row beside the stem, toward the loop)
    return [{'label': 'Landes des Brumes', 'model': 'lv_moor', 'center': ll(5600, 300),
             'tors': [ll(x, y) + [s] for x, y, s in tors], 'stones': [ll(x, y) for x, y in stones],
             'chapel': ll(5250, 1050) + [0.6], 'roads': M.NAMES,
             'circle': ll(M.CIRCLE[0], M.CIRCLE[1]) + [M.CIRCLE[2]], 'boardwalk': [ll(x, y) for x, y in M.BOARDWALK],
             'flocks': [ll(x, y) + [kind, n] for (x, y), kind, n in M.FLOCKS], 'mist': [ll(x, y) + [r] for x, y, r in M.MIST],
             'bog': [ll(x, y) + [a, b, ang] for (x, y), a, b, ang in M.BOG]}]
