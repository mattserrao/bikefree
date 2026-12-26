"""[london treatment, 23 Dec 2026] London: the ground part. apply(S, api): S the scene so far; api: END, FIN, z(a, b, **o), it(asset, m, side, lat=…, **o), put, at, pinned, R, ROOT (tools/nextregions_scenes.py, end of london()).

The Thames (river.py), one carriageway from kerb to kerb (js/engine/one-road.js), the streets that leave it (tools/city_lap.py), every house off the map in a British style (js/world/toolbox/city/kinds-britain.js).
Down the Mall and along the river the ride comes home on its own way out, 0 to 4 m beside it: each pass lays its own right-hand side."""
import json, os
from city_lap import city

C = city('london'); M = C.Lap()
WALL = 13.0      # the river wall's middle, metres right of the road, outward from EMB[0] to EMB[1]
EMB = (1868, 4212)
# ---- the lap in stretches: from, to, kerb right, pavement right, beyond right, kerb left, pavement left, beyond left. 't': the other pass runs there
ST = [
    (0, 742, 8.5, 7, 'gravel', 't', 0, 'none'),            # the Mall, out
    (742, 850, 8.5, 7, 'gravel', 8.5, 7, 'gravel'),        # (here the two lines change sides: each lays both of its own)
    (850, 940, 6.5, 6, 'stone', 6.5, 6, 'stone'),          # Admiralty Arch
    (940, 1056, 7, 7, 'stone', 7, 6, 'stone'),             # Trafalgar Square's south side
    (1056, 1640, 7.2, 6, 'stone', 7.2, 6, 'stone'),        # Whitehall
    (1640, 1772, 7, 6, 'lawn', 7, 6, 'stone'),             # Parliament Square
    (1772, 1846, 7, 6, 'stone', 7, 6, 'stone'),            # Bridge Street
    (1846, 1880, 7, 5.4, 'none', 7, 6, 'stone'),
    (1880, 2440, 6.6, 5.9, 'none', 6.6, 6, 'lawn'),        # Victoria Embankment, alone
    (2440, 4236, 6.6, 5.9, 'none', 't', 0, 'none'),
    (4236, 5424, 6.4, 4.6, 'stone', 't', 0, 'none'),       # Upper and Lower Thames Street
    (5424, 5745, 6.4, 5.4, 'lawn', 't', 0, 'none'),        # the open bank before the Tower
    (5745, 5790, 6.4, 5.4, 'lawn', 6.4, 5, 'stone'),        # Byward Street
    (5790, 6060, 6.6, 6, 'lawn', 6.6, 6, 'stone'),         # Tower Hill
    (6060, 6460, 5.4, 4.4, 'stone', 5.4, 4.4, 'stone'),    # the City's back streets
    (6460, 6606, 6.4, 5, 'stone', 6.4, 5, 'stone'),
    (6606, 7990, 6.4, 4.6, 'stone', 't', 0, 'none'),
    (7990, 8060, 6.6, 6, 'stone', 't', 0, 'none'),
    (8060, 8310, 6.6, 6, 'lawn', 't', 0, 'none'),          # the garden below St Paul's
    (8310, 8420, 6.6, 6, 'stone', 't', 0, 'none'),
    (8420, 9852, 6.6, 6, 'lawn', 't', 0, 'none'),          # the Embankment, home: the Temple's lawns, the gardens
    (9852, 9900, 6.6, 6, 'stone', 7, 5, 'stone'),
    (9900, 10250, 6.8, 6, 'stone', 6.8, 6, 'stone'),       # Northumberland Avenue
    (10250, 10340, 7, 7, 'stone', 7, 5, 'stone'),
    (10340, 10430, 6.5, 6, 'stone', 6.5, 6, 'stone'),
    (10430, 10540, 8.5, 7, 'gravel', 8.5, 7, 'gravel'),
    (10540, 11262, 8.5, 7, 'gravel', 't', 0, 'none'),      # the Mall, home
    (11262, 11619, 7, 6, 'stone', 7, 6, 'stone'),          # round the Memorial
]
SKIP = {149.4, 4902.8, 11385.1, 11525.4, 11554.6}      # (the last three cross the Memorial's own pavement, in full view of the finish)
SWAPS = [(2712, 2960)]


def stretches():
    out = []
    for a, b, r, wr, br, l, wl, bl in ST:
        b = min(b, round(M.end, 1))
        if l != 't': out.append(dict(fromM=a, toM=b, left=l, right=r, walkL=wl, walkR=wr, beyondL=bl, beyondR=br)); continue
        out.append(dict(fromM=a, toM=b, left=3.5, right=r, walkL=0, walkR=wr, beyondL='none', beyondR=br))      # (the two lines lie within 4 m of each other: what is laid once lies under both)
    # where the two lines cross and change sides (they lie within 2 m of each other), what is on the right of one is nearest to the other: there each lays its left side as well
    def cut(a, b, left):
        for q in list(out):
            u, v = max(a, q['fromM']), min(b, q['toM'])
            if v - u < 1: continue
            i = out.index(q); out[i:i + 1] = [{**q, 'fromM': x, 'toM': y, **({k: left[n] for k, n in (('left', 'right'), ('walkL', 'walkR'), ('beyondL', 'beyondR'))} if x == u else {})} for x, y in ((q['fromM'], u), (u, v), (v, q['toM'])) if y - x > .01]
    of = lambda m: dict(next(q for q in out if q['fromM'] <= m < q['toM']))
    for a, b in SWAPS: c, d = sorted((round(twin(a), 1), round(twin(b), 1))); there, here = of((c + d) / 2), of((a + b) / 2); cut(a, b, there); cut(c, d, here)
    return out


def shared(s): q = next((q for q in ST if q[0] <= s < q[1]), None); return q and q[5] == 't'


def twin(s):
    """The metre at which the other pass runs by here."""
    import numpy as np
    d = np.hypot(*(M.X - M.at(s)).T); d[np.abs(M.D - s) < 80] = 1e9; return float(M.D[int(d.argmin())])


def streets():
    J = json.load(open(os.path.join(C.ROOT, 'tools/london/junctions.json'))); out = []
    for q in sorted(J, key=lambda q: -q['L']):
        s, sd = q['s'], q['side']
        if s in SKIP: continue
        if sd < 0 and shared(s): s, sd = round(twin(s), 1), 1      # (the left of one pass is the right of the other)
        if sd > 0 and EMB[0] - 30 < s < EMB[1] + 30 or any(o['side'] == sd and abs(o['s'] - s) < 26 for o in out): continue
        out.append({'s': s, 'side': sd, 'name': q['name'], 'hw': q['hw'], 'L': q['L'], 'way': q['way'], **({'one': 1} if q['one'] else {}), 'cars': 0 if s < 1000 or s > 10200 else 1})
    return sorted(out, key=lambda q: q['s'])


def apply(S, api):
    END, z = api['END'], api['z']
    # ---- the old way goes: blocks by building kit, the cracked paving, cows in the City, the standing models (each comes back in its own part)
    for k in ('buildingKit', 'homes', 'frontRow', 'treeRows'): S.pop(k, None)
    pv = lambda a, b, r=36, c='#a9a498', **o: {'fromM': a, 'toM': b, 'reachM': r, 'color': c, 'pattern': 'plain', 'cellM': 5, **o}; S['paving'] = [pv(0, 850, 13, '#b3a084'), pv(850, 1640), pv(1640, 1772, 15), pv(1772, 1880), pv(1880, 2400, 13), pv(4300, 5420), pv(5420, 6060, 13), pv(6060, 6500), pv(6500, 8056), pv(8056, 8314, 13), pv(8314, 8420), pv(8420, 9850, 13), pv(9850, 10430), pv(10430, 11262, 13, '#b3a084'), pv(11262, END, 30)]; S['andenes']['zones'] = []; S['life'] = {'kit': 'wildlife', 'name': 'London', 'ravens': 6, 'eagles': 0, 'moments': []}; S['streetFurniture'] = False
    S['place'][:] = [q for q in S['place'] if q['asset'] not in ('ld_flag', 'ld_lamp', 'ld_redbus', 'ld_blackcab', 'gb_phone', 'gb_postbox', 'ld_city1', 'ld_city2', 'ld_city3', 'ld_city4')]
    S['scrub'] = {**S['scrub'], 'perHa': 0}; S['treeTileM'] = 384; S['verge']['markers'] = {'units': 'km', 'style': 'fr', 'climbs': []}
    # ---- the ground: roofs shaved off, held to the street's own height, the river between its walls
    ride = [[*M.ll(*M.at(s)), round(M.y(s) - .3, 1)] for s in (*range(60, 5900, 190), 6050, 6200, 6400)]; south = [[*M.ll(*M.off(s, l)), 4.6] for s, l in ((1900, 420), (2150, 400), (2400, 420), (2750, 430), (3100, 430), (3500, 420), (3850, 400), (4200, 420), (4600, 430), (5000, 430), (5400, 420))]
    S['terrainBuild'].update(padM=9000, bareEarthM=120, spotHeights=ride + south, spotReachM=170, waterFile='tools/london/thames.json', minLakeHa=3); la, lo = M.ll(*M.off(3000, 150)); S['terrainBuild']['lakeLevels'] = [{'lat': la, 'lon': lo, 'level': 1.2, 'belowM': .01, 'aboveM': .01}]
    S['terrainBuild']['openSides'] = [{'points': [[*M.ll(*M.at(s)), round(M.y(s), 2), round(float(sd * M.right(s)[0]), 3), round(float(-sd * M.right(s)[1]), 3)] for s in range(6, int(END) - 4, 14)], 'outM': 34, 'slope': .02} for sd in (1, -1)]      # (no hump of the elevation model through a pavement)
    S['palette'].update(water='#566a62', shallowWater='#6a7a6c')
    # ---- one carriageway
    A = S['avenue'] = {'one': 1, 'summer': 1, 'smooth': 1, 'chunkM': 640, 'asphalt': '#76767a', 'walk': '#aca79c', 'kerb': '#c6c1b6', 'stone': '#b5afa2', 'gravel': '#b9a68c', 'lawn': '#6f8f45', 'stretches': stretches(), 'junctions': [], 'streets': streets(), 'stops': [], 'sills': []}
    A['crossings'] = [640, 1090, 1330, 1620, 1800, 2060, 2440, 2960, 3470, 3890, 4700, 5180, 5560, 5880, 6470]
    red = lambda a, b: {'fromM': a, 'toM': b, 'surface': 'fresh', 'tone': 1.05, 'warm': 0, 'edges': False, 'centre': 0}
    S['road'].update(one=1, summer=1, wear=.8, damp=[[0, .1], [5200, .14], [7000, .4], [9000, .62], [END, .62]], surface='fresh', zones=[red(0, END)], colour=[[a, b, '#935142', [-1800, 200, 640]] for a, b in ((0, 852), (10428, 11619))]); S['road'].pop('tint', None)
    A['asides'] = [{'fromM': a, 'toM': b, 'side': 'left', 'lat': [13, o], 'kind': 'stone', 'up': -.005} for a, b, o in ((11310, 11400, 23), (11530, 11580, 23))]      # (under the join of the two halves of the Memorial's pavement, which left dark holes)
    A['noPaint'] = [[0, 900], [10380, END]]; L = A['lines'] = []
    for a, b in ((1070, 1610), (1890, 2380), (5660, 5860), (5900, 6050), (9905, 10230)): L.append({'fromM': a, 'toM': b, 'lat': 0, 'on': 4, 'every': 10, 'w': .12})
    for a, b in ((1070, 1610), (1890, 4200), (4260, 5620), (6630, 9840), (9905, 10230)): L.append({'fromM': a, 'toM': b, 'lat': 3.4, 'on': 2, 'every': 8, 'w': .1})
    # ---- the houses: all off the map
    S['places'].update(buildingsM=430, trimM=12.4)
    Q = lambda a, b, kind, **o: {'fromM': a, 'toM': b, 'kind': kind, **o}
    S['cityBlocks'] = {'seat': True, 'fine': True, 'dusk': .25, 'streetLight': 0, 'reliefM': 34, 'chunkM': 260, 'reachM': 620, 'reachFree': [[1840, 4240], [5430, 6000]], 'sky': {'top': '#4a7cb8', 'horizon': '#f0d8b8'}, 'zones': [
        Q(0, 900, 'gb-stucco'), Q(900, 1060, 'gb-portland'), Q(1060, 1700, 'gb-ministry'), Q(1700, 1880, 'gb-ministry'), Q(1880, 3900, 'gb-mansion', side='left'), Q(1880, 4240, 'gb-bankside', side='right'), Q(3900, 5700, 'gb-city'), Q(5700, 6060, 'gb-city'), Q(6060, 6470, 'gb-street'), Q(6470, 8420, 'gb-city'),
        Q(8420, 9860, 'gb-mansion', side='right'), Q(8420, 9860, 'gb-bankside', side='left'), Q(9860, 10240, 'gb-mansion'), Q(10240, 10420, 'gb-portland'), Q(10420, END + 1, 'gb-stucco')], 'areas': [], 'special': [], 'sights': [], 'open': []}
    S['cityBlocks']['live'] = True      # (windows and lamps follow the ride's own evening; it also keeps the painted row-house doors of another city off the ministries)
    S['cityBlocks']['areas'].append({'pts': json.load(open(os.path.join(C.ROOT, 'tools/london/thames.json')))['rings'][0], 'drop': True})      # (piers and moored ships, which the map draws as houses)
