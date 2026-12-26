#!/usr/bin/env python3
"""[masca treatment, 25 Dec 2026] The road goes on past Buenavista's street and down to the sea (owner: yes): out of the town to the west, two wide bends down the last slope, and level along the shore towards the cliffs of Teno.
Every metre up to the old finish stays as it was. Run once (it refuses a second time):   python3 tools/masca/line.py
Places are metres east and north of the old finish (C)."""
import math, os, re
import numpy as np
from scipy.interpolate import CubicSpline
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FILE = os.path.join(ROOT, 'routes/parks/masca.gpx'); C = (28.369835, -16.852559); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(C[0])); NOTE = 'tools/masca/line.py'
VIA = [(-62, -17), (-142, -12), (-233, 0), (-325, 4), (-418, 4), (-502, 34), (-546, 106), (-528, 190), (-476, 262), (-462, 344), (-520, 404), (-606, 414), (-696, 412), (-776, 448), (-822, 520), (-888, 572), (-970, 592), (-1060, 598), (-1150, 594), (-1236, 584)]
LOW = 12.5      # the shore road, metres over the sea


def points():
    s = open(FILE).read(); return s, [(float(a), float(b), float(c)) for a, b, c in re.findall(r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">\s*<ele>([-\d.]+)', s)]


if __name__ == '__main__':
    s, P = points(); assert NOTE not in s, 'the road goes on already'
    E = [((lo - C[1]) * KX, (la - C[0]) * K) for la, lo, _ in P[-6:]]; Q = np.array(E + VIA, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; f = CubicSpline(d, Q); a = d[len(E) - 1]; n = int((d[-1] - a) // 8); t = np.linspace(a, d[-1], n + 1)[1:]; h0 = P[-1][2]
    # gently out of the town, about eight per cent down the slope, level along the sea
    u = t - a; L = u[-1]; g = np.interp(np.arange(0, L + 1), [0, 70, 190, 330, L - 330, L - 230, L], [.005, .025, .05, .08, .08, .008, .001]); H = np.r_[0, np.cumsum(g)]; k = (h0 - LOW) / np.interp(L, np.arange(len(H)), H); print('steepest %.3f' % (g.max() * k))
    q = f(t); dq = f(t, 1); dd = f(t, 2); print('tightest bend %.0f m' % (1 / np.abs((dq[:, 0] * dd[:, 1] - dq[:, 1] * dd[:, 0]) / np.hypot(*dq.T) ** 3).max()))
    new = ''.join(f'    <trkpt lat="{C[0] + y / K:.6f}" lon="{C[1] + x / KX:.6f}"><ele>{h0 - np.interp(v, np.arange(len(H)), H) * k:.1f}</ele></trkpt>\n' for (x, y), v in zip(q, u))
    s = s.replace('  </trkseg></trk>', new + '  </trkseg></trk>').replace('  <trk><name>', f'  <!-- the last {L:.0f} m, from the town to the sea, are drawn by hand: {NOTE} -->\n  <trk><name>', 1); open(FILE, 'w').write(s); print(f'{L:.0f} m more, {len(t)} points')
