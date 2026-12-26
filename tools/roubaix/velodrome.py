"""The finish: the old velodrome (arena.py) set down on the map, its people (js/world/toolbox/life/bowl-crowd.js), the race's own end."""
import math
from . import plan, way
from .plan import IN, FIN, LINE_Y, LS, TRACK_Y, RB, track


def apply(S, api):
    m = api['m']; la, lo = way.ll(0, 0); y = TRACK_Y + .14; I = S.setdefault('roadKit', {'kit': 'models/roubaix/arena.json', 'kits': [], 'walls': True, 'items': []})['items']
    big = lambda a, **o: I.append({'asset': a, 'atM': m(IN), 'll': [la, lo], 'yaw': 0, 'y': y, 'foot': False, **o})
    for a in ('vd_track', 'vd_terr0', 'vd_terr1', 'vd_terr2', 'vd_terr3', 'vd_cut', 'vd_roof0', 'vd_roof1'): big(a)
    from . import arena
    def at(x, y_, a, turn=0, h=0, **o): q = way.ll(x, y_); I.append({'asset': a, 'atM': m(IN), 'll': q, 'yaw': round(turn, 1), 'y': round(y + h, 2), 'foot': False, **o})
    g = arena.gate_at(); p, u = plan.at(g), plan.way(g); at(p[0], p[1], 'vd_gate', math.degrees(math.atan2(u[0], -u[1])))      # (its front looks at who comes)
    for x, y_ in ((-72, 116), (72, 112), (-78, -112), (112, -96)): at(x, y_, 'vd_mast', math.degrees(math.atan2(x, -y_)))
    s = LS + math.pi * RB * .47; n, r, d = arena.tiers(s); q, _ = track(s, arena.O2 + n * d + 3.2); at(q[0], q[1], 'vd_board', math.degrees(math.atan2(q[0], -q[1])) + 0, arena.bank(s) + .45 + n * r + .6)
    F = lambda *c: list(c); S['bowlCrowd'] = {'file': 'models/roubaix/crowd.json', 'lat': la, 'lon': lo, 'yM': y, 'nearM': 64, 'reachM': 1100, 'paints': [F('#22408c', '#f4f5f0', '#c8283a'), F('#f2cf1c', '#f2cf1c', '#2d4a9a'), F('#c8283a', '#f4f5f0', '#c8283a', 'h'), F('#2f6fc0', '#f4f5f0', '#2f6fc0', 'h'), F('#2f8a5a', '#f4f5f0', '#2f8a5a')],
        'roar': [[m(IN - 220), .12], [m(IN - 40), .3], [m(IN + 20), .85], [m(IN + 150), .32], [m(FIN - 170), .34], [m(FIN - 60), .9], [m(FIN - 15), 1]], 'confetti': {'x': RB + 1, 'z': -LINE_Y - 8, 'halfX': 17, 'halfZ': 44, 'topM': 17, 'fromM': m(FIN - 110), 'n': 3200}}
    S['finishView'] = {'coastM': 30, 'brakeMps2': 4.0, 'lane': -.28, 'turnDeg': 70, 'side': 'left', 'swingS': 6, 'holdS': 4, 'arcM': 8, 'arcUpM': 4, 'liftM': 3.4, 'summaryDelayS': 30, 'pushM': -24, 'pitchDeg': 3, 'bearingDeg': 122}
    S['road']['floorM'] = [m(plan.GATE_M - 5), api['END'] + 60]      # (from the gate on the track's own concrete is the road: the game draws none)
    S.setdefault('viewLanes', []).append({'lat': la, 'lon': lo, 'widthM': 112})      # nothing grows on the track or its field
    S['roadStub'] = {'lengthM': 4, 'markings': 'none'}
    S['road']['colour'] = [[m(IN - 62), api['END'] + 60, '#a39a8c']]
