"""What gives the ride its day: egrets that go up from the pasture, cows, a few words on the road for the last kilometre."""


def apply(S, api):
    END = api['END']
    S['groundFlocks'] = [{'atM': m, 'side': sd, 'lat': l, 'count': n, 'spreadM': 8, 'riseM': 58, 'span': .9, 'body': '#f4f2ea', 'back': '#efece0', 'wing': '#f7f5ee'} for m, sd, l, n in ((3950, 'left', 17, 26), (10080, 'left', 16, 22), (12800, 'left', 15, 20))]
    S['life']['cows'] = [*S['life']['cows'], {'atM': 13600, 'radiusM': 40, 'count': 7, 'lateralM': -45}]
    CO = [['co', '#fcd116', '#003893', '#ce1126']]
    # a ride of a club, not a race: painted words, no gantry, no barriers, no boards
    S['raceDay'] = {'crowd': [], 'noCrowd': [], 'barriers': [], 'kom': [], 'kmToGo': [], 'flammeRouge': False, 'helicopter': False, 'banners': False, 'flags': CO, 'spray': True, 'paintSeed': 23, 'paintInks': ['#f4f2ea', '#f2c418'], 'paintLogos': ['heart', 'bike'], 'paintClean': True, 'paintMany': True,
                    'paintWords': ['¡DALE!', '¡VAMOS!', 'YA CASI', '¡ÁNIMO!', '¡HÁGALE!', 'SUBE, SUBE', 'ÁGUILA ♥', 'OÍS, ¡DALE!'], 'paint': [{'fromM': 11900, 'toM': 12110, 'perKm': 22, 'words': .9}, {'fromM': 12760, 'toM': END - 70, 'perKm': 16, 'words': .9}]}
