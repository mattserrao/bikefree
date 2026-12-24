"""[patios treatment, 23 Dec 2026] What grows, chapter by chapter: ashes and jacarandas along the city's pavements; above them the hills' tall eucalyptus with purple sietecueros at the road; dark encenillo under pine near the top. The planter's names stay the
pack's (guamo, gualanday, eucalipto, guayacan …), which the Classic world draws; the engine grows its own for them (js/engine/routes.js "patios"). And the forest's finds: a shrine, a bear at the wood's edge, big leaves by the streams."""


def loose(a, b, lo, hi, every, sp, gap=.1, **o): return {'fromM': a, 'toM': b, 'lateralM': lo, 'latToM': hi, 'everyM': every, 'species': list(sp), 'gap': gap, **o}


def apply(S, api):
    Z = S['vegetation']['zones']; T = S['street']['items']
    Z['bands'] = [{'maxM': 2700, 'mix': {'eucalipto': .30, 'guamo': .30, 'encenillo': .32, 'guayacan': .03}}, {'maxM': 2900, 'mix': {'eucalipto': .44, 'pino': .20, 'encenillo': .32, 'guayacan': .02}, 'wet': {'encenillo': .7, 'yarumo': .12, 'eucalipto': .18}},
                  {'mix': {'encenillo': .46, 'pino': .26, 'eucalipto': .22, 'guayacan': .03}, 'wet': {'encenillo': .8, 'sarro': .2}}]
    Z['town'] = {'guamo': .5, 'encenillo': .44, 'guayacan': .06}; Z['broadleaf'] = {'encenillo': .5, 'eucalipto': .4, 'guayacan': .1}
    G, J = ('guamo0', 'guamo1'), ('gualanday0',)
    row = lambda a, b, l, sd, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .05, **({} if sd == 'both' else {'sides': sd}), **o}
    S['treeRows'] = [row(210, 750, 6.2, 'left', ('guamo0', 'gualanday0', 'guamo1'), 24, scale=.8), row(222, 750, 6.2, 'right', ('guamo0', 'guamo1', 'gualanday0'), 24, scale=.8), row(930, 1560, 5.6, 'both', ('guamo0', 'gualanday0', 'guamo0'), 30, scale=.72), row(1580, 2130, 5.2, 'left', ('gualanday0', 'guamo0'), 34, scale=.7),
                     loose(2180, 2600, 9, 20, 26, ('eucalipto0', 'eucalipto1'), .15, sides='right'), loose(2170, 2620, 8, 12, 80, ('guayacan0',), .2, sides='right', scale=.8),
                     loose(3470, 4960, 7.4, 20, 15, ('eucalipto0', 'eucalipto1', 'eucalipto1'), .12), loose(3480, 4950, 8, 14, 88, ('guayacan0',), .2, scale=.8), loose(3500, 4960, 9, 17, 30, ('encenillo0',), .2),
                     {**row(1175, 1335, 5.6, 'left', ('guamo0', 'guamo1'), 15), 'scale': .7}, loose(2760, 3440, 8, 20, 6, ('encenillo0', 'encenillo0', 'guayacan0', 'encenillo0'), .15, sides='right', scale=.36), loose(2180, 3440, 9, 24, 13, ('encenillo0', 'guayacan0', 'encenillo0', 'encenillo0'), .15, sides='right', scale=.42), loose(2190, 3440, 16, 34, 17, ('encenillo0', 'eucalipto1', 'encenillo0'), .15, sides='right', scale=.62)]
    S['treeTileM'] = 640
    it = lambda a, m, sd, lat, **o: T.append({'asset': a, 'atM': m, 'side': 'left' if sd < 0 else 'right', 'lat': lat, 'r': .6, **o})
    it('oso', 4640, 1, 7.0, rot=-40, keep=True)
    for m, sd in ((2062, 1), (2084, 1), (2106, 1), (2122, 1), (3556, 1), (3572, 1), (3608, -1), (4150, 1), (4702, 1), (4716, 1), (5122, 1), (5130, -1), (5380, -1), (5386, 1), (6100, -1)): it('hoja', m, sd, 7.4 + (m % 5) * .5, scale=.7); it('hoja', m + 2.2, sd, 9.0 + (m % 3) * .5, scale=.95, rot=70)
    # a small farm in a clearing, km 3.86–4.0: pasture fence, washing, hens, a gate; the wood stands back
    S['viewLanes'].append({'fromM': 3850, 'toM': 4020, 'widthM': 30}); S['viewLanes'].append({'fromM': 4490, 'toM': 4610, 'widthM': 13})
    for lat, r in ((36, 22), (72, 30), (115, 36)):
        from patios import lap
        M = lap()
        for m in range(4500, 4610, 26): la, lo = M.spot(m, -lat); S['viewLanes'].append({'lat': la, 'lon': lo, 'widthM': r})
    for sd in (-1, 1): S['street']['fences'].append({'fromM': 3846, 'toM': 4024, 'side': 'left' if sd < 0 else 'right', 'asset': 'cerca', 'stepM': 3, 'back': .5, 'tight': 1})
    for a, m, sd, lat, o in (('frutas', 3872, 1, 6.6, {}), ('gallinas', 3880, 1, 8.2, {}), ('ropa', 3912, 1, 11, {}), ('gallinas', 3920, 1, 9, {}), ('mata1', 3900, 1, 7, {}), ('sietecueros', 3940, 1, 11, {}), ('piedra', 3890, -1, 7.5, {}), ('sietecueros', 3965, -1, 10, {}), ('banca', 3950, 1, 6.2, {}), ('perro', 3953, 1, 6.6, {})): it(a, m, sd, lat, **o)
    # the foot of the cut hillside: big leaves and flowering bushes where it was bare earth
    ev = lambda a, b, things, sd, lat, step, **o: S['street']['every'].append({'fromM': a, 'toM': b, 'assets': list(things), 'side': 'left' if sd < 0 else 'right', 'lat': lat, 'everyM': step, 'r': .6, 'turn': 160, **o})
    for a, b in ((2160, 2630), (2800, 3205), (3360, 3440), (3440, 4940)): ev(a, b, ('mata0', 'mata1', 'mata0', 'mata2'), 1, 6.2, 7 if b < 3441 else 12, spread=1.6, scales=[.7, 1.15])
    ev(3440, 4940, ('mata1', 'mata2', 'mata0'), -1, 6.4, 19, spread=1.6, scales=[.7, 1.1])
    ev(4180, 4345, ('seto', 'maceta0', 'seto', 'maceta1'), 1, 6.0, 6)      # before the houses in the wood
    ev(2215, 2290, ('maceta0', 'maceta2', 'banca'), 1, 4.7, 8)
