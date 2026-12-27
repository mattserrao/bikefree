"""Who is about on a day of wind: the autumn muster, a great mob of merinos met on the terrace and a smaller one in the tussock, with riders, dogs and people on foot; a gold panner, paragliders, people at the lookouts; the crowd of the last kilometre; the finish."""
import math
from britain import walls
from . import plan as P, way


def apply(S, api):
    END, FIN = api['END'], api['FIN']; T = walls.kit(S); it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': sd, 'lat': lat, **o})
    WOOL = ['sheepMerino', 'sheepMerinoPale', 'sheepMerinoDust', 'sheepMerino', 'sheepMerinoRam']
    (a, b, h), (c, d, k) = P.MUSTER['terrace'], P.MUSTER['tussock']
    S['cattleDrove'] = [{'fromM': a, 'toM': b, 'headM': h, 'gapM': 2.3, 'pace': .15, 'side': 'left', 'lat': 4.7, 'kind': WOOL, 'count': 150, 'abreast': 5, 'wideM': 5.8, 'closeM': .92, 'roomM': 46, 'scale': 1.04, 'dogs': 4, 'with': [{'kind': 'musterBay', 'back': 74, 'lat': 6.2}, {'kind': 'musterGrey', 'back': 80, 'lat': 3.9}, {'kind': 'musterChestnut', 'back': 30, 'lat': 10.4}]},
                        {'fromM': c, 'toM': d, 'headM': k, 'gapM': 2.3, 'pace': .15, 'side': 'right', 'lat': 4.8, 'kind': WOOL, 'count': 60, 'abreast': 4, 'wideM': 5.4, 'closeM': .9, 'roomM': 40, 'scale': 1.04, 'dogs': 2, 'with': [{'kind': 'musterChestnut', 'back': 41, 'lat': 5.2}]}]
    it('cr_musterwoman', 10500, 'left', 9.6, rot=20, scale=1.08); it('cr_musterer', 10438, 'left', 8.8, rot=-20, scale=1.08); it('cr_musterwoman', 12118, 'right', 8.4, rot=10, scale=1.08)
    # gliders over the basin, below the lookout of the Zig Zag
    glide = lambda m, side, l, n, alt, r: {'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders over the basin', 'center': {'atM': m, 'side': side, 'lateralM': l}, 'count': n, 'alt': alt, 'r': r, 'spread': 60, 'speed': 8, 'bank': .26, 'bob': 12, 'scale': 1.6}
    S['life']['movers'] = [glide(8040, 1, 330, 3, [-30, 45], [90, 150])]; S['life'].update(eagles=4, ravens=2)
    Q = lambda m, sd, l0, l1, n, pose, face, **o: {'atM': m, 'side': sd, 'lat': [l0, l1], 'alongM': o.pop('along', 8), 'count': n, 'pose': pose, 'face': face, 'kids': .1, 'look': {'shorts': .1, 'packs': .5, 'caps': .3, 'kids': .1}, **o}
    S['roadsidePeople'] = [Q(330, 'right', 5.6, 8.5, 6, 'talk', 'around', along=10), Q(395, 'left', 5.6, 8, 5, 'mixed', 'road', along=12), Q(560, 'right', 6, 9, 5, 'talk', 'around'), Q(760, 'left', 6, 9, 5, 'mixed', 'road', along=10), Q(8024, 'right', 9, 14, 7, 'talk', 'away', roadYM=.12, along=16), Q(13230, 'right', 9, 14, 6, 'talk', 'away', roadYM=.12, along=14), Q(14526, 'right', 11, 17, 9, 'talk', 'away', roadYM=.12, along=24), Q(9894, 'left', 13, 16, 4, 'talk', 'around')]
    S['visitors'] = {'spots': []}
    # ---- the race: people only where it matters
    C = [q for q in S['raceDay']['crowd'] if q.get('name') not in ('The Zig Zag', 'The Zig Zag lookout', 'The last wall')]; look = [q for q in S['raceDay']['crowd'] if q.get('name') == 'The Zig Zag lookout']; C = [q for q in C if q.get('name') != 'Crown Range']; S['raceDay']['crowd'] = C + [{'fromM': u, 'toM': v, 'perM': p, 'rows': r, 'flags': .1, 'orange': .12, 'cheer': .93, 'name': 'Crown Range'} for u, v, p, r in ((15310, 15360, .6, 2), (15480, 15520, .5, 2), (15630, 15700, .6, 2), (15800, 15930, .9, 2))]; S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': 15790, 'toM': 16100}]; S['place'] = [q for q in S['place'] if q['asset'] != 'nz_saddle']
    S['raceDay']['kom'] = [{**q, 'arch': False} for q in S['raceDay']['kom']]; S['raceDay']['paint'] = [q for q in S['raceDay']['paint'] if not 14500 < q['fromM'] < 15000]
    # ---- the finish: the camera rises behind the rider and looks back over the line and the road he came by, out to the lake in the basin and The Remarkables
    S['finishView'] = {**S['finishView'], 'coastM': 20, 'bearingDeg': 257, 'side': 'left', 'pushM': -68, 'liftM': 46, 'pitchDeg': -10, 'arcM': 8, 'arcUpM': 4}; S['water'] = {**S.get('water', {}), 'lakeReachM': 12500}
    S['preview'] = {'positionM': 13560, 'camera': 'chase'}
