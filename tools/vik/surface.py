#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/vik-places.bin.gz: hay and pasture under the cliffs, heath, sand, ice). paint: the colours of black sand, river gravel, grit, moss and ice, laid over the ground (textures/land/vik.webp, js/world/toolbox/materials/land-paint.js);
over the pass there is no paint: it looks as it always did.      python3 tools/vik/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from vik import land, plan
from vik.land import S, noise
from vik.squeeze import ll, KX, KY, ROOT
GRID = os.path.join(ROOT, 'routes/scenes/vik-terrain.grid.bin.gz'); PLACES = os.path.join(ROOT, 'routes/scenes/vik-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/vik.webp')
X0, X1, Y0, Y1 = -15400., 2000., -2400., 11200.; CELL = 10.
GRASS, HEATH, ROCK, SCREE, ICE, WATER, PASTURE = 4, 6, 7, 8, 9, 11, 13
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2      # (about −.6 to .6)
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); H = (G := Grid(GRID)).H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), CELL); R = land.road_line(); r, m, side, _ = R.near(x, y); cr, _, cs, _ = land.coast_line().near(x, y); riv = np.full(h.shape, -1e4)
    for n, q in land.rivers(R).items(): d, _, _, V = land.Line(q).near(x, y); riv = np.maximum(riv, V[..., 2] - d)
    return dict(x=x, y=y, h=h, sl=np.hypot(gx, gy), r=r, m=m, side=side, sea=cr * cs, ice=np.max([land.ice(n, x, y)[1] for n in plan.TONGUES], 0), riv=riv)


def paint(F):
    x, y, h, sl, r, m, side, sea, ice, riv = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea', 'ice', 'riv')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 48, 63); km = m / 1000; low = S(170, 90, h) * S(.42, .26, sl); pa, pb = plan.parts()
    blk = mix(one * rgb('#1d1e20'), rgb('#302f31'), S(-.05, .3, c + .5 * b)); C = mix(blk, rgb('#45423e'), S(.02, .30, a) * .6)
    # how bare the plain is, by the ride's metres: green under the cliffs, black between the glacier and Pétursey
    bare = np.interp(km, [0, 3.4, 4.0, 4.4, 4.9, 6.5, 6.9, 7.3, 9.4, 10.0, 12.4, 13.0], [-.9, -.8, -.25, .30, .80, .80, .15, -.6, -.7, -.42, -.42, -.9]); bare = bare + S(500, 1300, r) * .5 * (side > 0) * S(13, 12, km); A = S(-.07, .13, bare + a * .8 + b * .5) * low
    # moss glows on the old sand
    moss = S(4.6, 5.0, km) * S(7.2, 6.6, km) * S(110, 260, np.hypot(m - 6260, r * side - 33)) * S(.04, .20, b + .5 * c) * low; C = mix(C, mix(one * rgb('#6f7a2c'), rgb('#4e5a26'), S(-.1, .2, c)), moss * .85)
    # grit before the ice; river beds: dark silt and grey stones; the beach
    grit = S(-260, -120, ice) * S(6, -2, ice); C = mix(C, mix(one * rgb('#4a4540'), rgb('#353230'), S(-.1, .25, b)), grit * .9); A = np.maximum(A, grit * S(-.42, -.05, b + a * .5))
    bed = S(-22, 6, riv + 22 * c); C = mix(C, mix(one * rgb('#57544f'), rgb('#77736c'), S(-.1, .2, c + b * .4)), bed); A = np.maximum(A, bed)
    m0, m1 = plan.BEHIND; wet = S(m0 - 30, m0 + 14, m) * S(m1 + 30, m1 - 14, m) * S(34, 16, r + 9 * c); C = mix(C, mix(one * rgb('#22221f'), rgb('#34332e'), S(-.1, .25, c)), wet); A = np.maximum(A, wet)
    town = m > pb; sand = S(np.where(town, -150, -190), np.where(town, -96, -80), sea + np.where(town, 24, 70) * a); sand = np.where((x > -3500) & (x < -600), 0, sand); C = mix(C, blk, sand); A = np.maximum(A, sand * S(400, 200, h))
    ice_ = S(-10, 14, ice); C = mix(C, mix(one * rgb('#dfe7ec'), rgb('#a9bfcb'), S(-.2, .3, b)), ice_); A = np.maximum(A, ice_)
    # the cliffs: black rock with moss as green as it gets on every ledge
    cliff = S(.55, .95, sl + .2 * b) * (x < -6400) * S(-5, -40, ice); C = mix(C, mix(one * rgb('#2c2c27'), rgb('#4b4a40'), S(-.1, .2, b)), cliff); A = np.maximum(A, cliff * (.55 + .4 * S(-.1, .2, a)))
    cape = (np.hypot(x + 5270, y - 2800) < 620) & (h > 2); C = np.where(cape[..., None], mix(mix(one * rgb('#2e2d2b'), rgb('#4a4740'), S(-.1, .2, c)), rgb('#55692c'), S(.7, .35, sl)), C); A = np.where(cape, .9, A)
    # Vík: mown grass between the houses, gravel lanes, the green hill of the church
    vill = S(-420, -300, x) * S(1330, 1220, x) * S(20, 70, y) * S(620, 540, y) * S(-120, -170, sea) * (m > pb - 60); vill = np.maximum(vill, S(150, 120, np.hypot(x - plan.CHURCH[0], y - plan.CHURCH[1]))); C = mix(C, mix(one * rgb('#4c6a26'), rgb('#6a7f34'), S(-.15, .25, b + .5 * c)), vill); A = np.maximum(A, vill * .92)
    from vik.places import LANES
    for (ax, ay), (bx, by) in LANES: t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); on = S(12, 5, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))) * S(7, 12, r); C = mix(C, rgb('#837d72'), on); A = np.maximum(A, on)
    # the pass keeps its own look
    A = A * (1 - S(pa - 300, pa + 60, m) * S(pb + 60, pb - 200, m) * S(-3900, -3500, x) * (sea < -20) * (1 - vill))
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=80, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX); return A


def cover(F, A):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, sea, ice, riv = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'sea', 'ice', 'riv')); A = k(A); n1, n2 = fbm(x, y, 70, 71), fbm(x, y, 240, 72); km = m / 1000; out = np.full(h.shape, HEATH); pa, pb = plan.parts()
    green = (((km < 4.1) | ((km > 7.2) & (km < 9.6)) | ((km > 9.6) & (km < 13.2) & (side < 0))) & (r < 900) | (m > pb - 200)) & (sl < .3); out = np.where(green, np.where(n2 > .06, PASTURE, GRASS), out); out = np.where((m > pa) & (m < pb) & (r < 60), GRASS, out)
    out = np.where((sl > .8) | (h > 520), ROCK, out); out = np.where((A > .72) & (h < 220), SCREE, out); out = np.where(ice > -4, ICE, out); out = np.where(sea > 0, WATER, out)
    ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c); from vik import way as W
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/vik/surface.py', 'provenance': {'tool': 'tools/vik/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*W.at(7900, -260), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 7900, 260]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/vik/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F, paint(F))
