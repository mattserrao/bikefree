"""Who is about: merinos, the shepherd's flock on the move, people at the lay-bys and among the lupins, birds that go up off the gravel, a ski plane overhead, the ice that breaks off the mountain."""
from aoraki import plan
from aoraki.plan import ll


def apply(S, api):
    END, FIN = api['END'], api['FIN']; pt = lambda u, v: [round(float(a), 6) for a in ll(plan.PEAK[0] + u, plan.PEAK[1] + v)]
    S['herdSpots'] = [{'atM': m, 'side': sd, 'lat': l, 'kind': 'sheep', 'count': n, 'spreadM': s, 'walk': .04, 'scale': 1.1} for m, sd, l, n, s in ((3780, 'left', 24, 9, 9), (5320, 'left', 22, 12, 10), (7040, 'left', 26, 16, 12), (7780, 'right', 24, 20, 13), (8700, 'right', 26, 18, 12), (8720, 'left', 22, 14, 10), (9400, 'right', 22, 9, 9))]
    S['life'] = {**S['life'], 'eagles': 4, 'ravens': 1, 'movers': [{'kind': 'flock', 'path': [{'atM': m, 'side': 1, 'lateralM': 22 + 6 * (i % 2)} for i, m in enumerate(range(8180, 8760, 60))], 'animal': 'sheep', 'n': 34, 'dog': 'collie', 'speed': .5, 'oval': [12, 7], 'drawM': 700, 'label': 'merinos on the move'}]}
    S['roadsidePeople'] = [{'atM': m, 'side': sd, 'lat': lat, 'alongM': a, 'count': n, 'pose': p, 'face': f, 'kids': k} for m, sd, lat, a, n, p, f, k in (
        (1258, 'right', [10, 12.4], 6, 4, 'talk', 'away', 1), (2050, 'right', [9, 11], 5, 3, 'cheer', 'road', 1), (6812, 'left', [8.4, 9.6], 4, 3, 'cheer', 'road', 1), (14486, 'right', [9.6, 11], 7, 5, 'talk', 'away', 1), (15780, 'right', [9.6, 11.6], 5, 3, 'talk', 'road', 0), (17240, 'left', [7.6, 9], 5, 3, 'cheer', 'road', 1), (18080, 'right', [7.6, 9], 5, 2, 'talk', 'away', 0), (18900, 'left', [7.8, 9], 5, 4, 'cheer', 'road', 2),
        (20330, 'left', [8, 10], 7, 4, 'sit', 'away', 1), (23612, 'right', [12.5, 14], 6, 4, 'cheer', 'road', 1), (25816, 'left', [14.4, 16], 7, 6, 'sit', 'road', 1), (26302, 'right', [15, 16.6], 7, 6, 'sit', 'road', 1), (27120, 'left', [7.6, 9], 6, 4, 'cheer', 'road', 1), (27330, 'right', [7.6, 9], 6, 4, 'cheer', 'road', 1))]
    bird = {'spreadM': 9, 'riseM': 36, 'span': .8, 'body': '#f1efe8', 'back': '#b9bcbc', 'wing': '#e9e9e4'}; S['groundFlocks'] = [{'atM': m, 'side': 'right', 'lat': l, 'count': n, **bird} for m, l, n in ((14760, 26, 40), (15480, 22, 30), (22900, 20, 24))]
    # ice breaks off under the low summit as the last kilometre begins, and runs down the glacier to the lake
    S['cloudFall'] = [{'path': [pt(*q) for q in ((-600, -640), (-645, -800), (-650, -1010), (-670, -1300), (-690, -1650), (-720, -2050), (-750, -2450), (-770, -2850), (-780, -3250), (-740, -3700))], 'widthM': [360, 1250], 'count': 620, 'sizeM': [110, 380], 'mps': 34, 'deepM': 240, 'liftM': 40, 'amount': 1.0, 'seed': 77, 'front': [[26980, 0], [27180, .22], [27420, .55], [27700, .85], [27900, 1]], 'keys': [[26960, 0], [27010, 1], [END, 1]]}]
