"""The race, and the lanterns that go up over Mèo Vạc's market as the rider comes in."""
from . import way


def apply(S, api):
    F = way.END - 14; D = S['raceDay']; crowd = lambda a, b, n, per=.4, rows=2, cheer=.88: {'fromM': a, 'toM': b, 'perM': per, 'rows': rows, 'flags': .1, 'orange': .12, 'cheer': cheer, 'name': n}
    D.update(finishM=F, crowd=[crowd(0, 236, 'Đồng Văn', .6, 2, .85), crowd(8020, 8100, 'Mã Pí Lèng'), crowd(F - 330, way.END, 'Mèo Vạc', 1.2, 2, .96)], barriers=[{'fromM': 0, 'toM': 240}, {'fromM': F - 380, 'toM': way.END}], paint=[{**q, 'fromM': a, 'toM': b} for q, (a, b) in zip(D['paint'], ((0, 200), (7980, 8090), (F - 300, F)))], kmToGo=[10, 5, 3, 2], ownLook=True)
    S['noGantryM'] = [10850, 11050]
    S['boards'] = [q for q in S['boards'] if q['atM'] < 200] + [{'atM': 8330, 'kind': 'town', 'style': None, 'title': 'Mã Pí Lèng', 'lines': [], 'front': True}, {'atM': 20416, 'kind': 'town', 'style': None, 'title': 'Mèo Vạc', 'lines': [], 'front': True}]
    for q in S['boards']: q['front'] = True
    S['paving'] = [{'fromM': 0, 'toM': 735, 'reachM': 9.5, 'color': '#97948a', 'pattern': 'slab', 'town': False}, {'fromM': 20425, 'toM': round(way.END) + 40, 'reachM': 12, 'color': '#a09c92', 'pattern': 'slab', 'town': False}]
    A = [(21330, -26, 16), (21420, 26, 16), (21500, -26, 18), (21580, 26, 18), (way.END + 24, 0, 22)]
    S['skyLanterns'] = {'fromM': 20980, 'toM': way.END + 80, 'areas': [{'lat': way.at(m, l)[0], 'lon': way.at(m, l)[1], 'r': r} for m, l, r in A], 'y': round(way.ele(21500), 1) + 3, 'count': 900, 'highM': 150, 'mps': 2.6, 'size': 1.7, 'wind': [-.5, .7], 'colors': ['#e8452a', '#f2a02c', '#f6c84a', '#e0602c', '#f08a7a']}
