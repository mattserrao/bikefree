"""Rio's road: one carriageway from kerb to kerb, the beach fronts' wide promenades, the pavements to the houses' feet, the streets that leave it; and from Horto up a park road with moss at its edges."""
import json, os
from . import RODE

# from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right      ("beyond" lies level behind the pavement; none: the ground's own, a beach or a slope)
ST = [
    (0, 1850, 4.8, 9.6, 'none', 6.6, 4.6, 'stone'),               # Copacabana: the promenade and the sand on the left
    (1850, 2550, 4.6, 3.6, 'stone', 4.6, 3.6, 'stone'),           # the street through to Arpoador
    (2550, 5480, 4.8, 9.6, 'none', 6.6, 4.6, 'stone'),            # Ipanema and Leblon
    (5480, 5540, 4.8, 5.0, 'stone', 4.8, 4.6, 'stone'),
    (5540, 6990, 4.6, 3.8, 'stone', 6.4, 3.8, 'stone'),           # Leblon's streets
    (6990, 7110, 5.2, 4.4, 'stone', 5.2, 4.4, 'lawn'),            # the square at the racecourse
    (7110, 7700, 4.6, 3.8, 'stone', 4.8, 3.8, 'lawn'),
    (7700, 8360, 4.8, 5.4, 'lawn', 6.4, 3.8, 'stone'),            # along the Botanical Garden
    (8360, 8740, 4.6, 3.6, 'stone', 6.4, 3.8, 'stone'),
    (8740, 10900, 3.9, 2.2, 'stone', 3.9, 2.2, 'stone'),          # up and over to Horto
    (10900, 10960, 3.9, 2.2, 'none', 3.9, 2.2, 'none'),           # its last houses, to the forest's gate
]
CROSS = [8, 340, 735, 1110, 1500, 1840, 2210, 2740, 3200, 3640, 4070, 4505, 4905, 5270, 5560, 5895, 6330, 6990, 7470, 7985, 8330, 8900, 9500, 10515]
SKIP = [(0, 1), (2544, -1), (7465, 1), (7919, 1), (8723, -1), (9573, 1), (11489, -1)]      # (a street's other end, one that runs beside the ride)


def at(s): return next((q for q in ST if q[0] <= s < q[1]), None)
def kerb(s, sd): q = at(s); return (q[2] if sd < 0 else q[5]) if q else 3.4
def walk(s, sd): q = at(s); return (q[3] if sd < 0 else q[6]) if q else 0
edge = lambda s, sd: kerb(s, sd) + walk(s, sd)


def apply(S, api):
    END = api['END']; seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/rio/junctions.json'))):
        s, sd = round(q['s'] * RODE, 1), q['side']; k = at(s)
        if any(abs(s - a) < 2.5 and sd == b for a, b in SKIP) or not k or s < 60 or s > 10900 or sd < 0 and (s < 1850 or 2550 < s < 5540 or 7700 < s < 8360) or any(a[1] == sd and abs(a[0] - s) < 17 for a in seen): continue
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 1 if s < 8400 else 0, **({'one': 1} if q['one'] else {})})
    tar = lambda a, b, tone=1.12, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': tone, 'warm': .02, 'edges': False, 'centre': 0, **o}
    S['road'].update(one=1, oneToM=10960, summer=1, wear=1.10, damp=[[0, 0], [10800, 0], [11600, .34], [13300, .38], [14400, .16], [END, .2]], surface='fresh', markings='fr', zones=[tar(0, 8740), tar(8740, 10960, 1.06), tar(10960, END, 1.0, centre=.9, patches=.25)]); S['road'].pop('tint', None)
    dash = lambda a, b: {'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 9, 'w': .13}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'openEnd': 1, 'chunkM': 640, 'asphalt': '#77756f', 'walk': '#cfc5b2', 'kerb': '#ddd6c6', 'stone': '#bdb19b', 'lawn': '#5f8a3f', 'gravel': '#d8c090', 'junctions': [], 'crossings': CROSS, 'streets': streets,
                   'lines': [dash(a + 14, b - 14) for a, b in ((0, 1850), (1850, 2550), (2550, 5480), (5540, 6990), (7110, 8360), (8360, 8740), (8740, 10960))], 'noPaint': [],
                   'stretches': [{'fromM': a, 'toM': b, 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a, b, l, wl, bl, r, wr, br in ST], 'stops': sorted({a for a, *_ in ST} | {10960})}
    sand = lambda a, b, r: {'fromM': a, 'toM': b, 'reachM': r, 'color': '#f4e6c4', 'pattern': 'plain', 'cellM': 5, 'side': 'left'}
    S['paving'] = [sand(0, 1850, 92), sand(2560, 5490, 82)] + [{'fromM': a, 'toM': b, 'reachM': 32 if b - a > 300 or a < 8000 else 13, 'color': c, 'pattern': 'plain', 'cellM': 5} for a, b, c in ((1862, 2548, '#b9ac96'), (5500, 7690, '#b9ac96'), (8370, 8630, '#ab9f88'), (8830, 10904, '#ab9f88'))]
    S['andenes']['zones'] = []; S['streetFurniture'] = False; S['groundMesh'].update(easeM=[8, 18]); S['verge'].update(poles=[], posts=[]); S.pop('poles', None)
