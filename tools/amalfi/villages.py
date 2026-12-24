"""The towns: pavements as wide as the people on them need, Praiano's dome, Amalfi's sea front and its beach, Atrani's viaduct; and what the first build stood on thin air goes."""
from . import way as W
from .coast import LAND
OFF = (6.5, 9, 13, 20, 28, 40, 55, 70, 90)


def ground_at(m, side, lat):
    """How high the ground lies over the road, lat m out        pure"""
    r = LAND['rel'][side][max(0, min(len(LAND['rel'][side]) - 1, round(m / 10)))]
    if lat <= OFF[0]: return r[0] * max(0, lat - 4.6) / 1.9
    for (a, x), (b, y) in zip(zip(OFF, r), zip(OFF[1:], r[1:])):
        if lat <= b: return x + (y - x) * (lat - a) / (b - a)
    return r[-1]


ele_over_sea = lambda m, lat: W.ele(m) + ground_at(m, 'right', lat)
def level(m, side, lat, reach=2.5): h = [ground_at(m, side, q) for q in (max(5, lat - reach), lat, lat + reach)]; return max(h) - min(h) < 1.1 and abs(h[1]) < 1.6


def apply(S, api):
    put, PRA, AMA, ATR, RAV, FIN, END = (api[k] for k in ('put', 'PRA', 'AMA', 'ATR', 'RAV', 'FIN', 'END')); P = S['place']
    # what the first build strewed along the road: only where it has ground to stand on; no lamps on the open cliff; the vineyards go, lemons take their place (valley.py)
    towny = lambda m: m < 600 or PRA - 180 < m < PRA + 180 or AMA - 300 < m < ATR + 60 or m > RAV - 540
    P[:] = [q for q in P if q.get('atM') is None or q['asset'].startswith('am_') or (q['asset'] not in ('it_vigna', 'it_muretto', 'it_croce') and (towny(q['atM']) or q['asset'] != 'it_lampione') and not (q['asset'] == 'it_chiesa' and abs(q['atM'] - PRA) < 200) and (level(q['atM'], q.get('side', 'left'), q.get('lateralM', 7)) or towny(q['atM']) and abs(ground_at(q['atM'], q.get('side', 'left'), q.get('lateralM', 7))) < 1))]

    # pavements: to the houses' feet, no further
    for q in S['paving']: q['reachM'] = 6.2 if q['toM'] != 16860 else 7.4
    S['paving'] = [q for q in S['paving'] if q['fromM'] != 0] ; S['paving'][0]['fromM'] = 0
    S['streetPeople'] = {'oldTown': True, 'seed': 9, 'look': {'shorts': .55, 'jackets': 0}, 'zones': [{'fromM': 230, 'toM': 515, 'per100': 9}, {'fromM': PRA - 155, 'toM': PRA - 85, 'per100': 7}, {'fromM': PRA + 85, 'toM': PRA + 155, 'per100': 7}, {'fromM': AMA - 255, 'toM': AMA - 155, 'per100': 9}, {'fromM': RAV - 510, 'toM': FIN - 310, 'per100': 8}]}
    P += [put(a, m, sd, 5.0, facing='along' if a == 'it_vespa' else None, rot=16 if a == 'it_vespa' else 0, keep=True, overRoad=True) for a, m, sd in (('it_vaso', 236, 'left'), ('it_vaso', 262, 'right'), ('it_vaso', 318, 'left'), ('it_vaso', 352, 'right'), ('it_vaso', 404, 'left'), ('it_vaso', 446, 'right'), ('it_vaso', 488, 'left'), ('it_vaso', PRA - 130, 'left'), ('it_vaso', PRA - 96, 'right'), ('it_vaso', PRA + 100, 'left'), ('it_vaso', PRA + 138, 'right'))]
    for q in P: q.get('facing') is None and q.pop('facing', None)

    # out of Positano: the potter's wall, the lemon stall, the belvedere over the beach
    P += [put('am_ceramiche', 556, 'left', 7.0, keep=True), put('am_limoni_stall', 552, 'right', 7.0, keep=True), put('it_ape', 566, 'right', 6.8, facing='along', keep=True)]
    # Praiano's dome on the sea side, its church below the road
    P.append(put('am_chiesa', PRA + 226, 'right', 34, roadYM=-9.5, rot=90, keep=True, overRoad=True, clearM=16))

    # Amalfi's sea front: palms, lamps, benches, cafés, scooters, the lemon stall, small boats drawn up
    sea = []
    for m in range(AMA - 236, AMA + 236, 12):
        k = (m // 12) % 6; sea.append(('it_lampione', 5.6) if k in (0, 3) else ('it_panchina', 5.9) if k in (1, 4) else ('it_vaso', 5.7) if k == 2 else ('it_vespa', 5.7)); a, l = sea[-1]
        P.append(put(a, m, 'right', l, keep=True, overRoad=True, **({'facing': 'along', 'rot': 14} if a == 'it_vespa' else {'rot': 180} if a == 'it_panchina' else {})))
    P += [put('am_limoni_stall', AMA - 196, 'right', 8.2, keep=True), put('it_tavolini', AMA - 40, 'right', 7.6, keep=True), put('it_tavolini', AMA + 4, 'right', 7.6, keep=True)]
    S['treeRows'] = (S.get('treeRows') or []) + [{'fromM': AMA - 240, 'toM': AMA + 190, 'everyM': 21, 'lateralM': 8.6, 'sides': ['right'], 'species': ['palmizio0'], 'scale': .9, 'gap': .05}, {'fromM': 16880, 'toM': 17240, 'everyM': 26, 'lateralM': 8.5, 'sides': ['right'], 'species': ['palmizio0'], 'scale': .95, 'gap': .1}]
    # the long beach between Amalfi and Atrani: parasols in rows, boats, bathers
    beach = [(m, l) for m in [*range(16470, 16700, 18), *range(16908, 17130, 18)] for l in range(12, 90, 4)]; P += [put('am_lido_beach', m, 'right', l, facing='along', rot=90, keep=True, clearM=0) for m, l in beach if .7 < ele_over_sea(m, l) < 5 and abs(ground_at(m, 'right', l + 1.5) - ground_at(m, 'right', l - 1.5)) < .7]
    P += [put('it_gozzo', m, 'right', l, rot=60 + m % 50, keep=True) for m in range(17134, 17240, 11) for l in [next((q for q in (9, 11, 13, 16, 20) if level(m, 'right', q, 2) and ele_over_sea(m, q) > .5), None)] if l] + [put('it_lampione', 16930, 'right', 5.8, keep=True), put('it_lampione', 16990, 'right', 5.8, keep=True), put('it_lampione', 17050, 'right', 5.8, keep=True), put('it_lampione', 17110, 'right', 5.8, keep=True), put('it_lampione', 17170, 'right', 5.8, keep=True)]
    S['roadsidePeople'].append({'atM': 850, 'side': 'right', 'lat': [4.4, 4.5], 'alongM': 26, 'count': 8, 'pose': 'mixed', 'face': 'away', 'note': 'at the belvedere'})
    S['roadsidePeople'] += [{'atM': m, 'side': 'right', 'lat': [l, l + 14], 'alongM': 20, 'count': 16, 'pose': 'mixed', 'face': 'away', 'look': {'shorts': 1}, 'note': 'on the beach'} for m, l in ((16930, 12), (17000, 12), (17070, 12))] + [{'atM': m, 'side': 'right', 'lat': [5.4, 7.2], 'alongM': 22, 'count': 13, 'pose': 'talk', 'face': 'around', 'note': 'the sea front'} for m in (AMA - 200, AMA - 100, AMA, AMA + 90, AMA + 170)] + [{'atM': 552, 'side': 'right', 'lat': [4.7, 5.4], 'alongM': 3, 'count': 3, 'pose': 'talk', 'face': 'away', 'note': 'buying lemons'}]
    for q in S['boards']: q['front'] = True
    # the way round the headland to Atrani: flowers on the bank, pines and agaves over the water
    P += [put('am_bouganville', m + 6 * k, 'left', 6.0, roadYM=0, keep=True, overRoad=True) for m in (16960, 17070, 17200, 17330, 17420) for k in range(3) if ground_at(m + 6 * k, 'left', 9) > 1.5]
    P += [put('am_pino_tree', m, 'right', 9.5, rot=m % 360, scale=.95, keep=True, overRoad=True) for m in (17160, 17290, 17390)]
    # Atrani's viaduct: one parapet from end to end
    b = next(q for q in S['bridges'] if q['name'] == 'Atrani'); b.update(fromM=17490, toM=17640)
