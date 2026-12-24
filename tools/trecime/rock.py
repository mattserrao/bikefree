"""Km 5.4–7.6: bare rock. Needles and fallen blocks of the towers' own stone, a gun gallery of 1915, chamois, climbers; then the towers open all at once, tents and fans, the hut, a chapel, the finish."""
from trecime.lake import people


def apply(S, api):
    put, END, FIN, race = api['put'], api['END'], api['FIN'], api['race']; P = S['place']
    P += [put(a, m, sd, l, clearM=c, rot=r, scale=s) for a, m, sd, l, c, r, s in (
        ('tc_guglia', 5440, 'right', 24, 9, 0, .62), ('tc_galleria', 5735, 'left', 13, 9, 0, 1.), ('tc_gugliab', 5905, 'left', 24, 7, 20, .75), 
        ('tc_gugliac', 6075, 'right', 26, 9, 0, .7), ('tc_galleria', 6262, 'left', 13, 9, 0, 1.), ('tc_scalatori', 6520, 'right', 19, 8, 0, 1.), ('tc_guglia', 6668, 'left', 34, 9, 30, .66), 
        ('tc_tende', 6840, 'left', 17, 9, 0, 1.), ('tc_segnavia', 6905, 'right', 5.8, 1, 0, 1.), ('tc_tende', 7050, 'right', 22, 9, 10, 1.), ('tc_tende', 7230, 'left', 19, 9, -10, 1.), ('tc_cappella', 7330, 'right', 21, 7, 0, 1.15), )]
    P += [put('it_rifugio', 7445, 'left', 32, clearM=20, unlessBuilt=0, keep=True), put('tc_segnavia', 7486, 'right', 7, clearM=1), put('it_tavolini', 7432, 'left', 13, clearM=4, unlessBuilt=0)]
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': 'chamois', 'count': n, 'spreadM': w, 'walk': .05} for m, sd, l, n, w in ((5800, 'left', 21, 4, 6), (6350, 'left', 24, 5, 8), (6890, 'right', 40, 4, 9))]
    people(S, (5640, 'right', [5.4, 7], 6, 4, 'cheer', 'road', 0), (6190, 'right', [5.4, 7], 6, 5, 'cheer', 'road', .1), (6840, 'left', [11, 15], 8, 6, 'talk', 'around', 0), (7330, 'right', [13, 16], 4, 4, 'mixed', 'around', 0), (7440, 'left', [11, 15], 9, 9, 'mixed', 'around', .1))
    C = S['raceDay']; S['raceDay'] = {**C, 'crowd': [{**C['crowd'][-1], 'fromM': 6794, 'toM': 7120, 'perM': .55, 'rows': 2, 'name': 'Sotto le Cime'}, {**C['crowd'][-1], 'fromM': 7124, 'toM': END, 'perM': 1.2, 'rows': 3}], 'barriers': [{'fromM': 7121, 'toM': END}], 'paint': [{'fromM': 6780, 'toM': 7480, 'perKm': 26, 'words': .85}, {'fromM': 4180, 'toM': 4300, 'perKm': 20, 'words': .8}]}
    S['finishView'] = {**S['finishView'], 'bearingDeg': 40, 'side': 'right', 'pushM': -22, 'liftM': 9, 'pitchDeg': 13, 'viewDeg': 96}
    S['roadStub'] = {'lengthM': 24, 'markings': 'none'}
