"""The film street and the great butte at its end: the street's bare ends get painted boards, the race has one arch, the camera looks up the way to Sundown Butte."""
from . import plan as P, way as W


def apply(S, api):
    END = api['END']; F = S['finishView']; F.clear(); F.update({'coastM': 24, 'brakeMps2': 3.4, 'side': 'right', 'pushM': 16, 'liftM': 2.2, 'pitchDeg': 7, 'arcM': 5, 'arcUpM': 2, 'bearingDeg': 2, 'clearM': 260, 'wideDeg': 6})
    S['viewLanes'] += [{'fromM': END - 420, 'toM': END, 'widthM': 30}] + [{'lat': a, 'lon': b, 'widthM': w} for a, b, w in (W.ll7(W.pos(END)[0] + .035 * d, W.pos(END)[1] + d) + [q] for d, q in ((60, 60), (150, 70), (250, 80), (360, 90)))]
    e = lambda a, m, sd, l, yaw: {'asset': a, 'atM': m, 'side': sd, 'lateralM': l, 'facing': yaw, 'clearM': 1, 'overRoad': True, 'keep': True}
    A = api['pinned']; h = W.head(19664)
    for k, (m, o, back) in enumerate(((19663.6, -11.8, 0), (19663.6, 11.8, 0), (19823.6, -11.8, 1), (19823.6, 11.8, 1))): la, lo = W.at(m, o); S['place'].append({**A('by_enda' if k in (0, 3) else 'by_endb', la, lo, W.head(m) + (180 if not back else 0)), 'keep': True})
