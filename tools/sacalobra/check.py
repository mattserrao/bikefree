#!/usr/bin/env python3
"""What the shared checks don't see on this road: every thing of the road kit and every sculpted rock measured against the whole road, both legs of a bend; and how much of the ride has something of size beside it.      python3 tools/sacalobra/check.py"""
import gzip, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shapely.geometry import LineString, Point, box
from shapely import affinity
from sacalobra import terraces, way as W
ROAD = LineString([W.plan(m) for m in range(0, int(W.END) + 1, 3)])
SIZE = {'sc_casa1': (16.5, 8.4), 'sc_casa2': (13.5, 8.6), 'sc_casa4': (9.5, 7.8), 'sc_casa6': (14.5, 8.8), 'sc_casa7': (13, 8.6), 'sc_caseta': (9, 6.5), 'sc_marge': (8.1, 5.3), 'sc_mirador': (12, 2)}; LOOSE = {'sc_punxada': 1.6, 'sc_bicis': 1.9, 'sc_ombra': 4, 'sc_barca0': 3, 'sc_barca1': 3, 'sc_barca2': 3}


def foot(q):
    k = q.get('scale', 1); s = 1 if q.get('side') == 'right' else -1; x, z = W.xz(*q['ll']) if 'll' in q else W.plan(q['atM'], s * q['lat']); a = q['asset']
    if a == 'sc_bar': w, d0, d = 17, -7.2, 9
    elif a in SIZE: (w, d), d0 = SIZE[a], 0
    else: return Point(x, z).buffer(LOOSE.get(a, 1) * k)
    yaw = -q['yaw'] if 'll' in q else W.head(q['atM']) - 90 * s + (180 if q.get('face') == 'away' else 0) - q.get('rot', 0); b = affinity.rotate(box(-w / 2, d0, w / 2, d), yaw, origin=(0, 0)); return affinity.translate(b, float(x), float(z))      # (its front looks out along −z)


if __name__ == '__main__':
    S = json.load(open(os.path.join(W.ROOT, 'routes/scenes/sacalobra.json'))); bad = 0; near = np.zeros(int(W.END) + 1, bool); T = []
    def seen(x, z, r=40): near[np.nonzero(np.hypot(W.X - x, W.Z - z) < r)[0][:len(near)]] = True
    for q in S['roadKit']['items']:
        a = q['asset']
        if a.startswith('sc_tanca'):      # (a long wall: seen all along it)
            for l, ms in terraces.walls(int(a[8:])): near[int(ms[0]):int(ms[-1]) + 1] = True
            continue
        if a in ('sc_pont', 'sc_moll', 'sc_tuent'): continue
        p = foot(q); d = ROAD.distance(p); c = p.centroid; m = float(W.near(np.array(c.x), np.array(c.y))[1])
        if d < 4.3: bad += 1; print(f'{m / 1000:7.3f}  {a:12} {d:.1f} m from the road\'s middle')
        for b, o in T:
            if o.intersection(p).area > (14 if a == b == 'sc_marge' else .6): bad += 1; print(f'{m / 1000:7.3f}  {a} in {b}')
        T.append((a, p))
        if a in SIZE or a == 'sc_bar': seen(c.x, c.y)
    b = gzip.open(os.path.join(W.ROOT, 'models/sacalobra/rock.bin.gz')).read(); n = int.from_bytes(b[:4], 'little'); J, B = json.loads(b[4:4 + n]), b[4 + n:]
    for r in J['rocks']:
        o, k = r['levels'][0]['v']; V = ((np.cumsum(np.frombuffer(B, '<i2', k * 3, o).reshape(3, k).astype(int), 1) + 32768 & 65535) - 32768) * J['scale']; x, z = W.xz(*r['at']); d, m, _, y = W.near(V[0] + x, V[2] + z); up = V[1] + r['y'] - y; low = (up > -.2) & (up < 5); lim = d[low].min() if low.any() else 99; [seen(px, pz) for px, pz in zip((V[0] + x)[::400], (V[2] + z)[::400])]
        print(f"rock {r['name']:22} km {float(np.median(m)) / 1000:.2f}  nearest {lim:.1f} m" + ('   TOO NEAR' if lim < 3.7 else '')); bad += lim < 3.7
    run = best = at = 0
    for i, v in enumerate(near):
        run = 0 if v else run + 1
        if run > best: best, at = run, i
    print(bad, 'to look at;', f'something of size on {near.mean() * 100:.0f} % of the ride; longest stretch without {best} m, up to km {at / 1000:.2f}')
