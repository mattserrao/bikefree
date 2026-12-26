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
                    {**CANAL, 'name': 'Erie Canal, east', 'path': line(15700, AQ - SPAN + 1.5)[::-1]}, {**CANAL, 'name': 'Erie Canal, the canal park', 'path': line(AQ + SPAN - 1.5, 18846)}, {**CANAL, 'name': 'The boat basin', 'path': line(302, 356, 18, 12), 'widthM': 17, 'minRoadM': 17, 'levelM': BASIN, 'leaves': .3},
                    {**brook, 'name': 'Nine Mile Creek', 'path': creek[:62]}, {**brook, 'name': 'Nine Mile Creek at Amboy', 'path': creek[63:] + [list(W.at(CREEK, 46)), list(W.at(CREEK, 0)), list(W.at(CREEK - 6, -60)), list(W.at(CREEK - 10, -130))]}]
    S['bridges'] = [{'fromM': AQ - SPAN - 8, 'toM': AQ + SPAN + 8, 'name': 'Nine Mile Creek Aqueduct', 'style': 'own'}, {'fromM': CREEK - 13, 'toM': CREEK + 13, 'name': 'Amboy covered bridge', 'style': 'own'}]      # (their models are this route's own: kit.py)
    it = kit(S); it('aqueduct', AQ, 'right', 0, y=round(W.ele(AQ), 2), foot=False); it('coveredbridge', CREEK, 'right', 0, y=round(W.ele(CREEK), 2), foot=False)
    S['towBoat'] = [{'asset': 'ec_packet', 'fromM': 16330, 'toM': 17330, 'side': 'left', 'lat': 14.0, 'waterM': WATER, 'leadM': 15, 'bowM': 12, 'bowUpM': 1.5, 'team': {'kind': 'donkeyBrown', 'count': 2, 'aheadM': 15, 'lat': 5.4, 'gapM': 3.6, 'scale': 1.36}}]
