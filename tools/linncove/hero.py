"""The viaduct: one long concrete curve on tall piers over two ravines (tools/linncove/ground.py cuts them), seen far (km 19.4), near (km 21.0-21.7) and ridden (km 22.9-23.3); its smaller sisters before it."""
from . import LINN, CREEK, RIDGE


def piers(a, b, n): return [round(a + (b - a) * (k + .5) / n) for k in range(n)]


def apply(S, api):
    B = S['bridges']
    for q in B:
        if q['fromM'] == LINN[0]: q.update(name='Linn Cove Viaduct', style='haunch', piers=piers(*LINN, 8), girder={'midM': 4.4, 'pierM': 7.4, 'wideM': 11.6, 'footM': 6.0, 'color': '#d0c8ba'})
        elif q['fromM'] >= 20000: n = max(2, round((q['toM'] - q['fromM']) / 48)); q.update(style='haunch', piers=piers(q['fromM'], q['toM'], n), girder={'midM': 1.9, 'pierM': 3.0, 'wideM': 10.4, 'footM': 4.6, 'color': '#6f6a5e'})
    S['bridgeColors'] = {'structure': '#5f5d58', 'rail': '#8f8a82'}
    # the trees stand back wherever the viaduct or the mountain is to be seen
    S['viewLanes'] += [{'fromM': 22860, 'toM': 23060, 'widthM': 34}, {'fromM': 23060, 'toM': 23200, 'widthM': 44}, {'fromM': 23200, 'toM': 23330, 'widthM': 62}, {'fromM': 19300, 'toM': 19860, 'widthM': 60}, {'fromM': 20960, 'toM': 21800, 'widthM': 60}]
    # the finish looks back at it: out over the slope, 22 m up, the whole curve and the mountain behind
    S['finishView'].update(coastM=30, side='left', turnDeg=30, bearingDeg=24, pushM=34, liftM=22, pitchDeg=-7, arcM=16, arcUpM=6, swingS=5, holdS=6)
