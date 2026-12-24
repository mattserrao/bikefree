"""The houses' own colours: ochre and stone, shutters in the greys, blues and greens of the south, none in lilac; the first and last house of each street set in planting."""
TRIMS = [['#6f8a95', '#a5694a'], ['#7f9079', '#a5694a'], ['#8d4a3a', '#a5694a'], ['#5d7a86', '#a5694a'], ['#a99a80', '#a5694a']]
SCHEMES = [{'wall': w, 'trim': t, 'frame': '#f2ece0', 'accent': '#f0e3cb'} for w, t in (('#e0c190', '#6f8f9a'), ('#e8d3ad', '#7f9079'), ('#dcae84', '#8d4a3a'), ('#ebdcc0', '#4f7d93'), ('#d9a57e', '#8b9a8d'))]


def apply(S, api):
    S['homes'] = {'set': 'provence', 'map': True, 'seed': 793, 'trims': TRIMS}
    K = S['buildingKit']['styles'][0]; K['schemes'] = SCHEMES
    S['buildingKit']['styles'] = [{**K, 'toM': 12500}, {**K, 'fromM': 12500, 'walls': {'render': .1, 'rough': .1, 'rubble': .8}, 'maxFloors': 2, 'maxBlockFloors': 2}]      # up at Chalet Reynard: low, of stone
    for b in S['boards']: b['front'] = True      # (their faces to the rider)
    P = S['place']; P[:] = [{**q, 'asset': 'vx_borie'} if q['asset'] == 'fr_borie' else q for q in P if not (q['asset'] == 'it_muretto' and 3560 <= q['atM'] <= 3720)]      # (a wall that ended inside a house)
