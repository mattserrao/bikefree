"""St. Mary (32 to 32.9 km): round the foot of the lake past the last cabins, then straight down its shore: every peak of the ride stands across the water."""
from . import FOOT, FINISH, way as W
from .west import lane, board, loose, KEEP


def apply(S, api):
    put, R, MT, FIN, END = (api[k] for k in ('put', 'R', 'MT', 'FIN', 'END')); P = S['place']
    P += [put('gs_cottage', 32030, 'left', 22, rot=6, clearM=6, **KEEP), put('gs_store', 32090, 'left', 24, clearM=9, **KEEP), put('gs_cottageb', 32170, 'left', 22, rot=-8, clearM=6, **KEEP), put('gs_cottage', 32214, 'left', 23, rot=8, clearM=6, **KEEP), put('gs_cottageb', 32300, 'left', 24, rot=-4, clearM=6, **KEEP), put('gs_cottage', 32390, 'left', 23, rot=6, clearM=6, **KEEP), put('gs_cottageb', 32560, 'left', 26, rot=0, clearM=6, **KEEP)]
    P += [put('gs_portal', 32440, 'right', 0, facing='along', rot=0, roadYM=0, overRoad=True, clearM=0, **KEEP), put('gs_jetty', FIN - 150, 'right', 21, y=-.4, clearM=2, overRoad=True, **KEEP), put('gs_canoe', FIN - 176, 'right', 13, rot=60, clearM=1.5, **KEEP), put('gs_canoe', FIN - 128, 'right', 13.5, rot=40, clearM=1.5, **KEEP), put('gs_coach', 32500, 'left', 9.6, facing='along', rot=180, clearM=2, **KEEP)]
    P += [put('gs_jackleg', 32600 + 6 * k, 'left', 13, facing='along', rot=90, lean=True, clearM=.5, **KEEP) for k in range(30)]
    BIRCH = ('aspen0', 'aspen1'); S['treeRows'] += [loose(32000, 32900, 30, 80, 15, BIRCH, .1, 'left'), loose(32480, 32930, 34, 190, 5, BIRCH + ('lodgepole0', 'espruce0'), .1, 'left')]
    S['viewLanes'] += [lane(32000, END, 46), {'lat': W.at(FIN + 40, 60)[0], 'lon': W.at(FIN + 40, 60)[1], 'widthM': 160}]
    S['finishView'].update(bearingDeg=211, side='left', liftM=10, pushM=-10, pitchDeg=3, viewDeg=70, holdS=5, wideDeg=4)
    S['boards'] += [board(32010, 'town', 'St. Mary')]
