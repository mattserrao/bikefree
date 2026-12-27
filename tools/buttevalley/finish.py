"""The film street and the great butte at its end: the street's bare ends get painted boards, the race has one arch, the camera looks up the way to Sundown Butte."""
import math
from . import plan as P, way as W


def apply(S, api):
    END = api['END']; F = S['finishView']; F.clear(); F.update({'coastM': 24, 'brakeMps2': 3.4, 'side': 'right', 'pushM': -13, 'liftM': 3.2, 'pitchDeg': 7, 'arcM': 5, 'arcUpM': 2, 'bearingDeg': 2, 'clearM': 260, 'wideDeg': 6})
    S['viewLanes'] += [{'fromM': END - 420, 'toM': END, 'widthM': 30}] + [{'lat': a, 'lon': b, 'widthM': w} for a, b, w in (W.ll7(W.pos(END)[0] + .035 * d, W.pos(END)[1] + d) + [q] for d, q in ((60, 60), (150, 70), (250, 80), (360, 90)))]
    e = lambda a, m, sd, l, yaw: {'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'facing': yaw, 'clearM': 1, 'overRoad': True, 'keep': True}
    S['place'].append({'asset': 'by_chapel', 'atM': 19838, 'side': 'left', 'lateralM': 19, 'clearM': 9})
    A = api['pinned']; h = W.head(19664)
    for k, (m, o, back) in enumerate(((19663.6, -11.8, 0), (19663.6, 11.8, 0), (19823.6, -11.8, 1), (19823.6, 11.8, 1))): la, lo = W.at(m, o); S['place'].append({**A('by_enda' if k in (0, 3) else 'by_endb', la, lo, W.head(m) + (180 if not back else 0)), 'keep': True})
    ex, ey = W.pos(END); past = lambda u, v: W.ll7(ex + math.sin(.035) * u + math.cos(.035) * v, ey + math.cos(.035) * u - math.sin(.035) * v)      # (u metres on past the line, v to the right)
    for a, u, v, turn, s in (('by_wagon', 27, 13.5, 118, 1.15), ('by_camp', 33, 19.5, 0, 1.15), ('by_wagon', 41, 24, 62, 1.15), ('by_wagon', 47, -17, 250, 1.15), ('ow_windmill', 88, -27, 170, 1), ('ow_stocktank', 84, -19, 0, 1)): la, lo = past(u, v); S['place'].append({**A(a, la, lo, turn), 'scale': s, 'keep': True})
    S['herdSpots'] += [{'atM': END - 6, 'side': 'right', 'lat': 44, 'kind': ['mustangBay', 'mustangPinto', 'mustangBuckskin'], 'count': 7, 'spreadM': 9, 'scale': 1.1}]
    for z in S['road']['zones']:
        if z['fromM'] >= 19800: z['edges'] = False
