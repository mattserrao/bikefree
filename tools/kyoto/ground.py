"""[kyoto treatment] The ground of the invented old Kyoto, written straight into the route's grid file: a town plain that follows the road's own heights, hills round it, water beds pressed below each pond and river. No survey is read.
  python3 -m kyoto.ground        (in tools/) → routes/scenes/kyoto-terrain.grid.bin.gz, kyoto-places.bin.gz, kyoto-far.json"""
import base64, gzip, json, math, os, re, struct, sys
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_terrain_grid as B
from kyoto import land, plan
CELL, PAD = 5, 3300
BANKED = [(0, 98), (610, plan.NIGHT[1] + 60), (plan.KAMO + 40, plan.TEA[0]), (plan.KINB - 330, plan.KINB - 40), (plan.NINNA - 150, plan.CHERRY[0] + 60), (plan.BAMBOO[1] + 40, plan.END)]      # where streets run: the ground lies under their pavements


def raster(shape, x0, y1, geom, cell=CELL, k=2):
    im = Image.new('L', (shape[1] * k, shape[0] * k), 0); d = ImageDraw.Draw(im); at = lambda P: [(round((x - x0) / cell * k + .5, 2) + .003, round((y1 - y) / cell * k + .5, 2) + .003) for x, y in P]      # (rounded: another computer's last digit must not move a cell)
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(at(g.exterior.coords), fill=255); [d.polygon(at(h.coords), fill=0) for h in g.interiors]
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX), float) / 255


def frame():
    P = plan.L; x0, x1, y0, y1 = P[:, 0].min() - PAD, P[:, 0].max() + PAD, P[:, 1].min() - PAD, P[:, 1].max() + PAD; nx, ny = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1; return x0, y1, nx, ny


def field():
    """the whole land in metres, rows from the north"""
    x0, y1, nx, ny = frame(); X, Y = np.meshgrid(x0 + np.arange(nx) * CELL, y1 - np.arange(ny) * CELL); r = np.random.default_rng(794)
    noise = lambda s: ndimage.zoom(r.standard_normal((ny // s + 4, nx // s + 4)), s, order=3)[:ny, :nx]
    # the plain: the road's heights carried out evenly
    m = np.arange(0, plan.END, 40.); q = np.array([plan.at(v) for v in m]); h = np.array([plan.height(v) for v in m]); c = 16; Xc, Yc = X[::c, ::c], Y[::c, ::c]; D = np.hypot(Xc[..., None] - q[:, 0], Yc[..., None] - q[:, 1]); W = np.exp(-D / 260) / (D * D + 60 ** 2); G = (W * h).sum(-1) / W.sum(-1); G = ndimage.zoom(G, c, order=1)[:ny, :nx]; G = np.pad(G, ((0, ny - G.shape[0]), (0, nx - G.shape[1])), mode='edge')
    T = cKDTree(plan.L); d, i = T.query(np.c_[X.ravel(), Y.ravel()], workers=-1); d = d.reshape(ny, nx); i = i.reshape(ny, nx); hs = np.array([plan.height(v) for v in plan.S]); R_ = hs[i]; metre = plan.S[i]
    k = np.clip((d - 14) / 130, 0, 1); k = k * k * (3 - 2 * k); H = R_ + (G - R_) * k + .35 * noise(40) * k
    # the hills
    rug = 1 - np.abs(np.tanh(noise(64) * 1.2)); rug2 = 1 - np.abs(np.tanh(noise(26) * 1.2)); up = np.zeros_like(H)
    for hx, hy, a, b, top, sharp in land.HILLS:
        e = np.hypot((X - hx) / a, (Y - hy) / b); w = np.clip(1.25 - e, 0, 1.25) / 1.25; up = np.maximum(up, top * (w * w * (3 - 2 * w)) ** sharp * (.74 + .34 * rug + .12 * rug2))
    up = ndimage.gaussian_filter(up, 7)      # (rounded tops: a sharp ridge is cut off by the coarse far ground, and its trees stand in the air)
    keep = np.clip((d - 26) / 150, 0, 1) ** 1.25; wet = raster((ny, nx), x0, y1, land.WET); dw = ndimage.distance_transform_edt(wet < .5) * CELL; keep = keep * np.clip((dw - 10) / 120, 0, 1) ** 1.1
    f = np.hypot(*(np.array([(X - land.PAV[0]), (Y - land.PAV[1])]))); keep = keep * np.clip((f - 60) / 90, 0, 1); H = H + up * keep
    # the tea climbs a slope on the right of its road; a knoll for the tea house; the flooded fields go up in steps
    uu = np.array([plan.way(v) for v in plan.S]); pp = plan.L[i]; lat = (X - pp[..., 0]) * uu[i][..., 1] - (Y - pp[..., 1]) * uu[i][..., 0]; ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); al = lambda a, b, c, e: ease((metre - a) / (b - a)) * (1 - ease((metre - c) / (e - c)))
    H = H + al(plan.TEA[0] + 30, plan.TEA[0] + 110, plan.TEA[1] - 150, plan.TEA[1] - 60) * np.where(lat > 0, .25 * np.clip(d - 10.5, 0, 64) - .25 * np.clip(d - 86, 0, 64), 0)
    kx, ky, r0, r1, kh = land.KNOLL; H = H + kh * ease((r1 - np.hypot(X - kx, Y - ky)) / (r1 - r0)) * ease((d - 9) / 8)
    H = H - al(12790, 12834, 13582, 13625) * land.STEP * (ease((d - 24) / 4) + ease((d - 43) / 4)) * (1 - ease((d - 84) / 60))
    # under a street's pavements and its houses' feet the ground lies a little lower than the road
    st = np.zeros_like(H, bool)
    for a, b in BANKED: st |= (metre >= a) & (metre <= b)
    drop = np.where(st, .62 * np.clip((16 - d) / 5, 0, 1), (.52 + .3 * ((metre > plan.BAMBOO[0]) & (metre < plan.BAMBOO[1]) | (metre > plan.FARB[1] - 60) & (metre < plan.LAST[0]))) * np.clip((11 - d) / 4.5, 0, 1)); drop = np.where((metre > plan.FARB[1] - 70) & (metre < plan.LAST[0]), 1.2 * np.clip((13 - d) / 4, 0, 1), drop); H = H - drop
    # the waters: beds well below, banks that fall inside the walls
    ids = np.zeros((ny, nx), np.uint8)
    for n, (name, geom, lv) in enumerate(land.WATERS, 1):
        ins = raster((ny, nx), x0, y1, geom) > .5 if name[:5] != 'Paddy' else contains_xy(geom, X, Y);      # (a field by the middle of each cell: the drawn polygon's edge falls out differently on another computer)
        far = ndimage.distance_transform_edt(ins) * CELL; out = ndimage.distance_transform_edt(~ins) * CELL; canal = name in ('Shirakawa', 'Sosui') or name[:5] == 'Paddy'
        H = np.where(ins, np.minimum(H, lv - .5 - np.minimum(far * .22, 2.2)), H); bank = lv + .30 + (out - 0) * (.55 if not canal else 3); near_ = (out > 0) & (out < (60 if name[:5] != 'Paddy' else 7.3))
        H = np.where(near_ & ~canal & (out < 22), np.minimum(H, np.maximum(bank, lv + .3)), H); H = np.where(near_, np.maximum(H, lv + .28), H); ids[(ndimage.binary_dilation(ins, iterations=2 if not canal else 3) if name[:5] != 'Paddy' else ins) & (ids == 0)] = n
    br = np.zeros_like(st)
    for b in plan.BR: br |= (metre >= b['m'] - b['half'] + (26 if b['half'] > 60 else 8)) & (metre <= b['m'] + b['half'] - 8)
    ids[(d < np.where((metre > plan.TOGE - 120) & (metre < plan.TOGE), 15, np.where((metre > plan.SHIRA[0] - 40) & (metre < plan.PATH[1] + 60), 6.6, 11.4))) & ~br] = 0      # (the road's own strip is land, off the bridges)
    H = np.where((d < 6.5) & (wet < .3), np.maximum(H, R_ - 1.2), H)
    H = np.round(H * 64) / 64 + .0013      # (heights in steps of 1/64 m, the same number on every computer; a little beside them, so that no sum falls on the half of a centimetre)
    return H, ids, X, Y, x0, y1, nx, ny


_S = None
def ground_at(x, y):
    """the baked land under a place of the plan"""
    global _S
    if _S is None:
        f = os.path.join(B.ROOT, 'tools/.cache/kyoto-ground.npz')      # (left there by this file's own run; without it the land is worked out again: some seconds)
        if os.path.exists(f): z = np.load(f); _S = (z['H'].astype(float), float(z['x0']), float(z['y1']))
        else: H, _, _, _, x0, y1, _, _ = field(); _S = (H.astype(np.float32).astype(float), float(x0), float(y1))
    H, x0, y1 = _S; return float(ndimage.map_coordinates(H, [[(y1 - y) / CELL], [(x - x0) / CELL]], order=1, mode='nearest')[0])


def main():
    H, ids, X, Y, x0, y1, nx, ny = field(); os.makedirs(os.path.join(B.ROOT, 'tools/.cache'), exist_ok=True); np.savez_compressed(os.path.join(B.ROOT, 'tools/.cache/kyoto-ground.npz'), H=H.astype(np.float32), x0=x0, y1=y1)
    x1, y0 = x0 + (nx - 1) * CELL, y1 - (ny - 1) * CELL; g = open(os.path.join(B.ROOT, 'routes/parks/kyoto.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(x0, y1); south, east = plan.ll(x1, y0); cfg = dict(padM=PAD, coarseM=40, fineM=620, fineCellM=CELL, floorM=0, lakeStep=1)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 40.))
    lakes = [{'id': n, 'level': lv, 'areaHa': round(geom.area / 1e4, 1), 'name': name} for n, (name, geom, lv) in enumerate(land.WATERS, 1)]
    B.finish('kyoto', cfg, pts, g, Flat, H, north, west, south, east, nx, ny, plan.KY, plan.KX, ids, lakes); cover(x0, x1, y0, y1, H, X, Y); far()


def cover(x0, x1, y0, y1, H, X, Y):
    """a map of places with one shed nobody sees (the city's builder wants a house on the map) and the land cover: town on the plain, woods on the hills, fields by the pond, water"""
    c = 20; nx, ny = int((x1 - x0) / c) + 1, int((y1 - y0) / c) + 1; k = c // CELL; h = H[::k, ::k][:ny, :nx]; gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), c); steep = np.hypot(gx, gy); lc = np.full((ny, nx), 10, np.uint8); r = np.random.default_rng(3); n_ = ndimage.zoom(r.standard_normal((ny // 12 + 4, nx // 12 + 4)), 12, order=3)[:ny, :nx]
    lc[steep > .11] = 3; lc[(steep > .11) & (n_ > .55)] = 2; lc[(steep > .11) & (n_ < -.45)] = 1; lc = np.where(ndimage.binary_opening(lc != 10, iterations=2), lc, 10).astype(np.uint8); im = Image.fromarray(lc); d = ImageDraw.Draw(im); at = lambda P: [((x - x0) / c, (y1 - y) / c) for x, y in P]
    for g in getattr(land.GREEN, 'geoms', [land.GREEN]): d.polygon(at(g.exterior.coords), fill=4)
    im2 = np.asarray(im, np.uint8).copy(); w_ = lc != 10; im2[w_ & (im2 == 4)] = lc[w_ & (im2 == 4)]; im = Image.fromarray(im2); d = ImageDraw.Draw(im)      # (the hills keep their woods)
    for geom, v in [(land.TEAFIELD, 4), (land.FIELDS, 5), (Polygon([tuple(plan.off(plan.END - q, l)) for q, l in ((60, -52), (60, 40), (-1, 40), (-1, -52))]).buffer(26), 5), *[(g, 3) for g in land.WOODS[:1]], (land.WOODS[1], 2), (land.WOODS[2], 1), (land.WOODS[3], 3)] + [(w[1], 11) for w in land.WATERS if w[0] not in ('Shirakawa', 'Sosui') and 'Paddy' not in w[0]]:
        for g in getattr(geom, 'geoms', [geom]): d.polygon(at(g.exterior.coords), fill=v)
    lc = np.asarray(im, np.uint8); north, west = plan.ll(x0, y1); south, east = plan.ll(x1, y0)
    J = {'format': 'bikefree-places-1', 'attribution': 'An invented place (tools/kyoto/plan.py)', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': c, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, lc.size]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(-1500, 1500)), [-3, -3, 3, -3, 3, 3, -3, 3], 1, 0, 2, 3, 0, 300]], 'lifts': [], 'power': [], 'dams': []}
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(B.ROOT, 'routes/scenes/kyoto-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes')


def far():
    """beyond the grid: the wooded ranges that stand round Kyoto on three sides, open to the south → routes/scenes/kyoto-far.json"""
    from kyoto import way
    n, c = 241, 260.0; r = np.random.default_rng(1200); g = (np.arange(n) - (n - 1) / 2) * c; X, Y = np.meshgrid(g, -g); R = np.hypot(X, Y); A = np.degrees(np.arctan2(X, Y)); noise = lambda s: ndimage.zoom(r.standard_normal((n // s + 3, n // s + 3)), s, order=3)[:n, :n]
    ridge = lambda s: 1 - np.abs(np.tanh(noise(s) * 1.1)); open_ = np.clip((np.abs(np.abs(A) - 180) - 26) / 34, 0, 1); foot = np.clip((R - 5000) / 4200, 0, 1); H = 46 + open_ * foot ** 1.2 * (150 + 470 * ridge(14) ** 1.4 * (.6 + .5 * ridge(6)) + 120 * ridge(3)); H = np.round(H).astype('<i2')
    d = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/kyoto/ground.py: invented ranges round the plain', 'attribution': 'Invented', 'center': [round(way.LA0, 6), round(way.LO0, 6)], 'n': n, 'cellM': c, 'base': 0.0, 'h': base64.b64encode(H.tobytes()).decode(), 'snow': [8000.0, 9000.0], 'seaCut': 0}
    f = os.path.join(B.ROOT, 'routes/scenes/kyoto-far.json'); json.dump(d, open(f, 'w'), separators=(',', ':')); print('  far land', H.min(), H.max(), os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__': main()
