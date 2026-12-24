"""What lives there in February: orcas in the fjord, a fox on the marsh, somebody out for the northern lights, skiers on the mountain; dark worn rocks along the shore."""

WARM = {'jackets': 1, 'sleeves': 1, 'beanies': 1, 'skirts': 0, 'caps': 0, 'packs': .2, 'kids': 0}


def apply(S, api):
    put, P = api['put'], S['place']; S['kits'].append('models/lofoten/finds.json')
    S['shoreRocks'] = {'color': '#59606a', 'wet': '#23282d', 'share': .7, 'low': .55}
    S['seaPods'] = [{'fromM': 5330, 'toM': 5905, 'side': 'right', 'lat': 122, 'count': 5, 'leadM': 60, 'scale': 2.8, 'breath': 1.0}]
    P += [put('lo_fox', 2492, 'left', 6.05, rot=0, scale=1.7, clearM=0, roadYM=.12)]
    P += [put('lo_tripod', 12995, 'left', 7.3, rot=180, clearM=2, scale=1.25), put('lo_tripod', 13003, 'left', 7.5, rot=170, clearM=1, scale=1.25)]
    S['roadsidePeople'] = [{'atM': 12997, 'side': 'left', 'lat': [6.9, 8.3], 'alongM': 9, 'count': 3, 'pose': 'photo', 'face': 'away', 'kids': 0, 'look': WARM, 'note': 'out for the northern lights'}]
    S['slopeLights'] = [{'fromM': 22200, 'toM': 23900, 'path': [[23560, 52], [23500, 78], [23540, 112], [23440, 128], [23470, 165], [23400, 190]], 'count': 8, 'gapM': 17, 'mps': .8, 'k': 1.6, 'size': 1.6}]
