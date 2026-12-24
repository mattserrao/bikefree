"""The ride's line in the app's own metres: the app measures on an earth of 6,371 km and lays out on one of 6,378 km, so a helper with one radius drifts by a tenth of a per cent (playbook 17).
at(m, right) → (lat, lon); ele(m); xy(m) metres east and north of the start; near(lat, lon) → (metres off, metres along, + right / − left, the road's height)."""
import math, os, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); K = 6378137 * math.pi / 180


class Way:
    def __init__(s, rid='linncove'):
        P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(os.path.join(ROOT, f'routes/parks/{rid}.gpx')).read())]); s.P = P; s.la0, s.lo0 = P[0, 0], P[0, 1]; s.kx = K * math.cos(math.radians((P[:, 0].min() + P[:, 0].max()) / 2))
        a, b = np.radians(P[:-1]), np.radians(P[1:]); q = np.sin((b[:, 0] - a[:, 0]) / 2) ** 2 + np.cos(a[:, 0]) * np.cos(b[:, 0]) * np.sin((b[:, 1] - a[:, 1]) / 2) ** 2; D = np.r_[0, np.cumsum(2 * 6371000 * np.arcsin(np.sqrt(q)))]; s.END = float(D[-1])
        s.m = np.arange(0, s.END, 2.); s.q = np.c_[np.interp(s.m, D, (P[:, 1] - s.lo0) * s.kx), np.interp(s.m, D, (P[:, 0] - s.la0) * K)]; s.h = np.interp(s.m, D, P[:, 2]); k = 5; d = np.empty_like(s.q); d[k:-k] = s.q[2 * k:] - s.q[:-2 * k]; d[:k] = d[k]; d[-k:] = d[-k - 1]; s.d = d / np.hypot(*d.T)[:, None]
    def i(s, m): return int(np.clip(round(m / 2), 0, len(s.m) - 1))
    def ele(s, m): return float(s.h[s.i(m)])
    def xy(s, m, right=0.): i = s.i(m); return s.q[i, 0] + s.d[i, 1] * right, s.q[i, 1] - s.d[i, 0] * right
    def ll(s, x, y): return round(float(s.la0 + y / K), 6), round(float(s.lo0 + x / s.kx), 6)
    def at(s, m, right=0.): return s.ll(*s.xy(m, right))
    def head(s, m): i = s.i(m); return math.degrees(math.atan2(s.d[i, 0], s.d[i, 1])) % 360
    def local(s, lat, lon): return (np.asarray(lon) - s.lo0) * s.kx, (np.asarray(lat) - s.la0) * K
    def near(s, lat, lon):
        from scipy.spatial import cKDTree
        if not hasattr(s, 'tree'): s.tree = cKDTree(s.q)
        x, y = s.local(lat, lon); p = np.c_[np.ravel(x), np.ravel(y)]; r, i = s.tree.query(p); v = p - s.q[i]; side = np.where(s.d[i, 0] * v[:, 1] - s.d[i, 1] * v[:, 0] > 0, -1, 1); sh = np.shape(x); return r.reshape(sh), s.m[i].reshape(sh), (r * side).reshape(sh), s.h[i].reshape(sh)
