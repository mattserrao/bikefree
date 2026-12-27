#!/usr/bin/env python3
"""[merzouga treatment, 26 Dec 2026] The road used to end south-east bound, the dunes on its left and the sunset behind its right shoulder. Its last 1.5 km are drawn anew, just as long as they were: a wide bend to the west round the foot of the erg,
then a kilometre dead straight at the Great Dune with the sun going down on its shoulder (the owner's choice).
    python3 tools/merzouga/road.py      (once: it refuses a second time)      then node tools/build_routes.mjs, python3 tools/merzouga/way.py, npm run segments"""
import json, math, os, re
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); GPX = os.path.join(ROOT, 'routes/parks/merzouga.gpx'); NOTE = 'the last 1.5 km drawn by tools/merzouga/road.py'
LA, LO, K = 31.2, -4.14, 6378137 * math.pi / 180; KX = K * math.cos(math.radians(LA))
FROM_M, HEAD, TURN_M = 34960, 252., 560.      # where it leaves the old line (metres), the compass way it ends up on, how long the bend is

if __name__ == '__main__':
    t = open(GPX, encoding='utf8').read(); assert NOTE not in t, 'already drawn'
    P = np.array([tuple(map(float, q)) for q in re.findall(r'lat="([-\d.]+)" lon="([-\d.]+)"><ele>([-\d.]+)', t)]); x, y = (P[:, 1] - LO) * KX, (P[:, 0] - LA) * K; d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    i = int(np.argmin(np.abs(d - FROM_M))); left = d[-1] - d[i]; h0 = math.degrees(math.atan2(x[i] - x[i - 4], y[i] - y[i - 4])) % 360; s = np.arange(0, left + .5, .5)
    k = np.clip(s / TURN_M, 0, 1); k = k - np.sin(2 * np.pi * k) / (2 * np.pi); h = np.radians(h0 + (HEAD - h0) * k); nx, ny = x[i] + np.r_[0, np.cumsum(np.sin(h[:-1]) * .5)], y[i] + np.r_[0, np.cumsum(np.cos(h[:-1]) * .5)]      # (it leans in and out of the bend: no corner at either end)
    m = np.r_[np.arange(10, left - 5, 10.), left]; q = np.interp(m, s, nx), np.interp(m, s, ny); ele = np.interp(m, d[i:] - d[i], P[i:, 2]); keep = list(re.finditer(r' *<trkpt[^\n]*\n', t))
    pts = ''.join(f'    <trkpt lat="{LA + b / K:.6f}" lon="{LO + a / KX:.6f}"><ele>{e:.1f}</ele></trkpt>\n' for a, b, e in zip(*q, ele)); t = t[:keep[i].end()] + pts + t[keep[-1].end():]; t = t.replace('</desc>', f'; {NOTE}</desc>', 1); assert NOTE in t; open(GPX, 'w', encoding='utf8').write(t)
    print(i, 'points kept,', len(m), 'new, over', round(left), 'm; from', round(h0), 'to', HEAD, '; radius at the tightest', round(float(1 / np.abs(np.gradient(h, .5)).max())), 'm')
    p = os.path.join(ROOT, 'routes/catalog.json'); C = open(p, encoding='utf8').read(); a = C.index('"id": "merzouga"'); z = C.index('"id": "', a + 10); part = C[a:z]; n = len(re.findall(r'31\.100325,\s+-4\.016434', part)); part = re.sub(r'31\.100325,(\s+)-4\.016434', lambda g: f'{LA + q[1][-1] / K:.6f},{g[1]}{LO + q[0][-1] / KX:.6f}', part); C = C[:a] + part + C[z:]; json.loads(C); open(p, 'w', encoding='utf8').write(C); print(n, 'places in the catalog')
