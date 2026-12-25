"""The way home as a ride of its own: where the camera turns out and home, the fog that comes in under Bixby at sunset, the lights of Carmel Highlands, the two finishes. The sky itself: js/engine/routes.js "bigsur" (rideLight, by the ride's own metre)."""
import math


def apply(S, api):
    W, R = api['W'], api['R']; HOME = lambda m: round(W.TOTAL - m); at = lambda m, l: dict(zip(('lat', 'lon'), (round(v, 6) for v in W.at(m, l))))
    BX = at(15700, 0); RC = at(14600, 0); PS = dict(lat=round(api['tower'][0], 6), lon=round(api['tower'][1], 6)); GR = at(7721, 0)
    import finish
    out = [dict(name='Bixby Creek Bridge', fromM=15320, toM=15590, **BX, topM=70, maxDeg=30, backM=3, liftM=2.2, wideDeg=2, easeM=70), *[dict(name=n, fromM=a, toM=b, **at(m, r), topM=0, maxDeg=58 if m == 10545 else 44, backM=2, liftM=3, downDeg=5, wideDeg=4, easeM=50) for n, a, b, m, r in (('The first cove', 3560, 3700, 3720, 70), ('Otters in the kelp', 6690, 6830, 6850, 90), ('The sea lions', 10455, 10590, 10545, 118), ('Dark rock and surf', 12850, 12990, 13010, 80))], dict(name='Rocky Creek', fromM=14290, toM=14500, **RC, topM=60, maxDeg=30, backM=2, liftM=1, wideDeg=2, easeM=60),
           dict(name='Granite Canyon', fromM=7480, toM=7650, **GR, topM=36, maxDeg=34, backM=2, liftM=1.5, wideDeg=0, easeM=55), dict(name='Garrapata Beach', fromM=9560, toM=9740, **at(9700, 190), topM=0, maxDeg=42, backM=2, liftM=2.5, downDeg=4, wideDeg=2, easeM=55), dict(name='Point Sur', fromM=23300, toM=23580, **PS, topM=150, maxDeg=74, backM=2, liftM=1.5, wideDeg=-12, easeM=80),
           dict(name='The chairs in the river', fromM=32700, toM=32800, **at(32812, api['chairs'][1]), topM=2, maxDeg=46, backM=1, liftM=1.2, wideDeg=-10, easeM=34)]
    home = [dict(name='The lighthouse, home', fromM=HOME(24650), toM=HOME(24270), **PS, topM=150, maxDeg=74, backM=2, liftM=2, wideDeg=-12, easeM=90), dict(name='The sun over the sea', fromM=HOME(19300), toM=HOME(19000), **at(18800, 900), topM=20, maxDeg=62, backM=3, wideDeg=4, easeM=80), dict(name='Bixby with the fog in it', fromM=HOME(17600), toM=HOME(17190), **BX, topM=80, maxDeg=76, backM=3, liftM=2, wideDeg=-18, easeM=80),
            dict(name='The arch over the fog', fromM=HOME(15950), toM=HOME(15835), **BX, topM=70, maxDeg=30, backM=2, liftM=2, wideDeg=0, easeM=34), dict(name='The last sun', fromM=HOME(14020), toM=HOME(13760), **at(13500, 700), topM=10, maxDeg=58, backM=3, wideDeg=4, easeM=75), dict(name='The coves at dusk', fromM=HOME(7860), toM=HOME(7790), **at(7700, 120), topM=0, maxDeg=40, backM=2, wideDeg=4, easeM=30), dict(name='Lamps on the bluff', fromM=HOME(4380), toM=HOME(4250), **at(4000, 260), topM=0, maxDeg=44, backM=2, wideDeg=2, easeM=50)]
    finish.glances()['bigsur'] = sorted(out + home, key=lambda q: q['fromM'])
    S['sights'] = [{'name': 'Bixby Creek Bridge', **BX, 'heightM': 85, 'wideM': 200, 'minDeg': 4}, {'name': 'Point Sur', **PS, 'heightM': 118, 'wideM': 300, 'minDeg': 4}, {'name': 'Rocky Creek Bridge', **RC, 'heightM': 46, 'wideM': 130, 'minDeg': 4}, {'name': 'Pico Blanco', 'lat': 36.3186, 'lon': -121.8122, 'heightM': 1130, 'wideM': 900, 'minDeg': 4}]
    # ---- the fog: off the sea, up Bixby Creek, under the arch and into the canyon
    way = [W.at(15700, r) for r in (900, 640, 420, 230, 90, -10, -120, -260, -430, -640)]; keys = [[HOME(19400), 0], [HOME(17700), 1], [HOME(16400), 1], [HOME(16050), .62], [HOME(15300), .62], [HOME(14400), 0]]
    S['cloudFall'] = [{'path': [[round(a, 6), round(b, 6)] for a, b in way], 'widthM': [420, 150], 'count': 520, 'sizeM': [44, 96], 'mps': 5, 'deepM': 14, 'amount': 1, 'keys': keys}]
    # ---- the lamps of Carmel Highlands, home by dusk
    pts = [[*(round(v, 6) for v in W.at(m, l if sd == 'right' else -l)), 1.75] for m, sd, l in api['lamps'] if m < 20000]
    for q in S['homes']['place']:
        if q['atM'] < 13000: pts += [[*(round(v, 6) for v in W.at(q['atM'] + d, (q['offM'] - 5.6) * (1 if q['side'] == 'right' else -1))), 2.1] for d in (-3.4, 3.2)]
    pts += [[*(round(v, 6) for v in W.at(m, r)), 5] for m, r in ((600, 1500), (1900, 2600), (3600, 1800), (4700, 3300), (6400, 2100), (8000, 2900), (9300, 1700), (11400, 2500))]      # (boats out for squid)
    pts += [[*(round(v, 6) for v in W.at(3468, 10.4)), .7], [*(round(v, 6) for v in W.at(3468, 10.3)), .4], [*(round(v, 6) for v in W.at(5022, 17.5)), 3.4]]      # (the fire, the barn's lamp)
    S['coastLights'] = {'fromM': HOME(14600), 'fullM': HOME(12700), 'points': pts, 'sizeM': .8, 'k': 1.9}
    S['afloat'].append({'kind': 'lamp', **PS, 'y': 117, 'everyS': 7, 'sizeM': 15})
    S['viewLanes'] = [{'fromM': a, 'toM': b, 'widthM': w} for a, b, w in ((32925, 32989, 15), (13050, 14500, 60), (15150, 15604, 90), (17150, 17600, 70), (17600, 20400, 30), (2230, 4420, 14), (6120, 7640, 14), (8080, 9120, 14), (10380, 12280, 14), (22200, 23900, 40), (32640, 32925, 24), (12380, 12480, 16))] + [{**at(m, r), 'widthM': 10} for m in (32762, 32780, 32798, 32816) for r in range(9, round(api['chairs'][1]) + 12, 9)]
    S['viewLanes'] += [{**dict(zip(('lat', 'lon'), api['ahead'](d, r))), 'widthM': 13} for d in (14, 28, 42) for r in (-9, 6)]
    # ---- two finishes: the turn under the redwoods, and home at Carmel Highlands, the last light over the sea
    S['finishView'] = {'coastM': 26, 'brakeMps2': 2.6, 'lane': -.28, 'turnDeg': 0, 'side': 'left', 'swingS': 6, 'holdS': 4, 'arcM': 8, 'arcUpM': 3, 'liftM': 4.5, 'summaryDelayS': 30, 'pushM': 3, 'pitchDeg': 1, 'viewDeg': 64, 'bearingDeg': round(W.head(32975) + 172) % 360,
                       'home': {'bearingDeg': 172, 'liftM': 8, 'pitchDeg': -4, 'viewDeg': 90, 'pushM': 5, 'arcUpM': 4}}
    S['noGantryM'] = [{'start': 15830}]
