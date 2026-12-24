"""The top: the guadua arch, the eagle on its rock, a lookout over the valley, eating houses, the club come up before you; kites over the meadow and paragliders beyond it."""


def apply(S, api):
    put, P, END = api['put'], S['place'], api['END']; Q = S['roadsidePeople']; N = lambda m, sd, l, n, pose='mixed', along=5, **o: Q.append({'atM': m, 'side': sd, 'lat': l, 'alongM': along, 'count': n, 'pose': pose, **o})
    W0 = lambda m: [float(v) for v in api['W'](m)]
    P[:] = [p for p in P if not (p.get('atM', 0) > 13520 and p['asset'].startswith('as_'))]
    P += [put('pa_arco_cima', 13664, 'right', 0, facing='along', overRoad=True, roadYM=0), put('pa_aguila', 13722, 'right', 11.5, facing='along', rot=150, clearM=6, scale=1.15, roadYM=0), put('pa_mojon', 13703, 'left', 6.8, clearM=2, roadYM=-.45),
          put('pa_mirador', 13690, 'left', 21.5, rot=180, clearM=9, roadYM=.05), put('pa_mirador', 13640, 'left', 21.5, rot=180, clearM=9, roadYM=.05), put('pa_fonda', 13640, 'right', 14.5, clearM=9), put('pa_fondab', 13606, 'right', 14.5, clearM=9), put('co_fonda', 13572, 'right', 18, clearM=11), put('co_fruta', 13620, 'left', 8.8, clearM=3), put('as_toldo', 13604, 'left', 9.4, clearM=4), put('as_kiosko', 13588, 'left', 8.6, clearM=3), put('pa_kiosco', 13566, 'left', 12, clearM=4), put('pa_cometas', 13676, 'left', 8, clearM=2), put('pa_olla', 13654, 'right', 9.4, clearM=3), put('co_chiva', 13700, 'right', 21, facing='along', rot=8, clearM=5),
          put('pa_bicis', 13684, 'right', 8.4, clearM=2), put('pa_bicis', 13692, 'right', 8.4, clearM=2), put('as_mesas', 13676, 'right', 13.5, clearM=4)]
    P += [put('pa_banderines', m, 'right', 0, facing='along', overRoad=True, roadYM=0) for m in (13580, 13608, 13636)] + [put('co_bandera', m, sd, 8.2) for m, sd in ((13712, 'left'), (13670, 'left'), (13735, 'right'))] + [put('as_moto', m, 'left', 6.6, facing='along', rot=66 + (m * 7) % 12, roadYM=-.28) for m in (13552, 13554, 13556, 13558, 13560)] + [put('as_banca', m, 'left', 14, rot=180, clearM=1) for m in (13658, 13672)]
    # the meadow below: two farms, plantain and shade trees thinning out towards the drop
    P += [put('co_finca', 13600, 'left', 122, clearM=15), put('co_fincac', 13500, 'left', 74, clearM=15)]
    S['treeRows'].append({'fromM': 13430, 'toM': 13718, 'lateralM': 58, 'latToM': 300, 'everyM': 7, 'sides': ['left'], 'species': ['platano0', 'guamo0', 'platano1', 'cafeto0'], 'scale': .8, 'gap': .15})
    # where the road ends: a farm's gate
    import math; a, b = W0(13740), W0(13718); h = api['Way'].head(13740); k = 111320 * math.cos(math.radians(a[0])); d = 100; P.append({'asset': 'co_portadafinca', 'lat': round(a[0] + math.cos(math.radians(h)) * d / 111320, 6), 'lon': round(a[1] + math.sin(math.radians(h)) * d / k, 6), 'rot': round(180 - h, 1), 'pinned': True, 'overRoad': True, 'scale': 1.25})
    # who is there: at the tables, at the rail with their backs to the road, both sides of the last hundred metres clapping the ride in
    N(13640, 'right', [12, 15.4], 14, 'sit', 4.6, face='around'); N(13606, 'right', [12, 15.4], 12, 'sit', 4.6, face='around'); N(13676, 'right', [12.2, 15], 8, 'sit', 2.6, face='around'); N(13690, 'left', [18.6, 22], 9, 'mixed', 5, face='away'); N(13640, 'left', [18.6, 22], 7, 'mixed', 5, face='away'); N(13604, 'left', [6.4, 7.8], 6, 'mixed', 6); N(13654, 'right', [7.4, 11], 6, 'talk', 3, face='around'); N(13676, 'left', [6, 7.2], 4, 'mixed', 3, kids=.6)
    for a, b, sd, n in ((13608, 13650, 'left', 16), (13594, 13660, 'right', 20), (13668, 13698, 'left', 15), (13707, 13717, 'left', 6), (13668, 13712, 'right', 16)): N((a + b) / 2, sd, [4.9, 6.3], n, 'cheer', (b - a) / 2, kids=.2)
    # the sky: kites over the meadow, paragliders over the drop
    W = api['W']; kite = lambda m, l, al, s, d: {'kind': 'gliders', 'kit': 'mv_kite', 'label': 'kites over the meadow', 'center': list(W(m, l)), 'count': 2, 'alt': al, 'r': [3, 6], 'spread': 14, 'speed': 1.6, 'bank': .12, 'bob': 4, 'scale': s, 'dir': d, 'when': 'day'}
    S['life']['movers'] = [kite(1510, 30, [20, 28], 2.8, 1), kite(13690, -52, [26, 36], 3.2, 1), kite(13735, -40, [24, 33], 3.0, -1), kite(13640, -60, [30, 40], 3.4, 1), {'kind': 'gliders', 'kit': 'mv_paraglider', 'label': 'paragliders over the valley', 'center': list(W(13700, -330)), 'count': 3, 'alt': [90, 140], 'r': [70, 130], 'spread': 120, 'speed': 9, 'bank': .28, 'when': 'day'}]
