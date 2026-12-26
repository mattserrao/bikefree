"""Masca on its knife-edge: stone houses along both sides of a cobbled path down the ridge, the church on its square by the road, palms and dragon trees at the doors, old terraces on the flanks, Roque Catana at the end over the drop. All of it stands on land.crest(). Below the road, where the white blocks stood, a few stone farms among their fields."""
import math, random
from . import build as B, land as L, way as W
from .build import put, pin


def apply(S, api):
    R = random.Random(5160)
    def on(asset, u, right, turn, up=0., **o):
        """on the ridge's back, `right` metres right of the path (which leads away from the road); turn 0: it looks down the path away from the road, −90: to the left of it"""
        x, z, y, h = L.crest(u, right); return pin(S, asset, x, z, y + up, h + turn, **o)
    # the square and the church beside the road, the path down the back of the ridge
    for i in range(3):
        for j in range(2): on('mc_plaza', 14 + 10 * j, -10 + 10 * i, 0, .06, foot=False)
    on('mc_ermita', 40, 9.5, 180); on('mc_parra', 26, -10.5, 90); [on('banco', u, r, t) for u, r, t in ((12, -4, 0), (12, 4, 0), (31, -3.6, 180))]; on('farol', 11, -7, 0); on('farol', 31, 3.2, 0)
    for k in range(66): on('mc_camino', 33 + 6 * k, 0, 0, .07 + .001 * (k % 2), foot=False)
    # the houses: (u of its middle, side, what) — their doors to the path, now and then one across it with its gable to the view
    LEFT = [(52, 'mc_casa0'), (72, 'mc_casa3'), (91, 'mc_casa4'), (118, 'mc_casa2'), (136, 'mc_casa1'), (157, 'mc_casa6'), (180, 'mc_casa3'), (208, 'mc_casa0'), (225, 'mc_casa2'), (243, 'mc_casa4'), (268, 'mc_casa6'), (287, 'mc_casa1'), (312, 'mc_casa0'), (330, 'mc_casa4'), (352, 'mc_pajar'), (372, 'mc_casa4'), (392, 'mc_pajar')]
    RIGHT = [(74, 'mc_casa4'), (92, 'mc_casa1'), (116, 'mc_casa6'), (134, 'mc_casa4'), (152, 'mc_casa0'), (176, 'mc_casa2'), (194, 'mc_casa4'), (222, 'mc_casa3'), (243, 'mc_casa1'), (264, 'mc_casa0'), (290, 'mc_casa2'), (308, 'mc_casa4'), (334, 'mc_casa0'), (358, 'mc_casa4'), (380, 'mc_pajar')]
    for us, sd in ((LEFT, -1), (RIGHT, 1)):
        for u, n in us: on(n, u, sd * (2.9 + R.choice((0, .3, .6))), -90 * sd, .05)
    # what stands between them
    for u, r, n, k in ((101, -7, 'drago', 1.5), (194, -7, 'drago', 1.25), (255, -8, 'chumbera', 1.6), (299, -7, 'mc_horno', 1), (62, 7.5, 'chumbera', 1.4), (104, 7, 'mc_parra', 1), (207, 7, 'mc_parra', 1), (277, 6.5, 'mc_colmenas', 1), (322, 6.5, 'cardon', 1.5), (346, 6, 'agave', 1.2), (404, 1, 'mc_era', 1), (420, -6, 'chumbera', 1.5), (424, 5, 'agave', 1.2)): on(n, u, r, 90 if r < 0 else -90, scale=k)
    for u in range(46, 400, 27): on(('macetas', 'aloe', 'macetas', 'gato', 'buganvilla')[u // 27 % 5], u, (-2.2, 2.2)[u // 27 % 2], 90)
    for u in range(60, 400, 56): on('farol', u, 2.1, 0)
    [on('burro', u, r, t) for u, r, t in ((262, -1.0, 170),)]
    # old terraces under the houses: strips of maize, vines and potatoes that follow the ridge, two and three steps down
    S.setdefault('roadKit', {})
    for sd in (-1, 1):
        for row, (out, dy) in enumerate(((17.5, -6.2), (23.5, -10.0), (29.5, -13.8))):
            u = 52 + 9 * row
            while u < 392 - 40 * row:
                if R.random() > .12 + .12 * row:
                    x, z, y, h = L.crest(u, 0); c = 1 - 0 * u; w = (12.5 if u > 60 else 14); xx, zz, _, hh = L.crest(u, sd * out); pin(S, ('mc_bancal', 'mc_bancalv', 'mc_bancalp')[(int(u) // 24 + row) % 3], xx, zz, y + dy, hh + 90 * sd)
                u += 8.05
    # teeth of rock along the saddle and Roque Catana behind them
    x0, z0 = L.O[0] + L.ROCK[0], L.O[1] + L.ROCK[1]; B.rock(S, 'catana', x0, z0, 553, 60)
    for n, dx, dz, y, t, k in (('mediana', 8, -50, 548, 20, .8), ('menuda', -9, -72, 557, 140, .95), ('grande', 20, 40, 512, 230, .9), ('mediana', -34, 26, 506, 80, 1.1)): B.rock(S, n, x0 + dx, z0 + dz, y, t, k)
    # below the road, km 4.6–4.9: stone farms among their terraces, well under the eye, none of them across the gorge
    for m, l, n, t in ((4745, 42, 'mc_casa0', 180), (4790, 56, 'mc_casa4', 165), (4868, 40, 'mc_casa5', 180)): put(S, n, m, 'left', l, rot=t)
    for i, m in enumerate(range(4690, 4930, 9)): [put(S, ('mc_bancalv', 'mc_bancal', 'mc_bancalp')[(i // 4 + r) % 3], m + 3 * r, 'left', 22 + 9 * r, rot=180) for r in range(2) if not any(abs(m + 3 * r - q) < 13 and r > 0 for q in (4745, 4868)) and R.random() < .85]
    # the street side at the square: two houses and the bar across from the church
    for m, sd, l, n in ((5058, 'right', 8.6, 'mc_casa3'), (5080, 'right', 8.8, 'mc_casa4'), (5136, 'right', 9, 'mc_casa1'), (5158, 'right', 9, 'mc_casa6')): put(S, n, m, sd, l)
    for m in range(4990, 5046, 6): put(S, 'mc_muro', m, 'right', 7.6)
    B.walk(S, 5046, 5172, ('left', 'right')); [put(S, 'mc_muro', m, 'left', 9.0) for m in range(5049, 5172, 6) if not 5070 < m < 5130]; [put(S, n, m, sd, l, scale=k) for m, sd, l, n, k in ((5030, 'right', 10, 'drago', 1.6), (5108, 'right', 8.6, 'mc_parra', 1), (5096, 'right', 7.2, 'macetas', 1), (5122, 'right', 7.2, 'banco', 1), (5178, 'right', 9.5, 'chumbera', 1.5))]
    P = lambda a, b, e, lat, side, **o: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': side, 'species': ['palmizio0'], 'gap': .2, **o}
    S.setdefault('treeRows', []); S['treeRows'] += [P(4680, 4930, 26, 34, 'left', latToM=70, scale=.8), P(4980, 5050, 22, 12, 'right', latToM=22, scale=.85), P(5180, 5460, 30, 14, 'left', latToM=60, scale=.85)]
