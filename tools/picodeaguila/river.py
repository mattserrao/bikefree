"""The Río Pance beside the road from km 5 to La Vorágine's bridge, where Cali spends its Sundays: boulders, bathers, shelters, a hanging bridge, a pot on the fire."""
from . import rio


def apply(S, api):
    put, P = api['put'], S['place']; Q = S['roadsidePeople']; N = lambda m, l, n, pose, along=5, side='left', **o: Q.append({'atM': m, 'side': side, 'lat': [round(l[0], 1), round(l[1], 1)], 'alongM': along, 'count': n, 'pose': pose, **o}); c = rio.off
    S['streams'] = [{'name': 'Río Pance', 'widthM': rio.WIDE, 'minRoadM': 12, 'belowRoadM': 3.4, 'bedM': 1.3, 'color': '#1f4a44', 'riffle': .35, 'path': rio.path(api['Way'])}]
    S['bridges'] = [*[b for b in S['bridges'] if b['fromM'] > 7000], {'fromM': 7236, 'toM': 7262, 'name': 'Puente Río Pance'}]
    for m, n in ((5100, 12), (5190, 8), (5480, 9), (5850, 8), (5985, 13), (6300, 9), (6350, 12), (6425, 16), (6500, 12), (6720, 14), (6790, 14)):      # in the water, and on the stones at its edge
        N(m, (c(m) - 5.2, c(m) + 2), n, 'swim', 13, kids=.35, face='around', deepM=.5); N(m + 6, (c(m) - 10.5, c(m) - 8), 4, 'mixed', 8, face='away')
    # trodden banks where they bathe: no tall grass between the rider and the water
    S['paving'] += [{'fromM': a, 'toM': b, 'reachM': 17, 'color': '#a08c6c', 'pattern': 'plain', 'mesh': False, 'town': False} for a, b in ((5070, 5230), (5450, 5620), (5920, 6040), (6270, 6550), (6680, 6880))]; S['paving'].sort(key=lambda q: q['fromM'])
    for m in rio.PICNIC:      # a shelter, a fire with its pot, a family round each
        P.extend([put('pa_kiosco', m, 'left', 10.6, clearM=4, roadYM=-.9), put('pa_olla', m + 9, 'left', 10.4, clearM=3, roadYM=-.9)]); N(m + 9, (8, 12.8), 7, 'talk', 2.3, face='around', roadYM=-.88); N(m, (9.3, 11.9), 5, 'sit', 1.3, seatM=.52, face='around', roadYM=-.8)
    P += [put('pa_neumaticos', 6424, 'left', 7.8, clearM=2.5), put('pa_hamaca', 6768, 'left', 11.5, clearM=2.5, rot=20), put('pa_hamaca', 5975, 'left', 11.5, clearM=2.5, rot=-15), put('co_chiva', 6506, 'left', 7.6, facing='along', clearM=4), put('co_chiva', 5110, 'left', 7.4, facing='along', clearM=4), put('co_fruta', 6412, 'right', 7.8, clearM=3), put('pa_cometas', 5946, 'left', 7.6, clearM=2)]
    P += [put('as_moto', m, 'left', 6.4, facing='along', rot=66 + (m * 7) % 13) for m in (5118, 5120, 5122, 5938, 5940, 5942, 6432, 6434, 6436, 6438, 6736, 6738)] + [put(a, m, 'left', 7, facing='along', clearM=2.5) for a, m in (('as_auto', 5140), ('co_camioneta', 5930), ('as_carro', 6446), ('as_auto', 6728))]
    for i, m in enumerate(range(5020, 6890, 17)): P.append(put('pa_piedras', m, 'left', round(c(m) + (-6.6, 6.6, -5.9, 6.0, 1.8, -7.0, 7.0)[i % 7], 1), rot=(i * 67) % 360, scale=(.9, 1.15, 1, .75)[i % 4], roadYM=-3.7, clearM=9))
    P += [put('pa_hamaca', 6136, 'left', 13, clearM=20), put('pa_piedras', 6118, 'left', 11, clearM=14, scale=.7)]      # (a house stood here between the road and the water)
    # the bridge at La Vorágine: stones and leaves along both banks, where it is looked down on
    G = rio.path(api['Way']); import math; near = [q for q in G if abs(api['Way'].near([q[0]], [q[1]])[1][0] - 7225) < 62][:9]; k = 111320 * math.cos(math.radians(3.33))
    for i, (a, b) in enumerate(zip(near, near[1:])):
        dx, dy = (b[1] - a[1]) * k, (b[0] - a[0]) * 111320; n = math.hypot(dx, dy) or 1
        for j in range(max(1, int(n / 9))):
            f = (j + .5) / max(1, int(n / 9))
            for sd in (-1, 1):
                o = sd * (8.2 + (i + j) % 2); la, lo = a[0] + (dy * f - dx / n * o) / 111320, a[1] + (dx * f + dy / n * o) / k
                if api['Way'].near([la], [lo])[0][0] > 7: P.append({'asset': ('pa_piedras', 'pa_heliconia')[(i + j + (sd > 0)) % 2], 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'rot': (i * 71 + j * 40) % 360, 'pinned': True, 'scale': 1.2})
    m = max(range(5450, 5620, 5), key=c); P.append(put('pa_puente', m, 'left', round(c(m), 1), rot=90, roadYM=-1.6, clearM=16, overRoad=True, scale=.85))
