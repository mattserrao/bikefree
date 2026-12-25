"""Who is about: a start and finish line at Carmel Highlands, a few people where people stop, someone playing a grand piano at Bixby, cattle on the ranch, deer in the valley, swimmers' chairs in the river."""
from .ground import river


def apply(S, api):
    W, put, R = api['W'], api['put'], api['R']; P = S['place']
    S['raceDay'] = {'finishM': 44, 'startM': None, 'helicopter': False, 'flammeRouge': False, 'kmToGo': [], 'kom': [], 'noCrowd': [], 'labels': {'finish': 'START · FINISH', 'start': 'START', 'km': '{n} KM'}, 'flags': [['h', '#f4f2ea', '#f4f2ea', '#8a5a33'], ['h', '#1f6f86', '#f4f2ea', '#e8a21f']],
                    'crowd': [{'fromM': 8, 'toM': 103, 'perM': .42, 'rows': 1, 'flags': .1, 'orange': .1, 'cheer': .8, 'barrier': False, 'name': 'Carmel Highlands'}, {'fromM': 16950, 'toM': 17007, 'perM': .16, 'rows': 1, 'flags': .1, 'orange': .1, 'cheer': .75, 'barrier': False, 'sides': 'left', 'name': 'Hurricane Point'}, {'fromM': 32850, 'toM': 32955, 'perM': .30, 'rows': 1, 'flags': .1, 'orange': .1, 'cheer': .75, 'barrier': False, 'name': 'Big Sur'}],
                    'barriers': [], 'spray': True, 'paintSeed': 6611, 'paintInks': ['#f4f2ea', '#f4f2ea', '#f2c418', '#f4f2ea'], 'paintLogos': ['heart', 'star', 'bike', 'hearts'], 'paintClean': True, 'fanShirts': ['#1f6f86', '#f4f5f0', '#e8a21f', '#8a4a38', '#6a5cc0'], 'paintWords': ['BIG SUR', 'BIXBY ♥', 'GO GO GO', 'HURRICANE PT', 'RIDE ON'],
                    'paint': [{'fromM': 50, 'toM': 130, 'perKm': 26, 'words': .85}, {'fromM': 16300, 'toM': 17050, 'perKm': 14, 'words': .85}, {'fromM': 32860, 'toM': 32950, 'perKm': 28, 'words': .85}]}
    who = lambda m, sd, lat, n, pose='mixed', face='around', along=4, **o: {'atM': m, 'side': sd, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, **o}
    P.append(put('bs_piano', 15565, 'left', 8.2, facing='along', rot=70, clearM=3, keep=True))
    cm, cl, level = api['chairs']
    S['roadsidePeople'] = [who(15574, 'left', [6.6, 8.6], 5, 'photo', 'around', 3), who(15230, 'right', [7.2, 9.4], 7, 'photo', 'away', 13), who(17420, 'right', [7.4, 9.6], 8, 'photo', 'away', 14), who(9620, 'right', [7.2, 9.2], 5, 'talk', 'away', 15), who(23240, 'right', [7.2, 9.2], 4, 'photo', 'away', 12), who(112, 'left', [12, 17], 9, 'talk', 'around', 13), who(5000, 'left', [9.5, 12], 3, 'talk', 'around', 4),
                           who(24215, 'right', [9.5, 13], 6, 'talk', 'around', 6, kids=.5), who(32690, 'right', [9.6, 12], 7, 'talk', 'around', 8), who(32885, 'right', [10, 13], 8, 'talk', 'around', 12), who(28745, 'right', [7.4, 9.4], 3, 'talk', 'around', 5), who(30470, 'left', [8.8, 10.6], 3, 'talk', 'around', 4), who(12436, 'left', [8.6, 10], 3, 'talk', 'around', 3)]
    herd = lambda m, sd, lat, kind, n, r=9, **o: {'atM': m, 'side': sd, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': r, 'walk': .15, 'scale': 1.15, **o}; cow = ['jersey', 'holstein', 'brownSwiss']
    S['herdSpots'] = [herd(5140, 'left', 20, cow, 7), herd(23620, 'right', 22, cow, 8), herd(23990, 'left', 20, cow, 6), herd(24500, 'right', 19, cow, 10, 12), herd(25200, 'right', 23, cow, 8), herd(25640, 'left', 21, ['horseBay', 'horseChestnut', 'horseGrey'], 5), herd(26240, 'right', 19, cow, 8), herd(27000, 'left', 24, cow, 7), herd(27620, 'left', 20, cow, 9, 12), herd(27900, 'right', 22, cow, 7), herd(29180, 'left', 14, ['muleDeer', 'muleDeerBuck'], 4, 7), herd(31130, 'right', 14, 'muleDeer', 3, 6), herd(8860, 'left', 14, ['muleDeer', 'muleDeerBuck'], 3, 6), herd(20560, 'right', 19, cow, 6)]
    # the old herd, lighthouse (tools/bigsur/coast.py has its own now)
    S['life'] = {k: v for k, v in S['life'].items() if k not in ('cattle', 'lighthouses')}
