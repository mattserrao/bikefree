"""The animals: the three great moments (a stampede along the long wall, giraffes across the road before the gorge, zebra on the road), herds near the road, warthogs that run, vultures off the walls."""
from . import way


def apply(S, api):
    spot = lambda m, side, lat, kind, n, spread, scale=1.15, walk=.15, **o: {'atM': m, 'side': side, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': spread, 'walk': walk, 'scale': scale, **o}
    S['stampede'] = [{'fromM': 5230, 'toM': 6420, 'side': 'right', 'kind': ['plainszebra'], 'count': 46, 'lat': 8.5, 'wideM': 12, 'longM': 50, 'awayM': 130, 'dust': '#b98a63', 'scale': 1.12}]
    S['herdCrossing'] = [
        {'atM': 2790, 'from': 'left', 'kind': 'plainszebra', 'count': 15, 'fromLat': 14, 'toLat': 13, 'leadM': 210, 'clearM': 18, 'fileM': 34, 'slantM': 8, 'scale': 1.15},
        {'atM': 7930, 'from': 'right', 'kind': 'giraffe', 'count': 7, 'fromLat': 15, 'toLat': 17, 'leadM': 250, 'clearM': 27, 'fileM': 44, 'slantM': 10, 'scale': 1.12},
        {'atM': 16900, 'from': 'right', 'kind': 'gazelle', 'count': 18, 'fromLat': 13, 'toLat': 16, 'leadM': 190, 'clearM': 22, 'fileM': 26, 'slantM': 10, 'scale': 1.2},
        {'atM': 20060, 'from': 'left', 'kind': 'buffalo', 'count': 12, 'fromLat': 15, 'toLat': 16, 'leadM': 240, 'clearM': 26, 'fileM': 30, 'slantM': 8, 'scale': 1.25}]
    S['herdRun'] = [
        {'fromM': 3480, 'toM': 3960, 'side': 'right', 'lat': 15, 'outLat': 75, 'kind': 'gazelle', 'count': 14, 'leadM': 18, 'spreadM': 11, 'scale': 1.25},
        {'fromM': 9720, 'toM': 10040, 'side': 'right', 'lat': 10, 'outLat': 55, 'kind': 'warthog', 'count': 6, 'leadM': 15, 'spreadM': 6, 'scale': 1.7},
        {'fromM': 17900, 'toM': 18320, 'side': 'left', 'lat': 14, 'outLat': 70, 'kind': 'plainszebra', 'count': 9, 'leadM': 20, 'spreadM': 9, 'scale': 1.15}]
    S['herdSpots'] = [
        spot(905, 'left', 24, 'gazelle', 8, 9, 1.25), spot(2300, 'left', 17, 'plainszebra', 9, 8), spot(2445, 'right', 24, 'giraffe', 3, 9, 1.1, .05), spot(3185, 'left', 22, 'giraffe', 4, 10, 1.1, .05), spot(4140, 'right', 17, 'plainszebra', 10, 9), spot(4560, 'right', 24, 'gazelle', 9, 9, 1.25), spot(4930, 'left', 20, 'giraffe', 2, 6, 1.1, .0),
        spot(8640, 'left', 22, 'giraffe', 3, 8, 1.1, .05), spot(9180, 'right', 16, 'plainszebra', 7, 8), spot(10172, 'left', 25, 'buffalo', 9, 7, 1.25, .05), spot(10196, 'left', 16, 'buffalo', 4, 4, 1.25, .0), spot(11280, 'right', 17, 'plainszebra', 7, 8), spot(11560, 'left', 19, 'plainszebra', 8, 9),
        spot(14720, 'left', 20, 'plainszebra', 9, 9), spot(15240, 'right', 24, 'giraffe', 3, 9, 1.1, .05), spot(15760, 'left', 17, 'warthog', 5, 4, 1.7), spot(16420, 'left', 22, 'buffalo', 8, 9, 1.25, .1), spot(17760, 'right', 20, 'gazelle', 10, 10, 1.25),
        spot(19030, 'right', 21, 'plainszebra', 8, 7), spot(19092, 'right', 32, 'giraffe', 5, 7, 1.12, .0), spot(19060, 'right', 44, 'buffalo', 6, 7, 1.25, .05), spot(20620, 'right', 18, 'plainszebra', 8, 8), spot(21420, 'right', 18, 'gazelle', 9, 9, 1.25), spot(21930, 'right', 22, 'giraffe', 3, 8, 1.12, .0)]
    M = S.setdefault('life', {}).setdefault('movers', [])
    for m, lat, up, n in ((1500, 60, 74, 4), (6700, 58, 92, 5), (7700, -78, 96, 4), (14300, 60, 46, 3), (688, 50, 66, 3)): la, lo = way.at(m, lat); M.append({'kind': 'gliders', 'kit': 'mv_condor', 'label': 'vultures', 'center': [la, lo], 'altAbs': round(way.ele(m) + up), 'count': n, 'alt': [-8, 14], 'r': [22, 46], 'spread': 16, 'speed': 9, 'bob': 6, 'bank': .3, 'scale': 1.3, 'when': 'day'})
