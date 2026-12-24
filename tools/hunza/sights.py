"""The Passu Cones, the cloud on them, the rope bridge: where they stand and where the ride looks at them."""
import math
from hunza import cones, rivers

BRIDGE = (12452, 17., 66., 300., -.55)      # its near end beside the road: metres along, metres right; which way it goes (degrees off the road's own way), how long, its height over the road


def bridge_ends(W):
    """((east, north) of its near end, of its far end, their height)"""
    m, r, turn, L, up = BRIDGE; x, y = W.pos(m, r); a = math.radians(W.head(12330) + turn); return (x, y), (x + math.sin(a) * L, y + math.cos(a) * L), W.ele(m) + up


def apply(S, api):
    W, pinned, P = api['W'], api['pinned'], S['place']; P[:] = [p for p in P if not (p['asset'] == 'kk_pul' and p['lat'] < 36.43)]
    P += [pinned('hz_cones', *cones.HERE, 0, yAbs=0, scale=20, clearM=0)]
    (x0, y0), (x1, y1), top = bridge_ends(W); la, lo = W.ll((x0 + x1) / 2, (y0 + y1) / 2); P += [pinned('hz_jhula', round(float(la), 7), round(float(lo), 7), -math.degrees(math.atan2(y1 - y0, x1 - x0)), yAbs=round(top, 2), scale=1, clearM=0)]
    for q in S['sights']:
        if q['name'] == 'The Passu Cones': q.update(lat=36.5385, lon=74.8705, topM=3700, wideM=3200)
        if q['name'] == 'Attabad Lake': q.update(wideM=2400)      # (it is some twelve kilometres long)
        if q['name'] == 'The Passu Glacier': q.update(topM=3050, wideM=820)
        if q['name'].startswith('Hussaini'): q.update(lat=round(float(la), 6), lon=round(float(lo), 6), topM=2437, wideM=300)
    S['finishView'].update(bearingDeg=349, liftM=5, pitchDeg=7, pushM=4, side='right')
    # ---- the cloud that hangs on them after the pass and tears open on the way into Passu
    S['cloudVeil'] = {'lat': 36.5375, 'lon': 74.8790, 'reachM': [300, 3700], 'highM': [3260, 3640], 'sizeM': [300, 580], 'count': 260, 'windDeg': 70, 'mps': 14, 'acrossM': 2600, 'keys': [[0, .12], [16500, .18], [18600, .25], [20500, .90], [24500, 1], [25050, .80], [25900, .12], [29470, .10]]}
    S['viewLanes'] += [{'fromM': 12000, 'toM': 12560, 'widthM': 70}]
    # ---- the water: the lake's upper arm under the bridge; braids on the gravel before the finish (the thin stream of the map goes where they run)
    S['streams'] = []
    S['gorgeRiver'] = [{'path': rivers.path(rivers.ARM), 'widthM': 118, 'color': '#2f9aa0', 'shallow': '#6cb8b2', 'bar': '#b9ad9a', 'foam': .12, 'depthM': 2.6}] + [{'path': rivers.path(rivers.BRAID, (lambda s, k=k: rivers.braids(s)[k][0])), 'widthM': round(w * 1.9), 'color': '#4f8d92', 'shallow': '#8db0a8', 'bar': '#b9ad9a', 'foam': .5, 'depthM': 2.1, 'stepM': 14} for k, w in enumerate((20., 13., 9.))]
