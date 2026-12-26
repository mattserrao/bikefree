"""Who is about: horses that run beside the rider, sheep, geese, people at the pool, on the summit, by the mirror tarn and on the way to the waterfall."""


def bathers():
    """in the hot pool up to the chest, and three on its rim with their feet in it"""
    from dynjandi import height, way as W; g = height.at(630, -19) - W.ele(630); one = lambda m, lat, pose, face, y, **k: {'atM': m, 'side': 'left', 'lat': [lat, lat], 'alongM': .05, 'count': 1, 'pose': pose, 'face': face, 'kids': 0, 'roadYM': round(g + y, 2), 'look': {'packs': 0, 'jackets': 0, 'hoodies': 0, 'caps': .1}, **k}
    return [one(m, l, 'talk', f, -1.02) for m, l, f in ((627.4, 19.2, 'around'), (629.2, 20.4, 'road'), (631.4, 18.2, 'away'), (632.6, 20.0, 'road'))] + [one(m, l, 'sit', 'road', .10, seatM=.45) for m, l in ((628.6, 22.7), (630.2, 22.9), (631.7, 22.6))]


def apply(S, api):
    END = api['END']; S['noHerds'] = True
    run = lambda a, b, s, lat, k, n, lead: {'fromM': a, 'toM': b, 'side': s, 'lat': lat, 'outLat': lat + 46, 'kind': k, 'count': n, 'leadM': lead, 'spreadM': 9, 'scale': 1.1}
    S['herdRun'] = [run(1130, 1500, 'right', 15, 'tolterFlaxen', 3, 15), run(1134, 1500, 'right', 19, 'tolterDun', 3, 12), run(1138, 1500, 'right', 17, 'tolterBlack', 2, 19), run(1140, 1500, 'right', 21, 'tolterPinto', 2, 9)]
    S['herdSpots'] = [{'atM': m, 'side': s, 'lat': l, 'kind': k, 'count': n, 'spreadM': r, 'walk': w} for m, s, l, k, n, r, w in ((800, 'left', 28, ['tolterDun', 'tolterFlaxen', 'tolterGrey'], 6, 12, .2), (1420, 'left', 26, ['sheep', 'sheepSuffolk'], 9, 14, .3), (4600, 'left', 20, ['sheep'], 9, 11, .3), (4706, 'right', 38, ['sheep', 'sheepSuffolk'], 12, 8, .15), (4200, 'right', 19, ['sheep', 'sheepSuffolk'], 12, 14, .3), (5180, 'right', 20, ['sheep'], 5, 9, .3), (6420, 'right', 24, ['sheep'], 4, 8, .3),
        (16850, 'right', 20, ['tolterDun', 'tolterFlaxen', 'tolterBlack'], 6, 12, .2), (17660, 'left', 24, ['tolterGrey', 'tolterBlack', 'tolterDun'], 5, 11, .2), (18240, 'left', 19, ['sheep'], 8, 12, .3), (18420, 'right', 19, ['sheep', 'sheepSuffolk'], 7, 11, .3), (20560, 'right', 24, ['sheep'], 10, 15, .3), (21120, 'left', 28, ['sheep', 'sheepSuffolk'], 9, 14, .3), (21820, 'left', 34, ['tolterFlaxen', 'tolterPinto', 'tolterDun'], 6, 13, .2))]
    G = lambda m, s, lat, al, n, pose, face, kids=.1: {'atM': m, 'side': s, 'lat': lat, 'alongM': al, 'count': n, 'pose': pose, 'face': face, 'kids': kids}
    S['roadsidePeople'] = [*bathers(), G(3080, 'right', [7, 9], 7, 4, 'photo', 'around'), G(4672, 'right', [10, 16], 8, 5, 'mixed', 'around', .3), G(5920, 'left', [8, 13], 10, 5, 'photo', 'away'), G(7596, 'right', [12, 16], 8, 6, 'mixed', 'road', .2), G(10250, 'right', [11, 18], 10, 9, 'photo', 'around', .2), G(12610, 'left', [12, 18], 12, 7, 'mixed', 'away'), G(12760, 'left', [8, 14], 10, 6, 'photo', 'away'),
        G(14650, 'left', [8.5, 13], 9, 8, 'cheer', 'road', .2), G(14640, 'right', [9, 14], 9, 6, 'photo', 'away', .1), G(15420, 'left', [8, 12], 8, 4, 'photo', 'away', 0), G(17236, 'left', [12, 18], 10, 6, 'mixed', 'away', .3), G(19380, 'left', [7, 9], 7, 3, 'photo', 'around', 0), G(20420, 'left', [8, 12], 9, 5, 'photo', 'away'), G(20970, 'left', [12, 20], 14, 8, 'mixed', 'around', .3), G(21700, 'left', [8, 14], 12, 8, 'photo', 'away', .2), G(22060, 'left', [9, 16], 14, 9, 'photo', 'away', .2)]
    from dynjandi.squeeze import ll
    for x, y, n, al, pose, face in ((62, -92, 7, 7, 'photo', 140), (128, -128, 5, 6, 'mixed', 130), (196, -176, 4, 5, 'photo', 140), (238, -232, 5, 6, 'photo', 140)): S['roadsidePeople'].append({**G(22400, 'right', 12, al, n, pose, 'away'), 'at': [round(float(v), 6) for v in ll(x, y)], 'faceDeg': face})      # (on the path up beside the falls)
    S['skein'] = [{'atM': 9330, 'side': 'left', 'lat': 64, 'waterM': __import__('dynjandi.water', fromlist=['x']).level('Seljadalsvatn'), 'count': 24, 'spreadM': 24, 'riseM': 95, 'size': 1.8}]
    S['groundSteam'] = {'vents': [{'atM': 630 + q, 'side': 'left', 'lat': 19 + r, 'highM': 5, 'wideM': 2.6, 'thick': .34, 'puffs': 7} for q, r in ((-2, 0), (2, 1))], 'windDeg': 150, 'sunDeg': [9, 340]}
    S['life'].update(ravens=2, eagles=1, gulls=14); S['company'] = 3
    race = S['raceDay']; race['paintWords'] = [w for w in race['paintWords'] if w != 'ALLEZ!']
    for c in race['crowd']:
        if c['toM'] >= END - 5: c.update(fromM=END - 206, toM=END)
    race['barriers'] = [{'fromM': 0, 'toM': 210}, {'fromM': END - 210, 'toM': END}]      # (before them the road is open towards the waterfall)
