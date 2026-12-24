"""[shimanami treatment, 24 Dec 2026] Imabari as a castle town (owner, 24 Dec: "Castle town"): rows of old wooden and plastered houses closed on both sides, a cross street every 150 m or so, today's blocks on the map's own outlines behind them; the harbour basin with its quay; the street of temples."""
from shimanami import CASTLE, QUAY, frame, lap
from shimanami.road import ROWS, at, kerb, walk

REGION = {'kit': 'ky', 'walls': ['#efe9dc', '#e6ddca', '#d9cbb0', '#f1ece2', '#cbb894', '#e9e1d0', '#ddd2bd'], 'trims': [['#22355a', '#c9402e'], ['#2f4f42', '#d9632e'], ['#6b2f26', '#c9402e'], ['#22355a', '#e0d8c6'], ['#8a5a2e', '#22355a'], ['#2f5f7a', '#e2882a']], 'under': {'color': '#9a7a58', 'surface': 8}, 'wear': .05, 'walkM': 2.2}
MIX = [['omise', 'machiya', 'kura', 'machiya', 'kissa', 'ochaya', 'omise'], ['machiya', 'omise', 'hei', 'kura', 'omise', 'machiya', 'kissa'], ['kura', 'machiya', 'omise', 'ochaya', 'machiya', 'kissa', 'kura', 'omise']]


def apply(S, api):
    M = lap(); END = api['END']
    for k in ('buildings', 'farCity'): S.pop(k, None)
    S['oldTown'] = {'kit': ['models/town/town-ky.json', 'models/town/town-things.json'], **{k: v for k, v in REGION.items() if k in ('walls', 'trims', 'under', 'wear')}, 'seed': 81, 'busy': [], 'bounce': {'color': '#e6d6c0', 'k': .3},
                    'stretches': [{'fromM': a, 'toM': b, 'roadM': 3.5, 'walkM': REGION['walkM'], 'slabs': False, 'houses': MIX[i % 3]} for i, (a, b) in enumerate(ROWS)]}
    fill = lambda a, b, sd, lat, kind='kominka', w=(9, 7, 11, 8, 10): {'fromM': a, 'toM': b, 'side': sd, 'lat': lat, 'kind': kind, 'widths': list(w)}
    S['cityBlocks'] = {'seat': True, 'dusk': .12, 'streetLight': 0, 'reliefM': 34, 'chunkM': 420, 'reachM': 900, 'sky': {'top': '#4f8fd6', 'horizon': '#dfe9ee'}, 'otherwise': 'koto', 'keepStreets': True,
                       'zones': [{'fromM': 25160, 'toM': END + 1, 'kind': 'koto', 'minM': 5.2, 'maxM': 10.5}], 'split': [{'fromM': 25160, 'toM': END, 'widthM': 15}], 'leave': {'underM2': 1000000, 'outside': [[25160, END + 1]]},
                       'infill': [fill(25985, 26208, 'right', 6.6), fill(27705, 27785, 'left', 10.2), fill(27798, 28036, 'left', 10.2), fill(27705, 27872, 'right', 10.2), fill(27890, 27985, 'right', 10.2), fill(28066, 28104, 'left', 11), fill(28118, 28324, 'left', 11), fill(28338, 28386, 'left', 11)], 'areas': [], 'sights': []}
    # nothing of the map on the castle's island, its moat and the promenade, nor in the basin
    P, d, r = frame(); C = CASTLE; w = C['moat'] + 14; S['cityBlocks']['areas'].append({'drop': True, 'pts': [list(M.ll(*P(a, v)))[:2] for a, v in ((C['a'] - w, 2), (C['b'] + 260, 2), (C['b'] + 260, C['back'] + w), (C['a'] - w, C['back'] + w))]})
    S['cityBlocks']['areas'].append({'drop': True, 'pts': [list(M.spot(s, l))[:2] for s, l in ((QUAY[0] - 8, -9), (QUAY[1] + 8, -9), (QUAY[1] + 8, -160), (QUAY[0] - 8, -160))]})
