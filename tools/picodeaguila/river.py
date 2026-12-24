"""The Río Pance beside the road from km 4.4 to La Vorágine's bridge, where Cali spends its Sundays: the water where the map has it, boulders, bathers, shelters, a hanging bridge, a pot on the fire."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))


def apply(S, api):
    put, P = api['put'], S['place']; N = lambda m, sd, l, n, pose, along=5, **o: {'atM': m, 'side': sd, 'lat': l, 'alongM': along, 'count': n, 'pose': pose, **o}
    S['streams'] = [{'name': 'Río Pance', 'widthM': 11, 'minRoadM': 17, 'belowRoadM': 3.6, 'bedM': 1.4, 'color': '#5f8f86', 'path': json.load(open(os.path.join(HERE, 'rio.json')))['path']}]
    S['bridges'] = [{'fromM': 5612, 'toM': 5680, 'name': 'Puente de la quebrada', 'creek': {'name': 'Quebrada', 'widthM': 4}}, *[b for b in S['bridges'] if b['fromM'] > 7000], {'fromM': 7236, 'toM': 7262, 'name': 'Puente Río Pance'}]
    R = S['roadsidePeople']
    for m, l in ((5010, 34), (5130, 28), (5420, 40), (5990, 36), (6330, 26), (6460, 18), (6640, 17), (6780, 19)): R += [N(m, 'left', [l - 5, l + 5], 7, 'swim', 9, kids=.35, face='around')]
    for m, l, sd in ((5160, 11, 'left'), (5960, 11, 'left'), (6440, 9.5, 'left'), (6760, 9.5, 'left')): P += [put('pa_kiosco', m, sd, l + 1.5, clearM=4), put('pa_olla', m + 8, sd, l, clearM=3)]; R += [N(m + 8, sd, [l - 2.4, l + 2.4], 6, 'talk', 3, face='around'), N(m, sd, [l + .2, l + 2.8], 5, 'sit', 1.4, seatM=.55, face='around')]
    P += [put('pa_neumaticos', 6424, 'left', 7.6, clearM=2.5), put('pa_hamaca', 6771, 'left', 10.5, clearM=2.5, rot=20), put('co_chiva', 6486, 'right', 7.2, facing='along', clearM=4), put('as_frutas', 6412, 'right', 7.4, clearM=3)]
    P += [put('as_moto', m, 'left', 6.3, facing='along', rot=r) for m, r in ((5150, 70), (5152, 74), (5154, 66), (5970, 70), (5972, 76), (6432, 72), (6434, 66), (6436, 74), (6754, 70), (6756, 75))] + [put(a, m, 'left', 6.9, facing='along', clearM=2.5) for a, m in (('as_auto', 5140), ('co_camioneta', 5948), ('as_carro', 6746))]
    P += [put('pa_piedras', m, 'left', l, rot=r, scale=k) for m, l, r, k in ((5030, 30, 20, 1), (5118, 25, 80, 1.2), (5400, 36, 40, 1.1), (5975, 31, 10, 1), (6320, 23, 120, 1.1), (6475, 16, 60, .9), (6650, 22, 200, 1.1), (6790, 15.5, 30, .9), (6860, 20, 90, 1))]
    P += [put('pa_puente', 5290, 'left', 32, rot=90, roadYM=-3.2, clearM=3)]
