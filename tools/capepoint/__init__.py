"""[capepoint treatment, 26 Dec 2026] Cape Point's own parts, called at the end of capepoint() in tools/southafrica_scenes.py: each file has apply(S, api). plan.py says where everything lies; the ground, the kits and the scene read the same numbers.
  python3 tools/capepoint/ground.py       the land, from main's grid as it was (commit in BASE)
  python3 tools/capepoint/kit.py          the models → models/capepoint/place.json, street.json (with rocks.py)
  python3 tools/capepoint/glances.py      the camera turns → tools/sights/glances.json
  python3 tools/southafrica_scenes.py capepoint && python3 tools/drop_houses.py capepoint"""
import importlib


def dress(S, api):
    S['roadKit'] = {'kit': 'models/capepoint/street.json', 'items': [], 'lie': {'muur': 4}, 'shadow': {'none': ['riet', 'aronskelk', 'vlonder']}}; S['kits'] = ['models/capepoint/place.json']; S['place'][:] = []
    api['tool'] = Tool(S, api)
    for part in ('land', 'town', 'coast', 'reserve', 'life', 'finish'): importlib.import_module(f'capepoint.{part}').apply(S, api)
    return S


class Tool:
    """it(): a thing of the road kit · big(): a placed model by the road · pin(): one at a place on the map · folk(): people beside the road · free(): nothing stands there yet"""
    def __init__(t, S, api): t.S, t.api, t.busy, t.R = S, api, [], api['R']; S['roadsidePeople'] = []
    def it(t, asset, m, side, lat, r=0, **o): t.S['roadKit']['items'].append({'asset': asset, 'atM': round(float(m), 1), 'side': side, 'lat': round(float(lat), 2), **o}); r and t.take(m, side, lat, r)
    def big(t, asset, m, side, lat, r=0, **o): t.S['place'].append({'asset': asset, 'atM': round(float(m), 1), 'side': side, 'lateralM': round(float(lat), 1), 'keep': True, 'overRoad': True, **o}); r and t.take(m, side, lat, r)
    def pin(t, asset, x, y, rot, h, **o): from . import way as W; la, lo = W.ll7(x, y); t.S['place'].append({'asset': asset, 'lat': la, 'lon': lo, 'rot': round(rot, 1), 'pinned': True, 'overRoad': True, 'keep': True, 'yAbs': round(float(h), 2), **o})
    def folk(t, m, side, lat, n, along=6, pose='mixed', face='away', **o): t.S['roadsidePeople'].append({'atM': m, 'side': side, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, **o})
    def take(t, m, side, lat, r): from . import way as W; t.busy.append((*W.pos(m, (-1 if side == 'left' else 1) * lat), r))
    def free(t, m, side, lat, r, road=5.4): from . import way as W; x, y = W.pos(m, (-1 if side == 'left' else 1) * lat); return float(W.near(x, y)[0]) > road + r * .8 and all((x - a) ** 2 + (y - b) ** 2 > (r + c) ** 2 for a, b, c in t.busy)
