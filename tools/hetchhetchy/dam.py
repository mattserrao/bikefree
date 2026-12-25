"""The dam, its tunnel, the bridges: what men built, all of it in the first four hundred metres but the bridges over the creeks."""


def apply(S, api):
    S['bridges'] = [{'fromM': 16, 'toM': 124, 'name': 'O’Shaughnessy Dam', 'style': 'dam'}, {'fromM': 2784, 'toM': 2830, 'name': 'Tueeulala Falls bridge', 'style': 'haunch'}, {'fromM': 3316, 'toM': 3414, 'name': 'Wapama Falls bridges', 'style': 'haunch'}, *[b for b in S['bridges'][2:]]]
    for b in S['bridges']: b.pop('creek', None)
    S['dams']['crestM'] = {'O’Shaughnessy Dam': 1161.8}; S['dams']['lines'][0]['name'] = 'O’Shaughnessy Dam'; S['bridgeColors'] = {'structure': '#7d7a73', 'rail': '#4c4f50'}
    S['extraAssets'] = ['models/scenery/regional.json', 'models/hetchhetchy/dam.json']
    S['mountainRoad'] = {'culverts': {'fromM': 440, 'toM': 28600, 'minDepthM': 3.5, 'maxCount': 40}, 'tunnels': [{'name': 'Hetch Hetchy tunnel', 'fromM': 285, 'toM': 368, 'valleySide': -1, 'hewn': {'lampM': 24}, 'rock': ['#75726c', '#7f7c75', '#67645f']}], 'waterfalls': []}
