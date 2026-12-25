"""[venice, 24 Dec 2026] The ground of the invented lagoon, written straight into the route's grid file: level islands, their edges 5 m inside the walls that stand at the water, a shallow bed that deepens away from the shore. No survey is read.
  python3 -m venice.ground        (in tools/) → routes/scenes/venice-terrain.grid.bin.gz"""
import os, re, sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_terrain_grid as B
from venice import land, plan
CELL, PAD, UP = 5, 3200, 1.45


def raster(shape, x0, y1, geom):
    k = 2; im = Image.new('L', (shape[1] * k, shape[0] * k), 0); d = ImageDraw.Draw(im); at = lambda P: [((x - x0) / CELL * k + .5, (y1 - y) / CELL * k + .5) for x, y in P]
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(at(g.exterior.coords), fill=255); [d.polygon(at(h.coords), fill=0) for h in g.interiors]
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX), float) / 255


def main():
    P = plan.L; x0, x1, y0, y1 = P[:, 0].min() - PAD, P[:, 0].max() + PAD, P[:, 1].min() - PAD, P[:, 1].max() + PAD; nx, ny = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1; x1, y0 = x0 + (nx - 1) * CELL, y1 - (ny - 1) * CELL
    hard, soft = land.LAND, land.MARSH; inn = raster((ny, nx), x0, y1, hard.buffer(-4.2)); d = ndimage.distance_transform_edt(inn < .5) * CELL
    H = np.where(inn > .5, UP, UP - np.maximum(0, d - 1) * .85); H = np.maximum(H, -1.4 - np.minimum(d * .004, 3.2))
    road = raster((ny, nx), x0, y1, land.LineString(plan.L).buffer(6)); r = ndimage.distance_transform_edt(road < .5) * CELL; H = np.where(inn > .5, np.minimum(H, .64 + (UP - .64) * np.clip((r - 6) / 5, 0, 1)), H)      # (beside the road the pavements lie on it: it stays well under them)
    isla = raster((ny, nx), x0, y1, land.ISLA.buffer(-4.2)); H = np.where((inn > .5) & (isla > .5), np.where(r < 6, 1.0, 1.0 + (plan.QUAY + .16 - 1.0) * np.clip((r - 6) / 4, 0, 1)), H)      # (the garden island is grass: it comes up to the pavement)
    dry = land.unary_union([land.LineString(plan.L).buffer(4.4), land.LineString([tuple(plan.at(v)) for v in range(4872, 4930, 4)]).buffer(6.0)]).difference(land.unary_union([land.LineString([tuple(plan.at(v)) for v in np.arange(b['m'] - b['gap'] - 2, b['m'] + b['gap'] + 2.1, 2)]).buffer(9, cap_style=2) for b in plan.BR])); H = np.where(raster((ny, nx), x0, y1, dry) > .2, np.maximum(H, .07), H)      # (a causeway's own core stands out of the water, inside its walls)
    m = sum(raster((ny, nx), x0, y1, g) for g in soft); m = ndimage.gaussian_filter(np.clip(m, 0, 1), 1.6); H = np.maximum(H, np.where(m > .02, -1.6 + 2.35 * m, -99))      # (salt marsh: just out of the water)
    g = open(os.path.join(B.ROOT, 'routes/parks/venice.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(x0, y1); south, east = plan.ll(x1, y0); cfg = dict(padM=PAD, coarseM=40, fineM=700, fineCellM=CELL, floorM=-8); mlat, mlon = plan.KY, plan.KX
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 1.7))
    B.finish('venice', cfg, pts, g, Flat, H, north, west, south, east, nx, ny, mlat, mlon, None)
    cover(x0, x1, y0, y1)


def cover(x0, x1, y0, y1):
    """a map of places with one shed in a yard nobody sees (the city's builder wants a house on the map; no real one belongs here) with its land cover: town on the islands, scrub on the marsh and in the gardens, water between"""
    import base64, gzip, json, struct
    c = 20; nx, ny = int((x1 - x0) / c) + 1, int((y1 - y0) / c) + 1; im = Image.new('L', (nx, ny), 11); d = ImageDraw.Draw(im); at = lambda P: [((x - x0) / c, (y1 - y) / c) for x, y in P]
    for geom, v in [(land.LAND.buffer(6), 10), (land.BURANO.buffer(-14), 4), (land.ISLA.buffer(16), 4), *[(g, 6) for g in land.MARSH]]:
        for g in getattr(geom, 'geoms', [geom]): d.polygon(at(g.exterior.coords), fill=v)
    lc = np.asarray(im, np.uint8); north, west = plan.ll(x0, y1); south, east = plan.ll(x1, y0)
    H = {'format': 'bikefree-places-1', 'attribution': 'An invented place (tools/venice/plan.py)', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': c, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, lc.size]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(-1500, 300)), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 2, 3, 0, 300]], 'lifts': [], 'power': [], 'dams': []}
    js = json.dumps(H, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(B.ROOT, 'routes/scenes/venice-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes')
if __name__ == '__main__': main()


def alps():
    """the far land: the plain's low shore, and beyond it, from the north-west round to the north-east, the snow of the Dolomites as they stand on a clear morning, nearer and taller than they are → routes/scenes/venice-far.json"""
    import base64, json
    from venice import way
    n, c = 241, 280.0; r = np.random.default_rng(1204); g = (np.arange(n) - (n - 1) / 2) * c; X, Y = np.meshgrid(g, -g); R = np.hypot(X, Y); A = np.degrees(np.arctan2(X, Y)); noise = lambda s: ndimage.zoom(r.standard_normal((n // s + 3, n // s + 3)), s, order=3)[:n, :n]
    ridge = lambda s: 1 - np.abs(np.tanh(noise(s) * 1.1)); arc = np.exp(-((A + 8) / 52.0) ** 4); foot = np.clip((R - 10500) / 5200, 0, 1) * np.clip((27000 - R) / 5000, 0, 1); M_ = foot ** 1.4 * arc * (260 + 1150 * ridge(12) ** 1.5 * (.5 + .5 * ridge(5)) + 330 * ridge(3) * ridge(7)) * 1.6
    land_ = np.clip((R - 7800 + 900 * noise(20)) / 900, 0, 1) * np.where((A > -140) & (A < 72), 1, 0); H = np.where(land_ > .05, 2.5 + 9 * land_ + M_, -6.0); H = np.round(ndimage.gaussian_filter(H, .5) if False else H).astype('<i2')
    d = {'format': 'bikefree-far-terrain-1', 'note': 'GENERATED by tools/venice/ground.py: an invented shore, and the Dolomites behind it', 'attribution': 'Invented', 'center': [round(way.LA0, 6), round(way.LO0, 6)], 'n': n, 'cellM': c, 'base': 0.0, 'h': base64.b64encode(H.tobytes()).decode(), 'snow': [620.0, 1050.0], 'seaCut': 0}
    f = os.path.join(B.ROOT, 'routes/scenes/venice-far.json'); json.dump(d, open(f, 'w'), separators=(',', ':')); print('  far land', H.min(), H.max(), os.path.getsize(f) // 1024, 'KB')
if __name__ == '__main__': alps()
