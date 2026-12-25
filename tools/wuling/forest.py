"""Km 0–9: Guanyuan in the thin mist, tall hemlocks and mossy oaks, the small things of the wood; the firs grow lower and thinner towards the ridge, the last of them dead and white."""


def apply(S, api):
    put, up, dn = api['put'], api['up'], api['dn']; P = S['place']; k = lambda a, m, sd, l, **o: put(a, round(m, 1), sd, l, **{'clearM': 5, 'unlessBuilt': 0, 'keep': True, **o})
    Z = S['vegetation']['zones']; Z['bands'] = [{'maxM': 2560, 'mix': {'aspruce': .55, 'ash': .30, 'afir': .15}}, {'maxM': 2760, 'mix': {'aspruce': .62, 'afir': .26, 'ash': .12}}, {'mix': {'afir': .80, 'aspruce': .20}}]; Z['broadleaf'] = {'ash': .5, 'aspruce': .5}; S['vegetation']['forestDensity'] = .95
    # Guanyuan: the post and a stall
    P += [k('wl_police', 158, 'right', 15, roadYM=.15), k('wl_lodge', 44, 'right', 24, roadYM=-.3, scale=.72, clearM=16), k('wl_yard', 44, 'right', 13, roadYM=-.42, clearM=8, lean=True), k('wl_stallb', 108, 'left', 10, roadYM=.05), k('wl_stall', 92, 'left', 10, roadYM=.05), k('wl_strings', 74, 'right', .01, facing='along', overRoad=True, roadYM=0), k('wl_strings', 128, 'right', .01, facing='along', overRoad=True, roadYM=0), k('wu_kar', 92, 'right', 9, facing='along', rot=180), k('wu_scooters', 122, 'right', 8.6)]
    # the farmer's lift over the valley, a shrine's place under the oldest tree, the pheasants, tea by the road
    P += [k('wl_cable', 1995, 'left', 8.8, rot=180, scale=1.1, clearM=14, roadYM=-.3, overRoad=True), k('wl_mikado', 3292, 'right', 6.8, scale=1.5, rot=-65, clearM=9, overRoad=True, roadYM=-.30), k('wl_deck', 3225, 'left', 10.4, rot=180, roadYM=.1), k('wl_stallb', 3201, 'left', 9.4, roadYM=0), k('wl_break', 3246, 'left', 7.8, roadYM=0, rot=180, scale=1.15, clearM=3), k('wl_temple', 1702, 'right', 14.5, scale=.55, roadYM=.2, clearM=13)]
    P += [k('wl_timber', 690, 'right', 12.5, roadYM=.05, rot=6), k('wl_pavilion', 1010, 'left', 13, roadYM=-.2, clearM=8), k('wl_tea', 2290, 'right', 14.5, roadYM=.25), k('wl_timber', 2700, 'right', 12.5, rot=-8, scale=.9), k('wl_stallc', 5905, up(5905), 10, roadYM=0), k('wl_pavilion', 6610, 'left', 13, roadYM=-.6, clearM=8)]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((108, 'left', 7.4, 4, 7, 'talk', 'around'), (3226, 'left', 9.8, 5, 8, 'talk', 'away'), (3245, 'left', 9.3, 2, 2, 'talk', 'around'))]
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': 'sika', 'count': c, 'spreadM': 9, 'walk': .1} for m, sd, l, c in ((2560, 'right', 13, 3), (8960, 'right', 17, 5), (10480, 'right', 16, 4), (12980, 'left', 17, 4))]
    S['raceDay']['barriers'][0]['toM'] = 180
    # white trunks where the last wood burned
    row = lambda a, b, l, sides, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .15, **({} if sides == 'both' else {'sides': sides}), **o}
    S['viewLanes'] = [{'fromM': 3140, 'toM': 3280, 'widthM': 26}, {'fromM': 1130, 'toM': 1192, 'widthM': 15}, {'fromM': 2362, 'toM': 2394, 'widthM': 10}, {'fromM': 2394, 'toM': 2424, 'widthM': 17}, {'fromM': 2960, 'toM': 2992, 'widthM': 10}, {'fromM': 2992, 'toM': 3022, 'widthM': 17}, {'fromM': 6696, 'toM': 6726, 'widthM': 12}, {'fromM': 7090, 'toM': 7330, 'widthM': 60}, {'fromM': 5440, 'toM': 5600, 'widthM': 24}, {'fromM': 8640, 'toM': 8760, 'widthM': 60}]
    S['treeRows'] = [row(4500, 6900, 12, 'both', ('afir0', 'aspruce0'), 21, latToM=28, scale=.8, gap=.3), row(7250, 8950, 10, 'both', ('walnut0',), 34, latToM=60, scale=.95, gap=.25), row(7300, 8900, 9, 'both', ('afir1',), 26, latToM=34, scale=.62, gap=.3)]; S['treeTileM'] = 900
    # woods with a character each: moss-hung oaks at the shrine, a dark aisle of slim firs after the falls, oaks again above the village, firs below the tree line; between them the old hemlocks
    S['vegetation']['zones']['stands'] = [{'fromM': a, 'toM': b, 'reachM': 130, 'share': .92, 'mix': m} for a, b, m in ((1270, 1940, {'ash': 1}), (2440, 3130, {'afir': 1}), (4240, 4900, {'ash': 1}), (5900, 6660, {'afir': 1}))]
    # stone walls where the bank was cut, in place of bare rock
    from .land import CUTS
    for a, b, sg, H in CUTS:
        if H > 4 or 3700 < a < 4000: continue
        n = round((b - a + 12) / 4.9); P += [k(('wl_ret', 'wl_retb')[i % 2] if 0 < i < n - 1 else 'wl_retlow', round(a - 6 + 4.9 * i + 2.5, 1), 'right' if sg > 0 else 'left', 7.5, roadYM=-.15, lean=True, clearM=2) for i in range(n)]
        S['viewLanes'].append({'fromM': a - 8, 'toM': b + 8, 'widthM': 9.5})      # (no tree between the road and the wall)
