"""[shimanami treatment, 24 Dec 2026] The road. On the islands bare asphalt with its middle line; from the edge of Imabari on, kerbs, pavements and side streets between the closed rows of old houses (town.py), the quay of the harbour basin, the cherry avenue and the promenade along the moat."""
import json, math, os
from shimanami import QUAY, RODE, TOWN, lap

# closed rows of old houses, both sides, from metre to metre; between two of them a cross street
ROWS = [(25176, 25420), (25446, 25566), (25592, 25760), (25786, 25962), (26222, 26390), (26416, 26560), (26586, 26760), (26786, 26916), (27134, 27380), (27406, 27626)]
# kerbs and pavements between them: from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right
ST = [(25140, 25176, 3.6, 2.4, 'none', 3.6, 2.4, 'none'), (25962, 25985, 3.6, 2.4, 'none', 3.6, 2.4, 'none'), (25985, 26205, 3.6, 8.2, 'none', 3.6, 2.6, 'none'), (26205, 26222, 3.6, 2.4, 'none', 3.6, 2.4, 'none'), (26916, 27134, 3.6, 2.4, 'none', 3.6, 2.4, 'none'),
      (27626, 27700, 3.6, 3.0, 'none', 3.6, 3.0, 'none'), (27700, 28040, 4.2, 7.6, 'none', 4.2, 4.0, 'none'), (28040, 28388, 4.2, 7.6, 'none', 4.2, 8.0, 'none')]
ST += [(b, c, 3.6, 2.4, 'none', 3.6, 2.4, 'none') for (_, b), (c, _) in zip(ROWS, ROWS[1:]) if c - b < 40]; ST.sort()
CROSS = [25433, 25579, 25773, 25974, 26213, 26403, 26573, 26773, 27020, 27393, 27640, 27930, 28240]
# side streets: metre, side (0: both), half width
SIDE = [(25433, 0, 2.9), (25579, 1, 3.4), (25579, -1, 2.9), (25773, 0, 2.9), (26403, 0, 2.9), (26573, 0, 2.9), (26773, 0, 2.9), (27393, 1, 4.0), (27393, -1, 2.9), (27640, 0, 3.6), (27790, -1, 2.9), (27880, 1, 2.9), (28110, -1, 3.2), (28330, -1, 2.9)]


def at(s): return next((q for q in ST if q[0] <= s < q[1]), (s, s, 3.5, 0, 'none', 3.5, 0, 'none'))
def kerb(s, sd): return at(s)[2] if sd < 0 else at(s)[5]
def walk(s, sd): return at(s)[3] if sd < 0 else at(s)[6]
def in_row(s, pad=0): return any(a - pad < s < b + pad for a, b in ROWS)


def apply(S, api):
    M = lap(); END = api['END']; Z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.1, 'warm': .05, 'edges': False, 'centre': 1, **o}
    S['road'].update(one=1, summer=1, wear=1.0, damp=0, surface='fresh', markings='fr', zones=[Z(0, 2700, pavedM=6.4), Z(2700, 16700, tone=1.12, pavedM=6.4), Z(16700, 22700, pavedM=6.6), Z(22700, 27700, tone=1.0), Z(27700, END, tone=1.0, centre=0)])
    streets = []
    for s, side, hw in SIDE:
        for sd in ((-1, 1) if side == 0 else (side,)):
            L = 84; way = [[round(float(v), 2) for v in M.off(s, sd * l)] for l in (0, 28, 56, 84, 112)]; streets.append({'s': s, 'side': sd, 'name': '', 'hw': hw, 'L': L, 'way': way, 'cars': 1})
    dash = lambda a, b, lat, on=3, every=12, w=.12: {'fromM': a, 'toM': b, 'lat': lat, 'on': on, 'every': every, 'w': w}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'chunkM': 420, 'asphalt': '#7b7a7c', 'walk': '#b9b3a6', 'kerb': '#d3cec2', 'stone': '#aea799', 'lawn': '#7d8c4a', 'junctions': [], 'crossings': CROSS, 'streets': streets, 'stops': [ST[0][0], ST[-1][1]] + [x for q in ROWS for x in q],
                   'stretches': [{'fromM': a, 'toM': b, 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a, b, l, wl, bl, r, wr, br in ST], 'lines': []}
    S['andenes']['zones'] = []; S['streetFurniture'] = False; S['frontRow'] = {'sets': []}
    S['paving'] = [q for q in S['paving'] if q['fromM'] < 200] + [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#aea799', 'pattern': 'plain', 'mesh': False} for a, b, r in ((25140, 25985, 15), (25985, 26205, 12.4), (26205, 27700, 15), (27700, 28040, 18), (28040, 28392, 17))]
    S['mountainRoad']['guardwalls'] = [q for q in S['mountainRoad']['guardwalls']]; S['poles'] = {'side': 'left', 'spacingM': 40, 'lateralM': 6.4, 'fromM': 2800, 'toM': 14100}
    S['mountainRoad']['chevrons'] = {**S['mountainRoad']['chevrons'], 'toM': 25000}
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [8, 28]}
