"""The top: the tower a quarter larger than life on its own spot, the camera turned to it, the Mistral at the Col des Tempêtes."""
LAT, LON = 44.17394, 5.27848


def apply(S, api):
    P = S['place']; END, FIN, TEMPETES = api['END'], api['FIN'], api['TEMPETES']
    P[:] = [q for q in P if q['asset'] != 'fr_observatoire'] + [api['pinned']('vx_tower', LAT, LON, 170, clearM=120, boxM=[60, 30])]
    S['cloudShreds'] = {'fromM': 20430, 'toM': 20720, 'windDeg': 160, 'mps': 15, 'count': 90, 'sizeM': [12, 34], 'highM': [.5, 26], 'acrossM': 250}
    # (the camera's turns to the tower: tools/sights/glances.json)
