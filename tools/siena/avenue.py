"""The avenue into the city (km 17.3–18.3): closed fronts with shops and cafés, plane trees along the kerbs, the outer gate over the road at km 18.0; and the gate of Fontebranda at the foot of the old streets."""


def apply(S, api):
    put, PORTA, P = api['put'], api['PORTA'], S['place']; O = S['oldTown']
    BIG = ['palazzo', 'bottega', 'alta', 'osteria', 'palazzo', 'loggia', 'alta', 'bottega']; W = {'roadM': 4.0, 'walkM': 4.8, 'slabs': False}
    O['stretches'] = O['stretches'] + [{'fromM': 17268, 'toM': 17640, 'houses': BIG, **W, 'gaps': [[17462, 17474, 'left'], [17550, 17562, 'right']]}, {'fromM': 17650, 'toM': 17986, 'houses': BIG[3:] + BIG[:3], **W, 'gaps': [[17800, 17812, 'right'], [17880, 17892, 'left']]}, {'fromM': 18004, 'toM': 18300, 'houses': BIG[5:] + BIG[:5], **W, 'gaps': [[18120, 18132, 'left']]}]
    O['busy'] = O['busy'] + [[17360, 17440], [17700, 17780], [18060, 18110], [18200, 18260]]
    O['reachM'] = 1500; O['thinShadow'] = True
    PLANE = ['castagno0', 'castagno1']      # (planes: js/engine/routes.js)
    S['treeRows'] += [{'fromM': a, 'toM': b, 'everyM': 15, 'lateralM': 6.7, 'sides': ['left', 'right'], 'species': PLANE, 'scale': .46, 'gap': .05} for a, b in ((17310, 17630), (17660, 17950))] + [{'fromM': 18030, 'toM': 18280, 'everyM': 19, 'lateralM': 6.7, 'sides': ['right'], 'species': PLANE, 'scale': .46, 'gap': .05}]
    P += [put('si_porta', 17995, 'right', 0, facing='along', clearM=20, overRoad=True, keep=True, roadYM=0), put('si_porta', PORTA, 'right', 0, facing='along', clearM=15, overRoad=True, keep=True, roadYM=0, scale=.8)]
    P += [put('gh_lampione', m, sd, 5.0, keep=True) for a, b in ((17310, 17950), (18030, 18280)) for m in range(a + 8, b, 45) for sd in (('left', 'right')[(m // 45) % 2],)]
    for z in S['road']['zones']:
        if z['fromM'] == 13400: z.update(toM=17280, centre=.8)
    S['road']['zones'] = sorted(S['road']['zones'] + [{'fromM': 17280, 'toM': 18300, 'surface': 'worn', 'tone': 1.2, 'warm': .45, 'pavedM': 6.9, 'edges': False}, {'fromM': 18300, 'toM': PORTA - 900, 'surface': 'worn', 'patches': .5, 'tone': 1.25, 'warm': .2, 'pavedM': 6.2, 'centre': .8}], key=lambda z: z['fromM'])
    api['none'].append([*api['way'].at(17995), 24])
