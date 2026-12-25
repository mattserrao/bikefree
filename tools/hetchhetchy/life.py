"""A start and finish on the dam with a few dozen people, some of them at the falls; past Wapama only animals."""


def apply(S, api):
    W = api['W']
    S['raceDay'] = {'finishM': 70, 'startM': None, 'helicopter': False, 'flammeRouge': False, 'kmToGo': [], 'kom': [], 'noCrowd': [], 'labels': {'finish': 'START · FINISH', 'start': 'START', 'km': '{n} KM'}, 'crowd': [{'fromM': 26, 'toM': 117, 'perM': .5, 'rows': 1, 'flags': .1, 'orange': .1, 'cheer': .85, 'barrier': False, 'name': 'the dam'}], 'barriers': [], 'spray': True, 'paintSeed': 1923, 'paintInks': ['#f4f2ea', '#f2c418'], 'paintLogos': ['heart', 'star', 'bike'], 'paintClean': True, 'paint': [{'fromM': 130, 'toM': 215, 'perKm': 24, 'words': .8}], 'paintWords': ['GO GO GO!', 'ONE MORE LAP', 'DIG DEEP', 'NICE LEGS'],
                     'fanShirts': ['#2f6a8a', '#e08a2e', '#f4f5f0', '#5a7a3a', '#a83a3a', '#3a3f4a']}
    who = lambda m, sd, lat, n, pose='mixed', face='away', along=5, **o: {'atM': m, 'side': sd, 'lat': lat, 'alongM': along, 'count': n, 'pose': pose, 'face': face, **o}
    S['roadsidePeople'] = [who(3245, 'right', [7, 9], 6, 'photo', 'road', 6), who(3440, 'left', [7.5, 10], 6, 'photo', 'around', 6)]; S['visitors'] = {'spots': [{'atM': 90, 'side': 1, 'lateralM': 5, 'radiusM': 10, 'count': 2}, {'atM': 3440, 'side': -1, 'lateralM': 8, 'radiusM': 12, 'count': 2}], 'walking': 0}
    herd = lambda m, sd, lat, kind, n, r=9, **o: {'atM': m, 'side': sd, 'lat': lat, 'kind': kind, 'count': n, 'spreadM': r, 'walk': .1, 'scale': 1.2, **o}
    S['herdSpots'] = [herd(m, sd, l, 'muleDeer', n) for m, sd, l, n in ((1980, 'left', 18, 3), (7000, 'left', 20, 6), (8450, 'left', 19, 5), (11300, 'left', 18, 4), (14350, 'right', 22, 5), (19100, 'left', 15, 3), (24350, 'left', 17, 3))]
    S['life'] = {'kit': 'wildlife', 'name': 'Sierra wildlife', 'ravens': 4, 'eagles': 2, 'deer': [], 'bears': []}
    # a bear and her two cubs in the oak meadow, where the road bends towards them
    put = api['put']; S['place'] += [put('hh_bear', 6640, 'left', 17, rot=35, y=-.05, scale=1.15, keep=True, clearM=2), put('hh_bearcub', 6644, 'left', 14.6, rot=-20, y=-.03, scale=1.15, keep=True, clearM=1), put('hh_bearcubb', 6637, 'left', 14.2, rot=80, y=-.03, scale=1.15, keep=True, clearM=1)]
    S['life']['deer'] = [{'atM': 16000, 'radiusM': 200, 'count': 3, 'lateralM': 90}]
