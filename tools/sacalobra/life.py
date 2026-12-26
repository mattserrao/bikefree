"""What lives and moves: sixty goats that come down the wall of the gap and run ahead of the rider, paragliders over the bends, more goats on the rock, people at the bar and the look-outs."""
import json, os
from . import build as B, land, way as W
HERE = os.path.dirname(os.path.abspath(__file__)); G = land.GAP


def apply(S, api):
    END, FIN, NUS = api['END'], api['FIN'], api['NUS']
    S['wallGoats'] = [{'fromM': G - 128, 'overM': 40, 'toM': G + 330, 'paths': json.load(open(os.path.join(HERE, 'goats.json'))), 'kind': ['goatBrown', 'goatWhite', 'goatBrown'], 'leadM': 17, 'longM': 40, 'out': [-9, 5], 'dropM': 25, 'scale': 1.25}]
    glide = lambda m, side, l, n, alt, r, big: {'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders over the bends', 'center': {'atM': m, 'side': side, 'lateralM': l}, 'count': n, 'alt': alt, 'r': r, 'spread': 70, 'speed': 8, 'bank': .26, 'bob': 14, 'scale': big, 'when': 'day'}
    S['life'].setdefault('movers', []).extend([glide(7420, 1, 60, 5, [70, 150], [70, 170], 1.7), glide(6300, -1, 130, 4, [90, 190], [80, 200], 1.7)])
    S['life'].update(eagles=4, ravens=6)
    S['herdSpots'] = [{'atM': m, 'side': B.hill(m), 'lat': l, 'kind': k, 'count': n, 'spreadM': 7} for m, l, k, n in ((3320, 15, 'goatBrown', 6), (5640, 13, 'goatWhite', 7), (7330, 14, 'goatBrown', 7), (8560, 13, 'goatBrown', 6))]
    P = lambda m, side, lat, n, pose, along=8, **o: {'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, **o}
    S['roadsidePeople'] = [P(57, 'left', 9.6, 9, 'mixed', 14), P(1574, B.hill(1574), 8.6, 7, 'mixed', 12), P(2688, 'left', 9.5, 5, 'talk', 10), P(9576, 'left', 9.4, 8, 'mixed', 13), P(6950, 'left', 8, 4, 'cheer', 8), P(3936, B.hill(3936), 9, 3, 'talk', 6)]
    c = lambda a, b, per, rows, sd, name, cheer=.9: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .1, 'orange': .1, 'cheer': cheer, 'name': name, **({'sides': sd} if sd else {}), 'bankM': .3}
    S['raceDay']['crowd'] = [c(0, 46, .7, 2, None, 'Port de sa Calobra'), c(48, 158, .4, 1, 'left', 'Port de sa Calobra'), c(7985, 8045, .5, 1, 'left', 'Sa Volta Llarga'), c(9398, 9474, .55, 1, 'right', 'Nus de sa Corbata'), c(9540, 9640, .5, 1, 'left', 'Nus de sa Corbata'), c(9790, 9880, .6, 2, None, 'Últimes corbes'), c(9882, END, 1.1, 3, None, 'Coll dels Reis')]
    S['raceDay']['paint'] = [{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b in ((60, 200), (8180, 8330), (9560, 9680), (9800, FIN - 10))]
