"""Below Buenavista: the road leaves the last houses, swings twice down the slope between banana walls and dragon trees, and runs along the water to the cape: lava rock, boats pulled up, nets, tables under canes, the crowd on the land side only, so that nothing stands between the finish and the sea."""
from . import build as B, way as W
from .build import put


def apply(S, api):
    END = api['END']
    for m, sd, l, n, k in ((22120, 'left', 10, 'drago', 2.2), (22168, 'right', 9.5, 'cardon', 2.2), (22290, 'left', 9.4, 'chumbera', 1.9), (22380, 'right', 10, 'agave', 1.5), (22392, 'right', 12, 'cardon', 2.0), (22520, 'right', 10, 'drago', 1.8), (22640, 'right', 9.6, 'chumbera', 1.7), (22760, 'left', 9.6, 'cardon', 2.3), (22775, 'left', 12, 'agave', 1.4), (22905, 'left', 10, 'drago', 1.9), (23020, 'left', 9.4, 'agave', 1.5), (23034, 'left', 11, 'chumbera', 1.8), (23130, 'left', 10, 'cardon', 2.2)): put(S, n, m, sd, l, scale=k)
    for a, b, sd in ((22180, 22280, 'left'), (22420, 22510, 'right'), (22560, 22630, 'right'), (22660, 22750, 'right'), (22800, 22890, 'left'), (22930, 23010, 'left'), (22700, 22790, 'left'), (22800, 22900, 'right'), (23050, 23120, 'left'), (22300, 22330, 'right')):
        m = a
        while m < b: put(S, 'mc_muro', m, sd, 6.9); m += 6.03 / max(.6, 1 - (1 if sd == 'right' else -1) * 6.9 * B.bend(m))
        S['homes']['fields'].append({'fromM': a, 'toM': b, 'side': sd, 'offM': [10, 44], 'asset': ['fm_platanos']})
    put(S, 'mc_vista', 22336, 'left', 10.4, rot=180)
    # the shore: a white row of fishermen's houses on the land side, then the crowd; on the water side boats, nets, low rock
    B.street(S, 23190, 23330, 'left', 9.4, ['casa6', 'casa0', 'casa2', 'casa4', 'casa3'], 81, gap=(1.5, 5)); B.street(S, 23396, 23520, 'left', 24, ['casa1', 'casa6', 'casa3', 'casa0'], 82, gap=(2, 7)); put(S, 'ermita', 23362, 'left', 22)
    for m, l, n, t in ((23222, 11, 'barca0', 30), (23236, 12, 'barca1', 50), (23250, 11, 'redes', 0), (23282, 11.5, 'barca1', 20), (23296, 12.5, 'barca0', 64), (23312, 10.5, 'pescado', 90), (23348, 11.5, 'mesas', 180), (23372, 11, 'redes', 0), (23392, 12, 'barca0', 40), (23262, 10, 'sillas', 0)): put(S, n, m, 'right', l, rot=t) if n != 'sillas' else None
    for m, l, k, n in ((23330, 66, .45, 'menuda'), (23420, 86, .7, 'menuda'), (23470, 112, .5, 'mediana')): B.rock(S, n, *W.plan(m, l), -3, m, k)
    x, z = W.plan(END, 0); fx, fz = W.FX[-1], W.FZ[-1]
    for a, r, k, n, y in ((330, 6, .9, 'grande', -4), (372, -30, .75, 'mediana', -4), (560, 170, 1.0, 'mediana', -4), (600, 205, 1.0, 'menuda', -4)): B.rock(S, n, x + fx * a - fz * r, z + fz * a + fx * r, y, a * 3 + r, k)
    S['treeRows'] += [{'fromM': 23200, 'toM': 23510, 'everyM': 21, 'lateralM': 17, 'latToM': 34, 'sides': 'left', 'species': ['palmizio0'], 'scale': .95, 'gap': .1}, {'fromM': 22140, 'toM': 23160, 'everyM': 44, 'lateralM': 16, 'latToM': 70, 'sides': 'left', 'species': ['palmizio0'], 'scale': .85, 'gap': .2}]
