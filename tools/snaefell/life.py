"""Who is about: the Isle of Man's own brown sheep with four horns, a flock that crosses the road, a shepherd and his dog, people at the few places where there is something to see."""
import random
from britain import walls
from . import way


def apply(S, api):
    T = walls.kit(S); R = random.Random(12); it = lambda asset, m, sd, lat, **o: T.append({'asset': asset, 'atM': m, 'side': sd, 'lat': lat, **o})
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': k, 'count': n, 'spreadM': sp, 'walk': .3, 'scale': 1.25} for m, sd, l, k, n, sp in (
        (3240, 'right', 17, 'sheep', 9, 15), (3820, 'left', 15, 'sheep', 8, 13), (4420, 'right', 16, 'loaghtan', 9, 14), (5080, 'left', 14, 'loaghtan', 9, 13), (6120, 'left', 13, 'loaghtan', 7, 10), (6700, 'right', 13, 'loaghtan', 6, 10), (7400, 'right', 15, 'loaghtan', 10, 15), (8180, 'left', 13, 'loaghtan', 8, 11), (8620, 'right', 11, 'loaghtan', 7, 10), (9040, 'left', 12, 'loaghtan', 7, 11),
        (10240, 'right', 12, 'loaghtan', 8, 12), (11960, 'right', 12, 'loaghtan', 8, 12), (12780, 'left', 12, 'loaghtan', 7, 11), (13760, 'right', 15, 'loaghtan', 10, 15), (14160, 'left', 12, 'loaghtan', 7, 11), (15300, 'right', 13, 'loaghtan', 8, 12), (16100, 'left', 13, 'loaghtan', 7, 11), (16760, 'right', 18, 'sheep', 10, 16), (17480, 'left', 18, 'sheep', 9, 15), (18160, 'left', 17, 'sheep', 8, 13), (19160, 'right', 20, 'sheep', 9, 15))]
    S['herdCrossing'] = [{'atM': 5640, 'from': 'right', 'kind': 'loaghtan', 'count': 26, 'fromLat': 16, 'toLat': 20, 'leadM': 150, 'clearM': 46, 'scale': 1.25}]
    it('br_shepherd', 5622, 'left', 6.6, rot=20, scale=1.15); it('br_shepherdess', 5668, 'right', 7.4, rot=-20, scale=1.15); it('br_walkers', 4980, 'right', 4.5, face='along'); it('br_walkers', 12180, 'left', 4.6, face='along', rot=180); it('br_walkers', 15860, 'left', 4.6, face='along')
    Q = lambda m, sd, l0, l1, n, pose, face, along=6, **o: {'atM': m, 'side': sd, 'lat': [l0, l1], 'alongM': along, 'count': n, 'pose': pose, 'face': face, 'kids': .1, 'look': {'shorts': .15, 'packs': .4, 'caps': .5, 'kids': .1}, **o}
    S['roadsidePeople'] = [Q(8042, 'left', 9.5, 13, 5, 'talk', 'around'), Q(11440, 'left', 18.2, 19.6, 10, 'talk', 'around', along=16), Q(12676, 'left', 5.4, 8, 9, 'cheer', 'road', along=12), Q(12968, 'left', 5.4, 7.8, 6, 'cheer', 'road', along=9), Q(17206, 'right', 15, 16, 14, 'talk', 'around', along=40), Q(17206, 'left', 9.2, 11.5, 10, 'talk', 'around', along=20), Q(17206, 'right', 22.5, 25.5, 12, 'talk', 'around', along=26)]
    S['roadsidePeople'] += [Q(m, sd, 4.4, 5.3, n, 'talk', 'around', roadYM=.17) for m, sd, n in ((20140, 'right', 4), (20235, 'left', 3), (20330, 'right', 5), (20440, 'left', 4), (20530, 'right', 3), (20620, 'left', 5), (20700, 'right', 3), (20800, 'left', 3), (20900, 'right', 4))]
    S['groundFlocks'] = [{'atM': 6420, 'side': 'right', 'lat': 14, 'count': 26, 'spreadM': 10}, {'atM': 13880, 'side': 'left', 'lat': 13, 'count': 30, 'spreadM': 11}, {'atM': 18100, 'side': 'right', 'lat': 18, 'count': 30, 'spreadM': 12}]
    S['company'] = 4; S['life'].update(ravens=5, eagles=0, gulls=8)
