"""The Passu Cones, the cloud on them, the rope bridge: where they stand and where the ride looks at them."""
import math
from hunza import cones

BRIDGE = ((30, -622), (303, -562), 2434.5)      # its two ends, metres east and north of the true one's middle, and their height


def apply(S, api):
    W, pinned, P = api['W'], api['pinned'], S['place']; P[:] = [p for p in P if not (p['asset'] == 'kk_pul' and p['lat'] < 36.43)]
    P += [pinned('hz_cones', *cones.HERE, 0, yAbs=0, scale=20, clearM=0)]
    bx, by = W.xy(36.42382, 74.88254); (x0, y0), (x1, y1), top = BRIDGE; la, lo = W.ll(bx + (x0 + x1) / 2, by + (y0 + y1) / 2); P += [pinned('hz_jhula', round(float(la), 7), round(float(lo), 7), -math.degrees(math.atan2(y1 - y0, x1 - x0)), yAbs=top, scale=1, clearM=0)]
    for q in S['sights']:
        if q['name'] == 'The Passu Cones': q.update(lat=36.5385, lon=74.8705, topM=3700, wideM=3200)
        if q['name'].startswith('Hussaini'): q.update(lat=round(float(la), 6), lon=round(float(lo), 6), topM=2437, wideM=300)
    S['finishView'].update(bearingDeg=343, liftM=5, pitchDeg=15, pushM=4, side='right')
    # ---- the cloud that hangs on them after the pass and tears open on the way into Passu
    S['cloudVeil'] = {'lat': 36.5375, 'lon': 74.8790, 'reachM': [300, 3300], 'highM': [2950, 3750], 'sizeM': [260, 640], 'count': 74, 'windDeg': 70, 'mps': 14, 'acrossM': 2600, 'keys': [[0, .12], [16500, .18], [19200, .75], [22200, .95], [24500, .92], [25300, .45], [25900, .14], [29470, .10]]}
    S['glances'] = [{'name': 'Hussaini’s bridge', 'fromM': 12190, 'toM': 12430, 'lat': round(float(la), 6), 'lon': round(float(lo), 6), 'maxDeg': 30, 'topM': 6, 'backM': 3, 'clearM': 60, 'wideDeg': 4, 'easeM': 70, 'liftM': 5, 'downDeg': 3},
                    {'name': 'The Passu Cones', 'fromM': 26420, 'toM': 26900, 'lat': 36.5385, 'lon': 74.8900, 'topM': 1150, 'maxDeg': 20, 'backM': 4, 'clearM': 110, 'wideDeg': 6, 'easeM': 90}]
    S['viewLanes'] += [{'fromM': 12000, 'toM': 12560, 'widthM': 70}]
