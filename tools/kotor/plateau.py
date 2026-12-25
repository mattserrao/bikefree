"""Over the rim (km 15.2–21): beech wood, stone fields, Njeguši under Lovćen."""
import json, os
from . import way as W


def apply(S, api):
    put, NJE, FIN, END = (api[k] for k in ('put', 'NJE', 'FIN', 'END')); P = S['place']; at = lambda a, m, sd, lat, **o: put(a, m, sd, lat, **{'keep': True, 'clearM': 6, **o})
    S['places']['none'] = json.load(open(os.path.join(W.HERE, 'gone.json')))['none']
    P += [at('ko_koliba', 16880, 'right', 13), at('ko_drva', 17420, 'right', 9), at('ko_magarac', 18620, 'right', 7.2), at('ko_koliba', 19180, 'right', 14), at('ko_trpeza', NJE - 210, 'left', 11), at('ko_trpeza', NJE + 260, 'right', 11), at('ko_trpeza', FIN - 210, 'right', 11), at('ko_drva', NJE + 60, 'right', 10), at('ko_kosnice', 18020, 'left', 10), at('ko_cestar', 17700, 'left', 15), at('ko_kocija', 17716, 'left', 11, facing='along')]
    B = ('beech0', 'beech1'); row = lambda a, b, lat, sd, sp, e, k=1., g=.15, **o: {'fromM': a, 'toM': b, 'everyM': e, 'lateralM': lat, 'sides': [sd], 'species': list(sp), 'scale': k, 'gap': g, **o}
    S['treeRows'] += [row(16760, 17380, 11, 'right', B, 12, 1.1, rows=2, rowM=9), row(16820, 17360, 10, 'left', B, 15, 1.1), row(18160, 18420, 10, 'right', B, 16, 1.05), row(18900, 19120, 11, 'left', B, 14, 1.05, rows=2, rowM=9), row(19640, 19860, 10, 'right', B, 16, 1.05)]
    S['homes']['fields'] = [q for q in S['homes']['fields'] if q['fromM'] != 16300]
    S['raceDay']['tentSide'] = 'left'
    P[:] = [q for q in P if not (q['asset'] == 'kt_stog' and 17000 < q['atM'] < 17420)]
    for q in P:
        if q['asset'] == 'kt_stog': q['asset'] = 'ko_stog'
    P += [at('ko_koliba', 15740, 'right', 13), at('ko_izvor', 16240, 'right', 8)]
    S['homes']['villages'] = [{'fromM': 20040, 'toM': 20700, 'sides': ['left', 'right'], 'setbackM': 10.5, 'houses': ['mn_njegos', 'mn_njegos2', 'mn_stairhouse', 'mn_captain', 'mn_hut'], 'sheds': .5, 'yards': True}]
    S['homes']['fields'] = S['homes']['fields'] + [{'fromM': a, 'toM': b, 'side': sd, 'offM': [9, 60], 'asset': ['fm_muro']} for a, b, sd in ((17800, 18560, 'right'), (17800, 18200, 'left'), (18660, 19300, 'right'), (19300, 19840, 'left'))]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'alongM': al, 'count': n, 'pose': p, 'face': f} for m, sd, l, al, n, p, f in ((NJE - 210, 'left', 8.4, 7, 5, 'mixed', 'road'), (NJE + 260, 'right', 8.4, 7, 6, 'cheer', 'road'), (17700, 'left', 8.6, 7, 4, 'cheer', 'road'))]
    S['paving'] = [{**q, 'mesh': False, 'town': False, 'reachM': 7} if q['fromM'] > 15000 else q for q in S['paving']]
    S['fanSmoke'] = [{'atM': m, 'right': r, 'color': '#d8d6d0', 'highM': 26, 'wideM': 5, 'puffs': 14} for m, r in ((NJE - 260, -20), (NJE + 120, 20), (FIN - 240, -20))]
    S['finishView'].update(bearingDeg=184, liftM=9, pushM=9, pitchDeg=5, clearM=170)
    S['viewLanes'] += [{'fromM': END - 90, 'toM': END, 'widthM': 34}]
    for q in S['raceDay']['crowd']:
        if q['name'] == 'Njeguši': q['rows'] = 2
