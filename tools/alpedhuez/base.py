"""What the whole ride shares: which map houses stay, the kit, who stands beside the road and where nobody does; no camper vans, no riders' names on the signs."""
import json, os
from . import plan, way
KIT = 'models/alpedhuez/street.json'


def houses(): return json.load(open(os.path.join(way.HERE, 'houses.json')))
def kit(S): return S.setdefault('roadKit', {'kit': KIT, 'walls': True, 'lie': {'tf_tarc': 4, 'sv_zaun': 4}, 'shadow': {'none': []}, 'items': []})['items']
def adder(S):
    T = kit(S); return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 1), **o})
def people(S, *Q):      # (metre, side, lat [from, to], along, how many, pose, face)
    S.setdefault('roadsidePeople', []).extend({'atM': round(m, 1), 'side': sd, 'lat': l, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'look': {'shorts': .6, 'caps': .35}} for m, sd, l, a, n, p, f in Q)
def crowd(S, a, b, per, rows=2, **o): S['raceDay']['crowd'].append({'fromM': round(a), 'toM': round(b), 'perM': per, 'rows': rows, **o})

def slope(S, n, a, b, per, rows=2, **o):      # on the climb: both sides of the road on a bend's platform, else only on the mountain's side (behind the wall they would stand too low)
    m = plan.AT[n]; h = plan.WIDE.get(n, (0, 8))[1] + 2
    for p, q, free in ((a, min(b, m - h), False), (max(a, m - h), min(b, m + h), True), (max(a, m + h), b, False)):
        if q - p > 5: crowd(S, p, q, per, rows, **({} if free else {'sides': way.uphill((p + q) / 2)}), **o)


def apply(S, api):
    S['region'] = 'Dauphiné, French Alps'; S['places']['none'] = houses()['none']; S['places']['trimM'] = .01; S['keepClear'] = True; S['kits'] = ['models/newfive/romania.json']; S['place'] = [{'asset': 'ro_caruta', 'atM': 10950, 'side': 'left', 'lateralM': 16}]      # (one placed model keeps people and beasts in the scene)
    R = S['raceDay']; R.pop('camps', None); R['bankM'] = 2.4; R['crowd'] = []; R['barriers'] = []; R['paint'] = [q for q in R['paint'] if q['toM'] < 111000]
    for b in S['boards']: b.pop('lines', None) if b['kind'] == 'bend' else None; b['front'] = True
    # (the small bend signs stay, with the bend's name and height and no winner's: the 21 bends' achievement is counted from them; the number stones stand opposite)
    # villages: a few dozen where the houses are, nobody in the open country between
    for a, b, n in ((1312, 2020, 'Les Gondoins'), (3836, 4416, 'Chauvet'), (7746, 8000, 'Laye'), (10290, 10700, 'Brutinel'), (12230, 12680, 'La Fare-en-Champsaur'), (14800, 15100, 'Poligny'), (18220, 18380, 'Le Noyer'), (29800, 30016, 'Truziaud'), (32430, 33060, 'Saint-Étienne-en-Dévoluy'), (39300, 39620, 'Saint-Disdier'), (55010, 55480, 'Corps'), (67740, 68120, 'La Salle-en-Beaumont'), (79620, 80470, 'Valbonnais'), (83980, 84330, 'Entraigues'), (101600, 101900, 'Le Rivier'), (105120, 105390, 'La Palud'), (109000, 109300, 'La Paute')):
        crowd(S, a + 11, b - 7, .42, 2, flags=.1, name=n)
    crowd(S, 0, 620, 1.1, 3, flags=.16, name='Gap, the start'); crowd(S, 640, 1290, .3, 2, flags=.1); R['barriers'].append({'fromM': 0, 'toM': 600})
