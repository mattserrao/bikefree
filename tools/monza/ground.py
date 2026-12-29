"""[monza, 28 Dec 2026] The ground, written straight into the route's grid file: a flat Italian park at the road's own height, a dip where the road dives under the oval, a level bed under both bankings (which stand on it as models); the map of what covers it: wood, glades, the paddock; the Alps to the north, taller than they are.
  python3 -m monza.ground [far]       (in tools/) -> routes/scenes/monza-terrain.grid.bin.gz, monza-places.bin.gz (and with "far", once, from the survey: monza-far.json)"""
import base64, gzip, io, json, math, os, re, struct, subprocess, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from monza import plan
CELL = 10; X0, X1, Y0, Y1 = -3200, 3200, -3300, 3300
_g = {}


def field():
    """the ground on a 10 m grid (rows from the north), how far each cell is from the road, and which metre of it is the nearest"""
    if _g: return _g['H'], _g['d'], _g['i']
    x, y = np.arange(X0, X1 + 1, CELL), np.arange(Y1, Y0 - 1, -CELL); X, Y = np.meshgrid(x, y); P = np.c_[X.ravel(), Y.ravel()]
    base = plan.GROUND(P[:, 1]) + 1.1 * np.sin(P[:, 0] / 310 + 1) * np.sin(P[:, 1] / 270) * np.clip((np.hypot(P[:, 0], P[:, 1]) - 300) / 1500, .15, 1)
    B = np.array([plan.bank(m) for m in plan.S]); own = plan.LAND - .85 * B - .10      # (under a banking the bed lies below the slab's low edge)
    # the oval over the dip: there the road below decides, not the bridge
    up = np.abs(plan.S - plan.OVER) < 34; T = cKDTree(plan.L[~up]); I = np.flatnonzero(~up); d, i = T.query(P); i = I[i]
    # each side of a banking counts from the slab's own edge: it reaches WIDE - LOW to the left
    r = np.array([(u[1], -u[0]) for u in (plan.way(m) for m in plan.S)]); lat = ((P - plan.L[i]) * r[i]).sum(1); e = np.where(lat < 0, d - (plan.WIDE - plan.LOW + 1.5 - 5) * B[i], d)
    near = np.abs(plan.S[i] - plan.UNDER) < 260      # (the cutting's banks: steeper there, back on the park's level after some 24 m)
    a, b = np.where(near, 5.5, 13), np.where(near, 19, 70); t = np.clip((e - a) / b, 0, 1); t = t * t * (3 - 2 * t); H = own[i] * (1 - t) + base * t
    H = ndimage.gaussian_filter(H.reshape(X.shape), .35); _g.update(H=H, d=d.reshape(X.shape), i=i.reshape(X.shape), x=x, y=y); return H, _g['d'], _g['i']
def ground(x, y): H, *_ = field(); return float(ndimage.map_coordinates(H, [[(Y1 - y) / CELL], [(x - X0) / CELL]], order=1, mode='nearest')[0])


def main():
    import build_terrain_grid as B
    H, d, i = field(); ny, nx = H.shape; g = open(os.path.join(B.ROOT, 'routes/parks/monza.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(X0, Y1); south, east = plan.ll(X1, Y0); cfg = dict(padM=3000, coarseM=40, fineM=500, fineCellM=CELL, floorM=0)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 186.0))
    B.finish('monza', cfg, pts, g, Flat, np.round(H, 2), north, west, south, east, nx, ny, plan.KY, plan.KX, None); cover(d, i)


# glades: x, y, radius; the paddock west of the start straight
off = plan.off
GLADES = [(*off(3950, 95), 95), (*off(4180, 130), 130), (*off(4420, 110), 105), (*off(4250, -120), 100), (*off(4760, -150), 120), (*off(4900, 40), 95), (*off(1700, 90), 62), (*off(2380, 62), 48), (*off(2850, -70), 55), (*off(6650, 150), 85), (*off(7650, -80), 60), (*off(7950, 85), 75), (*off(8800, 120), 90), (*off(1150, -75), 45)]
# where the wood closes over the road, metres of the lap
SHUT = ((590, 860), (1440, 2110), (2130, 2640), (2690, 3130), (3290, 3560), (7240, 7560), (7740, 8200))
def cover(d, i):
    """what covers the land (20 m cells): wood wherever nothing else is said; grass beside the road and in the glades; tarmac round the pits; one shed nobody sees, because the builder wants a house on its map"""
    k = 2; D = d[::k, ::k]; ny, nx = D.shape; x, y = np.meshgrid(_g['x'][::k], _g['y'][::k]); lc = np.full(D.shape, 1, np.uint8); i = i[::k, ::k]
    n = ndimage.gaussian_filter(np.random.default_rng(1922).normal(size=D.shape), 4.5); n /= n.std(); lc[(n > 1.25)] = 4; lc[np.hypot(x, y) > 2300] = np.where(n > .1, 5, 1)[np.hypot(x, y) > 2300]
    for a, b, r in GLADES: lc[np.hypot(x - a, y - b) < r * (1 + .12 * n)] = 4
    lc[D < 15] = 4      # (… but where the wood closes over the road it comes right up to its verge: leaves on the ground, bushes, ferns)
    sm = plan.S[i]; shut = np.zeros(D.shape, bool)
    for a, b in SHUT: shut |= (sm > a) & (sm < b)
    lc[shut & (D < 26)] = 1; lc[D < 4.5] = 4; B = np.array([plan.bank(m) for m in plan.S])[i]; lc[(D < 36) & (B > .01)] = 4
    s = plan.S[i]; home = (s < 560) | (s > 9560) | ((s > 5420) & (s < 6000)); lc[home & (D < 46)] = 4
    north, west = plan.ll(X0, Y1); south, east = plan.ll(X1, Y0)
    J = {'format': 'bikefree-places-1', 'attribution': 'The park of Monza, drawn by hand (tools/monza/)', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, int(lc.size)]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(2900, -2900)), [-20, -20, 20, -20, 20, 20, -20, 20], 3, 0, 2]], 'lakes': [], 'streams': []}
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(plan.ROOT, 'routes/scenes/monza-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes', dict(zip(*np.unique(lc, return_counts=True))))


def far():
    """the Alps as the survey has them (AWS terrain tiles, zoom 8), drawn 1.7 times taller over the plain: on a clear October evening they stand along the whole north"""
    from PIL import Image
    from monza import way
    n, c, z = 281, 640.0, 8; g = (np.arange(n) - (n - 1) / 2) * c; X, Y = np.meshgrid(g, -g); la = way.LA0 + Y / plan.KY; lo = way.LO0 + X / plan.KX; N = 2 ** z; T = {}
    tx = (lo + 180) / 360 * N; ty = (1 - np.arcsinh(np.tan(np.radians(la))) / math.pi) / 2 * N; H = np.zeros(X.shape)
    for a, b in sorted({(int(a), int(b)) for a, b in zip(tx.ravel(), ty.ravel())}):
        q = subprocess.run(['curl', '-sSf', '-m', '40', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a}/{b}.png'], capture_output=True, check=True).stdout; p = np.asarray(Image.open(io.BytesIO(q)).convert('RGB')).astype(float); T[a, b] = p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768
    for (a, b), t in T.items(): k = (tx.astype(int) == a) & (ty.astype(int) == b); H[k] = t[((ty[k] % 1) * 256).astype(int), ((tx[k] % 1) * 256).astype(int)]
    R = np.hypot(X, Y); H = 186 + (ndimage.gaussian_filter(H, .4) - 186) * np.where(H > 186, 1.7, .3); t = np.clip((R - 6000) / 9000, 0, 1); H = 186 * (1 - t) + H * t
    d = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/monza/ground.py: the Alps, 1.7 times taller', 'attribution': 'Terrain Tiles (Mapzen, AWS): SRTM and others', 'center': [round(way.LA0, 6), round(way.LO0, 6)], 'n': n, 'cellM': c, 'base': 0.0, 'h': base64.b64encode(np.round(H).astype('<i2').tobytes()).decode(), 'snow': [3100.0, 4300.0], 'seaCut': 0}
    f = os.path.join(plan.ROOT, 'routes/scenes/monza-far.json'); json.dump(d, open(f, 'w'), separators=(',', ':')); print('  far land', round(H.min()), round(H.max()), os.path.getsize(f) // 1024, 'KB, zipped', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024)
    a = np.degrees(np.arctan2(X, Y)) % 360; print('  skyline (deg over the plain):', {b: round(float(np.degrees(np.arctan2(H - 190, R))[(np.abs((a - b + 180) % 360 - 180) < 6) & (R > 9000)].max()), 1) for b in range(0, 360, 15)})
if __name__ == '__main__':
    if 'far' in sys.argv: far()
    main()
