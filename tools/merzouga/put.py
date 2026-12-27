"""Things of the street kit beside the road or out in the open: one list, S['roadKit']['items']."""
import math
from merzouga import plan as P, way as W


class Put:
    def __init__(s, S): s.S = S; s.items = S['roadKit']['items']; s.people = S.setdefault('roadsidePeople', []); s.herds = S.setdefault('herdSpots', [])
    def __call__(s, asset, m, lat, face='road', rot=0, **o):
        """lat: metres right of the road (− left)"""
        q = {'asset': asset, 'atM': round(float(m), 1), 'side': 'right' if lat > 0 else 'left', 'lat': round(abs(float(lat)), 2), 'face': face}; rot and q.update(rot=round(rot, 1)); s.items.append({**q, **o}); return s
    def at(s, asset, x, z, to, **o):
        """out in the open; to: (x, z) its front looks at, or a compass bearing"""
        la, lo = W.latlon(x, z); dx, dz = (math.sin(math.radians(to)), -math.cos(math.radians(to))) if isinstance(to, (int, float)) else (to[0] - x, to[1] - z); s.items.append({'asset': asset, 'll': [round(la, 6), round(lo, 6)], 'yaw': round(math.degrees(math.atan2(-dx, -dz)), 1), **o}); return s
    def folk(s, m, lat, n, along=8, pose='mixed', face='around', kids=.12, wide=3., **o): a = abs(lat); s.people.append({'atM': round(m, 1), 'side': 'right' if lat > 0 else 'left', 'lat': [round(a, 1), round(a + wide, 1)], 'alongM': along, 'count': n, 'pose': pose, 'face': face, 'kids': kids, **o}); return s
    def herd(s, kind, m, lat, n, spread, **o): s.herds.append({'atM': m, 'side': 'right' if lat > 0 else 'left', 'lat': abs(lat), 'kind': kind, 'count': n, 'spreadM': spread, **o}); return s
    def row(s, L, a, b, lat, step, R=None, jig=1.0, skip=(), **o):
        """a row of things one after another, a little uneven"""
        m, i = a, 0
        while m < b:
            if not any(p < m < q for p, q in skip): s(L[i % len(L)], m, lat + (R.uniform(-.4, .4) if R else 0), rot=R.uniform(-7, 7) if R else 0, **o)
            i += 1; m += step + (R.uniform(-jig, jig) if R else 0)
        return s


def trees(S, a, b, every, lat, to, sides='both', kinds=('dattier0', 'dattier1'), scale=1.): S['treeRows'].append({'fromM': a, 'toM': b, 'everyM': every, 'lateralM': lat, 'latToM': to, 'species': list(kinds), 'gap': .1, 'sides': sides, 'scale': scale})
