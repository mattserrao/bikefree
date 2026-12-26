"""Crowds, birds, boards, the camera's turns and the finish."""
from . import plan, way as W


def apply(S, api):
    m = W.m; END = api['END']; FIN = api['FIN']; D = S['raceDay']; H = m(plan.HOA); T = m(plan.TOP); crowd = lambda a, b, n, per=.4, rows=2, cheer=.88: {'fromM': round(a), 'toM': round(b), 'perM': per, 'rows': rows, 'flags': .1, 'orange': .05, 'cheer': cheer, 'name': n}
    D.update(finishM=round(FIN), crowd=[crowd(0, 194, 'Tam Cốc', .5, 1, .85), crowd(H - 61, H + 61, 'Hoa Lư', .8, 2), crowd(T - 62, T + 60, 'Núi Rồng', .8, 1), crowd(FIN - 140, END, 'Tam Cốc', 1.0, 2, .96)], barriers=[{'fromM': 0, 'toM': 196}, {'fromM': round(FIN - 150), 'toM': END}], paint=[{'fromM': a, 'toM': b, 'perKm': 28, 'words': .85} for a, b in ((0, 190), (round(T - 200), round(T)), (round(FIN - 140), round(FIN)))], kmToGo=[10, 5, 3, 2], ownLook=True)
    D['floors'] = [[0, round(m(460)), s, .08] for s in (-1, 1)] + [[round(m(plan.END - 64)), END, s, .08] for s in (-1, 1)]
    S['noGantryM'] = [m(plan.CAVE[0] - 300), m(plan.CAVE[1] + 200)]
    for q in S['boards']: q['front'] = True
    S['boards'] = [q for q in S['boards'] if q['kind'] != 'col'] + [{'atM': round(T - 30), 'kind': 'town', 'style': None, 'title': 'Núi Rồng', 'lines': [], 'front': True}]
    S['life'].update(birds={'low': 'gull', 'high': 'gull'}, ravens=5, eagles=0, cows=[]); S['life'].pop('smallBirds', None)
    white = dict(span=1.15, body='#f6f4ec', back='#ffffff', wing='#f2f0e8'); a, b = plan.CAVE
    S['groundFlocks'] = [{'atM': round(m(b + 62), 1), 'side': 'left', 'lat': 24, 'count': 46, 'spreadM': 20, 'riseM': 74, **white}, {'atM': round(m(b + 84), 1), 'side': 'right', 'lat': 20, 'count': 40, 'spreadM': 18, 'riseM': 88, **white}] + [{'atM': round(m(p), 1), 'side': s, 'lat': l, 'count': n, 'spreadM': 9, 'riseM': 60, **white} for p, s, l, n in ((1262, 'right', 16, 16), (3380, 'left', 16, 18), (4960, 'left', 18, 20), (9560, 'right', 18, 16), (13620, 'right', 13, 14), (21230, 'left', 14, 18))]
    S['paving'] = [{'fromM': round(H - 66), 'toM': round(H + 66), 'reachM': 24, 'color': '#a8694c', 'pattern': 'slab', 'town': False, 'cellM': 3}, {'fromM': round(m(7566)), 'toM': round(m(7776)), 'reachM': 13, 'color': '#b09a78', 'pattern': 'plain', 'town': False, 'mesh': False}]
    # (the finish looks out over the landing: boats, water, towers in the sun)
    S['finishView'] = {**S['finishView'], 'bearingDeg': 262, 'side': 'left', 'coastM': 12, 'pushM': -7, 'liftM': 4.6, 'pitchDeg': 1, 'arcM': 7, 'arcUpM': 4}
    S['sights'] = [q for q in S['sights']]
