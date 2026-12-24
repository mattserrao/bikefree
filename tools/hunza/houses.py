#!/usr/bin/env python3
"""[hunza treatment, 24 Dec 2026] Which of the map's buildings make way: those on the strip where Gulmit's street stands, those before the rope bridge, and the large plain blocks near the road (a school's or an inn's outline, drawn as a bare box).
  python3 tools/hunza/houses.py      → tools/hunza/none.json (the scene's "places": { "none" }), then python3 tools/wave2a_scenes.py hunza and python3 tools/drop_houses.py hunza"""
import gzip, json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hunza import Road
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); W = Road()
# from, to, side (0 both), within so many metres, larger than so many square metres
GO = [(8040, 9010, 0, 34, 0), (12050, 12640, 1, 90, 0), (12640, 13010, 1, 60, 0), (4230, 4480, 0, 26, 0), (13640, 13900, 0, 24, 0), (22180, 22900, 0, 26, 0), (0, 29470, 0, 170, 210), (21380, 21700, 1, 24, 0), (0, 29470, 0, 8.5, 0)]


def main():
    raw = gzip.decompress(open(os.path.join(ROOT, 'routes/scenes/hunza-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); B = H['buildings']; print(len(B), 'buildings')
    area = lambda b: (lambda q: abs(float(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1)))) / 200)(np.array(b[2], float).reshape(-1, 2)); out = []
    r, m, side, _ = W.near(np.array([b[0] for b in B]), np.array([b[1] for b in B]))
    for b, d, s, sd in zip(B, r, m, side):
        if any(a <= s <= z and d < w and (k == 0 or k == sd) and area(b) >= big for a, z, k, w, big in GO): out.append([b[0], b[1], 1.5])
    json.dump(out, open(os.path.join(HERE, 'none.json'), 'w'), separators=(',', ':')); print(len(out), 'make way')


if __name__ == '__main__': main()
