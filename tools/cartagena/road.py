"""[cartagena treatment, 23 Dec 2026] Cartagena: the road part. One carriageway from kerb to kerb, pavements to the houses' feet or the water's edge, the streets that leave it."""
import json, os
from cartagena import RODE

# from, to, kerb left, pavement left, beyond left, kerb right, pavement right, beyond right      ("beyond" lies level 22 m out; none: the ground's own, a beach or water)
ST = [
    (0, 92, 5.0, 5.0, 'stone', 3.7, 1.4, 'none'),                  # before the Clock Tower: on the right the way back from Getsemaní, 10 m off
    (92, 340, 6.4, 4.0, 'lawn', 4.6, 4.0, 'stone'),               # the Centenario park on the left
    (340, 494, 4.2, 3.4, 'stone', 4.2, 3.4, 'stone'),             # Media Luna
    (594, 700, 4.4, 3.2, 'stone', 4.4, 3.2, 'none'),
    (700, 900, 4.4, 3.2, 'none', 4.4, 3.2, 'none'),               # the bridge road between two lagoons
    (900, 1500, 4.8, 4.2, 'lawn', 4.8, 4.0, 'lawn'),             # round the foot of San Felipe
    (1500, 2290, 4.8, 3.4, 'lawn', 4.8, 3.4, 'lawn'),             # beside the channel
    (2290, 3725, 3.6, 2.2, 'lawn', 3.6, 2.2, 'lawn'),             # Manga's streets of villas
    (3725, 4565, 4.2, 4.6, 'none', 3.6, 2.2, 'lawn'),             # its bay front
    (4565, 4735, 4.4, 3.0, 'lawn', 4.4, 3.0, 'lawn'),
    (4735, 5087, 4.0, 2.4, 'none', 4.0, 2.4, 'none'),             # Puente Román
    (5821, 5955, 4.0, 3.0, 'stone', 4.0, 3.0, 'stone'),           # Calle del Arsenal
    (5955, 6046, 4.8, 5.0, 'stone', 3.7, 1.4, 'none'),
    (6046, 6180, 4.8, 5.0, 'stone', 4.8, 5.0, 'stone'),
    (6180, 6655, 4.6, 4.4, 'lawn', 4.6, 4.0, 'lawn'),             # the marina on the left, the wall on the right
    (6655, 6685, 4.4, 2.6, 'lawn', 4.4, 2.6, 'lawn'),           # where the lap crosses itself: each kerb ends where it meets the other road's, so the two make clean corners (on whole fives: the avenue is laid in pieces of 2.5 m, 5 on Light, and a change within one is drawn as a spike)
    (6685, 6695, 4.4, 2.6, 'lawn', 3.5, 0, 'none'),
    (6695, 6705, 3.5, 0, 'none', 3.5, 0, 'none'),
    (6705, 6715, 3.5, 0, 'none', 4.4, 2.6, 'lawn'),
    (6715, 6765, 4.4, 2.6, 'lawn', 4.4, 2.6, 'lawn'),
    (6765, 7065, 4.4, 2.6, 'lawn', 4.6, 5.0, 'none'),
    (7065, 9235, 6.5, 3.6, 'stone', 4.6, 5.4, 'none'),            # Bocagrande: the towers left, the beach right
    (9235, 9490, 4.4, 3.8, 'stone', 4.4, 3.8, 'stone'),           # the turn into El Laguito
    (9490, 10205, 4.2, 3.2, 'stone', 6.4, 3.4, 'stone'),
    (10205, 11215, 6.4, 3.6, 'stone', 4.2, 4.6, 'none'),          # Avenida Chile along the bay
    (11215, 12275, 6.7, 3.6, 'stone', 6.7, 3.6, 'stone'),         # San Martín
    (12275, 12540, 4.4, 2.6, 'lawn', 4.4, 3.4, 'lawn'),
    (12540, 12570, 4.4, 2.6, 'lawn', 4.4, 2.6, 'lawn'),
    (12570, 12580, 3.5, 0, 'none', 4.4, 2.6, 'lawn'),
    (12580, 12590, 3.5, 0, 'none', 3.5, 0, 'none'),
    (12590, 12595, 4.4, 2.6, 'lawn', 3.5, 0, 'none'),
    (12595, 12665, 4.4, 2.6, 'lawn', 4.4, 2.6, 'lawn'),
    (12665, 14600, 4.6, 4.4, 'none', 4.6, 3.0, 'lawn'),           # Santander, between the sea and the wall
    (14600, 15314, 4.4, 3.2, 'lawn', 4.4, 3.2, 'lawn'),
    (16608, 16682, 4.0, 5.0, 'stone', 4.0, 5.0, 'stone'),         # Plaza de los Coches (the ride turns back on itself at its end: nothing is laid by the metres there)
]
SKIP = {1, 13023.9, 5109.6, 5670.2, 9258.5, 9319.6, 9382.7, 9915.5, 10245.1, 10657.1, 11213.1, 11346.6, 11445.6, 12745.6, 12828.2, 14640.0, 14777.6, 14892.9, 15071.8}      # (a street's other end, one that runs beside the lap, or a slip road)
CROSS = [330, 980, 1440, 2330, 2860, 3340, 3735, 4560, 5880, 6130, 7160, 7620, 8200, 8850, 9250, 9480, 9930, 10190, 10700, 11230, 11680, 12140, 13280, 14100, 15110]


def at(s): return next((q for q in ST if q[0] <= s < q[1]), None)
def kerb(s, sd): q = at(s); return (q[2] if sd < 0 else q[5]) if q else 3.5
def walk(s, sd): q = at(s); return (q[3] if sd < 0 else q[6]) if q else 2.2


def apply(S, api):
    END = api['END']; seen, streets = [], []
    for q in json.load(open(os.path.join(api['ROOT'], 'tools/cartagena/junctions.json'))):
        s, sd = round(q['s'] * RODE, 1), q['side']; k = at(s)
        if q['s'] in SKIP or not k or s < 100 or s > END - 60 or 4735 < s < 5100 or 5940 < s < 6100 or 6640 < s < 7070 or 12270 < s < 12670 or walk(s, sd) == 0 or any(a[1] == sd and abs(a[0] - s) < 17 for a in seen): continue
        if sd > 0 and (7065 < s < 9235 or 10205 < s < 11215) or sd < 0 and (3725 < s < 4565 or 12665 < s < 14600): continue      # (water there)
        seen.append((s, sd)); streets.append({'s': s, 'side': sd, 'name': q['name'], 'hw': min(q['hw'], 5.2), 'L': q['L'], 'way': q['way'], 'cars': 0 if s < 1000 or s > 14600 else 1, **({'one': 1} if q['one'] else {})})
    sett = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'cobble', 'tone': 1.08, 'warm': 0, 'edges': False, 'centre': 0}; tar = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.15, 'warm': 0, 'edges': False, 'centre': 0}
    S['road'].update(one=1, summer=1, sett=[.2, .14], arch=0, wear=1.12, damp=[[0, .1], [9000, .12], [12600, .3], [14800, .5], [END, .55]], surface='fresh', zones=[sett(0, 60), tar(60, 5087), sett(5087, 5821), tar(5821, 15314), sett(15314, END)]); S['road'].pop('tint', None)      # (the lanes of Getsemaní and the walled town in setts)
    L = [{'fromM': a, 'toM': b, 'lat': 0, 'on': 3, 'every': 9, 'w': .13} for a, b in ((96, 490), (598, 2285), (2300, 3720), (3730, 5080), (5826, 5955), (6060, 6684), (6718, 9230), (9240, 12566), (12600, 15310))]
    S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 1100, 'asphalt': '#7a7772', 'walk': '#bfb09a', 'kerb': '#d8cfbd', 'stone': '#b9a88e', 'lawn': '#6f8f45', 'gravel': '#d8c090', 'junctions': [], 'crossings': CROSS, 'streets': streets, 'lines': L, 'noPaint': [[5080, 5830], [15300, END]],
                   'stretches': [{'fromM': a, 'toM': min(b, END), 'left': l, 'walkL': wl, 'beyondL': bl, 'right': r, 'walkR': wr, 'beyondR': br} for a, b, l, wl, bl, r, wr, br in ST], 'stops': [0, 494, 594, 5087, 5821, 6685, 6695, 6705, 6715, 12570, 12580, 12590, 12595, 15314, 16608, 16682, END], 'sills': [5087, 5821, 15314]}
    sand = lambda a, b, r: {'fromM': a, 'toM': b, 'reachM': r, 'color': '#dcc79c', 'pattern': 'plain', 'cellM': 5}; plaza = lambda a, b, r, c: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'slab', 'cellM': 4}
    green = lambda a, b: {'fromM': a, 'toM': b, 'reachM': 30, 'color': '#6f8f45', 'pattern': 'plain', 'cellM': 5}
    S['paving'] = [plaza(0, 60, 60, '#b8a68c'), plaza(5100, 5815, 26, '#a89680'), plaza(5930, 6180, 60, '#b8a68c'), green(6680, 6725), green(12560, 12606), sand(6775, 9240, 78), plaza(15320, 16570, 30, '#ac9a82'), plaza(16570, END, 48, '#b4a288')]
    S['andenes']['zones'] = []; S['streetFurniture'] = False; S['groundMesh'].update(easeM=[8, 18]); S['verge'].update(poles=[], posts=[]); S.pop('poles', None)
