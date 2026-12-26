"""The road: one surface from side to side, smooth asphalt in the wider streets, stone in the lanes, gravel-coloured in the shrine's wood; the pavements beside it. plan.py's metres."""
from . import land, plan
from .plan import END, BR, GATES, MARKET0, HALL, LANE, BENDP, GION, SHIRA, HEIAN, PATH, NIGHT, BANK, KAMO, PALACE, WEAVE, TEA, KIN0, KINB, KIN1, CEDAR, NINNA, CHERRY, POND, FARMS, BAMBOO, QUAY, TOGE, FARB, LAST
k5 = lambda v: 5 * round(v / 5)
# from, to, half the carriageway, left walk, right walk: a lane's houses stand at half + walk
WALKS = [(0, 95, 3.6, 5.0, 5.0), (95, 600, 3.3, .9, .9), (600, 1240, 3.4, 1.9, 1.9), (1240, HALL[0] - 40, 3.6, 2.6, 2.6), (HALL[0] - 40, HALL[1] + 60, 3.6, 2.8, 3.2), (HALL[1] + 60, LANE[0] - 20, 3.6, 2.4, 2.4), (LANE[0] - 20, BENDP + 60, 3.1, 1.15, 1.15), (BENDP + 60, GION[1], 3.2, 1.8, 1.8), (GION[1], SHIRA[1] + 8, 3.3, 2.2, 1.9), (SHIRA[1] + 8, SHIRA[1] + 50, 3.3, 1.3, 1.3),
         (SHIRA[1] + 50, HEIAN[0], 3.6, 2.4, 2.4), (HEIAN[0], HEIAN[1], 3.8, 4.2, 4.2), (HEIAN[1], PATH[0] + 50, 3.6, 2.2, 2.2), (PATH[0] + 50, PATH[1] + 60, 3.4, 2.2, 1.6), (PATH[1] + 60, PATH[1] + 92, 3.4, 1.3, 1.3), (PATH[1] + 92, NIGHT[1] + 25, 3.4, 2.4, 2.4), (NIGHT[1] + 25, KAMO - 50, 3.4, 2.0, 2.6), (KAMO - 50, KAMO + 50, 3.6, 1.3, 1.3), (KAMO + 50, PALACE[1] + 20, 3.8, 3.2, 3.6), (PALACE[1] + 20, WEAVE[1] + 30, 3.2, 1.8, 1.8),
         (WEAVE[1] + 30, TEA[0] + 30, 3.4, 1.4, 1.4), (TEA[0] + 30, TEA[1] - 40, 3.4, 1.7, 1.7), (TEA[1] - 40, TEA[1] + 30, 3.4, 1.4, 1.4), (TEA[1] + 30, KINB - 20, 3.5, 2.0, 2.0), (KINB - 20, KIN1 + 60, 3.5, 1.8, 2.6), (KIN1 + 60, NINNA - 90, 3.4, 1.3, 1.3), (NINNA - 90, CHERRY[0] + 40, 3.6, 2.4, 3.6), (CHERRY[0] + 40, CHERRY[1] + 10, 3.4, 1.5, 1.5), (CHERRY[1] + 10, POND[0] - 60, 3.4, 1.7, 1.7), (POND[0] - 60, POND[1] + 60, 3.4, 1.8, 1.7), (POND[1] + 60, BAMBOO[0] - 20, 3.4, 1.7, 1.7), (BAMBOO[0] - 20, BAMBOO[0], 3.2, 1.3, 1.3),
         (BAMBOO[0], BAMBOO[1], 3.2, 1.3, 1.3), (BAMBOO[1], QUAY[0] - 40, 3.2, 1.7, 1.7), (QUAY[0] - 40, QUAY[1] + 20, 3.4, 2.2, 2.4), (QUAY[1] + 20, FARB[0] - 15, 3.4, 1.3, 1.3), (FARB[0] - 15, FARB[1] + 5, 3.4, 1.4, 2.2), (FARB[1] + 5, LAST[0], 3.4, 1.2, 1.2), (LAST[0], END + 9, 3.6, 2.6, 2.4)]
N, ST, LW, GR = 'none', 'stone', 'lawn', 'gravel'
# what goes on beyond the pavement, left and right: flags in the streets, raked gravel before the shrines, grass, or the land itself
BEYOND = [(0, 95, ST, ST), (95, 600, N, N), (600, HALL[0] - 45, ST, ST), (HALL[0] - 45, HALL[1] + 60, ST, GR), (HALL[1] + 60, GION[1], ST, ST), (GION[1], SHIRA[1] + 8, N, ST), (SHIRA[1] + 8, SHIRA[1] + 50, N, N), (SHIRA[1] + 50, HEIAN[0], ST, ST), (HEIAN[0], HEIAN[1], GR, GR), (HEIAN[1], PATH[0] + 50, ST, ST), (PATH[0] + 50, PATH[1] + 60, N, LW), (PATH[1] + 60, PATH[1] + 92, N, N),
          (PATH[1] + 92, NIGHT[1] + 25, ST, ST), (NIGHT[1] + 25, KAMO - 50, ST, N), (KAMO - 50, KAMO + 50, N, N), (KAMO + 50, PALACE[0], ST, ST), (PALACE[0], PALACE[1] + 20, ST, GR), (PALACE[1] + 20, WEAVE[1] + 100, ST, ST), (WEAVE[1] + 100, TEA[0] + 30, N, N), (TEA[0] + 30, TEA[1] - 40, N, N), (TEA[1] - 40, TEA[1] - 30, N, N), (TEA[1] - 30, KIN0 + 60, ST, ST), (KIN0 + 60, KINB - 20, N, N), (KINB - 20, KIN1 + 60, LW, N), (KIN1 + 60, plan.STONE - 25, N, N), (plan.STONE - 25, plan.STONE + 25, LW, GR), (plan.STONE + 25, NINNA - 90, N, N), (NINNA - 90, CHERRY[0] + 40, LW, GR), (CHERRY[0] + 40, CHERRY[1] + 10, N, N), (CHERRY[1] + 10, POND[0] - 60, N, N), (POND[0] - 60, POND[1] + 60, N, N), (POND[1] + 60, BAMBOO[0] - 20, N, N), (BAMBOO[0] - 20, BAMBOO[1], N, N),
          (BAMBOO[1], QUAY[0] - 60, ST, ST), (QUAY[0] - 60, QUAY[1] + 20, ST, N), (QUAY[1] + 20, LAST[0], N, N), (LAST[0], END + 9, N, LW)]
def beyond(m):
    for a, b, l, r in BEYOND:
        if k5(a) <= m < k5(b): return l, r
    return 'none', 'none'
def half(m):
    """(carriageway, left walk, right walk) at a metre"""
    for a, b, h, l, r in WALKS:
        if k5(a) <= m < k5(b): return h, l, r
    return WALKS[-1][2:]
def edge(m, sd): h, l, r = half(m); return h + (l if sd < 0 else r)      # where the pavement ends
STONE = [(95, SHIRA[1] + 60), (NIGHT[0] - 60, NIGHT[1] + 25), (PALACE[1] + 20, WEAVE[1] + 30), (BAMBOO[1], QUAY[0] - 40)]


def stretches(m, E):
    cuts = sorted({k5(v) for q in WALKS + BEYOND for v in q[:2] if 0 < v < END}); o = []
    for a, b in zip([0] + cuts, cuts + [END + 9]):
        h, l, r = half((a + b) / 2); u, v = beyond((a + b) / 2); o.append({'fromM': k5(m(a)) if a else 0, 'toM': E if b > END else k5(m(b)), 'left': h, 'right': h, 'walkL': l, 'walkR': r, 'beyond': 'none', 'beyondL': u, 'beyondR': v})
    return [q for q in o if q['toM'] > q['fromM']]


def apply(S, api):
    z, m, E = api['z'], api['m'], api['END']; Z = lambda a, b, **o: z(a, b, **{'surface': 'fresh', 'tone': 1.35, 'warm': .02, 'edges': False, 'centre': 0, **o})
    S['road'] = {'markings': 'fr', 'surface': 'fresh', 'one': 1, 'summer': 1, 'wear': 1.0, 'sett': [.62, .40], 'arch': 0, 'damp': [[0, 0], [m(LANE[0]), .1], [m(GION[0]), .45], [m(HEIAN[0]), .35], [m(NIGHT[0]), .55], [m(TEA[0]), .3], [m(BAMBOO[0]), .4], [E, .6]],
                 'zones': [Z(0, END + 9)] + [Z(k5(a), k5(b), surface='cobble', tone=1.05) for a, b in STONE] + [Z(BAMBOO[0], BAMBOO[1], tone=1.45, warm=.12)]}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'asphalt': '#8a8680', 'walk': '#a59c8c', 'kerb': '#b9b0a0', 'stone': '#a59c8c', 'lawn': '#46582c', 'gravel': '#c4b89e', 'cleanLawn': 1, 'junctions': [], 'crossings': [], 'streets': [],
                   'stretches': stretches(m, E)}
    S['paving'] = [{'fromM': m(a) if a else 0, 'toM': min(E, m(b)), 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, 'mesh': False} for a, b, r, c in ((0, 98, 40, '#b3a68e'), (606, 1250, 26, '#a59a86'), (1250, HALL[0] - 40, 26, '#a59a86'), (HALL[0] - 40, HALL[1] + 60, 46, '#bfb397'), (HALL[1] + 60, PATH[0] + 40, 26, '#a59a86'), (PATH[1] + 88, PALACE[0], 26, '#a59a86'), (PALACE[0], PALACE[1], 34, '#bfb397'), (PALACE[1], WEAVE[1] + 80, 26, '#a59a86'), (TEA[1] + 20, KINB - 10, 22, '#a59a86'), (plan.STONE - 26, plan.STONE + 26, 46, '#bfb397'), (NINNA - 60, NINNA + 46, 34, '#bfb397'), (BAMBOO[1] + 20, QUAY[0] - 30, 24, '#a59a86'))]
    S['qcAccept'] = [{'check': c, 'fromM': 0, 'toM': E, 'why': w} for c, w in (('road-in-lake', 'the canals and rivers lie in walls beside the road and under its bridges, placed as models (tools/kyoto/ways.py)'), ('road-floating', 'the bridges are models'), ('road-buried', 'three centimetres at the pavement\'s outer edge, under the slabs'), ('verge-step', 'the quay\'s wall ends there'), ('mesh-coarse', 'the ground beside the lanes is under their paving'))]
