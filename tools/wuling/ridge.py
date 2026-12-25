"""Km 7–14: out of the last firs, the bare ridges, the hillside in flower, the lodge, the pass."""


def apply(S, api):
    put, up, dn, FIN, END = (api[k] for k in ('put', 'up', 'dn', 'FIN', 'END')); P = S['place']; k = lambda a, m, sd, l, **o: put(a, round(m, 1), sd, l, **{'clearM': 5, 'unlessBuilt': 0, 'keep': True, **o})
    # Hongdoupo, where the cloud drops below; North Peak's trailhead
    P += [k('wl_stallc', 7050, 'right', 11.5, roadYM=.1), k('wl_stallb', 7058, 'right', 11.5, roadYM=.1), k('wl_deck', 8690, 'left', 10.6, rot=180, roadYM=.1), k('wu_scooters', 8672, 'left', 8.4), k('wu_truck', 7040, 'right', 9, facing='along', rot=180)]
    # Xiaofengkou: the park's station
    P += [k('wl_station', 9205, 'right', 26, roadYM=-.12, clearM=14), k('wl_yard', 9205, 'right', 14.6, roadYM=-.47, clearM=8, lean=True), k('wu_coach', 9232, 'right', 10.5, facing='along', rot=180), k('wu_kar', 9180, 'right', 11, facing='along', rot=180), k('wu_karb', 9172, 'right', 11, facing='along', rot=180), k('wl_stall', 9141, 'left', 10.5, roadYM=0), k('wl_stallb', 9150, 'left', 10.5, roadYM=0), k('wu_scooters', 9160, 'left', 8.4)]
    # the ridge: low kerb blocks on the open side in place of rails, so that the view stays whole
    S['mountainRoad']['guardwalls'] = [{'fromM': a, 'toM': b, 'style': 'wbeam', 'dropM': 3, 'openAtBuildingsM': 12, 'minRunM': 40} for a, b in ((300, 3790), (4140, 9080), (12880, 13600))]
    for a, b in ((9290, 9560), (9640, 10000), (10060, 10540), (10700, 11380), (11490, 12330), (12420, 12720)): P += [k('wl_block', m + 3, dn(m), 5.0, facing='along', rot=90, roadYM=-.12, lean=True, clearM=1) for m in range(a, b, 6) if dn(m - 12) == dn(m + 12)]
    P += [k('wl_three', 10010, 'left', 8.6, roadYM=0, scale=2.1, rot=-25), k('wl_deck', 12350, 'left', 11, rot=180, roadYM=.1), k('wu_scooters', 12336, 'left', 8.4)]
    # slate standing out of the ridge, a shelter in the wind of Kenan Pass, the weather station
    P += [k(('wl_crag', 'wl_cragb', 'wl_cragc')[i % 3], m, sd, l, rot=r, scale=s, clearM=6) for i, (m, sd, l, r, s) in enumerate(((8980, up(8980), 17, 20, .9), (9420, 'right', 21, -30, 1.0), (9610, 'right', 14, 15, 1.1), (9880, 'left', 13, 35, 1.1), (10110, 'left', 13, 5, 1.0), (10190, 'left', 17, -15, 1.4), (10330, 'left', 12, 40, 1.0), (10420, 'left', 14, 25, 1.4), (10800, 'right', 13, 5, 1.2), (10950, 'right', 17, -25, 1.5), (11060, 'right', 12, 60, 1.0), (11140, 'right', 14, 30, 1.4), (11290, 'right', 18, -10, 1.0), (12230, 'left', 15, 5, 1.1), (12500, 'right', 17, -20, 1.0), (13060, 'left', 18, 15, 1.0), (13280, 'left', 24, -30, 1.1)))]
    P += [k('wl_pavilion', 11436, 'left', 14, roadYM=.1, clearM=8), k('wl_weather', 12610, 'right', 25, roadYM=3.5, clearM=9)]
    # a deck at the best place to look at Qilai, a stall before the last ramps
    q = dn(10680); P += [k('wl_deckb', 10684, q, 12, rot=180, roadYM=.1, clearM=8), k('wu_scooters', 10660, q, 8.6), k('wu_karb', 10648, q, 9.4, facing='along', rot=180), k('wl_stallb', 13120, up(13120), 10.5, roadYM=0), k('wu_truck', 13108, up(13108), 9.4, facing='along', rot=180)]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((10684, q, 11.4, 7, 14, 'talk', 'away'), (11436, 'left', 10.5, 4, 8, 'talk', 'around'), (13126, up(13120), 8, 5, 12, 'cheer', 'road'))]
    # the lodge below the last ramp
    P += [k('wl_lodge', 12790, 'right', 27, roadYM=-.12, clearM=20), k('wl_yard', 12790, 'right', 14.6, roadYM=-.47, clearM=8, lean=True), k('wl_tea', 12829, 'left', 14, roadYM=0), k('wl_stallc', 12812, 'left', 10.5, roadYM=0), k('wu_coach', 12770, 'right', 10.5, facing='along', rot=180), k('wu_kar', 12808, 'right', 10.8, facing='along', rot=180), k('wu_taxi', 12848, 'left', 9.6, facing='along')]
    # the pass: the stone on the hill's side, the long deck over the cloud
    from .land import LOOK
    import math
    W = api['W']; ex, ey = W.xy(W.END); g = lambda brg, d: W.ll(ex + math.sin(math.radians(brg)) * d, ey + math.cos(math.radians(brg)) * d); Y = round(W.ele(W.END), 2); pin = lambda a, brg, d, face, y=0., **o: {'asset': a, 'lat': g(brg, d)[0], 'lon': g(brg, d)[1], 'rot': -face % 360, 'pinned': True, 'yAbs': round(Y + y, 2), 'unlessBuilt': 0, **o}
    P += [pin('wl_summit', 218, 19, 41, -.03, clearM=7, scale=1.1), pin('wl_plaza', 236, 9.8, 236, .015, clearM=17, overRoad=True), pin('wl_deckb', 238, 27.6, 236, -.05, clearM=9), pin('wl_break', 268, 17, 100, -.03, clearM=2)] + [pin('wl_tub', b_, d_, 0, .05, clearM=1) for b_, d_ in ((196, 15), (207, 21), (229, 21.5), (262, 23), (278, 17.5), (292, 13), (180, 12.5))] + [pin('wl_bench', b_, d_, f_, .05, clearM=1) for b_, d_, f_ in ((240, 22, 236), (249, 23, 236), (214, 14, 41), (270, 13, 236))]
    P += [k('wl_deckb', FIN - 40, 'left', 15, rot=180, roadYM=-.05, clearM=8), k('wl_stall', FIN - 72, 'right', 12, roadYM=.1), k('wl_stallb', FIN - 62, 'right', 12, roadYM=.1), k('wl_stallc', FIN - 52, 'right', 12, roadYM=.1), k('wu_scooters', FIN - 84, 'right', 11), k('wu_scooters', FIN - 90, 'right', 11)]
    S['roadsidePeople'] += [{'at': list(g(b_, d_)), 'yM': round(Y + .02, 2), 'faceDeg': f_, 'atM': 14160, 'side': 'right', 'lat': 12, 'count': n_, 'alongM': a_, 'pose': 'talk', 'face': 'road'} for b_, d_, f_, n_, a_ in ((238, 27, 236, 6, 12), (222, 13, 41, 3, 4), (255, 15, 60, 5, 7), (236, 9, 56, 5, 8), (272, 10, 100, 4, 5), (200, 10, 20, 4, 5), (246, 21, 236, 4, 5))]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((7067, 'right', 8.6, 5, 14, 'talk', 'around'), (8690, 'left', 10, 4, 7, 'talk', 'away'), (9205, 'right', 13, 7, 20, 'talk', 'around'), (9146, 'left', 8, 5, 14, 'talk', 'around'), (10010, 'left', 6.8, 4, 6, 'talk', 'around'), (12350, 'left', 10.4, 5, 7, 'talk', 'away'), (11850, 'left', 9, 5, 16, 'talk', 'away'), (12820, 'left', 8.4, 6, 20, 'talk', 'around'), (FIN - 40, 'left', 14, 8, 15, 'talk', 'away'))]
    keep = {'Guanyuan', 'Dayuling', 'Hongdoupo', 'Xiaofengkou', 'Hehuan Lodge', 'The last ramp', 'Wuling'}; D = S['raceDay']; D['crowd'] = [c for c in D['crowd'] if c['name'] in keep]
    for c in D['crowd']: c['perM'] = {'Guanyuan': .4, 'Hongdoupo': .35, 'Xiaofengkou': .5, 'Hehuan Lodge': .45, 'The last ramp': .5, 'Wuling': 1.0}.get(c['name'], c['perM'])
    D['crowd'][-1]['toM'] = 14169.0      # (the terrace begins there)
    S['noGantryM'] += [14172]; S['paving'].append({'fromM': 14150, 'toM': 14177, 'reachM': 34, 'color': '#8f8c82', 'pattern': 'gravel', 'mesh': False, 'town': False}); D['bankM'] = .6; S['cloudSea'].update(topM=2350, reliefM=330)
    S['finishView'] = {**S['finishView'], 'bearingDeg': 236, 'side': 'left', 'liftM': 3.4, 'pushM': -13, 'pitchDeg': 0, 'arcUpM': 5, 'wideDeg': 5}
