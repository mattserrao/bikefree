#!/usr/bin/env python3
"""Kerbrume's borrowed kit (user, 5 Dec 2026: "reuse the copious assets made for NYC and Osnabrück, making only a few new
ones"): the pieces the town uses, copied out of the Osnabrück and NYC Blender kits into one file,
models/longvalley/kerbrume.json — so Long Valley loads ~1 MB, not the eight source kits (~14 MB).

The pieces keep their own colours (user: "use as they are"); only their frame changes, so the town's builder
(js/world/toolbox/landmarks/longvalley/town.js) can place them by a spot and a facing:
  - centred on their footprint (x, z), the ground at y = 0 as in the source;
  - "house" pieces (the Altstadt's gable houses, Steinwerk, Ledenhof, Stadtwaage): turned so the ridge runs along z
    and the front — the gable end with the most detail (doors, windows, sills) — faces +z; the frontage is x;
  - the others: their long axis along x.
Each asset carries "bbox" ([x0, y0, z0, x1, y1, z1], metres, in the new frame) for the placements
(tools/longvalley/placements/town.py). LOD0 only: the landmarks are one merged draw built once.

    python3 tools/longvalley/slice_kerbrume.py
"""
import base64, json, math, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCALE = 50   # positionScale (Int16: ±655 m)

# source kit → [(source name, kind)]  (kind: 'house' turned by its gable; 'piece' by its long axis; 'keep' as it is)
PICK = {
    'models/osnabrueck/altstadt.json': [('os_altstadt_marien', 'piece'), ('os_altstadt_rathaus', 'piece'), ('os_altstadt_brunnen', 'keep')]
    + [(f'os_altstadt_giebel_{n}', 'house') for n in (846, 847, 848, 851, 852, 853, 854, 855, 857, 858)],
    'models/osnabrueck/town2.json': [('os_town2_kleinekirche', 'piece'), ('os_town2_stadtwaage', 'house'), ('os_town2_steinwerk', 'house'),
                                     ('os_town2_ledenhof', 'house'), ('os_town2_pluemersturm', 'keep'), ('os_town2_hellingsturm', 'keep')],
    'models/osnabrueck/gates.json': [('os_gates_bucksturm', 'keep')],
    'models/osnabrueck/schoeller.json': [('os_schoeller_silos', 'piece'), ('os_schoeller_chimney', 'keep'), ('os_schoeller_tower', 'keep'),
                                         ('os_schoeller_boiler', 'keep'), ('os_schoeller_mill6', 'piece'), ('os_schoeller_mill2', 'piece'),
                                         ('os_schoeller_yard', 'piece')],
    'models/osnabrueck/west.json': [('os_west_tent', 'piece'), ('os_west_beerset', 'keep'), ('os_west_kiosk', 'keep'), ('os_west_bauwagen', 'piece'),
                                    ('os_west_deckchair', 'keep'), ('os_west_shopsign', 'keep')],
    'models/osnabrueck/ends.json': [('os_ends_parasol', 'keep'), ('os_ends_bench', 'keep')],
    'models/nyc/alive.json': [('nyc_bench', 'keep'), ('nyc_bin', 'keep'), ('nyc_cart_pretzel', 'keep'), ('nyc_cart_icecream', 'keep'),
                              ('nyc_cart_hotdog', 'keep'), ('nyc_pedicab', 'keep')],
    'models/nyc/edges.json': [('nyc_lamp-lod1', 'keep')],   # (the lamp's LOD1, 395 triangles: ~90 of them line the boulevard)
    'models/nyc/stone.json': [('nyc_parapet', 'keep'), ('nyc_pier', 'keep')],
    'models/nyc/frontrow.json': [('nyc_fr_awning', 'keep')],
}


def dec(s, t): return np.frombuffer(base64.b64decode(s), t)
def enc(a): return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def frame(P, kind):
    """The 2 × 2 rotation (x, z) and the centre for a piece's new frame."""
    xz = P[:, [0, 2]]
    if kind == 'keep':
        return np.eye(2), (xz.min(0) + xz.max(0)) / 2
    c = xz.mean(0)
    w, v = np.linalg.eigh(np.cov((xz - c).T))
    ax = v[:, np.argmax(w)]                                   # the long axis
    if kind == 'house':
        top = P[:, 1] > P[:, 1].min() + 0.82 * (P[:, 1].max() - P[:, 1].min())
        t = xz[top] - c
        spread = [np.ptp(t @ v[:, k]) for k in (0, 1)]
        ridge = v[:, int(np.argmax(spread))]                  # the ridge's direction (the top's longest spread)
        s = (xz - c) @ ridge
        lo, hi = s.min(), s.max()
        front = 1 if (s > hi - 1.0).sum() >= (s < lo + 1.0).sum() else -1   # the end with more detail
        z = ridge * front                                     # new +z: toward the front
        x = np.array([z[1], -z[0]])                           # (x, z) right-handed with y up: x = z turned −90°
        R = np.stack([x, z])                                  # rows: new x, new z
    else:
        x = ax; z = np.array([-x[1], x[0]])
        R = np.stack([x, z])
    return R, c


def main():
    out = {'format': 'bikefree-scenery-1', 'positionScale': SCALE,
           'note': 'Long Valley · Kerbrume: pieces borrowed from the Osnabrück and NYC kits, own colours, recentred '
                   '(tools/longvalley/slice_kerbrume.py). Osnabrück footprints © OpenStreetMap contributors (ODbL).',
           'assets': {}}
    for src, items in PICK.items():
        d = json.load(open(os.path.join(ROOT, src)))
        sc = d.get('positionScale', 100)
        for name, kind in items:
            a = d['assets'][name]
            P = dec(a['position'], np.int16).reshape(-1, 3).astype(np.float64) / sc
            N = dec(a['normal'], np.int8).reshape(-1, 3).astype(np.float64)
            R, c = frame(P, kind)
            xz = (P[:, [0, 2]] - c) @ R.T
            Q = np.stack([xz[:, 0], P[:, 1], xz[:, 1]], 1)
            nxz = N[:, [0, 2]] @ R.T
            M = np.stack([nxz[:, 0], N[:, 1], nxz[:, 1]], 1)
            # (a turn that flips handedness would turn the triangles inside out: R is a rotation, det +1)
            if np.linalg.det(R) < 0: raise SystemExit(f'{name}: reflection')
            q = np.clip(np.round(Q * SCALE), -32768, 32767).astype(np.int16)
            out['assets'][f'kb_{name.replace("-lod1", "")}'] = {
                'position': enc(q), 'normal': enc(np.clip(np.round(M), -127, 127).astype(np.int8)), 'color': a['color'],
                'triangles': len(q) // 3, 'bbox': [round(float(v), 2) for v in (*Q.min(0), *Q.max(0))]}
    path = os.path.join(ROOT, 'models', 'longvalley', 'kerbrume.json')
    json.dump(out, open(path, 'w'), separators=(',', ':'))
    tris = sum(v['triangles'] for v in out['assets'].values())
    print(f"  wrote models/longvalley/kerbrume.json: {len(out['assets'])} pieces, {tris} triangles, {os.path.getsize(path) / 1024:.0f} KB")


if __name__ == '__main__':
    main()
