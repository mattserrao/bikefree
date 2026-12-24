"""What moves and lives along the way: sheep on the clay, a hare on the white road, a tractor in the wheat, larks and swifts, people at the farms and in the avenue."""


def apply(S, api):
    put, P = api['put'], S['place']
    P += [put('si_lepre', 5668, 'right', 4.4, keep=True, clearM=2, rot=150, scale=1.7), put('si_lepre', 5671, 'right', 4.9, keep=True, clearM=2, rot=60, scale=1.45), put('it_ape', 13640, 'left', 6.0, facing='along', clearM=2, keep=True), put('it_ape', 18900, 'left', 6.4, facing='along', clearM=2, keep=True)]
    S['life'].update(ravens=2, eagles=1, smallBirds=True, sheep=[{'atM': 1080, 'radiusM': 120, 'count': 26, 'lateralM': 60}, {'atM': 4990, 'radiusM': 120, 'count': 22, 'lateralM': 62}, {'atM': 10380, 'radiusM': 130, 'count': 26, 'lateralM': 64}, {'atM': 12480, 'radiusM': 120, 'count': 20, 'lateralM': 58}])
    S['groundFlocks'] = [{'atM': 3280, 'side': 'right', 'lat': 10, 'count': 22, 'spreadM': 7}, {'atM': 9960, 'side': 'left', 'lat': 10, 'count': 20, 'spreadM': 7}, {'atM': 21815, 'side': 'right', 'lat': 24, 'count': 34, 'spreadM': 9}]
    for q in S['groundFlocks']: q.update(span=.66, body='#6f7480', back='#8f949f', wing='#5a5f6b')
    S['streetPeople'] = {'seed': 48, 'smooth': 1, 'oldTown': 1, 'look': {'shorts': .3, 'skirts': .25, 'jackets': 0, 'hoodies': 0, 'packs': .08, 'caps': .08}, 'zones': [{'fromM': a, 'toM': b, 'per100': 15, 'walk': [1.0, 3.6]} for a, b in ((17275, 17460), (17476, 17636), (17654, 17798), (17814, 17976), (18010, 18118), (18134, 18292))]}
    folk = lambda m, sd, lat, n, pose, **o: {'atM': m, 'side': sd, 'lat': lat, 'alongM': o.pop('along', 4), 'count': n, 'pose': pose, 'face': o.pop('face', 'road'), **o}
    S['roadsidePeople'] = S.get('roadsidePeople', []) + [folk(2275, 'left', [6, 8], 5, 'talk', face='around'), folk(5895, 'right', [6, 9], 7, 'mixed'), folk(7292, 'right', [8, 11], 5, 'cheer'), folk(8292, 'left', [7, 10], 5, 'mixed'), folk(11160, 'right', [7, 10], 9, 'cheer', along=8), folk(12350, 'left', [6, 8.5], 6, 'cheer'), folk(13790, 'right', [5.2, 6.1], 4, 'cheer'), folk(14990, 'right', [5, 6], 4, 'talk', face='around'), folk(16606, 'right', [5, 6.4], 5, 'cheer'), folk(18464, 'right', [6.6, 8.6], 9, 'mixed', along=7), folk(19090, 'left', [6, 7.4], 3, 'talk', face='around'), folk(20425, 'right', [6, 8], 4, 'mixed')]
