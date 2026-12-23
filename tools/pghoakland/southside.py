"""[pittsburgh showcase, 22 Dec 2026] What only Uptown (3710-6300 m) and the South Side (Bates Street to Station Square) have. apply(S, api): S the scene so far, api: at, B, GLASS, END, Z, z, it, N, ROOT, road, district (tools/pittsburgh_oakland_scenes.py).
Its things: southside_kit.py; the hills' houses, the gaps between the fronts and the side streets, read off the map: southside_sites.json (southside_sites.py)."""
import json, os

UPTOWN, VALLEY = 3716, 5668      # where Forbes leaves downtown; where the houses stop: a bluff on the left, the river's valley on the right


def lay(zones, new):
    """The new stretches in the place of whatever was there; what they do not cover stays."""
    out = list(zones)
    for n in new:
        cut = []
        for q in out:
            if q['toM'] <= n['fromM'] or q['fromM'] >= n['toM'] or q.get('side') and n.get('side') and q['side'] != n['side']: cut.append(q); continue
            if q['fromM'] < n['fromM']: cut.append({**q, 'toM': n['fromM']})
            if q['toM'] > n['toM']: cut.append({**q, 'fromM': n['toM']})
        out = cut + [n]
    return sorted(out, key=lambda q: q['fromM'])


def apply(S, api):
    at, B, z, it = api['at'], api['B'], api['z'], api['it']; T = S['street']; D = json.load(open(os.path.join(api['ROOT'], 'tools/pghoakland/southside_sites.json'))); C = S['cityBlocks']; SIDE = {-1: 'left', 1: 'right'}
    BATES, SECOND, HOT, CARSON, STATION, END_ = at('Bates Street'), at('Second Avenue'), B['hotmetal'], at('East Carson Street'), 17300, B['smithfield'][0]
    S['winterTrees'] = True; S['treeTileM'] = 1100      # (the whole lap's mapped woods: bare oaks and spruces, in tiles large enough to be few draws)
    T.setdefault('kits', []).append('models/pittsburgh/southside.json')
    # ---- the hills: the map's own houses across the valley and up the Slopes, lit; a lamp on each bend of their streets
    T['items'].append(it('hilllamp', D['at'], lat=0, y=0, yaw=0, r=.01, parts=[[f'hill{k}', x, y, s, r] for k, x, y, s, r in D['hills']] + [['hilllamp', x, y, s] for x, y, s in D['lamps']] + [['tracklamp', x, y, s] for x, y, s in D['tracks']]))
    # ---- whose houses: each stretch its own kind, and a wide outline cut into the narrow fronts that stand there
    C['zones'] = lay(C['zones'], [z(a, b, kind=f'pgh-{k}') for a, b, k in ((UPTOWN, 4020, 'uptown'), (4020, 4480, 'row'), (4480, 4920, 'law'), (4920, 5330, 'row'), (5330, VALLEY, 'bloom'), (CARSON, CARSON + 520, 'south'), (CARSON + 520, CARSON + 820, 'bloom'), (CARSON + 820, CARSON + 1330, 'south'), (CARSON + 1330, CARSON + 1690, 'law'), (CARSON + 1690, 16900, 'south'), (16900, STATION, 'main'), (STATION, END_ - 60, 'main'))])
    C['split'] = [z(UPTOWN, VALLEY, widthM=6.6), z(BATES - 160, BATES + 420, widthM=6.4), z(CARSON - 200, STATION, widthM=7.4), z(STATION, END_ - 60, widthM=13)]
    # ---- the gaps: churches and painted gables where there is room to see them, houses in the rest; a wall where the ground rises, a rail with lights where it falls
    churches = [(4530, 'left', 0), (16778, 'left', 2), (15322, 'right', 1)]; murals = [(3836, 'left', 0), (4363, 'left', 1), (4606, 'right', 2), (5056, 'right', 0), (5308, 'left', 2), (15914, 'left', 1), (16601, 'left', 0), (17130, 'right', 2)]; own = [z(m - 13, m + 13, side=s) for m, s, _ in churches] + [z(m - 24, m + 4.5, side=s) for m, s, _ in murals]; infill, fences = [], []
    for a, b, sd, front, up in D['gaps']:
        s = SIDE[sd]; wild = a >= BATES + 420 and b <= HOT[0] or a >= HOT[1] and b < CARSON or a >= VALLEY - 80 and b < 6300 or a >= 17050
        if a >= VALLEY + 40 and b < 6300 and sd > 0 or STATION + 420 <= a and b <= END_ and sd > 0: up = min(up, -2.1)      # (the valley, and the skyline over the river: a rail all along)
        if up > 1.7: fences.append(z(a, b, side=s, asset='stonewall', back=.45, stepM=4))
        elif up < -1.15 and (wild or up < -2): fences.append(z(a, b, side=s, asset='ironrail', back=.2, stepM=4))
        if wild or up > 3.2: continue
        for p, q in [(q['fromM'], q['toM']) for q in lay([z(a, b)], [o for o in own if o['side'] == s and o['fromM'] < b and o['toM'] > a]) if 'side' not in q]:
            if q - p > 7.5: infill.append(z(p + .3, q, side=s, lat=front, kind='pgh-row' if a < CARSON else 'pgh-south', widths=[6.4, 7.6, 5.8, 8.4, 6.9]))
    fences += [z(4330, 4412, side='right', asset='ironrail', back=.2, stepM=4), z(STATION + 512, END_ - 116, side='right', asset='ironrail', back=.2, stepM=4)]; T['items'] += [it('spruce2', m, 'right', lat=q, r=2, scale=k) for m, q, k in ((4352, 13, 1.1), (4372, 16, .9), (4392, 12.5, 1.2), (STATION + 536, 14, 1.1), (STATION + 566, 15.5, .95), (STATION + 600, 13.5, 1.2))]      # (two corners the map leaves bare)
    C['infill'] = C.get('infill', []) + infill; T['fences'] += fences
    lat = lambda m, s, k: next(q[k] for q in ([l + wl, r + wr] for a, b, _, l, r, wl, wr, _, _ in api['Z'] if a <= m < b)) if s else 0; edge = lambda m, s: lat(m, s, 0 if s == 'left' else 1)
    T['items'] += [it(f'church{k}', m, s, lat=edge(m, s) + 5.2, r=9) for m, s, k in churches] + [it(f'mural{k}', m, s, lat=edge(m, s) + 1.2, r=5) for m, s, k in murals]
    T['items'] += [it('spruce2', m - 11, s, lat=edge(m, s) + 6.5, r=2) for m, s, _ in murals] + [it('parkbench', m - 14, s, lat=edge(m, s) + 2.2, r=1) for m, s, _ in murals]
    # ---- the side streets: a row of lamps going off up the hill or down to the river
    for m, sd in D['cross']:
        if SECOND < m < HOT[1] or VALLEY < m < 6300: continue
        s = SIDE[sd]; e = edge(m, s); T['items'] += [it('sidelamp', m + (5 if i % 2 else -5), s, lat=round(e + q, 1), r=.5, rot=90 if i % 2 else -90) for i, q in enumerate((9, 30, 54, 82, 114))]
    # ---- signs: a district's name over the road, neon over Carson Street's pavements and at Uptown's corners
    T['items'] += [it('gate-uptown', UPTOWN + 58, lat=0, face='along', r=.1), it('gate-south', CARSON + 34, lat=0, face='along', r=.1), it('gate-station', STATION + 118, lat=0, face='along', r=.1)]
    T['items'] += [it(f'blade{(i * 3 + 1) % 8}', m, s, lat=round(edge(m, s) - 1.35, 2), r=.6) for i, (m, s) in enumerate([(CARSON + 96 + k * 47, 'right' if k % 2 else 'left') for k in range(52)]) if m < 17030] + [it(f'blade{k}', m, s, lat=round(edge(m, s) - 1.3, 2), r=.6) for m, s, k in ((3990, 'right', 2), (4424, 'left', 5), (4764, 'right', 0), (5160, 'left', 2), (5462, 'right', 6))]
    # ---- hot metal: the trusses lit from their feet as the ladles once lit them; a ladle car at each end; a freight on the river line, the mill still working across the water
    a, b = HOT; T['items'] += [it('furnacelamp', round(m), s, lat=5.72, r=.4) for i in range(int((b - a - 8) / 11)) for s in ('left', 'right') for m in (a + 6 + i * 11,)] + [it('ladle', a - 40, 'right', lat=15, r=4, rot=0), it('ladle', b + 62, 'left', lat=17, r=4)]
    T['items'] += [it(q, a - 14, 'left', lat=26 + i * 15.2, r=4) for i, q in enumerate(('loco', 'boxcar', 'hopper', 'hopper', 'boxcar', 'hopper', 'hopper', 'boxcar', 'hopper', 'hopper', 'hopper', 'boxcar'))] + [it('track', a - 14, 'left', lat=20 + i * 12, r=1, rot=90) for i in range(17)] + [it('stack', b + 40, 'left', lat=120, r=10, rot=30), it('gantry', b + 8, 'right', lat=74, r=6, rot=90)]
    # ---- trees: Bates Street's ravine hung with lights, close on both sides
    for s, h in (('left', 7.9), ('right', 7.9)): T['every'] += [z(BATES + 430, SECOND - 14, assets=['baretree1', 'baretree3', 'baretree2', 'baretree1', 'spruce2'], side=s, lat=h + 1.7, spread=3.4, everyM=12, r=1.1, turn=360, scales=[.75, 1.05])]
    # woods on the slopes the road runs under and over: the crowns below the rail stand under the view
    W = {'species': ['vintereik0', 'vintereik1', 'vintereik2', 'snogran0', 'vintereik1', 'vintereik0'], 'scale': .95}; S['treeRows'] += [{'fromM': a, 'toM': b, 'sides': s, 'lateralM': l, 'latToM': m, 'everyM': e, **W} for a, b, s, l, m, e in ((VALLEY + 60, 6290, 'right', 36, 130, 2.6), (VALLEY + 60, 6290, 'left', 17, 80, 5), (BATES + 430, SECOND - 60, 'left', 20, 90, 5), (BATES + 430, BATES + 690, 'right', 22, 80, 6), (SECOND, SECOND + 180, 'left', 15, 70, 4), (17070, STATION + 340, 'left', 17, 70, 5), (STATION + 340, END_ - 60, 'left', 24, 90, 5))]
    # Second Avenue: a mill at work beside the road; Station Square: a few stalls on the river's side, the city behind them
    T['items'] += [it('stack', SECOND + 100, 'right', lat=40, r=12, rot=-38), it('ladle', SECOND + 62, 'right', lat=14, r=4, rot=-20)] + [it(f'chalet{i % 3 + 1}', STATION + 352 + i * 7.5, 'right', lat=13.4, r=2) for i in range(12)] + [it('firepit', STATION + m, 'right', lat=10.6, r=.5) for m in (372, 410)] + [it('greattree', STATION + 462, 'right', lat=17, r=3, scale=.62)]
    T['every'] += [z(SECOND + 6, HOT[0] - 24, assets=['baretree1', 'baretree2', 'spruce2'], side=s, lat=9.3, spread=1.6, everyM=17, r=1.1, turn=360, scales=[.8, 1]) for s in ('left', 'right')]
    T['lamps'] = [{**q, 'everyM': 27} if q['kind'] == 'pghlamp' and (UPTOWN - 20 <= q['fromM'] < 6300 or BATES - 170 <= q['fromM'] < HOT[0]) else q for q in T['lamps']]
    # ---- how each stretch is hung with lights
    F = S['festive']; Q = lambda a, b, dress, schemes, eaves, trees, **o: z(a, b, dress=dress, schemes=schemes, eaves=eaves, trees=trees, **o)
    F['zones'] = lay(F['zones'], [Q(4190, 4700, 'main', ['multi', 'warm'], 'multi', 'warm', everyM=46), Q(5330, 5590, 'main', ['tricolor', 'warm'], 'tricolor', 'warm', everyM=40), Q(BATES + 425, HOT[0] - 20, 'main', ['warm', 'gold'], 'warm', 'warm', everyM=62), Q(CARSON + 90, CARSON + 700, 'main', ['warm', 'gold', 'warm'], 'warm', 'warm'), Q(CARSON + 700, CARSON + 1330, 'main', ['redgreen', 'multi'], 'multi', 'warm', everyM=30), Q(CARSON + 1330, CARSON + 1900, 'main', ['ice', 'blue', 'ice'], 'ice', 'ice', everyM=38), Q(CARSON + 1900, STATION, 'main', ['warm', 'redgreen', 'gold'], 'gold', 'warm'), Q(STATION, END_ - 60, 'main', ['gold'], 'gold', 'gold', everyM=52)])
    # ---- people out for the evening
    S['streetPeople']['zones'] = [{**q, 'per100': 19} if CARSON <= q['fromM'] < STATION else q for q in S['streetPeople']['zones']]
    # the foot and bike bridge beside the Hot Metal Bridge shows the rider only its blank side, right at the elbow: the river and the skyline are worth more
    S['cityBlocks']['baked']['uplit'] = {'bridge-hot-metal-bridge': {'y0': 226, 'fadeM': 13, 'color': '#ff7d30', 'top': '#7a3a2c', 'k': .13}}      # the steel glows from its feet up, as when it carried the ladles
    S['cityBlocks']['baked']['skip'] += ['bridge-hot-metal-bike-pedestrian-bridge']
