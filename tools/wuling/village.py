"""The old tunnel at km 3.8 and Dayuling behind it: the gate, a street of shops on the hill's side, stalls and a deck over the drop, lanterns between, the tea house, the mountain god's temple."""
from .land import TUNNEL


def apply(S, api):
    put = api['put']; P = S['place']; R = api['R']; T0, T1 = TUNNEL
    S['kits'].append('models/wuling/wuling.json'); S['placeLodM'] = [75, 260]
    S['placeReachM'] = {**S.get('placeReachM', {}), 'wl_break': 160, 'wl_mikado': 200, 'wl_stall': 700, 'wl_stallb': 700, 'wl_stallc': 700, 'wl_strings': 600, 'wl_shop': 1100, 'wl_shopb': 1100, 'wl_shopc': 1100, 'wl_shopd': 1100, 'wl_tea': 1200, 'wl_deck': 700, 'wl_block': 420, 'wl_cable': 700, 'wl_police': 1200, 'wl_policeb': 1200, 'wl_three': 500, 'wu_bannr': 400, 'wl_ret': 500, 'wl_retb': 500, 'wl_retlow': 500, 'wl_rettall': 700, 'wl_apronw': 420, 'wl_portal': 900, 'wu_kar': 420, 'wu_karb': 420, 'wu_taxi': 420, 'wu_truck': 420, 'wu_scooters': 260, 'wu_coach': 600}
    S['mountainRoad']['tunnels'] = [{'name': 'Old Dayuling tunnel', 'fromM': T0, 'toM': T1, 'valleySide': -1, 'hewn': {'hillM': [T0 + 24, T1 - 4], 'lampM': 17, 'glow': 1.15, 'frame': '#8a857a', 'rock': '#57544d', 'lamp': '#ffcf8a'}, 'rock': ['#5d5e5c', '#6c6d69', '#4f504f'], 'turf': ['#56683a', '#4d5f34', '#5f7040']}]
    S['noGantryM'] = [3780, 3960, {'start': 4050}, {'start': 3780}]; S['raceDay']['noCrowd'] = [*S['raceDay'].get('noCrowd', []), [T0 - 20, T1 + 20]]
    h = lambda a, m, sd, l, **o: put(a, m, sd, l, **{'clearM': 7, 'unlessBuilt': 0, 'keep': True, 'roadYM': .05, **o})
    P.append(h('wl_gate', 3950, 'right', .01, facing='along', rot=180, overRoad=True, clearM=9, roadYM=-.05))
    # the tunnel's fronts and the walls that lead up to them on both sides
    P += [h('wl_portal', T0 - 3.2, 'right', .01, facing='along', rot=180, overRoad=True, clearM=12, roadYM=0), h('wl_portal', T1 + 3.2, 'right', .01, facing='along', overRoad=True, clearM=12, roadYM=0)]
    P += [h(('wl_rettall', 'wl_ret', 'wl_retb', 'wl_ret', 'wl_retb', 'wl_retlow')[i], round(q + d * 6 * i, 1), sd, 7.5, roadYM=-.15, lean=True, clearM=2) for q, d, N in ((T0 - 7, -1, 6), (T1 + 7, 1, 3)) for i in range(N) for sd in ('left', 'right')]
    # the hill's side: wall to wall, then the tea house and the temple
    m = 3964.5
    for a, w in (('wl_shopb', 5.8), ('wl_shop', 6.4), ('wl_shopc', 7.0), ('wl_shopd', 6.0), ('wl_shopb', 5.8), ('wl_shopc', 7.0), ('wl_shop', 6.4)): P.append(h(a, round(m + w / 2, 1), 'right', 13.3)); m += w + (.05 if a != 'wl_shopd' else 5.5)
    P += [h('wl_tea', 4030, 'right', 13.6), h('wl_temple', 4054, 'right', 16.5, clearM=9), h('wl_shopd', 4074, 'right', 13.3), h('wl_shopb', 4080, 'right', 13.3), h('wl_shop', 4086.2, 'right', 13.3)]
    # the valley's side: stalls, a deck, room to look
    P += [h(a, q, 'left', 9.6, clearM=5) for a, q in (('wl_stall', 3966), ('wl_stallb', 3974.5), ('wl_stallc', 3983), ('wl_stall', 4001), ('wl_stallb', 4060), ('wl_stall', 4068.5))]
    P += [h('wl_deckb', 4031, 'left', 11.5, rot=180, roadYM=.12, clearM=6), h('wl_policeb', 4186, 'right', 12.6)]
    P += [h('wl_strings', q, 'right', .01, facing='along', overRoad=True, clearM=5, roadYM=0) for q in (3978, 3998, 4019, 4062)]
    P += [h('wu_scooters', q, sd, l, rot=r, clearM=3) for q, sd, l, r in ((3992.5, 'left', 8.6, 8), (4043, 'right', 8.2, -6), (4096, 'right', 9, 4), (4078, 'left', 8.6, 5))] + [h('wu_truck', 4010, 'left', 9.2, facing='along', rot=180, clearM=4)]
    S['roadsidePeople'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((3975, 'left', 6.9, 5, 18, 'talk', 'around'), (4031, 'left', 11, 6, 14, 'talk', 'away'), (4030, 'right', 7.4, 4, 9, 'talk', 'around'), (4054, 'right', 9.2, 4, 7, 'talk', 'around'))]
    for c in S['raceDay']['crowd']:
        if c['name'] == 'Dayuling': c['fromM'], c['toM'], c['perM'] = 4072, 4138, .6
    S['raceDay']['kom'][0]['atM'] = 4122
    for b in S['boards']:
        if b['title'].startswith('大禹嶺'): b['atM'] = 3790
    S['poles']['toM'] = 3700
