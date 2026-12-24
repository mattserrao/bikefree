"""[cartagena treatment, 23 Dec 2026] Cartagena: the evening. The sky is js/engine/ride-light.js (js/engine/routes.js "cartagena"): gold on the bay, the sun going down along the beach, lamplight inside the walls. Here is what the city does with it, the turns of the head, the words."""


def apply(S, api):
    M, END = api['M'], api['END']; CB = S['cityBlocks']
    CB.update(lightPaving=1, nightGlow=.42, treeLight=.6, litK=1.5, roadFill={'min': .32, 'r': 13, 'color': '#ffd0a0'})
    spot = lambda s, l, r, p: {'lat': M.spot(s, l)[0], 'lon': M.spot(s, l)[1], 'r': r, 'p': p}
    CB['lightSpots'] = [spot(16719, 40, 46, .85), spot(16418, -30, 34, .7), spot(16497, 60, 40, .5), spot(5363, -14, 26, .6), spot(1071, -110, 80, .5), spot(14437, 70, 60, .5)]
    import math      # (the old walls stand in the light of lamps at their foot)
    last = None
    for q in S['place']:
        if q['asset'] != 'co_muralla': continue
        x, z = (float(v) for v in M.xy(q['lat'], q['lon'])); s, l = M.find(x, z)
        if abs(l) < 62 and (last is None or math.hypot(x - last[0], z - last[1]) > 34): last = (x, z); CB['lightSpots'].append(spot(s, l - math.copysign(5, l), 26, .8))
    S['finishView'] = {**S['finishView'], 'pitchDeg': 5, 'liftM': 6}
    CB['lightSpots'] += [spot(16719, 40, 30, .9), spot(16690, 34, 30, .8), spot(16730, 20, 30, .8)]
    for q in S['raceDay']['crowd']: q['perM'] = {1.5: 1.05, 1.0: .75}.get(q['perM'], q['perM'])      # (the same rows, a little looser: they were the heaviest thing at the start and the finish)
    S['fireworks'] = {'atM': 16660, 'side': 'right', 'lat': 60, 'reachM': 260, 'seconds': 28}; S['noGantryM'] = [1071, 5363]
    S['description'] = ('The last stage, one lap into the sunset. Out from the Clock Tower and round the foot of San Felipe, past the villas and yachts of Manga, and through Getsemaní under its flags and umbrellas. Then the long flat blast down the beach at Bocagrande with the sun going into the sea, round El Laguito, '
                        'and home under the sea wall as the lamps come on. Balconies and bougainvillea close enough to touch, past the cathedral, and sprint for the square behind the clock.')
    S['weather'] = {'presets': ['clear', 'clouds', 'rain'], 'labels': {'clear': 'Sunset, then lamplight', 'clouds': 'Trade-wind cloud', 'rain': 'A Caribbean downpour'}}
    S['palette'].update(sand='#e2cfa4', beach='#e2cfa4')
    import finish
    at = lambda s, l: dict(zip(('lat', 'lon'), M.spot(s, l)))
    finish.glances()['cartagena'] = [dict(name=n, fromM=a, toM=b, **at(s, l), topM=t, maxDeg=d, backM=4, wideDeg=5, easeM=e) for n, a, b, s, l, t, d, e in (
        ('San Felipe', 820, 1000, 1071, -164, 40, 34, 60), ('The bay', 3960, 4120, 4180, -118, 22, 34, 60), ('Bocagrande beach', 7160, 7420, 7520, 120, 4, 34, 80), ('The sun and the sea', 8560, 8800, 8900, 160, 6, 34, 80), ('The Caribbean', 13560, 13780, 13900, -140, 4, 34, 70))]
    c = next(q for q in S['place'] if q['asset'] == 'co_castillo'); c['lat'], c['lon'] = M.spot(1071, -164)
