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
