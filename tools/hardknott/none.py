"""Which of the map's buildings don't fit: great slabs and crooked plans near the road (they stood as blank walls), and what reaches onto the lane or its walls.   python3 tools/hardknott/none.py   → none.json; then the scene script and tools/drop_houses.py hardknott"""
import gzip, json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hardknott import way

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'none.json'); ROWS = ((40, 520), (1440, 1640), (4230, 4420), (7520, 7900), (23780, 24130))


def main():
    raw = gzip.decompress(open(os.path.join(way.ROOT, 'routes/scenes/hardknott-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); old = json.load(open(OUT)) if os.path.exists(OUT) else []; out, why = [], {}
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, y = p.T; area = abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2; X, Z = way.xz(b[0], b[1]); r, m, sd, _ = (float(v) for v in way.near(X, Z)); R = np.hypot(x, y).max(); e = np.sort(np.hypot(*(p - np.roll(p, 1, 0)).T)); q = None
        fx, fz = way.plan(way.END); far = math.hypot(X - fx, Z - fz); look = math.degrees(math.atan2(X - fx, -(Z - fz))) % 360
        near = float(way.near(X + x, Z - y)[0].min())
        if near < 6.4: q = 'on the lane'
        elif area > 175 and r < 420: q = 'a slab'
        elif b[4] > 8.2 and r < 300: q = 'too tall'
        elif len(p) > 8 and area > 120 and r < 160: q = 'crooked'
        elif area < 14 and r < 60: q = 'a box'
        elif 10300 < m < 20200: q = 'the empty fell'
        elif any(a - 60 < m < c + 60 for a, c in ROWS) and r < 62: q = 'a village row of our own stands there'
        elif far < 900 and 15 < look < 110: q = 'in the last picture'      # (things.py builds Boot there)
        elif 4640 < m < 4800 and sd < 0 and r < 60 or 5260 < m < 5500 and sd < 0 and r < 110: q = 'the camp and the quarry stand there'
        if q: out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
    json.dump(sorted(old + out), open(OUT, 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why)


if __name__ == '__main__': main()
