"""Bâlea Cascadă: out of the last tunnel the fall stands ahead, twice as high as in life, the chalet and the cable car's house on the sill beside its lip."""
import math
from . import plan, way
from .village import adder, people


def spot(s, u): return [round(v, 7) for v in plan.ll(*plan.fall(s, u))]


def apply(S, api):
    it = adder(S); F = plan.FOOT; P = lambda s, y, wide, n, size, rise, thick=.12, drift=(8, 0): {'along': s, 'y': y, 'n': n, 'wide': wide, 'size': size, 'rise': rise, 'thick': thick, 'drift': list(drift), 'rate': .07, 'across': 0}
    S['veilWall'] = [{'at': spot(0, 0), 'bearing': plan.FALLS, 'line': plan.FALL_LINE, 'beds': 21, 'bankM': 7, 'jointM': 5, 'deepM': 1.8, 'color': '#3f403e', 'color2': '#6d6b64', 'full': .78, 'seed': 9}]
    E = lambda s, h, w: [s, h, w, w + 5, w + 5, 0]
    S['stepFalls'] = [{'name': 'Cascada Bâlea, its foot', 'at': spot(0, 0), 'bearing': plan.FALLS, 'rock': False, 'line': [E(27, F + 1.4, 30), E(33, F - .4, 30), E(42, F - 1.6, 26), E(56, F - 3.4, 17), E(74, F - 9, 10)], 'bedM': 3, 'pool': '#4d7074', 'foam': 1, 'flood': .7, 'foamM': 30, 'seed': 5, 'tuck': True,
                       'spray': [P(16, plan.TOP - 60, 34, 8, 8, 9, .08), P(34, F + 2, 84, 34, 15, 28, .13, (14, 0))], 'bow': {'sun': [34, 214], 'along': 60, 'y': F + 40, 'across': 20, 'size': 330, 'from': list(way.at(22900, 0)), 'nearM': 900, 'strength': .5, 'footY': F - 10}}]
    # the small falls by the road
    for k, (m0, sd, w) in enumerate(plan.SPOUTS):
        s = 1 if sd == 'right' else -1; g = lambda l: min(way.ground(*way.at(m0 + q, s * l)) for q in (-w * .5, 0, w * .5)); top = next((l for l in (15.5 + .5 * i for i in range(16)) if g(l + 1) - g(l) < 1.3), 19.); base = way.h(m0) - .75; h = g(top) + .7; p, q = plan.xy(*way.at(m0, s * top)), plan.xy(*way.at(m0, s * 5)); bear = math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) % 360; mid = base + (h - base) * .45; low = 11.6
        L = [[-7, max(g(top + 7) + .5, h + .5), w * .45], [-3, max(g(top + 3) + .5, h + .25), w * .55], [-.4, h, w * .62], [(top - low) * .55, mid, w * .88], [top - low, base - .5, w * 1.2]]; place = {'at': [round(v, 6) for v in way.at(m0, s * top)], 'bearing': round(bear, 1)}
        S['veilWall'].append({**place, 'line': [[round(float(v), 2) for v in r] for r in L], 'beds': 13, 'bankM': 15, 'jointM': 5.5, 'deepM': 2.2, 'color': '#474846', 'color2': '#77756d', 'fine': 5, 'seed': 21 + k})
        S['stepFalls'].append({'name': f'Izvor {k + 1}', **place, 'rock': False, 'line': [[round(float(v), 2) for v in (top - low + d, base + y, w * j, w * j + 1.6, w * j + 1.6, 0)] for d, y, j in ((-1.2, .25, 1.0), (.6, .18, 1.0), (1.8, .1, .9), (3.0, .0, .7), (4.0, -.3, .5))], 'pool': '#456a6c', 'foam': 1, 'foamM': 12, 'seed': 3, 'tuck': True, 'spray': [{'along': round(top - low + 1, 1), 'y': round(base + 1, 1), 'n': 7, 'wide': w * 2, 'size': 2.6, 'rise': 3, 'thick': .1, 'drift': [2, 0], 'rate': .1, 'across': 0}]})
        [it('tf_stanca0', m0 + e, sd, l, rot=77 * j, scale=.9, up=-.2) for j, (e, l) in enumerate(((-w - 2.5, 9.4), (w + 2.2, 9.8), (w + 4, 11)))]
    S['viewLanes'] = S.get('viewLanes', []) + [{'lat': way.at(m0, 14 * (1 if sd == 'right' else -1))[0], 'lon': way.at(m0, 14 * (1 if sd == 'right' else -1))[1], 'widthM': 22} for m0, sd, _ in plan.SPOUTS]
    a, b = plan.CHALET; m = (a + b) / 2
    it('tf_cabana', a + 26, 'right', 20, y=round(way.h(a + 26) - .5, 2)); it('tf_statie', b - 22, 'right', 21, y=round(way.h(b - 22) - .5, 2))
    [it('sv_tisch', a + 12 + 5 * i, 'right', 13 + 2.4 * (i % 2), rot=30 * i) for i in range(7)]; [it('sv_kuebel', q, 'right', 8.6) for q in range(a + 8, b - 4, 12)]; it('tf_taraba', a - 14, 'left', 9.5); it('tf_taraba', a - 4, 'left', 10)
    people(S, (a + 28, 'right', [10, 16], 28, 14, 'talk', 'around'), (b - 24, 'right', [8, 13], 16, 9, 'mixed', 'road'))
    # the place to stand and look: a terrace on the hill's side, a rail on the other
    [it('tf_scara', q, 'right', 5.6, foot=False) for q in range(plan.TERRACE[0] - 60, plan.TERRACE[1] + 200, 4)]; [it('sv_fernrohr', q, 'left', 5.6, rot=180) for q in (22912, 22990)]
