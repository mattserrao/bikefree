"""The gorge: a kilometre between sheer red walls, the river beside the wheels until it leaves through a cleft of its own, almond blossom driven through on the wind; and the rock fingers of Tamellalt, sculpted in the same file."""
import numpy as np
from . import plan as P, way as W


def apply(S, api):
    R = api['R']; items = S['roadKit']['items']; it = lambda a, m, s, lat, **o: items.append({'asset': a, 'atM': round(float(m), 1), 'side': s, 'lat': round(float(lat), 1), **o})
    S['sculptedRock'] = {'file': 'models/dades/rock.bin.gz', 'nearM': 260, 'farM': 900, 'reachM': 7000, 'phone': {'_vrachosbeds': .19, '_vrachos': .28}}
    # the storm: petals off the almonds at the gorge's mouth
    PINK = ['#fff4f2', '#ffe4e8', '#ffd2dc', '#fffaf4']
    S['petals'] = {'zones': [{'fromM': 24900, 'toM': 27900, 'k': .5}], 'colors': PINK, 'count': 900, 'storm': {'fromM': 25900, 'toM': 27620, 'count': 12000, 'wind': 8, 'from': 'left', 'colors': PINK, 'size': .62, 'base': 1.1, 'calm': .34, 'nearM': 4.4}}
    # stones that fell, along the walls' feet
    for table, s in ((P.LEFT, 'left'), (P.RIGHT, 'right')):
        for m in np.arange(table[0][0] + 40, table[-1][0] - 40, 6.5):
            f = float(P.side(m, table, 1)); k = round(R.uniform(.25, .8 if f > 9 else .5), 2)
            if R.random() < .7 and f - .8 - k > 4.9: it(f'roc{R.randrange(3)}', m, s, f - .5 - k * .8, scale=k, rot=R.randrange(360), up=-.1)
    fx, fy = W.pos(*P.FINGERS); la, lo = W.ll7(fx, fy); gx, gy = W.pos(26900, 0); g = W.ll7(gx, gy); hx, hy = W.pos(28640, 0); h = W.ll7(hx, hy)
    S['sights'] = [{'name': 'The fingers of Tamellalt', 'lat': la, 'lon': lo, 'topM': 1712, 'wideM': 230}, {'name': 'The gorge', 'lat': g[0], 'lon': g[1], 'topM': 1780, 'wideM': 40}, {'name': 'The hairpins of the Dadès', 'lat': h[0], 'lon': h[1], 'topM': 1796, 'wideM': 220}]
