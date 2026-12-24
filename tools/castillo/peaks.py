"""The mountain, the cloud on it, and where the ride looks at it."""
from castillo import massif


def apply(S, api):
    la, lo = massif.HERE; S['place'] = [p for p in S['place'] if p['asset'] != 'pt_macizocastillo'] + [api['pinned']('cs_corona', la, lo, 0, yAbs=0, scale=20, clearM=0)]
    for q in S['sights']: q.update(lat=la, lon=lo, topM=round(massif.HEAD), wideM=3000, share=.2)
    S['relief'] = {'amount': 1, 'drama': .3, 'sharpen': 1, 'gullyM': 480, 'depth': .22, 'hold': [{'lat': -46.064, 'lon': -72.205, 'radiusM': 5200}]}      # (as the ground was baked)
    S['cloudVeil'] = {'lat': la, 'lon': lo, 'reachM': [500, 1900], 'highM': [1720, 2420], 'sizeM': [180, 430], 'count': 56, 'windDeg': 135, 'mps': 9, 'keys': [[0, .10], [2600, .16], [9000, .22], [12600, .30], [13900, .58], [15150, .62], [15560, .10]]}
    S['cloudShreds'] = {'fromM': 13250, 'toM': 15150, 'windDeg': 135, 'mps': 16, 'count': 70, 'sizeM': [9, 24], 'highM': [1, 26], 'acrossM': 280, 'amount': .26}
    S['finishView'].update(bearingDeg=319, side='left', liftM=9, pushM=6, pitchDeg=4); S['finishView'].pop('viewDeg', None)
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((0, 2750, 44), (2750, 4400, 26), (4400, 5950, 34), (6950, 8400, 34), (8440, 8760, 44), (9120, 9500, 44), (10500, 12300, 34), (12300, api['END'], 40))]
    S['palette'].update(forest='#8a6a3a', canopy='#96703a')      # (the far slopes: the brown gold of a wood seen from afar, not brick)
