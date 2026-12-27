#!/usr/bin/env python3
"""[snaefell treatment, 26 Dec 2026] The island drawn in round its mountain road:
  coast     the sea comes to about 4.5 km from the road (the owner's choice), ragged: bays, heads, low cliffs; Douglas Bay a crescent below the finish
  tram      a level shelf beside the road from the Verandah to the Bungalow for the mountain tram, and a flat place for its station
  yards     flat ground where the inn, the farm houses and the huts stand
Always starts from the land as it was built before this treatment (commit BASE):   python3 tools/snaefell/ground.py"""
import base64, json, math, os, subprocess, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from snaefell import way
BASE = '21511e9'; PATH, FAR = (os.path.join(way.ROOT, 'routes/scenes', f) for f in ('snaefell-terrain.grid.bin.gz', 'snaefell-far.json'))
TRAM = (9290, 11480, 13.0)      # from, to, metres left of the road
BAY = dict(m=21900, left=1750, r=1050)      # Douglas Bay: a circle of water, its middle so far left of the road at m
# yards: metre, metres right (− left), radius, height over the road
YARDS = [(11425, 27, 34, -.9), (17215, -34, 36, .25), (17190, 26, 24, .1), (4560, -26, 13, 1.1), (8055, -24, 11, 1.4), (13985, -22, 14, .5), (18330, -26, 20, .5), (18960, 27, 20, .5), (19560, -30, 22, .3), (7190, -18, 12, 1.2), (15320, 18, 11, -3.2), (3706, -24, 17, 1.4), (4330, 17, 11, -.8), (5420, -21, 12, 1.4), (6080, 17, 9, -3.4), (16372, -17, 13, .8)]


def S(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


_n = {}
def noise(x, z, size, seed):
    """soft noise, about −1…1, its lumps `size` metres wide        pure"""
    if seed not in _n: q = gaussian_filter(np.random.default_rng(seed).standard_normal((256, 256)), 2, mode='wrap'); _n[seed] = q / (2.1 * q.std())
    return map_coordinates(_n[seed], [np.asarray(z) / size * 4 % 256, np.asarray(x) / size * 4 % 256], order=1, mode='grid-wrap')


def shore(x, z, r, m, side):
    """metres of land left before the sea (minus: that far out)"""
    T = 4450 + 620 * noise(x, z, 2300, 7) + 210 * noise(x, z, 760, 8) + 70 * noise(x, z, 240, 9)
    bx, bz = way.plan(BAY['m'], -BAY['left']); d = np.hypot(x - bx, z - bz) - BAY['r'] - 26 * noise(x, z, 420, 10)
    # beyond the bay the open sea: a wedge that widens away from the road
    fx, fz = way.plan(BAY['m'], 0); ux, uz = bx - fx, bz - fz; L = math.hypot(ux, uz); ux, uz = ux / L, uz / L; a = (x - bx) * ux + (z - bz) * uz; b = np.abs((x - bx) * -uz + (z - bz) * ux); w = np.where(a > 0, b - BAY['r'] - a * .55, 9e9)
    return np.minimum(np.minimum(T - r, d), w)


def land(h, x, z, far=False):
    r, m, side, road = way.near(x, z); left = shore(x, z, r, m, side); sea = h <= .4; bay = np.hypot(x - way.plan(BAY['m'], -BAY['left'])[0], z - way.plan(BAY['m'], -BAY['left'])[1])
    # the hills come down towards the new shore, then a cliff of 12 to 45 m; a beach at the bay
    k = .10 + .90 * S(0, 2300, left); hills = h * np.where(r < 1500, 1, k + (1 - k) * S(2100, 1500, r)); lip = np.where(bay < BAY['r'] + 900, 1.2 + np.maximum(left, 0) * .045, 14 + 16 * (1 + noise(x, z, 900, 12)) + np.maximum(left, 0) * .04)
    near = S(900, 0, left); o = np.where(left > 0, hills * (1 - near) + np.minimum(hills, 1e9) * near, h); o = np.where((left > 0) & (left < 900) & ~sea, np.maximum(np.minimum(o, lip + (o - lip) * S(0, 900, left)), 1.0), o)
    out = -4 - np.minimum(-left, 900) * .045; o = np.where(left <= 0, np.minimum(o, 0. if far else out), o)
    return np.where(sea, np.where(left <= 0, np.minimum(h, out), h), o) if not far else np.where(sea & (left > 0), h, o)


def open_west(h, x, z):
    """from the top the land falls to the western sea without a hill in the way; from the moor before it most of it does"""
    r, m, side, road = way.near(x, z); k = np.maximum(S(12150, 12500, m) * S(15450, 15000, m), .62 * S(4300, 4900, m) * S(9000, 8500, m)) * (side > 0) * S(260, 620, r)
    # the line from the saddle to the shore, a little under it, rough as land is
    cap = road - 6 - r * .074 + 9 * noise(x, z, 700, 14) + 4 * noise(x, z, 260, 15); over = h - cap; w = 14.; soft = np.where(over > w, over, np.where(over > -w, (over + w) ** 2 / (4 * w), 0)); return np.where(h > 1, np.maximum(h - soft * k, np.minimum(h, 3.)), h)


def bench(h, x, z):
    r, m, side, road = way.near(x, z); lat = r * side; o = h.copy()
    a, b, l0 = TRAM; on = S(a - 60, a + 60, m) * S(b + 50, b - 30, m); want = road - 1.05; d = np.abs(lat + l0); k = on * S(13, 4.5, d); o = o + (want - o) * k
    for ym, yr, rad, up in YARDS:
        yx, yz = way.plan(ym, yr); d = np.hypot(x - yx, z - yz); o = o + (way.ele(ym) + up - o) * S(rad * 1.75, rad, d) * S(5.2, 9.5, r)
    return o


def main():
    for p in (PATH, FAR): open(p, 'wb').write(subprocess.check_output(['git', '-C', way.ROOT, 'show', f'{BASE}:{os.path.relpath(p, way.ROOT)}']))
    G = Grid(PATH)
    def fn(h, la, lo):
        x, z = way.xz(la, lo); x, z = np.broadcast_arrays(x, z); r = way.near(x, z)[0]; o = np.where(r > 700, land(h, x, z), h); o = open_west(o, x, z); return bench(o, x, z)
    G.each(fn); waters(G.H['lakes']); G.save('tools/snaefell/ground.py')
    F = json.load(open(FAR)); n = F['n']; H = np.frombuffer(base64.b64decode(F['h']), '<i2').reshape(n, n).astype(float); c = way.xz(*F['center']); j, i = np.mgrid[0:n, 0:n]; x = c[0] + (i - n // 2) * F['cellM']; z = c[1] + (j - n // 2) * F['cellM']; r = way.near(x, z)[0]
    o = land(H + F['base'], x, z, far=True); o = np.where(r > 30000, H + F['base'], open_west(o, x, z)); F['h'] = base64.b64encode(np.clip(np.round(o - F['base']), 0, 32767).astype('<i2').tobytes()).decode(); json.dump(F, open(FAR, 'w'), separators=(',', ':')); print('far land', int((H > 0).sum()), '→', int((o > 0).sum()), 'cells of land')


def waters(L):
    """the survey calls some of the sea and the wet plain a lake, four metres up: only the reservoirs in the hills stay        changes L"""
    good = {q['id'] for q in L['list'] if q['level'] > 60 and float(shore(*(np.array([v]) for v in way.xz(q['lat'], q['lon'])), *(np.array([v]) for v in np.ravel(way.near(*(np.array([v]) for v in way.xz(q['lat'], q['lon'])))[:3])))[0]) > 250}
    out = []
    for v, n in zip(L['rle'][::2], L['rle'][1::2]):
        v = v if v in good else 0
        if out and out[-2] == v: out[-1] += n
        else: out += [v, n]
    L['rle'] = out; L['list'] = [q for q in L['list'] if q['id'] in good]; print('lakes kept', [q.get('name', q['lat']) for q in L['list']])


if __name__ == '__main__': main()
