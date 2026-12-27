"""Cueña les Cabres, 23.5 %: a single lane, no barriers, people to the tar's edge on the hill's side and as deep as the ledge allows on the other; fans who run along and part before the wheel; blue and yellow smoke; then the camera goes out over the edge and shows the road just climbed."""
from . import plan as P, way as W
from .base import adder, people
BLUE, GOLD = '#2468b4', '#f4c81c'; TOPS = ['#2468b4', '#f4c81c', '#2468b4', '#f4f1e6', '#ffd84a', '#3d86d2', '#e2483a']


def crowd(S, a, b, per, rows=2, **o): S['raceDay']['crowd'].append({'fromM': round(a), 'toM': round(b), 'perM': per, 'rows': rows, 'cheer': .95, 'barrier': False, 'lat': [3.2, 3.2], **o})


def apply(S, api):
    it = adder(S); a, b = P.CUENA; R = S['raceDay']; R['crowd'] = []; R['barriers'] = []; R['bankM'] = 1.6
    crowd(S, a - 60, a + 8, 1.0, 2, tops=TOPS, name='Cueña les Cabres'); crowd(S, a + 10, P.LOOK[0] + 16, 2.0, 3, tops=TOPS, name='Cueña les Cabres'); crowd(S, P.LOOK[0] + 18, P.LOOK[1] - 8, 2.4, 3, sides='right', tops=TOPS, name='Cueña les Cabres'); crowd(S, P.LOOK[1] - 6, b - 46, 2.0, 3, tops=TOPS, name='Cueña les Cabres'); crowd(S, b - 44, b + 4, 1.0, 2, sides='right', tops=TOPS)
    S['fanRun'] = [{'fromM': a + 6 + 96 * i, 'toM': a + 116 + 96 * i, 'count': 12, 'tops': TOPS, 'lat': 2.1} for i in range(4)]
    S['fanSmoke'] = [{'atM': a + d, 'right': r, 'color': c, 'highM': 11, 'wideM': 6.5, 'puffs': 40, 'farM': 1500} for d, r, c in ((26, 6.5, BLUE), (70, 7, GOLD), (118, 6.8, BLUE), (172, 7.2, GOLD), (236, 6.8, BLUE), (292, 7, GOLD), (350, 6.8, BLUE), (46, -5.4, GOLD), (300, -5.2, BLUE))]
    S['fanSmoke'] += [{'atM': a + 14 + 44 * i, 'right': 7, 'color': (BLUE, GOLD)[i % 2], 'highM': 60, 'wideM': 24, 'puffs': 26, 'onM': [8560 + 26 * i, 10180], 'farM': 2600} for i in range(9)]      # (lit one after the other as he comes out of the cloud: the ramp stands in the club's colours up there)
    for i, (m, sd, l) in enumerate(((a + 34, 'right', 8), (a + 84, 'right', 8.5), (a + 140, 'right', 8), (a + 196, 'right', 8.6), (a + 250, 'right', 8), (a + 306, 'right', 8.6), (a + 362, 'right', 8), (a + 20, 'left', 5.2), (a + 62, 'left', 5.2), (b - 90, 'left', 5.2), (b - 60, 'left', 5.4))): it(f'an_bandera{(0, 0, 1, 0, 2)[i % 5]}', m, sd, l, face='along', rot=(i * 23) % 40 - 20)
    it('an_sabana', a - 16, 'left', 6.2); it('an_sabana', b - 24, 'right', 6.4)
    S['raceDay']['noCrowd'] = (S['raceDay'].get('noCrowd') or []) + [{'fromM': 10378, 'toM': 10394}]; S['raceDay']['paint'] = [{'fromM': a - 40, 'toM': b, 'perKm': 32, 'words': .9}, {'fromM': 9600, 'toM': 9760, 'perKm': 30, 'words': .8}, {'fromM': 11060, 'toM': 11240, 'perKm': 24, 'words': .8}, {'fromM': 6960, 'toM': 7160, 'perKm': 24, 'words': .8}, {'fromM': 12960, 'toM': round(W.END), 'perKm': 40, 'words': .8}]
