#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/lemmon-places.bin.gz). paint: the ground's own colours from cactus to firs, laid over the engine's by hand (textures/land/lemmon.webp): red-gold desert earth, straw under the oaks, golden grit in the granite, needles under the pines, green under the firs.
python3 tools/lemmon/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from lemmon import land, plan, way as W
from lemmon.squeeze import ll, KX, KY, ROOT
from jokulsarlon.land import S
from paine.ground import noise
GRID = os.path.join(ROOT, 'routes/scenes/lemmon-terrain.grid.bin.gz'); PLACES = os.path.join(ROOT, 'routes/scenes/lemmon-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/lemmon.webp')
X0, X1, Y0, Y1 = -6400., 6400., -8800., 9200.; CELL = 10.
BROAD, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE = 1, 2, 3, 4, 6, 7, 8
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]
# the belts of the mountain by height on the ride's map: desert, oak, golden granite, pine, fir
OAK, GOLD, PINE, FIRS = 1125., 1300., 1682., 1800.
# open ground beside the road: from, to, how far out on the left, on the right, the share of it left open
OPEN = [(0, 800, 400, 400, .97), (4500, 5700, 60, 60, .85), (12600, 14500, 60, 30, .8), (14500, 17000, 420, 120, .96), (17600, 18000, 60, 160, .95), (17000, 17640, 40, 30, .9), (18900, 19300, 120, 60, .96), (6700, 7560, 90, 110, .97), (21200, 21700, 170, 60, .95), (22300, 23000, 260, 50, .95), (23700, 24300, 200, 90, .95), (25900, 27000, 75, 75, .93), (25420, 25660, 90, 60, .96), (14500, 17000, 420, 0, 1.)]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); G = Grid(GRID); H = G.H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.5), CELL); R = land.road_line(); r, m, side, P = R.near(x, y); past = (x - R.P[-1, 0]) * R.g[-1, 0] + (y - R.P[-1, 1]) * R.g[-1, 1]; return dict(x=x, y=y, h=h, sl=np.hypot(gx, gy), r=r, m=m, side=side, past=past)


def paint(F):
    x, y, h, sl, r, m, side, past = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'past')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 48, 63); z = h + 55 * a + 25 * b
    C = one * rgb('#a98260'); A = np.zeros(h.shape)
    def lay(col, k): nonlocal C, A; k = np.clip(k, 0, 1); C = mix(C, col, k); A = np.maximum(A, k) if A.any() else k
    belt = lambda lo, hi, w=35: S(lo - w, lo + w, z) * S(hi + w, hi - w, z)
    lay(mix(one * rgb('#a98260'), rgb('#946c4e'), S(-.15, .3, b)), belt(-1e4, OAK) * (.50 + .30 * S(-.1, .25, c + .5 * b))); lay(mix(one * rgb('#ada06e'), rgb('#948657'), S(-.12, .25, c)), belt(OAK, GOLD) * .62)
    lay(mix(one * rgb('#b99a68'), rgb('#a08158'), S(-.15, .2, b)), belt(GOLD, PINE) * (.40 + .40 * S(-.15, .2, c + .4 * b))); lay(mix(one * rgb('#866a4e'), rgb('#6f563f'), S(-.15, .2, c)), belt(PINE, FIRS, 26) * (.55 + .25 * S(-.2, .1, b)))
    lay(mix(one * rgb('#46562a'), rgb('#5c5234'), S(.05, .35, c + .4 * b)), belt(FIRS, 1e4, 26) * .78)
    lay(mix(one * rgb('#c4a574'), rgb('#cfb68a'), S(-.1, .2, c)), S(.75, 1.05, sl) * belt(1000, PINE + 40) * .55); lay(one * rgb('#b39272'), S(-300, 200, past) * S(FIRS - 60, FIRS - 200, z) * .7)
    lay(mix(one * rgb('#46562a'), rgb('#585a34'), S(.0, .35, c + .4 * b)), S(20200, 20600, m) * S(150, 50, r) * .85)      # (by the road the firs begin at one place, whatever the height says)
    # the desert floor as one sees it from Windy Point: pale dry rivers, dark thickets along them, the last streets of Tucson
    low = S(1020, 930, h) * S(120, 260, r); rv = np.abs(noise(x + .5 * y, y - .3 * x, 1500, 91) * .7 + noise(x, y, 620, 92) * .3); lay(one * rgb('#74784a'), low * S(.09, .040, rv) * (.35 + .5 * S(-.2, .2, c))); lay(one * rgb('#d9c8a8'), low * S(.024, .010, rv) * S(.16, .06, sl)); lay(mix(mix(one * rgb('#b29878'), rgb('#98866a'), S(-.2, .25, b)), rgb('#6f7850'), S(.02, .30, noise(x, y, 27, 97) + .8 * a + .25 * c) * .62), low * S(.02, .06, rv) * .95); lay(one * rgb('#6a7349'), low * S(.08, .28, b + .6 * c) * .6)
    town = S(-4100, -4500, y) * S(-300, -900, x) * low; gx_, gy_ = np.abs((x + 60) % 400 - 200), np.abs((y + 40) % 400 - 200); lay(one * rgb('#8d8880'), town * (S(188, 194, np.maximum(gx_, gy_))) * .9); lay(one * rgb('#c9b49a'), town * S(.05, .2, c) * .6); lay(one * rgb('#6d7a48'), town * S(.02, .14, noise(x, y, 33, 95)) * .5)
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=74, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX)


def cover(F):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, past = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'past')); n1, n2 = fbm(x, y, 60, 71), fbm(x, y, 240, 72); z = h + 45 * n2 + 20 * n1; out = np.full(h.shape, SCRUB)
    out = np.where(n1 + .5 * n2 > .30, GRASS, out); oak = (z > OAK) & (z <= GOLD); out = np.where(oak, np.where(n1 + .7 * n2 > -.05, BROAD, GRASS), out); gold = (z > GOLD) & (z <= PINE); out = np.where(gold, np.where(n1 + .6 * n2 > .10, MIXED, np.where(n1 > -.12, SCRUB, GRASS)), out)
    out = np.where((z > PINE) & (z <= FIRS), np.where(n1 + .5 * n2 > -.22, FIR, GRASS), out); out = np.where(z > FIRS, np.where(n1 + .4 * n2 > -.34, FIR, GRASS), out); out = np.where((sl > .82 + .3 * n1) & (h > 980), ROCK, out); out = np.where((sl > .72) & (sl <= .95) & gold & (n1 > .12), SCREE, out)
    for a, b, L_, R_, op in OPEN: reach = np.where(side < 0, L_, R_) * (1 + .5 * n2); on = (m > a) & (m < b) & (r < reach) & (sl < .9); t = np.quantile(n1, op); out = np.where(on, np.where((n1 > t) & (r > 15), out, GRASS), out)
    out = np.where((past > -5) & (r < 520), GRASS, out); out = np.where(land.lake_at(x, y, r, m, side), 11, out); out = np.where((r < 26) & np.isin(out, (ROCK, SCREE)), GRASS, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/lemmon/surface.py', 'provenance': {'tool': 'tools/lemmon/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'beyond': ROCK, 'h': {}}, 'buildings': [[*W.at(7400, 330), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 7400, 330]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/lemmon/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F); paint(F)
