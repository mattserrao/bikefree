#!/usr/bin/env python3
"""[iten treatment, 26 Dec 2026] The Elgeyo escarpment as one rides it. The survey's 30 m heights had rounded the cliffs into grass slopes: here the land breaks away beside the road in two great bays down which one sees the floor of the
Kerio Valley, the wall over the farms stands up again with a notch for its waterfall, and there is even ground for Tambach's street, its running track, the school, the runners' path and Iten's street.
Run on the grid as it was before this treatment (it refuses a second time):   git show 443573f12:routes/scenes/iten-terrain.grid.bin.gz > routes/scenes/iten-terrain.grid.bin.gz && python3 tools/iten/ground.py"""
import base64, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter
from iten import plan, way
PATH = os.path.join(way.ROOT, 'routes/scenes/iten-terrain.grid.bin.gz'); NOTE = 'tools/iten/ground.py'; FAR = 'routes/scenes/iten-far.json'


def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def noise(x, z, L, seed):
    """even noise about 0, waves of L metres, the same at a place on any grid        pure"""
    r = np.random.default_rng(seed).random((64, 64)); u, v = x / L + 100.3, z / L + 100.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); q = lambda m, n: r[m % 64, n % 64]
    return ((q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b) * 2 - 1


def bay(A, x, z, r, m, side, e, k=1.):
    """the land falls from the road's right-hand edge: a cliff, a ledge, a second cliff, scree, and a slope that runs out to the valley"""
    for a, b, deep in plan.DROPS:
        n1, n2 = noise(x, z, 210, 3), noise(x, z, 74, 4); q = np.maximum(0, r - 6.2) * (1 + (.26 * n1 + .16 * n2) * S(14, 60, r)); D = np.interp(q, [0, 2, 10, 24, 34, 62, 72, 92, 150, 230, 1700, 2600], [.006, .07, .34, .56, .58, .63, .84, .90, 1, 1.12, 2.55, 3.1]) * deep
        far = S(60, 700, r); span = S(a - 70 - 260 * far, a + 70 - 40 * far, m + 40 * n1 * far) * S(b + 70 + 260 * far, b - 70 + 40 * far, m + 40 * n1 * far); A = A + np.minimum(0, e - .3 - D - A) * span * (side > 0) * S(2700, 1900, r) * k
    return A


def wall(A, x, z, r, m, side, e):
    """the great wall over the farms: scree, a cliff, a ledge, a second cliff, up to the plateau that is there; at the waterfall it steps out towards the road, so that the water comes down a face that looks at the rider"""
    a, b = plan.WALL; calm = 1 - S(120, 40, np.abs(m - plan.FALL)) * S(260, 200, r); n1, n2, n3 = noise(x, z, 260, 7), noise(x, z, 90, 8), noise(x, z, 38, 9); out = S(plan.FALL - 14, plan.FALL + 16, m) * S(plan.FALL + 640, plan.FALL + 330, m)
    q = r + (34 * n1 + 17 * n2 + 6 * n3) * calm + 112 * out * S(30, 90, r) - 34 * S(plan.FALL - 170, plan.FALL - 60, m) * (1 - out); H = np.interp(q, [0, 40, 92, 124, 134, 172, 184, 226, 238, 276, 290, 430, 620], [0, 1.5, 22, 42, 108, 118, 182, 194, 252, 262, 314, 324, 328])      # (steps, as sandstone stands: a bluff, a ledge one could walk along, the next bluff)
    k = S(a - 160, a + 180, m) * S(b + 160, b - 180, m) * (side < 0); return A + np.maximum(0, e - .3 + H - A) * k * S(1150, 620, r) * S(14, 40, r)


def pad(A, L, m, right, along, out, y=None, soft=34., drop=0.):
    """even ground along × out round a place beside the road"""
    cx, cz = way.plan(m, right); i = way.idx(m); fx, fz = way.FX[i], way.FZ[i]; dx, dz = L['x'] - cx, L['z'] - cz; u, v = np.abs(dx * fx + dz * fz) - along / 2, np.abs(-dx * fz + dz * fx) - out / 2; d = np.hypot(np.maximum(0, u), np.maximum(0, v)); y = way.ele(m) if y is None else y
    return A + (y - drop - A) * S(soft, 4, d) * S(6, 11, L['r'])


def street(A, L, a, b, out=25., soft=30., right=None, tilt=0.):
    """ground level with the road beside it, for a street of houses or a path"""
    k = S(a - 45, a, L['m']) * S(b + 45, b, L['m']) * S(out + soft, out, L['r']) * (1 if right is None else (L['side'] == right)); return A + (L['e'] - .16 + tilt * L['r'] - A) * k


def rock(A, L):
    """the land behind each wall of rock is as high as the wall, uneven along it, and runs back into the hill; level ground before its foot"""
    n1, n2 = noise(L['x'], L['z'], 95, 21), noise(L['x'], L['z'], 41, 22)
    for a, b, sd, h in plan.ROCK: w = min(80, (b - a) * .42); k = S(a - 12, a + w, L['m']) * S(b + 12, b - w, L['m']) * (L['side'] == sd); r = L['r']; top = h * (1 + .30 * n1 + .14 * n2) * S(8, 17, r) + .10 * np.maximum(0, r - 18); A = A + (L['e'] - .3 - A) * k * S(10.5, 8, r); A = A + np.maximum(0, L['e'] - .3 + top - A) * k * S(150, 60, r)
    return A


def shape(A, L, far=False):
    x, z, r, m, side, e = (L[k] for k in ('x', 'z', 'r', 'm', 'side', 'e')); A = bay(A, x, z, r, m, side, e); A = wall(A, x, z, r, m, side, e)
    if far: return A
    # the brink above the last bends: the shoulder that stood before the view comes down to a line from the saddle to the lower road
    a, b = plan.BRINK; k = S(a - 30, a + 60, m) * S(b + 40, b - 30, m) * (side > 0) * S(7, 12, r); A = A + np.minimum(0, e - 1.2 - .62 * np.maximum(0, r - 9) - A) * k * S(130, 80, r)
    k = S(13640, 13760, m) * S(14330, 14180, m) * (side > 0) * S(6, 9, r); A = A + np.minimum(0, e - .8 - .30 * np.maximum(0, r - 8) - A) * k * S(330, 200, r)      # (no bank before the valley at the track)
    A = rock(A, L)
    for a, b, o, s in ((*plan.BIRETWO, 22, 30), (*plan.TOWN, 23, 26), (*plan.ITEN, 72, 60)): A = street(A, L, a, b, o, s)
    for a, b, sd, lat, w, _ in plan.PATHS: A = street(A, L, a, b, lat + w / 2 + 2.2, 13, right=1 if sd == 'right' else -1)
    k = S(20140, 20260, m) * S(20840, 20740, m) * (side < 0) * S(7, 12, r); A = A + np.minimum(0, e + 1.5 + .16 * r - A) * k * S(150, 105, r)      # (the scree lies low where one looks up at the waterfall)
    T = plan.TRACK; A = pad(A, L, T['m'], T['right'], T['straight'] + 2 * T['r'] + 26, 2 * T['r'] + 26, drop=1.5, soft=46); T = plan.SCHOOL; A = pad(A, L, T['m'], T['right'], T['along'] + 8, T['out'] + 8, soft=26, y=way.ele(T['m']) + .4)
    for q in plan.DECKS: cx, cz = way.plan(q, 12.2); i = way.idx(q); dx, dz = x - cx, z - cz; u, v = np.abs(dx * way.FX[i] + dz * way.FZ[i]), np.abs(-dx * way.FZ[i] + dz * way.FX[i]); A = A + np.minimum(0, way.ele(q) - 2.2 - A) * S(13, 8.5, u) * S(9.5, 5, v) * S(5.6, 8, r)      # (no ground through the look-outs' floors)
    for q, sd in plan.STOPS: A = pad(A, L, q, sd * 14, 24, 13, soft=16)      # (level ground under the roadside shops)
    for q, right, al, o in plan.PADS: A = pad(A, L, q, right, al, o, soft=20)
    P = way.plan(way.END); d = np.hypot(x - P[0], z - P[1]); b = np.degrees(np.arctan2(x - P[0], -(z - P[1]))) % 360; A = A + np.minimum(0, way.ele(way.END) + 38 - .138 * d - A) * S(84, 92, b) * S(120, 112, b) * S(500, 620, d) * S(3200, 2400, d) * S(12, 40, r)      # (from over the square one sees down the street, past the brink and to the valley's floor)
    A = A + (way.ele(way.END) - .2 - A) * S(150, 60, d) * S(8, 12, r) * .9      # (the square past the line)
    return A


def lay(H, ny, nx):
    la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; x, z = way.xz(np.broadcast_to(la, (ny, nx)), np.broadcast_to(lo, (ny, nx))); r, m, side, e = way.near(x, z); return dict(x=x, z=z, r=r, m=m, side=side, e=e)


def main():
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: check the grid out first'
    A = full(G); H = G.H; ny, nx = A.shape; L = lay(H, ny, nx); B = A.copy(); hole = B < 900; B[hole] = median_filter(B, 9)[hole] if hole.sum() < 4000 else np.maximum(B[hole], 1000); print('holes mended', int(hole.sum())); D = shape(B, L) - A; D = np.where(L['r'] < 6, 0, D); D = np.round(gaussian_filter(D, .6) * S(9, 30, L['r']) + D * (1 - S(9, 30, L['r'])), 2)
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); G.save(NOTE); print('raised', D.max().round(1), 'cut', D.min().round(1), 'cells changed', int((np.abs(D) > 1).sum()))
    d = json.loads(subprocess.check_output(['git', '-C', way.ROOT, 'show', f'443573f12:{FAR}'])); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; la0, lo0 = d['center']; x, z = np.meshgrid(q, q); la, lo = la0 - z / way.K, lo0 + x / (way.K * np.cos(np.radians(la0))); X, Z = way.xz(la, lo); r, m, side, e = way.near(X, Z)
    f = lambda k, w: noise(X, Z, w, k); far = S(12500, 17500, X); ridge = 1 - np.abs(f(41, 5200) * .7 + f(42, 2300) * .3) * 1.5; up = np.maximum(0, h - 1180) * .55 + 620 * np.clip(ridge, 0, 1) ** 1.5 * S(15500, 20500, X) * S(46000, 34000, X); h = h + up * far      # (the Tugen Hills across the valley: higher, with crests, so that the floor lies between two walls)
    h2 = shape(h, dict(x=X, z=Z, r=r, m=m, side=side, e=e), far=True); d['h'] = base64.b64encode(np.clip(np.round(h2 - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d['shaped'] = NOTE; json.dump(d, open(os.path.join(way.ROOT, FAR), 'w'), separators=(',', ':')); print('far land: cut at most', (h2 - h).min().round(), 'raised', (h2 - h).max().round())


if __name__ == '__main__': main()
