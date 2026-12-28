"""The ride's own line in metres, as the app draws it (line.json: every 2 m, written once by  node tools/road_frames.mjs apostles | python3 tools/apostles/way.py ): the sea_slope helper runs 0.11 % long, 20 m at the finish."""
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'line.json'); R = 6378137 * math.pi / 180


def record():
    sys.path.insert(0, os.path.dirname(HERE)); import glob, re
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', open(glob.glob(os.path.join(os.path.dirname(os.path.dirname(HERE)), 'routes/*/apostles.gpx'))[0]).read())]); la0, lo0 = [(P[:, k].min() + P[:, k].max()) / 2 for k in (0, 1)]; kx = R * math.cos(math.radians(la0))
    F = np.loadtxt(sys.stdin); d = np.hypot(np.diff(F[:, 0]), np.diff(F[:, 1])); end = int(np.argmin(np.hypot(F[:, 0] - (P[-1, 1] - lo0) * kx, F[:, 1] + (P[-1, 0] - la0) * R)[:len(F) // 2 + 40])); F = F[:end + 1:8]
    q = np.c_[(P[:, 1] - lo0) * kx, -(P[:, 0] - la0) * R]; D = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; m = np.arange(len(F)) * 2.; h = np.interp(m * D[-1] / m[-1], D, P[:, 2])
    json.dump({'lat': la0, 'lon': lo0, 'x': [round(float(v), 2) for v in F[:, 0]], 'z': [round(float(v), 2) for v in F[:, 1]], 'h': [round(float(v), 2) for v in h]}, open(FILE, 'w'), separators=(',', ':')); print(len(F), m[-1], D[-1])


class Way:
    """at(m, right) → (lat, lon); ele(m); head(m); near(lat, lon) → (metres off, metre, −1 left | 1 right, the road's height)"""
    def __init__(s):
        J = json.load(open(FILE)); s.la0, s.lo0 = J['lat'], J['lon']; s.kx = R * math.cos(math.radians(s.la0)); s.x, s.z, s.h = (np.array(J[k]) for k in 'xzh'); s.n = len(s.x); s.m = np.arange(s.n) * 2.; s.END = float(s.m[-1])
        k = 3; d = np.c_[np.roll(s.x, -k) - np.roll(s.x, k), np.roll(s.z, -k) - np.roll(s.z, k)]; d[:k], d[-k:] = d[k], d[-k - 1]; s.d = d / np.hypot(*d.T)[:, None]; s.tree = cKDTree(np.c_[s.x, s.z])
    def i(s, m): return int(np.clip(round(m / 2), 0, s.n - 1))
    def ele(s, m): return float(np.interp(m, s.m, s.h))
    def xz(s, m, right=0.): i = s.i(m); e = m - s.m[i]; return s.x[i] + s.d[i, 0] * e - s.d[i, 1] * right, s.z[i] + s.d[i, 1] * e + s.d[i, 0] * right
    def ll(s, x, z, n=6): return round(float(s.la0 - z / R), n), round(float(s.lo0 + x / s.kx), n)
    def at(s, m, right=0.): return s.ll(*s.xz(m, right))
    def plan(s, lat, lon): return (np.asarray(lon) - s.lo0) * s.kx, -(np.asarray(lat) - s.la0) * R
    def head(s, m): i = s.i(m); return math.degrees(math.atan2(s.d[i, 0], -s.d[i, 1])) % 360
    def near(s, lat, lon):
        x, z = s.plan(np.ravel(lat), np.ravel(lon)); r, i = s.tree.query(np.c_[x, z]); vx, vz = x - s.x[i], z - s.z[i]; side = np.where(s.d[i, 0] * vz - s.d[i, 1] * vx > 0, 1, -1); return r, s.m[i], side, s.h[i]


if __name__ == '__main__': record()
