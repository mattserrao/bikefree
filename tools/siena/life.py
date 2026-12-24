"""What moves and lives along the way: sheep on the clay, a hare on the white road, a tractor in the wheat, larks and swifts, people at the farms and in the avenue."""


def apply(S, api):
    put, P = api['put'], S['place']
    P += [put('si_lepre', 5668, 'right', 5.3, keep=True, clearM=2, rot=150, scale=1.25), put('si_lepre', 5670.5, 'right', 6.2, keep=True, clearM=2, rot=35, scale=1.1), put('it_ape', 13640, 'left', 6.0, facing='along', clearM=2, keep=True), put('it_ape', 18900, 'left', 6.4, facing='along', clearM=2, keep=True)]
    S['life'].update(ravens=2, eagles=1, smallBirds=True, sheep=[{'atM': 1080, 'radiusM': 120, 'count': 26, 'lateralM': 60}, {'atM': 4990, 'radiusM': 120, 'count': 22, 'lateralM': 62}, {'atM': 10380, 'radiusM': 130, 'count': 26, 'lateralM': 64}, {'atM': 12480, 'radiusM': 120, 'count': 20, 'lateralM': 58}])
    S['groundFlocks'] = [{'atM': 3280, 'side': 'right', 'lat': 10, 'count': 22, 'spreadM': 7}, {'atM': 9960, 'side': 'left', 'lat': 10, 'count': 20, 'spreadM': 7}, {'atM': 21815, 'side': 'right', 'lat': 24, 'count': 34, 'spreadM': 9}]
    folk = lambda m, sd, lat, n, pose, **o: {'atM': m, 'side': sd, 'lat': lat, 'alongM': o.pop('along', 4), 'count': n, 'pose': pose, 'face': o.pop('face', 'road'), **o}
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [folk(2275, 'left', [6, 8], 5, 'talk', face='around'), folk(5895, 'right', [6, 9], 7, 'mixed'), folk(7292, 'right', [8, 11], 5, 'cheer'), folk(8292, 'left', [7, 10], 5, 'mixed'), folk(12350, 'left', [6, 8.5], 6, 'cheer'), folk(13790, 'right', [5.2, 6.1], 4, 'cheer'), folk(14990, 'right', [5, 6], 4, 'talk', face='around'), folk(16606, 'right', [5, 6.4], 5, 'cheer'), folk(18464, 'right', [9, 12.5], 9, 'mixed', along=7), folk(19096, 'left', [8.5, 10], 3, 'talk', face='around'), folk(20425, 'right', [6, 8], 4, 'mixed')]
