"""Race day: crowds only where people live or look, on level ground; walkers and talkers, boards, the finish view out over the sea to the cliffs of Teno."""
CROWD = {'perM': .5, 'rows': 2, 'flags': .1, 'orange': .12, 'cheer': .88}


def apply(S, api):
    FIN, END = api['FIN'], api['END']; c = lambda a, b, name, **o: {'fromM': a, 'toM': b, **CROWD, 'name': name, **o}
    # (stretches 2 m longer than a multiple of 6)
    S['raceDay']['crowd'] = [c(0, 182, 'Santiago del Teide'), c(1370, 1490, 'Cherfe', perM=.6), c(5052, 5172, 'Masca', perM=.6), c(12950, 13030, 'Las Portelas', perM=.55), c(13084, 13200, 'Las Portelas', perM=.55), c(15960, 16080, 'El Palmar', perM=.35), c(21470, 21650, 'Buenavista', perM=.6), c(FIN - 170, END, 'Finish', perM=1.2, rows=3, sides='left')]
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 182}, {'fromM': 1370, 'toM': 1490}, {'fromM': 21470, 'toM': 21650}, {'fromM': FIN - 180, 'toM': END, 'sides': 'left'}]; S['raceDay']['bankM'] = 1.2
    S['raceDay']['floors'] = S.pop('_floors')      # (they stand on the pavements, not on the ground under them)
    for b in S['boards']: b['front'] = True
    P = lambda m, sd, l, n, a, p, f: {'atM': m, 'side': sd, 'lat': l, 'count': n, 'alongM': a, 'pose': p, 'face': f}
    S['roadsidePeople'] += [P(13056, 'right', 13, 9, 18, 'talk', 'around'), P(16108, 'right', 12, 12, 16, 'talk', 'around'), P(16124, 'right', 17, 12, 18, 'talk', 'around'), P(16112, 'right', 25, 8, 14, 'talk', 'around'), P(21440, 'right', 16, 14, 34, 'talk', 'around'), P(12500, 'left', 6, 4, 9, 'cheer', 'road'), P(12580, 'right', 6, 4, 9, 'cheer', 'road'), P(5926, 'right', 6.2, 4, 8, 'cheer', 'road'), P(23240, 'right', 9, 4, 12, 'talk', 'around'), P(23348, 'right', 9.5, 6, 8, 'talk', 'around'), P(22336, 'left', 8.2, 4, 7, 'talk', 'away'), P(21220, 'left', 6, 4, 9, 'cheer', 'road'), P(21900, 'right', 6, 4, 9, 'cheer', 'road')]
    # each on the floor that is there: flags beside a street, a square, a look-out
    for q in S['roadsidePeople']:
        if any(a <= q['atM'] <= b and (q['side'] == 'right') == (s > 0) for a, b, s, *_ in S['raceDay']['floors']): q['roadYM'] = .145 if q['lat'] < 8.2 else .02
    S['raceDay']['tentSide'] = 'left'; S['company'] = 5
    S['finishView'] = {'coastM': 26, 'brakeMps2': 2.8, 'lane': .3, 'side': 'right', 'swingS': 6, 'holdS': 13, 'arcM': 6, 'arcUpM': 3, 'liftM': 7, 'pushM': -4, 'pitchDeg': 3, 'summaryDelayS': 19, 'bearingDeg': 266}
