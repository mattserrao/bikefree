"""The road as the app draws it (line.json, written by  python3 tools/atlantic/way.py  from tools/road_rows.mjs): metres as ridden, so nothing drifts. Plan: x metres east, z metres south of the route's middle.
at(m, right) → (lat, lon); xz(m, right); ele(m); head(m) compass; near(x, z) → (metres off, metre, −1 left | 1 right, the road's height)."""
import json, math, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'tools/atlantic/line.json'); K = 6378137 * math.pi / 180


def export():
    d = json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools/road_rows.mjs'), 'atlantic', '5'])); r = np.array(d['rows']); la, lo = (round(float((r[:, i].min() + r[:, i].max()) / 2), 7) for i in (0, 1)); kx = K * math.cos(math.radians(la))
    json.dump({'step': 5, 'lat': la, 'lon': lo, 'x': [round(float(v), 2) for v in (r[:, 1] - lo) * kx], 'z': [round(float(v), 2) for v in (la - r[:, 0]) * K], 'y': [round(float(v), 2) for v in r[:, 2]]}, open(FILE, 'w'), separators=(',', ':'))


class Way:
    def __init__(s):
        d = json.load(open(FILE)); s.la0, s.lo0 = d['lat'], d['lon']; s.kx = K * math.cos(math.radians(s.la0)); q = np.arange(len(d['x'])) * d['step']; s.END = float(q[-1]); s.m = np.arange(0, s.END + .5, 1.); s.x, s.z, s.h = (np.interp(s.m, q, d[k]) for k in 'xzy')
        k = 4; f = np.c_[np.r_[s.x[k:], [s.x[-1]] * k] - np.r_[[s.x[0]] * k, s.x[:-k]], np.r_[s.z[k:], [s.z[-1]] * k] - np.r_[[s.z[0]] * k, s.z[:-k]]]; s.d = f / np.hypot(*f.T)[:, None]; s.tree = cKDTree(np.c_[s.x, s.z])
    def i(s, m): return int(np.clip(round(m), 0, len(s.m) - 1))
    def xz(s, m, right=0.): i = s.i(m); e = m - s.m[i]; return float(s.x[i] + s.d[i, 0] * e - s.d[i, 1] * right), float(s.z[i] + s.d[i, 1] * e + s.d[i, 0] * right)
    def ll(s, x, z, n=6): return round(float(s.la0 - z / K), n), round(float(s.lo0 + x / s.kx), n)
    def at(s, m, right=0.): return s.ll(*s.xz(m, right))
    def ele(s, m): return float(s.h[s.i(m)])
    def head(s, m): i = s.i(m); return math.degrees(math.atan2(s.d[i, 0], -s.d[i, 1])) % 360
    def plan(s, la, lo): return (np.asarray(lo) - s.lo0) * s.kx, (s.la0 - np.asarray(la)) * K
    def near(s, x, z):
        x, z = np.ravel(x).astype(float), np.ravel(z).astype(float); r, i = s.tree.query(np.c_[x, z]); return r, s.m[i], np.where(s.d[i, 0] * (z - s.z[i]) - s.d[i, 1] * (x - s.x[i]) > 0, 1, -1), s.h[i]
    def spot(s, m, x, z):
        """(degrees right of straight ahead, metres off) of a place seen from metre m"""
        a, b = s.xz(m); return (math.degrees(math.atan2(x - a, b - z)) - s.head(m) + 180) % 360 - 180, math.hypot(x - a, z - b)


if __name__ == '__main__': export()
