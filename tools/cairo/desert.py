"""[cairo, 25 Dec 2026] Km 8.9-16.4: the high dunes, a fallen king's head, the Step Pyramid behind its wall, horsemen and a caravan that keep pace, tents and fires, balloons into the sunset."""
import math
import numpy as np
from . import plan as P
from .place import R, beside, ground, put
from .plan import at, find, height, off, way


def apply(S, api):
    m = api['m']; H = S['herdSpots']; people, spot = api['people'], api['spot']
    # ---- tufts and stones along the road's foot, thicker in the hollows; baggage left by the way
    for q in np.arange(P.EDGE + 40, P.MOUTH - 40, 7.5):
        for sd in (-1, 1):
            if R.random() < .5 + .3 * math.sin(q / 170): d = 5.6 + 9 * R.random() ** 2; beside(f'ds_tuft{R.randrange(2)}', q + R.uniform(-3, 3), sd * d, 'road', y='land', scale=R.uniform(.7, 1.5))
    def spotland(k, q, d, f='road', **o): beside(k, q, d, f, y='land', **o)
    # the last palms and the first camp
    e = P.EDGE; spotland('ds_tent', e + 250, -17); spotland('ds_fire', e + 262, -12); spotland('ds_crate', e + 240, -11); spot(e + 285, -15, 'dromedarySaddle', 5, 5); people(e + 258, -11.5, 6, 'sit', 7)
    # the fallen king, half in the sand, where the road first looks at the pyramids
    k = P.VIEW - 330; spotland('ds_king', k, -15, turn=20); spotland('ds_dig', k + 34, -15); people(k + 30, -10.5, 4, 'talk', 9)
    # ---- the Step Pyramid: its niched wall toward the road, the gate, chapels with rounded roofs
    x, y, half, h, ft = P.STEP; wx = x + 205
    for i, yy in enumerate(np.arange(y - 260, y + 262, 12.0)): (abs(yy - (y - 20)) > 13) and put('sq_wall', (wx, yy), (1, 0), y=ft - .3)
    put('sq_gate', (wx + .5, y - 20), (1, 0), y=ft - .3)
    for i, xx in enumerate(np.arange(wx - 7, x - 160, -12.0)): put('sq_wall', (xx, y + 262), (0, 1), y=ft - .3); put('sq_wall', (xx, y - 267), (0, -1), y=ft - .3)
    for j in range(5): put('sq_chapel', (x + 130, y + 60 + 26 * j), (1, 0), y=ft - .2, scale=1.4); put('sq_chapel', (x + 120, y - 90 - 26 * j), (1, 0), y=ft - .2, scale=1.3)
    [put('ds_torch', (wx + 6, y - 20 + d), (1, 0), y=ground((wx + 6, y - 20 + d)), scale=1.4) for d in (-9, 9)]
    q0 = find(wx, y - 20, P.VIEW); people(q0 - 20, 8, 7, 'cheer', 14); spotland('ds_tent', q0 + 60, 18); spotland('ds_fire', q0 + 74, 12)
    # ---- the two companies that keep pace with the rider
    S['stampede'] = [{'fromM': m(P.VIEW + 560), 'toM': m(P.VIEW + 1700), 'side': 'right', 'kind': ['horsemanWhite', 'horsemanBay', 'horsemanBlack', 'horsemanChestnut'], 'count': 22, 'lat': 8.5, 'wideM': 12, 'longM': 42, 'leadM': 20, 'awayM': 150, 'dust': '#d9b48a', 'scale': 1.12, 'stays': True},
                     {'fromM': m(P.STEPM + 330), 'toM': m(P.MOUTH - 760), 'side': 'left', 'kind': ['camelRider', 'camelLoad', 'camelRiderRed', 'camelLoad', 'camelShades', 'camelRider', 'camelLoad', 'camelRiderRed'], 'count': 16, 'lat': 8.0, 'wideM': 4, 'longM': 66, 'fileM': 4.6, 'leadM': 8, 'awayM': 120, 'dust': '#d9b48a', 'scale': 1.15, 'stays': True, 'gait': .30}]
    # a camp under the balloons, one more fire toward the canyon
    c = P.MOUTH - 560; spotland('ds_tent', c, 17); spotland('ds_tent', c + 14, 24, turn=-20); spotland('ds_fire', c + 6, 11.5); spotland('ds_crate', c - 10, 10); spot(c + 40, 16, 'dromedarySaddle', 6, 7); people(c + 6, 10.4, 9, 'sit', 9); people(c + 30, 7.5, 6, 'cheer', 12)
    # ---- the balloons: they rise as the rider comes out from the Step Pyramid, dead ahead and on both hands, against the last light
    PAINT = [['#d8432f', '#f4efe2', '#2f5f9a'], ['#f0b429', '#e8743a'], ['#2f8f8a', '#f4efe2'], ['#7a3f9a', '#f0b429', '#f4efe2'], ['#c8322f', '#f0b429'], ['#3f7fc4', '#f4efe2', '#d8432f'], ['#e85a8a', '#f4efe2'], ['#4a9a5a', '#f0d060']]; B = []
    base = find(1960, -4760); ends = P.MOUTH - 120
    for i in range(34):
        q = base + 60 + (ends - base) * ((i * .618) % 1) ** .9; sd = 1 if (i * 5 // 3) % 2 else -1; far = 34 + 400 * ((i * .414) % 1) ** 1.3; B.append({'atM': m(q), 'side': 'right' if sd > 0 else 'left', 'latM': round(far), 'upM': round(16 + 105 * ((i * .73) % 1)), 'r': round(8.5 + 4 * ((i * .37) % 1), 1), 'paints': PAINT[i % 8], 'swayM': 10})
    S['balloons'] = {'riseM': [m(P.STEPM - 450), m(P.STEPM + 420)], 'glow': .55, 'list': B}
