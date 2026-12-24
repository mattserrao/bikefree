"""The northern half: ball fields on the meadows, the North Woods' schist and the Blockhouse above it, the little fall at the Pool."""
from polish.banks import Banks


def apply(S, api):
    W, at, pad, pinned, bearing, R, lanes = (api[k] for k in ('W', 'at', 'pad', 'pinned', 'bearing', 'R', 'lanes')); P = S['place']; B = Banks('centralpark')
    put = lambda a, m, lat, turn=0, **o: P.append(pinned(a, *W.at(m, lat), W.head(m) + (90 if lat < 0 else -90) + turn, **{'clearM': 8, **o}))      # (its front to the drive)
    # ball fields: home plate far out, the clay fan opening to the road
    for m, lat, turn in ((4345, -47, 74), (4540, -46, 70), (6905, -50, 76)):      # (the field opens up the road: one rides past the wire, the plate and the players one after the other)
        la, lo = W.at(m + 15, lat - 3); h = W.ele(m + 15) + min(B.off(m + 15, lat), -1.2); S['sites'].append(pad('view', la, lo, 74, 58, angle=round((W.head(m) + 90) % 180, 1), levelM=round(h, 2))); P.append(pinned('cq_ballfield', *W.at(m, lat), W.head(m) + 90 - turn, clearM=30, yAbs=round(h + .04, 2), boxM=[60, 60])); S['viewLanes'] += lanes(*W.at(m, lat), (m - 60, m - 30, m), 15) + lanes(*W.at(m + 28, lat), (m - 20, m, m + 25), 15); S['_h'] = {**S.get('_h', {}), m: round(h, 2)}
    # schist breaking out of the wood's banks, larger on the uphill side
    for m, lat, a, k in ((5585, -17, 'cq_wornrocka', 1), (5668, 17, 'cq_wornrockc', .9), (5735, -18, 'cq_wornrockb', .9), (5822, -17, 'cq_wornrocka', .85), (5868, 18, 'cq_wornrockc', 1), (5935, -20, 'cq_wornrockb', .9), (6018, 17, 'cq_wornrocka', .8), (6062, -17, 'cq_wornrockc', 1.1), (6150, 19, 'cq_wornrockb', .85), (6212, -17, 'cq_wornrocka', .9), (6285, 17, 'cq_wornrockc', 1)): put(a, m, lat, R.uniform(-14, 14), y=-.7, scale=k, clearM=9)
    # the same stone in the south and on the hills: real outcrops where the map has bare rock beside the drive
    for m, lat, a, k, turn in ((897, -24, 'cq_wornrockb', .95, 20), (941, -20, 'cq_wornrocka', .9, -10), (1006, -35, 'cq_wornrockc', 1.2, 12), (1483, -23, 'cq_wornrocka', .85, 6), (1538, 23, 'cq_wornrockc', 1.05, -8), (4906, -20, 'cq_wornrockb', .8, 5), (4964, 33, 'cq_wornrocka', 1, 10), (5088, 31, 'cq_wornrockb', .9, -12), (7332, 23, 'cq_wornrocka', .85, 0), (7350, -18, 'cq_wornrockc', .8, 15)): put(a, m, lat, turn, y=-.7, scale=k, clearM=8)
    # the Blockhouse, on the brow over the drive, its knoll cleared: seen all the way up the hill
    P[:] = [q for q in P if q['asset'] != 'pk_blockhouse']; m, lat = 5692, -37; la, lo = W.at(m, lat); b = bearing(la, lo, 5630); S['sites'].append(pad('view', la, lo, 26, 24, angle=round(b - 90, 1), levelM=20.6)); P.append(pinned('cq_blockhouse', la, lo, b, clearM=16, yAbs=20.5, scale=1.45))
    S['viewLanes'] += lanes(la, lo, (5570, 5590, 5610, 5630, 5650, 5670, 5690), 8.5)
    # the Pool: the stream comes in over boulders on the far shore
    m, lat = 6682, 103; P += [pinned(a, *W.at(m, lat), W.head(m) - 90, clearM=12, yAbs=15.6, scale=1.5) for a in ('cq_poolfall', 'cq_wornrockp')]; S['viewLanes'] += lanes(*W.at(m, lat), (6590, 6620, 6650), 12)
    # Fort Clinton's two guns on the slope before the Meer
    P += [pinned('cq_cannon', *W.at(m, lat), W.head(m) + turn, clearM=7, y=.1, scale=1.35) for m, lat, turn in ((4902, 17, -128), (4917, 18.5, -112))]
    # football goals on the meadow's nearer fields, end on to the drive
    P += [pinned('cq_goal', *W.at(m, lat), W.head(m) + turn, clearM=5, scale=1.25) for m, lat, turn in ((4215, -26, 0), (4300, -30, 180), (4655, -27, 0), (4735, -31, 180), (4090, 30, 180), (6985, -30, 0), (7062, -33, 180))]
    # the race's tents stand on the slope: their legs reach it
    for q in P:
        if q['asset'] == 'cp_tent': q['y'] = -.55
        if q['asset'] == 'cp_stand': q['y'] = -.3
