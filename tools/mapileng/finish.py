"""The race, and the lanterns that go up over Mèo Vạc's market as the rider comes in."""
from . import way


def apply(S, api):
    F = way.END - 14; D = S['raceDay']; crowd = lambda a, b, n, per=.4, rows=2, cheer=.88: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .1, 'orange': .12, 'cheer': cheer, 'name': n}
    D.update(finishM=F, crowd=[crowd(0, 236, 'Đồng Văn', .6, 2, .85), crowd(8020, 8100, 'Mã Pí Lèng'), crowd(F - 330, way.END, 'Mèo Vạc', 1.2, 2, .96)], barriers=[{'fromM': 0, 'toM': 240}, {'fromM': F - 380, 'toM': way.END}], paint=[{**q, 'fromM': a, 'toM': b} for q, (a, b) in zip(D['paint'], ((0, 200), (7980, 8090), (F - 300, F)))], kmToGo=[10, 5, 3, 2], ownLook=True)
    S['noGantryM'] = [10850, 11050]
    S['boards'] = [q for q in S['boards'] if q['atM'] < 200] + [{'atM': 8330, 'kind': 'town', 'style': None, 'title': 'Mã Pí Lèng', 'lines': [], 'front': True}, {'atM': 20416, 'kind': 'town', 'style': None, 'title': 'Mèo Vạc', 'lines': [], 'front': True}]
    for q in S['boards']: q['front'] = True
    S['paving'] = [{'fromM': 0, 'toM': 735, 'reachM': 9.5, 'color': '#97948a', 'pattern': 'slab', 'town': False}, {'fromM': 20425, 'toM': round(way.END) + 40, 'reachM': 12, 'color': '#a09c92', 'pattern': 'slab', 'town': False}]
    A = [(21330, -26, 16), (21420, 26, 16), (21500, -26, 18), (21580, 26, 18), (way.END + 40, -30, 14), (way.END + 40, 30, 14)]
    S['skyLanterns'] = {'fromM': 20980, 'toM': way.END + 80, 'areas': [{'x': round(way.plan(m, l)[0], 1), 'z': round(way.plan(m, l)[1], 1), 'r': r} for m, l, r in A[:4]] + [{'x': round(way.X[-3] + way.FX[-3] * 40 - way.FZ[-3] * l, 1), 'z': round(way.Z[-3] + way.FZ[-3] * 40 + way.FX[-3] * l, 1), 'r': r} for _, l, r in A[4:]], 'y': round(way.ele(21500), 1) + 3, 'count': 1700, 'highM': 150, 'mps': 2.6, 'size': 1.7, 'wind': [-.5, .7], 'colors': ['#e8452a', '#f2a02c', '#f6c84a', '#e0602c', '#f08a7a']}
    S['finishView'] = {**S['finishView'], 'bearingDeg': round((way.head(way.END - 2) + 180) % 360), 'side': 'left', 'coastM': 12, 'pushM': -17, 'liftM': 10, 'pitchDeg': 5, 'arcM': 7, 'arcUpM': 4, 'swingS': 6, 'holdS': 5}      # (back up the street: the lanterns over the market's roofs, the valley he came down)
