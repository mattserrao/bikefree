"""The dam, its tunnel, the bridges: what men built, all of it in the first four hundred metres but the bridges over the creeks."""


def apply(S, api):
    S['bridges'] = [{'fromM': 16, 'toM': 124, 'name': 'O’Shaughnessy Dam', 'style': 'dam'}, {'fromM': 2784, 'toM': 2830, 'name': 'Tueeulala Falls bridge', 'style': 'haunch'}, {'fromM': 3316, 'toM': 3414, 'name': 'Wapama Falls bridges', 'style': 'haunch'}, {'fromM': 4456, 'toM': 4504, 'name': 'Dome Creek bridge', 'style': 'haunch'}, {'fromM': 20336, 'toM': 20384, 'name': 'Cedar Creek bridge', 'style': 'haunch'}, {'fromM': 9918, 'toM': 10004, 'name': 'Rancheria Falls bridge', 'style': 'haunch'}, {'fromM': 12810, 'toM': 13070, 'name': 'North shore bridge', 'style': 'haunch'}, {'fromM': 15616, 'toM': 15724, 'name': 'Tuolumne River bridge', 'style': 'haunch'}, {'fromM': 16320, 'toM': 16460, 'name': 'Inlet bridge', 'style': 'haunch'}, {'fromM': 26870, 'toM': 27260, 'name': 'Kolana bridge', 'style': 'haunch'}]
    for b in S['bridges'][1:]: b['joined'] = True
    S['bridges'].sort(key=lambda b: b['fromM'])
    S['dams']['crestM'] = {'O’Shaughnessy Dam': 1161.8}; S['dams']['lines'][0]['name'] = 'O’Shaughnessy Dam'; S['bridgeColors'] = {'structure': '#7d7a73', 'rail': '#4c4f50'}
    S['extraAssets'] = ['models/scenery/regional.json', 'models/scenery/dam-oshaughnessy-worn.json']
    S['mountainRoad'] = {'tunnels': [{'name': 'Hetch Hetchy tunnel', 'fromM': 285, 'toM': 368, 'valleySide': -1, 'hewn': {'lampM': 24, 'hood': True}, 'rock': ['#8b8779', '#8b8779', '#8b8779'], 'turf': ['#918d80', '#8d897c', '#918d80']}], 'waterfalls': []}
