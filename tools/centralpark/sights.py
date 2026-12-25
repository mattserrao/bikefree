"""The three sights the park is known by, larger than life and turned to the drive, and the waters: what stands, the level ground under it, the trees out of the way."""
import math

# where the roadside rows stand back, (side, from, to): the stretches from which the ride looks at something. What a sight line crosses, not the metre it starts from.
OPEN = [('left', 5596, 5706), ('right', 575, 830), ('right', 2605, 2740), ('left', 4195, 4390), ('left', 2490, 2590), ('left', 1890, 2150), ('right', 2050, 2215), ('left', 3300, 4110), ('right', 5275, 5535), ('right', 6555, 6765), ('left', 7480, 8095), ('left', 8365, 8645), ('left', 9020, 9395)]
LAKE = 16.3
SIGHT = {'beth': (40.774200, -73.969950), 'bow': (40.776352, -73.973403), 'belv': (40.780355, -73.96913)}      # (where they stand here)
BARE = [(40.774000, -73.970150, 74), (*SIGHT['beth'], 66), (*SIGHT['belv'], 54), (40.790829, -73.957261, 36), (40.792238, -73.955713, 36), (40.792658, -73.961228, 36), (40.788052, -73.957599, 42), (40.772703, -73.968667, 21), (40.774660, -73.968052, 32)]      # (no path over the ground cut away beside Bethesda: tools/centralpark_park.py)


def apply(S, api):
    W, at, pad, pinned, bearing, shift, lanes = (api[k] for k in ('W', 'at', 'pad', 'pinned', 'bearing', 'shift', 'lanes')); P = S['place']; V = S['viewLanes']
    P[:] = [q for q in P if q['asset'] not in ('pk_bethesda', 'pk_bowbridge', 'nyc_belvedere')]; span = lambda a, b, s: range(a, b + 1, s)
    # Bethesda Terrace: ahead of the rider where East Drive swings round it, not 170 m off behind a hill (owner, 24 Dec 2026: nearer than in life); the arcade behind, the lake at its side
    la, lo = SIGHT['beth']; b = bearing(la, lo, 1985); K = 1.5
    P.append(pinned('cq_bethesda', la, lo, b, clearM=48, yAbs=16.9, scale=K, boxM=[84, 100])); far = at['Bethesda Terrace & Fountain']
    S['sites'] = [q for q in S['sites'] if min(math.hypot((q['lat'] - u) * 111320, (q['lon'] - v) * 84300) for u, v in (far, (la, lo))) > 104]
    n = math.radians(b)
    for d, l, w, lv in ((-14, 100, 90, 16.65), (56, 46, 88, 17.0), (92, 34, 74, 18.0)): S['sites'].append(pad('view', *shift(la, lo, math.sin(n) * d, math.cos(n) * d), w, l, angle=round(b - 90, 1), levelM=lv))
    V += lanes(la, lo, span(1900, 2090, 19), 18)
    # Bow Bridge: half as long again as life, from the West Drive's own shore to a wooded point in the lake, broadside to the rider who comes down to it
    la, lo = SIGHT['bow']; ax = 37; r = math.radians(ax); P.append(pinned('cq_bow', la, lo, ax + 90, clearM=16, yAbs=LAKE, scale=1.5, boxM=[78, 10])); V += lanes(la, lo, span(9040, 9300, 20), 15)
    pt = shift(la, lo, math.sin(r) * 68, math.cos(r) * 68); S['sites'] += [pad('view', *shift(*pt, e, n_), w, l, angle=an, levelM=17.2) for e, n_, w, l, an in ((0, 0, 34, 30, 37), (5, 6, 26, 40, 80), (-2, -8, 30, 22, 10), (10, -4, 20, 26, 60))] + [ pad('view', *shift(la, lo, -math.sin(r) * 52, -math.cos(r) * 52), 18, 22, angle=ax - 90, levelM=17.2)]
    S['_isle'] = [list(shift(*pt, e, n_)) for e, n_ in ((-6, -15), (15, -8), (16, 12), (-2, 18), (-9, 4))]
    # Belvedere: twice as large in view, on the rock it was built to crown, at the head of the Great Lawn where the drive looks straight at it (the open-air theater in front of it makes room)
    P[:] = [q for q in P if q['asset'] != 'pk_delacorte']
    la, lo = SIGHT['belv']; b = bearing(la, lo, 8450); P += [pinned('cq_wornrockov', la, lo, b + 8, clearM=50, yAbs=31.0, scale=1.5, boxM=[78, 66]), pinned('nyc_belvedere', la, lo, b, clearM=34, yAbs=47.0, scale=2.15)]
    V += lanes(la, lo, span(8370, 8620, 18), 16)
    # Midtown's towers stand ahead on the right as the drive comes round under them: the crowns between are out of the way
    for q, far in (((40.76497, -73.97745), .62), ((40.76162, -73.97184), .24), ((40.7649, -73.9748), .40)): V += lanes(*q, span(560, 800, 30), 21, upto=far)
    # the waters: the drive's own trees and those between it and the shore
    for m in [*span(3320, 3880, 28), *span(7500, 8080, 28)]: V += [{'lat': a, 'lon': o, 'widthM': 13} for r in (20, 33, 47) for a, o in [W.at(m, -r)]]
    for m in span(5290, 5520, 23): V += [{'lat': a, 'lon': o, 'widthM': 13} for r in (20, 33, 46) for a, o in [W.at(m, r)]]
    V += lanes(*W.at(5450, 88), span(5280, 5450, 15), 19) + lanes(*W.at(5490, 120), span(5310, 5490, 15), 19)
    for m in span(6565, 6755, 24): V += [{'lat': a, 'lon': o, 'widthM': 12} for r in (20, 32) for a, o in [W.at(m, r)]]
    for m in span(9100, 9390, 26): V += [{'lat': a, 'lon': o, 'widthM': 12} for r in (20, 31) for a, o in [W.at(m, -r)]]
