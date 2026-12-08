"""Long Valley — the Landes des Brumes' placements (7 Dec 2026). Built by js/world/toolbox/landmarks/longvalley/moor.js
(lv_moor): granite tors on the rises, a row of standing stones, a ruined chapel, boulders along the moor road.
The moor's heather is the ground shader's (materials/graph-ground.js MOOR: profile.moor). Heights at run time."""
import math
import moor as M


def _h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def placements(road, ll, offset_line, LY):
    tors = [(6050, 2420, 1.3), (4150, 650, 1.0), (5650, 1700, 0.8), (4600, -900, 0.9), (6700, 1400, 1.2), (3950, 1900, 0.7)]
    tors += [(5300, 2300, 1.0), (7300, 700, 1.1), (6200, -1200, 0.9), (7800, -300, 0.8), (4900, -1800, 0.7), (6800, 2100, 0.9)]   # ([8 Dec, pass 3]) more
    fields = [(6050, 2330, 45, 34), (7280, 620, 50, 36), (6180, -1280, 40, 26), (4150, 560, 38, 24), (7780, -380, 42, 28)]
    def inside(x, y):
        c = False
        for (x1, y1), (x2, y2) in zip(M.POLY, M.POLY[1:] + M.POLY[:1]):
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
        return c
    thorns = []
    for k in range(400):
        x, y = 3900 + 5200 * _h(k * 1.37), -1900 + 4500 * _h(k * 2.91 + 5)
        if inside(x, y) and len(thorns) < 46: thorns.append(ll(x, y) + [round(0.8 + 0.5 * _h(k * 7.7), 2)])
    stones = [(5250 + k * 14, -2300 + k * 6) for k in range(9)]   # (a row beside the stem, toward the loop)
    return [{'label': 'Landes des Brumes', 'model': 'lv_moor', 'center': ll(5600, 300),
             'tors': [ll(x, y) + [s] for x, y, s in tors], 'stones': [ll(x, y) for x, y in stones],
             'chapel': ll(5250, 1050) + [0.6], 'roads': M.NAMES,
             'well': ll(5241, 1061), 'cross': ll(5237, 1031) + [-2.4],   # (the well behind the chapel; the cross by the road, 6 m off it)
             'fields': [ll(x, y) + [r, n] for x, y, r, n in fields], 'thorns': thorns, 'windYaw': 0.0, 'farm': ll(4823, -1169) + [-0.11],   # (70 m off the loop, its field running away from the road)
             'circle': ll(M.CIRCLE[0], M.CIRCLE[1]) + [M.CIRCLE[2]], 'boardwalk': [ll(x, y) for x, y in M.BOARDWALK],
             'flocks': [ll(x, y) + [kind, n] for (x, y), kind, n in M.FLOCKS], 'mist': [ll(x, y) + [r] for x, y, r in M.MIST],
             'bog': [ll(x, y) + [a, b, ang] for (x, y), a, b, ang in M.BOG]}]
