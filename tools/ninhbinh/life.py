"""Crowds, birds, boards, the camera's turns and the finish."""
from . import plan, way as W


def apply(S, api):
    m = W.m; END = api['END']; FIN = api['FIN']; D = S['raceDay']; H = m(plan.HOA); T = m(plan.TOP); crowd = lambda a, b, n, per=.4, rows=2, cheer=.88: {'fromM': round(a), 'toM': round(b), 'perM': per, 'rows': rows, 'flags': .1, 'orange': .05, 'cheer': cheer, 'name': n}
    D.update(finishM=round(FIN), crowd=[crowd(0, 194, 'Tam Cốc', .5, 1, .85), crowd(H - 61, H + 61, 'Hoa Lư', .8, 2), crowd(T - 62, T + 60, 'Núi Rồng', .8, 1), crowd(m(plan.OUTLET) + 25, END, 'Tam Cốc', 1.0, 2, .96)], barriers=[{'fromM': 0, 'toM': 196}, {'fromM': round(m(plan.OUTLET) + 24), 'toM': END}], paint=[{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b in ((0, 190), (round(T - 200), round(T)), (round(FIN - 140), round(FIN)))], kmToGo=[10, 5, 3, 2], ownLook=True)
    D['floors'] = [[0, round(m(460)), s, .08] for s in (-1, 1)] + [[round(m(plan.END - 64)), END, s, .08] for s in (-1, 1)]
    S['noGantryM'] = [m(plan.CAVE[0] - 300), m(plan.CAVE[1] + 200)]
    for q in S['boards']: q['front'] = True
    S['boards'] = [q for q in S['boards'] if q['kind'] != 'col'] + [{'atM': round(T - 30), 'kind': 'town', 'style': None, 'title': 'Núi Rồng', 'lines': [], 'front': True}]
    S['life'].update(birds={'low': 'gull', 'high': 'gull'}, ravens=5, eagles=0, cows=[]); S['life'].pop('smallBirds', None)
    white = dict(span=1.65, body='#f6f4ec', back='#ffffff', wing='#f2f0e8'); a, b = plan.CAVE
    # (one flock at a time within 700 m, and on dry land: the lakes' beds lie under the water)
    S['groundFlocks'] = [{'atM': round(m(p), 1), 'side': s, 'lat': l, 'count': n, 'spreadM': w, 'riseM': up, **white} for p, s, l, n, w, up in ((b + 92, 'right', 20, 110, 24, 125), (1262, 'right', 15, 18, 8, 60), (2480, 'left', 14, 16, 8, 60), (10480, 'right', 15, 22, 9, 64), (12720, 'right', 15, 20, 9, 60), (21230, 'left', 14, 24, 9, 60))]
    S['paving'] = [{'fromM': round(H - 66), 'toM': round(H + 66), 'reachM': 24, 'color': '#a8694c', 'pattern': 'slab', 'town': False, 'cellM': 3}, {'fromM': round(m(7566)), 'toM': round(m(7776)), 'reachM': 13, 'color': '#b09a78', 'pattern': 'plain', 'town': False, 'mesh': False}] + [{'fromM': round(m(b) - 25), 'toM': round(m(b) + 25), 'reachM': 4.9, 'color': '#9a9484', 'pattern': 'plain', 'town': False, 'mesh': False} for b in (plan.SWAP, plan.OUTLET)]      # (no grass on the bridges)
    # (the finish looks out over the landing: boats, water, towers in the sun)
    S['finishView'] = {**S['finishView'], 'bearingDeg': 262, 'side': 'left', 'coastM': 12, 'pushM': -7, 'liftM': 4.6, 'pitchDeg': 1, 'arcM': 7, 'arcUpM': 4}
    S['sights'] = [q for q in S['sights']]
