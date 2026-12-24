#!/usr/bin/env python3
"""[ghisallo treatment, 24 Dec 2026] The land shaped by hand (the owner: larger and closer than life). The Grigne across the lake stand a fifth higher; the lake ends in wooded shores where the baked ground stops (its water reaches no further), not in a flat brown plain.
Run once, in this order (it refuses a second time):
    python3 tools/build_terrain_grid.py ghisallo && python3 tools/far_cover.py ghisallo && python3 tools/far_terrain_route.py ghisallo && python3 tools/ghisallo/ground.py"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from ghisallo import way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); NOTE = 'tools/ghisallo/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def high(h, la, lo):
    """The Grigne: what stands over 700 m on the lake's east side, a fifth more        pure"""
    k = S(9.300, 9.335, lo) * S(9.56, 9.46, lo) * S(45.885, 45.915, la) * S(46.04, 46.00, la); return h + np.maximum(h - 700, 0) * .20 * k


def shape(h, la, lo): return way.benches(high(h, la, lo), la, lo)


def close(F, G):
    """The far grid's own lake, outside the baked ground: hills that rise from the water's edge."""
    n, c = F['n'], F['cellM']; H = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float) + F['base']; J, I = np.mgrid[0:n, 0:n]
    la = F['center'][0] + ((n - 1) / 2 - J) * c / 110540; lo = F['center'][1] + (I - (n - 1) / 2) * c / (111320 * math.cos(math.radians(F['center'][0])))
    H = high(H, la, lo); near = (np.abs(la - F['center'][0]) < .35) & (np.abs(lo - F['center'][1]) < .45); wet = (H < 206) & near
    out = np.maximum(np.maximum(la - G['north'], G['south'] - la) * 110540, np.maximum(lo - G['east'], G['west'] - lo) * 77400)      # metres outside the baked box
    up = 192 + 300 * S(-250, 2600, out) * (.75 + .25 * np.sin(I * .9 + J * .6)); H = np.where(wet & (out > -450), np.maximum(H, up), H); soft = ndimage.gaussian_filter(H, 1.1); H = np.where(ndimage.binary_dilation(wet, iterations=2) & (out > 200), soft, H)
    F['base'] = float(np.floor(H.min())); F['h'] = base64.b64encode(np.clip(np.round(H - F['base']), 0, 32767).astype('<i2').tobytes()).decode(); F['edits'] = [NOTE]; return F



def gardens():
    """The maps call the land round every house built-up, which the engine draws as bare plots with pale lines between them: within 420 m of the road it is meadow."""
    from far_cover import read, write
    p = os.path.join(ROOT, 'routes/scenes/ghisallo-places.bin.gz'); magic, H, body = read(p); L = H['landcover']
    if NOTE in H.get('provenance', {}).get('edits', []): return
    a = np.frombuffer(body, np.uint8, L['nx'] * L['ny']).reshape(L['ny'], L['nx']).copy(); J, I = np.nonzero(a == 10); r, *_ = way.W.near(L['north'] - (J + .5) * L['cellM'] / L['mlat'], L['west'] + (I + .5) * L['cellM'] / L['mlon']); k = r < 420; a[J[k], I[k]] = 4; write(p, magic, H, a.tobytes(), NOTE); print(int(k.sum()), 'cells of gardens')


if __name__ == '__main__':
    gardens()
    p = os.path.join(ROOT, 'routes/scenes/ghisallo-far.json'); F = json.load(open(p)); G = Grid(os.path.join(ROOT, 'routes/scenes/ghisallo-terrain.grid.bin.gz'))
    assert NOTE not in F.get('edits', []) and NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid and build the far land again first'
    json.dump(close(F, G.H), open(p, 'w'), separators=(',', ':')); G.each(shape); G.save(NOTE)
