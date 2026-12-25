"""Km 7–14: out of the last firs, the bare ridges, the hillside in flower, the lodge, the pass."""


def apply(S, api):
    put, up, dn, FIN, END = (api[k] for k in ('put', 'up', 'dn', 'FIN', 'END')); P = S['place']; k = lambda a, m, sd, l, **o: put(a, round(m, 1), sd, l, **{'clearM': 5, 'unlessBuilt': 0, 'keep': True, **o})
    # Hongdoupo, where the cloud drops below; North Peak's trailhead
    P += [k('wl_shopd', 7058, 'right', 16.5, roadYM=.1), k('wl_stallc', 7068, 'right', 12, roadYM=.1), k('wl_deck', 8690, 'left', 10.6, facing='away', roadYM=.1), k('wu_scooters', 8672, 'left', 8.4), k('wu_kar', 7080, 'right', 10, facing='along', rot=180)]
    # Xiaofengkou: the park's station
    P += [k('wl_station', 9205, 'right', 26, roadYM=.5, clearM=14), k('wu_coach', 9232, 'right', 10.5, facing='along', rot=180), k('wu_kar', 9180, 'right', 11, facing='along', rot=180), k('wu_karb', 9172, 'right', 11, facing='along', rot=180), k('wl_stall', 9141, 'left', 10.5, roadYM=0), k('wl_stallb', 9150, 'left', 10.5, roadYM=0), k('wu_scooters', 9160, 'left', 8.4)]
    # the ridge: low kerb blocks on the open side in place of rails, so that the view stays whole
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12, 'minRunM': 40} for a, b in ((300, 3790), (4140, 9080), (12880, 13600))]
    for a, b in ((9290, 9560), (9640, 10000), (10060, 10540), (10700, 11380), (11490, 12330), (12420, 12720)): P += [k('wl_block', m + 3, dn(m), 5.0, facing='along', rot=90, roadYM=-.12, lean=True, clearM=1) for m in range(a, b, 6) if dn(m - 12) == dn(m + 12)]
    P += [k('wl_three', 10010, 'left', 8.6, roadYM=0, scale=1.25, rot=-25), k('wl_deck', 12350, 'left', 11, facing='away', roadYM=.1), k('wu_scooters', 12336, 'left', 8.4)]
    # the lodge below the last ramp
    P += [k('wl_lodge', 12790, 'right', 27, roadYM=.4, clearM=20), k('wl_tea', 12829, 'left', 14, roadYM=0), k('wl_stallc', 12812, 'left', 10.5, roadYM=0), k('wu_coach', 12770, 'right', 10.5, facing='along', rot=180), k('wu_kar', 12808, 'right', 10.8, facing='along', rot=180), k('wu_taxi', 12848, 'left', 9.6, facing='along')]
    # the pass: the stone on the hill's side, the long deck over the cloud
    P += [k('wl_summit', FIN + 8, 'right', 12.5, roadYM=.1, clearM=7, scale=1.15), k('wl_deckb', FIN - 40, 'left', 15, facing='away', roadYM=.1, clearM=8), k('wl_deckb', FIN - 21.6, 'left', 15, facing='away', roadYM=.1, clearM=8), k('wl_stall', FIN - 72, 'right', 12, roadYM=.1), k('wl_stallb', FIN - 62, 'right', 12, roadYM=.1), k('wu_scooters', FIN - 84, 'right', 11), k('wu_scooters', FIN - 90, 'right', 11), k('wu_coach', FIN + 34, 'right', 13, facing='along', rot=180)]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((7067, 'right', 8.6, 5, 14, 'talk', 'around'), (8690, 'left', 10, 4, 7, 'talk', 'away'), (9205, 'right', 14, 7, 20, 'talk', 'around'), (9146, 'left', 8, 5, 14, 'talk', 'around'), (10010, 'left', 6.8, 4, 6, 'talk', 'around'), (12350, 'left', 10.4, 5, 7, 'talk', 'away'), (11850, 'left', 9, 5, 16, 'talk', 'away'), (12820, 'left', 8.4, 6, 20, 'talk', 'around'), (FIN - 31, 'left', 14, 14, 30, 'talk', 'away'), (FIN + 8, 'right', 8.6, 6, 8, 'talk', 'around'))]
    keep = {'Guanyuan', 'Dayuling', 'Hongdoupo', 'Xiaofengkou', 'Hehuan Lodge', 'The last ramp', 'Wuling'}; D = S['raceDay']; D['crowd'] = [c for c in D['crowd'] if c['name'] in keep]
    for c in D['crowd']: c['perM'] = {'Guanyuan': .4, 'Hongdoupo': .35, 'Xiaofengkou': .5, 'Hehuan Lodge': .45, 'The last ramp': .5, 'Wuling': 1.0}.get(c['name'], c['perM'])
    D['bankM'] = .6; S['cloudSea'].update(topM=2350, reliefM=330)
    S['finishView'] = {**S['finishView'], 'bearingDeg': 236, 'side': 'left', 'liftM': 9, 'pushM': 6, 'pitchDeg': -4, 'arcUpM': 5, 'wideDeg': 5}
