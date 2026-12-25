#!/usr/bin/env python3
"""[amalfi treatment, 24 Dec 2026] The land shaped by hand. The survey's 30 m heights turn this coast into green slopes: here the ground on the sea side falls straight from the wall to the water, with buttresses and gullies in it, boulders at its foot;
the Fiordo di Furore is a gorge 24 m wide with a beach in it; two headlands stand high enough for a tunnel. The map's houses that lose their ground go out of the places file.
Always starts from the grid as built (git: BASE), so it can be run again:   python3 tools/amalfi/ground.py && python3 tools/amalfi/towns.py && python3 tools/newfive_scenes.py amalfi"""
import gzip, json, math, os, struct, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from amalfi import way as W
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BASE = 'b72c281fd4384c53bffabdafdbd4b87b418682ff'; GRID = 'routes/scenes/amalfi-terrain.grid.bin.gz'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
X = lambda la, lo: ((lo - 14.55) * W.KX, (la - 40.63) * W.R)

# where the road hangs over the water: from, to, how steep (metres down for each metre out)
CLIFFS = [(590, 930, .85), (1010, 3330, 2.1), (3820, 6090, 2.1), (6600, 7010, 2.3), (7790, 8900, 2.2), (9130, 14330, 2.4), (14760, 16060, 2.3)]
# rock knobs over the water where the old watchtowers stand: metre, metres right of the road, how high over it, how wide on top
KNOBS = [(1046, 30, -7, 8), (2890, 32, -9, 8), (8606, 36, -13, 8), (12470, 40, -11, 9), (15080, 36, -15, 8)]
HUMPS = [(3380, 3760, 95), (7080, 7180, 60)]
BRIDGE = 10518; TUNNELS = [(9022, 9056), (10572, 10604)]


def noise(x, y, w, seed=0): return np.sin(x / w + seed + 1.7 * np.sin(y / w * .7 + seed * 2)) * .5 + np.sin(y / w * 1.3 + 2 * np.sin(x / w * .6 + seed)) * .5


def sampler(G):
    H, F = G.H, G.H['fine']; ny, nx, bl, bnx = F['ny'], F['nx'], F['block'], F['bnx']; B = {b: k for k, b in enumerate(F['blocks'])}; st = H['coarse']['step']
    def h(la, lo):
        j = (H['north'] - la) / (H['north'] - H['south']) * (ny - 1); i = (lo - H['west']) / (H['east'] - H['west']) * (nx - 1); k = B.get(int(j // bl) * bnx + int(i // bl)); A, y, x = (G.coarse, j / st, i / st) if k is None else (G.fine[k], j % bl, i % bl)
        a, b = min(int(y), A.shape[0] - 2), min(int(x), A.shape[1] - 2); v, u = y - a, x - b; return float(A[a, b] * (1 - v) * (1 - u) + A[a + 1, b] * v * (1 - u) + A[a, b + 1] * (1 - v) * u + A[a + 1, b + 1] * v * u)
    return h


def original():
    p = os.path.join('/', 'dev', 'shm', 'amalfi-before.gz'); open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{GRID}'], cwd=ROOT, capture_output=True, check=True).stdout); G = Grid(p); os.remove(p); return G


def strength(h):
    """How much of the cliff each 10 m of road gets: all where the sea is within 380 m on the right, none past 520 (a headland, a side valley)."""
    ms = np.arange(0, W.END + 1, 10.); d = np.array([next((r for r in range(6, 640, 6) if h(*W.at(m, r)) < .5), 640) for m in ms]); k = S(520, 380, ndimage.median_filter(d, 9)); on = np.zeros(len(ms)); steep = np.full(len(ms), 2.2)
    for a, b, q in CLIFFS: on = np.maximum(on, S(a - 5, a + 45, ms) * S(b + 5, b - 45, ms)); steep[(ms >= a) & (ms <= b)] = q
    return ms, ndimage.gaussian_filter1d(k, 2.5) * on, ndimage.gaussian_filter1d(steep, 3)


GORGE = None
def gorge():
    """The fjord's middle line from the open sea to its head: (x, y, metres from the bridge inland, half its width at the water, the bed)."""
    b = W.head(BRIDGE); la, lo = W.at(BRIDGE); x0, y0 = X(la, lo); inland = math.radians(b - 90); fx, fy = math.sin(inland), math.cos(inland); rx, ry = fy, -fx; out = []
    for t in np.arange(-70, 380, 4.):
        side = 0 if t < 20 else 10 * math.sin((t - 20) / 62) + .00055 * (t - 20) ** 2; w = np.interp(t, [-70, -30, 0, 60, 110, 200, 380], [26, 17, 14, 15, 11, 6, 3]); bed = np.interp(t, [-70, 0, 38, 52, 86, 160, 260, 380], [-9, -5, -2.4, .3, 3.2, 14, 48, 110]); out.append((x0 + fx * t + rx * side, y0 + fy * t + ry * side, t, w, bed))
    return np.array(out)


def shape(h0, la, lo, ms, K, ST):
    shp = np.shape(h0); h = np.array(h0, float).ravel(); la, lo = np.broadcast_to(la, shp).ravel(), np.broadcast_to(lo, shp).ravel(); r, m, side, road = W.near(la, lo); x, y = X(la, lo); w = r < 640
    # the cliff: straight down from the wall, in buttresses (the rim comes and goes, the face leans more or less), to boulders under the water
    k = np.interp(m, ms, K) * (side > 0) * w; st = np.interp(m, ms, ST) * (1 + .24 * noise(x, y, 31, 3) + .12 * noise(x, y, 13, 5)); rim = 7.4 + 1.6 * noise(x, y, 26, 1); foot = -5 + 5.5 * np.clip(noise(x, y, 17, 8), 0, 1) ** 2 - .05 * np.maximum(r - 90, 0)
    face = np.maximum(road - .4 - st * np.maximum(r - rim, 0), foot); h = np.where(k > 0, h + (np.minimum(h, face) - h) * k, h)
    for mk, rk, up, rad in KNOBS:      # (a buttress that stands out from the cliff, flat on top)
        a, b = X(*W.at(mk, rk)); d = np.hypot(x - a, y - b); n = d < 90; h = np.where(n & (r > 9), np.maximum(h, W.ele(mk) + up - np.maximum(d - rad, 0) * (2.3 + .5 * noise(x, y, 11, 7))), h)
    # the fjord
    g = gorge(); from scipy.spatial import cKDTree; d, i = cKDTree(g[:, :2]).query(np.c_[x, y]); n = d < 170; t, hw, bed = g[i, 2], g[i, 3], g[i, 4]
    wall = bed + np.maximum(d - hw * (1 + .10 * noise(x, y, 19, 2)), 0) * (2.1 + .4 * noise(x, y, 23, 6)); h = np.where(n & (t > -68), np.minimum(h, wall), h); up = S(110, 30, d) * S(10, 60, t) * S(330, 210, t) * S(hw + 8, hw + 34, d); h = h + up * 34      # (its walls stand higher than the survey has them)
    # lone humps between the road and the sea: down to the verge, falling gently
    for a, b, out in HUMPS: lat = r * side; on = S(a - 25, a + 15, m) * S(b + 25, b - 15, m) * S(6, 11, lat) * S(out + 40, out, lat); h = h + (np.minimum(h, road - .8 - .12 * np.maximum(lat - 8, 0)) - h) * on
    # the headlands over the tunnels
    for (a, b), (over, out) in zip(TUNNELS, ((26, 34), (24, 17))):
        lat = r * side; on = S(a - 5, a + 5, m) * S(b + 5, b - 5, m) * w; top = road + over - np.maximum(lat - out, 0) * 2.6 - np.maximum(-lat - 40, 0) * .2 + 2.5 * noise(x, y, 9, 4); h = np.where((on > 0) & (lat > -60) & (lat < out + 40), h + (np.maximum(h, top) - h) * on, h)
    return h.reshape(shp)


def main():
    G = original(); h = sampler(G); q = strength(h); G.each(lambda a, la, lo: shape(a, la, lo, *q)); G.path = os.path.join(ROOT, GRID); G.save('tools/amalfi/ground.py'); new = sampler(G)
    # what lies beside the road, for the parts that stand things there: where the ground falls away on the right (the sea wall), and how high it lies over the road 6.5 to 90 m out, every 10 m
    rel = {n: [[round(new(*W.at(m, q * r)) - W.ele(m), 1) for r in (6.5, 9, 13, 20, 28, 40, 55, 70, 90)] for m in range(0, W.END + 1, 10)] for n, q in (('left', -1), ('right', 1))}; keepOff = [(0, 600), (6190, 6532), (10476, 10560), (16390, 17500), (17620, W.END), *[(a - 4, b + 4) for a, b in TUNNELS]]
    on = [(any(a <= m <= b for a, b, _ in CLIFFS) or rel['right'][m // 10][2] < -2.2 or rel['right'][m // 10][3] < -5) and not any(a <= m <= b for a, b in keepOff) for m in range(0, W.END + 1, 10)]; drop = []
    for i, v in enumerate(on):
        if v: drop[-1:] = [[drop[-1][0], i * 10]] if drop and i * 10 - drop[-1][1] <= 90 and not any(a > drop[-1][1] - 1 and b < i * 10 + 1 for a, b in keepOff) else (drop[-1:] + [[i * 10, i * 10]])
    json.dump({'drop': [q for q in drop if q[1] - q[0] >= 30], 'rel': rel}, open(os.path.join(HERE, 'land.json'), 'w'), separators=(',', ':'))
    # the map's houses: gone where their ground went, where they would hang on a cliff, and where a town's own model stands for them (towns.py)
    from amalfi import towns; raw = gzip.decompress(subprocess.run(['git', 'show', f'{BASE}:routes/scenes/amalfi-places.bin.gz'], cwd=ROOT, capture_output=True, check=True).stdout); n = struct.unpack('<I', raw[4:8])[0]; J = json.loads(raw[8:8 + n]); body = raw[8 + n + (4 - (8 + n) % 4) % 4:]; _, model = towns.chosen(); left = []; lost = 0
    for i, b in enumerate(J['buildings']):
        la, lo = b[0], b[1]
        if i in model: continue
        z = new(la, lo); e = 9 / W.R; ring = [new(la + e * c, lo + e * s) for c, s in ((1, 0), (-1, 0), (0, 1), (0, -1))]; r, m, *_ = W.near(la, lo); wild = 1000 < m[0] < 6100 or 6600 < m[0] < 16100 or m[0] > 17900
        pts = np.array(b[2], float).reshape(-1, 2) / 10; big = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1])); near = min(W.near(la - y / W.R, lo + x / W.KX)[0][0] for x, y in np.r_[pts, (pts + np.roll(pts, 1, 0)) / 2])      # (nearest the road's middle: a house on the verge shows the rider a blank wall)
        side = W.near(la, lo)[2][0]
        if len(b) > 9 and 'Giovanni Battista' in str(b[9]) or (side > 0 and 16380 < m[0] < 16900 and r[0] < 40) or (side < 0 and 16930 < m[0] < 17440 and r[0] < 32) or (22480 < m[0] < 22700 and r[0] < 60) or m[0] > 23100 and r[0] < 40 or towns.in_view(la, lo) or (side > 0 and (585 < m[0] < 930 or 3690 < m[0] < 3900) and r[0] < 70) or (near < 7.6 and wild) or (near < 7 and 16860 < m[0] < 17900) or (big > 26 and r[0] < 60 and wild): lost += 1; continue
        if abs(z - h(la, lo)) > 2 or z < 1.2 or (wild and max(ring) - min(ring) > 12): lost += 1; continue
        left.append(b)
    keep = lambda q: not any((lambda r, m, *_: r[0] < 90 and (17900 < m[0] < 22700 or 3300 < m[0] < 3800 or 6600 < m[0] < 9400))(*W.near(la, lo)) or abs(new(la, lo) - h(la, lo)) > 2.5 or W.near(la, lo)[0][0] < 420 and 10300 < W.near(la, lo)[1][0] < 10760 for la, lo in q['pts'])      # (lanes and stairs that now cross a cliff would hang there as white shards)
    had = len(J.get('streets') or []); J['streets'] = [q for q in J.get('streets') or [] if keep(q)]; print(had - len(J['streets']), 'of', had, 'lanes gone')
    J['buildings'] = left; js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); head = raw[:4] + struct.pack('<I', len(js)) + js; head += b'\0' * ((4 - len(head) % 4) % 4); open(os.path.join(ROOT, 'routes/scenes/amalfi-places.bin.gz'), 'wb').write(gzip.compress(head + body, 9, mtime=0)); print(len(left), 'of the map\'s houses left,', len(model), 'in the towns\' models,', lost, 'without ground')


if __name__ == '__main__': main()
