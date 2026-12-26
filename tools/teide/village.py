"""Vilaflor: a close white street from the start, green shutters and wooden balconies, the church on its square, palms and dragon trees; then the last houses, garden walls, and the old pine that everybody stops for."""
import random
from . import build as B, way as W
from .build import put


def dress(S, a, b, seed, every=15, skip=()):
    R = random.Random(seed); m = a
    while m < b:
        if not any(p < m < q for p, q in skip): put(S, R.choice(('macetas', 'macetas', 'banco', 'aloe', 'buganvilla', 'gato', 'tinaja')), m, R.choice(('left', 'right')), 7.3, y=round(W.ele(m) + .145, 2))
        m += R.uniform(.7, 1.3) * every
    for i, m in enumerate(range(int(a) + 18, int(b), 38)):
        if not any(p < m < q for p, q in skip): put(S, 'farol', m, ('left', 'right')[i % 2], 5.7, y=round(W.ele(m) + .145, 2))


def apply(S, api):
    A = ['casa3', 'casa0', 'casona1', 'casa6', 'casa1', 'casa4', 'casa7', 'casa5', 'casona0']; C = ['casa7', 'casa4', 'casona0', 'casa1', 'casa5', 'casa2', 'casa0', 'casa6']; WALL = ['tapia_b', 'tapia_p', 'tapia']; PL = 74; Q = (PL - 25, PL + 25)
    B.street(S, 2, 442, 'left', 8.6, A, 1, wall=WALL); B.street(S, 2, 442, 'right', 8.6, C, 2, wall=WALL, skip=(Q,)); B.walk(S, 0, 444, ('left', 'right')); dress(S, 8, 440, 3, skip=(Q,))
    B.square(S, PL, 5, 3); put(S, 'iglesia', PL - 2, 'right', 37, y=round(W.ele(PL), 2)); put(S, 'fuente', PL, 'right', 21, y=round(W.ele(PL) + .02, 2), foot=False); g = (W.ele(PL + 12) - W.ele(PL - 12)) / 24
    for d, l, n, k in ((9, 22, 'mesas', 1), (15, 26, 'mesas', 1), (-15, 15, 'drago', 1.7), (18, 14, 'drago', 1.35), (-9, 14, 'banco', 1), (9, 14, 'banco', 1), (-14, 27, 'banco', 1), (21, 21, 'farol', 1), (-21, 21, 'farol', 1), (4, 13, 'macetas', 1.2), (-4, 13, 'macetas', 1.2), (-19, 31, 'cardon', 1.7)): put(S, n, PL + d, 'right', l, scale=k, y=round(W.ele(PL) + g * d + .03, 2))
    [B.street(S, a, b, sd, 25, (A, C)[i % 2], 4 + i, gap=(4, 13)) for i, (a, b, sd) in enumerate(((20, 430, 'left'), (110, 430, 'right')))]
    # the last houses, garden walls up to the first pines
    for m, sd, l, n in ((478, 'right', 12, 'casa3'), (512, 'left', 12, 'casa5'), (552, 'right', 13, 'casa4'), (586, 'left', 14, 'casa1'), (640, 'right', 14, 'casa7')):
        q = B.box(*W.plan(m, (1 if sd == 'right' else -1) * l), W.head(m) - 90 * (1 if sd == 'right' else -1), *B.SIZE[n])
        if B.ROAD.distance(q) > 7 and not B.T.hit(q): B.T.add(q); put(S, n, m, sd, l); put(S, 'chumbera', m + 10, sd, l - 2, scale=1.4)
    for a, b, sd in ((452, 620, 'left'), (452, 620, 'right')): [put(S, random.Random(m).choice(('tapia', 'tapia_b', 'tapia_p')), m, sd, 8.4) for m in range(a, b, 6) if not any(abs(m - h) < 11 and s == sd for h, s in ((478, 'right'), (512, 'left'), (552, 'right'), (586, 'left')))]
    row = lambda a, b, e, lat, side, sp='palmizio0', k=.95, to=None: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, **({'latToM': to} if to else {}), 'sides': side, 'species': [sp], 'scale': k, 'gap': .15}
    S.setdefault('treeRows', []); S['treeRows'] += [row(PL - 24, PL + 26, 13, 18, 'right'), row(20, 430, 34, 40, 'left', to=80), row(120, 430, 34, 40, 'right', to=80), row(452, 640, 22, 15, 'right', to=30)]
    # the old pine of Vilaflor, 45 m high, in its ring of stone
    S['grandTrees'] = {'trees': [[1182, 15.5, 'pinoviejo', 1.62]], 'phone': {'pinoviejo': 'pinocanario0'}}
    for k in range(7): put(S, 'td_muro', 1163 + 5.92 * k, 'right', 8.2)
    put(S, 'td_letrero1', 1158, 'right', 7.6); put(S, 'td_mesa', 1204, 'right', 13); put(S, 'td_mesa', 1210, 'right', 17, rot=30)
