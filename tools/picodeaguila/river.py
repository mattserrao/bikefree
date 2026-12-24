"""The Río Pance beside the road from km 5 to La Vorágine's bridge, where Cali spends its Sundays: boulders, bathers, shelters, a hanging bridge, a pot on the fire."""
from . import rio


def apply(S, api):
    put, P = api['put'], S['place']; Q = S['roadsidePeople']; N = lambda m, l, n, pose, along=5, side='left', **o: Q.append({'atM': m, 'side': side, 'lat': [round(l[0], 1), round(l[1], 1)], 'alongM': along, 'count': n, 'pose': pose, **o}); c = rio.off
    S['streams'] = [{'name': 'Río Pance', 'widthM': rio.WIDE, 'minRoadM': 15, 'belowRoadM': 4.5, 'bedM': 1.3, 'color': '#3f7468', 'riffle': .5, 'path': rio.path(api['Way'])}]
    S['bridges'] = [*[b for b in S['bridges'] if b['fromM'] > 7000], {'fromM': 7236, 'toM': 7262, 'name': 'Puente Río Pance'}]
    for m, n in ((5090, 7), (5200, 6), (5480, 8), (5850, 7), (5985, 8), (6300, 8), (6420, 10), (6500, 7), (6720, 9), (6820, 6)):      # in the water, and on the stones at its edge
        N(m, (c(m) - 5, c(m) + 3), n, 'swim', 10, kids=.35, face='around', deepM=.75); N(m + 6, (c(m) - 10.5, c(m) - 8), 4, 'mixed', 8, face='away')
    for m in rio.PICNIC:      # a shelter, a fire with its pot, a family round each
        P.extend([put('pa_kiosco', m, 'left', 10.6, clearM=4, roadYM=-.9), put('pa_olla', m + 9, 'left', 10.4, clearM=3, roadYM=-.9)]); N(m + 9, (8, 12.8), 7, 'talk', 2.3, face='around', roadYM=-.88); N(m, (9.3, 11.9), 5, 'sit', 1.3, seatM=.52, face='around', roadYM=-.8)
    P += [put('pa_neumaticos', 6424, 'left', 7.8, clearM=2.5), put('pa_hamaca', 6768, 'left', 11.5, clearM=2.5, rot=20), put('pa_hamaca', 5975, 'left', 11.5, clearM=2.5, rot=-15), put('co_chiva', 6506, 'left', 7.6, facing='along', clearM=4), put('co_chiva', 5110, 'left', 7.4, facing='along', clearM=4), put('co_fruta', 6412, 'right', 7.8, clearM=3), put('pa_cometas', 5946, 'left', 7.6, clearM=2)]
    P += [put('as_moto', m, 'left', 6.4, facing='along', rot=66 + (m * 7) % 13) for m in (5118, 5120, 5122, 5938, 5940, 5942, 6432, 6434, 6436, 6438, 6736, 6738)] + [put(a, m, 'left', 7, facing='along', clearM=2.5) for a, m in (('as_auto', 5140), ('co_camioneta', 5930), ('as_carro', 6446), ('as_auto', 6728))]
    for i, m in enumerate(range(5020, 6890, 24)): P.append(put('pa_piedras', m, 'left', round(c(m) + (-6.6, 6.6, -5.9, 6.0, 1.8, -7.0, 7.0)[i % 7], 1), rot=(i * 67) % 360, scale=(.9, 1.15, 1, .75)[i % 4], roadYM=-4.7, clearM=9))
    m = max(range(5300, 6800, 5), key=c); P.append(put('pa_puente', m, 'left', round(c(m), 1), rot=90, roadYM=-2.2, clearM=16))
