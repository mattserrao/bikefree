"""Stigfossen: 240 metres in leaps, out of the hanging valley, through a bowl of black rock, under the road's stone bridge and on down the wall. Larger than life, and close to the bridge.
line(): the one shape that the drawing (js/world/toolbox/landscape/step-falls.js) and the ground under it (ground.py) share."""
import math
from . import way
HEAD = (-627., 5903.); BEARING = 15.7      # the bridge on the plan; the water runs north-north-east
# along the water (m, 0 at the bridge), height, half its width, the rock's reach left and right, how far the rim curves forward
LINE = [
    (-300, 733, 4, 30, 30, 0), (-262, 716, 7, 40, 42, 4), (-248, 710, 8, 52, 52, 10),
    (-243, 646, 14, 60, 58, 14), (-232, 643, 14, 62, 60, 14), (-214, 638, 10, 62, 62, 14),
    (-209, 588, 16, 62, 62, 16), (-196, 585, 15, 60, 62, 16), (-172, 577, 8, 60, 62, 16), (-160, 574, 11, 60, 62, 16),
    (-155, 536, 16, 60, 62, 18), (-143, 533, 15, 58, 62, 18), (-120, 527, 8, 58, 62, 18), (-84, 517, 7.5, 50, 44, 18), (-50, 508, 9, 45, 34, 18),
    (-43, 454.5, 13, 42, 48, 18), (-34, 452.6, 15, 40, 52, 14), (-18, 452.3, 13, 35, 44, 8), (-8, 452, 9, 30, 34, 3), (6, 451.2, 8, 22, 26, 0), (17, 450, 7.5, 24, 30, 0),
    (22, 424, 10, 28, 36, 3), (30, 421, 10, 30, 40, 4), (52, 411, 8, 32, 44, 5), (66, 407, 8, 34, 46, 5), (71, 378, 11, 36, 48, 6), (84, 374, 11, 38, 48, 6), (120, 366, 8, 40, 48, 4), (150, 358, 7, 34, 44, 2), (185, 350, 6, 26, 34, 0), (215, 345, 5, 18, 24, 0)]
_a = math.radians(BEARING); F = (math.sin(_a), -math.cos(_a))
plan = lambda s, u: (HEAD[0] + F[0] * s - F[1] * u, HEAD[1] + F[1] * s + F[0] * u)      # (u: to the right as the water runs)
def along(x, z): dx, dz = x - HEAD[0], z - HEAD[1]; return dx * F[0] + dz * F[1], -dx * F[1] + dz * F[0]


def scene():
    puff = lambda along, y, n, wide, size, rise, thick=.3, drift=(6, 0), rate=.10, across=0: dict(along=along, y=y, n=n, wide=wide, size=size, rise=rise, thick=thick, drift=list(drift), rate=rate, across=across)
    return {'name': 'Stigfossen', 'at': list(way.latlon(*HEAD)), 'bearing': BEARING, 'line': [list(q) for q in LINE], 'bedM': 2.8, 'jointM': 6.5, 'deepM': 1.9, 'color': '#1b1f21', 'color2': '#363c3e', 'pool': '#16302f', 'foam': .42, 'seed': 3,
            'spray': [puff(-238, 646, 34, 30, 8, 20, .13, (12, 0), .07), puff(-203, 588, 36, 34, 8, 18, .13, (14, 0), .07), puff(-149, 536, 36, 34, 8, 18, .13, (16, 0), .07), puff(-37, 454, 44, 28, 6, 14, .15, (7, 0), .08), puff(-22, 456, 14, 26, 6, 8, .07, (12, 0), .06), puff(26, 424, 20, 20, 7, 12, .13), puff(76, 378, 20, 24, 8, 13, .13)],
            'bow': {'sun': [18.5, 351], 'along': -118, 'y': 509, 'across': -103, 'size': 330, 'from': list(way.at(17230)), 'nearM': 200, 'eyeY': 546, 'strength': .30}}
