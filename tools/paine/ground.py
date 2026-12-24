#!/usr/bin/env python3
"""[paine treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the mountain under the Horns and the Towers raised, the summit that hid the Towers lowered (massif.py shoulders), and the open
country of km 4–18 given its moraines, hollows and rock steps in place of one smooth hill after another (steppe).
Run once after tools/build_terrain_grid.py paine, tools/relief.py paine and tools/far_terrain_route.py paine (it refuses a second time):   python3 tools/paine/ground.py"""
import base64, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from sea_slope import Way
from paine import massif
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); PATH = os.path.join(ROOT, 'routes/scenes/paine-terrain.grid.bin.gz'); NOTE = 'tools/paine/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
KM = [(1200, 18900, 1.0), (20400, 27000, .55)]      # (from, to, how strong)


def noise(x, y, cell, seed):
    """smooth noise, −1 to 1, by the metre: the same in the coarse grid and the fine        pure"""
    i, j = np.floor(x / cell), np.floor(y / cell); u, v = x / cell - i, y / cell - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    def h(a, b): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + seed * 1442695041) & 0x7fffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def steppe(x, y, h, r, m, water):
    """Humps and hollows of old moraine, combed long by the ice and the west wind, and steps of bare rock on the higher ground; none on the road's strip, near water, nor on the great slopes."""
    on = np.zeros(h.shape)
    for a, b, k in KM: on = np.maximum(on, k * S(a - 300, a + 300, m) * S(b + 300, b - 300, m))
    on = on * S(16, 70, r) * S(2600, 1500, r) * water; wx, wy = x + 60 * noise(x, y, 420, 5), y + 60 * noise(x, y, 420, 6)
    long = noise(wx / 2.1, wy, 95, 1); hump = 7.5 * np.maximum(0, long + .1) ** 1.2 + 3.2 * noise(wx / 1.7, wy, 41, 2) + 11 * noise(wx, wy, 300, 3); q = noise(wx / 1.8, wy, 170, 4); step = 9 * S(.18, .30, q) + 6 * S(.46, .54, q)      # (roches moutonnées: a smooth back, a broken lee)
    return h + on * (hump * S(18, 120, r) + step * S(26, 90, r))


# Lake Nordenskjöld shown: the hillside on the right falls away to it where the road looks at the Horns (the slope's fall per metre, how far out it holds, over how far it lets go)
FALLS = [dict(a=19000, b=20450, fall=.040, reach=2200, off=700, ease=420), dict(a=20700, b=22150, fall=.105, reach=1500, off=900, ease=420)]


def fall(h, r, m, side, road, q):
    on = S(q['a'], q['a'] + q['ease'], m) * S(q['b'], q['b'] - q['ease'], m) * (side > 0) * S(q['reach'] + q['off'], q['reach'], r) * S(10, 40, r); plane = np.maximum(road - .4 - q['fall'] * np.maximum(r - 10, 0), 68 + .004 * r); return h - np.maximum(0, h - plane) * on * .96


def gap(x, y, h, r, way):
    """The ridge between the finish and Lake Nordenskjöld opened, a broad low valley as at the Salto Grande, so that the last look back is at the Horns and the Towers over the water, not at a hill."""
    la, lo = way.at(way.total - 20); X, Y = massif.xy(la, lo); e = way.ele(way.total - 20); d = np.hypot(x - X, y - Y); b = (np.degrees(np.arctan2(x - X, y - Y)) + 180) % 360 - 180      # (compass bearing, −180 to 180)
    side = S(-33, -19, b) * S(25, 11, b); cap = e + 3 - .008 * d + 5 * noise(x, y, 210, 8) + 3 * noise(x, y, 70, 9); k = side * S(70, 240, r) * S(90, 260, d) * S(3000, 2300, d); return np.where(h > cap, h + (cap - h) * k, h)


def far():
    """The coarse land beyond the grid, which the phones' version draws over it 8 km from the road: the same mountain, a little under the fine one, or the old summit covers the Towers there."""
    p = os.path.join(ROOT, 'routes/scenes/paine-far.json'); d = json.load(open(p)); assert NOTE not in d.get('edits', []), 'already shaped: git checkout the far land first'
    n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q); la = d['center'][0] + Z[::-1] / 110540; lo = d['center'][1] + X / (111320 * np.cos(np.radians(d['center'][0])))
    x, y = massif.xy(la, lo); near = np.hypot(x - 1500, y - 1500); s = massif.shoulders(x, y, h); k = S(14000, 11000, near); out = h + (s - 90 - h) * k; out = np.where(h < 80, h, np.maximum(out, 40))
    d['h'] = base64.b64encode(np.clip(np.round(out - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d.setdefault('edits', []).append(NOTE); json.dump(d, open(p, 'w'), separators=(',', ':'))


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: git checkout the grid first'
    way = Way('paine'); H = G.H; lk = H['lakes']; mask = np.zeros(lk['nx'] * lk['ny'], np.int32); i = 0
    v = lk['rle']
    for k in range(0, len(v), 2): n = v[k + 1]; mask[i:i + n] = v[k]; i += n
    from scipy import ndimage
    dist = ndimage.distance_transform_edt(mask.reshape(lk['ny'], lk['nx']) == 0) * lk['cellM']
    ids = mask.reshape(lk['ny'], lk['nx']); inside = ndimage.distance_transform_edt(ids > 0) * lk['cellM']; level = np.zeros(ids.max() + 1); level[[q['id'] for q in lk['list']]] = [q['level'] for q in lk['list']]
    def fn(h, la, lo):
        la, lo = np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape); x, y = massif.xy(la, lo); r, m, side, road = (q.reshape(h.shape) for q in way.near(la, lo))
        j = (H['north'] - la) / (H['north'] - H['south']) * (lk['ny'] - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (lk['nx'] - 1); d = ndimage.map_coordinates(dist, [j, i], order=1, mode='nearest')
        # (a lake's bed lies under its water: the rough survey stood through it in brown shards at the Lagunas Mellizas)
        jj, ii = np.clip(np.round(j).astype(int), 0, lk['ny'] - 1), np.clip(np.round(i).astype(int), 0, lk['nx'] - 1); n = ids[jj, ii]; deep = ndimage.map_coordinates(inside, [j, i], order=1, mode='nearest'); h = np.where((n > 0) & (r > 14), np.minimum(h, level[n] - np.clip((deep - 8) * .09, .25, 7)), h)
        h = gap(x, y, h, r, way)
        for q in FALLS: h = fall(h, r, m, side, road, q)
        out = steppe(x, y, h, r, m, S(25, 140, d)); far = np.hypot(x - 1500, y - 1500) < 14000; far &= (r > 5200) & (d > 30); s = np.where(far, massif.shoulders(x, y, h), h); return np.where(far, out + (s - h) * S(5200, 6400, r) * S(30, 260, d), out)
    G.each(fn); G.save(NOTE); far()


if __name__ == '__main__': main()
