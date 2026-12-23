"""The road between the towns, in five events: the sculptures' hill, the dry creek, the old mine, the sheep station with the tramway beside the road, the empty red land with its animals."""
from silverton import way
from silverton.ground import HILL, CREEK, MINE


def apply(S, api):
    put, R, row = api['put'], api['R'], api['row']; P = S['place']
    def clear(a, b, sd, *keep): P[:] = [p for p in P if not (a <= p.get('atM', -1) <= b and p.get('side') == sd and p['asset'] not in keep)]
    clear(5500, 6700, 'left'); clear(11300, 12250, 'left'); clear(11300, 12250, 'right'); clear(14900, 15700, 'right'); clear(20180, 20490, 'right'); clear(17300, 24500, 'left', 'au_emu', 'au_roo')
    T = lambda name, spots, **o: P.extend(put(name, m, sd, l, **{'clearM': 5, **o}) for m, sd, l in spots)
    # km 5.7–6.4: six figures of sandstone on the crest, against the sun
    for a, du, l, sc, rot in (('sv_wave', -165, 44, 1.5, -60), ('sv_twist', -100, 52, 1.55, -20), ('sv_ring', -36, 46, 1.9, -50), ('sv_stones', 34, 54, 1.6, 0), ('sv_sail', 100, 45, 1.75, -46), ('sv_wing', 172, 50, 1.7, -50)): P.append(put(a, HILL + du, 'left', l, scale=sc, rot=rot, clearM=9))
    T('au_bench', ((HILL + 2, 'left', 38),), clearM=2)
    # km 11.4–12.1: river red gums along the creek and up to the road (great trees), the depth posts of the floodway
    S['treeRows'] += [row(CREEK - 60, CREEK + 90, l, 'both', ('redgum1', 'redgum0'), 19, scale=1.35 + .1 * (i % 3), gap=.25) for i, l in enumerate((17, 34, 52, 76, 104, 140, 185))] + [row(CREEK - 330, CREEK - 70, 14, 'both', ('redgum1', 'mulga1', 'redgum0'), 46, scale=1.1, gap=.2), row(CREEK + 100, CREEK + 380, 15, 'both', ('redgum0', 'mulga1'), 52, scale=1.1, gap=.2)]
    S['dryCreeks'] = [{'atM': CREEK, 'widthM': 27, 'reachM': 330, 'bends': [[26, 105, 0], [9, 37, 1]], 'color': '#d9b48a', 'edge': '#a5673f'}]
    # tracks of bare earth from the road to what stands there (the same ribbon as the creek's sand, four metres wide)
    for m, sd, reach, turn, wide in ((HILL - 30, -1, 46, 14, 4.2), (9548, -1, 38, -10, 4), (MINE - 62, 1, 62, -16, 4.4), (17404, -1, 34, 8, 4), (20222, 1, 60, -14, 4.4), (20352, 1, 26, 0, 6), (25344, 1, 80, 6, 5), (25586, -1, 90, -4, 5), (26760, 1, 230, 20, 4), (28330, -1, 190, -24, 4)): S['dryCreeks'].append({'atM': m, 'widthM': wide, 'reachM': reach, 'roadM': 3.7, 'turn': turn, 'sides': [sd], 'bends': [[2.5, 23, m % 5]], 'color': '#c4875a', 'edge': '#a5673f', 'liftM': .06})
    T('au_rocks', ((CREEK - 40, 'left', 24), (CREEK + 34, 'right', 27)), scale=.8)
    # km 14.9–15.6: the mine
    P += [put('sv_smelter', MINE + 14, 'right', 44, clearM=9, scale=1.15), put('sv_enginehouse', MINE - 34, 'right', 40, clearM=12, scale=1.1, rot=-12), put('sv_headgear', MINE + 62, 'right', 62, clearM=10, scale=1.25, rot=40), put('au_spoil', MINE + 96, 'right', 128, clearM=26, scale=.42, rot=20), put('au_spoil', MINE - 70, 'right', 132, clearM=26, scale=.36, rot=-30), put('au_ruin', MINE - 96, 'right', 27, clearM=7), put('au_ruin', MINE + 128, 'right', 30, clearM=7, rot=80)]
    for i in range(5): P.append(put('sv_orecart', MINE + 34 + i * 3.1, 'right', 25 + i * .25, clearM=2, rot=4))
    # km 17.5–24: the station, right; the tramway, left (sceneries' "linesideTrain": js/world/toolbox/life/lineside-train.js)
    P += [put('sv_woolshed', 20360, 'right', 34, clearM=22), put('sv_yards', 20402, 'right', 28, clearM=14) , put('au_ironhouse', 20270, 'right', 30, clearM=9), put('au_tank', 20312, 'right', 26, clearM=4), put('au_windpump', 20450, 'right', 36, clearM=6), put('sv_letterbox', 20214, 'right', 6.8, rot=10), put('au_windpump', 22450, 'right', 32, clearM=6), put('au_tank', 22466, 'right', 40, clearM=4)]
    S['homes'].setdefault('place', []).extend([{'asset': 'ob_shed', 'atM': 20292, 'side': 'right', 'offM': 46}, {'asset': 'ob_stone', 'atM': 20236, 'side': 'right', 'offM': 26}, {'asset': 'ob_iron', 'atM': 9560, 'side': 'left', 'offM': 26}, {'asset': 'ob_shed', 'atM': 9590, 'side': 'left', 'offM': 34}, {'asset': 'ob_miner', 'atM': 17420, 'side': 'left', 'offM': 24}])
    P += [put('au_windpump', 9620, 'left', 30, clearM=6), put('sv_letterbox', 9535, 'left', 6.8, rot=-12), put('au_ute', 9572, 'left', 17, rot=70, clearM=3)]
    S['linesideTrain'] = {'fromM': 17950, 'toM': 24350, 'side': 'left', 'lat': 21, 'inM': 260, 'outM': 420, 'inLat': 74, 'outLat': 150, 'gaugeM': 1.24, 'setOutM': 18170, 'standM': 18338, 'leaveM': 23300, 'leadM': 78, 'maxMps': 17, 'cars': [['sv_loco', 9.6], ['sv_tender', 4.9], ['sv_coach', 11.4], ['sv_coach', 11.4], ['sv_orewagon', 5.9], ['sv_orewagon', 5.9], ['sv_orewagon', 5.9]], 'chimney': [0, 4.35, -3.55], 'rods': ['sv_rods', .24, .54], 'smoke': '#f2c99a', 'bed': '#8f6b50', 'sleeper': '#5b4536', 'rail': '#8d7a6c'}
    P += [put('sv_halt', 18320, 'left', 26.6, rot=180, clearM=8), put('sv_watertank', 21240, 'left', 28.5, rot=180, clearM=5), put('sv_halt', 23860, 'left', 26.6, rot=180, clearM=8)]
    # between them: something of size every few hundred metres, most of it alive or alone
    T('au_rocks', ((7320, 'right', 19), (8480, 'right', 17), (10240, 'left', 20), (13050, 'left', 17), (14150, 'right', 18), (16250, 'right', 19), (17050, 'right', 17), (18900, 'right', 18), (21650, 'right', 17), (23200, 'right', 18), (24550, 'right', 20), (27750, 'left', 18)), scale=1.25)
    T('au_ruin', ((8260, 'left', 27), (13480, 'right', 26), (22960, 'right', 30)), clearM=7); T('au_camel', ((22420, 'right', 24),)); T('au_emu', ((12850, 'left', 14), (16700, 'left', 15), (26350, 'left', 13), (27180, 'right', 15), (28350, 'left', 14)), clearM=3); T('au_roo', ((8900, 'right', 15), (14420, 'left', 15), (17150, 'left', 14), (26800, 'right', 15), (27900, 'right', 14)), clearM=3)
    S['treeRows'] += [row(a, b, l, sd, ('mulga0', 'redgum1', 'mulga1'), e, scale=1.15, gap=.3) for a, b, l, sd, e in ((7000, 9900, 19, 'right', 145), (8000, 10900, 23, 'left', 170), (12500, 14800, 20, 'both', 155), (15800, 17800, 21, 'both', 150), (18200, 23900, 24, 'right', 165), (24200, 24950, 16, 'both', 70), (26100, 28900, 26, 'both', 230))]
    # the mob in the yards and outside them
    S['life']['sheep'] = [{'atM': 20402, 'side': 1, 'lateralM': 28, 'radiusM': 5, 'count': 14}, {'atM': 20520, 'side': 1, 'lateralM': 34, 'radiusM': 16, 'count': 16}]
    # galahs in the grass, which go up as you come and wheel over the road
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 8, 'riseM': 62, 'span': .95, 'body': '#e07a90', 'back': '#c3c5ca', 'wing': '#aeb2ba'} for m, sd, l, n in ((4720, 'right', 15, 40), (10480, 'left', 15, 34), (16620, 'right', 14, 44), (24560, 'left', 15, 48), (28080, 'right', 15, 40))]
    # km 3.3–5: the last of the town, a small holding with its pens, trees to the first rise
    P += [put('sv_yards', 4390, 'right', 27, clearM=14), put('au_tank', 4352, 'right', 32, clearM=4), put('au_windpump', 4425, 'right', 40, clearM=6), put('sv_letterbox', 4318, 'right', 6.8, rot=14), put('au_ute', 4338, 'right', 17, rot=60, clearM=3)]
    S['homes']['place'] += [{'asset': 'ob_stone', 'atM': 4326, 'side': 'right', 'offM': 23}, {'asset': 'ob_shed', 'atM': 4362, 'side': 'right', 'offM': 44}]; S['dryCreeks'].append({'atM': 4336, 'widthM': 4.2, 'reachM': 48, 'roadM': 3.7, 'turn': 8, 'sides': [1], 'bends': [[2, 21, 1]], 'color': '#c4875a', 'edge': '#a5673f', 'liftM': .06}); S['life']['sheep'].append({'atM': 4390, 'side': 1, 'lateralM': 27, 'radiusM': 5, 'count': 12})
    # km 26.8: a second, smaller creek (the map has it), its gums; from here on the wind farm stands over the road's right side, larger than it is
    S['dryCreeks'].append({'atM': 26850, 'widthM': 15, 'reachM': 260, 'bends': [[17, 70, 0], [6, 29, 1]], 'color': '#d9b48a', 'edge': '#a5673f'}); S['treeRows'] += [row(26810, 26900, l, 'both', ('redgum1', 'redgum0'), 17, scale=1.25, gap=.2) for l in (15, 29, 47, 70, 98)] + [row(3300, 5200, 17, 'both', ('redgum1', 'mulga0', 'mulga1'), 74, scale=1.05, gap=.2)]
    R2 = api['R']; far = [p for p in P if p['asset'] == 'au_turbine']; assert len(far) == 15
    for k, p in enumerate(far[:7]): p['lat'], p['lon'] = way.at(27250 + k * 265, 360 + 150 * (k % 2) + R2.randrange(-30, 30)); p['scale'] = .72; p['rot'] = round(-(262 + R2.randrange(-6, 7)), 2)
    P += [put('au_ruin', 27380, 'left', 25, clearM=7), put('au_rocks', 28420, 'right', 18, scale=1.3, clearM=5)]
    P += [put('au_ruin', 30240, 'right', 24, clearM=7, scale=1.1), put('au_rocks', 30330, 'left', 17, scale=1.7, clearM=5)]
