"""Who is about: a crowd in Vilaflor, at the mouth of the cleft, under Roque Cinchado and on the square at the finish; people at every look-out, by the old pine, at the hut; boards that face the rider."""
from . import way as W
CROWD = {'perM': .5, 'rows': 2, 'flags': .1, 'orange': .12, 'cheer': .88}


def apply(S, api):
    FIN, END = api['FIN'], api['END']; c = lambda a, b, name, **o: {'fromM': a, 'toM': b, **CROWD, 'name': name, **o}; D = S['raceDay']
    D['crowd'] = [c(0, 200, 'Vilaflor', perM=.6), c(14700, 14790, 'Boca Tauce', perM=.4, rows=1, sides='right'), c(21500, 21640, 'Roques de García', perM=.55, sides='right'), c(FIN - 122, END, 'El teleférico', perM=1.1, rows=3)]
    D['barriers'] = [{'fromM': 0, 'toM': 200}, {'fromM': FIN - 180, 'toM': END}]; D['bankM'] = 1.2; D['kom'] = [{'atM': 12000, 'title': 'El Retamar'}]; D['tentSide'] = 'right'
    D['paint'] = [{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b in ((0, 200), (14700, 14790), (21500, 21640), (FIN - 122, FIN - 6))]
    D['floors'] = S.pop('_floors')
    keep = {'Boca Tauce': 14290, 'Roques de García': 21130, 'Parque Nacional': 8960}
    for b in S['boards']: b['front'] = True; b['atM'] = keep.get(b['title'], b['atM'])
    S['boards'] = [b for b in S['boards'] if b['kind'] != 'col']
    P = lambda m, sd, l, n, a, p, f, **o: {'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f, **o}
    FL = -.10      # (a look-out's floor, from the road's height)
    S['roadsidePeople'] = [P(66, 'right', [13, 27], 30, 24, 'mixed', 'around', kids=.2, roadYM=.02), P(300, 'left', [6.2, 7.4], 14, 5, 'talk', 'around', roadYM=.145), P(392, 'right', [6.2, 7.4], 14, 5, 'cheer', 'road', roadYM=.145), P(1186, 'right', [8.9, 11], 22, 8, 'photo', 'around', kids=.2), P(3300, 'left', [9, 12], 14, 5, 'talk', 'around'),
        P(4990, 'left', [14, 17], 9, 7, 'photo', 'away', roadYM=FL), P(6892, 'right', [8, 11], 12, 5, 'talk', 'around'), P(8612, 'left', [14, 17], 9, 8, 'photo', 'away', roadYM=FL), P(8628, 'left', [14, 17], 9, 6, 'photo', 'away', roadYM=FL), P(10800, 'left', [14, 17], 9, 5, 'photo', 'away', roadYM=FL),
        P(12410, 'right', [8, 10], 12, 4, 'talk', 'around'), P(16270, 'left', [6.2, 8], 12, 5, 'photo', 'away'), P(19120, 'left', [7, 10], 16, 8, 'photo', 'away', kids=.2), P(21452, 'left', [15, 24], 20, 9, 'photo', 'around', kids=.2), P(24990, 'right', [10, 15.5], 26, 14, 'talk', 'around', roadYM=.145), P(25040, 'left', [15, 21], 24, 12, 'mixed', 'around', kids=.2, roadYM=-.1)]
    S['company'] = 4; S['life'].update(ravens=0, eagles=2)
    P_ = S['place']; car = lambda m, sd, l, a='it_utilitaria', r=90: P_.append({'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'rot': r})
    S['homes']['map'] = True
