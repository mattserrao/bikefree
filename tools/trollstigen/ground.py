#!/usr/bin/env python3
"""[trollstigen treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: a bed cut for Stigfossen (foss.py), the mountain raised under the troll peaks (peaks.py), a knoll over the tunnel at Åndalsnes, the far land for the phones likewise.
Run once on the committed grid (it refuses a second time):   git checkout origin/main -- routes/scenes/trollstigen-terrain.grid.bin.gz routes/scenes/trollstigen-far.json routes/scenes/trollstigen-places.bin.gz && python3 tools/trollstigen/ground.py"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from trollstigen import foss, peaks, way
PATH = os.path.join(way.ROOT, 'routes/scenes/trollstigen-terrain.grid.bin.gz'); FAR = os.path.join(way.ROOT, 'routes/scenes/trollstigen-far.json'); NOTE = 'tools/trollstigen/ground.py'; S = peaks.S


def bed(x, z, h, r):
    """Stigfossen's bed: the ground some metres under the rock that is drawn over it, back to the hillside at the rock's rim        pure"""
    s, u = foss.along(x, z); L = np.array(foss.LINE, float); on = (s > L[0, 0]) & (s < L[-1, 0]); low = np.full(h.shape, 1e9)
    for d in (-14, -7, 0, 7, 14): low = np.minimum(low, np.interp(s + d, L[:, 0], L[:, 1]))      # (its cells are 10 m wide: always the lower ledge)
    reach = np.where(u < 0, np.interp(s, L[:, 0], L[:, 3]), np.interp(s, L[:, 0], L[:, 4])); e = np.abs(u) / reach; want = low - 5 + .10 * np.maximum(0, np.abs(u) - 8)
    k = S(.92, .62, e) * S(L[0, 0], L[0, 0] + 30, s) * S(L[-1, 0], L[-1, 0] - 40, s) * S(6.5, 13, r); return np.where(on, h + (np.minimum(h, want) - h) * k, h)


def knoll(x, z, h, r, m):
    """Vangen's tunnel goes through something: a rounded rock knoll over it, down to the lawns on both sides        pure"""
    i = int(720); cx, cz, fx, fz = way.X[i], way.Z[i], way.FX[i], way.FZ[i]; a, b = (x - cx) * fx + (z - cz) * fz, -(x - cx) * fz + (z - cz) * fx; d = np.sqrt((a / 27) ** 2 + (np.maximum(0, np.abs(b) - 12) / 34) ** 2); top = way.E[i] + 15.5 + 1.6 * np.sin(x / 9.) * np.cos(z / 11.); return np.maximum(h, h + (top - h) * S(1.0, .30, d))


def shape(x, z, h):
    r, m, e = way.near(x, z); h0 = h; h = np.where(r > 420, peaks.shoulders(x, z, h), h); h = h0 + (h - h0) * S(420, 700, r); return knoll(x, z, bed(x, z, h, r), r, m)


def far():
    d = json.load(open(FAR)); assert NOTE not in d.get('edits', []), 'already shaped: check the far land out first'
    n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); x, z = way.xz(d['center'][0] - Z / 110540, d['center'][1] + X / (111320 * np.cos(np.radians(d['center'][0]))))
    out = peaks.shoulders(x, z, h); d['h'] = base64.b64encode(np.clip(np.round(out - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(FAR, 'w'), separators=(',', ':'))


def gardens():
    """The map calls the land round every house built-up, which the engine draws as plots with pale lines between them: along this road it is meadow (as at Ghisallo)."""
    from far_cover import read, write
    p = os.path.join(way.ROOT, 'routes/scenes/trollstigen-places.bin.gz'); magic, H, body = read(p); L = H['landcover']
    if NOTE in H.get('provenance', {}).get('edits', []): return
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); r, *_ = way.near(*way.xz(L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon'])); k = r < 600; a[J[k], I[k]] = 4
    J, I = np.mgrid[0:L['ny'], 0:L['nx']]; x, z = way.xz(L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']); h, _, up = peaks.rock(x, z); r, *_ = way.near(x, z); a[(h > -1e8) & (up > -.9) & (r > 260)] = 7      # (bare rock under the peaks: grass stood on sheer walls in the phones' version)
    write(p, magic, H, a.tobytes(), NOTE); print(int(k.sum()), 'cells of gardens')


if __name__ == '__main__':
    gardens()
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    G.each(lambda h, la, lo: shape(*way.xz(np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape)), h)); G.save(NOTE); far()
