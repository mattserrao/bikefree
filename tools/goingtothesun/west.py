"""Apgar, Lake McDonald and its lodge, the creek through the cedars, the camp at Avalanche Creek, the birch glades up to the Loop (0 to 13.8 km)."""
import json, os
import numpy as np
from . import LODGE, AVALANCHE, LOOP, way as W
from .base import near
LAND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json')))
_R = (6.5, 9, 13, 20, 28, 40, 55, 70, 90, 130)


def rel(m, side, lat):
    """How high the shaped land lies over the road there."""
    q = LAND['rel'][side][min(len(LAND['rel'][side]) - 1, max(0, round(m / 10)))]; import numpy as np; return float(np.interp(lat, _R, q))


KEEP = dict(keep=True)
def lane(a, b, w): return {'fromM': a, 'toM': b, 'widthM': w}
def board(m, k, t, *l, side='right', **o): return {'atM': m, 'kind': k, 'style': 'us', 'title': t, 'lines': list(l), 'side': side, 'front': True, **o}
def loose(a, b, lo, hi, every, sp, gap=.12, sides=None, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **({'sides': sides} if sides else {}), **o}


def apply(S, api):
    put, pinned = api['put'], api['pinned']; P = S['place']
    # ---- Apgar: the street, the boats, the way into the park
    P += [put('gs_store', 128, 'right', 21, clearM=9, **KEEP), put('gs_cottage', 186, 'right', 20, rot=-6, clearM=6, **KEEP), put('gs_cottageb', 214, 'right', 22, rot=8, clearM=6, **KEEP), put('gs_cottage', 262, 'right', 20, rot=-4, clearM=6, **KEEP), put('gs_cottageb', 66, 'right', 23, rot=6, clearM=6, **KEEP), put('gs_cottageb', 296, 'right', 24, rot=10, clearM=6, **KEEP)]
    P += [put('gs_boathouse', 214, 'left', 34, rot=0, clearM=8, **KEEP), put('gs_jetty', 176, 'left', 33, y=-.3, clearM=2, overRoad=True, **KEEP), put('gs_picnic', 118, 'left', 17, rot=20, clearM=2), put('gs_picnic', 136, 'left', 22, rot=-30, clearM=2), put('gs_picnic', 92, 'left', 25, rot=60, clearM=2), put('gs_canoe', 236, 'left', 24, rot=70, clearM=1.5, **KEEP), put('gs_canoe', 150, 'left', 35, rot=50, clearM=1.5, **KEEP)]
    P += [put('gs_coach', 160, 'left', 11.5, facing='along', rot=0, clearM=2, **KEEP), put('gs_portal', 372, 'right', 0, facing='along', rot=0, roadYM=0, overRoad=True, clearM=0, **KEEP), put('gs_panel', 336, 'right', 8.2, clearM=1.5, **KEEP)]
    S['lookouts'] += [{'atM': LODGE - 4, 'side': 'left', 'widthM': 9, 'lengthM': 74, 'style': 'gravel'}]
    # ---- the lodge, between the road and the water
    P += [put('gs_lodge', LODGE - 6, 'left', 36, clearM=22, **KEEP), put('gs_coach', LODGE - 24, 'left', 10.6, facing='along', rot=0, clearM=2, **KEEP), put('gs_coach', LODGE + 12, 'left', 10.6, facing='along', rot=0, clearM=2, **KEEP), put('gs_store', LODGE + 62, 'right', 23, clearM=9, **KEEP), put('gs_cottage', LODGE + 98, 'right', 22, rot=6, clearM=6, **KEEP), put('gs_cottageb', LODGE - 66, 'right', 24, rot=-8, clearM=6, **KEEP), put('gs_panel', LODGE + 34, 'left', 8.0, clearM=1.5, **KEEP)]
    # ---- the camp
    for m, sd, l, t in ((AVALANCHE - 12, 'right', 21, 8), (AVALANCHE + 22, 'right', 26, -20), (AVALANCHE + 52, 'right', 20, 30), (AVALANCHE - 44, 'right', 24, -12), (5290, 'right', 21, 14)): P.append(put('gs_camp', m, sd, l, rot=t, clearM=6, **KEEP))
    P += [put('gs_panel', AVALANCHE + 8, 'right', 8.2, clearM=1.5, **KEEP), put('gs_picnic', AVALANCHE + 4, 'left', 13, rot=30, clearM=2)]
    # ---- the ranger station in the great meadow: its horses behind a rail fence, a red bus stopped
    P += [put('gs_store', 10700, 'left', 23, clearM=9, **KEEP), put('gs_coach', 10672, 'left', 9.6, facing='along', rot=180, clearM=2, **KEEP), put('gs_panel', 10728, 'left', 8.4, clearM=1.5, **KEEP), put('gs_boathouse', 10610, 'right', 34, rot=90, clearM=8, **KEEP), put('gs_picnic', 10738, 'left', 16, rot=20, clearM=2)]
    P += [put('gs_jackleg', a + 6 * (k + .5), sd, 8.8, facing='along', rot=90, lean=True, clearM=.5, **KEEP) for a, b, sd in ((10430, 10820, 'right'), (10820, 11010, 'left')) for k in range(int((b - a) / 6))]
    # ---- broken rock standing in the creek itself
    for k, (la, lo, z) in enumerate(LAND['creek'][2:-2]):
        r, m, _, road = (float(v[0]) for v in W.near(np.array([la]), np.array([lo]))); P.append(put('gs_wornrock' + 'abca'[k % 4], round(m, 1), 'left', round(r + (-3.4, 2.6, 4.2, -1.8)[k % 4], 1), rot=k * 67 % 360, scale=(1.15, 1.4, .72, 1.0)[k % 4], y=(.95, .8, 1.1, .75)[k % 4], overRoad=True, clearM=0, **KEEP))
    # ---- boulders along the creek and at the foot of the slopes, one thing of size every few hundred metres
    for k, (m, sd, l, a, s) in enumerate(((860, 'right', 10, 'gs_wornrockc', 1.0), (1500, 'right', 11, 'gs_wornrockb', 1.3), (2060, 'right', 10, 'gs_wornrocka', 1.5), (2700, 'right', 11, 'gs_wornrockc', .9), (3320, 'right', 10, 'gs_wornrockb', 1.4), (5560, 'left', 15, 'gs_wornrocka', 1.6), (5900, 'left', 17, 'gs_wornrockc', .8), (6240, 'left', 16, 'gs_wornrockb', 1.3), (6560, 'left', 14, 'gs_wornrocka', 1.7), (6900, 'left', 16, 'gs_wornrockc', .8), (7480, 'left', 16, 'gs_wornrocka', 1.5), (7760, 'left', 15, 'gs_wornrockb', 1.4),
                                          (8240, 'right', 11, 'gs_wornrockc', 1.0), (8660, 'left', 13, 'gs_wornrocka', 1.8), (9180, 'right', 10, 'gs_wornrockb', 1.6), (9660, 'left', 12, 'gs_wornrockc', 1.1), (10200, 'right', 10, 'gs_wornrocka', 1.8), (10640, 'left', 14, 'gs_wornrockc', 1.2), (11020, 'right', 12, 'gs_wornrockb', 1.7), (11560, 'left', 11, 'gs_wornrockc', 1.0), (12080, 'right', 9.6, 'gs_wornrocka', 1.6), (12500, 'right', 9.8, 'gs_wornrockc', .9), (12800, 'left', 11, 'gs_wornrockb', 1.5), (13240, 'right', 9.8, 'gs_wornrockc', 1.0))): P.append(put(a, m, sd, l, rot=k * 47 % 180 - 90, scale=s, clearM=3, y=-.2, **KEEP))
    P += [put('gs_cottage', m, sd, l, rot=t, clearM=7, **KEEP) for m, sd, l, t in ((1370, 'right', 23, 10), (5080, 'right', 22, -8), (8760, 'left', 26, 12), (10780, 'left', 24, -10), (11560, 'right', 26, 8))]
    S['streams'] = [{'name': 'McDonald Creek', 'path': [q[:2] for q in LAND['creek']][::-1], 'widthM': 13, 'minRoadM': 15, 'belowRoadM': 2.6, 'bedM': .9, 'color': '#1d5552', 'bank': '#8d8578', 'riffle': .85, 'foam': .7, 'roadKeepM': 10}]
    la, lo = near(48.6269, -113.8654); b0 = W.at(2700, 150); S['burns'] = [{'name': 'The burn above Lake McDonald', 'lat': b0[0], 'lon': b0[1], 'lengthM': 900, 'widthM': 300, 'angle': 90 - W.head(2700)}]
    S['viewLanes'] += [lane(AVALANCHE - 60, AVALANCHE + 80, 34), lane(0, 520, 60), lane(LODGE - 160, LODGE + 130, 60), lane(10380, 11050, 60), lane(5540, 5780, 36), lane(6170, 6420, 36), lane(6880, 7060, 36), lane(7440, 7640, 36), lane(8420, 8900, 44), lane(7640, 8080, 40)]
    CEDAR, FIR, BIRCH = ('cedar0', 'cedar1', 'whemlock0'), ('espruce0', 'subfir0'), ('aspen0', 'aspen1')
    S['treeRows'] += [loose(560, 1160, 9, 24, 17, CEDAR, .15, 'right'), loose(1580, 2240, 9, 24, 15, CEDAR, .12, 'right'), loose(700, 2200, 10, 12.5, 150, CEDAR, .2, 'left', scale=.8), loose(3260, 4030, 9, 24, 14, CEDAR, .12, 'right'), loose(3300, 4000, 10, 12.5, 130, CEDAR, .2, 'left', scale=.8),
                      loose(4330, 5000, 8.8, 26, 11, CEDAR, .1), loose(5020, 5500, 8.8, 26, 12, CEDAR, .12, 'right'), loose(5500, 7130, 8.8, 26, 12, CEDAR, .12, 'right'), loose(7130, 7290, 36, 60, 7, CEDAR, .1, 'right'), loose(5560, 7100, 9, 11, 210, CEDAR, .2, 'left', scale=1.0), loose(7290, 7640, 8.8, 24, 12, CEDAR, .1, 'right'),
                      loose(7660, 8060, 10, 30, 16, BIRCH, .1, 'right'), loose(8080, 8420, 8.8, 24, 12, FIR, .1), loose(8430, 8890, 10, 34, 13, BIRCH, .1), loose(8900, 9490, 8.8, 24, 12, FIR, .1), loose(9500, 9770, 9, 26, 13, BIRCH + ('espruce0',), .1), loose(9780, 10370, 8.8, 24, 11, FIR, .1), loose(10400, 11040, 22, 60, 17, BIRCH, .1), loose(11060, 11410, 8.8, 24, 12, FIR, .1), loose(11430, 11710, 10, 30, 13, BIRCH, .1),
                      loose(11730, 12640, 8.8, 20, 14, FIR, .1, 'right'), loose(11730, 12640, 8.4, 12, 48, FIR, .2, 'left', scale=.9), loose(12960, 13500, 8.8, 20, 14, FIR, .1, 'right'), loose(20, 90, 14, 30, 18, BIRCH, .1, 'right'), loose(320, 520, 14, 30, 15, BIRCH, .1, 'right')]
    S['boards'] += [board(24, 'town', 'Apgar'), board(420, 'info', 'Going-to-the-Sun Road', 'Logan Pass 13 mi', 'St. Mary 20 mi'), board(LODGE - 120, 'info', 'Lake McDonald', 'Lodge'), board(AVALANCHE - 90, 'info', 'Avalanche Creek', 'Campground'), board(10610, 'info', 'Ranger Station'), board(LOOP - 190, 'info', 'The Loop')]
