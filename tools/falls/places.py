"""What people built and what fell down: the towns' houses, the power station, the hut, logs, boulders, pools, granite at the top."""
from .life import scatter


def apply(S, api):
    put, up, dn, R, END, FIN, BOG = (api[k] for k in ('put', 'up', 'dn', 'R', 'END', 'FIN', 'BOG')); P = S['place']; S['kits'] = S['kits'] + ['models/falls/bush.json']
    # low timber and brick houses, no city terraces
    S['frontRow'] = {'sets': []}
    S['buildingKit'] = {**S['buildingKit'], 'styles': [{'preset': 'highcountry', 'maxFloors': 2, 'maxBlockFloors': 2}]}
    S['homes'] = {'set': 'victoria', 'map': True, 'seed': 530, 'villages': [{'fromM': 170, 'toM': 1120, 'setbackM': 13, 'everyM': 30, 'centre': ['vi_store'], 'sheds': .35, 'yards': True}, {'fromM': 14160, 'toM': 14640, 'setbackM': 11, 'everyM': 34, 'yards': True, 'centre': ['vi_church']}, {'fromM': 28640, 'toM': FIN - 170, 'setbackM': 15, 'everyM': 38, 'houses': ['vi_aframe', 'vi_aframe', 'vi_weatherboard']}]}
    # the old placings that stood in the air or in the hill
    P[:] = [q for q in P if q['asset'] not in ('au_powerhouse', 'au_rocks', 'au_logs', 'au_koala') and not (q['asset'] == 'au_cabin' and q['atM'] in (24700, 27300))]
    P += [put('au_powerhouse', 14330, 'left', 46, clearM=20, unlessBuilt=6, scale=.7)]
    P += [put('fc_hut', 26940, up(26940), 17, clearM=9, unlessBuilt=5), put('fc_hut', 23450, up(23450), 15, clearM=9, unlessBuilt=5)]
    along = lambda m, sd, l, name, **o: put(name, m, sd, l, facing='along', unlessBuilt=3, **o)
    for a, b, step in ((2150, 8200, 210), (8800, 13200, 330), (14900, 21200, 260), (21400, 25200, 300)):
        P += [along(m, sd, l, 'fc_log', rot=r, scale=s, lean=True, clearM=3) for m, sd, l, r, s in scatter(R, a, b, step, (9, 15), (60, 120), (.8, 1.15))]
    for a, b, step in ((2100, 8300, 130), (8700, 13300, 170), (14800, 18700, 240)):
        P += [along(m, sd, l, 'fc_mossrock', rot=r, scale=s, clearM=2) for m, sd, l, r, s in scatter(R, a, b, step, (6.6, 11), (0, 360), (.6, 1.25))]
    P += [along(m, sd, l, 'fc_tor', rot=r, scale=s, clearM=4) for m, sd, l, r, s in scatter(R, 25250, 28500, 105, (9, 26), (0, 360), (.7, 1.5))]
    P += [along(m, up(m), 7.6, 'fc_pool', rot=90, clearM=4) for m in (3150, 4870, 6150, 7904, 12747, 14024, 15783, 16003, 17320, 19950)]
