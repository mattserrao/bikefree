#!/usr/bin/env python3
"""[roubaix treatment, 25 Dec 2026] The land of the invented day to Roubaix, written straight into the route's files: a wide plain with long low swells, two slag heaps, the canal's bed, the level floor of the velodrome; what grows where; the plain beyond;
and the paint that lies on it (coal dust, mud, the cinders of the pit). No survey is read.
  cd tools; python3 -m roubaix.ground      → routes/scenes/roubaix-terrain.grid.bin.gz, roubaix-places.bin.gz, roubaix-far.json, textures/land/roubaix.webp"""
import base64, gzip, json, math, os, re, struct, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_terrain_grid as B
from roubaix import plan
from roubaix.plan import L, S, END, RIDE, at, off, height
CELL, PAD = 5, 2600
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


# ---- the slag heaps: where (metre, right of the road), height, how steep its foot is wide, how flat its top
HEAPS = [(3150, -300, 118, 205, 4), (2520, 330, 92, 190, 42), (1500, -640, 74, 170, 5), (3700, -620, 66, 150, 30)]
def heap_at(k): m, r, h, w, t = HEAPS[k]; return np.array(off(m, r)), h, w, t
# ---- the canal: from far on the right, beside the road from C20 on, away from it, under its bridge and off to the north-west
CW, WATER = 24.0, 23.3      # its width; its level
def _canal():
    C = plan.C; m0, m1 = C[20] + 170, C[22] - 430; X = plan.CANAL_M; q = [off(m0, 2300, -500), off(m0, 900, -120), off(m0, 330, 30), off(m0 + 40, 95, 0)] + [off(m, 31) for m in np.arange(m0 + 150, m1, 60)] + [off(m1 + 60, 40), off(m1 + 170, 72), off(X, 78, -58), off(X, 0), off(X, -90, 52), off(X, -420, 170), off(X, -1500, 420), off(X, -3200, 300)]
    q = np.array(q); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; from scipy.interpolate import PchipInterpolator; s = np.arange(0, d[-1], 8.0); return np.c_[PchipInterpolator(d, q[:, 0])(s), PchipInterpolator(d, q[:, 1])(s)]
CANAL = _canal()


def raster(shape, x0, y1, polys, cell=CELL):
    im = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(im); [d.polygon([((x - x0) / cell, (y1 - y) / cell) for x, y in P], fill=255) for P in polys]; return np.asarray(im) > 0
def band(a, b, l0, l1, step=20): return [tuple(off(m, l0)) for m in np.arange(a, b + .1, step)] + [tuple(off(m, l1)) for m in np.arange(b, a - .1, -step)]


def noise(X, Y, L_, seed):
    r = np.random.default_rng(seed).random((64, 64)); u, v = X / L_ + 100.3, Y / L_ + 100.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); q = lambda m, n: r[m % 64, n % 64]
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b


def lay():
    x0, x1, y0, y1 = L[:, 0].min() - PAD, L[:, 0].max() + PAD, L[:, 1].min() - PAD, L[:, 1].max() + PAD; nx, ny = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1; return x0, y1, nx, ny


def main():
    x0, y1, nx, ny = lay(); xs, ys = x0 + np.arange(nx) * CELL, y1 - np.arange(ny) * CELL; T = cKDTree(L); hs = np.array([height(m) for m in S])
    # how far the road is and how high there: exact near it, on a coarser net beyond
    k = 8; Xc, Yc = np.meshgrid(xs[::k], ys[::k]); dc, ic = T.query(np.c_[Xc.ravel(), Yc.ravel()], k=12); w = 1 / (dc + 30) ** 2; hc = (hs[ic] * w).sum(1) / w.sum(1); dc = dc[:, 0].reshape(Xc.shape); hc = ndimage.gaussian_filter(hc.reshape(Xc.shape), 9)
    up = lambda q: np.clip(ndimage.zoom(q, k, order=1, mode='nearest', grid_mode=False)[:ny, :nx], -1e9, 1e9)
    def full(q): j = np.arange(ny) / k; i = np.arange(nx) / k; return ndimage.map_coordinates(q, np.meshgrid(j, i, indexing='ij'), order=1, mode='nearest')
    D = full(dc); BIG = full(hc); X, Y = np.meshgrid(xs, ys); swell = (noise(X, Y, 900, 1) - .5) * 9 + (noise(X, Y, 380, 2) - .5) * 3.2
    near = D < 330; d, i = T.query(np.c_[X[near], Y[near]]); D[near] = d; HR = BIG.copy(); HR[near] = hs[i]
    t = smooth(9, 260, D); H = HR * (1 - t) + (BIG + swell) * t + (noise(X, Y, 60, 3) - .5) * .5 * smooth(12, 60, D)
    flat = np.zeros((ny, nx))      # towns lie level
    for q, r0, r1 in [((0, 0), 210, 420)]: dd = np.hypot(X - q[0], Y - q[1]); flat = np.maximum(flat, 1 - smooth(r0, r1, dd))
    H = H * (1 - flat) + plan.TRACK_Y * flat
    a, b = plan.CH['town']; m_ = np.zeros((ny, nx)); m_[near] = S[i]; city = (1 - smooth(150, 420, D)) * (m_ > plan.C[21]) * (m_ < plan.IN); H = H * (1 - city) + HR * city; pit = (1 - smooth(120, 330, D)) * (m_ < plan.C[4]); H = H * (1 - pit) + HR * pit
    # the velodrome's bowl: earth thrown up under the terraces, outside the track
    # ---- slag heaps: 33 degrees, gullied, their feet run out
    for n in range(len(HEAPS)):
        c, h, w_, top = heap_at(n); r = np.hypot(X - c[0], Y - c[1]); a = np.arctan2(Y - c[1], X - c[0]); g = 1 + .035 * np.sin(a * 11 + n) + .025 * np.sin(a * 23 + 2 * n) + .05 * (noise(a * 40, r * .2, 9, 20 + n) - .5); q = np.clip((w_ * g - r) / (w_ - top), 0, 1); hh = h * (q ** 1.12) * (1 - .0) ; hh = np.where(r < top * .9, np.minimum(hh, h * .985), hh); H = H + ndimage.gaussian_filter(hh * smooth(16, 45, D), .8)
    # ---- the canal: a bed 3 m deep between straight banks, a level towpath either side
    cT = cKDTree(CANAL); cn = np.zeros((ny, nx)) + 1e3; j0 = np.argwhere(ndimage.zoom(np.ones((1, 1)), 1)); mask = raster((ny, nx), x0, y1, [[tuple(p + 75 * n) for p, n in zip(CANAL, _norm(CANAL))] + [tuple(p - 75 * n) for p, n in zip(CANAL[::-1], _norm(CANAL)[::-1])]]); dd, _ = cT.query(np.c_[X[mask], Y[mask]]); cn[mask] = dd
    bank = WATER + .95; tow = 1 - smooth(CW / 2 + 14, CW / 2 + 62, cn); H = H * (1 - tow) + (HR + (np.clip(H, bank - .4, bank + .5) - HR) * smooth(9, 40, D)) * tow; H = np.where(cn < CW / 2 + 1.5, np.minimum(H, WATER - 3.0 * np.clip((CW / 2 + 1.5 - cn) / 3.0, 0, 1) + .75 * np.clip((cn - CW / 2 + .5) / 2, 0, 1)), H)
    H = H - .10 * (1 - smooth(5.5, 9, D)) * (np.hypot(X, Y) > 240)      # (the road lies a hand's breadth over its verges: no cell of the land comes up through its edge)
    # ditches beside the fields' roads
    fld = ((m_ > plan.CH['fields'][0]) & (m_ < plan.CH['fields'][1])) | ((m_ > plan.CH['gold'][0]) & (m_ < plan.CH['gold'][1] - 60)) | ((m_ > plan.SECT['haveluy'][0]) & (m_ < plan.SECT['haveluy'][1])); H = H - .75 * np.exp(-((D - 11.5) / 2.6) ** 2) * fld
    g = open(os.path.join(B.ROOT, 'routes/parks/roubaix.gpx')).read(); pts = np.array([(float(p), float(q)) for p, q in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(x0, y1); south, east = plan.ll(xs[-1], ys[-1]); cfg = dict(padM=PAD, coarseM=40, fineM=620, fineCellM=CELL, floorM=-8)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 30.0))
    B.finish('roubaix', cfg, pts, g, Flat, H, north, west, south, east, nx, ny, plan.KY, plan.KX, None)
    cover(X, Y, D, m_, cn, x0, y1, nx, ny); far(); paint(X, Y, D, m_, cn, x0, y1, nx, ny); np.save(os.path.join(os.path.expanduser('~'), 'rbx_h.npy'), H[::4, ::4].astype(np.float32)) if os.environ.get('RBX_DUMP') else None


def _norm(P): u = np.gradient(P, axis=0); u /= np.hypot(*u.T)[:, None]; return np.c_[u[:, 1], -u[:, 0]]
# the wood: both sides of the Trouée, its far edges ragged; small woods out on the plain
def woods(X, Y, D, m):
    a, b = plan.CH['forest']; q = np.array([off(v, 0) for v in np.arange(a + 210, b - 190, 40)]); c = q.mean(0); u = plan.way((a + b) / 2); r = np.array((u[1], -u[0])); s, t = (X - c[0]) * u[0] + (Y - c[1]) * u[1], (X - c[0]) * r[0] + (Y - c[1]) * r[1]; e = 150 * (noise(X, Y, 260, 8) - .5); half = (b - a) / 2 - 205
    big = (np.abs(s) + e * .55 * smooth(25, 120, np.abs(t)) < half) & (np.abs(t) + e < 1050)
    small = (noise(X, Y, 340, 9) > .80) & (D > 260) & ((m == 0) | (D > 330)); return big, small


def cover(X, Y, D, m, cn, x0, y1, nx, ny):
    """what lies on the land, 20 m a cell, and one shed nobody sees (the readers want a house on the map)"""
    k = 4; X, Y, D, m, cn = (q[::k, ::k] for q in (X, Y, D, m, cn)); C = np.full(X.shape, 5, np.uint8); C[noise(X, Y, 210, 11) > .78] = 4; big, small = woods(X, Y, D, m); C[small] = 1; C[big] = 1
    for a, b, w in ((0, plan.C[4] + 60, 170), (*plan.CH['village'], 95), (plan.C[21] - 200, plan.IN, 330)): C[(D < w) & (m >= a) & (m <= b) & (D < 329)] = 10
    C[np.hypot(X, Y) < 330] = 10
    for n in range(len(HEAPS)): c, h, w, t = heap_at(n); C[np.hypot(X - c[0], Y - c[1]) < w * 1.06] = 8
    C[cn < plan_canal() / 2 + 30] = 4; C[cn < plan_canal() / 2 + 4] = 11
    n_, w_ = plan.ll(x0, y1); s_, e_ = plan.ll(x0 + (nx - 1) * CELL, y1 - (ny - 1) * CELL); shed = plan.ll(*off(9000, 2300))
    H = {'format': 'bikefree-places-1', 'attribution': 'An invented plain (tools/roubaix/plan.py)', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': n_, 'south': s_, 'west': w_, 'east': e_, 'cellM': 20, 'nx': C.shape[1], 'ny': C.shape[0], 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, C.size]}}, 'buildings': [[round(shed[0], 6), round(shed[1], 6), [-40, -30, 40, -30, 40, 30, -40, 30], 3, 0, 1, 3, 0, 60]], 'lifts': [], 'power': [], 'dams': []}
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(B.ROOT, 'routes/scenes/roubaix-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + C.tobytes(), 9, mtime=0)); print('  places', os.path.getsize(f), 'bytes')
def plan_canal(): return CW


def far():
    """the plain goes on to the horizon"""
    la = [plan.ll(*p)[0] for p in L[::50]]; lo = [plan.ll(*p)[1] for p in L[::50]]; n, c = 201, 320.0; r = np.random.default_rng(81); z = ndimage.zoom(r.standard_normal((14, 14)), n / 14, order=3)[:n, :n]; H = np.round(34 + 5 * z).astype('<i2')
    d = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/roubaix/ground.py: the plain goes on', 'attribution': 'Invented', 'center': [round((min(la) + max(la)) / 2, 6), round((min(lo) + max(lo)) / 2, 6)], 'n': n, 'cellM': c, 'base': 0.0, 'h': base64.b64encode(H.tobytes()).decode()}
    f = os.path.join(B.ROOT, 'routes/scenes/roubaix-far.json'); json.dump(d, open(f, 'w'), separators=(',', ':')); print('  far', os.path.getsize(f) // 1024, 'KB')


CROSS = (13660, 14900); LANE = 14182
def side_of(X, Y, m): i = np.clip((m / 2).astype(int), 1, len(L) - 2); u = L[i + 1] - L[i - 1]; return (X - L[i, 0]) * u[..., 1] - (Y - L[i, 1]) * u[..., 0]
def paint(X, Y, D, m, cn, x0, y1, nx, ny):
    """textures/land/roubaix.webp: above the colours, below how thick (red)"""
    k = 2; X, Y, D, m = (q[::k, ::k] for q in (X, Y, D, m)); h, w = X.shape; rgb = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float); mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
    C = np.ones((h, w, 3)) * rgb('#6b5a46'); A = np.zeros((h, w)); f = lambda L_, s: noise(X, Y, L_, s) * .6 + noise(X, Y, L_ * .37, s + 40) * .4
    for n in range(len(HEAPS)):      # coal waste: black and blue-grey, streaked down its sides, birches' green creeping up the foot
        c, hh, wd, top = heap_at(n); r = np.hypot(X - c[0], Y - c[1]); a = np.arctan2(Y - c[1], X - c[0]); on = 1 - smooth(wd * .94, wd * 1.10, r * (1 + .10 * (f(50, 60 + n) - .5))); col = mix(np.ones((h, w, 3)) * rgb('#2f2e31'), rgb('#4a474a'), smooth(.40, .72, noise(a * 60, r * .35, 7, 70 + n))); col = mix(col, rgb('#5a4038'), smooth(.62, .78, f(70, 75 + n)) * .8); C = mix(C, col, on * 1.0); A = np.maximum(A, on * (1 - .85 * smooth(.50, .66, f(46, 80 + n)) * smooth(wd * .42, wd * .86, r)))
    s0, s1 = plan.SECT['haveluy']; coal = smooth(26, 9, D) * smooth(s0 - 60, s0 + 80, m) * smooth(s1 + 60, s1 - 60, m) * smooth(.34, .52, f(30, 90) + .12); C = mix(C, rgb('#37332f'), coal); A = np.maximum(A, coal)
    for key, edge, t in (('arenberg', 12.5, '#4c3d2e'), ('mons', 11.5, '#6a543c'), ('arbre', 13.5, '#6e5a42'), ('hem', 11.0, '#8a7352')):      # the mud the crowds and the wheels have made along the stones
        s0, s1 = plan.SECT[key]; q = smooth(edge + 3, edge - 3, D * (1 + .5 * (f(22, 91) - .5))) * smooth(s0 - 20, s0 + 20, m) * smooth(s1 + 20, s1 - 20, m) * smooth(.24, .46, f(36, 92) + .14); C = mix(C, rgb(t), smooth(0, .3, q)); A = np.maximum(A, q)
    cnp = cn[::k, ::k]; sd = side_of(X, Y, m)
    # the crossroads: a farm's corner trodden bare by a day of feet, straw thrown over the worst of it; the lane that crosses there
    a, b = CROSS; q = smooth(52, 30, D * (1 + .35 * (f(44, 93) - .5))) * smooth(a - 40, a + 40, m) * smooth(b + 40, b - 40, m); C = mix(C, rgb('#7c6446'), smooth(0, .4, q)); C = mix(C, rgb('#b89a5e'), q * smooth(.50, .66, f(17, 94)) * .8); A = np.maximum(A, q)
    c0, u0 = plan.at(LANE), plan.way(LANE); al = (X - c0[0]) * u0[0] + (Y - c0[1]) * u0[1]; ac = (X - c0[0]) * u0[1] - (Y - c0[1]) * u0[0]; q = smooth(4.6, 3.0, np.abs(al)) * smooth(520, 480, np.abs(ac)); C = mix(C, rgb('#9a8a6e'), q); A = np.maximum(A, q)
    # the canal's towpath, setts and cinders; the mills' yard on the far bank
    a, b = plan.C[20] + 180, plan.C[22] - 380; q = smooth(a - 30, a + 30, m) * smooth(b + 30, b - 30, m) * (D < 300) * np.where((sd > 0) | (D < 6), 1, 0) * smooth(92, 84, D) * smooth(CW / 2 - .5, CW / 2 + 1, cnp); C = mix(C, rgb('#857b69'), q); C = mix(C, rgb('#6b645a'), q * smooth(.48, .62, f(26, 95))); A = np.maximum(A, q)
    # inside the velodrome's walls: bare ground under the steps, not grass
    r = np.hypot(X, np.maximum(0, np.abs(Y) - plan.LS / 2)); q = smooth(39, 41, r) * smooth(66, 63, r); q = np.maximum(q, smooth(9, 7.5, D) * smooth(plan.GATE_M - 14, plan.GATE_M - 6, m)); C = mix(C, rgb('#a39a8c'), q); A = np.maximum(A, q)
    q = smooth(36.5, 35, r) ; C = mix(C, mix(np.ones((h, w, 3)) * rgb('#5c7434'), rgb('#6f873f'), (np.sin(Y / 9 * math.pi) > 0) * 1.0), q); A = np.maximum(A, q * .86)      # the field inside the track, mown in stripes
    P = np.zeros((h * 2, w, 3), np.uint8); P[:h] = np.clip(ndimage.gaussian_filter(C, (.6, .6, 0)), 0, 255); P[h:, :, 0] = np.clip(A, 0, 1) * 255; o = os.path.join(B.ROOT, 'textures/land/roubaix.webp'); os.makedirs(os.path.dirname(o), exist_ok=True)
    n_, w_ = plan.ll(x0 - CELL / 2, y1 + CELL / 2); s_, e_ = plan.ll(x0 - CELL / 2 + w * k * CELL, y1 + CELL / 2 - h * k * CELL); box = [round(v, 6) for v in (n_, s_, w_, e_)]; Image.fromarray(P).save(o, quality=84, method=6); json.dump(box, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paint_box.json'), 'w')); print('  paint', P.shape, os.path.getsize(o) // 1024, 'KB', box)


if __name__ == '__main__': main()
