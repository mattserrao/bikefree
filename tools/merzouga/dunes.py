#!/usr/bin/env python3
"""[merzouga treatment, 26 Dec 2026] The Erg Chebbi's skin (plan.py's dunes) as one field of heights in square tiles, fine by the road and coarse behind: models/merzouga/erg.bin.gz, drawn by js/world/toolbox/landscape/dune-field.js (scene "duneField").
    python3 tools/merzouga/dunes.py      (after ground.py; about two minutes)"""
import gzip, json, math, os, sys
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from merzouga import plan as P, way as W, ground
OUT = os.path.join(W.ROOT, 'models/merzouga/erg.bin.gz'); N, BIG, SMALLEST = 64, 2304., 288.; SCALE, BASE = .05, 640.; HOLE = -32768


def tiles():
    """squares split until each is no wider than its way from the road allows"""
    D = P.raster(); out = []; x0, z0 = P.BOX[0], P.BOX[2]
    def cut(x, z, s):
        q = np.linspace(0, s, 13); X, Z = np.meshgrid(x + q, z + q); far = float(W.near(X, Z)[0].min()); g = np.arange(0, s + 1, 10.); GX, GZ = np.meshgrid(x + g, z + g); d = P.look(D, GX, GZ)
        if d.max() < .5: return
        if s > SMALLEST and s > max(SMALLEST, far * .6): [cut(x + a * s / 2, z + b * s / 2, s / 2) for a in (0, 1) for b in (0, 1)]; return
        out.append((x, z, s))
    [cut(x0 + i * BIG, z0 + j * BIG, BIG) for i in range(int((P.BOX[1] - x0) / BIG) + 1) for j in range(int((P.BOX[3] - z0) / BIG) + 1)]; return out


def one(t):
    x, z, s = t; c = s / N; g = np.arange(-1, N + 2) * c; X, Z = np.meshgrid(x + g, z + g); d = P.dunes(X, Z) if c < 8 else P.look(P.raster(), X, Z)      # (one row more on every side: the loader reads the slope at the seam from it, then turns it down as an apron)
    if d.max() < .25: return None
    h = ground.floor(X, Z) + d - 1.0 * (1 - P.SM(.12, 1.3, d)); q = np.clip(np.round((h - BASE) / SCALE), -32000, 32000).astype(np.int64) - 5000; hid = d < .10; H = hid.copy(); H[1:] &= hid[:-1]; H[:-1] &= hid[1:]; H[:, 1:] &= hid[:, :-1]; H[:, :-1] &= hid[:, 1:]; return q, H


if __name__ == '__main__':
    T = tiles(); print(len(T), 'tiles', {s: sum(1 for t in T if t[2] == s) for s in sorted({t[2] for t in T})}); P.raster(); ground.plain([0.], [0.])
    with Pool() as p: R = p.map(one, T, 4)
    J, b = [], bytearray()
    for (x, z, s), r in zip(T, R):
        if r is None: continue
        q, H = r; lvl = int(np.median(q[~H])) if (~H).any() else 0; q = np.where(H, 0, q - lvl); d = np.diff(np.diff(q, axis=1, prepend=0), axis=0, prepend=0); assert abs(d).max() < 32768; d = np.where(d == HOLE, HOLE + 1, d).astype('<i2'); J.append([round(x, 1), round(z, 1), s / N, lvl, len(b)]); raw = d.view(np.uint8).reshape(-1, 2); b += raw[:, 0].tobytes() + raw[:, 1].tobytes() + np.packbits(H, axis=1).tobytes()
    la, lo = W.LA, W.LO; js = json.dumps({'format': 'bikefree-dunes-1', 'at': [la, lo], 'n': N, 'scale': SCALE, 'base': BASE, 'zero': 5000, 'tiles': J}, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'wb').write(gzip.compress(len(js).to_bytes(4, 'little') + js + bytes(b), 9, mtime=0)); print(len(J), 'tiles written', os.path.getsize(OUT) // 1024, 'KB')
