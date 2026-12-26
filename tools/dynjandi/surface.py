#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/dynjandi-places.bin.gz: birch by the Penna, heath, stone, scree, meadow at the shores). paint: the colours of gravel, frost-broken stone, moss, dark wet rock and what is left of the winter, laid over the ground
(textures/land/dynjandi.webp, js/world/toolbox/materials/land-paint.js).      python3 tools/dynjandi/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from dynjandi import land, plan, way as W
from dynjandi.land import S, noise
from dynjandi.squeeze import ll, KX, KY, ROOT
from jokulsarlon.surface import fbm, rgb
GRID = os.path.join(ROOT, 'routes/scenes/dynjandi-terrain.grid.bin.gz'); PLACES = os.path.join(ROOT, 'routes/scenes/dynjandi-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/dynjandi.webp')
LON_X, LAT_Y = -23.20820 * W.KX, 65.73699 * W.R; X0, X1, Y0, Y1 = -4400., 4000., -15000., 3600.; CELL = 10.
BIRCH, GRASS, HEATH, ROCK, SCREE, WATER, PASTURE = 1, 4, 6, 7, 8, 11, 13
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); G = Grid(GRID); H = G.H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), CELL); R = land.road_line(); r, m, side, _ = R.near(x, y); L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); wet = ndimage.map_coordinates((ids > 0).astype(float), [(H['north'] - la) / (H['north'] - H['south']) * (L['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (L['nx'] - 1)], order=0) > 0
    u, v = land.fall_uv(x, y); return dict(x=x, y=y, h=h, sl=np.hypot(gx, gy), gx=gx, gy=gy, r=r, m=m, side=side, wet=wet, u=u, v=v)


def paint(F):
    x, y, h, sl, r, m, u, v = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'u', 'v')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 48, 63); km = m / 1000
    # stone broken by the frost: warm grey, pale and dark by turns
    C = mix(mix(one * rgb('#716b60'), rgb('#989080'), S(-.10, .26, b)), rgb('#524d46'), S(.03, .30, a + .3 * c))
    # how bare it is, by the ride's metres and by height: birch and heath below, stone above
    bare = np.interp(km, [0, 1, 3.6, 4.6, 5.6, 6.8, 9, 14.8, 17, 18.6, 19.4, 20.4, 22.5], [-.8, -.75, -.55, -.28, .20, .52, .80, .80, .48, .14, -.18, -.42, -.48]) + .25 * S(330, 480, h) * S(500, 1200, r); A = S(-.10, .13, bare + a * .75 + b * .55)
    # moss: cushions that glow on the stone, thickest in the hollows
    hollow = ndimage.gaussian_filter(h, 7) - h; moss = S(.02, .20, b * .8 + c * .5 - .06 + .05 * np.clip(hollow, -2, 3)) * S(.55, .35, sl); C = mix(C, mix(one * rgb('#6d7034'), rgb('#8a8640'), S(-.1, .25, c)), moss * .50)
    # a rusty bloom of heath where the stone begins and where it ends
    red = (S(4.4, 5.2, km) * S(7.6, 6.6, km) + S(16.8, 17.6, km) * S(20.0, 19.2, km)) * S(.05, .28, fbm(x, y, 260, 64) + .3 * b); C = mix(C, rgb('#6b5140'), red * .42); A = np.maximum(A, red * .4)
    # scree and dark beds of basalt on the steep sides
    steep = S(.40, .75, sl + .15 * b); band = S(-.2, .5, np.sin(h / 7.5 + 1.6 * b) + .5 * c); C = mix(C, mix(one * rgb('#5a534c'), rgb('#3f3a36'), band), steep); A = np.maximum(A, steep * (.35 + .55 * band))
    wall = S(330, 240, np.abs(v)) * S(-60, -10, u) * S(170, 120, u) * S(.35, .6, sl); C = mix(C, mix(one * rgb('#2b2928'), rgb('#443d38'), S(-.2, .3, b)), wall); A = np.maximum(A, wall * .9)
    # shores of the tarns: dark wet stones
    dw = ndimage.distance_transform_edt(~F['wet']) * CELL; sh = S(34, 10, dw + 22 * c); C = mix(C, rgb('#3a3937'), sh * .75); A = np.maximum(A, sh * .85)
    # the river's gravel below the waterfall
    Q = np.array(plan.RIVER, float); d = land.Line(Q).near(x, y)[0]; bed = S(46, 18, d + 24 * c) * (u > 80); C = mix(C, mix(one * rgb('#57534e'), rgb('#76716a'), S(-.1, .2, c)), bed); A = np.maximum(A, bed * .85)
    # what is left of the winter: old snow in the hollows, on the sides away from the sun, more the higher
    shade = (-F['gy'] * .3 + F['gx'] * .2) * 0 + np.clip(F['gy'] * -1, -.4, .4); snow = S(.45, 1.35, np.clip(hollow, 0, 6) * .55 + 1.1 * shade + .9 * a + .6 * b + .55 * S(400, 520, h) - .35) * S(385, 440, h) * S(26, 60, r) * S(8.4, 9.2, km + 9 * S(1500, 3000, r)) ; snow = S(.35, .6, snow + .25 * c); C = mix(C, mix(one * rgb('#e8edf0'), rgb('#cfd6da'), S(-.1, .3, c)), snow); A = np.maximum(A, snow)
    A = A * (1 - S(20.6, 20.9, km) * S(60, 25, r))      # (along the last meadows the turf goes up to the asphalt)
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=82, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX, 'snow', round(float(snow.mean()), 3)); return A


def cover(F, A):
    q = 2; k = lambda q_: q_[::q, ::q]; x, y, h, sl, r, m, side, wet = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'wet')); A = k(A); n1, n2 = fbm(x, y, 70, 71), fbm(x, y, 240, 72); km = m / 1000; out = np.full(h.shape, HEATH)
    out = np.where(((km < 1.3) | (km > 20.2)) & (sl < .25) & ((n2 > -.12) | (r < 60)) & (r < 500), PASTURE, out); out = np.where((km > .7) & (km < 4.9) & (h < 330) & (n2 + .7 * n1 > -.10 + .25 * S(3.2, 4.9, km)) & (sl < .62) & (r > 10), BIRCH, out); out = np.where((km > 19.5) & (km < 21.4) & (n2 + .6 * n1 > .14) & (sl < .6) & (side > 0), BIRCH, out)
    for t in plan.CASCADES: i = np.array(W.xy(*W.at(t[0], t[1] * 30))); o = np.array(W.xy(*W.at(t[0], 0))); s = (x - (i[0] + o[0]) / 2 + LON_X) ** 2 + (y - (i[1] + o[1]) / 2 + LAT_Y) ** 2; out = np.where((s < 95 ** 2) & (out == BIRCH), HEATH, out)      # (the brooks stay in sight)
    out = np.where(A > .55, SCREE, out); out = np.where((sl > .72) | (h > 560), ROCK, out); out = np.where(wet | (h < .3), WATER, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/dynjandi/surface.py', 'provenance': {'tool': 'tools/dynjandi/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*W.at(420, 230), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 420, 230]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/dynjandi/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F, paint(F))
