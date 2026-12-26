#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where (routes/scenes/timanfaya-places.bin.gz). paint: black ash, frozen lava, red and orange cinder, El Golfo's rust and black sand, laid over the ground (textures/land/timanfaya.webp, js/world/toolbox/materials/land-paint.js).
      python3 tools/timanfaya/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from jokulsarlon.land import Line, S
from timanfaya import land, plan
from timanfaya.land import fbm, noise
from timanfaya.plan import KX, KY, ROOT, ll
GRID, PLACES, PICTURE = (os.path.join(ROOT, p) for p in ('routes/scenes/timanfaya-terrain.grid.bin.gz', 'routes/scenes/timanfaya-places.bin.gz', 'textures/land/timanfaya.webp'))
X0, X1, Y0, Y1 = -6400., 4200., -2000., 8300.; CELL = 8.
HEATH, ROCK, SCREE, WATER, PASTURE, SCRUB = 6, 7, 8, 11, 13, 6
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); G = Grid(GRID); H = G.H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.5), CELL); R = land.road_line(); r, m, side, _ = R.near(x, y); cr, _, cs, _ = land.coast_line().near(x, y); return dict(x=x, y=y, h=h, sl=np.hypot(gx, gy), r=r, m=m, side=side, sea=-cr * cs, R=R)


def paint(F):
    x, y, h, sl, r, m, side, sea, R = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea', 'R')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c, wide = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 46, 63), fbm(x, y, 1100, 64); km = m / 1000
    # the island: brown and violet ash, drifted by the trade wind out of the north-east
    u, v = x * .64 + y * .77, -x * .77 + y * .64; drift = fbm(u / 3.4, v, 150, 65); C = mix(one * rgb('#4c3830'), rgb('#6b4a3a'), S(-.10, .28, a)); C = mix(C, rgb('#2f2726'), S(.02, .30, wide + .4 * b)); C = mix(C, rgb('#80563f'), S(.12, .34, drift) * .7); L = np.zeros(h.shape)
    # Yaiza's pale earth
    k = S(2100, 1500, m) * S(900, 380, r + 120 * b); C = mix(C, mix(one * rgb('#8a7355'), rgb('#6d5a48'), S(-.1, .25, b)), k)
    # La Geria: fine black ash, a little warmer up the hills
    k = S(1640, 1900, m) * S(5150, 4900, m) * S(760, 460, r + 90 * b); C = mix(C, mix(one * rgb('#211d1d'), rgb('#312a28'), S(-.05, .3, b + .4 * c)), k)
    # the frozen sea: black, with grey lichen on the oldest crust
    k = S(4880, 5060, m) * S(7420, 7240, m) * S(1150, 700, r + 160 * a); C = mix(C, mix(mix(one * rgb('#1c191a'), rgb('#2a2526'), S(-.1, .3, c)), rgb('#5a584c'), S(.10, .34, b + .4 * c) * .62), k); L = np.maximum(L, k * S(5, 14, r))
    # tongues of old lava between the craters and down to the sea
    f = np.abs(noise(x + .3 * y, y, 640, 37)); t = S(.10, .03, f) * S(.30, .16, sl) * S(7200, 7700, m) * S(16, 60, r); C = mix(C, rgb('#221e1f'), t); L = np.maximum(L, t * .9)
    k = S(11000, 11300, m) * S(12950, 12700, m); C = mix(C, mix(one * rgb('#5d3b2e'), rgb('#33292a'), S(-.08, .16, b)), k * .8); L = np.maximum(L, k * S(.02, .18, b) * S(9, 30, r))
    k = S(plan.TUNNEL[0] - 20, plan.TUNNEL[0] + 5, m) * S(plan.TUNNEL[1] + 20, plan.TUNNEL[1] - 5, m) * S(70, 60, r); C = mix(C, rgb('#1b1817'), k); L = L * (1 - k); inside = k
    # the craters: each its own colour, washed down its apron and off with the wind
    for n, q in enumerate(plan.cones()):
        _, cx, cy, H, foot, rc, *_x, body, lip = q; dx, dy = x - cx, y - cy; d = np.hypot(dx, dy) / foot; al = -(dx * .64 + dy * .77); j = 1 + .30 * noise(x, y, 90, 50 + n) + .2 * noise(x, y, 30, 70 + n); an = np.arctan2(dx, dy); st = noise(an * 160, d * 55, 34, 90 + n); tail = S(3.2, 1.0, np.hypot(np.clip(al, 0, None) * .36, dx * .77 - dy * .64) / foot * j) * (al > 0)
        k = np.clip(S(1.22, .86, d * j) + .55 * tail, 0, 1) * S(3, 12, r) * (1 - inside); C = mix(C, mix(one * rgb(body), rgb(body) * .62, S(.05, .45, st)), k); up = S(1.02, rc / foot, d * j) * (.55 + .55 * np.clip(st + .3, 0, 1)); C = mix(C, rgb(lip), up * S(1.1, .9, d) * .95); C = mix(C, rgb(lip) * 1.12, S(.05, .0, np.abs(d - rc / foot)) * .6); C = mix(C, mix(one * rgb(body) * .72, rgb('#2a2021'), S(-.1, .3, b)), S(rc / foot * .8, rc / foot * .3, d))
        if q[0] == 'Caldera del Fuego': C = mix(C, rgb('#171314'), S(.95, .2, d) * .55)
        L = L * (1 - S(1.1, .9, d))
    # El Golfo: rust, ochre and grey tuff in the wall, black sand below, a rim of olive round the green water
    k = S(12700, 12900, m) * S(14950, 14700, m) * S(620, 330, r); wall = S(.30, .7, sl); beds = .5 + .5 * np.sin(h / 2.6 + 2.6 * noise(x, y, 120, 38)); C = mix(C, mix(mix(one * rgb('#a24d2c'), rgb('#c98a4a'), beds * .75), rgb('#6e3a2c'), S(0, .35, b)), k * wall); C = mix(C, mix(one * rgb('#7a4a36'), rgb('#4b3632'), S(-.1, .3, b)), k * (1 - wall) * (side > 0) * .85)
    sand = S(-150, -70, sea + 60 * b) * (sea < 6) + (side < 0) * S(12750, 12950, m) * S(15000, 14800, m) * S(6, 11, r); C = mix(C, mix(one * rgb('#17171a'), rgb('#26262a'), S(-.05, .3, c)), np.clip(sand, 0, 1)); q = plan.LAGOON; d = np.hypot((x - q['c'][0]) / q['half'][0], (y - q['c'][1]) / q['half'][1]); C = mix(C, rgb('#4f5a2c'), S(1.55, 1.12, d) * .75)
    # the ash before the fire: black with ochre and red veils, crusts of sulphur near the vents; new lava along the rivers
    k = S(14900, 15400, m) * S(1500, 900, r) * S(-40, -160, sea); C = mix(C, mix(mix(one * rgb('#221d1c'), rgb('#38292a'), S(-.1, .25, b)), rgb('#6b3524'), S(.10, .34, drift + .3 * c) * .75), k * (1 - np.max([S(1.1, .85, np.hypot(x - q_[1], y - q_[2]) / q_[4]) for q_ in plan.cones()], axis=0)))
    for P, w in ((land.river(R), 1), (land.arm(R), .8)): d, _, _, V = Line(P).near(x, y); t = S(150 * w, 26, d - V[..., 2] + 60 * b + 30 * c) * S(3, 9, r); C = mix(C, rgb('#131112'), t); L = np.maximum(L, t * S(9, 16, r)) * S(V[..., 2] + 2, V[..., 2] + 9, d)
    q = plan.SALT; a_ = np.radians(q['head']); dx, dy = x - q['c'][0], y - q['c'][1]; L = np.where((np.abs(dx * np.sin(a_) + dy * np.cos(a_)) < q['half'][0] + 10) & (np.abs(dx * np.cos(a_) - dy * np.sin(a_)) < q['half'][1] + 10), 0, L)      # (no blocks in the salt)
    # tracks that leave the road: to the farms, the mill, the camels, the round house, the salt
    for m0, sd, far_, tone in ((3765, 1, 78, '#6a5038'), (3746, -1, 92, '#6a5038'), (1684, 1, 60, '#a08860'), (8215, 1, 120, '#7a3a22'), (12330, -1, 64, '#8a6248'), (15700, 1, 40, '#4a3a34'), (14470, 1, 220, '#5a3a30')):
        P = np.array([land.at(R, m0 + 9 * np.sin(l / 38.), sd * l) for l in np.arange(3, far_, 6.)]); d = np.min(np.hypot(x[..., None] - P[:, 0], y[..., None] - P[:, 1]), axis=-1) if len(P) else 1e9; k = S(7.5, 2.5, d); C = mix(C, rgb(tone), k * .85); L = L * (1 - k)
    C *= (1 + .16 * c + .10 * noise(x, y, 19, 66))[..., None]; hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = 255 * S(-4, 4, -np.maximum(np.maximum(X0 + 60 - x, x - X1 + 60), np.maximum(Y0 + 60 - y, y - Y1 + 60))); P[hh:, :, 1] = np.clip(L * S(.55, .35, sl), 0, 1) * 255
    os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=82, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX); return L


def cover(F):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, sea = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea')); b = fbm(x, y, 90, 71); out = np.full(h.shape, SCREE); km = m / 1000
    out = np.where((km < 1.75) & (r < 520) & (b > -.1), HEATH, out); out = np.where((km > 11.3) & (km < 13) & (r < 260) & (b > .12), HEATH, out); out = np.where(sl > .6, ROCK, out); out = np.where(sea > 0, WATER, out); 
    for P_ in (land.river(F['R']), land.arm(F['R'])): d, _, _, V = Line(P_).near(x, y); out = np.where(d < V[..., 2] + 5, WATER, out)      # (nothing stands in the lava)
    p = plan.SALT; a = np.radians(p['head']); dx, dy = x - p['c'][0], y - p['c'][1]; out = np.where((np.abs(dx * np.sin(a) + dy * np.cos(a)) < p['half'][0] + 8) & (np.abs(dx * np.cos(a) - dy * np.sin(a)) < p['half'][1] + 8), WATER, out)      # (nor in the salt)
    ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/timanfaya/surface.py', 'provenance': {'tool': 'tools/timanfaya/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': c, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*(round(float(v), 6) for v in ll(-600, 900)), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 100, 900]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/timanfaya/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); paint(F); cover(F)
