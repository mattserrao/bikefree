#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/jokulsarlon-places.bin.gz: hay and pasture at Hof, heath, gravel, birches at Kvísker, ice). paint: the colours of black sand, river gravel, moraine, moss and ice, laid over the ground
(textures/land/jokulsarlon.webp, js/world/toolbox/materials/land-paint.js).      python3 tools/jokulsarlon/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from jokulsarlon import land, plan, way as W
from jokulsarlon.land import S, noise
from jokulsarlon.squeeze import ll, LAT0, LON0, KX, KY, ROOT
GRID = os.path.join(ROOT, 'routes/scenes/jokulsarlon-terrain.grid.bin.gz'); PLACES = os.path.join(ROOT, 'routes/scenes/jokulsarlon-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/jokulsarlon.webp')
X0, X1, Y0, Y1 = -14600., 2200., -12200., 5400.; CELL = 10.
BIRCH, GRASS, HEATH, ROCK, SCREE, ICE, WATER, PASTURE = 1, 4, 6, 7, 8, 9, 11, 13
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2      # (about −.6 to .6)
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); G = Grid(GRID); H = G.H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.5), CELL); sl = np.hypot(gx, gy); R = land.road_line(); r, m, side, _ = R.near(x, y); cr, _, cs, _ = land.coast_line().near(x, y); sea = cr * cs; ice = np.full(h.shape, -1e4); own = {}
    for n in plan.TONGUES: own[n] = land.ice(n, x, y); ice = np.maximum(ice, own[n][1])
    L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); wet = ndimage.map_coordinates((ids > 0).astype(float), [(H['north'] - la) / (H['north'] - H['south']) * (L['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (L['nx'] - 1)], order=0) > 0
    riv = np.full(h.shape, -1e4)
    for n, q in land.rivers(R).items(): d, _, _, V = land.Line(q).near(x, y); riv = np.maximum(riv, V[..., 2] - d)
    return dict(x=x, y=y, h=h, sl=sl, r=r, m=m, side=side, sea=sea, ice=ice, own=own, wet=wet, riv=riv, ids=ids, H=H)


def paint(F):
    x, y, h, sl, r, m, side, sea, ice, riv = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea', 'ice', 'riv')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 48, 63); wide = fbm(x, y, 1100, 64)
    gravel = mix(mix(one * rgb('#4a4745'), rgb('#6a6661'), S(-.12, .28, b)), rgb('#37343a'), S(.02, .30, a)); C = gravel.copy()
    # how bare the plain is, by the ride's metres: green at Hof, stony by the ice, moss on the plain, black at the lagoon
    km = m / 1000; bare = np.interp(km, [0, 1.7, 2.2, 3.1, 4.3, 5.0, 5.7, 6.9, 7.6, 8.3, 9.6, 10.4, 11.0, 12.4, 13.0, 13.8, 15.3, 16.0, 16.8, 21], [-.75, -.7, -.05, .0, -.32, -.05, .45, .40, .05, .40, .42, .22, -.22, -.18, .06, .02, .06, .30, .62, .72]) + np.where(side > 0, .05, 0); low = S(170, 90, h) * S(.42, .26, sl)
    A = S(-.07, .13, bare + a * .9 + b * .55) * low
    # moss glows on old gravel (km 12.6–16), rust-red heath in drifts (km 2.6–5, 13–15.5)
    old = S(12.5, 13.2, km) * S(16.3, 15.7, km); A = A * (1 - .75 * old * S(-.06, .12, b + .35 * c))      # (its own lava and moss show through there)
    red = (S(2.5, 3.0, km) * S(5.2, 4.7, km) + S(12.8, 13.4, km) * S(15.8, 15.2, km)) * S(.12, .32, wide + .4 * a) * low; C = mix(C, rgb('#584037'), red * .8); A = np.maximum(A, red * .55)
    # lupins: a blue haze over the old gravel, thinner towards the hills
    lup = S(13.15, 13.4, km) * S(14.75, 14.5, km) * S(330, 120, r) * S(-.16, .06, b + .4 * a); C = mix(C, mix(one * rgb('#5b5277'), rgb('#6d6a58'), S(-.05, .22, c)), lup * .85); A = np.maximum(A, lup * .78)
    # gold sedge by the still lagoon
    gold = S(10.75, 11.1, km) * S(12.9, 12.5, km) * S(420, 200, r) * low; C = mix(C, rgb('#8d7a3c'), gold * S(-.12, .14, b) * .9); A = np.maximum(A, gold * S(-.2, .05, b) * .6)
    # moraine: brown grit, darker on its steep faces
    mor = np.zeros(h.shape)
    for n, w in (('Kvíárjökull', 190), ('Fjallsjökull', 230), ('Breiðamerkurjökull', 330)): i = F['own'][n][1]; mor = np.maximum(mor, S(-w, -w * .5, i) * S(4, -2, i))
    mor = np.maximum(mor * S(400, 260, h), S(5.35, 5.7, km) * S(6.9, 6.55, km) * S(560, 330, r) * .9); C = mix(C, mix(one * rgb('#57504a'), rgb('#3d3936'), S(-.1, .25, b)), mor * .9); A = np.maximum(A, mor * S(-.42, -.05, b + a * .5))
    # river beds: pale silt, and grey stones along it
    bed = S(-26, 6, riv + 26 * c); C = mix(C, mix(one * rgb('#6f6c69'), rgb('#8b8781'), S(-.1, .2, c + b * .4)), bed); A = np.maximum(A, bed)
    # black sand: the beach everywhere, and all the land about the lagoon's mouth
    sand = np.maximum(S(-210, -90, sea + 120 * a), S(16.0, 16.5, km) * S(900, 500, r) * (.75 + .5 * S(-.25, .1, b + a)) * (side > 0)); sand = np.maximum(sand, S(17.0, 17.8, km) * S(500, 300, r)); blk = mix(one * rgb('#1a1b1e'), rgb('#2a2a2e'), S(-.05, .3, c + .5 * b)); C = mix(C, blk, sand); A = np.maximum(A, S(.05, .5, sand) * low)
    # shores of the lagoons: dark, wet stones
    dw = ndimage.distance_transform_edt(~F['wet']) * CELL; sh = S(46, 14, dw + 26 * c); C = mix(C, rgb('#33343a'), sh * .8); A = np.maximum(A, sh * .92)
    # the ice above the part that has a skin of its own, and under it: white with grey bands along the flow
    for n in plan.TONGUES:
        T = land.Line(land.soft(plan.TONGUES[n], 30)); d, al, sd, P = T.near(x, y); v = d * sd / P[..., 2]; i = F['own'][n][1]; on = S(-12, 14, i); st = noise(al / 9, v * 520, 40, 81); W_ = mix(one * rgb('#dfe7ec'), rgb('#a9bfcb'), S(.1, .7, noise(al + 60 * v * v, v * 60, 26, 82))); W_ = mix(W_, rgb('#7f878c'), S(.25, .75, st) * .5)
        for at, w, k in ([-.9, .13, .8], [.9, .12, .8], *([[-.18, .035, .9], [.36, .05, .9]] if n[0] == 'B' else [[.26, .045, .7]])): W_ = mix(W_, rgb('#4a4b4d'), k * np.exp(-((v - at - .04 * noise(al, 0 * al, 260, 15)) / w) ** 2))
        C = mix(C, W_, on); A = np.maximum(A, on)
    # mountains: the lower slopes keep their moss, streaked with scree; black rock shows through
    steep = S(.34, .62, sl + .12 * b) * S(40, 120, h) * S(-5, -40, ice); C = mix(C, mix(one * rgb('#3b3837'), rgb('#57514c'), S(-.1, .2, b)), steep); A = np.maximum(A, steep * (.45 + .4 * S(-.1, .2, a)))
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=80, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX); return A


def cover(F, A):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, sea, ice, riv, wet = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea', 'ice', 'riv', 'wet')); A = k(A); n1, n2 = fbm(x, y, 70, 71), fbm(x, y, 240, 72); km = m / 1000; out = np.full(h.shape, HEATH)
    farm = S(2.0, 1.6, km) * S(700, 420, r); out = np.where((farm > .5) & (sl < .2), np.where(n2 > .08, PASTURE, GRASS), out); out = np.where((km > 10.8) & (km < 12.9) & (r < 330) & (n1 > -.05), GRASS, out); out = np.where((km > 3.4) & (km < 4.9) & (n2 > .02) & (sl < .25), GRASS, out)
    out = np.where((sl > .72) | (h > 520), ROCK, out); out = np.where((sl > .5) & (n1 > .1), SCREE, out); out = np.where((A > .72) & (h < 220), SCREE, out)
    kx, ky = [np.interp(8250, land.road_line().d, land.road_line().P[:, i]) for i in (0, 1)]; grove = np.hypot(x - kx + 150, y - ky - 120); out = np.where((grove < 130 + 60 * n1) & (r > 24), BIRCH, out)      # (Kvísker's birches)
    out = np.where(ice > -4, ICE, out); out = np.where(wet, WATER, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/jokulsarlon/surface.py', 'provenance': {'tool': 'tools/jokulsarlon/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*W.at(8330, -210), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 8330, 210]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/jokulsarlon/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F, paint(F))
