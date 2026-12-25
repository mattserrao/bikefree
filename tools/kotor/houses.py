#!/usr/bin/env python3
"""[kotor treatment, 24 Dec 2026] Which of the map's houses go (gone.json, read by plateau.py): blocks of flats on the plateau, whatever stands before a view of the bay, on a level seat or in the café's place, under the town wall. Then tools/drop_houses.py takes them out of the places file:
   git checkout adb247f5 -- routes/scenes/kotor-places.bin.gz && python3 tools/kotor/houses.py && python3 tools/wave2b_scenes.py kotor && python3 tools/drop_houses.py kotor"""
import gzip, json, math, os, struct, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from kotor import way as W, ground as G

def lawns():
    """The map calls the land round every house built-up, which is drawn as plots with pale lines between them: beside this road it is meadow."""
    from far_cover import read, write
    p = os.path.join(W.ROOT, 'routes/scenes/kotor-places.bin.gz'); magic, H, body = read(p); L = H['landcover']; a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); la, lo = L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']
    r, m, _, _ = W.near(la, lo); k = (r < 700) & ((m > 440) | (r > 60)); a[J[k], I[k]] = 4; write(p, magic, H, a.tobytes(), 'tools/kotor/houses.py'); print(int(k.sum()), 'cells of gardens')


if __name__ == '__main__':
    raw = gzip.decompress(subprocess.run(['git', 'show', f'{G.BASE}:routes/scenes/kotor-places.bin.gz'], cwd=W.ROOT, capture_output=True, check=True).stdout); n = struct.unpack('<I', raw[4:8])[0]; B = json.loads(raw[8:8 + n])['buildings']; r, m, s, _ = W.near([b[0] for b in B], [b[1] for b in B]); out = []; lamps = []; X, Y = W.local([b[0] for b in B], [b[1] for b in B])
    for b, ri, mi, si, x, y in zip(B, r, m, s, X, Y):
        P = [v / 10 for v in b[2]]; w = max(max(P[::2]) - min(P[::2]), max(P[1::2]) - min(P[1::2])); go = mi > 15600 and (w > 23 or w > 16 and mi < 19000 or 20020 < mi and ri < 17)
        for a, c, way, wide, _, _ in G.VIEWS:
            ex, ey = W.xy((a + c) / 2); d = math.hypot(x - ex, y - ey); br = (math.degrees(math.atan2(x - ex, y - ey)) - way + 180) % 360 - 180; go = go or abs(br) < wide and d < 150
        go = go or any(si == sd and abs(mi - at) < half + 12 and ri < hi + 12 for at, sd, _, hi, half, _ in G.SEATS) or 15080 < mi < 15260 and ri < 45 or 396 < mi < 440 and ri < 75
        if go: out.append([b[0], b[1], 2])
        elif mi < 5000 or (x > -2600 and y > -900 and ri > 200): lamps.append([b[0], b[1]])
    R = np.random.default_rng(5); k = [lamps[i] for i in sorted(R.choice(len(lamps), min(620, len(lamps)), replace=False))]; json.dump({'none': out, 'shore': [[*q, round(float(R.uniform(2.5, 6)), 1)] for q in k]}, open(os.path.join(W.HERE, 'gone.json'), 'w')); print(len(out), 'houses go,', len(k), 'windows of', len(lamps)); lawns()
