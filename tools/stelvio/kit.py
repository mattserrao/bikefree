#!/usr/bin/env python3
"""[stelvio treatment, 25 Dec 2026] What only this ride has, as placed models.
  python3 tools/stelvio/kit.py [name …]      after ground.py      → models/stelvio/stelvio.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack, lump, hue, mix, rgb, hexed, R01
from stelvio import ortler, way
OUT = os.path.join(ROOT, 'models/stelvio/stelvio.json')


def packed(V, N, C):
    import base64; b = lambda a: base64.b64encode(a.tobytes()).decode(); assert np.abs(V).max() * SCALE < 32767, np.abs(V).max() * SCALE; return {'position': b(np.round(V * SCALE).astype('<i2')), 'normal': b(np.round(N * 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}


def mountain():
    from scipy.ndimage import map_coordinates
    G = way.land(); H = G.H; A = G.coarse; px, py = (ortler.PEAK[1] - way.LO0) * way.KX, (ortler.PEAK[0] - way.LA0) * way.K; assert 'tools/stelvio/ground.py' in H['provenance'].get('edits', []), 'shape the ground first'
    def land(x, y): return map_coordinates(A, [(H['north'] - (way.LA0 + (y + py) / way.K)) / (H['north'] - H['south']) * (H['fine']['ny'] - 1) / H['coarse']['step'], (way.LO0 + (x + px) / way.KX - H['west']) / (H['east'] - H['west']) * (H['fine']['nx'] - 1) / H['coarse']['step']], order=1, mode='nearest')
    eyes = np.array([((r[1] - way.LO0) * way.KX - px, (r[0] - way.LA0) * way.K - py, r[2] + 15) for r in (way.row(m) for m in range(2000, 24200, 400))]); return packed(*ortler.model(land, eyes))


KIT = {}
# built for other rides and wanted here too: file → names (copied, so that this ride need not load the whole of them)
FROM = {'models/glockner/road.json': ['gk_heu', 'gk_stoss', 'gk_alm', 'gk_saege', 'gk_crag', 'gk_cragb', 'gk_fraese', 'gk_ski', 'gk_schneemann', 'gk_loch', 'gk_terrasse', 'gk_stange', 'gk_steinbock', 'gk_steinbockb'],
        'models/icone/stelvio.json': ['al_bil', 'al_bilb', 'al_motorrad', 'al_flaggat', 'al_benk', 'al_chalet', 'al_chaletb', 'al_stadel', 'al_stand', 'al_steinmann', 'al_alphorn', 'al_holz', 'al_gasthof', 'al_marmot', 'al_madonna', 'al_kapelle', 'ic_passhotel', 'ic_passhotelb', 'ic_passhotelc', 'ic_tibet', 'ic_franzen', 'ic_forte', 'ic_maglie', 'ic_stele', 'ic_turm']}


def main():
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    if not only or 'ortler' in only: A['sv_ortler_wornrock'] = mountain()
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    for f, names in FROM.items():
        B = json.load(open(os.path.join(ROOT, f)))['assets']
        for n in names:
            for tail in ('', '-lod1', '-lod2', '-glow'):
                if n + tail in B: A[n + tail] = B[n + tail]
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Stelvio: the Ortler and what stands beside the road — tools/stelvio/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
