"""[cartagena treatment, 23 Dec 2026] Cartagena: every house outside the old streets, from the map's outlines (js/world/toolbox/city/caribbean-blocks.js), its empty lots along the shopping streets filled."""
import random
from cartagena.road import at, kerb, walk
from old_town import cut

Z = [(0, 900, 'ct-tienda', (8, 15)), (900, 2290, 'ct-casa', None), (2290, 4735, 'ct-villa', None), (4735, 6180, 'ct-casa', None), (6180, 7065, 'ct-tienda', (9, 18)), (7065, 9235, 'ct-hotel', None), (9235, 9490, 'ct-hotel', None), (9490, 10205, 'ct-tienda', (12, 34)), (10205, 11215, 'ct-torre', None), (11215, 12275, 'ct-tienda', (12, 40)), (12275, 12700, 'ct-tienda', None), (12700, 16999, 'ct-casa', (6, 11))]
FILL = [(350, 490, -1, 'ct-tienda'), (350, 490, 1, 'ct-tienda'), (600, 690, -1, 'ct-casa'), (5828, 5950, -1, 'ct-casa'), (5828, 5950, 1, 'ct-casa'), (7090, 9225, -1, 'ct-hotel'), (9250, 9480, -1, 'ct-tienda'), (9250, 9480, 1, 'ct-tienda'), (9500, 10200, -1, 'ct-tienda'), (9500, 10200, 1, 'ct-tienda'), (10215, 11205, -1, 'ct-hotel'), (11220, 12265, -1, 'ct-tienda'), (11220, 12265, 1, 'ct-tienda')]


def apply(S, api):
    M, END = api['M'], api['END']
    for k in ('buildingKit', 'homes', 'frontRow', 'buildings'): S.pop(k, None)
    import finish; finish.HOMES_ON.discard('cartagena')      # (for this run of the script: this route draws the map's houses itself)
    fill = [{'fromM': a, 'toM': b, 'side': 'left' if sd < 0 else 'right', 'lat': round(kerb((a + b) / 2, sd) + walk((a + b) / 2, sd) + (.4 if k != 'ct-hotel' else 5.5), 2), 'kind': k, 'widths': [22, 30, 18, 26, 34] if k == 'ct-hotel' else [11, 14, 9, 17, 12, 21] if a > 7000 else [7, 9, 6.5, 11]} for a, b, sd, k in FILL]
    S['cityBlocks'] = {'seat': True, 'fine': True, 'live': True, 'dusk': .3, 'streetLight': 1, 'keepStreets': True, 'boards': 'co', 'reliefM': 30, 'chunkM': 420, 'reachM': 700, 'reachFree': [[3700, 5080], [6180, 7100], [10200, 11250]], 'sky': {'top': '#3f6cae', 'horizon': '#f0c8a0'}, 'otherwise': 'ct-casa',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k, **({'minM': h[0], 'maxM': h[1]} if h else {})} for a, b, k, h in Z], 'split': [{'fromM': 340, 'toM': 900, 'widthM': 9}, {'fromM': 2290, 'toM': 3725, 'widthM': 13}, {'fromM': 5821, 'toM': 5960, 'widthM': 9}, {'fromM': 9490, 'toM': 10205, 'widthM': 14}], 'infill': fill,
                       'closeStreets': [[q['s'], q['side'], 'ct-villa' if 2290 < q['s'] < 4735 else 'ct-casa' if not 7065 < q['s'] < 12275 else 'ct-tienda'] for q in S['avenue']['streets'] if 2290 < q['s'] < 12275], 'areas': []}
