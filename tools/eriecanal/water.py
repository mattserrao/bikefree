"""The canal, level from end to end: along the towpath, wide once by its reeds, a basin in the village; Nine Mile Creek in the valley dug for it (ground.py); the aqueduct that carries path and canal over it, and the packet boat behind its mules."""
import json, os
from . import AQ, SPAN, WATER, way
from .layout import CREEK, LOCK
CANAL = {'widthM': 12.5, 'minRoadM': 14.2, 'roadKeepM': 5, 'levelM': WATER, 'bedM': 1.2, 'color': '#1f2c22', 'bank': False, 'mirror': '#5a4a26', 'leaves': .55}
BASIN = 123.7


def kit(S):
    S.setdefault('roadKit', {'kit': 'models/eriecanal/street.json', 'lie': {'stonewall': 5, 'picket': 5, 'boardfence': 5, 'postfence': 5, 'hedge': 5}, 'shadow': {'none': ['quay', 'rails', 'cattails', 'pumpkinfield']}, 'items': []}); T = S['roadKit']['items']
    return lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': round(lat, 2), **o})


def apply(S, api):
    W = way(); line = lambda a, b, lat=-14.2, step=24: [list(W.at(a + (b - a) * k / max(1, round((b - a) / step)), lat)) for k in range(max(1, round((b - a) / step)) + 1)]
    creek = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sources', 'eriecanal-water.json')))['creek']; brook = {'widthM': 9, 'bedM': .9, 'minRoadM': 12, 'belowRoadM': 5.5, 'color': '#3f5148', 'riffle': .55, 'bank': '#8f8672'}
    S['streams'] = [{**CANAL, 'name': 'Erie Canal', 'path': line(1932, LOCK - 16.5)}, {**CANAL, 'name': 'Erie Canal, above the lock', 'path': line(LOCK + 16.5, 4452)}, {**CANAL, 'name': 'Erie Canal, the wide water', 'path': line(4476, 5136, -34), 'widthM': 52, 'minRoadM': 33, 'leaves': .15, 'mirror': '#5d6a66'}, {**CANAL, 'name': 'Erie Canal, the end of the path', 'path': line(5150, 5236)},
                    {**CANAL, 'name': 'Erie Canal, over the aqueduct', 'path': line(AQ - SPAN - 3, AQ + SPAN + 3, -13.95), 'widthM': 12.3, 'raise': False}, {**CANAL, 'name': 'Erie Canal, east', 'path': line(15700, AQ - SPAN - 24) + line(AQ - SPAN - 10, AQ - SPAN - 2.9, -13.95, 7)}, {**CANAL, 'name': 'Erie Canal, the canal park', 'path': line(AQ + SPAN + 2.9, AQ + SPAN + 10, -13.95, 7) + line(AQ + SPAN + 24, 18846)}, {**CANAL, 'name': 'The boat basin', 'path': line(302, 356, 18, 12), 'widthM': 17, 'minRoadM': 17, 'levelM': BASIN, 'leaves': .3},
                    {**brook, 'name': 'Nine Mile Creek', 'path': creek[:62]}, {**brook, 'name': 'Nine Mile Creek at Amboy', 'path': creek[63:] + [list(W.at(CREEK, 46)), list(W.at(CREEK, 0)), list(W.at(CREEK - 6, -60)), list(W.at(CREEK - 10, -130))]}]
    S['bridges'] = [{'fromM': AQ - SPAN - 8, 'toM': AQ + SPAN + 8, 'name': 'Nine Mile Creek Aqueduct', 'style': 'own'}, {'fromM': CREEK - 13, 'toM': CREEK + 13, 'name': 'Amboy covered bridge', 'style': 'own'}]      # (their models are this route's own: kit.py)
    it = kit(S); [it('canalhead', m, 'left', 14.2, face='along', rot=r, y=round(WATER + .62, 2), foot=False) for m, r in ((1931.2, 0), (5237, 180), (15699, 0), (18847, 180))]; it('aqueduct', AQ, 'right', 0, y=round(W.ele(AQ), 2), foot=False); it('coveredbridge', CREEK, 'right', 0, y=round(W.ele(CREEK), 2), foot=False)
    for la, lo, a, n in ((43.05948, -76.28532, 130, 'rowers'), (43.05973, -76.28483, 125, 'canoedog'), (43.06000, -76.28450, 132, 'rowers'), (43.05838, -76.28610, 130, 'rowers')): it(n, AQ, 'right', 0, ll=[la, lo], yaw=a, up=.8, foot=False)      # canoes on the creek
    S['towBoat'] = [{'asset': 'ec_packet', 'fromM': 16330, 'toM': 17330, 'side': 'left', 'lat': 14.0, 'waterM': WATER, 'leadM': 15, 'bowM': 12, 'bowUpM': 1.5, 'team': {'kind': 'towMule', 'count': 2, 'aheadM': 15, 'lat': 4.7, 'gapM': 3.7, 'scale': 1.42, 'driver': 'ec_driver'}}]
