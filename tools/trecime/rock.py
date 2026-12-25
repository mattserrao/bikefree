"""Km 5.4–7.6: bare rock. Needles and fallen blocks of the towers' own stone, a gun gallery of 1915, chamois, climbers; then the towers open all at once, tents and fans, the hut, a chapel, the finish."""
from trecime import way
from trecime.lake import people


def apply(S, api):
    put, END, FIN, race = api['put'], api['END'], api['FIN'], api['race']; P = S['place']; W = way()
    P += [put(a, m, sd, l, clearM=c, rot=r, scale=s) for a, m, sd, l, c, r, s in (
        
        
        ('tc_segnavia', 6905, 'right', 5.8, 1, 0, 1.), )]
    P += [put('tc_galleria', m, 'left', 10.8, clearM=9, yAbs=round(W.ele(m) - .15, 2), keep=True) for m in (5735, 6262)] + [put('tc_striscione', 7402, 'left', 20, clearM=4, unlessBuilt=0, keep=True), put('tc_legna', 7424, 'left', 17, clearM=3, facing='along', rot=90)]
    P += [put('tc_corde', 6408, 'left', 8.4, clearM=2)]; people(S, (6410, 'left', [7.6, 9.6], 4, 4, 'talk', 'around', 0))
    P += [put(a, m + dm, sd, l + dl, clearM=3, rot=(m + dm * 17) % 60 - 30) for m, sd, l in ((6840, 'left', 17),) for a, dm, dl in (('tc_tenda', -6, 0), ('tc_tendab', 0, 3.4), ('tc_tendac', 6, .5), ('tc_tendab', 11, 4))]
    # before the towers, in the last picture: the chapel with its candles, tents, a flock
    P += [put('tc_cappella', 7556, 'right', 58, clearM=7, scale=1.25, rot=-24, unlessBuilt=0, keep=True)] + [put(a, m, 'right', l, clearM=3, rot=r, unlessBuilt=0) for a, m, l, r in (('tc_tenda', 7516, 44, 20), ('tc_tendab', 7508, 52, -30), ('tc_tendac', 7522, 56, 60), ('tc_tendab', 7497, 60, 10), ('tc_segnavia', 7543, 36, 0), ('tc_tenda', 7490, 72, 40))]
    S['herdSpots'].append({'atM': 7530, 'side': 'right', 'lat': 92, 'kind': 'sheep', 'count': 24, 'spreadM': 16, 'walk': .05}); people(S, (7550, 'right', [46, 52], 6, 5, 'talk', 'around', 0), (7514, 'right', [40, 50], 9, 6, 'mixed', 'around', 0))
    P += [put('it_rifugio', 7445, 'left', 32, clearM=20, unlessBuilt=0, keep=True), put('tc_segnavia', 7486, 'right', 7, clearM=1), put('it_tavolini', 7432, 'left', 13, clearM=4, unlessBuilt=0)]
    S['herdSpots'] += [{'atM': m, 'side': sd, 'lat': l, 'kind': 'chamois', 'count': n, 'spreadM': w, 'walk': .05} for m, sd, l, n, w in ((5800, 'left', 30, 4, 6), (6470, 'left', 26, 5, 7), (6890, 'right', 46, 4, 8))]
    people(S, (5640, 'right', [5.4, 7], 6, 4, 'cheer', 'road', 0), (6190, 'right', [5.4, 7], 6, 5, 'cheer', 'road', .1), (6840, 'left', [11, 15], 8, 6, 'talk', 'around', 0), (7440, 'left', [11, 15], 9, 9, 'mixed', 'around', .1))
    C = S['raceDay']; S['raceDay'] = {**{k: v for k, v in C.items() if k != 'startM'}, 'tentSide': 'left', 'flammeRouge': False, 'crowd': [{**C['crowd'][-1], 'fromM': 6794, 'toM': 7120, 'perM': .55, 'rows': 2, 'name': 'Sotto le Cime'}, {**C['crowd'][-1], 'fromM': 7124, 'toM': END, 'perM': 1.2, 'rows': 3}], 'barriers': [{'fromM': 7121, 'toM': END}], 'paint': [{'fromM': 6780, 'toM': 7480, 'perKm': 26, 'words': .85}, {'fromM': 4180, 'toM': 4300, 'perKm': 20, 'words': .8}]}
    S['finishView'] = {**S['finishView'], 'bearingDeg': 40, 'side': 'right', 'pushM': -26, 'liftM': 7, 'pitchDeg': 9, 'viewDeg': 100}
    S['roadStub'] = {'lengthM': 24, 'markings': 'none'}
