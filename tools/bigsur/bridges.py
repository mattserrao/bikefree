"""The bridges: the four white arches (models cast on the road's own line, bridgekit.py), the small ones as the game builds them."""
from .bridgekit import ARCHES

# (three go without a name in the scene: the achievement for the bridges stays the five it was)
NAMES = {'bixby': 'Bixby Creek Bridge', 'rocky': 'Rocky Creek Bridge', 'granite': 'Granite Canyon Bridge', 'garrapata': 'Garrapata Creek Bridge', 'wildcat': 'Wildcat Creek', 'malpaso': 'Malpaso Creek Bridge', 'soberanes': 'Soberanes Creek', 'littlesur': 'Little Sur River Bridge'}
ENDS = {'bixby': (15604, 15796), 'rocky': (14536, 14664), 'granite': (7672, 7770), 'garrapata': (9898, 9990), 'wildcat': (206, 246), 'malpaso': (2030, 2096), 'soberanes': (5255, 5310), 'littlesur': (20964, 21084)}


def apply(S, api):
    W, pinned = api['W'], api['pinned']; S['kits'].append('models/bigsur/bridges.json')
    S['bridges'] = sorted([{'fromM': a, 'toM': b, **({'name': NAMES[n]} if n not in ('wildcat', 'soberanes', 'granite') else {}), 'style': 'placed', 'halfM': 5.4} for n, (a, b) in ENDS.items()]
                          + [{'fromM': 25428, 'toM': 25476, 'joined': True}], key=lambda b: b['fromM'])
    S['place'] += [pinned(f'bs_{n}_bridge', *W.at(q['mid']), 0, yAbs=round(W.ele(q['mid']), 2), keep=True, overRoad=True, clearM=0) for n, q in ARCHES.items()]
    S['placeReachM'] = {f'bs_{n}_bridge': 9000 for n in ARCHES}
