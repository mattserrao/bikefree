"""The top: the tower a quarter larger than life on its own spot, the camera turned to it, the Mistral at the Col des Tempêtes."""
LAT, LON = 44.17394, 5.27848


def apply(S, api):
    P = S['place']; END, FIN, TEMPETES = api['END'], api['FIN'], api['TEMPETES']
    P[:] = [q for q in P if q['asset'] != 'fr_observatoire'] + [api['pinned']('vx_tower', LAT, LON, 170, clearM=120, boxM=[60, 30])]
    S['raceDay']['paint'] += [{'fromM': 16700, 'toM': 20420, 'perKm': 7, 'words': .8}, {'fromM': 13300, 'toM': 14780, 'perKm': 6, 'words': .8}]      # names and hearts on the last ten kilometres, as after any race day
    S['cloudShreds'] = {'fromM': 20400, 'toM': 20600, 'windDeg': 160, 'mps': 15, 'count': 90, 'sizeM': [12, 34], 'highM': [.5, 26], 'acrossM': 250}
    P += [api['pinned']('vx_chapel', 44.173640, 5.279045, 237, clearM=9, y=1.5)]      # (the summit's chapel on its terrace: what the rider looks at over the line)
    for c in S['raceDay']['crowd']:
        if c.get('name') == 'Chalet Reynard': c['perM'] = .58      # (the heaviest picture of the ride: a sixth fewer people)
    S['raceDay']['barriers'] = [{'fromM': 0, 'toM': 260}, {'fromM': 21080, 'toM': END}]
    # (the camera's turns to the tower: tools/sights/glances.json)
