#!/usr/bin/env python3
"""Which of the map's houses go: those a slope has half buried or left hanging, those in the verge, and all above the cloud (shepherds' huts of our own stand there).   python3 tools/angliru/none.py   → none.json; then the scene script and tools/drop_houses.py angliru"""
import gzip, json, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from angliru import way as W, plan as P
RAW = 'db590b875'      # main before the treatment


def main():
    raw = subprocess.check_output(['git', '-C', W.ROOT, 'show', f'{RAW}:routes/scenes/angliru-places.bin.gz']); open(os.path.join(W.ROOT, 'routes/scenes/angliru-places.bin.gz'), 'wb').write(raw); raw = gzip.decompress(raw); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out, why = [], {}
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, z = W.xz(b[0], b[1]); X, Z = x + p[:, 0], z - p[:, 1]; r, m, _, _ = W.near(X, Z); g = W.ground(X, Z); edge, at, up = float(r.min()), float(m[r.argmin()]), float(g.max() - g.min()); q = None
        if at < 480 and edge < 30: continue      # (the street's own)
        if at > P.SUN and edge < 900: q = 'above the cloud'
        elif edge < 7.5: q = 'in the verge'
        elif edge < 160 and up > 2.4: q = 'on a slope'
        elif edge < 40 and any(np.hypot(X - a, Z - c).min() < 14 for a, c in P.brook()[:, :2]): q = 'in the brook'
        if q: out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
    json.dump(sorted(out), open(os.path.join(W.ROOT, 'tools/angliru/none.json'), 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why)


if __name__ == '__main__': main()
