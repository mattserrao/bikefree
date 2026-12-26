#!/usr/bin/env python3
"""[haivan treatment, 25 Dec 2026] The old finish lay among blocks of flats, 550 m from the sea. The last 740 m are drawn anew, as long as they were: from the bend at Nam Ô down to the shore and along the beach to the line (the owner's choice).
    python3 tools/haivan/road.py      (once: it refuses a second time)      then node tools/build_routes.mjs, tools/segments, python3 tools/haivan/way.py"""
import json, math, os, re
import numpy as np
from scipy.interpolate import CubicSpline
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GPX = os.path.join(ROOT, 'routes/parks/haivan.gpx'); NOTE = 'the last 740 m drawn by tools/haivan/road.py'
LA, LO, K = 16.1847702, 108.1073076, 6378137 * math.pi / 180      # (the old line's middle: the plan's origin)
FROM = (1592, 5565)      # where the new line leaves the old one, metres east and south of it
NEW = [(1594, 5615), (1612, 5690), (1662, 5772), (1732, 5852), (1789, 5945), (1826, 6045), (1857, 6145), (1888, 6245), (1919, 6345)]      # down to the beach and along it


if __name__ == '__main__':
    t = open(GPX, encoding='utf8').read(); assert NOTE not in t, 'already drawn'
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', t)]); KX = K * math.cos(math.radians(LA)); x, z = (P[:, 1] - LO) * KX, (LA - P[:, 0]) * K
    near = np.where(np.hypot(x - FROM[0], z - FROM[1]) < 60)[0]; i = near[np.argmin(np.hypot(x[near] - FROM[0], z[near] - FROM[1]))]; left = float(np.hypot(np.diff(x[i:]), np.diff(z[i:])).sum())
    Q = np.array([(x[i - 6], z[i - 6]), (x[i - 3], z[i - 3]), (x[i], z[i]), *NEW]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; c = CubicSpline(s, Q); d = np.arange(s[2], s[-1], .5); q = c(d); r = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; assert r[-1] > left
    m = np.r_[np.arange(10, left - 5, 10.), left]; nx, nz = np.interp(m, r, q[:, 0]), np.interp(m, r, q[:, 1]); k = np.clip(m / 400, 0, 1); ele = P[i, 2] + (3.6 - P[i, 2]) * k * k * (3 - 2 * k)
    keep = list(re.finditer(r' *<trkpt[^\n]*\n', t)); pts = ''.join(f'    <trkpt lat="{LA - b / K:.6f}" lon="{LO + a / KX:.6f}"><ele>{e:.1f}</ele></trkpt>\n' for a, b, e in zip(nx, nz, ele))
    t = t[:keep[i].end()] + pts + t[keep[-1].end():]; t = t.replace('</desc>', f'; {NOTE}</desc>', 1); open(GPX, 'w', encoding='utf8').write(t); print(i, 'points kept,', len(m), 'new, over', round(left), 'm')
    p = os.path.join(ROOT, 'routes/catalog.json'); C = open(p, encoding='utf8').read(); a = C.index('"id": "haivan"'); b = C.index('16.129172', a); assert b - a < 1500; e = C.index(']', b); C = C[:b] + f'{LA - nz[-1] / K:.6f},\n          {LO + nx[-1] / KX:.6f}\n        ' + C[e:]; json.loads(C); open(p, 'w', encoding='utf8').write(C)
