"""Logan Pass (20 to 21.6 km): a green saddle among snowfields under Clements and Reynolds; the stone visitor centre, cars that are cars, the last of the big drift beside the road."""
from . import PASS, OBERLIN, EAST, SIYEH, way as W
from .west import lane, board, loose, rel, KEEP


def apply(S, api):
    put, R, MT = api['put'], api['R'], api['MT']; P = S['place']
    P += [put('gs_visitor', PASS - 6, 'right', 40, clearM=16, **KEEP), put('gs_panel', PASS + 14, 'right', 8.4, clearM=1.5, **KEEP), put('gs_panel', PASS + 20, 'right', 9.2, rot=-20, clearM=1.5, **KEEP)]
    S['lookouts'] += [{'atM': PASS - 62, 'side': 'right', 'widthM': 15, 'lengthM': 64, 'style': 'asphalt'}]
    P += [{**q, 'keep': True} for q in MT.parked(R, [(PASS - 62 + d, 'right') for d in (-24, -17.5, -11, -4.5, 8.5, 15, 21.5)], lat=11.2)] + [put('gs_coach', PASS - 58, 'right', 17.4, facing='along', rot=0, clearM=2, **KEEP), put('gs_coach', PASS - 48, 'right', 17.4, facing='along', rot=0, clearM=2, **KEEP)]
    # old snow, lying where it drifts: in the hollows, against the bank, up the meadow
    for k, (m, sd, l, a, s) in enumerate(((20190, 'left', 15, 'c', 1.0), (20236, 'left', 30, 'b', 1.0), (20296, 'right', 19, 'a', .9), (20330, 'left', 24, 'a', 1.1), (20392, 'right', 32, 'b', 1.1), (20424, 'left', 14, 'c', 1.1), (20470, 'left', 34, 'b', 1.2), (20500, 'right', 17, 'a', .9), (20530, 'left', 18, 'a', 1.0), (20668, 'left', 17, 'b', .9), (20700, 'left', 40, 'b', 1.3), (20716, 'right', 20, 'a', 1.0), (20760, 'left', 20, 'c', 1.2), (20806, 'left', 34, 'a', 1.3), (20850, 'left', 15, 'b', .8), (20090, 'left', 13, 'c', .7), (20350, 'right', 56, 'b', 1.4), (20450, 'right', 62, 'a', 1.6), (20620, 'left', 62, 'b', 1.6), (20740, 'left', 66, 'a', 1.7))): P.append(put(f'gs_snow{a}', m, sd, l, facing='along', rot=[80, 100, 70, 110][k % 4], scale=s, y=-.12, lean=True, clearM=1, **KEEP))
    # the big drift: the last of the winter's snow stands beside the first bends down the sunny side, cut through by the ploughs
    drift = [(20250, 0), (20300, 7), (20360, 11), (20400, 6), (20430, 3), (20470, 8), (20520, 5), (20560, 0), (20650, 0), (20680, 7), (20740, 9), (20790, 4), (20840, 9), (20900, 21), (20960, 34), (21040, 46), (21120, 49), (21190, 41), (21250, 27), (21310, 12), (21350, 0)]; at = lambda m: next((a[1] + (b[1] - a[1]) * (m - a[0]) / (b[0] - a[0]) for a, b in zip(drift, drift[1:]) if a[0] <= m <= b[0]), 0)
    left = [round(at(20240 + 10 * k)) for k in range(114)]; S['mountainRoad']['snowWalls'] = {'fromM': 20240, 'stepM': 10, 'left': left, 'right': [max(0, v) for v in [0, 0, 0, 3, 6, 8, 6, 3, 0, 0, 0, 0, 4, 7, 8, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0] + [0] * (len(left) - 27)], 'latM': 5.4, 'backM': 13, 'ragsToM': 20800, 'seed': 5}
    for k, (m, sd, l, a, s) in enumerate(((20210, 'right', 11, 'gs_stoneb', 1.2), (20270, 'left', 12, 'gs_stonea', 1.4), (20360, 'left', 11, 'gs_stonec', .9), (20410, 'right', 13, 'gs_stonea', 1.6), (20480, 'right', 26, 'gs_stonec', 1.3), (20570, 'left', 12, 'gs_stoneb', 1.5), (20690, 'right', 12, 'gs_stonec', .8), (20780, 'left', 11, 'gs_stonea', 1.3), (20900, 'left', 10, 'gs_stoneb', 1.4))): P.append(put(a, m, sd, l, rot=k * 61 % 180 - 90, scale=s, y=-.2, clearM=2, **KEEP))
    S['viewLanes'] += [lane(20150, 21150, 120)]; FIR = ('subfir0', 'subfir1')
    S['treeRows'] += [loose(20160, 20900, 26, 70, 46, FIR, .2, 'left', scale=.42), loose(20160, 20480, 30, 70, 50, FIR, .2, 'right', scale=.42), loose(21760, 22700, 8.6, 20, 34, FIR, .2, 'right', scale=.75), loose(21760, 22700, 20, 40, 40, FIR, .2, 'left', scale=.7)]
    S['boards'] += [board(PASS - 34, 'col', 'Logan Pass', alt=2025, side='left'), board(EAST[0] - 130, 'info', 'East Side Tunnel'), board(SIYEH - 90, 'info', 'Siyeh Bend')]
