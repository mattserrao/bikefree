#!/usr/bin/env python3
"""[furka treatment, 26 Dec 2026] What only this ride has, as placed models: the Galenstock beyond the finish, the two hotels, and what it borrows from other Alpine rides.
  python3 tools/furka/kit.py [name …]      after ground.py      → models/furka/furka.json"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'falls')]
from linncove.kit import M, SCALE, pack
from furka import galenstock as G, houses, way
OUT = os.path.join(ROOT, 'models/furka/furka.json')


def packed(V, N, C):
    import base64; b = lambda a: base64.b64encode(a.tobytes()).decode(); assert np.abs(V).max() * SCALE < 32767; return {'position': b(np.round(V * SCALE).astype('<i2')), 'normal': b(np.round(N * 127).astype('i1')), 'color': b(np.clip(C, 0, 255).astype('u1')), 'triangles': len(V) // 3}


def mountain():
    from scipy.ndimage import map_coordinates
    q = way.land(); H = q.H; A = q.coarse; assert 'tools/furka/ground.py' in H['provenance'].get('edits', []), 'shape the ground first'
    def land(a, b): x, y = G.world(a, b); return map_coordinates(A, [(H['north'] - (way.LA0 + y / way.K)) / (H['north'] - H['south']) * (H['fine']['ny'] - 1) / H['coarse']['step'], (way.LO0 + x / way.KX - H['west']) / (H['east'] - H['west']) * (H['fine']['nx'] - 1) / H['coarse']['step']], order=1, mode='nearest')
    eyes = np.array([(*G.local(*way.xy(m)), way.h(m) + 14) for m in range(15900, int(way.END) + 1, 60)], float); return packed(*G.shape.model(land, eyes))


KIT = {'fu_belvedere': houses.belvedere, 'fu_glacierhotel': houses.glacierhotel, 'fu_station': houses.station, 'fu_chapel': houses.chapel, 'fu_halt': houses.halt, 'fu_portal': houses.portal}
# built for other rides and wanted here too: file → names (copied, so that this ride need not load the whole of them)
FROM = {'models/alpen/lavaux.json': ['al_kirche'], 'models/hetchhetchy/shore.json': ['hh_a_wornrock', 'hh_b_wornrock', 'hh_d_wornrock', 'hh_e_wornrock', 'hh_slaba_wornrock', 'hh_slabb_wornrock'], 'models/alpen/furka.json': ['al_flaggch', 'al_benk', 'al_brunnen', 'al_chalet', 'al_chaletb', 'al_stadel', 'al_stand', 'al_steinmann', 'al_alphorn', 'al_holz', 'al_marmot', 'al_motorrad', 'al_bus'], 'models/glockner/road.json': ['gk_saege', 'gk_stoss', 'gk_heu', 'gk_alm', 'gk_crag', 'gk_cragb', 'gk_steinbock', 'gk_steinbockb', 'gk_kannen', 'gk_bruecke']}
TRAIN = {'sv_loco': 'fu_loco', 'sv_tender': 'fu_tender', 'sv_coach': 'fu_coach', 'sv_rods': 'fu_rods'}      # Silverton's engine and carriages, black and red, red and cream


def train(A):
    import base64
    src = next(f for f in ('models/silverton/barrier.json', *sorted(os.path.relpath(os.path.join(r, n), ROOT) for r, _, N in os.walk(os.path.join(ROOT, 'models')) for n in N if n.endswith('.json'))) if os.path.exists(os.path.join(ROOT, f)) and '"sv_loco"' in open(os.path.join(ROOT, f)).read()); B = json.load(open(os.path.join(ROOT, src)))['assets']
    swap = [((0x7c, 0x3a, 0x2a), (0xb4, 0x22, 0x20)), ((0xd9, 0xb4, 0x5c), (0xf0, 0xe6, 0xcc)), ((0xb9, 0xb2, 0xa0), (0xc9, 0xc6, 0xbc)), ((0x7a, 0x26, 0x20), (0xc0, 0x20, 0x1c))]
    for old, new in TRAIN.items():
        for tail in ('', '-lod1', '-lod2', '-glow', '-glow-lod1', '-glow-lod2'):
            if old + tail not in B: continue
            q = dict(B[old + tail]); c = np.frombuffer(base64.b64decode(q['color']), np.uint8).reshape(-1, 3).astype(int).copy()
            for a, b in swap: c[np.abs(c - a).max(1) < 9] = b
            q['color'] = base64.b64encode(c.astype(np.uint8).tobytes()).decode(); A[new + tail] = q


def main():
    only = sys.argv[1:]; A = json.load(open(OUT))['assets'] if only and os.path.exists(OUT) else {}
    if not only or 'galenstock' in only: A['fu_galenstock_wornrock'] = mountain()
    for n, f in KIT.items():
        if only and n not in only: continue
        for l, tail in enumerate(('', '-lod1', '-lod2')): A[n + tail] = pack(f(l))
    if not only: train(A)
    for f, names in FROM.items():
        B = json.load(open(os.path.join(ROOT, f)))['assets']
        for n in names:
            for tail in ('', '-lod1', '-lod2', '-glow'):
                if n + tail in B: A[n + tail] = B[n + tail]
    os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump({'format': json.load(open(os.path.join(ROOT, 'models/southern/falls.json')))['format'], 'positionScale': SCALE, 'note': 'Furka: the Galenstock and what stands beside the road — tools/furka/kit.py', 'assets': A}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    import gzip; print({k: v['triangles'] for k, v in A.items()}, os.path.getsize(OUT) // 1024, 'KB,', len(gzip.compress(open(OUT, 'rb').read(), 6, mtime=0)) // 1024, 'KB zipped')


if __name__ == '__main__': main()
