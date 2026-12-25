"""Km 0–9: Guanyuan in the thin mist, tall hemlocks and mossy oaks, the small things of the wood; the firs grow lower and thinner towards the ridge, the last of them dead and white."""


def apply(S, api):
    put, up, dn = api['put'], api['up'], api['dn']; P = S['place']; k = lambda a, m, sd, l, **o: put(a, round(m, 1), sd, l, **{'clearM': 5, 'unlessBuilt': 0, 'keep': True, **o})
    Z = S['vegetation']['zones']; Z['bands'] = [{'maxM': 2560, 'mix': {'aspruce': .55, 'ash': .30, 'afir': .15}}, {'maxM': 2760, 'mix': {'aspruce': .62, 'afir': .26, 'ash': .12}}, {'mix': {'afir': .80, 'aspruce': .20}}]; Z['broadleaf'] = {'ash': .5, 'aspruce': .5}; S['vegetation']['forestDensity'] = .95
    # Guanyuan: the post and a stall
    P += [k('wl_police', 158, 'right', 15, roadYM=.15), k('wl_lodge', 44, 'right', 27, roadYM=.1, scale=.72, clearM=16), k('wl_stallb', 108, 'left', 10, roadYM=.05), k('wu_kar', 92, 'right', 9, facing='along', rot=180), k('wu_scooters', 122, 'right', 8.6)]
    # the farmer's lift over the valley, a shrine's place under the oldest tree, the pheasants, tea by the road
    P += [k('wl_cable', 1995, 'left', 8.8, facing='away', scale=1.1, clearM=9, roadYM=-.3), k('wl_mikado', 2830, 'right', 6.4, scale=1.2, rot=20, clearM=3), k('wl_deck', 3225, 'left', 10.4, facing='away', roadYM=.1), k('wl_stallb', 3201, 'left', 9.4, roadYM=0), k('wl_break', 3246, 'left', 7.8, roadYM=0, rot=180, scale=1.15, clearM=3), k('wl_temple', 1702, 'right', 14.5, scale=.55, roadYM=.2)]
    S['roadsidePeople'] += [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f} for m, sd, l, n, a, p, f in ((108, 'left', 7.4, 4, 7, 'talk', 'around'), (3226, 'left', 9.8, 5, 8, 'talk', 'away'), (3245, 'left', 9.3, 2, 2, 'talk', 'around'))]
    # white trunks where the last wood burned
    row = lambda a, b, l, sides, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .15, **({} if sides == 'both' else {'sides': sides}), **o}
    S['treeRows'] = [row(4500, 6900, 9, 'both', ('afir0', 'aspruce0'), 21, latToM=26, scale=.8, gap=.3), row(7250, 8950, 10, 'both', ('walnut0',), 34, latToM=60, scale=.95, gap=.25), row(7300, 8900, 9, 'both', ('afir1',), 26, latToM=34, scale=.62, gap=.3)]; S['treeTileM'] = 900
