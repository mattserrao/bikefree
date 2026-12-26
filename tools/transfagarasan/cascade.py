"""Bâlea Cascadă: out of the last tunnel the fall stands ahead, twice as high as in life, the chalet and the cable car's house on the sill beside its lip."""
from . import plan, way
from .village import adder, people


def spot(s, u): return [round(v, 7) for v in plan.ll(*plan.fall(s, u))]


def apply(S, api):
    it = adder(S); F = plan.FOOT; P = lambda s, y, wide, n, size, rise, thick=.12, drift=(8, 0): {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': list(drift), 'rate': .07, 'across': 0}
    S['veilWall'] = [{'at': spot(0, 0), 'bearing': plan.FALLS, 'line': plan.FALL_LINE, 'beds': 21, 'bankM': 46, 'jointM': 5, 'deepM': 1.8, 'color': '#3f403e', 'color2': '#6d6b64', 'full': .78, 'seed': 9}]
    E = lambda s, h, w: [s, h, w, w + 5, w + 5, 0]
    S['stepFalls'] = [{'name': 'Cascada Bâlea, its foot', 'at': spot(0, 0), 'bearing': plan.FALLS, 'rock': False, 'line': [E(27, F + 1.4, 27), E(33, F - .4, 27), E(42, F - 1.6, 24), E(56, F - 3.4, 17), E(74, F - 9, 10)], 'bedM': 3, 'pool': '#4d7074', 'foam': 1, 'flood': .7, 'foamM': 30, 'seed': 5, 'tuck': True,
                       'spray': [P(16, plan.TOP - 60, 34, 8, 8, 9, .08), P(34, F + 2, 60, 26, 13, 24, .13, (14, 0))], 'bow': {'sun': [34, 214], 'along': 60, 'y': F + 40, 'across': 20, 'size': 330, 'from': list(way.at(22900, 0)), 'nearM': 900, 'strength': .5, 'footY': F - 10}}]
    a, b = plan.CHALET; m = (a + b) / 2
    it('tf_cabana', a + 26, 'right', 20, y=round(way.h(a + 26) - .5, 2)); it('tf_statie', b - 22, 'right', 21, y=round(way.h(b - 22) - .5, 2))
    [it('sv_tisch', a + 12 + 5 * i, 'right', 13 + 2.4 * (i % 2), rot=30 * i) for i in range(7)]; [it('sv_kuebel', q, 'right', 8.6) for q in range(a + 8, b - 4, 12)]; it('tf_taraba', a - 14, 'left', 9.5); it('tf_taraba', a - 4, 'left', 10)
    people(S, (a + 28, 'right', [10, 16], 28, 14, 'talk', 'around'), (b - 24, 'right', [8, 13], 16, 9, 'mixed', 'road'))
    # the place to stand and look: a terrace on the hill's side, a rail on the other
    [it('tf_scara', q, 'right', 5.6, foot=False) for q in range(plan.TERRACE[0] - 60, plan.TERRACE[1] + 200, 4)]; [it('sv_fernrohr', q, 'left', 5.6, rot=180) for q in (22912, 22990)]
