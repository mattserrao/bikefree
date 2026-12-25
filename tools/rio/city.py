"""Every house from the map in Rio's own kinds (js/world/toolbox/city/kinds-rio.js), the empty plots of its streets filled, one house at a time."""
from .road import at, edge, kerb, walk

Z = [(0, 1850, 'right', 'rj-orla', (30, 42)), (1850, 2550, None, 'rj-loja', (12, 26)), (2550, 5480, 'right', 'rj-orla', (26, 40)), (0, 5480, 'left', 'rj-casa', (4, 5)), (5480, 6990, None, 'rj-loja', (12, 30)), (6990, 7700, None, 'rj-loja', (9, 18)), (7700, 8360, 'right', 'rj-loja', (9, 20)), (7700, 8360, 'left', 'rj-casa', (4, 7)), (8360, 8740, None, 'rj-loja', (9, 18)), (8740, 10200, None, 'rj-casa', (7, 12)), (10200, 11000, None, 'rj-casa', (5.5, 9)), (11000, 99999, None, 'rj-morro', (4, 7))]


def apply(S, api):
    M, END, R = api['M'], api['END'], api['R']; street = S['avenue']['streets']; mouth = lambda a, b, sd: any(q['side'] == sd and a - q['hw'] - 1.2 < q['s'] < b + q['hw'] + 1.2 for q in street)
    for k in ('buildingKit', 'homes', 'frontRow', 'buildings', 'farCity'): S.pop(k, None)
    import finish; finish.HOMES_ON.discard('rio')      # (for this run of the script: the city engine draws the map's houses)
    LOOP = lambda s: 8645 < s < 8795      # (the corner where the ride turns back round one house: a little garden there)
    fill = []
    def houses(a, b, sd, kind, widths, gap, back=.4):      # one after another, none over a street's mouth
        s, k = a, 0
        while s < b:
            w = widths[k % len(widths)]; k += 1; e = s + w + .6
            if e > b: break
            if not mouth(s, e, sd) and not (LOOP(s) or LOOP(e)): fill.append({'fromM': round(s, 1), 'toM': round(e + 6.8, 1), 'side': 'left' if sd < 0 else 'right', 'lat': round(edge(s, sd) + (back(k) if callable(back) else back), 2), 'kind': kind, 'widths': [w, 99]}); s = e + gap(k)
            else: s += 3
    houses(6, 1845, 1, 'rj-orla', [24, 19, 30, 22, 27], lambda k: (0, 0, 2.5)[k % 3], 1.2); houses(2565, 5475, 1, 'rj-orla', [26, 20, 32, 23, 18, 28], lambda k: (0, 3, 0, 0, 5)[k % 5], lambda k: (1.2, 4.0, 1.2)[k % 3])
    for sd in (1, -1):
        houses(1860, 2540, sd, 'rj-loja', [11, 14, 9, 17, 12], lambda k: 0); houses(5545, 6985, sd, 'rj-loja', [15, 12, 20, 14, 18, 11], lambda k: 0 if k % 4 else 2)
        houses(8365, 8735, sd, 'rj-loja', [12, 15, 10, 13], lambda k: 0 if k % 3 else 2); houses(8750, 10950, sd, 'rj-casa', [9, 12, 8, 11, 14], lambda k: (0, 0, 7, 0, 4, 12)[k % 6], lambda k: (.3, .3, 2.2)[k % 3])
    houses(7115, 7690, -1, 'rj-loja', [12, 15, 10, 18], lambda k: 0 if k % 3 else 3); houses(7705, 8355, 1, 'rj-loja', [14, 11, 17, 12], lambda k: 0 if k % 3 else 3)
    S['cityBlocks'] = {'seat': True, 'fine': True, 'keepStreets': True, 'boards': 'carioca', 'reliefM': 40, 'chunkM': 420, 'reachM': 900, 'sky': {'top': '#4a7cb8', 'horizon': '#f6cfa0'}, 'otherwise': 'rj-predio',
                       'zones': [{'fromM': a, 'toM': b, 'kind': k, **({'side': sd} if sd else {}), 'minM': h[0], 'maxM': h[1]} for a, b, sd, k, h in Z], 'split': [{'fromM': 0, 'toM': 1850, 'widthM': 24}, {'fromM': 1850, 'toM': 2550, 'widthM': 13}, {'fromM': 2550, 'toM': 5480, 'widthM': 24}, {'fromM': 5480, 'toM': 8740, 'widthM': 15}, {'fromM': 8740, 'toM': 10960, 'widthM': 11}],
                       'infill': fill, 'areas': [], 'open': [{'fromM': 0, 'toM': 1850, 'side': 'left', 'outM': 330}, {'fromM': 2550, 'toM': 5500, 'side': 'left', 'outM': 330}, {'fromM': 7700, 'toM': 8360, 'side': 'left', 'outM': 90}]}
