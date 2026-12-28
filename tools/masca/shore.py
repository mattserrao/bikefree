"""Below Buenavista: the road leaves the last houses, swings twice down the slope between banana walls and dragon trees, and runs along the water to the cape: lava rock, boats pulled up, nets, tables under canes, the crowd on the land side only, so that nothing stands between the finish and the sea."""
from . import build as B, way as W
from .build import put


def apply(S, api):
    END = api['END']
    for m, sd, l, n, k in ((22120, 'left', 10, 'drago', 2.2), (22168, 'right', 9.5, 'cardon', 2.2), (22290, 'left', 9.4, 'chumbera', 1.9), (22380, 'right', 10, 'agave', 1.5), (22392, 'right', 12, 'cardon', 2.0), (22520, 'right', 10, 'drago', 1.8), (22640, 'right', 9.6, 'chumbera', 1.7), (22760, 'left', 9.6, 'cardon', 2.3), (22775, 'left', 12, 'agave', 1.4), (22905, 'left', 10, 'drago', 1.9), (23020, 'left', 9.4, 'agave', 1.5), (23034, 'left', 11, 'chumbera', 1.8), (23130, 'left', 10, 'cardon', 2.2)): put(S, n, m, sd, l, scale=k)
    for a, b, sd in ((22180, 22280, 'left'), (22420, 22510, 'right'), (22560, 22630, 'right'), (22660, 22750, 'right'), (22800, 22890, 'left'), (22930, 23010, 'left'), (22700, 22790, 'left'), (22800, 22900, 'right'), (23050, 23120, 'left'), (22300, 22330, 'right')):
        m = a
        while m < b: put(S, 'mc_muro', m, sd, 6.9); m += 6.03 / max(.6, 1 - (1 if sd == 'right' else -1) * 6.9 * B.bend(m))
        B.bananas(S, a + 2, b - 2, sd, a)
    put(S, 'mc_vista', 22336, 'left', 10.4, rot=180)
    # the gap in Buenavista's last row: a balcony over the sea between the houses
    B.square(S, 21957, 5, 1); [put(S, n, 21957 + d, 'right', l, rot=r, scale=k) for n, d, l, r, k in (('banco', -9, 16.5, 180, 1), ('banco', 5, 16.5, 180, 1), ('drago', -20, 16, 0, 1.4), ('farol', 14, 17, 0, 1), ('macetas', -2, 17.4, 0, 1.3))]; [put(S, 'mc_muro', 21957 + d, 'right', 19.4) for d in range(-21, 24, 6)]
    # the shore: a white row of fishermen's houses on the land side, then the crowd; on the water side boats, nets, low rock
    B.street(S, 23190, 23330, 'left', 9.4, ['casa6', 'casa0', 'casa2', 'casa4', 'casa3'], 81, gap=(1.5, 5)); B.street(S, 23396, 23520, 'left', 24, ['casa1', 'casa6', 'casa3', 'casa0'], 82, gap=(2, 7)); put(S, 'ermita', 23362, 'left', 22)
    for m, l, n, t in ((23222, 11, 'barca0', 30), (23236, 12, 'barca1', 50), (23250, 11, 'redes', 0), (23282, 11.5, 'barca1', 20), (23296, 12.5, 'barca0', 64), (23312, 10.5, 'pescado', 90), (23348, 11.5, 'mesas', 180), (23372, 11, 'redes', 0), (23392, 12, 'barca0', 40), (23262, 10, 'sillas', 0)): put(S, n, m, 'right', l, rot=t) if n != 'sillas' else None
    for m, l, n, t in ((23410, 11.5, 'barca1', 25), (23428, 12, 'mesas', 180), (23446, 11, 'macetas', 0), (23462, 12, 'barca0', 45), (23478, 11, 'redes', 0), (23492, 12, 'barca1', 60), (23510, 11.5, 'barca0', 15), (23330, 12, 'barca1', 40)): put(S, n, m, 'right', l, rot=t)
    x, z = W.plan(END, 0); fx, fz = W.FX[-1], W.FZ[-1]
    for a, r, k, n, y in ((330, 6, .9, 'grande', -4), (372, -30, .75, 'mediana', -4), (560, 170, 1.0, 'mediana', -4), (600, 205, 1.0, 'menuda', -4)): B.rock(S, n, x + fx * a - fz * r, z + fz * a + fx * r, y, a * 3 + r, k)
    # where the road ends: a flagged lookout with a low wall, a bench and a lamp (the marked lane ran straight on into the sea)
    at = B.square(S, END, 2, 3, lat=-10, up=.07); h = W.head(END); g = lambda f, r: (x + fx * f - fz * r, z + fz * f + fx * r)
    for y in (-.02, -1.75):      # (a second course under it: the ground falls away to the water)
        [B.pin(S, 'mc_muro', *g(10.2, r), at(10) + y, h, foot=False) for r in (-12, -6, 0, 6, 12)]; [B.pin(S, 'mc_muro', *g(f, r), at(f) + y, h + (90 if r > 0 else -90), foot=False) for f in (7, 1, -5) for r in (-15, 15)]
    [B.pin(S, n, *g(f, r), at(f), h + t, foot=False) for n, f, r, t in (('banco', 8.6, -4.5, 180), ('banco', 8.6, 4.5, 180), ('farol', 8.8, 0, 0), ('macetas', 8.7, -9, 0), ('macetas', 8.7, 9, 0))]
    S['treeRows'] += [{'fromM': 23200, 'toM': 23510, 'everyM': 21, 'lateralM': 17, 'latToM': 34, 'sides': 'left', 'species': ['palmizio0'], 'scale': .95, 'gap': .1}, {'fromM': 22140, 'toM': 23160, 'everyM': 44, 'lateralM': 16, 'latToM': 70, 'sides': 'left', 'species': ['palmizio0'], 'scale': .85, 'gap': .2}]
