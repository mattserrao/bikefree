"""What lives and stands along the ride: cattle, the barge on the Scheldt, the draught horse, the giant bicycle, bales."""


import json, os


def apply(S, api):
    W, END, put, pinned = (api[k] for k in ('way', 'END', 'put', 'pinned')); P = S['place']
    S['life']['cows'] = [{'atM': m, 'radiusM': r, 'count': n, 'lateralM': l} for m, r, n, l in ((3700, 90, 9, 46), (6750, 90, 9, 44), (9900, 100, 10, -48), (14900, 110, 10, 50), (17200, 90, 9, -44), (21450, 90, 8, 40), (26300, 90, 8, -44), (29150, 100, 10, 46))]
    S['bridges'] = [{'fromM': 1345, 'toM': 1442, 'name': 'Scheldt'}, {'fromM': 31564, 'toM': 31692, 'name': 'Scheldt'}]
    # the Scheldt, from the map (OpenStreetMap): 45 m wide, ridden beside at km 3.2–4.3 and over at km 1.4; barges on it
    S['streams'] = [{'name': 'Schelde', 'path': json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schelde.json'))), 'widthM': 44, 'minRoadM': 12, 'belowRoadM': 1.9, 'bedM': 2.2, 'color': '#5d7468'}]
    import math; path = S['streams'][0]['path']; k = W.kx; M = 111319.49
    def afloat(m, r, turn=0, off=0):      # a barge on the river's middle where it passes nearest to that spot, lying along it
        la, lo = W.at(m, r); i, t, q = min(((i, t, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) for i, (a, b) in enumerate(zip(path, path[1:])) for t in [j / 20 for j in range(20)]), key=lambda v: math.hypot((v[2][0] - la) * M, (v[2][1] - lo) * k)); a, b = path[i], path[i + 1]; h = math.degrees(math.atan2((b[1] - a[1]) * k, (b[0] - a[0]) * M)); n = math.radians(h + 90)
        return pinned('vl_aakboat', round(q[0] + math.cos(n) * off / M, 6), round(q[1] + math.sin(n) * off / k, 6), round((h + turn) % 360, 1), y=2.15, clearM=0)
    P += [afloat(3790, 125, 0, 5), afloat(4120, 118, 180, -8), afloat(1392, 150, 180, 6), afloat(1392, -170, 0, -5)]
    P += [put('vl_trekpaard', 16120, 'left', 13, facing='along', rot=0, clearM=4), put('vl_reuzenfiets', 28150, 'right', 14, rot=28, clearM=9, scale=1.25), put('vl_trekpaard', 9020, 'left', 14, facing='along', clearM=4)]
    # what the camera turns to (tools/finish.py glances)
    import finish
    G = lambda n, a, z, m, r, t, d, **o: dict(name=n, fromM=a, toM=z, lat=W.at(m, r)[0], lon=W.at(m, r)[1], topM=t, maxDeg=d, backM=3, wideDeg=4, easeM=70, **o)
    finish.glances()['flanders'] = [G('The Scheldt', 3380, 3760, 3820, 122, 4, 34), G('Kwaremont’s church', 11300, 11400, 11470, -24, 30, 30), G('The mill on the Paterberg', 13150, 13420, 13775, 36, 30, 30), G('The Koppenberg', 17960, 18260, 18900, 0, 12, 34), G('The water mill', 22370, 22450, 22470, 24, 10, 26), G('St Walburga’s tower', 30080, 30560, 32900, 0, 60, 60)]
    S['kits'] = ['models/flanders/kit.json']
