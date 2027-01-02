"""What lives and stands along the ride: cattle, the barge on the Scheldt, the draught horse, the giant bicycle, bales."""


import json, os


def apply(S, api):
    W, END, put, pinned = (api[k] for k in ('way', 'END', 'put', 'pinned')); P = S['place']
    S['life']['cows'] = [{'atM': m, 'radiusM': r, 'count': n, 'lateralM': l} for m, r, n, l in ((4260, 80, 9, 40), (6750, 90, 9, 44), (9900, 100, 10, -48), (14900, 110, 10, 50), (17200, 90, 9, -44), (21450, 90, 8, 40), (26300, 90, 8, -44), (29150, 100, 10, 46))]
    S['bridges'] = [{'fromM': 1345, 'toM': 1442, 'name': 'Scheldt'}, {'fromM': 31564, 'toM': 31692, 'name': 'Scheldt'}]
    # the Scheldt, from the map (OpenStreetMap): 45 m wide, ridden beside at km 3.2–4.3 and over at km 1.4; barges on it
    S['streams'] = [{'name': 'Schelde', 'path': json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schelde.json'))), 'widthM': 44, 'minRoadM': 12, 'belowRoadM': 1.9, 'bedM': 2.2, 'color': '#5d7468', 'bank': '#5a7236'}]      # ([second round] bank: its strip of gravel in the turf's green: it lay brown and faceted on the slope below the bridge)
    import math; path = S['streams'][0]['path']; k = W.kx; M = 111319.49
    def afloat(m, r, turn=0, off=0):      # a barge on the river's middle where it passes nearest to that spot, lying along it
        la, lo = W.at(m, r); i, t, q = min(((i, t, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) for i, (a, b) in enumerate(zip(path, path[1:])) for t in [j / 20 for j in range(20)]), key=lambda v: math.hypot((v[2][0] - la) * M, (v[2][1] - lo) * k)); a, b = path[i], path[i + 1]; h = math.degrees(math.atan2((b[1] - a[1]) * k, (b[0] - a[0]) * M)); n = math.radians(h + 90)
        return pinned('vl_aakboat', round(q[0] + math.cos(n) * off / M, 6), round(q[1] + math.sin(n) * off / k, 6), round((h + turn) % 360, 1), y=2.15, clearM=0)
    P += [afloat(3790, 125, 0, 5), afloat(4120, 118, 180, -8), afloat(1392, 150, 180, 6), afloat(1392, -170, 0, -5)]
    # [second round, 2 Jan 2027] the Oude Schelde: a cut-off arm of the river that comes up to the road at km 3.4–3.8, still water under pollard willows, a barge laid up in it, rowing boats, a landing stage, herons
    ARM = [(3300, 226), (3335, 150), (3372, 84), (3408, 46), (3450, 33), (3550, 31), (3650, 33), (3735, 33), (3785, 52), (3835, 86), (3880, 120)]
    S['streams'].append({'name': 'Oude Schelde', 'path': [list(W.at(m, r)) for m, r in ARM], 'widthM': 27, 'minRoadM': 12, 'belowRoadM': .9, 'bedM': 2.2, 'color': '#55705f'})
    still = lambda a, m, r, rot, **o: pinned(a, *W.at(m, r), round((W.head(m) + rot) % 360, 1), **{'y': 2.15, 'clearM': 0, **o})
    P += [still('vl_aakboat', 3700, 36, 0), still('vl_roeiboot', 3512, 27, 20, scale=1.25), still('vl_roeiboot', 3604, 26.5, 172, scale=1.25), still('vl_roeiboot', 3470, 38, 80, scale=1.25)]
    P += [put('vl_steiger', 3598, 'right', 14.6, clearM=0, scale=1.1), put('vl_reiger', 3476, 'right', 13.4, clearM=0, scale=1.8, rot=60), put('vl_reiger', 3652, 'right', 13.2, clearM=0, scale=1.8, rot=-50), put('vl_reiger', 3556, 'right', 13.8, clearM=0, scale=1.8, rot=200)]
    P += [pinned('vl_botenhuis', *W.at(1360, -27.5), round((W.head(31649) + 180) % 360, 1), yAbs=7.2, clearM=0)]      # ([second round] a boathouse on the Scheldt's bank below the bridge, where bare earth showed in facets)
    # the brick works on the long straight, its chimney over the poplars
    P += [put('vl_steenbakkerij', 2700, 'left', 24, clearM=40)]
    # the vicinal tram that serves it: its track beside the road from the bridge's side, the steam tram at its halt
    rail = lambda a, m, y: pinned(a, *W.at(m, -6.6), round((W.head(m) + 90) % 360, 1), y=y, clearM=0); P += [rail('vl_spoor', m, .4) for m in range(1966, 2640, 12)] + [rail('vl_stoomtram', 2306, .3)]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [dict(atM=2304, side='left', lat=[8.2, 9.2], alongM=2.4, count=5, pose='mixed', face='road')]
    # [second round] an inn at the foot of the Koppenberg where a bare box stood in the verge, and the inn on its top given a terrace, a sign and a trodden forecourt
    P += [put('vl_terras', 19330, 'right', 12.4, clearM=1), put('vl_herbergbord', 19316, 'right', 7.6, clearM=0), put('vl_herbergbord', 18566, 'left', 7.4, clearM=0), put('vl_terras', 18579, 'left', 10.4, clearM=1)]
    S['roadsidePeople'] += [dict(atM=19330, side='right', lat=[10.6, 14], alongM=6, count=8, pose='mixed', face='road'), dict(atM=18579, side='left', lat=[8.8, 11.6], alongM=6, count=8, pose='cheer', face='road')]
    S['paving'] = S['paving'] + [{'fromM': 19318, 'toM': 19344, 'reachM': 10.5, 'color': '#8f8678', 'pattern': 'sett', 'town': False}]
    P += [put('vl_trekpaard', 16120, 'left', 13, facing='along', rot=0, clearM=4), put('vl_reuzenfiets', 28150, 'right', 14, rot=28, clearM=9, scale=1.25), put('vl_trekpaard', 9020, 'left', 14, facing='along', clearM=4)]
    # [second round] the way home: a bulb field in flower with the town's tower beyond it, the pigeon fanciers' lorry, the fans' big screen at the edge of Oudenaarde
    P += [put('vl_tulpen', m, sd, 18.6, facing='along', clearM=0) for sd, z in (('right', 29060), ('left', 28930)) for m in range(28718, z, 12)]
    P += [put('vl_duivenwagen', 29706, 'right', 12.6, facing='along', clearM=2, scale=1.15)]; S['groundFlocks'] = S.get('groundFlocks', []) + [dict(atM=29712, side='right', lat=14, count=48, spreadM=6, riseM=75, span=.62, body='#8f98a6', back='#b9c0cb', wing='#d5dae2')]
    P += [put('vl_scherm', 30772, 'left', 20, clearM=14, scale=1.35), put('vl_terras', 30738, 'left', 12.5, clearM=2), put('vl_vaten', 30795, 'left', 10.5, clearM=1, rot=30), put('vl_vaten', 30752, 'left', 17, clearM=1, rot=80)] + [put('vl_vlaggenlijn', m, 'right', 0, facing='along', overRoad=True, pinned=True, clearM=0) for m in (30735, 30810)]
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [dict(atM=30772, side='left', lat=[6.2, 8.4], alongM=16, count=16, pose='cheer', face='road'), dict(atM=30772, side='left', lat=[10, 15.5], alongM=9, count=22, pose='mixed', face='away'), dict(atM=29708, side='right', lat=[9.6, 11.4], alongM=5, count=6, pose='mixed', face='around')]
    # what the camera turns to (tools/finish.py glances)
    import finish
    G = lambda n, a, z, m, r, t, d, **o: dict(name=n, fromM=a, toM=z, lat=W.at(m, r)[0], lon=W.at(m, r)[1], topM=t, maxDeg=d, **{'backM': 3, 'wideDeg': 4, 'easeM': 70, **o})
    T = api['toren']; finish.glances()['flanders'] = [G('The old Scheldt', 3400, 3700, 3660, 31, 2, 32, liftM=1.6, downDeg=3), G('Kwaremont’s church', 11300, 11400, 11470, -24, 30, 30), G('The mill on the Paterberg', 13190, 13420, 13775, 36, 70, 30, backM=16, foot=.8, wideDeg=-20), G('The water mill', 22370, 22450, 22470, 24, 10, 26), dict(name='St Walburga’s tower', fromM=28740, toM=29050, lat=T[0], lon=T[1], topM=560, maxDeg=30, backM=12, foot=.8, wideDeg=-12, easeM=70), dict(name='St Walburga’s tower', fromM=30090, toM=30580, lat=T[0], lon=T[1], topM=520, maxDeg=20, backM=22, liftM=-1.0, foot=.82, wideDeg=-24, easeM=80)]
    S['kits'] = ['models/flanders/kit.json']
