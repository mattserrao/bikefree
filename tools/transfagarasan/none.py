#!/usr/bin/env python3
"""Which of the map's buildings go: where our own rows, the lake and the river lie, great slabs beside the road.   python3 tools/transfagarasan/none.py   → none.json; then the scene script and tools/drop_houses.py transfagarasan"""
import gzip, json, os, struct, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from transfagarasan import way, plan
OUT = os.path.join(way.HERE, 'none.json')


def main():
    raw = gzip.decompress(subprocess.check_output(['git', '-C', way.ROOT, 'show', '3075e44:routes/scenes/transfagarasan-places.bin.gz'])); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out, why = [], {}; W = [cKDTree(q[:, :2]) for q in plan.waters().values()]
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, y = p.T; area = abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2; m, r, sd = way.metre(b[0], b[1]); q = None; X, Y = plan.xy(b[0], b[1])
        if m < 1420 and r < 62: q = 'the street'
        elif m > 16000: q = 'the mountain'
        elif r < 14: q = 'on the verge'
        elif min(t.query(np.c_[X + x, Y + y])[0].min() for t in W) < 12: q = 'in the water'
        elif area > 330 and r < 480: q = 'a slab'
        if q: out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
    json.dump(sorted(out), open(OUT, 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why)


if __name__ == '__main__': main()
