"""The three sights the park is known by, larger than life and turned to the drive, and the waters: what stands, the level ground under it, the trees out of the way."""
import math

# where the roadside rows stand back, (side, from, to): the stretches from which the ride looks at something. What a sight line crosses, not the metre it starts from.
OPEN = [('left', 1905, 2150), ('right', 2050, 2215), ('left', 3300, 3900), ('right', 5275, 5535), ('right', 6555, 6765), ('left', 7480, 8095), ('left', 8395, 8645), ('left', 9090, 9395)]
LAKE = 16.3
BARE = [(40.774000, -73.970150, 74)]      # (no path over the ground cut away beside Bethesda: tools/centralpark_park.py)


def apply(S, api):
    W, at, pad, pinned, bearing, shift, lanes = (api[k] for k in ('W', 'at', 'pad', 'pinned', 'bearing', 'shift', 'lanes')); P = S['place']; V = S['viewLanes']
    P[:] = [q for q in P if q['asset'] not in ('pk_bethesda', 'pk_bowbridge', 'nyc_belvedere')]; span = lambda a, b, s: range(a, b + 1, s)
    # Bethesda Terrace: the fountain in its own place, the arcade against the hill behind it, looking at the drive
    la, lo = at['Bethesda Terrace & Fountain']; b = bearing(la, lo, 2002); K = 1.5
    P.append(pinned('cq_bethesda', la, lo, b, clearM=46, yAbs=17.0, scale=K, boxM=[84, 100]))
    S['sites'] = [q for q in S['sites'] if math.hypot((q['lat'] - la) * 111320, (q['lon'] - lo) * 84300) > 112]
    n = math.radians(b)
    for d, l, w, lv in ((-14, 100, 90, 16.75), (58, 50, 104, 16.75), (99, 36, 124, 16.9)): S['sites'].append(pad('view', *shift(la, lo, math.sin(n) * d, math.cos(n) * d), w, l, angle=round(b - 90, 1), levelM=lv))
    V += lanes(la, lo, span(1920, 2060, 20), 17)
    # Bow Bridge: half as long again as life, across the narrows, broadside to the West Drive
    la, lo = shift(*at['Bow Bridge'], -4, -9); P.append(pinned('cq_bow', la, lo, 90, clearM=20, yAbs=LAKE, scale=1.5, boxM=[78, 10])); V += lanes(la, lo, span(9110, 9330, 22), 17)
    # Belvedere: a third larger, on the rock it was built to crown
    la, lo = at['Belvedere Castle']; b = bearing(la, lo, 8470); P += [pinned('cq_wornrockv', la, lo, b + 8, clearM=40, yAbs=32.6, scale=1.25, boxM=[66, 56]), pinned('nyc_belvedere', la, lo, b, clearM=30, yAbs=46.0, scale=1.75)]
    V += lanes(la, lo, span(8380, 8640, 20), 16)
    # the waters: the drive's own trees and those between it and the shore
    for m in [*span(3320, 3880, 28), *span(7500, 8080, 28)]: V += [{'lat': a, 'lon': o, 'widthM': 13} for r in (20, 33, 47) for a, o in [W.at(m, -r)]]
    for m in span(5290, 5520, 23): V += [{'lat': a, 'lon': o, 'widthM': 13} for r in (20, 33, 46) for a, o in [W.at(m, r)]]
    V += lanes(*W.at(5450, 88), span(5280, 5450, 15), 19) + lanes(*W.at(5490, 120), span(5310, 5490, 15), 19)
    for m in span(6565, 6755, 24): V += [{'lat': a, 'lon': o, 'widthM': 12} for r in (20, 32) for a, o in [W.at(m, r)]]
    for m in span(9100, 9390, 26): V += [{'lat': a, 'lon': o, 'widthM': 12} for r in (20, 31) for a, o in [W.at(m, -r)]]
