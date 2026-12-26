"""The elk on the river meadow: a herd that grazes, one that breaks into a run beside the rider, and a few that cross well ahead; deer in the groves."""


def apply(S, api):
    spot = lambda m, side, lat, kind, n, spread, **o: {'atM': m, 'side': side, 'lat': lat, 'kind': kind if isinstance(kind, list) else [kind], 'count': n, 'spreadM': spread, 'walk': .15, 'scale': 1.35, **o}
    S['herdSpots'] = [spot(12240, 'left', 30, ['elkCow', 'elkCalf', 'elkCow'], 9, 15), spot(12330, 'left', 20, 'elkBull', 1, 1, walk=0), spot(12560, 'left', 46, ['elkCow', 'elkBull'], 10, 20), spot(13420, 'left', 52, ['elkCow', 'elkCalf'], 11, 22), spot(13800, 'left', 26, ['elkBull', 'elkCow'], 5, 10), spot(12960, 'right', 13, ['elkCow', 'elkCalf'], 3, 5),
                      spot(1020, 'right', 13, ['muleDeer', 'muleDeerBuck'], 3, 5), spot(9080, 'left', 14, 'muleDeer', 3, 6), spot(16200, 'right', 14, ['muleDeer', 'muleDeerBuck'], 4, 6)]
    S['herdRun'] = [{'fromM': 12620, 'toM': 13260, 'side': 'left', 'lat': 13, 'outLat': 62, 'kind': 'elkCow', 'count': 16, 'leadM': 14, 'spreadM': 13, 'scale': 1.4}, {'fromM': 12632, 'toM': 13290, 'side': 'left', 'lat': 12, 'outLat': 70, 'kind': 'elkBull', 'count': 4, 'leadM': 32, 'spreadM': 8, 'scale': 1.4}]
    S['herdCrossing'] = [{'atM': 13560, 'from': 'right', 'kind': 'elkCow', 'count': 7, 'fromLat': 26, 'toLat': 60, 'leadM': 105, 'clearM': 45, 'scale': 1.35}]
    S['noHerds'] = [[0, 99999]]
