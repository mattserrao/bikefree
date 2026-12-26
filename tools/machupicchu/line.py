#!/usr/bin/env python3
"""[machupicchu treatment, 25 Dec 2026] The road goes on through the gate (owner: yes): some 350 m more, round the foot of the farming terraces and to the edge of the city, Huayna Picchu dead ahead.
Every metre up to the old finish stays as it was. Run once (it refuses a second time):   python3 tools/machupicchu/line.py
Places are metres east and north of the citadel's middle (C), as everywhere in this folder."""
import math, os, re
import numpy as np
from scipy.interpolate import CubicSpline
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'routes/parks/machupicchu.gpx'); C = (-13.16365, -72.545); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(C[0])); NOTE = 'tools/machupicchu/line.py'
VIA = [(205, -229), (168, -211), (130, -196), (95, -181), (66, -161), (47, -134), (39, -103), (36, -70), (33, -40), (30, -12)]      # past the gate, past the storehouses, round the shoulder, then straight at the mountain
TOP = 2447.0


def points():
    s = open(FILE).read(); return s, [(float(a), float(b), float(c)) for a, b, c in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)', s)]


if __name__ == '__main__':
    s, P = points(); assert NOTE not in s, 'the road goes on already'
    E = [((lo - C[1]) * KX, (la - C[0]) * K) for la, lo, _ in P[-4:]]; Q = np.array(E + VIA, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; f = CubicSpline(d, Q); n = int((d[-1] - d[3]) // 8); t = np.linspace(d[3], d[-1], n + 1)[1:]; h0 = P[-1][2]
    # first level through the gate, then 9 % along the terraces, gently at the line
    u = t - d[3]; L = u[-1]; g = np.interp(np.arange(0, L + 1), [0, 25, 60, 265, L - 45, L], [0, .02, .1, .1, .055, .012]); H = np.r_[0, np.cumsum(g)]; H *= (TOP - h0) / np.interp(L, np.arange(len(H)), H); print('steepest %.3f' % (g.max() * (TOP - h0) / g.sum()))
    new = ''.join(f'    <trkpt lat="{C[0] + y / K:.6f}" lon="{C[1] + x / KX:.6f}"><ele>{h0 + np.interp(q, np.arange(len(H)), H):.1f}</ele></trkpt>\n' for (x, y), q in zip(f(t), u))
    s = s.replace('  </trkseg></trk>', new + '  </trkseg></trk>').replace('  <trk><name>', f'  <!-- the last {L:.0f} m, from the gate to the edge of the city, are drawn by hand: {NOTE} -->\n  <trk><name>', 1); open(FILE, 'w').write(s); print(f'{L:.0f} m more, {len(t)} points')
