"""The road: one surface the whole way, a middle line; from Camps Bay on, kerbs and pavements, the streets that leave it, walls that hold Clifton's hillside."""
import json, os

# from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right
ST = [
    (21650, 22700, 4.0, 1.8, 'none', 4.0, 2.2, 'none'),          # Bakoven
    (22700, 22960, 4.2, 2.0, 'lawn', 4.2, 2.4, 'none'),
    (22960, 23960, 5.6, 4.6, 'none', 5.6, 4.6, 'stone'),         # Camps Bay: the beach left, the cafés right
    (23960, 24260, 4.2, 2.2, 'none', 4.2, 2.6, 'none'),
    (24260, 26880, 4.0, 1.8, 'none', 4.0, 2.2, 'none'),          # Clifton, cut into the hill
    (26880, 27980, 4.6, 3.0, 'stone', 4.6, 3.0, 'stone'),        # between the houses of Bantry Bay and Sea Point
    (27980, 29900, 5.6, 6.0, 'lawn', 5.6, 3.6, 'stone'),         # Beach Road and its promenade
    (29900, 30380, 5.0, 4.0, 'lawn', 5.0, 4.0, 'lawn'),          # Green Point
]
CROSS = [23060, 23330, 23640, 23900, 27010, 27420, 27900, 28140, 28500, 28880, 29210, 29560]
SKIP = {24671.0, 24701.5, 27094.1, 27240.4, 27244.8, 27272.7, 30339.2}      # (a street's other end, or one that folds back beside the road)


def at(s): return next((q for q in ST if q[0] <= s < q[1]), None)
def kerb(s, sd): q = at(s); return (q[2] if sd < 0 else q[5]) if q else 3.5
def walk(s, sd): q = at(s); return (q[3] if sd < 0 else q[6]) if q else 1.5


def apply(S, api):
    END = api['END']; w = lambda a, b, tone, warm: {'pavedM': 6.7, 'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': tone, 'warm': warm, 'edges': False, 'centre': 0 if b <= 21650 else 1}
    S['road'].update(one=1, oneFromM=21650, summer=1, wear=1.05, damp=[[0, 0], [26000, 0], [28200, .28], [END, .42]], surface='fresh', markings='fr', zones=[w(0, 1500, 1.18, .10), w(1500, 9300, 1.10, .06), w(9300, 21650, 1.16, .08), w(21650, END, 1.08, .04)])
    seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/chapmans/junctions.json'))):
        s, sd = q['s'], q['side']
        if s < 21670 or s > END - 60 or s in SKIP or not at(s) or any(a[1] == sd and abs(a[0] - s) < 18 for a in seen): continue
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 1 if s > 26900 else 0, **({'one': 1} if q['one'] else {})})
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'chunkM': 640, 'asphalt': '#77756f', 'walk': '#c9b99e', 'kerb': '#ddd4c2', 'stone': '#bfae93', 'lawn': '#74884a', 'junctions': [], 'crossings': CROSS, 'streets': streets, 'stops': [21650, 30380],
                   'stretches': [{'fromM': a, 'toM': b, 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a, b, l, wl, bl, r, wr, br in ST],
                   'lines': [{'fromM': 6, 'toM': 21650, 'lat': 0, 'on': 3, 'every': 9, 'w': .13}, {'fromM': 21654, 'toM': END - 6, 'lat': 0, 'on': 3, 'every': 9, 'w': .13}]}
    S['bankWalls'] = [{'fromM': 23970, 'toM': 26876, 'side': 'right', 'minM': .5, 'maxM': 3.0, 'parapetM': 0, 'color': '#d8cbb2', 'cap': '#f0e9da', 'bed': '#66753f'}, {'fromM': 21660, 'toM': 22690, 'side': 'right', 'minM': .5, 'maxM': 3.0, 'parapetM': 0, 'color': '#d8cbb2', 'cap': '#f0e9da', 'bed': '#66753f'}, {'fromM': 23970, 'toM': 26876, 'side': 'left', 'minM': .6, 'maxM': 2.2, 'parapetM': .85, 'color': '#e4dac4', 'cap': '#f4eee0', 'bed': '#66753f'}]
    S['mountainRoad']['guardwalls'] = [g for g in S['mountainRoad']['guardwalls'] if g['fromM'] < 24000]
    for g in S['mountainRoad']['guardwalls']: g.update(toM=min(g['toM'], 21640))
    S['verge']['rails'] = False; S['streetFurniture'] = False
    S['andenes'].update(zones=[], streetsM=0); S['paving'] = [q for q in S['paving'] if q['toM'] < 14000 and q.get('pattern') != 'slab' or q['toM'] < 100]
    sand = lambda a, b, r: {'fromM': a, 'toM': b, 'reachM': r, 'color': '#ecdcba', 'pattern': 'plain', 'cellM': 5}
    S['paving'] += [sand(22985, 23935, 118), {'fromM': 30200, 'toM': END, 'reachM': 150, 'color': '#74884a', 'pattern': 'plain', 'cellM': 6}]      # (Green Point's lawns, on past the line)
    S['niches'] = [{'atM': 23812, 'side': 'right', 'halfM': 74, 'deepM': 17}]      # (level ground before the shops there: the hill came up through the paving)
    S['groundMesh'].update(easeM=[8, 24])
