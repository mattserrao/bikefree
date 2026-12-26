"""Which of the map's buildings go: great slabs near the road (they stood like barracks), what stands on the road's edge or in the streams' beds, and what our own rows replace.   python3 tools/stelvio/none.py   → none.json; then the scene script and tools/drop_houses.py stelvio"""
import gzip, json, os, struct, sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stelvio import way, water
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'); ROWS = ((40, 790), (6400, 6680))


def main():
    raw = gzip.decompress(open(os.path.join(way.ROOT, 'routes/scenes/stelvio-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out, why = [], {}; W = [cKDTree(q[:, :2]) for q in water.lines()]
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, y = p.T; area = abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2; m, r, sd = way.metre(b[0], b[1]); q = None; X, Y = (b[1] - way.LO0) * way.KX, (b[0] - way.LA0) * way.K; near = min(way.metre(b[0] + v / way.K, b[1] + u / way.KX)[1] for u, v in p)
        if near < 6.6: q = 'on the road'
        elif min(t.query(np.c_[X + x, Y + y])[0].min() for t in W) < 11: q = 'in the stream'
        elif area > 330 and r < 480: q = 'a slab'
        elif any(a - 20 < m < c + 20 for a, c in ROWS) and r < 40: q = 'a row of our own stands there'
        elif m > 15200: q = 'the high road'
        if q: out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
    json.dump(sorted(out), open(OUT, 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why)


if __name__ == '__main__': main()
