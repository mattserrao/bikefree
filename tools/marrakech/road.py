"""Marrakech's road: one warm grey carriageway from kerb to kerb, terracotta paving, and behind it stone in the squares and grass in the gardens; the streets that leave it."""
import json, os
from . import RODE, SQ1, SQ0, lap

# from, to · right: kerb (m from the middle), pavement, what lies beyond · left: the same
ST = [
    (0, 250, 5.0, 6.0, 'stone', 5.0, 6.0, 'stone'),            # the great square
    (250, 830, 4.8, 3.2, 'lawn', 4.8, 3.2, 'lawn'),            # gardens under the tower
    (830, 910, 5.0, 2.0, 'stone', 5.0, 2.0, 'stone'),          # Bab Nkob
    (910, 1540, 4.8, 3.0, 'lawn', 4.8, 3.2, 'lawn'),           # under the west walls
    (1540, 1700, 4.8, 5.4, 'stone', 4.8, 5.4, 'stone'),        # Bab Doukkala
    (1700, 2290, 4.8, 5.0, 'stone', 4.8, 5.0, 'stone'),        # the red arcades
    (2290, 3010, 4.6, 2.4, 'lawn', 4.6, 2.4, 'lawn'),          # palms, the blue garden
    (3010, 3290, 4.6, 3.0, 'lawn', 4.6, 2.4, 'lawn'),          # the north walls
    (3290, 3560, 4.8, 2.2, 'stone', 4.8, 2.2, 'stone'),        # Bab el Khemis
    (3560, 4170, 4.4, 2.0, 'none', 4.4, 2.0, 'none'),          # the dry river, the potters
    (4170, 4960, 4.6, 3.0, 'lawn', 4.6, 2.4, 'none'),          # between two walls
    (4960, 5130, 4.8, 5.0, 'stone', 4.8, 5.0, 'stone'),        # Bab Debbagh, the tanners
    (5130, 5690, 4.6, 3.0, 'lawn', 4.6, 2.4, 'none'),          # under the ramparts
    (5690, 5800, 4.8, 5.0, 'stone', 4.8, 5.0, 'stone'),        # Bab Aylan
    (5800, 6410, 4.6, 3.0, 'lawn', 4.6, 2.4, 'lawn'),
    (6410, 7640, 4.4, 2.0, 'none', 4.4, 2.0, 'none'),          # olives, the pool
    (7640, 7740, 5.0, 2.0, 'stone', 5.0, 2.0, 'stone'),        # Bab Ahmar
    (7740, 8390, 4.8, 2.2, 'lawn', 4.8, 2.2, 'lawn'),          # into the sunset
    (8390, SQ0, 3.9, 2.1, 'stone', 3.9, 2.1, 'stone'),         # the lanes, the covered market
    (SQ0, 10360, 5.0, 6.0, 'stone', 5.0, 6.0, 'stone'),        # the great square
]
def at(s): return next((q for q in ST if q[0] <= s < q[1]), ST[-1])
def kerb(s, sd): q = at(s % 10346); return q[2] if sd > 0 else q[5]
def walk(s, sd): q = at(s % 10346); return q[3] if sd > 0 else q[6]
edge = lambda s, sd: kerb(s, sd) + walk(s, sd)
KEEP = {335, 477, 889, 1538, 1649, 1843, 2058, 2243, 3444, 7529, 8480, 8589, 9478, 9788, 9956}      # (streets that leave; those that would break a wall or the market stay shut)
CROSS = [320, 560, 800, 1000, 1300, 1580, 1760, 1960, 2170, 2400, 2700, 3060, 3300, 3400, 4960, 5090, 5700, 5790, 6400, 7650, 7760, 8420, 9450, 9560, 9900, 10110]


def streets():
    out = []
    for q in json.load(open(os.path.join(os.path.dirname(__file__), 'junctions.json'))):
        s, sd = q['s'] * RODE, q['side']
        if not any(abs(s - k) < 1.5 for k in KEEP) or any(o['side'] == sd and abs(o['s'] - s) < 24 for o in out): continue
        out.append({'s': round(s, 1), 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 4.6), 'L': q['L'], 'way': q['way'], 'cars': 0, **({'one': 1} if q['one'] else {})})
    return sorted(out, key=lambda q: q['s'])


def apply(S, api):
    END = api['END']
    for k in ('andenes', 'buildingKit', 'homes', 'frontRow', 'poles'): S.pop(k, None)
    z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.06, 'warm': .08, 'edges': False, 'centre': 0, **o}
    S['road'].update(one=1, summer=1, wear=.80, damp=[[0, .02], [7600, .04], [9000, .22], [9900, .34], [END, .40]], surface='fresh', markings='fr', zones=[z(0, END)]); S['road'].pop('tint', None)
    dash = lambda a, b, lat=0, on=3, every=9, w=.12: {'fromM': a, 'toM': b, 'lat': lat, 'on': on, 'every': every, 'w': w}
    st = [dict(fromM=a, toM=min(b, END), right=r, walkR=wr, beyondR=br, left=l, walkL=wl, beyondL=bl) for a, b, r, wr, br, l, wl, bl in ST]
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#706b67', 'walk': '#b98a70', 'kerb': '#e0cdb6', 'stone': '#bd8f74', 'lawn': '#6d7c3c', 'paintTone': '#ead9ba', 'cleanLawn': 1, 'junctions': [], 'crossings': CROSS, 'streets': streets(), 'stretches': st, 'stops': [],
                   'lines': [dash(a, b) for a, b in ((262, 8380), (9520, 10070))], 'asides': [], 'lawns': []}
    pv = lambda a, b, r, c='#a9765a', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, 'mesh': False, 'town': False, **o}      # (the ground's own colour under it: beaten red earth)
    S['paving'] = [pv(0, 250, 120, '#b4866c'), pv(250, 830, 16), pv(830, 910, 40), pv(910, 1540, 40), pv(1540, 1700, 40), pv(1700, 2290, 24), pv(3010, 3290, 30), pv(3290, 3560, 60), pv(4170, 5800, 40, side='right'), pv(4960, 5130, 60, side='left'), pv(5690, 5800, 40, side='left'), pv(7640, 7740, 30), pv(8390, SQ0, 14), pv(SQ0, END, 120, '#b4866c')]
    S['groundMesh'] = {'fineCells': 32, 'fineRoad': True, 'easeM': [10, 26]}; S['noGantryM'] = [120, 830, 3300, 7650, 9480]; S['verge'].update(markers=None, poles=[], posts=[], debris=[]); S['streetFurniture'] = False
