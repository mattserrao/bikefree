"""The climb from La Vorágine: farms with their gates, coffee and plantain, a tunnel of guadua, a table with a view."""


def apply(S, api):
    put, P = api['put'], S['place']; fence = lambda p: p['asset'] == 'as_cerca'; P[:] = [p for p in P if not (fence(p) and (10955 < p['atM'] < 11055 or 9050 < p['atM'] < 9260))]; Q = S['roadsidePeople']; T = S['treeRows']
    S['homes']['fields'] = [{'fromM': a, 'toM': b, 'side': sd, 'offM': o, 'asset': c} for a, b, sd, o, c in ((2680, 2950, 'left', [30, 74], ['fm_platanos']), (3290, 3880, 'left', [28, 90], ['fm_cana']), (3420, 4060, 'right', [26, 84], ['fm_cana']), (3900, 4180, 'left', [16, 60], ['fm_platanos', 'fm_mais']), (8640, 8860, 'left', [14, 44], ['fm_cafe']), (9880, 10010, 'right', [13, 46], ['fm_cafe', 'fm_platanos']), (10150, 10420, 'right', [13, 52], ['fm_cafe']), (10700, 11010, 'left', [14, 44], ['fm_platanos']), (10760, 11000, 'right', [40, 78], ['fm_cafe']), (11280, 11480, 'right', [12, 40], ['fm_cafe']), (12480, 12760, 'left', [12, 38], ['fm_cafe', 'fm_platanos']), (13080, 13380, 'left', [14, 44], ['fm_cafe']), (13560, 13715, 'left', [62, 118], ['fm_cafe', 'fm_platanos']))]
    # the farms: big painted houses with their corridors, a gate at the road
    for a, m, sd, l, g in (('co_finca', 7650, 'left', 22, 7632), ('co_fincab', 8760, 'left', 21, 8742), ('co_fincac', 9930, 'right', 24, 9912), ('co_finca', 10300, 'right', 23, 10282), ('co_fincab', 10880, 'right', 23, 10862), ('co_fincac', 12640, 'left', 24, 12622), ('co_finca', 13240, 'left', 23, 13222)):
        P += [put(a, m, sd, l, clearM=15, unlessBuilt=7), put('co_portadafinca', g, sd, 9.4, clearM=4, unlessBuilt=3)]
    gates = [p['atM'] for p in P if p['asset'] in ('co_portadafinca',)]; P[:] = [p for p in P if not (fence(p) and any(abs(p['atM'] - g) < 6.5 for g in gates))]
    # a tunnel of giant bamboo, two hundred metres of it, its feet well off the road
    for lat, e in ((8.2, 5.2), (11.5, 6.5)): T.append({'fromM': 9560, 'toM': 9790, 'lateralM': lat, 'everyM': e, 'sides': ['left', 'right'], 'species': ['guadua0', 'guadua1'], 'scale': 1.25, 'gap': .05})
    # km 9.2: the first table with a view, and who sits at it
    P += [put('pa_kiosco', 9230, 'right', 9.4, clearM=4), put('pa_hamaca', 9242, 'right', 9.2, clearM=2), put('as_moto', 9221, 'right', 6.4, facing='along', rot=70), put('pa_bicis', 9214, 'right', 7.2, clearM=2)]; Q += [{'atM': 9230, 'side': 'right', 'lat': [8.2, 10.8], 'alongM': 1.5, 'count': 5, 'pose': 'sit', 'seatM': .55, 'face': 'around'}, {'atM': 9217, 'side': 'right', 'lat': [8.2, 9.6], 'alongM': 2.4, 'count': 3, 'pose': 'mixed', 'face': 'away'}]
    # km 11.6: juice at the bend over the valley
    P += [put('as_frutas', 11590, 'left', 8.8, clearM=3), put('as_banca', 11604, 'left', 6.8, rot=180, clearM=1)]; Q += [{'atM': 11592, 'side': 'left', 'lat': [5.6, 6.8], 'alongM': 3, 'count': 4, 'pose': 'mixed'}]
