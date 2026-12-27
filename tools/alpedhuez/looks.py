"""Where the camera turns for the rider: the wall of bends from the town, the bends from beside, the look down at bend 7 and from the balcony, the lake, the cols."""
from .base import crowd
from .town import gables
from . import plan, way
SEVEN = plan.AT[7]
# name, from, to, place, its height over the ground there, turn at most, the rest
LOOKS = [
    ('The balloons over the Champsaur', 5330, 5560, (6900, 60), 90, 20, dict(backM=3, wideDeg=2, easeM=50)), ('The painted sundial', 4950, 5000, (5020, None, 13), 5, 34, dict(backM=2, wideDeg=-6, easeM=24)), ('The refuge', 24790, 24850, (24870, None, 15), 5, 34, dict(backM=2, wideDeg=-4, easeM=26)),
    ('The Sautet lake', 52180, 52420, (53700, 620), 0, 62, dict(backM=3, liftM=13, downDeg=6, wideDeg=2, easeM=50)), ('The lake from the plateau', 50360, 50640, (52900, 260), 0, 40, dict(backM=3, liftM=7, downDeg=3, wideDeg=-8, easeM=50)), ('The marmot', 98500, 98552, (98570, None, 14), 4, 36, dict(backM=2, wideDeg=-6, easeM=24)),
    ('The wall of bends', 112190, 112560, (119000, 0), 40, 22, dict(backM=5, liftM=5.5, downDeg=-3, wideDeg=-20, easeM=60, clearM=900)), ('The bends from beside', 116130, 116240, (119100, 0), 20, 40, dict(backM=4, liftM=7, downDeg=-6, wideDeg=-4, easeM=45)), ('Straight up the wall', 117130, 117220, (119700, 0), 30, 34, dict(backM=4, liftM=8, downDeg=-7, wideDeg=-2, easeM=40)),
    ('The church over bend 7', 120600, 120650, (SEVEN - 62, -34), 12, 34, dict(backM=3, liftM=2, wideDeg=0, easeM=30)), ('Down over the bends', SEVEN - 78, SEVEN + 34, (117300, 0), 0, 126, dict(backM=6, liftM=30, downDeg=31, wideDeg=10, easeM=52)), ('The balcony', 124850, 125070, (118900, 0), 0, 96, dict(backM=4, liftM=16, downDeg=8, wideDeg=4, easeM=60)),
]


def spot(q): return way.at(q[0], q[1]) if q[1] is not None else way.at(q[0], q[2] * (1 if way.uphill(q[0]) == 'right' else -1))
def apply(S, api):
    S['glances'] = [{'name': n, 'fromM': a, 'toM': b, 'lat': spot(p)[0], 'lon': spot(p)[1], 'topM': top, 'maxDeg': most, **o} for n, a, b, p, top, most, o in sorted(LOOKS, key=lambda q: q[1])]
    for q in S['paving']: q.update(reachM=min(q['reachM'], 11), mesh=False) if not 111500 < q['fromM'] < 111600 else None      # (as far as the houses' fronts)
    # the phones' picture takes its day from the scene (js/engine/routes.js "alpedhuez" has the same hours): morning in Gap, noon over the cols, evening gold at the top
    S['lighting'].pop('baked', None); S['lighting'].update(sun={'elev': 24, 'az': 100}); S['lighting']['tune'].update(elev=24, az=100, horizon='#ecdcc4', sun='#ffdfae', sunI=2.9)
    S['rideLight'] = [{'fromM': a, 'toM': b, 'to': {'elev': e, 'az': az, 'sun': sun, 'horizon': hz, 'sunI': 2.95}} for a, b, e, az, sun, hz in ((4000, 16000, 38, 122, '#fff0d8', '#d6e0e2'), (22000, 50000, 54, 165, '#fff6e8', '#cddbe0'), (62000, 95000, 52, 215, '#fff4e2', '#cddbe0'), (100000, 111000, 40, 248, '#ffe8c0', '#e4dcc8'), (112500, 120000, 30, 262, '#ffd8a0', '#efd8b4'), (121000, 126000, 22, 270, '#ffc884', '#f4cd9c'))]
    gables(S); T = S['roadKit']['items']; T.append({'asset': 'ah_depart', 'atM': 1, 'll': list(way.at(0, 0)), 'yaw': round(-(way.head(2) + 180), 1), 'y': round(way.h(0), 2), 'foot': False})      # (the start: a blue carpet over the line)
    crowd(S, 117296, 117434, .8, 2, name='La Garde'); S['raceDay']['barriers'].append({'fromM': 117296, 'toM': 117434})
