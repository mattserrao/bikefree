"""[athens treatment, 24 Dec 2026] The road. In the country the bare road with its middle line; in the villages kerbs and pavements; from Gerakas on the avenue: one carriageway to ride on, a planted strip, and beyond it the
other carriageway with its own pavement, as Mesogeion has it; Vasilissis Sofias undivided; Irodou Attikou narrow under its planes."""
import json, os
from athens import RODE

# from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right      ("beyond" lies level 22 m out)
ST = [
    (3, 230, 5.0, 5.5, 'stone', 5.0, 5.5, 'stone'),               # Marathon: the square of the start
    (230, 900, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),
    (4560, 4740, 3.9, 3.4, 'none', 3.9, 3.0, 'none'),             # the soldiers' tomb
    (7000, 8836, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),             # into Nea Makri (its own street, 8840-10340, is an old town's)
    (10344, 11470, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),
    (11470, 11690, 3.9, 3.0, 'none', 3.9, 3.0, 'none'),           # Mati: a few shops
    (11690, 12720, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),
    (13900, 14700, 3.9, 3.2, 'none', 3.6, 0, 'none'),             # the sea road's promenade
    (15560, 17440, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),           # the hill over Rafina
    (17440, 17760, 3.9, 3.2, 'none', 3.9, 3.2, 'none'),           # its crossroads
    (17760, 18560, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),
    (20900, 22440, 4.2, 3.0, 'stone', 4.2, 3.0, 'stone'),         # Pikermi
    (22940, 23560, 3.8, 2.2, 'none', 3.8, 2.2, 'none'),
    (24880, 25950, 3.8, 2.4, 'none', 3.8, 2.4, 'none'),
    (25950, 27960, 4.4, 3.4, 'stone', 4.4, 3.4, 'stone'),         # Pallini
    (27960, 29000, 3.9, 2.4, 'none', 3.9, 2.4, 'none'),
    (29000, 30560, 6.6, 3.6, 'stone', 6.6, 3.6, 'stone'),         # Gerakas: two lanes each way
    (30560, 30860, 6.6, 3.6, 'stone', 6.6, 3.6, 'stone'),           # Stavros, under the ring road
    (30860, 37290, 4.4, .5, 'lawn', 6.5, 4.8, 'stone'),           # Mesogeion
    (37290, 37560, 4.4, .5, 'lawn', 6.5, 4.8, 'lawn'),            # the green by the white bridge
    (37560, 38560, 4.4, .5, 'lawn', 6.5, 4.8, 'stone'),
    (38560, 38680, 6.6, 4.4, 'stone', 6.6, 4.4, 'stone'),
    (38680, 39690, 5.0, 3.6, 'stone', 6.4, 3.8, 'stone'),         # Feidippidou
    (39690, 41262, 7.4, 6.0, 'stone', 6.6, 6.0, 'stone'),         # Vasilissis Sofias
    (41262, 41726, 5.0, 4.2, 'stone', 5.0, 5.0, 'lawn'),          # Irodou Attikou, the National Garden on the right
    (41726, 41918, 6.6, 9.0, 'stone', 6.6, 9.0, 'stone'),         # the square before the stadium
]
MESO = (30860, 38560); FAR = (8.2, 16.4); WALK = (16.4, 21.0)      # the other carriageway, its pavement: metres left of the ridden road
OPEN = [(36420, 37000, 1), (36300, 36560, -1), (37020, 37560, 1), (32590, 32770, -1), (37040, 37660, -1), (39880, 40090, 1), (40440, 40560, -1), (40530, 40690, 1), (40600, 41240, -1), (41262, 41760, 1)]      # parks and squares: no row of houses there
SKIP = {30651.9, 30662.5, 30693.3, 30704.0, 38662.7, 38664.0, 38691.0, 38699.9, 39777.3, 40552.4, 41270.8, 41279.2, 41916.6}      # (a street's other end, one that runs beside the ride, or the ride's own other half)
CROSS = [120, 640, 7320, 8100, 10560, 11560, 12320, 16050, 17600, 21320, 21960, 26280, 26900, 27560, 29320, 29978, 30462, 31400, 32020, 32640, 33200, 34110, 34570, 35230, 35780, 36390, 37090, 37590, 38110, 38600, 39110, 39660, 39830, 40210, 40480, 40820, 41210, 41540, 41760]


def at(s): return next((q for q in ST if q[0] <= s < q[1]), (s, s, 3.5, 0, 'none', 3.5, 0, 'none'))
def kerb(s, sd): return at(s)[2] if sd < 0 else at(s)[5]
def walk(s, sd): return at(s)[3] if sd < 0 else at(s)[6]
def divided(s): return MESO[0] <= s < MESO[1]


def apply(S, api):
    END = api['END']
    line = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.08, 'warm': .05, 'edges': False, 'centre': 1, **o}
    S['road'].update(one=1, summer=1, wear=1.0, damp=[[0, 0], [38600, 0], [40300, .3], [41300, .42], [END, .3]], surface='fresh', markings='fr', zones=[line(0, 8840), line(8840, 10340, centre=1), line(10340, 29000), line(29000, 41918, centre=0), line(41918, END, centre=0, tone=.8, warm=.3)])
    seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/athens/junctions.json'))):
        raw, sd = q['s'], q['side']; s = round(raw * RODE, 1); w = at(s)
        if raw in SKIP or s < 24 or s > 41860 or not (w[3] if sd < 0 else w[6]) or 8800 < s < 10380 or any(a[1] == sd and abs(a[0] - s) < 24 for a in seen): continue
        if sd < 0 and 12950 < s < 14900: continue      # (the bay)
        if sd < 0 and divided(s): continue      # (they meet the other carriageway: city.py leaves their gaps open)
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 1 if s > 29000 else 0, **({'one': 1} if q['one'] else {})})
    dash = lambda a, b, lat, on=3, every=12, w=.12: {'fromM': a, 'toM': b, 'lat': lat, 'on': on, 'every': every, 'w': w}
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#77767a', 'walk': '#b3aa9a', 'kerb': '#d6d0c2', 'stone': '#aba292', 'lawn': '#7d8a48', 'junctions': [], 'crossings': CROSS, 'streets': streets, 'stops': [3, 8836, 10344, 41918],
                   'stretches': [{'fromM': a, 'toM': min(b, END), 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a, b, l, wl, bl, r, wr, br in ST],
                   'lines': [dash(24, 8830, 0), dash(10350, 28990, 0), dash(29010, 30850, 0, 10, 10.5, .13), dash(29010, 30850, 3.3), dash(29010, 30850, -3.3), dash(30870, 38550, -.9), dash(30870, 38550, 2.5), dash(38690, 39680, -1.2), dash(39700, 41250, -.35, 10, 10.5, .13), dash(39700, 41250, 3.0), dash(39700, 41250, -3.8)],
                   'asides': [{'fromM': MESO[0] + 8, 'toM': MESO[1] - 8, 'side': 'left', 'lat': list(FAR)}, {'fromM': MESO[0] + 8, 'toM': MESO[1] - 8, 'side': 'left', 'lat': [WALK[0], WALK[1] + 5], 'kind': 'stone', 'up': .09}]}
    S['andenes']['zones'] = []; S['paving'] = [q for q in S['paving'] if 8800 < q['fromM'] < 10400 or q['fromM'] > 41800] + [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#aba292', 'pattern': 'plain', 'mesh': False} for a, b, r in ((4, 230, 26), (20900, 22440, 11), (25950, 27960, 12), (29000, 30860, 24), (30860, 37000, 23), (37000, 37290, 60), (37290, 41262, 23), (41262, 41760, 14))]      # (nothing wild grows through the city's stone)
    S['streetFurniture'] = False; S['verge'].update(poles=[], posts=[])
    S['poles'] = {'side': 'left', 'spacingM': 46, 'lateralM': 7.4, 'fromM': 900, 'toM': 24800}
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [10, 26]}; S['noGantryM'] = []
