"""[guanajuato, 28 Dec 2026] The ground, written straight into the route's grid file from land.py; the map of places with what covers the hills; the far mountains.
  python3 -m guanajuato.ground [far]       (in tools/) -> routes/scenes/guanajuato-terrain.grid.bin.gz, guanajuato-places.bin.gz (and with "far", once, guanajuato-far.json)"""
import base64, gzip, json, os, re, struct, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_terrain_grid as B
from guanajuato import land, plan


def main():
    H, d = land.field(); ny, nx = H.shape; g = open(os.path.join(B.ROOT, 'routes/parks/guanajuato.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(land.X0, land.Y1); south, east = plan.ll(land.X1, land.Y0); cfg = dict(padM=3000, coarseM=20, fineM=700, fineCellM=land.CELL, lakeStep=1, floorM=1900)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 2020.0))
    B.finish('guanajuato', cfg, pts, g, Flat, np.where(d > 160, np.round(H * 5) / 5, np.where(d > 45, np.round(H, 1), np.round(H, 2))), north, west, south, east, nx, ny, plan.KY, plan.KX, land._g['lake'].astype(int), [{'id': 1, 'level': land.WATER, 'areaHa': round(land.LAKE.area / 1e4, 1), 'name': 'Presa de la Olla'}]); cover(H, d)


def cover(H, d):
    """what covers the land (20 m cells): town in the bowl, dry grass and thorn scrub on the hills, a few oaks in the high folds; one shed in a yard nobody sees, because the city's builder wants a house on its map"""
    k = 4; h = H[::k, ::k]; q = d[::k, ::k]; ny, nx = h.shape; x, y = np.meshgrid(land._g['x'][::k], land._g['y'][::k]); r = np.random.default_rng(1741); n = ndimage.gaussian_filter(r.standard_normal(h.shape), 3) * 6; slope = np.hypot(*np.gradient(h)) / 20
    town = ((q < 120) & (x < 520) & (y > -330) & (h < 2076)) | ((q < 26) & (y > -1000) & (x > 200)); lc = np.where(town, 10, np.where(n > .35, 1, np.where(n < -.45, 4, 6))); lc = np.where(slope > .95, 7, lc); lc = np.where(land._g['lake'][::k, ::k], 11, lc).astype(np.uint8)
    from guanajuato import rd; from shapely.geometry import Point; import shapely
    P = shapely.points(np.c_[x.ravel(), y.ravel()]); inside = lambda a, b, l, r: shapely.contains(rd.strip(a, b, l, r, 10), P).reshape(h.shape)
    lc[inside(rd.LOOKOUT - 420, rd.LOOKOUT + 120, -14, 70) & (lc == 10)] = 6; lc[inside(rd.K(3290), rd.K(4890), -36, 30) & (lc != 10)] = 6; lc[inside(rd.K(4890), rd.K(5870), -30, 45) & (lc == 1)] = 4; lc[inside(rd.K(5870), rd.K(7010), -16, 16)] = 10      # (no paving on the lookout's slope; the flower fields' own soil)
    north, west = plan.ll(land.X0, land.Y1); south, east = plan.ll(land.X1, land.Y0)
    J = {'format': 'bikefree-places-1', 'attribution': 'Drawn by tools/guanajuato/ground.py; buildings (c) OpenStreetMap contributors, ODbL', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, lc.size]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(-2600, 1900)), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 2, 3, 0, 2000]], 'lifts': [], 'power': [], 'dams': []}
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(B.ROOT, 'routes/scenes/guanajuato-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes')
if __name__ == '__main__': main()
