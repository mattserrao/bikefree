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
    S['finishView'] = {**S['finishView'], 'bearingDeg': 144, 'pitchDeg': 2, 'liftM': 5}
    S['raceDay']['barriers'][0]['toM'] = 196
    S['raceDay']['paintWords'] = ['CARTAGENA', 'LA HEROICA', 'EMBALAJE', 'GETSEMANÍ', 'VAMOS']
    CB['lightSpots'] += [spot(16719, 40, 30, .9), spot(16672, 34, 26, 1.5), spot(16686, 38, 24, 1.6), spot(16699, 34, 24, 1.6), spot(16660, 26, 26, 1.1)]
    for q in S['raceDay']['crowd']: q['perM'] = {1.5: .75, 1.0: .65, .9: .6, .6: .42, .5: .6}.get(q['perM'], q['perM'])      # (the same rows, a little looser: they were the heaviest thing at the start and the finish)
    c = next(q for q in S['place'] if q['asset'] == 'co_reloj'); a = math.radians(c['rot']); cx, cz = (float(v) for v in M.xy(c['lat'], c['lon']))
    for z, turn in ((8.0, 180), (-8.0, 0)): S['street']['items'].append({'asset': 'ct_letrero', 'atM': 16650, 'side': 'right', 'lat': 40, 'r': .1, 'xz': [round(cx + z * math.sin(a), 2), round(cz + z * math.cos(a), 2)], 'yaw': c['rot'] + turn, 'up': 2.05, 'foot': False})
    # what stands before the gate, by its own measure (metres along its front, metres out into the square), all turned to whoever stops at the line
    F = M.at(16646); ca, sa = math.cos(a), math.sin(a); out = 1 if (F[0] - cx) * sa + (F[1] - cz) * ca > 0 else -1
    for asset, u, v, t in (('ct_farol', -20, 9, 0), ('ct_farol', -9, 11, 0), ('ct_farol', 9, 11, 0), ('ct_farol', 20, 9, 0), ('ct_coche', -14, 15, 90), ('ct_coche', -23, 17, 80), ('cafe', 13, 13, 10), ('cafe', 17, 15, -20), ('cafe', 15, 18.5, 30), ('cafe', 20.5, 13, 0), ('cafe', -4, 21, 15), ('cafe', 1, 23, -10), ('cafe', 6, 21, 20), ('ct_palenquera', -6, 14, 0), ('ct_palenquera', 9, 20, -20), ('ct_carrito2', 24, 16, 0), ('ct_carrito0', -28, 13, 20),
                           ('ct_arbusto0', -13, 9.6, 0), ('ct_arbusto1', 14, 9.6, 0), ('ct_materas', -5, 9.4, 0), ('ct_materas', 5, 9.4, 0), ('ct_materas', 23, 21, 0), ('ct_materas', -18, 23, 0), ('ct_poste', -30, 24, 0), ('ct_poste', 27, 24, 0)):
        x, z = cx + u * ca + out * v * sa, cz - u * sa + out * v * ca; m, l = M.find(x, z)
        if abs(l) > 9: S['street']['items'].append({'asset': asset, 'atM': 16650, 'side': 'right', 'lat': 40, 'r': .1, 'xz': [round(float(x), 2), round(float(z), 2)], 'yaw': round(c['rot'] + (180 if out > 0 else 0) + t, 1)})
    for u in (-22, -11, 0, 11, 22): x, z = cx + u * ca + out * 9 * sa, cz - u * sa + out * 9 * ca; la, lo = M.ll(float(x), float(z))[:2]; CB['lightSpots'].append({'lat': la, 'lon': lo, 'r': 17, 'p': 1.4})
    F = M.at(16646); CB['areas'].append({'kind': 'ct-casa', 'maxM': 9, 'pts': [M.ll(float(F[0] + r * math.sin(math.radians(b))), float(F[1] - r * math.cos(math.radians(b)))) for b, r in ((92, 125), (92, 360), (120, 380), (150, 360), (150, 125), (120, 125))]})      # (nothing taller than the clock behind it: the finish looks this way)
    S['oldTown'].update(thinShadow=True, reachM=420)      # (houses past the next bend are not drawn; plainer ones in the shadows)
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
