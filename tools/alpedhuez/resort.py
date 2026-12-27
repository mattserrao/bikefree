"""The top: a ski village in timber and stone where white blocks stood, the cable car's station, barriers and people to the line, and the camera that flies out over the edge to look down on the bends."""
from . import plan, way
from .base import adder, crowd, houses, kit, people


def apply(S, api):
    it = adder(S); T = kit(S); O = S['oldTown']; H = ['chalet', 'hotelalp', 'chalet', 'dauphine', 'chalet', 'hotelalp']; base = {'roadM': 3.5, 'walkM': 2.8, 'slabs': False, 'houses': H}
    O['stretches'] = [q for q in O['stretches'] if q['fromM'] < 125950] + [{'fromM': 125990, 'toM': 126470, **base}, {'fromM': 126560, 'toM': 126730, **base}]; S['paving'] = [q for q in S['paving'] if q['fromM'] < 125950] + [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#a59b8a', 'pattern': 'slab'} for a, b, r in ((125990, 126470, 12), (126470, 126560, 12), (126560, 126730, 12), (126730, 126950, 14))]
    O['strings'] = [q for q in O['strings'] if q[0] < 125950] + [[126010, 126450, 26], [126580, 126715, 26]]
    for la, lo, k, face in houses()['chalets']: T.append({'asset': f'ah_chalet{k}', 'atM': 126000, 'll': [la, lo], 'yaw': round(-face, 1)})
    [it(f'ah_chalet{k}', m, sd, 16) for m, sd, k in ((126768, 'right', 0), (126800, 'left', 1), (126838, 'right', 2), (126874, 'left', 0), (126908, 'right', 1))]; it('ah_gare', 126515, 'right', 22)
    crowd(S, 125150, 125418, .7, 3, name="L'Alpe d'Huez"); crowd(S, 125510, 125930, .42, 2); crowd(S, 125990, 126470, .7, 2); crowd(S, 126475, 126961, 1.1, 3, name='The finish'); S['raceDay']['barriers'] += [{'fromM': 125150, 'toM': 125410}, {'fromM': 125510, 'toM': 125930}, {'fromM': 125990, 'toM': 127020}]
    [it(f'rc_flag{i % 4}', m, sd, 8.6) for i, (m, sd) in enumerate((m, sd) for m in range(126760, 126950, 38) for sd in ('left', 'right'))]
    S['finishView'] = {'coastM': 26, 'brakeMps2': 3.4, 'side': 'left', 'bearingDeg': 227, 'pushDeg': 226, 'pushM': 760, 'liftM': 70, 'pitchDeg': -21, 'wideDeg': 4, 'swingS': 7, 'holdS': 6}; S['roadStub'] = {'lengthM': 4, 'markings': 'it'}
    S['herdSpots'] += [{'atM': m, 'side': 'left' if way.uphill(m) == 'right' else 'right', 'lat': l, 'kind': ['cow'], 'count': 10, 'spreadM': 24, 'walk': .15, 'scale': 1.1} for m, l in ((124900, 46), (125040, 30))]
