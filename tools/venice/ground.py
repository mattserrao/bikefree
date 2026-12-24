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
    m = sum(raster((ny, nx), x0, y1, g) for g in soft); m = ndimage.gaussian_filter(np.clip(m, 0, 1), 1.6); H = np.maximum(H, np.where(m > .02, -1.6 + 2.35 * m, -99))      # (salt marsh: just out of the water)
    g = open(os.path.join(B.ROOT, 'routes/parks/venice.gpx')).read(); pts = np.array([(float(a), float(b)) for a, b in re.findall(r'lat="([\d.-]+)" lon="([\d.-]+)"', g)])
    north, west = plan.ll(x0, y1); south, east = plan.ll(x1, y0); cfg = dict(padM=PAD, coarseM=40, fineM=700, fineCellM=CELL, floorM=-8); mlat, mlon = plan.KY, plan.KX
    class Flat: sample = staticmethod(lambda la, lo: np.full(np.shape(la), 1.7))
    B.finish('venice', cfg, pts, g, Flat, H, north, west, south, east, nx, ny, mlat, mlon, None)
if __name__ == '__main__': main()
