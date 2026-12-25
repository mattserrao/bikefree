"""The bay itself: Boat Night burning down at first light, the white ship that is further out at every view, sails that follow it, the church on its island; the town, its walls and its fortress half as large again."""
import json, os
from . import way as W
SHIP = [(0, 42.42770, 18.76640), (1250, 42.42840, 18.76610), (3200, 42.43150, 18.76480), (5400, 42.43640, 18.76230), (10000, 42.44450, 18.75880), (13000, 42.45000, 18.75560), (15000, 42.45480, 18.75080), (17500, 42.46300, 18.74000)]
ISLAND = (42.43980, 18.75640)


def apply(S, api):
    P = S['place']; big = {'kt_cathedral': 1.4, 'kt_clock': 1.5, 'kt_gate': 1.5, 'kt_bastion': 1.45, 'kt_wall': 1.0, 'kt_fort': 1.55, 'kt_zid': 1.0, 'kt_kula': 1.5, 'kt_chapel': 1.4}
    P[:] = [q for q in P if q['asset'] not in ('kt_ship', 'kt_yacht')]
    for q in P:
        if q['asset'] in big and big[q['asset']] != 1: q['scale'] = big[q['asset']]
    P.append({'asset': 'ko_otok', 'lat': ISLAND[0], 'lon': ISLAND[1], 'rot': -110, 'pinned': True, 'overRoad': True, 'clearM': 0, 'yAbs': 0, 'scale': 2.5, 'keep': True})
    sail = lambda k, pts, off=(0, 0), s=3.4: {'asset': 'ko_jedro_boat', 'path': [list(p) for p in pts], 'off': list(off), 'scale': s, 'phase': round(k * .37 % 1, 2), 'wakeM': 70, 'wakeWideM': 16, 'rollDeg': 5}
    lead = [(m, la - .0022, lo - .0012) for m, la, lo in SHIP]; late = [(m + 1500, la, lo) for m, la, lo in lead]
    S['rideBoats'] = {'foam': [[1500, .2], [5400, .5], [9000, .95]], 'lit': [[4000, 1], [6800, 0]], 'lampM': 11, 'list': [{'asset': 'kt_ship', 'path': [list(p) for p in SHIP], 'turnDeg': 90, 'scale': 1.45, 'lamps': [[x, y, z] for x in range(-128, 130, 16) for y, z in ((8, -19.5), (8, 19.5), (20, -17), (20, 17), (33, 0))], 'wakeM': 1300, 'wakeWideM': 210, 'rollDeg': .3}] + [sail(k, lead, off) for k, off in enumerate(((-60, 90), (-170, -120), (-260, 130), (-330, -30), (-420, 170)))] + [sail(k + 5, late, off, 3.1) for k, off in enumerate(((-250, 40), (-420, -140), (-560, 120), (-640, -60)))]}
    A = json.load(open(os.path.join(W.HERE, 'gone.json')))['shore']
    S['boatNight'] = {'asset': 'ko_fenjer_boat', 'rings': [{'lat': 42.4322, 'lon': 18.7602, 'a': 230, 'b': 75, 'headDeg': 335, 'count': 13, 'mps': 1.6, 'scale': 3.2}, {'lat': 42.4285, 'lon': 18.7635, 'a': 130, 'b': 60, 'headDeg': 320, 'count': 8, 'mps': -1.3, 'scale': 3.0}, {'lat': ISLAND[0], 'lon': ISLAND[1], 'a': 190, 'b': 130, 'headDeg': 335, 'count': 14, 'mps': 1.5, 'scale': 3.0}],
                      'shore': A, 'offM': [3400, 6400], 'sizeM': .95, 'k': .42, 'rockets': {'from': [[42.4303, 18.7618, 2], [42.4318, 18.7628, 2], [42.4295, 18.7606, 2]], 'high': [110, 250], 'sizeK': 4.2, 'during': [1190, 1500], 'seconds': 34, 'salvo': 2, 'sparkK': 2.4, 'waterM': 0}}
    S['sights'] = [q for q in S['sights'] if q['name'] != 'Lovćen']; by = {q['name']: q for q in S['sights']}; by['The Bay of Kotor, from the bends'].update(wideM=1500)
    S['sights'].append({'name': 'Lovćen', 'lat': 42.3992, 'lon': 18.8184, 'topM': 2260, 'wideM': 2600})
