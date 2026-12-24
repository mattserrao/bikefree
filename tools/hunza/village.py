"""The villages: Gulmit's street from the bridge over its stream to the last bend (km 8.1–9.0), one house beside the other with lanes between them; short rows at Shishkat, Hussaini and Passu; the people in them, dressed for October."""
WIDE = {0: 7.4, 1: 6.4, 2: 8.6, 3: 5.8, 4: 7.8, 5: 6.8, 6: 9.2, 7: 7.0, 8: 6.2, 9: 8.0}
CLOTHES = {'shirts': ['#8a4a34', '#5f6b4a', '#e2d8c4', '#3f5a72', '#7a5a78', '#a8432f', '#4a4844', '#c9b48a', '#2f6a66', '#c98a34'], 'skin': ['#c9966f', '#bd8a69', '#d0a081', '#a87a58'], 'hairs': [0, 0, 0, 1, 1], 'pants': ['#4c4540', '#6b5d4e', '#d8cdb8', '#3a3f45', '#7a6a55'], 'jackets': .92, 'hoodies': .08, 'beanies': .38, 'caps': .10, 'skirts': 0, 'shorts': 0, 'sleeves': 1, 'packs': .05}
LANES = [(8226, 8232), (8402, 8408), (8596, 8603), (8788, 8794)]


def street(items, R, a, b, side, lat, order, lanes=(), gap=(.15, .9), first=0):
    """houses wall to wall from a to b; returns where each stands"""
    m, k, out = a, first, []
    while True:
        h = order[k % len(order)]; w = WIDE[h]
        for x, y in lanes:
            if m + w > x and m < y: m = y
        if m + w > b: return out
        items.append({'asset': f'ghar{h}', 'atM': round(m + w / 2, 1), 'side': side, 'lat': lat, 'foot': False}); out.append((round(m + w / 2, 1), w, h)); m += w + R.uniform(*gap); k += 1


def apply(S, api):
    R, put, row = api['R'], api['put'], api['row']; items = S['roadKit']['items']; it = lambda a, m, sd, lat, **o: items.append({'asset': a, 'atM': round(m, 1), 'side': sd, 'lat': lat, **o})
    # ---- Gulmit
    G = 8016, 8972; left = street(items, R, *G, 'left', 9.4, (0, 1, 4, 3, 2, 8, 9, 5, 7, 6), LANES); right = street(items, R, *G, 'right', 9.4, (9, 8, 7, 0, 3, 6, 1, 4, 5, 2), LANES, first=3)
    for sd, L in (('left', left), ('right', right)):
        for n, (m, w, h) in enumerate(L):
            a = ('charpai', 'bori', 'khubani', None, 'lakri', 'machine')[(n * 5 + (sd == 'left') * 2) % 6]
            if h in (4, 7, 2) and a: it(a, m + w * .26, sd, 8.0 if a != 'machine' else 7.4, rot=180 if a == 'machine' else 0)
            if h in (0, 3, 9) and n % 2: it('charpai', m - w * .1, sd, 6.9)
            if n % 3 == 0: it('chinar_patte', m + w / 2 - .4, sd, 8.6, foot=False)
    for a, b in LANES:      # the lanes: their walls run back between the houses, a tree at the end
        for sd in ('left', 'right'):
            for q in (0, 1): it('deewar', a - .1 if q == 0 else b + .1, sd, 18.4 + 0, rot=90, foot=False); it('deewar', a - .1 if q == 0 else b + .1, sd, 22.4, rot=90, foot=False)
    # second row up the slope, seen over the roofs and through the lanes
    for sd, lat in (('left', 24.), ('right', 24.5)): street(items, R, 8004, 8960, sd, lat, (7, 2, 4, 9, 1, 5), LANES, gap=(3, 11), first=2 if sd == 'left' else 5)
    # the upper village on the slope, what the bend at km 7.9 looks at
    for sd, lat, a, b in (('left', 42., 8010, 8240), ('left', 60., 8030, 8300), ('left', 80., 8060, 8330), ('right', 42., 8010, 8130)): street(items, R, a, b, sd, lat, (4, 7, 9, 0, 2, 5), gap=(5, 15), first=int(lat) % 6)
    # ---- Shishkat, Hussaini, Passu: a few houses each, walls and gardens between them
    for a, b, sd, order in ((4246, 4330, 'left', (4, 0, 7)), (4392, 4470, 'left', (3, 2, 8)), (4262, 4340, 'right', (1, 4, 6)), (13648, 13712, 'left', (0, 7, 4)), (13664, 13740, 'right', (9, 4, 3)), (13790, 13880, 'left', (2, 8, 0)), (22190, 22262, 'right', (7, 4, 0)), (22206, 22290, 'left', (2, 3, 4)), (22405, 22500, 'left', (9, 0, 7, 1)), (22425, 22506, 'right', (6, 4, 2)), (22700, 22770, 'left', (4, 7)), (22716, 22800, 'right', (0, 5, 4)),
                            # the rest place at the glacier view; lone houses and tea huts by the lake, at the bends, on the moraine
                            (16850, 16935, 'left', (9, 4, 3)), (17010, 17085, 'left', (0, 7)), (16880, 16960, 'right', (6, 8, 4)), (1080, 1110, 'right', (3, 4)), (1960, 1992, 'right', (0, 8)), (2700, 2716, 'right', (3,)), (5590, 5625, 'right', (4, 3)), (6040, 6072, 'left', (7, 0)), (10560, 10600, 'right', (9, 4)), (11960, 11990, 'left', (3, 4)), (13420, 13460, 'left', (7, 0)), (15120, 15150, 'right', (4, 3)), (15980, 16012, 'left', (0, 4)), (18080, 18150, 'right', (8, 3, 4)), (19420, 19450, 'left', (4, 3)), (23400, 23440, 'right', (7, 4)), (25070, 25130, 'left', (9, 3)), (26560, 26600, 'left', (4, 0)), (27010, 27040, 'left', (3, 7)), (28260, 28290, 'left', (0, 4)), (9780, 9830, 'left', (7, 4, 3)), (12790, 12830, 'left', (0, 7)), (13270, 13310, 'left', (4, 9)), (16290, 16316, 'right', (4, 3)), (17690, 17730, 'right', (0, 7)), (19290, 19316, 'left', (4, 3)), (20290, 20330, 'left', (7, 4))):
        for m, w, h in street(items, R, a, b, sd, 10.2, order, gap=(3.2, 7)):
            it(('lakri', 'charpai', 'bori', 'khubani')[int(m) % 4], m + w / 2 + 1.5, sd, 9.2)
            for q in (0, 1): it('deewar', m + w / 2 + 1.7, sd, 12.5 + 4 * q, rot=90, foot=False)
    S['raceDay'].update(look=CLOTHES, winter=True, trousers=True, tops=CLOTHES['shirts']); S['people'] = {'region': 'maghreb', 'tempC': 24}; S['homes']['under'] = {'color': '#9c8f7c', 'surface': 2}; S['streetPeople'] = {'seed': 5, 'zones': [], 'smooth': CLOTHES}
    S['roadsidePeople'] = [{'atM': m, 'side': sd, 'lat': [6.4, 8.2], 'alongM': 7, 'count': n, 'pose': p, 'face': f, 'look': CLOTHES} for m, sd, n, p, f in ((8130, 'left', 5, 'talk', 'around'), (8176, 'right', 5, 'mixed', 'road'), (8262, 'left', 6, 'mixed', 'road'), (8330, 'right', 6, 'talk', 'around'), (8790, 'left', 6, 'mixed', 'road'), (8850, 'right', 7, 'talk', 'around'), (8925, 'left', 5, 'mixed', 'road'), (4300, 'left', 5, 'mixed', 'road'), (4440, 'left', 4, 'talk', 'around'), (13690, 'right', 5, 'mixed', 'road'), (13840, 'left', 4, 'talk', 'around'), (22240, 'left', 5, 'mixed', 'road'), (22760, 'right', 5, 'mixed', 'road'), (1095, 'right', 4, 'talk', 'around'), (1975, 'right', 4, 'mixed', 'road'), (5608, 'right', 4, 'talk', 'around'), (10580, 'right', 4, 'mixed', 'road'), (15135, 'right', 3, 'talk', 'around'), (18115, 'right', 6, 'mixed', 'road'), (25100, 'left', 6, 'photo', 'away'), (27025, 'left', 4, 'mixed', 'road'), (28275, 'left', 4, 'mixed', 'road'))]
    # what the old map stood in the street's place goes
    P = S['place']; P[:] = [p for p in P if not ('atM' in p and 8040 < p['atM'] < 9010)]
    S['homes']['place'] = [q for q in S['homes']['place'] if not 8000 < q['atM'] < 9010]
    S['treeRows'] = [r for r in S['treeRows'] if not 8000 < r['fromM'] < 8500]
    S['treeRows'] += [row(8060, 8985, 31, 'left', ('poplar0', 'poplar1'), 9), row(8060, 8985, 33, 'right', ('poplar0', 'poplar1'), 11), row(8240, 8980, 20, 'left', ('maplegold0', 'maplered0'), 62), row(8120, 8980, 21, 'right', ('maplegold0', 'maplered0'), 74)]
    S['treeRows'] = [r for r in S['treeRows'] if r['fromM'] != 13620] + [row(13900, 14500, 8.4, 'right', ('poplar0', 'poplar1'), 6), row(13900, 14450, 18, 'left', ('poplar0', 'poplar1'), 6), row(13640, 13890, 22, 'both', ('poplar0', 'poplar1'), 9)]
    S['lookouts'] = [q for q in S['lookouts'] if q['atM'] > 20000]
    S['viewLanes'] += [{'fromM': 13630, 'toM': 13890, 'widthM': 17}, {'fromM': 7995, 'toM': 9000, 'widthM': 18}]
    S['paving'] = [q for q in S['paving'] if not 8000 < q['fromM'] < 9000] + [api['pave'](8000, 8990, 8.6, '#a89b87', 'plain')]
    S['poles']['gaps'] = [[8040, 9010], [12060, 12700], [26610, 26790]] if 'gaps' not in S['poles'] else S['poles']['gaps']
    # stubble and hay between dry-stone walls: in October nothing is green
    for f in S['homes']['fields']: f['asset'] = ['fm_muro', 'fm_pagliaio']; f['crop'] = 0
    # in the country the road has its middle line only
    for z in S['road'].get('zones', []): z.pop('edges', None)
