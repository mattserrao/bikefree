"""Cherries, pines, cedars and maples, each stretch with its own; clearings before the sights. plan.py's metres."""
import numpy as np
from shapely.geometry import Point
from . import city, land, plan
from .plan import END, at, find, off, river
from .plan import GATES, MARKET0, HALL, LANE, BENDP, GION, SHIRA, HEIAN, TORII, PATH, NIGHT, BANK, KAMO, PALACE, WEAVE, TEA, KIN0, KINB, KIN1, CEDAR, STONE, NINNA, CHERRY, POND, FARMS, BAMBOO, QUAY, TOGE, FARB, LAST, FIN


def apply(S, api):
    m, E = api['m'], api['END']; Z = lambda a, b, sd, l, e, **o: {'fromM': m(a), 'toM': min(E, m(b)), 'side': 'left' if sd < 0 else 'right', 'lateralM': l, 'everyM': e, **o}; T = []
    def rows(a, b, l, e, sd=0, sp=('sakura0', 'sakura1'), **o): T.append({'fromM': m(a), 'toM': min(E, m(b)), 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .04, **({'sides': 'left' if sd < 0 else 'right'} if sd else {}), **o})
    G = []      # the grown cherries over the road (vegetation/sakura-grove.js)
    G += [Z(52, 80, sd, 14.5, 13, scale=1.1) for sd in (-1, 1)] + [Z(HEIAN[0] + 14, TORII - 20, sd, 12.2, 14.5, scale=1.15) for sd in (-1, 1)] + [Z(TORII + 22, HEIAN[1] - 34, sd, 12.2, 14.5, scale=1.15) for sd in (-1, 1)]
    G += [Z(land.PATH0 + 4, PATH[1] - 4, -1, 18.6, 12.5, scale=1.25), Z(land.PATH0 + 8, PATH[1] + 8, 1, 7.6, 11.5, scale=1.25)]
    G += [Z(PALACE[0] + 30, PALACE[1] - 20, 1, 25.5, 24, scale=1.2), Z(KINB + 30, KIN1 + 40, -1, 9.4, 19, scale=1.1)] + [Z(CHERRY[0] + 18, CHERRY[1] - 6, sd, 7.8, 10.5, scale=.95) for sd in (-1, 1)] + [Z(a, b, 1, l, e, scale=k, jitterM=j) for a, b, l, e, k, j in ((12116, 12192, 9.4, 14, 1.15, 1.5), (12128, 12180, 19, 15, 1.3, 3), (12262, 12304, 11, 13, 1.3, 2), (12352, 12430, 9.6, 12.5, 1.05, 1.5), (12366, 12410, 20, 14, 1.25, 3), (12486, 12526, 10.5, 13, 1.25, 2), (12952, 12992, 13, 14, 1.1, 1), (13500, 13560, 12, 16, 1.15, 1))] + [Z(12954, 12990, -1, 21, 14, scale=1.2), Z(13098, 13126, -1, 12, 14, scale=1.05)]
    G += [Z(QUAY[0] - 150, QUAY[0] - 74, sd, 10.5, 15) for sd in ()] + [Z(FARB[0] + 215, FARB[1] - 10, -1, 9.0, 15, scale=1.15), Z(LAST[0] + 6, FIN - 6, 1, 15.5, 11.5, scale=1.3)]
    G += [Z(PATH[1] + 14, PATH[1] + 72, sd, 10.5, 11, scale=1.15) for sd in (-1, 1)] + [Z(10506, 10578, -1, 24, 12, scale=1.25), Z(10336, 10358, 1, 24, 11)]
    G += [Z(HALL[0] - 50, HALL[0] + 12, 1, 21, 12, scale=1.2)]
    G += [Z(11760, 11850, 1, 15, 14, scale=1.1), Z(QUAY[0] - 56, QUAY[0] - 24, 1, 10.5, 13, scale=1.05)]
    G += [Z(NINNA - 44, NINNA + 44, -1, 18, 11.5, scale=1.15)] + [Z(11716, 11850, 1, l, 17, scale=1.15, jitterM=4) for l in (46, 64, 84)]
    G += [Z(PALACE[1] + 4, PALACE[1] + 34, sd, 13, 13, scale=1.0) for sd in (-1, 1)]
    km = find(*land.KNOLL[:2]); G += [Z(km - 21, km - 12, -1, 49, 9, scale=1.2), Z(km + 13, km + 20, -1, 47, 9, scale=1.2)]
    G += [Z(15146, 15214, -1, 10.5, 11, scale=1.2), Z(15150, 15210, -1, 21, 12, scale=1.25)]
    G += [Z(FARB[1] - 24, LAST[0] + 4, 1, 9.0, 10.5, scale=1.2), Z(FARB[1] - 20, LAST[0], 1, 19, 12, scale=1.3, jitterM=3), Z(FARB[1] + 22, LAST[0] - 8, -1, 9.5, 13)]
    S['sakura'] = {'uplight': .62, 'bands': [[-9, -8, 39, 42], [39, 42, 119, 124], [119, 124, 900, 1000]], 'rows': [q for q in G if q['toM'] - q['fromM'] > 4], 'carpet': [{'fromM': m(a), 'toM': min(E, m(b))} for a, b in ((HEIAN[0] + 10, HEIAN[1] - 20), (land.PATH0, PATH[1] + 20), (CHERRY[0], CHERRY[1]), (POND[0] - 30, POND[1] + 20), (LAST[0], END))], 'rafts': [{'fromM': m(land.PATH0 + 6), 'toM': m(PATH[1] - 20), 'side': 'left', 'lat': [7.2, 15.8], 'y': plan.W_PATH + .16}, {'fromM': m(SHIRA[0]), 'toM': m(SHIRA[1] - 34), 'side': 'left', 'lat': [7.2, 15.8], 'y': plan.W_SHIRA + .16}]}
    # the shrine's wood round the gates: cedar, cherry behind; the hall's old pines; the palace garden over its wall
    rows(GATES[0] + 6, 640, 9.5, 11, 0, ('sugi0', 'momiji0', 'sugi1')); rows(GATES[0], 640, 15, 12, 0, ('sakura0', 'sugi0', 'kusu0')); rows(HALL[0] - 40, HALL[1] + 46, 12.5, 23, 1, ('kuromatsu0', 'kuromatsu1'), scale=.8); rows(HALL[0] - 30, HALL[1] + 36, 78, 13, 1, ('kusu0', 'kuromatsu0', 'keyaki0'))
    rows(PALACE[0] + 20, PALACE[1] - 14, 31, 13, 1, ('kuromatsu0', 'kusu0', 'kuromatsu1', 'momiji0')); rows(PALACE[0] + 24, PALACE[1] - 14, 42, 13, 1, ('keyaki0', 'kusu0')); rows(PATH[0] + 60, PATH[1] + 20, 17, 11, 1, ('momiji0', 'sugi0', 'kusu0')); rows(PATH[0] + 60, PATH[1] + 20, 27, 12, 1, ('sugi0', 'yamazakura0', 'konara0'))
    rows(KIN0 + 70, KINB - 40, 12.5, 14, 0, ('kuromatsu0', 'momiji0', 'akamatsu0')); rows(KIN0 + 70, KINB - 60, 22, 13, 0, ('sugi0', 'momiji0', 'kusu0')); rows(KINB + 14, KIN1 + 40, 17, 11, -1, ('sugi0', 'kuromatsu0', 'momiji0'))
    [rows(a, b, l, e, sd, sp) for sd, gap in ((1, (10316, 10372)), (-1, (10496, 10584))) for a, b in ((KIN1 + 60, gap[0]), (gap[1], STONE - 44)) for l, e, sp in ((9, 8.5, ('sugi0', 'sugi1')), (14.5, 9, ('sugi1', 'sugi0', 'momiji0')))]; rows(10500, 10580, 33, 8, -1, ('sugi0', 'sugi1')); rows(10318, 10370, 33, 8, 1, ('sugi0', 'sugi1')); rows(STONE - 40, NINNA - 60, 9, 8.5, -1, ('sugi0', 'sugi1')); rows(STONE + 42, NINNA - 60, 9, 8.5, 1, ('sugi0', 'momiji0')); rows(STONE - 40, NINNA - 50, 15, 9, -1, ('sugi1', 'sugi0')); rows(STONE - 34, STONE + 36, 47, 9, 1, ('sugi0', 'kuromatsu0', 'momiji0')); rows(NINNA - 40, NINNA + 44, 9, 10, -1, ('kuromatsu0', 'momiji0', 'kuromatsu1')); rows(NINNA - 42, NINNA + 44, 45, 9, 1, ('sugi0', 'kusu0', 'sakura0'))
    [rows(a, b, 10, 27, 1, ('kuromatsu0', 'akamatsu0', 'momiji0')) for a, b in ((CHERRY[1] + 10, 11612), (11770, POND[0] - 60))]; rows(FARMS[0], FARMS[1], 60, 19, 0, ('momiji0', 'sakura0', 'yamazakura0')); rows(BAMBOO[1] + 20, QUAY[0] - 90, 22, 19, 0, ('sakura0', 'momiji0', 'sugi0')); rows(TEA[1] - 190, TEA[1] - 60, 11, 40, -1, ('sakura0', 'momiji0'))
    # Arashiyama's own slope over the last straight, and the point where the three pines stand in the pond's edge
    rows(LAST[0] + 6, FIN + 24, 27, 11, 1, ('sakura0', 'sakura1'), scale=1.25); rows(LAST[0] - 10, END, 41, 12, 1, ('sakura0', 'yamazakura0'), scale=1.2); rows(LAST[0] - 30, END, 56, 12, 1, ('yamazakura0', 'sugi0', 'yamazakura0', 'momiji0')); rows(LAST[0] - 30, END, 72, 13, 1, ('sugi0', 'yamazakura0', 'konara0'))
    v = S['vegetation']['zones']; v['bands'][-1]['mix'] = {'konara': .34, 'sugi': .10, 'yamazakura': .30, 'akamatsu': .14, 'momiji': .12}; v['conifer'] = {'sugi': .25, 'akamatsu': .75}
    S['treeRows'] = T
    V = S['viewLanes'] = []; c = lambda p, r: V.append({**dict(zip(('lat', 'lon'), api['ll'](p))), 'widthM': r})
    for a, b, l0, l1, r in ((0, GATES[1] + 40, 0, 0, 7.6), (STONE - 34, STONE + 34, 8, 44, 9), (NINNA - 42, NINNA + 42, 8, 44, 9), (KINB - 330, KINB + 6, 0, 0, 9), (KINB, KIN1 + 50, 8, 8, 8), (BAMBOO[0] - 6, BAMBOO[1] + 6, -20, 20, 9), (LAST[0], END, -12, 13, 9), (LAST[0] - 20, END, 26, 46, 11), (CHERRY[0], CHERRY[1], -8, 8, 8), (POND[0] - 40, POND[1] + 30, -6, 9, 9), (QUAY[0] - 60, QUAY[1], 0, 8, 9)):
        for q in np.arange(a, b + 1, r * 1.5):
            for d in np.arange(l0, l1 + .1, r * 1.5): c(off(q, d), r)
    V += [{'fromM': m(a) if a else 0, 'toM': m(b), 'widthM': 18} for a, b in ((0, 100), (600, PATH[0] + 60), (PATH[1] + 40, TEA[0] + 20), (TEA[1] - 30, KIN0 + 70), (BAMBOO[1] + 6, QUAY[1] + 4))]
    [c(off(10540 + a, -d), 9) for a in np.arange(-34, 35, 11) for d in (10, 22)]; [c(off(10345 + a, d), 9) for a in (-6, 6) for d in (9, 20)]
    for P in land.PADDY: x0, y0, x1, y1 = P.bounds; [c(np.array((x, y)), 12) for x in np.arange(x0, x1, 11) for y in np.arange(y0, y1, 11) if P.buffer(5).contains(Point(x, y))]
    for q in city.ITEMS:
        if q['asset'][:3] in ('fa_', 'st_') and q['asset'] != 'fa_wheel' and POND[0] - 100 < q['m'] < BAMBOO[0] or q['asset'] in ('fa_house0', 'fa_house1', 'fa_rape'): c(q['p'], 11 if 'house' in q['asset'] else 8 if 'rape' in q['asset'] else 5)
    u = city.AV; v_ = np.array((u[1], -u[0])); [c(city.SHRINE - u * a + v_ * b, 15) for a in (0, 18, 36, 54) for b in (-32, -14, 0, 14, 32)]
    ring = lambda P, sp, e, **o: T.append({'ring': [api['ll'](p) for p in P], 'species': list(sp), 'spacingM': e, 'edgeM': 1, 'gap': .06, **o}); Q = lambda a0, a1, b0, b1: [city.SHRINE - u * a + v_ * b for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]
    ring(Q(12, 60, 20, 44), ('sakura0', 'sakura1'), 12); ring(Q(12, 60, -44, -20), ('sakura0', 'sakura1'), 12); ring([river(*q) for q in ((-70, -246), (210, -236), (230, -330), (-70, -330))], ('sakura0', 'yamazakura0', 'sakura1'), 10.5, scale=1.15)
    e, u = np.array(at(END - 1)), np.array(plan.way(END - 2)); n = np.array((u[1], -u[0])); ring([e + u * a + n * b for a, b in ((38, 14), (62, 6), (84, 60), (40, 66))], ('sakura0', 'yamazakura0', 'sakura1'), 11)
    [c(e - u * a - n * b, 11) for a in (-4, 10) for b in (4, 16, 28)]
    _c, _u, _L = land.STAIR; [c(np.array(_c) + _u * s, 14 if s < 30 else 7) for s in range(-6, 134, 5)]; c(np.array(_c) + _u * 126, 13); [c(np.array(off(q, 6)) * (1 - t) + (np.array(_c) + _u * 45) * t, 9) for q in (11600, 11630, 11660, 11690) for t in (.12, .3, .5, .7, .9)]
    [c(np.array(land.KNOLL[:2]) + (np.array(at(8760)) - land.KNOLL[:2]) / 9 * i, 34) for i in range(5)]; [c(off(q, d), 9) for q in np.arange(TEA[0] + 60, TEA[1] - 60, 13) for d in np.arange(12, 74, 13)]
    e, u = np.array(at(END - 1)), np.array(off(END - 1, 0)) - off(END - 3, 0); u = u / np.hypot(*u); n = np.array((u[1], -u[0])); [c(e + u * a + n * b, 12) for a in range(-26, 24, 9) for b in range(-44, 22, 9)]      # the lawn at the finish
    hm = (HALL[0] + HALL[1]) / 2; [c(off(hm + a, l), 13) for a in range(-66, 67, 12) for l in (34, 46, 57)]
    e = land.PAV; [c(e + np.array(v), 14) for v in ((0, 0), (22, 4), (44, 0), (60, 0), (-20, 8), (10, 22), (30, 18))]
