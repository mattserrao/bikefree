#!/usr/bin/env python3
"""The traced light made ready for the game: single bright specks taken out, then packed. pack.py traced.bin models/velodrome/light.gz.bin"""
import gzip, sys, numpy as np
NX, NY, NZ = 96, 14, 36
b = np.fromfile(sys.argv[1], np.uint8).reshape(NZ, NY, NX, 16).copy()
f = b.astype(np.float32); P = np.pad(f, ((1, 1), (1, 1), (1, 1), (0, 0)), 'edge')
near = np.stack([P[1 + dz:NZ + 1 + dz, 1 + dy:NY + 1 + dy, 1 + dx:NX + 1 + dx] for dx, dy, dz in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (0, 0, 0)]])
med = np.median(near, 0)
for g in (0, 8):
    lum, m = f[..., g:g + 3].mean(-1), med[..., g:g + 3].mean(-1); bad = lum > m * 1.22 + 6
    print('specks', int(bad.sum()), 'of', bad.size)
    for c in range(8):
        if g + c != 3: f[..., g + c] = np.where(bad, med[..., g + c], f[..., g + c] * .55 + med[..., g + c] * .45)
o = np.clip(f + .5, 0, 255).astype(np.uint8)
# four blocks after one another: lamps, their way, glow, its way (they pack better so)
raw = b''.join(o[..., k:k + 4].tobytes() for k in (0, 4, 8, 12)); z = gzip.compress(raw, 9, mtime=0); open(sys.argv[2], 'wb').write(z); print(len(raw), '->', len(z))
