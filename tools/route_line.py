#!/usr/bin/env python3
"""The road of any route as the app draws it, for the scripts that stand things beside it: bends smoothed, metres as ridden, places in metres east (x) and south (z) of the route's middle.

    from route_line import Line; L = Line('deathroad'); L.right(1200, -6)      a place 6 m left of the road at metre 1200, as (x, z)
    python3 tools/route_line.py deathroad [step]                               takes the line again from the game's own code (after the road has changed)

The line is read from tools/<id>/line.json when the route keeps one of this shape ({step, lat, lon, x, z, y}) at the step asked for, and no node runs. Otherwise it comes from
tools/.cache/lines/<id>.json, which the first use exports with tools/road_rows.mjs; that copy is taken again when the route's .gpx is newer or the step differs. The maths is that of
the routes' own way.py files (tools/deathroad/way.py), which stay as they are: a place along the road is the nearest whole metre, and the line ends at the last whole step.
The middle is that of these rows, which can lie a metre or two from the middle the game takes from the .gpx (1.7 m at meteora): hand places on as ll(), not as x and z."""
import glob, json, math, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 6378137 * math.pi / 180      # (metres in a degree, on the earth the app lays its maps out on)


class Line:
    """END metres long, its middle at LA, LO; M, X, Z, Y: the metre, east, south and height of each whole metre; FX, FZ: the way ahead there."""

    def __init__(s, id, step=5):
        s.id = id; d = s._load(id, step); s.step, s.LA, s.LO = d['step'], d['lat'], d['lon']; s.KX = K * math.cos(math.radians(s.LA)); q = np.arange(len(d['x'])) * s.step; s.END = float(q[-1])
        s.M = np.arange(0, s.END + .5, 1.); s.X, s.Z, s.Y = (np.interp(s.M, q, d[k]) for k in 'xzy'); X, Z = s.X, s.Z
        f = np.c_[np.r_[X[4:], [X[-1]] * 4] - np.r_[[X[0]] * 4, X[:-4]], np.r_[Z[4:], [Z[-1]] * 4] - np.r_[[Z[0]] * 4, Z[:-4]]]; f /= np.hypot(*f.T)[:, None]; s.FX, s.FZ = f.T; s._tree = cKDTree(np.c_[X, Z])

    @staticmethod
    def _cache(id): return os.path.join(ROOT, 'tools/.cache/lines', f'{id}.json')

    @classmethod
    def _load(cls, id, step):
        kept, cache = os.path.join(ROOT, 'tools', id, 'line.json'), cls._cache(id); gpx = glob.glob(os.path.join(ROOT, 'routes/*', f'{id}.gpx'))
        for f in (kept, cache):
            if not os.path.exists(f) or (f == cache and any(os.path.getmtime(g) > os.path.getmtime(f) for g in gpx)): continue
            with open(f) as h: d = json.load(h)
            if isinstance(d, dict) and all(k in d for k in ('step', 'lat', 'lon', 'x', 'z', 'y')) and d['step'] == step: return d      # (a few routes keep something else under that name: tools/monza/line.json is the surveyed circuit)
        return cls.export(id, step)

    @classmethod
    def export(cls, id, step=5):
        """take the line from the game's own code and keep it in the cache; the line as read from there"""
        r = np.array(json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), id, str(step)]))['rows']); la, lo = (float((r[:, i].min() + r[:, i].max()) / 2) for i in (0, 1)); kx = K * math.cos(math.radians(la))
        two = lambda a: [round(float(v), 2) for v in a]; d = {'step': step, 'lat': round(la, 7), 'lon': round(lo, 7), 'x': two((r[:, 1] - lo) * kx), 'z': two((la - r[:, 0]) * K), 'y': two(r[:, 2])}
        f = cls._cache(id); os.makedirs(os.path.dirname(f), exist_ok=True); part = f'{f}.{os.getpid()}.part'
        with open(part, 'w') as h: json.dump(d, h, separators=(',', ':'))
        os.replace(part, f); return d

    def idx(s, m): return int(np.clip(round(m), 0, len(s.M) - 1))

    def at(s, m):
        """(x, z, y): the middle of the road at metre m, and its height"""
        i = s.idx(m); return float(s.X[i]), float(s.Z[i]), float(s.Y[i])

    def frame(s, m):
        """((x, z) ahead, (x, z) to the right): unit vectors at metre m"""
        i = s.idx(m); fx, fz = float(s.FX[i]), float(s.FZ[i]); return (fx, fz), (-fz, fx)

    def right(s, m, lat):
        """(x, z) of the place lat metres to the right of the road at metre m (negative: left)"""
        x, z, _ = s.at(m); _, (rx, rz) = s.frame(m); return x + rx * lat, z + rz * lat

    def ll(s, m, lat=0.):
        """(latitude, longitude) of that place"""
        x, z = s.right(m, lat); return round(s.LA - z / K, 7), round(s.LO + x / s.KX, 7)

    def xz(s, lat, lon):
        """(x, z) of a latitude and longitude (numbers or arrays)"""
        return (np.asarray(lon) - s.LO) * s.KX, (s.LA - np.asarray(lat)) * K

    def find(s, x, z):
        """(the road's nearest metre, metres from it: + right / - left) for a place, or arrays of them"""
        q = np.c_[np.ravel(x), np.ravel(z)]; r, i = s._tree.query(q); side = np.where((q[:, 0] - s.X[i]) * -s.FZ[i] + (q[:, 1] - s.Z[i]) * s.FX[i] >= 0, 1, -1); sh = np.shape(x)
        return (s.M[i].reshape(sh), (r * side).reshape(sh)) if sh else (float(s.M[i][0]), float((r * side)[0]))


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    d = Line.export(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5); print(f'{sys.argv[1]}: {(len(d["x"]) - 1) * d["step"]} m, in tools/.cache/lines')
