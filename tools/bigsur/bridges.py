"""The bridges: the four white arches (models cast on the road's own line, bridgekit.py), the small ones as the game builds them."""
from .bridgekit import ARCHES

NAMES = {'bixby': 'Bixby Creek Bridge', 'rocky': 'Rocky Creek Bridge', 'granite': 'Granite Canyon Bridge', 'garrapata': 'Garrapata Creek Bridge'}
CREEKS = {'bixby': {'name': 'Bixby Creek', 'widthM': 6, 'upstreamM': 700}, 'rocky': {'name': 'Rocky Creek', 'widthM': 3.5}, 'granite': {'name': 'Granite Canyon', 'widthM': 3}, 'garrapata': {'name': 'Garrapata Creek', 'widthM': 4}}
ENDS = {'bixby': (15604, 15796), 'rocky': (14536, 14664), 'granite': (7672, 7770), 'garrapata': (9898, 9990)}


def apply(S, api):
    W, pinned = api['W'], api['pinned']; S['kits'].append('models/bigsur/bridges.json')
    S['bridges'] = sorted([{'fromM': a, 'toM': b, 'name': NAMES[n], 'style': 'placed', 'halfM': 5.4, 'creek': CREEKS[n]} for n, (a, b) in ENDS.items()]
                          + [{'fromM': 206, 'toM': 246, 'name': 'Wildcat Creek', 'joined': True}, {'fromM': 2030, 'toM': 2096, 'name': 'Malpaso Creek Bridge', 'joined': True, 'creek': {'name': 'Malpaso Creek', 'widthM': 3}}, {'fromM': 5255, 'toM': 5310, 'name': 'Soberanes Creek', 'joined': True},
                             {'fromM': 20964, 'toM': 21084, 'name': 'Little Sur River Bridge', 'joined': True, 'creek': {'name': 'Little Sur River', 'widthM': 12}}, {'fromM': 25428, 'toM': 25476, 'joined': True}], key=lambda b: b['fromM'])
    S['place'] += [pinned(f'bs_{n}_bridge', *W.at(q['mid']), 0, yAbs=round(W.ele(q['mid']), 2), keep=True, overRoad=True, clearM=0) for n, q in ARCHES.items()]
    S['placeReachM'] = {f'bs_{n}_bridge': 9000 for n in ARCHES}
