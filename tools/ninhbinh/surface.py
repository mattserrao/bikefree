#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/ninhbinh-places.bin.gz). paint: the rice plots seen from above, green or ripe (textures/land/ninhbinh.webp; js/world/toolbox/materials/land-paint.js "plots"; the red below the colours says which: 222 young rice, 237 ripe; js/engine/delta-crops.js grows them).
python3 tools/ninhbinh/surface.py      (after land.py and way.py)"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from far_cover import write
from ninhbinh import plan, towers, way as Wy
from ninhbinh.land import S, noise, raster, road, shape
from ninhbinh.plan import KX, KY, ROOT, ll
PLACES = os.path.join(ROOT, 'routes/scenes/ninhbinh-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/ninhbinh.webp')
FIELDS = os.path.join(ROOT, 'tools/ninhbinh/fields.png')      # the same plots for places.py: 0 grass, 1 young rice, 2 ripe
X0, X1, Y0, Y1 = -5000., 2200., -1000., 8800.; CELL = 5.
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]
WOOD, GRASS, FARM, SCRUB, ROCK, WATER = 1, 4, 5, 6, 7, 11
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
h01 = lambda *k: (lambda v: v - np.floor(v))(np.sin(sum(np.asarray(q, float) * c for q, c in zip(k, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453)
YOUNG = ('#5f8a2c', '#6f9634', '#547c2a', '#7a9c3a', '#659033'); RIPE = ('#c0a03a', '#b8943a', '#c9ac48', '#a8923a', '#bfa244'); GARDEN = ('#5d7a30', '#7a7238', '#6a8436')
# how much of the rice is ripe, by the ride's metres (plan): the way home rides through gold
GOLD = [(0, .42), (2200, .40), (3300, .10), (9700, .30), (11700, .50), (12900, .45), (16000, .6), (17800, .88), (22300, .92)]
# places that stay free of plots: (from, to, side, how far out)
FREE = [(0, 540, 1, 46), (0, 120, -1, 60), (10560, 11720, 1, 130), (10560, 11720, -1, 150), (22040, 22300, 1, 60), (22040, 22300, -1, 50), (20690, 20752, 1, 17), (14150, 14205, 1, 20)]


def main():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + np.arange(nx) * CELL, Y1 - np.arange(ny) * CELL); h, ids = shape(x, y); r, m, side, z = road(x, y); gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), CELL); sl = np.hypot(gx, gy); wet = ids > 0; shore = ndimage.distance_transform_edt(~wet) * CELL
    T = np.full(x.shape, 1e4)
    for t in towers.LIST: T = np.minimum(T, np.hypot(x - t['x'], y - t['y']) - t['w'] * .5)
    # plots along the road first, further off a turned grid, each strip bent a little
    wob = lambda q, k: 7 * noise(x, y, q, k); L_ = 52.; dl = r + .5 * wob(120, 1); row = np.floor((dl - 8.5) / 26.); al = m + 23 * h01(row, side); col = np.floor(al / L_); e1 = np.minimum(np.minimum(np.mod(al, L_), L_ - np.mod(al, L_)), np.minimum(np.mod(dl - 8.5, 26.), 26. - np.mod(dl - 8.5, 26.)))
    c, s = math.cos(.38), math.sin(.38); u, v = c * x + s * y + 1.6 * wob(210, 3), -s * x + c * y + 1.6 * wob(210, 4); cu, cv = np.floor(u / 56), np.floor(v / 31); e2 = np.minimum(np.minimum(np.mod(u, 56), 56 - np.mod(u, 56)), np.minimum(np.mod(v, 31), 31 - np.mod(v, 31))); far = r > 86
    k1, k2, k3 = (np.where(far, h01(cu, cv, q), h01(col, row, side, q + 7)) for q in (1, 2, 3)); e = np.where(far, e2, e1)
    on = (h < 3.1) & (sl < .10) & ~wet & (shore > 7) & (T > 14) & (e > np.where(far, 2.6, 1.9)) & (r > 8) & (k1 < .95)
    a, b = plan.CAVE; on &= ~((m > a - 60) & (m < b + 60) & (r < 270))
    for a, b, sd, w in FREE: on &= ~((m > a) & (m < b) & (side == sd) & (r < w))
    groves = raster(plan.unary_union(plan.GROVES), X0, Y1, nx, ny); on &= groves < .1
    from ninhbinh import layout
    for X, Y, rad in layout.yards(): on &= np.hypot(x - X, y - Y) > rad
    k = np.array(GOLD); ripe = k2 < np.interp(m, k[:, 0], k[:, 1]); P = np.zeros((ny * 2, nx, 3), np.uint8); P[:ny] = rgb('#5d6f34')
    for cols, q, red in ((YOUNG, on & ~ripe, 222), (RIPE, on & ripe, 237)):
        K = np.array([rgb(w) for w in cols]); i = np.minimum((k3 * len(cols)).astype(int), len(cols) - 1); P[:ny][q] = np.clip(K[i[q]] * (.93 + .14 * h01(k3[q], k1[q]))[:, None], 0, 255); P[ny:, :, 0][q] = red
    has = P[ny:, :, 0] > 0; dist, (jj, ii) = ndimage.distance_transform_edt(~has, return_indices=True); P[:ny] = np.where((dist < 3)[..., None], P[:ny][jj, ii], P[:ny]); os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, lossless=True, quality=100, method=4); Image.fromarray(np.where(P[ny:, :, 0] > 229, 2, np.where(P[ny:, :, 0] > 200, 1, 0)).astype(np.uint8)).save(FIELDS, optimize=True); print(os.path.basename(PICTURE), (nx, ny * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX, 'plots', round(float(on.mean()), 2))
    # what the planter reads: woods on the ridge's flanks, round the towers' feet and on the points of land
    q = 4; w = lambda a: a[::q, ::q]; n1 = w(noise(x, y, 70, 71)); out = np.full(w(h).shape, GRASS); out = np.where(w(on), GRASS, out); hh, rr, TT = w(h), w(r), w(T); out = np.where((hh > 9) & (n1 > -.35), WOOD, out); out = np.where((hh > 9) & (n1 <= -.35), SCRUB, out)
    ex, ey = w(x), w(y); bare = (ex > 1070) & (ex < 1290) & (ey > 2640) & (ey < 3040); out = np.where(bare, SCRUB, out); west = (ex > 300) & (ex <= 960) & (ey > 2100) & (ey < 3250) & (hh > 9); out = np.where(west, np.where(n1 > -.02, WOOD, SCRUB), out)      # (the dragon's rock is bare, and nothing tall stands before the view)
    out = np.where((TT < 16) & (rr > 30), WOOD, out); out = np.where(w(groves) > .4, WOOD, out); out = np.where(w(wet), WATER, out); ky, kx = out.shape; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + kx * CELL * q, Y1 - ky * CELL * q)
    D = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/ninhbinh/surface.py', 'provenance': {'tool': 'tools/ninhbinh/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': int(CELL * q), 'nx': kx, 'ny': ky, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*Wy.place(-3500, 6900), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 9000, 700]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', D, blob, 'tools/ninhbinh/surface.py'); print(os.path.getsize(PLACES) // 1024, 'KB cover')


if __name__ == '__main__': main()
