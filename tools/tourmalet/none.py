#!/usr/bin/env python3
"""Which of the map's buildings go: where our own rows and the river lie, on the verge, on the mountain, great slabs beside the road.   python3 tools/tourmalet/none.py   → none.json; then the scene script and tools/drop_houses.py tourmalet"""
import gzip, json, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tourmalet import way, plan


def main():
    raw = gzip.decompress(subprocess.check_output(['git', '-C', way.ROOT, 'show', '30cafd62b:routes/scenes/tourmalet-places.bin.gz'])); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out, why = [], {}; W = [cKDTree(q[:, :2]) for q in plan.waters().values()]
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, y = p.T; area = abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2; m, r, sd = way.metre(b[0], b[1]); q = None; X, Y = plan.xy(b[0], b[1]); edge = min(way.metre(*plan.ll(X + u, Y + v))[1] for u, v in zip(x, y)) if r < 120 else r
        if (m < 500 or 6880 < m < 7500) and edge < 24: q = 'the street'
        elif m > 10380 and r < 700: q = 'the open valley'
        elif edge < 34: q = 'by the road: our own farms stand there'
        elif min(t.query(np.c_[X + x, Y + y])[0].min() for t in W) < 12: q = 'in the water'
        elif area > 300 and r < 420: q = 'a slab'
        elif np.hypot(X - plan.CASTLE[0], Y - plan.CASTLE[1]) < 70: q = 'the castle'
        if q: out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
    json.dump(sorted(out), open(os.path.join(way.HERE, 'none.json'), 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why)


if __name__ == '__main__': main()
