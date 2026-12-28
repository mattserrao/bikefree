"""Who is out tonight: the crowd at the rail. [lasvegas, 28 Dec 2026]"""
from italy_scenes import race


def apply(S, api):
    E = api['END']; C = [(3226, 3700, .62, 2, 1, 'The Strip')]
    S['raceDay'] = {**race(20, E, C, flags=[['h', '#ff8c3c', '#5c1f48']], words=['VEGAS', 'GO GO GO'], seed=1955, heli=False), 'barriers': [], 'kmToGo': [], 'flammeRouge': False, 'banners': False, 'startM': None, 'paint': [], 'spray': False, 'fanShirts': ['#f2ece0', '#e8743c', '#46b8b0', '#c83c78', '#f0c04c', '#4a6cb0'], 'ownLook': True, 'ownArch': 'all', 'labels': {'finish': 'FINISH', 'flamme': 'LAST KM', 'km': '{n} KM TO GO', 'start': 'START'}, 'cheers': ['GO GO GO!', 'ALL THE WAY!', 'LOOKING GOOD!']}
    for c in S['raceDay']['crowd']: c.update(barrier=False, lat=[7.0, 7.0])
    S['company'] = 3
