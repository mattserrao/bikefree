"""Who is about on a fine October morning: riders' families at the start and the finish, a few people at the overlooks, a string band on a cabin porch, hikers on the boardwalk, a hang glider off the cliffs, hawks over the viaduct."""
from . import CONE, GREEN, PILOT, WILSON, ROUGH, YONA, BOATS, LINN


def folk(m, side, lat, n, pose='mixed', along=5, **o):      # (on an overlook they stand on its paving, 10 cm over the road's height there)
    if o.get('face') == 'away' or m in (ROUGH, YONA): o.setdefault('roadYM', .1)
    return {'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, **o}


def apply(S, api):
    put, END, FIN, BR, R = (api[k] for k in ('put', 'END', 'FIN', 'BR', 'R')); P = S['place']
    S['roadsidePeople'] = [folk(250, 'left', [10, 12.5], 9, face='away', along=26), folk(2900, 'right', [8, 10], 4), folk(CONE, 'left', [9, 11.5], 6, face='away', along=18), folk(5700, 'left', [12, 15], 4, 'cheer'), folk(13560, 'right', [11.6, 13.0], 5, 'talk', along=2.6, face='road', roadYM=.42), folk(BOATS + 40, 'left', [8, 10], 5, face='away', along=14), folk(GREEN, 'left', [9, 11.5], 5, face='away', along=20), folk(PILOT, 'left', [8, 10.5], 3, face='away', along=12),
                           folk(WILSON, 'left', [9, 11.5], 6, face='away', along=18), folk(ROUGH, 'right', [8, 11], 5, along=16), folk(20775, 'right', [14.2, 14.8], 4, face='road', along=40, roadYM=1.6), folk(YONA, 'left', [9, 11.5], 6, 'cheer', along=16)]
    P += [{**q, 'roadYM': .1, 'keep': True} for q in BR.parked(R, [(m, 'left') for m in (228, 236, 262, 274, CONE - 8, CONE + 6, GREEN - 12, GREEN + 8, PILOT + 6, WILSON - 9, WILSON + 10, YONA - 8, YONA + 9, BOATS + 34)] + [(ROUGH - 6, 'right'), (ROUGH + 9, 'right')], lat=8.2)]
    S['life'] = {'kit': 'wildlife', 'name': 'the Blue Ridge', 'ravens': 3, 'eagles': 5, 'moments': [], 'movers': [{'kind': 'gliders', 'kit': 'mv_hangglider', 'label': 'a hang glider off the cliffs', 'center': {'atM': 21700, 'side': 'left', 'lateralM': 260}, 'count': 1, 'alt': [40, 70], 'r': [120, 170], 'spread': 40, 'speed': 11, 'bank': .3, 'bob': 6, 'scale': 1.6, 'dir': 1, 'when': 'day'}]}
