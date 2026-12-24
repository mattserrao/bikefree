"""The stops, the rim road and the summit: people only where there is something to see, gravel where cars stand, the crater in the last picture."""


def apply(S, api):
    put, up, dn, END, FIN = (api[k] for k in ('put', 'up', 'dn', 'END', 'FIN')); P = S['place']; D = S['raceDay']; HQ, HAL, LEL, KAL, VIS = 1460, 7024, 11430, 13108, 16584
    # crowds at the gate, the first window, the crater rim and the summit; a few people elsewhere
    keep = {'Park gate', 'Leleiwi', 'Crater rim', 'The last ramp', 'Summit'}; D['crowd'] = [c for c in D['crowd'] if c['name'] in keep]
    for c in D['crowd']: c['fromM'], c['toM'] = {'Leleiwi': (11626, 11690), 'Crater rim': (16520, 16636)}.get(c['name'], (c['fromM'], c['toM'])); c['perM'] = {'Summit': 1.1, 'The last ramp': .75}.get(c['name'], c['perM'])
    D['barriers'] = [{'fromM': 0, 'toM': 250}, {'fromM': 17190, 'toM': END}]; D['bankM'] = .6; D['paint'] = [{'fromM': a, 'toM': b, 'perKm': k, 'words': .8} for a, b, k in ((20, 110, 22), (11200, 11420, 10), (14700, 15600, 5), (16700, END - 60, 12))]; D['kmToGo'] = [10, 5, 3, 2]
    S['roadsidePeople'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((HQ, 'right', 8.6, 5, 16, 'talk', 'road'), (HAL + 20, 'right', 9, 5, 14, 'talk', 'road'), (KAL, 'left', 9, 7, 24, 'talk', 'road'), (14990, 'right', 7, 4, 12, 'cheer', 'road'), (15880, 'right', 7, 4, 12, 'cheer', 'road'))]
    # the visitor centre across the road from the rim, on level ground: the crater's edge stays open
    from haleakala import way
    W = way(); la, lo = W.at(16592, 33)
    for p in P:
        if p['asset'] == 'ha_visitor': p.update(lat=la, lon=lo, rot=round((W.head(16592) - 90) % 360, 1))
    S['places']['lanes'] = False; S['lookouts'] = []
    S['places']['none'].append([la, lo, 30])
    # what a stop is made of: rolled gravel, no kerbs or edge lines
    S['paving'] = [{'fromM': a, 'toM': b, 'reachM': r, 'color': '#6b4a3c', 'pattern': 'gravel', 'mesh': False, 'town': False} for a, b, r in ((0, 120, 8.5), (HQ - 60, HQ + 60, 12), (HAL - 50, HAL + 60, 11), (LEL - 40, LEL + 120, 8.5), (KAL - 50, KAL + 50, 11), (VIS - 100, VIS + 60, 12), (FIN - 110, END, 8.5))]
    for z in S['road']['zones']: z.update(edges=False)
    # walls of dark lava along the drops, none before the crater's windows
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'dropM': 3.2, 'openAtBuildingsM': 14, 'minRunM': 40, 'stones': ['#2f2927', '#262120', '#3a312d', '#352b28']} for a, b in ((5150, 11150), (11640, 14560))]; S['hairpinWalls']['color'] = '#4c423e'
    for b in S['boards']: b['front'] = True
    S['boards'] = [b for b in S['boards'] if b['title'] != 'Nēnē crossing' or b.update(atM=2560) is None]
    for p in P:      # (the aid tents of the stops that have no crowd any more)
        if p['asset'] in ('ha_aid', 'ha_feather') and p.get('atM') and not (p['atM'] < 200 or LEL - 60 < p['atM'] < LEL + 130 or p['atM'] > VIS - 140): p['asset'] = None
    P[:] = [p for p in P if p['asset'] and p['asset'] != 'ha_bus' and not (p['asset'][:6] in ('ha_car', 'ha_suv') and abs((p.get('atM') or 0) - KAL) < 70)]
    # the rim: red blocks on the outer side, nothing between the rider and the crater
    for k, m in enumerate(range(14680, 17150, 88)):
        if not VIS - 120 < m < VIS + 90: P.append(put(('hk_rock', 'hk_rockb', 'hk_rock')[k % 3], m, 'right', 10 + (k * 7) % 14, clearM=4, unlessBuilt=3, rot=(k * 61) % 360, scale=round(.75 + .35 * (k % 4), 2)))
    P += [put('hk_cragc', m, 'right', l, clearM=6, unlessBuilt=4, facing='along', rot=2 * r, scale=s, keep=True) for m, l, s, r in ((14390, 14, 1.3, 6), (14640, 14, 1.35, -4), (14930, 14, 1.25, 6), (15470, 15, 1.3, -5), (15740, 14, 1.2, 5), (16210, 14, 1.25, 8), (16990, 15, 1.4, 0))]
    S['kits'].append('models/haleakala/haleakala.json'); S['placeReachM'] = {**S.get('placeReachM', {}), 'hk_wall': 420, 'hk_wallb': 420, 'hk_fence': 260, 'hk_rock': 380, 'hk_rockb': 380, 'hk_bloom': 220, 'ha_silver': 200, 'ha_silverb': 200}; S['placeLodM'] = [60, 190]
    S['sights'] = [{'name': 'The crater\'s wall', 'lat': 20.7128, 'lon': -156.2488, 'topM': 2990, 'wideM': 600}, *S.get('sights', [])]
    S['finishView'] = {**S['finishView'], 'bearingDeg': 77, 'liftM': 68, 'pitchDeg': -15, 'pushM': 200, 'arcUpM': 14, 'swingS': 9, 'wideDeg': 5}; S['finishView'].pop('viewDeg')
