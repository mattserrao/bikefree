#!/usr/bin/env python3
"""[furka treatment, 26 Dec 2026] What only this ride has, as placed models: the Galenstock beyond the finish, the two hotels, and what it borrows from other Alpine rides.
  python3 tools/furka/kit.py [name …]      after ground.py      → models/furka/furka.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack
from furka import galenstock as G, way
OUT = os.path.join(ROOT, 'models/furka/furka.json')


def packed(V, N, C):
    import base64; b = lambda a: base64.b64encode(a.tobytes()).decode(); assert np.abs(V).max() * SCALE < 32767; return {'position': b(np.round(V * SCALE).astype('<i2')), 'normal': b(np.round(N * 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}


def mountain():
    from scipy.ndimage import map_coordinates
    q = way.land(); H = q.H; A = q.coarse; assert 'tools/furka/ground.py' in H['provenance'].get('edits', []), 'shape the ground first'
    def land(a, b): x, y = G.world(a, b); return map_coordinates(A, [(H['north'] - (way.LA0 + y / way.K)) / (H['north'] - H['south']) * (H['fine']['ny'] - 1) / H['coarse']['step'], (way.LO0 + x / way.KX - H['west']) / (H['east'] - H['west']) * (H['fine']['nx'] - 1) / H['coarse']['step']], order=1, mode='nearest')
    eyes = np.array([(*G.local(*way.xy(m)), way.h(m) + 14) for m in range(15900, int(way.END) + 1, 60)], float); return packed(*G.shape.model(land, eyes))


KIT = {}
FROM = {}


def main():
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    if not only or 'galenstock' in only: A['fu_galenstock_wornrock'] = mountain()
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    for f, names in FROM.items():
        B = json.load(open(os.path.join(ROOT, f)))['assets']
        for n in names:
            for tail in ('', '-lod1', '-lod2', '-glow'):
                if n + tail in B: A[n + tail] = B[n + tail]
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Furka: the Galenstock and what stands beside the road — tools/furka/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
