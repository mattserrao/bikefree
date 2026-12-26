"""Bâlea Lac: the tarn beside the last two hundred metres, its lodge on a tongue of land, the peaks standing over it; at the line the eye turns to them."""
from . import plan, way
from .village import adder, kit, people


def apply(S, api):
    it = adder(S); T = kit(S); c = plan.ll(*plan.LAKE); S['stillLake'] = {'lat': c[0], 'lon': c[1], 'fromM': 30410, 'toM': way.END, 'easeM': 40, 'ripple': .8}
    x, y = plan.ISLE[:2]; la, lo = plan.ll(x, y); r = way.row(way.END); yaw = 0
    import math
    e = way.XY[-1]; face = math.degrees(math.atan2(e[0] - x, e[1] - y)); T.append({'asset': 'tf_lac', 'atM': way.END - 5, 'side': 'right', 'lat': 100, 'll': [la, lo], 'yaw': round(-face, 1), 'y': round(plan.LEVEL + 1.9, 2)})
    it('tf_salvamont', 30505, 'left', 17); it('tf_taraba', 30478, 'left', 11); [it('tf_taraba', m, 'left', 10.5) for m in (30540, 30551, 30562)]; [it('sv_tisch', 30576 + 5 * i, 'left', 11 + 2.4 * (i % 2), rot=25 * i) for i in range(6)]; [it('sv_wimpel', m, 'left', 9.4) for m in (30490, 30530, 30570, 30610)]
    [it(f'tf_stanca{k % 3}', m, 'right', l, rot=47 * k, scale=.6 + .08 * (k % 4), up=-.35) for k, (m, l) in enumerate(((30466, 22), (30492, 25), (30520, 21), (30548, 26), (30572, 22), (30604, 24), (30628, 21)))]
    people(S, (30500, 'left', [8, 13], 14, 8, 'talk', 'around'), (30590, 'left', [9, 14], 24, 14, 'talk', 'around'))
    [it('tf_taraba', m, 'right', 9.5) for m in (30312, 30323, 30334)]; it('tf_salvamont', 30366, 'right', 15); [it('sv_tisch', 30344 + 5 * (i // 2), 'right', 9 + 4 * (i % 2), rot=33 * i) for i in range(4)]; people(S, (30326, 'right', [6, 8], 18, 8, 'mixed', 'road'), (30350, 'right', [8, 14], 10, 6, 'talk', 'around'))
    S['paving'] = [{'fromM': 30470, 'toM': way.END, 'reachM': 12, 'color': '#8f8b84', 'pattern': 'plain', 'mesh': False, 'town': False}]
    S['finishView'] = {'coastM': 24, 'brakeMps2': 3.4, 'side': 'right', 'bearingDeg': 172, 'pushM': 8, 'liftM': 9, 'pitchDeg': 3, 'arcM': 8, 'arcUpM': 4, 'wideDeg': 10, 'clearM': 200}
