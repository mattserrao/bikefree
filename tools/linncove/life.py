"""Who is about on a fine October morning: riders' families at the start and the finish, a few people at the overlooks, a string band on a cabin porch, hikers on the boardwalk, a hang glider off the cliffs, hawks over the viaduct."""
from . import CONE, GREEN, PILOT, WILSON, ROUGH, YONA, BOATS, LINN


def folk(m, side, lat, n, pose='mixed', along=5, **o):      # (on an overlook they stand on its paving, 10 cm over the road's height there)
    if o.get('face') == 'away' or m in (ROUGH, YONA): o.setdefault('roadYM', .1)
    o.setdefault('look', {'jackets': .12, 'skirts': 0, 'sleeves': .75, 'hoodies': .4, 'beanies': .3, 'caps': .25, 'packs': .2, 'shirts': ['#c8322f', '#e0a03a', '#2f6f9f', '#3f8a5a', '#e8e2d2', '#d8652a', '#7a4f9a'], 'pants': ['#3f5878', '#54657a', '#7a6248', '#4a5a4a']})
    return {'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, **o}


def apply(S, api):
    put, END, FIN, BR, R = (api[k] for k in ('put', 'END', 'FIN', 'BR', 'R')); P = S['place']
    S['roadsidePeople'] = [folk(250, 'left', [10, 12.5], 9, face='away', along=26), folk(2958, 'right', [8, 10.4], 11, 'talk', along=12, face='around', kids=.3), folk(2882, 'left', [6.4, 7.6], 5, 'talk', along=6, face='around'), folk(3012, 'left', [6.4, 7.6], 6, along=7), folk(3020, 'right', [6.4, 7.6], 4, 'talk', along=5, face='around'), folk(1290, 'right', [9, 11], 4, 'talk', along=8, face='around'), folk(CONE, 'left', [9, 11.5], 6, face='away', along=18), folk(5700, 'left', [12, 15], 4, 'cheer'), folk(13536, 'left', [6.8, 8.4], 9, 'cheer', along=16, face='road'), folk(6700, 'left', [9, 10.8], 6, 'talk', along=14, kids=.35, face='around'), folk(6640, 'left', [14.2, 14.6], 4, along=20, kids=.5), folk(BOATS + 40, 'left', [8, 10], 5, face='away', along=14), folk(GREEN, 'left', [9, 11.5], 5, face='away', along=20), folk(PILOT, 'left', [8, 10.5], 3, face='away', along=12),
                           folk(WILSON, 'left', [9, 11.5], 6, face='away', along=18), folk(ROUGH, 'right', [8, 11], 5, along=16), folk(20775, 'right', [14.2, 14.8], 4, face='road', along=40, roadYM=1.6), folk(YONA, 'left', [9, 11.5], 6, 'cheer', along=16)]
    P += [{**q, 'roadYM': .1, 'keep': True} for q in BR.parked(R, [(m, 'left') for m in (228, 236, 262, 274, CONE - 8, CONE + 6, GREEN - 12, GREEN + 8, PILOT + 6, WILSON - 9, WILSON + 10, YONA - 8, YONA + 9, BOATS + 34)] + [(ROUGH - 6, 'right'), (ROUGH + 9, 'right')], lat=8.2)]
    S['life'] = {'kit': 'wildlife', 'name': 'the Blue Ridge', 'ravens': 3, 'eagles': 5, 'moments': [], 'movers': [{'kind': 'gliders', 'kit': 'mv_hangglider', 'label': 'a hang glider off the cliffs', 'center': [36.096494, -81.80536], 'count': 3, 'altAbs': 1306, 'alt': [14, 66], 'r': [60, 120], 'spread': 46, 'speed': 11, 'bank': .3, 'bob': 6, 'scale': 2.6, 'when': 'day'}]}
    # balloons up over the fog, first seen from the start's overlook and then all along the ridge road; a wind that shakes the poplars bare
    S['balloons'] = {'y': 1150, 'glow': .35, 'list': [{'atM': m, 'side': 'left', 'latM': l, 'upM': u, 'r': r, 'paints': p, 'swayM': 16} for m, l, u, r, p in (
        (16640, 420, 150, 19, ['#d8432f', '#f4efe2', '#f0b429']), (16780, 620, 240, 22, ['#f0b429', '#e8743a']), (16560, 760, 110, 22, ['#2f8f8a', '#f4efe2']), (18900, 300, 150, 18, ['#7a3f9a', '#f0b429', '#f4efe2']), (19030, 430, 235, 20, ['#c8322f', '#f0b429']), (18980, 640, 110, 22, ['#3f7fc4', '#f4efe2', '#d8432f']), (18840, 520, 300, 21, ['#e8743a', '#f4efe2']), (23520, 150, 262, 15, ['#d8432f', '#f4efe2', '#f0b429']), (23640, 240, 330, 17, ['#2f8f8a', '#f0b429']))]}
    S['leafStorm'] = {'zones': [{'fromM': 13750, 'toM': 14250, 'k': .15}, {'fromM': 14250, 'toM': 15150, 'k': .95}, {'fromM': 15150, 'toM': 15600, 'k': .15}], 'carpet': [{'fromM': 13300, 'toM': 14250, 'perM': 10}, {'fromM': 14250, 'toM': 15560, 'perM': 24}], 'colors': ['#d9a22b', '#e2b440', '#c9822a', '#b8742a'], 'count': 5200, 'windDeg': 300, 'windMps': 7}
