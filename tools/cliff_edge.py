#!/usr/bin/env python3
"""[route audit, 23 Dec 2026] The cliff's edge brought to the road, for a few kilometres where the ride is about the sea below. At Port Campbell the real road runs 150–400 m
inland and the Twelve Apostles were in view for 0.8 % of the ride, behind a field. Run it once after tools/build_terrain_grid.py <id> (it refuses to cut twice).

    python3 tools/cliff_edge.py apostles
"""
import math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from citylib.grid_edit import Grid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# id: file, from, to, side (−1 left), edge(m): how far from the road the ground ends
CUTS = {'apostles': ('apostles.gpx', 5750, 8750, -1, lambda m: 33 + 7 * np.sin(m / 83) + 5 * np.sin(m / 31 + 1) + 24 * np.exp(-((m - 6290) / 120) ** 2))}


def main(rid):
    gpx, a, b, side, edge = CUTS[rid]; F = next(os.path.join(d, gpx) for d, _, f in os.walk(os.path.join(ROOT, 'routes')) if gpx in f); G = Grid(os.path.join(ROOT, 'routes/scenes', f'{rid}-terrain.grid.bin.gz'))
    note = f'tools/cliff_edge.py {rid}'; assert note not in G.H.get('provenance', {}).get('edits', []), 'already cut'
    P = np.array([(float(x), float(y)) for x, y in re.findall(r'<trkpt[^>]*lat="([-\d.]+)"[^>]*lon="([-\d.]+)"', open(F).read())]); la0 = P[:, 0].mean(); K = np.array([110950, 111320 * math.cos(math.radians(la0))]); Q = P * K; seg = np.hypot(*np.diff(Q, axis=0).T); D = np.concatenate([[0], np.cumsum(seg)])
    use = np.flatnonzero((D[1:] > a - 700) & (D[:-1] < b + 700))
    def cut(h, la, lo):
        y, x = la * K[0], lo * K[1]; lo_, hi = Q[use].min(0) - 900, Q[use].max(0) + 900; near = (y > lo_[0]) & (y < hi[0]) & (x > lo_[1]) & (x < hi[1])
        if not near.any(): return h
        y, x, out = y[near], x[near], h.copy(); best = np.full(y.shape, 1e9); m = np.zeros(y.shape); sd = np.zeros(y.shape)
        for i in use:      # (to the road's line, and which side of it)
            d = Q[i + 1] - Q[i]; L = max((d ** 2).sum(), 1e-9); t = np.clip(((y - Q[i, 0]) * d[0] + (x - Q[i, 1]) * d[1]) / L, 0, 1); ey, ex = y - Q[i, 0] - d[0] * t, x - Q[i, 1] - d[1] * t; r = np.hypot(ey, ex); q = r < best; best[q] = r[q]; m[q] = (D[i] + seg[i] * t)[q]; sd[q] = np.sign(ex * d[0] - ey * d[1])[q]
        ease = lambda u: np.clip(u, 0, 1) ** 2 * 700; e = edge(m) + ease((a - m) / 420) + ease((m - b) / 420); over = best - e; hh = h[near]
        face = hh - np.clip(over / 13, 0, 1) ** .7 * np.maximum(hh - 1.5, 0); floor = 1.5 - np.clip(over - 13, 0, None) * .09; new = np.where(over < 13, face, np.minimum(hh, np.maximum(floor, -26))); hit = (sd == side) & (over > 0) & (m > a - 420) & (m < b + 420)
        out[near] = np.where(hit, np.minimum(new, hh), hh); return out
    G.each(cut); G.save(note)


main(sys.argv[1])
