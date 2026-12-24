"""[shimanami treatment, 24 Dec 2026] Imabari as a castle town (owner, 24 Dec: "Castle town"): rows of old wooden and plastered houses closed on both sides, a cross street every 150 m or so, today's blocks on the map's own outlines behind them; the harbour basin with its quay; the street of temples."""
from shimanami import CASTLE, QUAY, frame, lap
from shimanami.road import ROWS, at, kerb, walk

REGION = {'kit': 'ky', 'walls': ['#efe9dc', '#e6ddca', '#d9cbb0', '#f1ece2', '#cbb894', '#e9e1d0', '#ddd2bd'], 'trims': [['#22355a', '#c9402e'], ['#2f4f42', '#d9632e'], ['#6b2f26', '#c9402e'], ['#22355a', '#e0d8c6'], ['#8a5a2e', '#22355a'], ['#2f5f7a', '#e2882a']], 'under': {'color': '#9a7a58', 'surface': 8}, 'wear': .05, 'walkM': 2.2}
MIX = [['omise', 'machiya', 'kura', 'ochaya'], ['machiya', 'omise', 'kissa', 'ochaya'], ['kura', 'machiya', 'omise', 'ochaya', 'kissa']]

# one side only, behind the avenue's own pavement: from, to, side, kerb, pavement
ONE = [(27652, 27696, 'left', 3.6, 3.0), (27652, 27696, 'right', 3.6, 3.0), (25992, 26200, 'right', 3.6, 2.6), (27706, 27774, 'left', 4.2, 7.6), (27806, 28030, 'left', 4.2, 7.6), (28070, 28092, 'left', 4.2, 7.6), (28128, 28314, 'left', 4.2, 7.6), (28346, 28386, 'left', 4.2, 7.6)]


def apply(S, api):
    M = lap(); END = api['END']
    for k in ('buildings', 'farCity'): S.pop(k, None)
    S['oldTown'] = {'kit': ['models/town/town-ky.json', 'models/town/town-things.json'], **{k: v for k, v in REGION.items() if k in ('walls', 'trims', 'under', 'wear')}, 'seed': 81, 'busy': [], 'bounce': {'color': '#e6d6c0', 'k': .3},
                    'stretches': [{'fromM': a, 'toM': b, 'roadM': 3.5, 'walkM': REGION['walkM'], 'slabs': False, 'houses': MIX[i % 3]} for i, (a, b) in enumerate(ROWS)] +
                                 [{'fromM': a, 'toM': b, 'sides': [sd], 'pave': False, 'roadM': k, 'walkM': w, 'slabs': False, 'houses': MIX[i % 3]} for i, (a, b, sd, k, w) in enumerate(ONE)]}
    fill = lambda a, b, sd, lat, kind='kominka', w=(9, 7, 11, 8, 10): {'fromM': a, 'toM': b, 'side': sd, 'lat': lat, 'kind': kind, 'widths': list(w)}
    S['cityBlocks'] = {'seat': True, 'dusk': .12, 'streetLight': 0, 'reliefM': 34, 'chunkM': 420, 'reachM': 900, 'sky': {'top': '#4f8fd6', 'horizon': '#dfe9ee'}, 'otherwise': 'koto', 'keepStreets': True,
                       'zones': [{'fromM': 25160, 'toM': END + 1, 'kind': 'koto', 'minM': 5.2, 'maxM': 10.5}], 'split': [{'fromM': 25160, 'toM': END, 'widthM': 15}], 'leave': {'underM2': 1000000, 'outside': [[25160, END + 1]]},
                       'infill': [], 'areas': [], 'sights': []}
    # a corner house closes each end of a row: dressed on the side street too
    items = S['street']['items']
    for i, (a, b) in enumerate(ROWS):
        for sd in ('left', 'right'):
            for j, s in enumerate((a - 2.35, b - .7)): items.append({'asset': f'kadoya{(i + j + (sd == "left")) % 3}', 'atM': round(s, 1), 'side': sd, 'lat': 5.45, 'r': .5, 'foot': False})
    for i, (a, b, sd, k, w) in enumerate(ONE):
        for j, s in enumerate((a - 2.35, b - .7)): s < 28384 and items.append({'asset': f'kadoya{(i + j) % 3}', 'atM': round(s, 1), 'side': sd, 'lat': round(k + w - .25, 2), 'r': .5, 'foot': False})
    # low wooden houses near the road, today's blocks behind them
    for a in range(25160, 28392, 150):
        b = min(a + 150, 28391); S['cityBlocks']['areas'].append({'kind': 'kominka', 'maxM': 7.5, 'pts': [list(M.spot(s, l))[:2] for s, l in ((a, -46), (b, -46), (b, 46), (a, 46))]})
    # our own rows stand along the road: the map's outlines there go
    for a in range(25160, 28392, 75): b = min(a + 75, 28391); S['cityBlocks']['areas'].insert(0, {'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in ((a, -20), (b, -20), (b, 20), (a, 20))]})
    for s, sd, asset, lat in ((26946, 'left', 'hondo', 13), (27092, 'left', 'hondo', 13), (27050, 'left', 'sanju', 21), (26988, 'right', 'hondo', 13), (27052, 'right', 'hondo', 13.5)): items.append({'asset': asset, 'atM': s, 'side': sd, 'lat': lat, 'r': .5, 'foot': False}); q = 8.5 if asset == 'sanju' else 13; S['cityBlocks']['areas'].insert(0, {'drop': True, 'pts': [list(M.spot(s + a, (1 if sd == 'right' else -1) * l))[:2] for a, l in ((-q, 10), (q, 10), (q, 40), (-q, 40))]})
    # the street of temples: walls, their roofs and cherries behind
    S['place'] = [q for q in S['place'] if q['asset'] != 'jp_tera']
    for sd, gates in (('left', (26946, 27092)), ('right', (26988, 27052))):
        for s in range(26921, 27131, 4):
            if abs(s - 27020) > 5 and all(abs(s - g) > 3.6 for g in gates): items.append({'asset': 'dobei', 'atM': s, 'side': sd, 'lat': 6.5, 'r': .5, 'foot': False})
        for g in gates: items.append({'asset': 'sanmon', 'atM': g, 'side': sd, 'lat': 6.6, 'r': .5, 'foot': False})
    # behind the temples only gardens; right of the last straight the castle's park, open to the keep; at the bend a temple hall closes the view
    drop = lambda *P_: S['cityBlocks']['areas'].insert(0, {'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in P_]})
    drop((26912, -78), (27134, -78), (27134, 78), (26912, 78)); drop((27690, -2), (27990, -2), (27990, 230), (27690, 230)); drop((27990, -70), (28062, -70), (28062, 60), (27990, 60)); drop((25085, -40), (25165, -40), (25165, 40), (25085, 40))
    items.append({'asset': 'hondo', 'atM': 28046, 'side': 'left', 'lat': 21, 'r': .5, 'foot': False}); items.append({'asset': 'kidomon', 'atM': 25150, 'side': 'right', 'lat': 0, 'r': .1, 'face': 'along', 'foot': False})
    for k in range(16):
        s = 27712 + k * 17
        items.append({'asset': 'niwa1', 'atM': s, 'side': 'right', 'lat': 10.4, 'r': .5, 'rot': 0, 'foot': False}); items.append({'asset': 'toro', 'atM': s + 8.5, 'side': 'right', 'lat': 9.6, 'r': .5})
        if k % 2: items.append({'asset': 'hanami', 'atM': s + 5, 'side': 'right', 'lat': 15 + (k * 7) % 9, 'r': 1})
    # nothing of the map on the castle's island, its moat and the promenade, nor in the basin
    P, d, r = frame(); C = CASTLE; w = C['moat'] + 14; S['cityBlocks']['areas'].insert(0, {'drop': True, 'pts': [list(M.ll(*P(a, v)))[:2] for a, v in ((C['a'] - w, 2), (C['b'] + 260, 2), (C['b'] + 260, C['back'] + w), (C['a'] - w, C['back'] + w))]})
    S['cityBlocks']['areas'].insert(0, {'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in ((QUAY[0] - 8, -9), (QUAY[1] + 8, -9), (QUAY[1] + 8, -160), (QUAY[0] - 8, -160))]})
