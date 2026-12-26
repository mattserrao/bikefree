"""The Roques de García: Roque Cinchado stands alone and near, in one line with the volcano for anyone who comes up the long straight; behind it, further out and further on, the Cathedral and the broken wall of its neighbours. None of them before it."""
import math
from . import land as L, way as W


SHOE = (19772, -25., 112)      # the Queen's Shoe: metre of the ride, metres right, how it is turned


def rock(S, name, m, right, turn, k=1., sink=1.2, y=None):
    la, lo = W.at(m, right); q = {'asset': f'td_{name}_vrachos', 'lat': la, 'lon': lo, 'rot': turn, 'pinned': True, 'overRoad': True, 'clearM': 0, 'scale': k}
    if y is not None: q['yAbs'] = round(y - sink, 2)
    else: q['sinkM'] = sink
    S['place'].append(q); return q


def apply(S, api):
    S['kits'].append('models/teide/rock.json'); S['placeReachM'] = {**S.get('placeReachM', {}), 'td_cinchado_vrachos': 5000, 'td_catedral_vrachos': 7000, 'td_torre_vrachos': 6000, 'td_muro_vrachos': 6000, 'td_dedo_vrachos': 4000, 'td_zapatilla_vrachos': 1800, 'td_huevoa_malpais': 1100, 'td_huevob_malpais': 1100}
    m, r = L.CINCHADO; e = W.ele(m); rock(S, 'cinchado', m, r, 170, 1., 0, e - .9)
    # (up: the ground there over the road, a little less)
    for n, a, b, t, k, up in (('catedral', 21830, -205, 80, 1., -7), ('torre', 21700, -150, 30, .95, -5.4), ('muro', 21980, -150, 95, 1., -2.2), ('muro', 22140, -230, 70, .9, -1.8), ('torre', 21560, -215, 140, .8, -3.6), ('dedo', 22050, -96, 10, .9, -2.2), ('dedo', 21600, -128, 200, .75, -3)): rock(S, n, a, b, t, k, 0, W.ele(a) + up)
    # forerunners, small and far apart, on the way there
    for n, a, b, t, k, up in (('dedo', 18480, 31, 40, .42, -.8), ('muro', 18920, 38, 120, .30, .6), ('torre', 20290, -34, 60, .22, -6.5), ('muro', 22290, 37, 200, .34, -1.6)): rock(S, n, a, b, t, k, 0, W.ele(a) + up)
    rock(S, 'zapatilla', SHOE[0], SHOE[1], SHOE[2], 1.15, 0, W.ele(SHOE[0]) - 1.9)
    # Teide's eggs on the pumice
    import random
    R = random.Random(37)
    for i, (m, l) in enumerate(((23705, -13), (23718, 21), (23790, -31), (23840, 11.5), (23858, 27), (23935, -15), (23990, 34), (24040, -24), (24062, -12.5), (24120, 13), (24205, -36), (24230, 18), (24310, -14), (24335, -21), (24390, 25), (24470, -17), (24490, 12.5), (24560, 32), (24610, -13.5), (24690, 15), (24720, -27), (24790, 13))):
        S['place'].append({'asset': f'td_huevo{"ab"[i % 2]}_malpais', 'atM': m, 'side': 'left' if l < 0 else 'right', 'lateralM': abs(l), 'rot': R.randrange(360), 'scale': round(R.uniform(.65, 1.2) + (.7 if i % 4 == 0 else 0), 2), 'clearM': 2})
    # (the great ones, and their families round them: something to ride towards every two hundred metres)
    for i, (m, l, k) in enumerate(((23770, 17, 2.5), (23783, 25, 1.4), (23760, 24, 1.0), (24010, -19, 2.9), (24026, -27, 1.7), (23998, -28, 1.2), (24020, -13, .7), (24262, 18, 2.6), (24276, 27, 1.5), (24250, 25, .9), (24432, -18, 2.4), (24446, -26, 1.3), (24640, 20, 3.0), (24656, 30, 1.6), (24628, 29, 1.1), (24650, 13, .7), (24770, -21, 2.2))):
        S['place'].append({'asset': f'td_huevo{"ab"[i % 2]}_malpais', 'atM': m, 'side': 'left' if l < 0 else 'right', 'lateralM': abs(l), 'rot': R.randrange(360), 'scale': k, 'sinkM': round(.62 * k, 2), 'clearM': 2})
    S['sights'] = [S['sights'][0], {'name': 'Roque Cinchado', 'lat': W.at(m, r)[0], 'lon': W.at(m, r)[1], 'heightM': 42, 'wideM': 26}]
