#!/usr/bin/env python3
"""Which of the map's buildings go: what stands on the verge, where our own rows and the views lie, the great slabs in the town and at the top, where chalets of our own take their places.
  python3 tools/alpedhuez/none.py   → houses.json { none: [[lat, lon, m]], chalets: [[lat, lon, which, yaw]] }; the places file fresh from main's; then the scene script and tools/drop_houses.py alpedhuez"""
import gzip, json, math, os, struct, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alpedhuez import way, plan
PLACES = 'routes/scenes/alpedhuez-places.bin.gz'; RAW = '30cafd62b'


def main():
    z = subprocess.check_output(['git', '-C', way.ROOT, 'show', f'{RAW}:{PLACES}']); open(os.path.join(way.ROOT, PLACES), 'wb').write(z); raw = gzip.decompress(z); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); out, why, C, near = [], {}, [], []
    for b in H['buildings']:
        p = np.array(b[2], float).reshape(-1, 2) / 10; x, y = p.T; area = abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2; m, r, sd = way.metre(b[0], b[1]); q = None
        wall = way.TREE.query(np.c_[(b[1] - way.LO0) * way.KX + x, (b[0] - way.LA0) * way.K + y])[0].min()
        if wall < 4.6: q = 'on the verge'
        elif plan.TOWN[0] - 60 < m < plan.TOWN[1] + 40 and r < 34: q = 'our street'
        elif 112060 < m < 112820 and sd < 0 and r < 190: q = 'the view of the bends'
        elif plan.TOWN[0] - 300 < m < 114000 and r < 420 and area > 420: q = 'a slab in the town'
        elif 125150 < m <= way.END + 1 and r < 36: q = 'the ski village'
        elif 124700 < m <= way.END + 1 and r < 460 and area > 260: q = 'a slab at the top'
        elif (124780 < m < 125200 and sd > 0 and r < 230) or (124200 < m < 125140 and r < 300): q = 'the view from the balcony'
        elif any(u < m < v and r < 19 and s * sd > 0 for u, v, s in ((63880, 63930, -1), (82300, 82330, 1), (94895, 94930, 1))): q = 'a barn like a cave'
        elif 122250 < m < 122400 and sd > 0 and r < 45: q = 'a buried garden wall'
        elif 115930 < m < 116060 and sd > 0 and r < 75: q = 'bend 16'
        elif 120600 < m < 121060 and r < 60: q = 'bend 7'
        elif plan.CLIMB[0] < m < 124700 and area > 420 and r < 300: q = 'a slab on the climb'
        elif r < 130 and m < 111000 and area > 480 and max(np.ptp(x), np.ptp(y)) > 30: q = 'a long slab by the road'
        elif r < 200 and area > 900: q = 'a great slab'
        if not q:
            if r < 60: near.append([round(b[0], 6), round(b[1], 6), round(float(np.hypot(x, y).max()), 1)])      # (stays, close to the road: byway.py keeps clear of it)
            continue
        out.append([round(b[0], 6), round(b[1], 6), 2]); why[q] = why.get(q, 0) + 1
        if q == 'a slab at the top' and r > 40:
            c = [(b[0] - way.LA0) * way.K, (b[1] - way.LO0) * way.KX]; which = 3 if area > 900 else 1 if area > 560 else 0
            if all(math.hypot(c[0] - u, c[1] - v) > 27 for u, v, *_ in C): C.append([*c, which, round(b[0], 7), round(b[1], 7), m])
    from far_cover import read, write      # (house plots to grass: no grid of plot lines on the meadows)
    p_ = os.path.join(way.ROOT, PLACES); magic, H2, body = read(p_); L = H2['landcover']; a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).copy(); a[a == 10] = 4; g = a.reshape(L['ny'], L['nx'])
    for m in range(51690, 51850, 10):      # (a flat patch the map calls rock)
        la, lo = way.at(m, 24); j, i = round((L['north'] - la) / (L['north'] - L['south']) * (L['ny'] - 1)), round((lo - L['west']) / (L['east'] - L['west']) * (L['nx'] - 1)); q = g[j - 1:j + 2, i - 1:i + 2]; q[(q == 7) | (q == 8)] = 13
    write(p_, magic, H2, a.tobytes(), 'tools/alpedhuez/none.py'); ch = []
    for _, _, w, la, lo, m in C: R = way.row(m); dx, dy = (R[1] - lo) * way.KX, (R[0] - la) * way.K; ch.append([la, lo, w, round(math.degrees(math.atan2(dx, dy)) % 360, 1)])      # (its front to the road: a compass bearing)
    json.dump({'none': sorted(out), 'chalets': ch, 'near': near}, open(os.path.join(way.HERE, 'houses.json'), 'w'), separators=(',', ':')); print(len(H['buildings']), 'buildings;', why, len(ch), 'chalets')


if __name__ == '__main__': main()
