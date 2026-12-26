"""The Roques de García: Roque Cinchado stands alone and near, in one line with the volcano for anyone who comes up the long straight; behind it, further out and further on, the Cathedral and the broken wall of its neighbours. None of them before it."""
import math
from . import land as L, way as W


def rock(S, name, m, right, turn, k=1., sink=1.2, y=None):
    la, lo = W.at(m, right); q = {'asset': f'td_{name}_vrachos', 'lat': la, 'lon': lo, 'rot': turn, 'pinned': True, 'overRoad': True, 'clearM': 0, 'scale': k}
    if y is not None: q['yAbs'] = round(y - sink, 2)
    else: q['sinkM'] = sink
    S['place'].append(q); return q


def apply(S, api):
    S['kits'].append('models/teide/rock.json'); S['placeReachM'] = {**S.get('placeReachM', {}), 'td_cinchado_vrachos': 5000, 'td_catedral_vrachos': 7000, 'td_torre_vrachos': 6000, 'td_muro_vrachos': 6000, 'td_dedo_vrachos': 4000}
    m, r = L.CINCHADO; e = W.ele(m); rock(S, 'cinchado', m, r, 170, 1., 0, e - .9)
    for n, a, b, t, k, up in (('catedral', 21830, -205, 80, 1., -4), ('torre', 21700, -150, 30, .95, -3), ('muro', 21980, -150, 95, 1., -4), ('muro', 22140, -230, 70, .9, -6), ('torre', 21560, -215, 140, .8, -4), ('dedo', 22050, -96, 10, .9, -3), ('dedo', 21600, -128, 200, .75, -3)): rock(S, n, a, b, t, k, 0, e + up)
    S['sights'] = [S['sights'][0], {'name': 'Roque Cinchado', 'lat': W.at(m, r)[0], 'lon': W.at(m, r)[1], 'heightM': 42, 'wideM': 26}]
