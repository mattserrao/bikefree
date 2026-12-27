#!/usr/bin/env python3
"""[buttevalley treatment, 26 Dec 2026] One road, one height: about km 6.6–6.85 and km 10.07–10.3 the ride uses the same 250 m of gravel, once each way, and the two passes lay up to 1.3 m apart, so the upper road buried the rider on the way back. Both are drawn to the height between them, eased over 260 m either side. Nothing else of the line is touched.
   python3 tools/buttevalley/line.py && node tools/road_rows.mjs buttevalley > tools/buttevalley/road.json      (always from the line in the commit BASE)"""
import os, re, subprocess
import numpy as np
from scipy.spatial import cKDTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); REL, BASE = 'routes/parks/buttevalley.gpx', '21511e9'; A, B = (6600, 6845), (10070, 10295); EASE = 260
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def main():
    t = subprocess.run(['git', 'show', f'{BASE}:{REL}'], cwd=ROOT, capture_output=True, check=True, text=True).stdout; R = re.compile(r'(lat="([\d.-]+)" lon="([\d.-]+)"[^>]*>\s*<ele>)([\d.-]+)'); P = [(float(m[2]), float(m[3]), float(m[4])) for m in R.finditer(t)]; a = np.array(P); x, y, h = a[:, 1] * 88800, a[:, 0] * 111320, a[:, 2].copy(); m = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; out = h.copy()
    for (a0, a1), (b0, b1) in ((A, B), (B, A)):
        I = np.flatnonzero((m > a0 - EASE) & (m < a1 + EASE)); J = np.flatnonzero((m > b0) & (m < b1)); d, k = cKDTree(np.c_[x[J], y[J]]).query(np.c_[x[I], y[I]], k=2); w = 1 / (d + .5); other = (h[J][k] * w).sum(1) / w.sum(1); core = (m[I] >= a0) & (m[I] <= a1); half = np.interp(m[I], m[I][core], (other - h[I])[core] / 2); out[I] += half * S(a0 - EASE, a0, m[I]) * S(a1 + EASE, a1, m[I])
    it = iter(out); open(os.path.join(ROOT, REL), 'w').write(R.sub(lambda q: q[1] + f'{next(it):.1f}', t)); up = lambda q: np.maximum(0, np.diff(q)).sum(); print('largest change', round(float(abs(out - h).max()), 2), 'm; climbed', round(up(h)), '→', round(up(out)))


if __name__ == '__main__': main()
