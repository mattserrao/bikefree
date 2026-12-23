"""What people built and what fell down: the towns' houses, the power station, the hut, logs, boulders, granite at the top."""
import os
from .life import scatter



def apply(S, api):
    put, up, dn, R, END, FIN, BOG = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN', 'BOG')); P = S['place']; S['kits'] = S['kits'] + ['models/falls/bush.json']
    # low timber and brick houses, no city terraces
    S['frontRow'] = {'sets': []}
    S['buildingKit'] = {**S['buildingKit'], 'styles': [{'preset': 'highcountry', 'maxFloors': 2, 'maxBlockFloors': 2}]}
    S['homes'] = {'set': 'victoria', 'map': True, 'seed': 530, 'villages': [{'fromM': 170, 'toM': 1120, 'setbackM': 13, 'everyM': 30, 'centre': ['vi_store'], 'sheds': .35, 'yards': True}, {'fromM': 28640, 'toM': FIN - 170, 'setbackM': 15, 'everyM': 38, 'houses': ['vi_aframe', 'vi_aframe', 'vi_weatherboard']}]}
    # the old placings that stood in the air or in the hill
    P[:] = [q for q in P if q['asset'] not in ('au_powerhouse', 'au_rocks', 'au_logs', 'au_koala') and not (q['asset'] == 'au_cabin' and q['atM'] in (24700, 27300))]
    P += [put('fc_hut', 26592, 'left', 14, clearM=9, unlessBuilt=5), put('fc_hut', 23450, up(23450), 15, clearM=9, unlessBuilt=5)]
    # a picnic ground on the flat at km 6.2, the depot by Clover's power station (km 10.6), and Bogong's houses on the only level ground beside its road
    P += [put('au_cabin', 6262, 'left', 14, clearM=7, unlessBuilt=5, keep=True), put('au_sign', 6120, 'left', 5.6), put('au_bench', 6148, 'left', 9.5, keep=True), put('au_bench', 6236, 'left', 9.5, keep=True), put('au_kar', 6166, 'left', 8.6, rot=90, keep=True), put('au_ute', 6282, 'left', 8.6, rot=90, keep=True)]
    H = lambda a, m, sd, o=8.5, **k: {'asset': a, 'atM': m, 'side': sd, 'offM': o, **k}
    S['homes']['place'] = [H('vi_dairy', 10610, up(10610), 9), H('vi_dairy', 10665, up(10665), 9), 
        # Bogong: a small village on the one level shelf, between the road and Lake Guy
        H('vi_store', 13880, 'left', 9), H('vi_weatherboard', 13908, 'left', 11), H('vi_church', 13938, 'left', 20), H('vi_federation', 13962, 'left', 10), H('vi_weatherboard', 13986, 'left', 9), H('vi_brickveneer', 14010, 'left', 10), H('vi_weatherboard', 14034, 'left', 9),
        H('vi_weatherboard', 13900, 'left', 36), H('vi_federation', 13968, 'left', 38), H('vi_brickveneer', 13996, 'left', 34), H('vi_weatherboard', 14020, 'left', 37), H('vi_aframe', 13984, 'left', 64), H('vi_weatherboard', 14012, 'left', 62), H('vi_aframe', 14004, 'left', 90),
        H('vi_weatherboard', 14588, 'right'), H('vi_federation', 14690, 'left')]
    # a timber landing and a forester's hut in the gully; the boat shed above Lake Guy
    P += [put('au_logs', 3560, 'right', 11, clearM=4), put('au_cabin', 4120, 'right', 15, clearM=7, unlessBuilt=5), put('au_ute', 4060, 'right', 8.8), put('au_logs', 4900, 'right', 11, clearM=4), put('au_cabin', 13700, 'left', 13, clearM=7, unlessBuilt=5), put('fc_falls', 18545, 'left', 12, clearM=6, y=0, keep=True)]
    # by the waterfall a bench and a sign; a timber landing where the old fire began
    P += [put('au_sign', 18440, 'right', 5.6), put('au_bench', 18505, 'right', 8.2), put('au_logs', 19820, up(19820), 11, clearM=4), put('au_logs', 20160, up(20160), 11, clearM=4), put('au_ute', 20080, up(20080), 8.8), put('au_logs', 21980, up(21980), 11, clearM=4), put('au_cabin', 22850, up(22850), 16, clearM=7, unlessBuilt=5)]
    P[:] = [q for q in P if not (q['asset'] == 'au_lift' and q['atM'] == 29200)]
    along = lambda m, sd, l, name, **o: put(name, m, sd, l, facing='along', unlessBuilt=3, **o)
    for a, b, step in ((2150, 8200, 210), (8800, 13200, 330), (14900, 21200, 260), (21400, 25200, 300)):
        P += [along(m, sd, l, 'fc_log', rot=r, scale=s, lean=True, clearM=3) for m, sd, l, r, s in scatter(R, a, b, step, (9, 15), (82, 98), (.7, 1.0))]
    for a, b, step in ((2100, 8300, 130), (8700, 13300, 170), (14800, 18700, 240)):
        P += [along(m, sd, l, 'fc_mossrock', rot=r, scale=s, clearM=2) for m, sd, l, r, s in scatter(R, a, b, step, (6.6, 11), (0, 360), (.6, 1.25))]
    P += [along(m, sd, l, 'fc_tor', rot=r, scale=s, clearM=4) for m, sd, l, r, s in scatter(R, 25250, 28500, 170, (9, 26), (0, 360), (.7, 1.5))]
    S['mountainRoad']['chevrons']['chevronDeg'] = 78      # only at the true hairpins
    for q in P:      # set down into sloping ground rather than on its high corner (settle.py finds the spots first, and leaves alone what has a height of its own)
        d = {'fc_tor': .55, 'fc_mossrock': .35, 'fc_log': .3, 'au_lift': 1.8, 'au_bench': .1, 'au_cockatoo': .5, 'au_lodge': .9, 'au_lodgeb': .6, 'au_stall': .4}.get(q['asset'])
        if d and not os.environ.get('BIKEFREE_RAW'): q['y'] = -round(d * q.get('scale', 1), 2)
    P[:] = [q for q in P if not (q['asset'] == 'au_sign' and 23700 < q['atM'] < 24400)]      # (it stood in front of the camera at the view over the cloud)
    for b in S['boards']:
        if b['title'] == 'Bogong' and b['kind'] == 'town': b['atM'] = 13790      # at the first houses
    P += [put('au_lamp', m, 'left', 6.2) for m in (13880, 13925, 13970, 14015)] + [put('au_flag', 13895, 'left', 7), put('au_bench', 13450, 'left', 6.8), put('au_kar', 13945, 'left', 8, rot=90), put('au_bench', 8430, 'left', 6.8)]
    P[:] = [q for q in P if not (q['asset'] in ('au_lodge', 'au_lodgeb') and q['atM'] > 29300)]      # (it closed the view from the finish)
