"""Who is about: horses that run beside the rider, sheep, reindeer on the plain, birds, people at the two lagoons and on the beach."""


def apply(S, api):
    FJA, END = api['FJA'], api['END']; S['noHerds'] = True
    S['herdRun'] = [{'fromM': 1130, 'toM': 1640, 'side': 'left', 'lat': 15, 'outLat': 62, 'kind': 'ponyBay', 'count': 8, 'leadM': 15, 'spreadM': 10, 'scale': 1.12}, {'fromM': 1136, 'toM': 1640, 'side': 'left', 'lat': 19, 'outLat': 68, 'kind': 'horseGrey', 'count': 4, 'leadM': 12, 'spreadM': 9, 'scale': 1.04}, {'fromM': 13880, 'toM': 14300, 'side': 'left', 'lat': 24, 'outLat': 95, 'kind': 'reindeer', 'count': 10, 'leadM': 22, 'spreadM': 12, 'scale': 1.1}]
    S['herdSpots'] = [{'atM': m, 'side': s, 'lat': l, 'kind': k, 'count': n, 'spreadM': r, 'walk': w} for m, s, l, k, n, r, w in ((560, 'left', 30, ['ponyBay', 'horseGrey', 'icehorse', 'horseBay'], 6, 13, .2), (780, 'right', 34, ['sheep', 'sheepSuffolk'], 12, 18, .3), (1990, 'right', 22, ['ponyBay', 'horseGrey', 'icehorse', 'horseBay'], 7, 13, .15), (3690, 'left', 24, ['sheep'], 9, 9, .2), (4260, 'right', 30, ['sheep', 'sheepSuffolk'], 14, 22, .3),
        (4860, 'left', 26, ['reindeer'], 6, 12, .3), (8300, 'left', 36, ['ponyBay', 'horseGrey'], 6, 12, .2), (10900, 'right', 24, ['gooseGrey'], 14, 12, .4), (12250, 'right', 26, ['gooseGrey', 'goose'], 12, 12, .4), (15300, 'right', 32, ['reindeer'], 7, 14, .3))]
    G = lambda m, s, lat, al, n, pose, face, kids=.12: {'atM': m, 'side': s, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'kids': kids}
    S['roadsidePeople'] = [G(470, 'left', [12, 16], 6, 6, 'talk', 'around'), G(905, 'left', [15, 21], 9, 6, 'mixed', 'road', .3), G(5560, 'right', [8, 13], 9, 8, 'photo', 'around'), G(FJA - 150, 'left', [8, 20], 16, 12, 'photo', 'away'), G(FJA + 130, 'left', [8, 20], 14, 10, 'mixed', 'away'), G(12300, 'left', [8, 16], 7, 4, 'sit', 'away', 0),
        G(17330, 'left', [8, 15], 10, 7, 'photo', 'away'), G(18060, 'left', [8, 16], 12, 9, 'photo', 'away'), G(18650, 'left', [9, 22], 14, 14, 'photo', 'away'), G(18650, 'right', [22, 60], 26, 20, 'mixed', 'around', .2), G(18320, 'right', [20, 70], 26, 16, 'photo', 'around', .2), G(18950, 'left', [8, 18], 14, 10, 'photo', 'away')]
    S['life'].update(ravens=2, eagles=1, gulls=16)
    S['skein'] = [{'atM': 11950, 'side': 'left', 'lat': 70, 'waterM': 9.0, 'count': 26, 'spreadM': 26, 'riseM': 95, 'size': 1.8}]
    for c in S['raceDay']['crowd']:      # (the last straight looks out over the lagoon: people and barriers on its right side alone)
        if c['toM'] >= END - 5: c.update(sides='right', fromM=END - 230)
    for b in S['raceDay'].get('barriers', []):
        if b['toM'] >= END - 5: b.update(sides='right', fromM=END - 230)
