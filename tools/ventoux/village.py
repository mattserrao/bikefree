"""The houses' own colours: ochre and stone, shutters in the greys, blues and greens of the south, none in lilac; the first and last house of each street set in planting."""
TRIMS = [['#6f8a95', '#a5694a'], ['#7f9079', '#a5694a'], ['#8d4a3a', '#a5694a'], ['#5d7a86', '#a5694a'], ['#a99a80', '#a5694a']]
SCHEMES = [{'wall': w, 'trim': t, 'frame': '#f2ece0', 'accent': '#f0e3cb'} for w, t in (('#e0c190', '#6f8f9a'), ('#e8d3ad', '#7f9079'), ('#dcae84', '#8d4a3a'), ('#ebdcc0', '#4f7d93'), ('#d9a57e', '#8b9a8d'))]


def apply(S, api):
    S['homes'] = {'set': 'provence', 'map': True, 'seed': 793, 'trims': TRIMS}
    K = S['buildingKit']['styles'][0]; K['schemes'] = SCHEMES
    S['buildingKit']['styles'] = [{**K, 'toM': 12500}, {**K, 'fromM': 12500, 'walls': {'render': .1, 'rough': .1, 'rubble': .8}, 'maxFloors': 2, 'maxBlockFloors': 2}]      # up at Chalet Reynard: low, of stone
    for b in S['boards']: b['front'] = True      # (their faces to the rider)
    put = api['put']; S['place'] += [put(a, m, sd, l, unlessBuilt=.4, **({'facing': 'along', 'rot': 90} if a == 'it_panchina' else {})) for a, m, sd, l in (('vx_tub', 5062, 'right', 5.4), ('it_panchina', 5092, 'left', 5.6), ('vx_tub', 5104, 'right', 5.4), ('it_panchina', 5604, 'left', 5.6), ('vx_tub', 5628, 'right', 5.4), ('it_panchina', 5660, 'right', 5.6), ('vx_tub', 5690, 'left', 5.4), ('it_panchina', 5716, 'right', 5.6), ('it_tavolini', 15112, 'left', 13), ('it_panchina', 15136, 'left', 11), ('vx_tub', 15150, 'left', 10.5), ('it_tavolini', 15172, 'left', 13))]
    # on the open paving where only the crowd stood: tubs and a bench in Saint-Estève, the teams' vans at Chalet Reynard and on the top
    S['place'] += [put('vx_tub', m, 'right', 7.4) for m in (5596, 5606, 5700, 5708)] + [put('fr_fourgon', m, sd, 13.5, facing='along', rot=r) for m, sd, r in ((15136, 'left', 4), (15172, 'left', -5), (15204, 'right', -5), (15252, 'left', 3))]
    # past the last house of each street the pavement ends in tubs; Bédoin's street runs on to km 0.42, up to its plane trees
    S['andenes'].update(zones=[[0, 4]], streetsM=0); S['paving'] = [p for p in S['paving'] if not 200 < p['toM'] <= 3000 or p['fromM'] < 20]
    S['place'] += [put('vx_tub', m, sd, l) for m in (421.2, 3774, 3966.2, 5029, 5111.2, 5569, 5781.2) for sd in ('left', 'right') for l in (4.5, 5.7)] + [put('it_panchina', m, sd, 6, facing='along', rot=90) for m, sd in ((434, 'left'), (446, 'right'))]
    for z in S['road']['zones']:
        if z.get('surface') == 'fresh' and z['toM'] < 6000: z.update(tone=1.18, warm=.16)      # (a street as pale as the country road)
    P = S['place']; P[:] = [{**q, 'asset': 'vx_borie', 'clearM': 9} if q['asset'] == 'fr_borie' else q for q in P if not (q['asset'] == 'it_muretto' and 3560 <= q['atM'] <= 3720) and not (q['asset'] in ('fr_fourgon', 'fr_voiture') and any(abs(q.get('atM', 0) - m) < 6 for m in (3976, 3756, 236, 416, 9800, 12400)))]      # (a wall that ended inside a house)
    for q in S['place']:
        if q['asset'] == 'vx_tub': q['y'] = .5      # (the pavement lies that much over the ground they are set on)
