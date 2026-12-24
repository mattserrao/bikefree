#!/usr/bin/env python3
"""[lavaux treatment, 24 Dec 2026] The map's own houses that go, by rule, from the built places (tools/build_places.py): what stands where the lake now comes up to the quays; the white blocks and sheds in the vines, but for the villages and
the farms; what is broad or odd beside the road (the zigzag block of km 24.1, the blank wall of km 9.5). Any number of times:   python3 tools/lavaux/houses.py"""
import gzip, json, math, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lavaux import QUAYS, VINES, way
from lavaux.towns import CLOSED
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = os.path.join(ROOT, 'routes/scenes/lavaux-places.bin.gz')
sys.path.insert(0, os.path.join(ROOT, 'tools/citylib'))
from grid_edit import Grid
G = Grid(os.path.join(ROOT, 'routes/scenes/lavaux-terrain.grid.bin.gz')); IDX = {b: k for k, b in enumerate(G.H['fine']['blocks'])}
inside = lambda m, L, pad=0: any(a - pad < m < b + pad for a, b, *_ in L)



def dry(la, lo):      # the ground's height there
    H = G.H; F = H['fine']; J = round((H['north'] - la) / (H['north'] - H['south']) * (F['ny'] - 1)); I = round((lo - H['west']) / (H['east'] - H['west']) * (F['nx'] - 1)); k = IDX.get(J // 64 * F['bnx'] + I // 64); return 999 if k is None or not (0 <= I < F['nx'] and 0 <= J < F['ny']) else G.fine[k][J % 64, I % 64]


def main():
    raw = gzip.decompress(open(F, 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]; B = H['buildings']; W = way()
    r, m, side, _ = W.near(np.array([b[0] for b in B]), np.array([b[1] for b in B])); out, why = [], {}
    for b, d, s, sd in zip(B, r, m, side):
        P = np.array(b[2], float).reshape(-1, 2) / 10; w = P.max(0) - P.min(0); big = float(max(w)); area = abs(float(np.dot(P[:, 0], np.roll(P[:, 1], 1)) - np.dot(P[:, 1], np.roll(P[:, 0], 1)))) / 2; turns = len(P); go = None
        if sd < 0 and inside(s, QUAYS, 30) and d < 540: go = 'quay'
        elif sd > 0 and inside(s, VINES) and d > 7 and (big > 17 or area > 190 or (b[3] or 0) > 3): go = 'block in the vines'
        elif sd < 0 and 11230 < s < 23640 and d < 230 and not 19750 < s < 20250: go = 'between the road and the lake'
        elif sd < 0 and inside(s, VINES) and big > 26: go = 'block by the lake'
        elif d < 46 and not inside(s, CLOSED): go = 'beside the road: our own houses stand there (towns.py)'
        elif d < 110 and (turns > 16 or big > 48 or area > 900): go = 'odd or broad'
        if not go and dry(b[0], b[1]) < 371.6: go = 'in the lake'
        if go: why[go] = why.get(go, 0) + 1
        else: out.append(b)
    if len(out) == len(B): print('nothing to take out'); return
    H['buildings'] = out; js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(F, 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(len(B), '->', len(out), why)


if __name__ == '__main__': main()
