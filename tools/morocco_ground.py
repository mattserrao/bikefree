#!/usr/bin/env python3
"""The ground of the road to Merzouga, and where its dunes stand. [route polish, 18 Dec 2026]

The map knows one thing about 30 km of this road: "bare". It is not: packed earth and green plots between the palms of the Tafilalet, ochre gravel with pans of black
stone, the sand beds of dry rivers, the black hammada, and sand that comes in streaks, then sheets, then dunes. This paints those into the land cover grid of
routes/scenes/merzouga-places.bin.gz (the classes the ground is coloured by: 4 sand, 5 green plots, 6 thorn scrub, 7 ochre gravel, 8 black stones, 10 earth, 1 palms, 2 tamarisks; what the
map does know stays), and writes tools/morocco_erg.json: the Erg Chebbi's dunes, the star dunes where the elevation model has them, taller than life; the crests before
them, and the crescents that come down to the road.

    python3 tools/morocco_ground.py        (after tools/build_places.py and tools/build_terrain_grid.py; needs tools/.cache/osm-merzouga; safe to run again: it keeps the map's own grid)
"""
import base64, gzip, json, math, os, random, struct, sys, zlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'tools')
from japan_scenes import line
KY = 111320.; LAT0 = 31.2; KX = KY * math.cos(math.radians(LAT0)); CELL = 15; VIEW = 19530
N_, S_, W_, E_ = 31.312, 31.060, -4.300, -3.945

# the stretches of open desert (metres; the ground that rules, the islands in it and how much of them): 7 ochre earth, 8 black stones, 10 a pale pan of gravel or dried mud, 4 sand
CHAPTERS = ((0, 7300, 7, 10, .3), (7300, 8700, 7, 8, .3), (8700, 10100, 10, 7, .25), (10100, 11700, 8, 7, .25), (11700, 13000, 7, 10, .35), (13000, 14400, 10, 4, .6), (14400, 16500, 8, 7, .15), (16500, 17700, 10, 8, .15), (17700, 19200, 8, 7, .35), (19200, 20100, 7, 8, .25),
            (20100, 20900, 10, 4, .5), (20900, 22300, 8, 4, .2), (22300, 23700, 10, 4, .4), (23700, 24900, 4, 7, .4), (24900, 25900, 8, 4, .4), (25900, 28000, 4, 10, .35), (28000, 1e9, 4, 7, .12))


def bftg(p): b = gzip.open(p).read(); n = struct.unpack('<I', b[4:8])[0]; o = 8 + n + (4 - (8 + n) % 4) % 4; return json.loads(b[8:8 + n]), b[o:]
def noise(shape, cell, seed, sx=1., sy=1., ang=0.):
    """Smooth noise 0–1 with features about `cell` grid steps wide, stretched along a direction."""
    r = np.random.default_rng(seed); n = 512; G = r.random((n, n)); J, I = np.mgrid[:shape[0], :shape[1]].astype(float); a = math.radians(ang); u = (I * math.cos(a) + J * math.sin(a)) / cell / sx; v = (-I * math.sin(a) + J * math.cos(a)) / cell / sy
    return ndimage.map_coordinates(G, [v % n, u % n], order=1, mode='grid-wrap')
def fbm(shape, cell, seed, **k): return sum(noise(shape, cell / 2 ** i, seed + i, **k) / 2 ** i for i in range(3)) / 1.75
step = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1)


def main():
    L = np.array([p[:2] for p in line('merzouga')]); rx, rz = (L[:, 1] - W_) * KX, (N_ - L[:, 0]) * KY; END = (len(L) - 1) * 10
    # ---------------------------------------------------------------- the ground
    P = 'routes/scenes/merzouga-places.bin.gz'; H, body = bftg(P); LC = H['landcover']
    keep = H.get('landcoverMap') or {**{k: LC[k] for k in ('north', 'south', 'west', 'east', 'cellM', 'nx', 'ny', 'mlat', 'mlon')}, 'z': base64.b64encode(zlib.compress(body[:LC['ny'] * LC['nx']], 9)).decode()}
    M0 = np.frombuffer(zlib.decompress(base64.b64decode(keep['z'])), np.uint8).reshape(keep['ny'], keep['nx'])
    nx, ny = int((E_ - W_) * KX / CELL), int((N_ - S_) * KY / CELL); X, Z = np.meshgrid((np.arange(nx) + .5) * CELL, (np.arange(ny) + .5) * CELL); LA, LO = N_ - Z / KY, W_ + X / KX
    i0, j0 = ((LO - keep['west']) * keep['mlon'] / keep['cellM']).astype(int), ((keep['north'] - LA) * keep['mlat'] / keep['cellM']).astype(int); ok = (i0 >= 0) & (j0 >= 0) & (i0 < keep['nx']) & (j0 < keep['ny']); old = np.where(ok, M0[np.clip(j0, 0, keep['ny'] - 1), np.clip(i0, 0, keep['nx'] - 1)], 0)
    d, q = cKDTree(np.stack([rx, rz], 1)).query(np.stack([X.ravel(), Z.ravel()], 1), workers=2); d, m = d.reshape(ny, nx), q.reshape(ny, nx) * 10.
    sh = (ny, nx); big, mid, fin = fbm(sh, 26, 1), fbm(sh, 9, 11), fbm(sh, 3.2, 21); wind = fbm(sh, 5, 31, sx=7, ang=-38); m2 = m + (big - .5) * 1600
    g = np.full(sh, 7, np.uint8); mw = m + (mid - .5) * 700 + (fin - .5) * 160; mix = fin * .6 + mid * .4; cut = lambda lo, hi: (mw >= lo) & (mw < hi)
    for lo, hi, main, other, share in CHAPTERS:   # (other: a second kind of ground in islands over this share of it, roughly)
        c = cut(lo, hi); g[c] = main; g[c & (mix > .74 - .42 * share)] = other
    sand = wind * .75 + fin * .25; g[sand > .73 - .33 * step(22000, 30000, m2)] = 4              # over all of it sand: streaks along the wind, then sheets
    # the Tafilalet: earth, palms, plots; thinning out from km 4.5 to 6.5
    oasis = (m < 6600) & (d < 1500 + 1800 * big) & (big * .5 + mid * .5 > .25 + .55 * step(4300, 6600, m)); r = np.random.default_rng(5); plot = r.random((ny // 5 + 2, nx // 4 + 2))[np.mgrid[:ny, :nx][0] // 5, np.mgrid[:ny, :nx][1] // 4]
    g[oasis] = np.where(plot < .38, 5, np.where(plot < .6, 1, np.where(plot < .68, 4, 10)))[oasis]; g[(m < 1500) & (d < 160)] = 10
    # dry rivers: a band of pale sand winding across the road, tamarisks on its banks
    for at, ang, wide in ((5010, 150, 26), (13650, 112, 34), (20350, 128, 24), (27200, 138, 22)):
        k = at // 10; a = math.radians(ang); u = (X - rx[k]) * math.cos(a) + (Z - rz[k]) * math.sin(a); v = -(X - rx[k]) * math.sin(a) + (Z - rz[k]) * math.cos(a) + 46 * np.sin(u / 170) * np.minimum(1, abs(u) / 120); near = abs(u) < 2200
        g[near & (abs(v) < wide * 3.2) & (fin > .52)] = 6; g[near & (abs(v) > wide) & (abs(v) < wide * 2.1) & (fin > .55)] = 2; g[near & (abs(v) < wide * (.8 + .5 * mid))] = 4
    # the erg's own outline from the map, and the sand round it
    im = Image.new('L', (nx, ny)); dr = ImageDraw.Draw(im)
    for a in json.load(open('tools/.cache/osm-merzouga/features.json'))['areas']:
        if a['tags'].get('natural') == 'sand' and 'Chebbi' in a['tags'].get('name', ''): dr.polygon([((lo - W_) * KX / CELL, (N_ - la) * KY / CELL) for la, lo in a['ring']], fill=1)
    erg = np.array(im) > 0; out = ndimage.distance_transform_edt(~erg) * CELL; g[(out < 900 * (.3 + 1.3 * mid))] = 4
    # Hassilabied's and Merzouga's gardens, and what the map has of its own
    g[(m > 35200) & (d < 260) & (g != 4)] = 10; mine = np.isin(old, (1, 3, 5, 6, 10, 11, 12, 13)) & ((m > 30500) | (m < 6600)) & ~((old == 10) & (m > 30500) & (d > 500)); g[mine] = np.where(old == 3, 1, np.where(old == 13, 5, old))[mine]
    if m.max() > 0: verge = (d < 26) & (m > 27500) & (m < 35800) & (wind + fin * .5 > .6); g[verge] = 4
    # ---------------------------------------------------------------- the dunes
    T, tb = bftg('routes/scenes/merzouga-terrain.grid.bin.gz'); tx, ty, tl = T['coarse']['nx'], T['coarse']['ny'], T['coarse']['h']['$bin']; V = np.frombuffer(tb[tl[0]:tl[0] + tl[1]], '<i2').reshape(ty, tx).astype(int)
    V = np.cumsum(V, axis=1) if T.get('rowDelta') else V; V = ((V + 32768) % 65536 - 32768) * T['scale'] + (T['base'] if T.get('base') is not None else 0)
    hx = lambda la, lo: ((lo - T['west']) / (T['east'] - T['west']) * (tx - 1), (T['north'] - la) / (T['north'] - T['south']) * (ty - 1))
    print('ground', V.min(), V.max()); Rn = random.Random(1510); D = []; low = ndimage.percentile_filter(V, 12, 25)
    def put(asset, x, z, rot, sc, sink=0.): la, lo = N_ - z / KY, W_ + x / KX; u, v = hx(la, lo); D.append([asset, round(la, 6), round(lo, 6), round(rot % 360, 1), round(sc, 2), round(float(ndimage.map_coordinates(low, [[v], [u]], order=1)[0]) - sink, 1)])
    sm = ndimage.gaussian_filter(V, 3); top = (sm == ndimage.maximum_filter(sm, 23)) & (sm - low > 34); done = []
    for v, u in zip(*np.nonzero(top)):
        la, lo = T['north'] - v / (ty - 1) * (T['north'] - T['south']), T['west'] + u / (tx - 1) * (T['east'] - T['west']); x, z = (lo - W_) * KX, (N_ - la) * KY
        if lo < -4.04 or lo > -3.925 or not 31.07 < la < 31.24: continue
        if any(math.hypot(x - a, z - b) < 500 for a, b in done): continue
        done.append((x, z)); h = float(V[max(0, v - 4):v + 5, max(0, u - 4):u + 5].max() - low[v, u]); put(Rn.choice(('ma_dunestar', 'ma_dunestarb')), x, z, Rn.uniform(0, 360), max(.9, h * 1.9 / 100), 2)
    stars = len(D); along = lambda mm: (np.interp(mm, np.arange(len(rx)) * 10, rx), np.interp(mm, np.arange(len(rx)) * 10, rz))
    def off(mm, o):   # o metres to the rider's left of the road at mm (past the end: on along the last kilometre's line)
        a = along(max(0, min(END, mm) - 1200)); b = along(min(END, mm)); l = math.hypot(b[0] - a[0], b[1] - a[1]); dx, dz = (b[0] - a[0]) / l, (b[1] - a[1]) / l; e = max(0, mm - END); return b[0] + dx * e + dz * o, b[1] + dz * e - dx * o, math.degrees(math.atan2(-dz, dx))
    # every dune's own outline (the foot that stands out of the ground), slid away from the road until it is as near as it is meant to be, and off the map's houses
    KIT = json.load(open('models/maghreb/sahara.json')); foot = {}
    for a in ('ma_dunestar', 'ma_dunestarb', 'ma_duneridge', 'ma_duneridgeb', 'ma_dunebarkhan'): p = np.frombuffer(base64.b64decode(KIT['assets'][a]['position']), '<i2').reshape(-1, 3) / KIT['positionScale']; p = p[p[:, 1] > (-1.3 if 'barkhan' in a else .8)]; foot[a] = p[::max(1, len(p) // 3000), ::2]
    road = cKDTree(np.stack([rx, rz], 1)); HO = np.array([((b[1] - W_) * KX, (N_ - b[0]) * KY) for b in H['buildings']]); HT = cKDTree(HO)
    def slide(asset, mm, gap, turn, sc, sd=1, o0=None, sink=1.5, low_=True):
        o = o0 or gap; Rb = Rn.uniform(-18, 18)   # (the crescents all look one way, into the west wind, as real ones do: their sunny backs to the rider)
        for _ in range(60):
            x, z, yaw = off(mm, o * sd); turn = 90 + Rb - yaw if 'barkhan' in asset else turn; t = math.radians(yaw + turn); F = foot[asset] * sc; q = np.stack([x + F[:, 0] * math.cos(t) + F[:, 1] * math.sin(t), z - F[:, 0] * math.sin(t) + F[:, 1] * math.cos(t)], 1); near = road.query(q)[0].min(); hit = sum(1 for v in HT.query_ball_point(q, 9) if v)
            if near >= gap and hit < 3: break
            o += max(6, (gap - near) * .7) if near < gap else 30
        else: return
        if low_: put(asset, x, z, yaw + turn, sc, sink)
        else: D.append([asset, round(N_ - z / KY, 6), round(W_ + x / KX, 6), round((yaw + turn) % 360, 1), round(sc, 2), None])
    gap = lambda mm: np.interp(mm, [22500, 24500, 26500, 28000, 29200, 31500, 32000, 33200, 33700, 34600, 35200, 36500, 40000], [2600, 1600, 700, 200, 55, 45, 100, 100, 45, 45, 85, 90, 250])
    k = 0
    for mm in range(22600, END + 3200, 290):   # the front: star dunes, and long crests that run at a slant to the road, so one flank is in the sun and one is not
        a = ('ma_dunestar', 'ma_duneridge', 'ma_dunestarb', 'ma_duneridge')[k % 4]; k += 1; big_ = 'star' in a; slide(a, mm + Rn.uniform(-60, 60), gap(mm) * Rn.uniform(.85, 1.3), Rn.uniform(0, 360) if big_ else Rn.choice((1, -1)) * Rn.uniform(22, 50) + 180 * (Rn.random() < .5), Rn.uniform(.5, .9) if big_ else Rn.uniform(.65, 1.05))
    for mm in range(23200, END + 3600, 620): slide(Rn.choice(('ma_dunestar', 'ma_dunestarb')), mm, gap(mm) + Rn.uniform(260, 420), Rn.uniform(0, 360), Rn.uniform(1.05, 1.5))
    for mm in range(24200, END + 3800, 950): slide(Rn.choice(('ma_dunestar', 'ma_dunestarb')), mm, gap(mm) + Rn.uniform(700, 950), Rn.uniform(0, 360), Rn.uniform(1.7, 2.3))
    x, z, yaw = off(END + 250, 950); put('ma_dunestarb', x, z, yaw + 40, 2.6, 2)                                                   # the Great Dune, over the finish
    for mm in range(27000, END - 200, 105):   # crescents by the road, more and bigger towards the end, some on the right
        for sd in (1, -1):
            if 31950 < mm < 33250 or mm > 35050: continue   # (the villages keep their streets)
            if Rn.random() < (.3 + .4 * step(27000, 31000, mm)) * (1 if sd > 0 else .55): slide('ma_dunebarkhan', mm, 8 + Rn.random() ** 1.5 * 60, Rn.uniform(-25, 25) + (180 if Rn.random() < .4 else 0), Rn.uniform(.5, 1.3) + .5 * step(29000, 33000, mm), sd, low_=False)
    for mm in range(16600, 35200, 70):    # and small ones that have walked up to the verge
        for sd in (1, -1):
            if Rn.random() < .06 + .4 * step(20500, 29000, mm) and not VIEW - 70 < mm < VIEW + 70: slide('ma_dunebarkhan', mm, 5.2 + Rn.random() ** 2 * 14, Rn.uniform(-20, 20) + (180 if Rn.random() < .5 else 0), Rn.uniform(.16, .42), sd, low_=False)
    json.dump(D, open('tools/morocco_erg.json', 'w'), separators=(',', ':')); print(stars, 'star dunes,', len(D), 'dunes in all')
    for a, la, lo, rot, sc, y in D:   # sand under and round every one
        x, z = (lo - W_) * KX, (N_ - la) * KY; rr = {'ma_dunestar': 520, 'ma_dunestarb': 520, 'ma_duneridge': 300, 'ma_duneridgeb': 280, 'ma_dunebarkhan': 55}[a] * sc; g[np.hypot(X - x, Z - z) < rr * (.8 + .5 * fin)] = 4
    LC.update(north=N_, south=S_, west=W_, east=E_, cellM=CELL, nx=nx, ny=ny, mlat=KY, mlon=KX); rest = body[LC['h']['$bin'][1]:] if not H.get('landcoverMap') else body[LC['h']['$bin'][1]:]; assert len(rest.strip(b'\0')) == 0, 'more in the file than the land cover'
    LC['h'] = {'$bin': [0, nx * ny]}; H['landcoverMap'] = keep; js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); pad = (4 - (8 + len(js)) % 4) % 4
    open(P, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + b'\0' * pad + g.tobytes(), 9, mtime=0)); print(nx, ny, round(os.path.getsize(P) / 1e3), 'kB', {int(a): int(b) for a, b in zip(*np.unique(g[d < 120], return_counts=True))})
    F = 'routes/scenes/merzouga-far.json'; f = json.load(open(F)); f['snow'] = [400, 90000]; json.dump(f, open(F, 'w'), separators=(',', ':'), ensure_ascii=False)   # (the far land's only bare-rock colour is the one under a snow line: else it is green, and the desert had a green horizon)
    if len(sys.argv) > 1:
        C = np.array([[200, 60, 200]] * 14); C[[1, 2, 4, 5, 6, 7, 8, 10]] = [[40, 110, 40], [90, 130, 90], [235, 185, 115], [120, 160, 70], [170, 150, 100], [165, 120, 80], [75, 62, 56], [205, 165, 125]]; im = Image.fromarray(C[g].astype('uint8')); dr = ImageDraw.Draw(im); dr.line([(a / CELL, b / CELL) for a, b in zip(rx, rz)], fill='red', width=2)
        for a, la, lo, rot, sc, y in D: u, v, rr = (lo - W_) * KX / CELL, (N_ - la) * KY / CELL, {'s': 400, 'r': 60, 'b': 34}[a[7]] * sc / CELL; dr.ellipse([u - rr, v - rr, u + rr, v + rr], outline='blue' if a[7] == 's' else 'white')
        im.save(sys.argv[1])


def sections():
    """tools/sources/merzouga-ground.bin.gz: the built ground's height over the road (cm), every 10 m along it and every 4 m out to 92 m on both sides (the rider's left first): morocco_scenes.py settles
    stones, drifts, ledges and tents where the ground is even."""
    import subprocess, tempfile
    t = os.path.join(tempfile.mkdtemp(), 'w.json'); subprocess.run(['node', 'tools/polish/world.mjs', 'merzouga', t], check=True, capture_output=True); W = json.load(open(t)); H = np.fromfile(t.replace('.json', '.bin'), np.float32).reshape(W['nz'], W['nx']); H = np.where(np.isnan(H), 0, H)
    Q = np.array(W['pts']); D = np.array(W['dist']); mm = np.arange(0, D.max(), 10); x, z, y = (np.interp(mm, D, Q[:, k]) for k in range(3)); dx, dz = np.gradient(x), np.gradient(z); l = np.hypot(dx, dz); o = np.arange(-92, 93, 4)
    u = (x[:, None] + (-dz / l)[:, None] * o - W['x0']) / W['c']; v = (z[:, None] + (dx / l)[:, None] * o - W['z0']) / W['c']; h = ndimage.map_coordinates(H, [v, u], order=1) - y[:, None]
    open('tools/sources/merzouga-ground.bin.gz', 'wb').write(gzip.compress(np.clip(np.round(h * 100), -32000, 32000).astype('<i2').tobytes(), 9, mtime=0)); print('sections', h.shape, os.path.getsize('tools/sources/merzouga-ground.bin.gz'))


if __name__ == '__main__': sections() if sys.argv[1:] == ['sections'] else (main(), sections())
