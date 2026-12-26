"""The road: a cart road of pale worn stone from the town up, dark and wet under the storm, white marble from the end of the old road on; low walls where it drops away."""
from olympus import plan


def apply(S, api):
    END = api['END']; z = lambda a, b, **o: {'fromM': a, 'toM': b, 'surface': 'cobble', 'edges': False, 'centre': 0, 'warm': .3, 'tone': 1.25, 'pavedM': 6.8, **o}
    S['road'] = {'markings': 'none', 'surface': 'cobble', 'one': 1, 'summer': 1, 'marble': 2, 'ashlar': plan.NEWROAD, 'damp': [[8200, 0], [9000, .62], [13500, .7], [13760, .25], [14300, 0]], 'wear': 1.0, 'zones': [z(0, plan.NEWROAD), z(plan.NEWROAD, END, tone=1.8, warm=.12, pavedM=7.2)]}
    S['mountainRoad'] = {'tunnels': [], 'waterfalls': [], 'guardwalls': [{'fromM': 3900, 'toM': plan.CLEFT - 60, 'dropM': 3.2, 'openAtBuildingsM': 0, 'stones': ['#b5ab98', '#a69c88', '#c2b8a4']}, {'fromM': plan.CLEFT + 90, 'toM': 17780, 'dropM': 3.2, 'openAtBuildingsM': 0, 'stones': ['#d8d0be', '#cbc2ae', '#e4dccb']}]}
    S['verge']['markers'] = {}; S['verge']['debris'] = [{'fromM': 8000, 'toM': 13600, 'density': .3}]; S['roadStub'] = {'lengthM': 4}
    S['raceDay'] = {'crowd': [], 'noCrowd': [], 'barriers': [], 'kom': [], 'startM': None, 'kmToGo': [], 'flammeRouge': False, 'finishM': api['FIN'], 'helicopter': False, 'ownArch': True, 'ownLook': True, 'spray': False, 'paint': [], 'paintLogos': [], 'paintInks': ['#f4f2ea'], 'flags': [], 'labels': {'finish': 'ΤΕΡΜΑ', 'flamme': '', 'km': '{n}', 'start': 'ΕΚΚΙΝΗΣΗ'}, 'fanShirts': ['#efe6d2', '#d9c08a', '#b5583a']}
