"""Km 0–7: Hosmer's grove in the cloud, the ranch above it, the young black flow, the māmane in flower."""


def apply(S, api):
    put, up, dn, R = (api[k] for k in ('put', 'up', 'dn', 'R')); P = S['place']
    # what stood there without a reason: crags like tree stumps, stops with a crowd at each
    P[:] = [p for p in P if p['asset'] not in ('ha_aacrag', 'ha_aacragb', 'ha_nene')]
    grove, tall = ('alpineash0', 'alpineash1', 'alpineash0'), ('sugi0', 'sugi1'); row = lambda a, b, l, sides, sp, e, **o: {'fromM': a, 'toM': b, 'lateralM': l, 'everyM': e, 'species': list(sp), 'gap': .12, **({} if sides == 'both' else {'sides': sides}), **o}
    # the grove: foresters tried ninety kinds of tree here a century ago; eucalyptus and dark sugi cedars stayed
    S['treeRows'] = [row(118, 1330, 9, 'both', grove, 5.5, latToM=34, scale=.62), row(118, 1330, 8.5, 'both', tall, 11, latToM=36, scale=.72), row(130, 1280, 28, 'both', grove, 5, latToM=95, scale=.68), row(130, 1280, 26, 'both', tall, 13, latToM=80, scale=.85), row(1480, 1760, 13, 'both', grove, 12, latToM=60, scale=.55),
                    # māmane, small round trees yellow with flower
                    row(5240, 6980, 9, 'both', ('mimosa0',), 11, latToM=30, scale=.8, gap=.25), row(5300, 6900, 24, 'both', ('mimosa0',), 11, latToM=80, scale=.95, gap=.25), row(7150, 8350, 10, 'both', ('mimosa0',), 26, latToM=44, scale=.7, gap=.35), row(2700, 3380, 14, 'right', ('mimosa0',), 34, latToM=60, scale=.75, gap=.3)]
    S['suite']['trees'].update({'alpineash0': 'alpineash', 'alpineash1': 'alpineash', 'sugi0': 'sugi', 'sugi1': 'sugi', 'mimosa0': 'mimosa'})      # (the phones' version)
    S['treeTileM'] = 1280
    # the ranch: walls on the uphill side, wire on the other, a gap where the gate is
    n = 0
    for a, b, sd in ((1620, 2330, 'right'), (2362, 3180, 'right'), (1630, 1790, 'left'), (3430, 3520, 'left')):
        for k in range(int((b - a) / 5.9)): n += 1; P.append(put(('hk_wall', 'hk_wallb')[n % 2], round(a + 5.9 * k, 1), sd, round(8.2 + .5 * __import__('math').sin(k / 7), 2), facing='along', rot=90, lean=True, unlessBuilt=2, keep=True))
    for a, b, sd in ((2840, 3380, 'left'), (880, 1360, 'right')):
        for k in range(int((b - a) / 5.95)): P.append(put('hk_fence', round(a + 5.95 * k, 1), sd, 8.6, facing='along', rot=90, lean=True, unlessBuilt=2, keep=True))
    P += [put('hk_gate', 2346, 'right', 9.4, clearM=6, keep=True), put('hk_shed', 2392, 'right', 24, clearM=8, keep=True), put('hk_tank', 2030, 'right', 17, clearM=7, keep=True), put('hk_paniolo', 2310, 'right', 13.4, clearM=3, keep=True, scale=1.18, rot=60), put('hk_paniolo', 3120, 'right', 15, clearM=3, keep=True, scale=1.15, rot=150)]
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': 'cow', 'count': c, 'spreadM': s, 'walk': .15, 'scale': 1.18} for m, sd, l, c, s in ((1790, 'right', 22, 5, 11), (2070, 'right', 26, 6, 10), (2560, 'right', 21, 8, 14), (3010, 'left', 20, 5, 11), (3160, 'right', 26, 6, 13))]
    # the young flow: its own crust is grown by the engine; here what stands out of it
    P += [put('hk_tube', 4150, 'left', 24, clearM=8, keep=True, scale=1.15), put('hk_hornito', 3760, 'left', 26, clearM=6, keep=True, scale=1.1), put('hk_hornito', 3815, 'left', 40, clearM=5, keep=True, scale=.75, rot=80), put('hk_hornito', 4690, 'left', 29, clearM=6, keep=True, scale=1.35, rot=200), put('hk_ribc', 4420, 'left', 15, clearM=6, keep=True, facing='along', rot=0, scale=1.1), put('hk_hornito', 4960, 'right', 25, clearM=6, keep=True, scale=.95, rot=130)]
    # māmane: yellow in the morning, more of it the nearer the gulch
    P += [put('hk_bombsb', m, up(m), l, clearM=4, unlessBuilt=3, rot=(m * 7) % 360, scale=s) for m, l, s in ((5700, 11, 1.3), (6120, 11, 1.5), (6560, 12, 1.2))]
    P += [put('hk_ribc', m, up(m), round(8.4 + 5.5 * s, 1), clearM=6, unlessBuilt=4, facing='along', rot=2 * r, scale=s) for m, l, s, r in ((5390, 17, 1.2, 0), (5560, 15, 1.35, 8), (5940, 15, 1.2, -6), (6330, 15, 1.4, -10), (6720, 16, 1.3, 5), (7330, 16, 1.2, 4), (7600, 17, 1.5, -5), (7930, 16, 1.2, 8), (8290, 17, 1.45, 2), (8560, 16, 1.2, -8), (8900, 17, 1.4, 4), (9190, 16, 1.3, 0))]
    P += [put('hk_nene', 6930, 'left', 8.4, clearM=3, keep=True, scale=1.25), put('hk_nene', 2640, 'left', 8.2, clearM=3, keep=True, scale=1.2, rot=140)]
