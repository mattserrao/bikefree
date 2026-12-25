#!/usr/bin/env python3
"""[hetch hetchy treatment, 24 Dec 2026] What grows where, painted by the land itself: bare slabs where it is steep or the noise says so, trees in the hollows and on the benches between, each chapter of the lap with a share of its own. No map data goes in: the route had none.
  python3 tools/hetchhetchy/cover.py      (after ground.py) → routes/scenes/hetchhetchy-places.bin.gz"""
import gzip, json, os, struct, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hetchhetchy import way as W, falls as FL
from hetchhetchy.ground import GRID, raster, noise, S
OUT = os.path.join(W.ROOT, 'routes/scenes/hetchhetchy-places.bin.gz'); OAK, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE, WATER = 1, 2, 3, 4, 6, 7, 8, 11
# from, to, how much of the bench is wood (0–1), how much bare slab, what the wood is
CHAPTERS = [(0, 2600, .46, .44, MIXED), (2600, 3950, .22, .42, OAK), (3950, 6100, .34, .40, MIXED), (6100, 9600, .50, .06, MIXED), (9600, 13550, .80, .10, FIR), (13550, 17250, .56, .12, FIR), (17250, 23500, .98, .05, FIR), (23500, 28970, .42, .44, MIXED)]

if __name__ == '__main__':
    G = Grid(GRID); Z, la, lo = raster(G); C = 20; mlat, mlon = 110540., 111320 * np.cos(np.radians(W.LA0)); n, w, s, e = la[0], lo[0], la[-1], lo[-1]; ny, nx = int((n - s) * mlat / C), int((e - w) * mlon / C); J, I = np.mgrid[0:ny, 0:nx]; LA, LO = n - (J + .5) * C / mlat, w + (I + .5) * C / mlon
    h = ndimage.map_coordinates(ndimage.gaussian_filter(Z, 1.), [(n - LA) / (la[0] - la[1]), (LO - w) / (lo[1] - lo[0])], order=1, mode='nearest'); gy, gx = np.gradient(h, C); sl = np.hypot(gx, gy); hollow = np.clip((ndimage.uniform_filter(h, 9) - h) / 9, -1, 1); shade = np.clip(gy / .5, -1, 1)
    r, m, side, _ = (np.asarray(q).reshape(LA.shape) for q in W.near(LA, LO)); X, Y = W.xy(LA, LO); rnd = np.random.default_rng(3); g = lambda k: (lambda q: q / q.std())(ndimage.gaussian_filter(rnd.normal(size=h.shape), k)); a, b = .5 + .28 * g(2.2) + .16 * g(6), .5 + .30 * g(3.0) + .12 * g(1.2)
    wood, bare, kind = np.full(h.shape, .62), np.full(h.shape, .28), np.full(h.shape, FIR)
    for i, (m0, m1, w0, b0, k0) in enumerate(CHAPTERS): on = (m + 160 * noise(X, Y, 170, i) >= m0) & (m + 160 * noise(X, Y, 170, i) < m1) & (r < 900) | (m >= m0) & (m < m1) & (r < 60); wood[on], bare[on], kind[on] = w0, b0, k0
    out = np.where(b < bare + .25 * S(.25, .6, sl), ROCK, GRASS); out = np.where((out == GRASS) & (a > .72), SCRUB, out); out = np.where((a + .22 * hollow + .10 * shade > 1.02 - wood) & (sl < .85), kind, out); out = np.where((a + .15 * hollow > 1.30 - wood) & (sl < 1.1), kind, out)
    out = np.where(sl > .95, ROCK, out); out = np.where((sl > .72) & (b > .35), ROCK, out); out = np.where((h > 1900) & (a < .75), ROCK, out)
    out = np.where(h < 1153.4, WATER, out)
    out = np.where((side > 0) & (m > 26200) & (m < 27600) & (h < 1172) & (out != WATER), ROCK, out)      # (under Kolana Rock the granite goes into the water: no green shelf)
    for f in FL.ALL: s_, u_ = FL.frame(f)[0](X, Y); L = np.array(f['line'], float); out = np.where((s_ > L[0, 0] - 20) & (s_ < L[-1, 0] + 10) & (np.abs(u_) < np.interp(s_, L[:, 0], L[:, 3]) + 6) & (out != WATER), ROCK, out)      # (nothing grows in the falls)
    out = np.where(((side > 0) & (m > 24000) & (r < 130) | ((m < 430) & (r < 150))) & np.isin(out, (OAK, FIR, MIXED)), GRASS, out)      # (the falls stand over the water ahead: nothing before them)
    H = {'format': 'bikefree-places-1', 'attribution': 'Land cover painted from the shape of the land', 'provenance': {'tool': 'tools/hetchhetchy/cover.py', 'sources': ['routes/scenes/hetchhetchy-terrain.grid.bin.gz'], 'edits': []}, 'kinds': ['house', 'farm', 'barn', 'shed', 'church', 'chapel', 'apartments', 'hotel', 'commercial', 'public', 'garage', 'industrial', 'chalet', 'ruin'], 'roofs': ['gabled', 'hipped', 'flat', 'pyramidal', 'skillion'],
         'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'], 'landcover': {'north': n, 'south': n - ny * C / mlat, 'west': w, 'east': w + nx * C / mlon, 'cellM': C, 'nx': nx, 'ny': ny, 'mlat': mlat, 'mlon': float(mlon)}, 'buildings': [], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    from far_cover import write; write(OUT, b'BFTG', H, out.astype(np.uint8).tobytes(), 'tools/hetchhetchy/cover.py'); near = r < 400; print(nx, ny, os.path.getsize(OUT) // 1024, 'KB', {k: round(float((out[near] == v).mean()), 2) for k, v in dict(oak=1, fir=2, mixed=3, grass=4, scrub=6, rock=7, water=11).items()})
