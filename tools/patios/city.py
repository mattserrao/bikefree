"""[patios treatment, 23 Dec 2026] Every house, from the map's own outlines (city-blocks.js) in the building styles of kinds-andes.js: brick flats and shops below, tiled houses in the hills, San Luis's painted rows."""
import json, os
from patios import lap
from patios.road import at

ZONES = [(0, 790, 'co-avenue'), (790, 2150, 'co-flats'), (2150, 4960, 'co-hill-home'), (4960, 7520, 'co-barrio-row')]


def lot(M, s, right, w, d): return {'drop': True, 'pts': [list(M.spot(s + a, right + b)) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]}


def apply(S, api):
    M = lap(); END = api['END']
    for k in ('homes', 'buildingKit', 'frontRow', 'buildings'): S.pop(k, None)
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': .0, 'streetLight': 0, 'keepStreets': True, 'boards': 'bog', 'reliefM': 30, 'chunkM': 420, 'reachM': 900, 'sky': {'top': '#4a86c8', 'horizon': '#dfe0d6'}, 'otherwise': 'co-flats',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k} for a, b, k in ZONES], 'split': [{'fromM': 4960, 'toM': END, 'widthM': 6.4}], 'infill': [], 'areas': [lot(M, 1504, 34, 70, 56), *(lot(M, s, 26, 50, 44) for s in (4330, 4378, 4426, 4470))]}      # (flats cut into the cliff; huts alone in the wood)
    S['street'] = {'kit': 'models/patios/street.json', 'kits': [], 'signals': False, 'roofs': False, 'zones': [], 'lamps': [], 'cars': [], 'fences': [], 'items': [], 'every': [], 'movers': []}
    for la, lo in json.load(open(os.path.join(api['ROOT'], 'tools/patios/onpath.json')))['at']: k = 1.2e-5; S['cityBlocks']['areas'].append({'drop': True, 'pts': [[la - k, lo - k], [la - k, lo + k], [la + k, lo + k], [la + k, lo - k]]})
