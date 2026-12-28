"""[monaco, 27 Dec 2026] The ground, written straight into the route's grid file from land.py; the map of places with what covers the hills; the far mountains.
  python3 -m monaco.ground [far]       (in tools/) -> routes/scenes/monaco-terrain.grid.bin.gz, monaco-places.bin.gz (and with "far", once, monaco-far.json)"""
import base64, gzip, json, os, re, struct, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build_terrain_grid as B
from monaco import land, plan


def main():
    H, d = land.field(); ny, nx = H.shape; g = open(os.path.join(B.ROOT, 'routes/parks/monaco.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(land.X0, land.Y1); south, east = plan.ll(land.X1, land.Y0); cfg = dict(padM=3000, coarseM=10, fineM=700, fineCellM=land.CELL, floorM=-30)
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 3.0))
    B.finish('monaco', cfg, pts, g, Flat, np.round(H, 2), north, west, south, east, nx, ny, plan.KY, plan.KX, None); cover(H, d)


def smooth_(a, b, v): return np.clip((v - a) / (b - a), 0, 1)
def cover(H, d):
    """what covers the land (20 m cells): town in the bowl, umbrella pines and scrub above it, bare limestone high up; one shed in a yard nobody sees, because the city's builder wants a house on its map"""
    k = 4; h = H[::k, ::k]; ny, nx = h.shape; x, y = np.meshgrid(land._g['x'][::k], land._g['y'][::k]); r = np.random.default_rng(377); n = ndimage.gaussian_filter(r.standard_normal(h.shape), 3) * 6; slope = np.hypot(*np.gradient(h)) / 20
    lc = np.where(h < .5, 11, np.where((h < 150 + 40 * n) & (y > -1700), 10, np.where(n > -.42 - .5 * smooth_(500, 1000, h) * -1, 1, 6))); lc = np.where((h > 620 + 160 * n) & (slope > .5) | (slope > .95), 7, lc); lc = np.where((h > 1) & (np.hypot(x, y) > 2200) & (lc == 10), 6, lc).astype(np.uint8)      # (green scrub and pines well up the slopes, pale limestone only where it is steep)
    north, west = plan.ll(land.X0, land.Y1); south, east = plan.ll(land.X1, land.Y0)
    J = {'format': 'bikefree-places-1', 'attribution': 'Drawn by tools/monaco/ground.py; buildings (c) OpenStreetMap contributors, ODbL', 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': north, 'south': south, 'west': west, 'east': east, 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': plan.KY, 'mlon': plan.KX, 'h': {'$bin': [0, lc.size]}}, 'buildings': [[*(round(v, 6) for v in plan.ll(-1500, 300)), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 2, 3, 0, 300]], 'lifts': [], 'power': [], 'dams': []}
    js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); js += b' ' * ((4 - (8 + len(js)) % 4) % 4); f = os.path.join(B.ROOT, 'routes/scenes/monaco-places.bin.gz'); open(f, 'wb').write(gzip.compress(b'BFTG' + struct.pack('<I', len(js)) + js + lc.tobytes(), 9, mtime=0)); print('  wrote the places', os.path.getsize(f), 'bytes')
if __name__ == '__main__': main()
