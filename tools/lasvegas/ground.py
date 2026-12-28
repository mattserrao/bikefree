"""[lasvegas, 28 Dec 2026] The ground, written straight into the route's grid file: a desert plain at the road's own height, level under everything a rider passes; the map of what covers it; the real mountains round the valley, a little taller than they are.
  python3 -m lasvegas.ground [far]       (in tools/) -> routes/scenes/lasvegas-terrain.grid.bin.gz, lasvegas-places.bin.gz (and with "far", once, from the survey: lasvegas-far.json)"""
import base64, gzip, io, json, math, os, re, struct, subprocess, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from lasvegas import plan
CELL = 10; X0, X1, Y0, Y1 = -3400, 3400, -3400, 3400
_g = {}


def field():
    """the ground on a 10 m grid (rows from the north), and how far each cell is from the road: every metre of road pulls the plain to its own height, the nearer the harder"""
    if _g: return _g['H'], _g['d']
    x, y = np.arange(X0, X1 + 1, CELL), np.arange(Y1, Y0 - 1, -CELL); X, Y = np.meshgrid(x, y); P = np.c_[X.ravel(), Y.ravel()]
    M = np.arange(0, plan.END, 30); Q = np.array([plan.at(m) for m in M]); hq = np.array([plan.height(m) for m in M]); H = np.zeros(len(P))
    for i in range(0, len(P), 20000): p = P[i:i + 20000]; w = 1 / ((p[:, None, 0] - Q[None, :, 0]) ** 2 + (p[:, None, 1] - Q[None, :, 1]) ** 2 + 400) ** 1.5; H[i:i + 20000] = (w * hq).sum(1) / w.sum(1)
    d, i = cKDTree(plan.L).query(P); own = plan.ELE[i]; t = np.clip((d - 40) / 120, 0, 1); t = t * t * (3 - 2 * t); H = own * (1 - t) + H * t - .12 * (d > 9)
    H = ndimage.gaussian_filter(H.reshape(X.shape), .6); _g.update(H=H, d=d.reshape(X.shape), x=x, y=y); return H, _g['d']
def ground(x, y): H, _ = field(); return float(ndimage.map_coordinates(H, [[(Y1 - y) / CELL], [(x - X0) / CELL]], order=1, mode='nearest')[0])


def main():
    import build_terrain_grid as B
    H, d = field(); ny, nx = H.shape; g = open(os.path.join(B.ROOT, 'routes/parks/lasvegas.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(X0, Y1); south, east = plan.ll(X1, Y0); cfg = dict(padM=3000, coarseM=40, fineM=500, fineCellM=CELL, floorM=0)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 636.0))
    B.finish('lasvegas', cfg, pts, g, Flat, np.round(H, 2), north, west, south, east, nx, ny, plan.KY, plan.KX, None); cover(H, d)


def cover(H, d):
    """what covers the land (20 m cells): town all round the lap, bare desert scrub past it; one shed nobody sees, because the city's builder wants a house on its map"""
    k = 2; D = d[::k, ::k]; ny, nx = D.shape; lc = np.where(D < 1300, 10, 6).astype(np.uint8); north, west = plan.ll(X0, Y1); south, east = plan.ll(X1, Y0)
    J = {'format': 'bikefree-places-1', 'attribution': 'An invented city on a real street circuit (tools/lasvegas/)', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, int(lc.size)]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(2900, -2900)), [-20, -20, 20, -20, 20, 20, -20, 20], 3, 0, 2]]}
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(plan.ROOT, 'routes/scenes/lasvegas-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes')


def far():
    """the valley's rim as the survey has it (AWS terrain tiles, zoom 9), its rise over the plain drawn 1.45 times taller, so that it stands over the roofs"""
    from PIL import Image
    from lasvegas import way
    n, c, z = 261, 400.0, 9; g = (np.arange(n) - (n - 1) / 2) * c; X, Y = np.meshgrid(g, -g); la = way.LA0 + Y / plan.KY; lo = way.LO0 + X / plan.KX; N = 2 ** z; T = {}
    tx = (lo + 180) / 360 * N; ty = (1 - np.arcsinh(np.tan(np.radians(la))) / math.pi) / 2 * N; H = np.zeros(X.shape)
    for a, b in sorted({(int(a), int(b)) for a, b in zip(tx.ravel(), ty.ravel())}):
        q = subprocess.run(['curl', '-sSf', '-m', '40', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a}/{b}.png'], capture_output=True, check=True).stdout; p = np.asarray(Image.open(io.BytesIO(q)).convert('RGB')).astype(float); T[a, b] = p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768
    for (a, b), t in T.items(): k = (tx.astype(int) == a) & (ty.astype(int) == b); H[k] = t[((ty[k] % 1) * 256).astype(int), ((tx[k] % 1) * 256).astype(int)]
    R = np.hypot(X, Y); H = 634 + (ndimage.gaussian_filter(H, .45) - 634) * np.where(H > 634, 1.45, 1); t = np.clip((R - 5200) / 4000, 0, 1); H = 634 * (1 - t) + H * t
    d = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/lasvegas/ground.py: the mountains round the valley, 1.45 times taller', 'attribution': 'Terrain Tiles (Mapzen, AWS): USGS 3DEP and others', 'center': [round(way.LA0, 6), round(way.LO0, 6)], 'n': n, 'cellM': c, 'base': 0.0, 'h': base64.b64encode(np.round(H).astype('<i2').tobytes()).decode(), 'snow': [9000.0, 9500.0], 'seaCut': 0}
    f = os.path.join(plan.ROOT, 'routes/scenes/lasvegas-far.json'); json.dump(d, open(f, 'w'), separators=(',', ':')); print('  far land', round(H.min()), round(H.max()), os.path.getsize(f) // 1024, 'KB, zipped', len(gzip.compress(open(f, 'rb').read(), mtime=0)) // 1024)
    a = np.degrees(np.arctan2(X, Y)) % 360; print('  skyline (deg over the plain):', {b: round(float(np.degrees(np.arctan2(H - 636, R))[(np.abs(a - b) < 5) & (R > 6000)].max()), 1) for b in range(0, 360, 30)})
if __name__ == '__main__':
    if 'far' in sys.argv: far()
    else: main()
