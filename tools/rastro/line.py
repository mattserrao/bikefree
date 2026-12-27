#!/usr/bin/env python3
"""[rastro treatment, 26 Dec 2026] The old finish lay among pines from where none of the bends can be seen. The last 420 m are drawn anew, as long as they were (the owner's choice): round the lookout's lawn and back along the rim,
so that the ride ends at the edge, facing the drop. Heights go on evenly to the old 1,420.2 m.
    python3 tools/rastro/line.py      (once: it refuses a second time)      then node tools/build_routes.mjs, node tools/segments/build_segments.mjs rastro, python3 tools/rastro/way.py"""
import json, math, os, re
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GPX = os.path.join(ROOT, 'routes/parks/rastro.gpx'); NOTE = 'the last 420 m drawn by tools/rastro/line.py'
LA, LO, K = -28.392, -49.54, 6378137 * math.pi / 180; KX = K * math.cos(math.radians(LA))      # the plan's origin (way.py has the same)
FROM = (-956, -276)      # where the new line leaves the old one, metres east and north of it
def new(t): return [(-978, -226), (-1000, -178), (-1014 - .3 * t, -140 + t), (-1012, -108 + t), (-992, -90 + t), (-968, -98 + t), (-956, -128 + t), (-948, -170), (-934, -216), (-918, -262), (-906, -300)]      # t: how far the turn reaches north


if __name__ == '__main__':
    t = open(GPX, encoding='utf8').read(); assert NOTE not in t, 'already drawn'
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', t)]); x, y = (P[:, 1] - LO) * KX, (P[:, 0] - LA) * K
    i = int(np.argmin(np.hypot(x - FROM[0], y - FROM[1]))); left = float(np.hypot(np.diff(x[i:]), np.diff(y[i:])).sum())
    def curve(q): Q = np.array([(x[i - 6], y[i - 6]), (x[i - 3], y[i - 3]), (x[i], y[i]), *new(q)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; c = CubicSpline(s, Q)(np.arange(s[2], s[-1], .5)); return c, np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    q = brentq(lambda v: curve(v)[1][-1] - left, -30, 90); c, r = curve(q); m = np.r_[np.arange(8, left - 5, 8.), r[-1]]; nx, ny = np.interp(m, r, c[:, 0]), np.interp(m, r, c[:, 1]); k = np.clip(m / left, 0, 1); ele = P[i, 2] + (P[-1, 2] - P[i, 2]) * k * k * (3 - 2 * k)
    h = np.unwrap(np.arctan2(*np.gradient(c, axis=0).T)); print('kept', i, 'old points,', len(m), 'new over', round(left), 'm; the turn reaches', round(q), 'm; tightest radius', round(1 / np.abs(np.gradient(h, .5)[4:-4]).max(), 1), 'm; ends heading', round(math.degrees(h[-1]) % 360))
    keep = list(re.finditer(r' *<trkpt[^\n]*\n', t)); pts = ''.join(f'    <trkpt lat="{LA + b / K:.6f}" lon="{LO + a / KX:.6f}"><ele>{e:.1f}</ele></trkpt>\n' for a, b, e in zip(nx, ny, ele))
    t = t[:keep[i].end()] + pts + t[keep[-1].end():]; t = t.replace('</desc>', f'; {NOTE}</desc>', 1); open(GPX, 'w', encoding='utf8').write(t)
    p = os.path.join(ROOT, 'routes/catalog.json'); C = open(p, encoding='utf8').read(); a = C.index('"id": "rastro"'); b = C.index('-28.390989', a); assert b - a < 1500; e = C.index(']', b); C = C[:b] + f'{LA + ny[-1] / K:.6f},\n          {LO + nx[-1] / KX:.6f}\n        ' + C[e:]; json.loads(C); open(p, 'w', encoding='utf8').write(C)
