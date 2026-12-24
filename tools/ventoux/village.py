"""The houses' own colours: ochre and stone, shutters in the greys, blues and greens of the south, none in lilac; the first and last house of each street set in planting."""
TRIMS = [['#6f8a95', '#a5694a'], ['#7f9079', '#a5694a'], ['#8d4a3a', '#a5694a'], ['#5d7a86', '#a5694a'], ['#a99a80', '#a5694a']]
SCHEMES = [{'wall': w, 'trim': t, 'frame': '#f2ece0', 'accent': '#f0e3cb'} for w, t in (('#e0c190', '#6f8f9a'), ('#e8d3ad', '#7f9079'), ('#dcae84', '#8d4a3a'), ('#ebdcc0', '#4f7d93'), ('#d9a57e', '#8b9a8d'))]


def apply(S, api):
    S['homes'] = {'set': 'provence', 'map': True, 'seed': 793, 'trims': TRIMS}
    K = S['buildingKit']['styles'][0]; K['schemes'] = SCHEMES
    S['buildingKit']['styles'] = [{**K, 'toM': 12500}, {**K, 'fromM': 12500, 'walls': {'render': .1, 'rough': .1, 'rubble': .8}, 'maxFloors': 2, 'maxBlockFloors': 2}]      # up at Chalet Reynard: low, of stone
    for b in S['boards']: b['front'] = True      # (their faces to the rider)
    put = api['put']; S['place'] += [put(a, m, sd, l, unlessBuilt=.4, **({'facing': 'along', 'rot': 90} if a == 'it_panchina' else {})) for a, m, sd, l in (('it_vaso', 5062, 'right', 5.4), ('it_panchina', 5092, 'left', 5.6), ('it_vaso', 5104, 'right', 5.4), ('it_panchina', 5604, 'left', 5.6), ('it_vaso', 5628, 'right', 5.4), ('it_panchina', 5660, 'right', 5.6), ('it_vaso', 5690, 'left', 5.4), ('it_panchina', 5716, 'right', 5.6), ('it_tavolini', 15112, 'left', 13), ('it_panchina', 15136, 'left', 11), ('it_vaso', 15150, 'left', 10.5), ('it_tavolini', 15172, 'left', 13))]
    # on the open paving where only the crowd stood: tubs and a bench in Saint-Estève, the teams' vans at Chalet Reynard and on the top
    S['place'] += [put('it_vaso', m, 'right', 7.4) for m in (5596, 5606, 5700, 5708)] + [put('fr_fourgon', m, sd, 13.5, facing='along', rot=r) for m, sd, r in ((15136, 'left', 4), (15172, 'left', -5), (15204, 'right', -5), (15252, 'left', 3), (21246, 'right', 4), (21262, 'left', -3))]
    P = S['place']; P[:] = [{**q, 'asset': 'vx_borie', 'clearM': 9} if q['asset'] == 'fr_borie' else q for q in P if not (q['asset'] == 'it_muretto' and 3560 <= q['atM'] <= 3720)]      # (a wall that ended inside a house)
