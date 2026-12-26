"""Bend 7: everything in orange. The church above it, flags as big as house fronts, a brass band, smoke, and people who run beside the rider and part before his wheel."""
from . import plan, way
from .base import adder, people, slope
SEVEN = plan.AT[7]; TOPS = ['#ff7a0c', '#ff8420', '#f86a04', '#ff9430', '#ff7a0c', '#f4f0e6', '#ff7208']


def apply(S, api):
    it = adder(S); A, B = plan.ORANGE; R = S['raceDay']; up = way.uphill(SEVEN - 90)
    slope(S, 7, A, SEVEN - 30, 2.0, 4, barrier=False, tops=TOPS, orange=.85, name='Bend 7'); slope(S, 7, SEVEN - 28, SEVEN + 60, 1.8, 4, barrier=False, tops=TOPS, orange=.85, name='Bend 7'); slope(S, 7, SEVEN + 62, B, 1.4, 4, barrier=False, tops=TOPS, orange=.85, name='Bend 7'); slope(S, 7, A - 90, A - 6, .9, 2, barrier=False, tops=TOPS + ['#2563eb', '#f3f1ea']); slope(S, 7, B + 6, B + 80, .8, 2, barrier=False, tops=TOPS + ['#2563eb', '#f3f1ea'])
    R['noCrowd'].append({'fromM': SEVEN + plan.STONES[7][1] - 14, 'toM': SEVEN + plan.STONES[7][1] + 3})
    la, lo = way.at(SEVEN - 62, plan.sign('left') * 34); T = S['roadKit']['items']; T.append({'asset': 'ah_eglise', 'atM': SEVEN, 'll': [la, lo], 'yaw': round(-(way.head(SEVEN - 62) + 200), 1), 'scale': 1.15})
    for m, sd, l, k in ((A + 18, 'right', 11, 1), (A + 60, 'left', 12, 2), (A + 104, 'right', 12, 1), (SEVEN - 46, 'left', 13, 1), (SEVEN + 20, 'right', 19, 2), (SEVEN - 24, 'right', 19, 1), (SEVEN + 62, 'left', 13, 1), (SEVEN + 110, 'right', 11, 2), (SEVEN + 160, 'left', 12, 1), (B - 40, 'right', 11, 1)): it(f'ah_drapeau{k}', m, sd, l, face='along')
    it('ah_drap2', SEVEN - 80, 'left', 12.5); it('ah_drap2', SEVEN + 44, 'left', 12)
    it('rc_dais', SEVEN + 4, 'right', 17); [it(f'rc_band{k}', SEVEN + 4 + e, 'right', 17 + l, up=.55, foot=False) for k, e, l in ((0, -2.8, 1.8), (1, -1, .8), (2, 1, 1.9), (3, 2.6, .8), (4, 3.6, 2.4))]
    # bells and smoke: torches among them; and a wave of smoke that climbs the mountain bend by bend while the rider still comes across the plain
    S['fanSmoke'] = [{'atM': SEVEN + a, 'right': r, 'color': c, 'highM': 13, 'wideM': 7.5, 'puffs': 46, 'farM': 700} for a, r, c in ((-150, 9.5, '#ff7a14'), (-92, -9.5, '#ff8c24'), (-40, 10.5, '#ff7a14'), (22, 14, '#ff6a08'), (76, -9.5, '#ff7a14'), (140, 9.5, '#ff8c24'), (210, -9.5, '#ff7a14'))]
    COL = ('#e2352f', '#f3efe4', '#2f63c4')
    for n in range(21, 0, -1):
        m = plan.AT[n]; S['fanSmoke'].append({'atM': m, 'right': plan.sign(plan.OUTER[n]) * 9, 'color': COL[n % 3] if n != 7 else '#ff7a14', 'highM': 70, 'wideM': 30, 'puffs': 26, 'onM': [112030 + (21 - n) * 46, 113660], 'farM': 4200})
    S['fanRun'] = [{'fromM': SEVEN - 168, 'toM': SEVEN - 40, 'count': 9, 'tops': ['#ff7a14', '#ff8c24', '#f26a00', '#ffffff']}, {'fromM': SEVEN + 60, 'toM': SEVEN + 190, 'count': 9, 'tops': ['#ff7a14', '#ff8c24', '#f26a00']}]
