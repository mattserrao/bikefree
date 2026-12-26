#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/icefields-places.bin.gz: spruce to the tree line, larches along it, gravel, meadows, the burn). paint: colours laid over the ground by hand (textures/land/icefields.webp): the river's shingle, the glaciers' grit and scree,
ash under the burned trees, gold and red low scrub on the high meadows, pale silt round the lakes.      python3 tools/icefields/surface.py      (after land.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from far_cover import write
from icefields import land, plan, way as W
from icefields.squeeze import ll, KX, KY, ROOT
from jokulsarlon.land import S
from paine.ground import noise
GRID = os.path.join(ROOT, 'routes/scenes/icefields-terrain.grid.bin.gz'); PLACES = os.path.join(ROOT, 'routes/scenes/icefields-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/icefields.webp')
X0, X1, Y0, Y1 = -5600., 12000., -14800., 6800.; CELL = 10.
BROAD, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE, ICE, WATER, PASTURE = 1, 2, 3, 4, 6, 7, 8, 9, 11, 13
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2
BOX = [round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])]
# open ground beside the road: from, to, how far out on the left, on the right, how open 0-1
OPEN = [(0, 420, 40, 40, .8), (1380, 2440, 330, 34, .93), (2880, 5230, 260, 260, .975), (6300, 7560, 700, 40, .97), (7700, 10420, 330, 46, .95), (10960, 11300, 60, 70, .97), (11780, 13900, 560, 80, .97), (13900, 15000, 700, 60, .93), (15000, 18720, 400, 60, .95), (18200, 19300, 190, 70, .985), (19300, 20250, 150, 150, .84), (20250, 20860, 330, 90, .95), (20860, 22100, 230, 210, .93), (22100, 23200, 90, 90, .80), (23200, 23700, 60, 60, .7), (23700, 24400, 260, 200, .9995)]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); la, lo = ll(x, y); G = Grid(GRID); H = G.H; c = G.coarse; h = ndimage.map_coordinates(c, [(H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)], order=1)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.5), CELL); sl = np.hypot(gx, gy); R = land.road_line(); r, m, side, _ = R.near(x, y); own = {n: land.ice(n, x, y)[1] for n in plan.TONGUES}
    L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); wet = ndimage.map_coordinates((ids > 0).astype(float), [(H['north'] - la) / (H['north'] - H['south']) * (L['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (L['nx'] - 1)], order=0) > 0
    riv = np.full(h.shape, -1e4)
    for q in (land.river(R), land.creek(R)): d, _, _, V = land.Line(q).near(x, y); riv = np.maximum(riv, V[..., 2] - d)
    return dict(x=x, y=y, h=h, sl=sl, r=r, m=m, side=side, own=own, wet=wet, riv=riv)


def paint(F):
    x, y, h, sl, r, m, side, riv, wet = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'riv', 'wet')); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 48, 63); km = m / 1000
    C = mix(one * rgb('#8f8b82'), rgb('#a5a197'), S(-.15, .25, b)); A = np.zeros(h.shape)
    def lay(col, k): nonlocal C, A; k = np.clip(k, 0, 1); C = mix(C, col, k); A = np.maximum(A, k)
    # the high meadows: heath gone red and gold, in drifts between the straw
    near = .22 + .78 * S(16, 75, r + 20 * c); heath = S(1990, 2030, h) * S(2330, 2230, h) * S(.62, .4, sl) * (~wet); lay(mix(one * rgb('#8a4a2a'), rgb('#a8772f'), S(-.1, .2, c + b)), heath * S(.02, .22, b + .5 * c) * .8 * near)
    low = S(19.2, 19.6, km) * S(240, 120, r) + S(11.7, 12.0, km) * S(14.2, 13.7, km) * S(560, 300, r); lay(mix(one * rgb('#93502b'), rgb('#b58a3a'), S(-.12, .18, c)), low * S(.0, .2, b + .4 * c) * .7 * near)
    # the burn: ash and black litter
    burn = S(2.75, 3.1, km) * S(5.35, 5.0, km) * S(420, 260, r); lay(mix(one * rgb('#4b4640'), rgb('#6a6052'), S(-.1, .25, c + .5 * b)), burn * (.35 + .5 * S(-.2, .15, b)))
    # grit before the glaciers, scree under the hanging one, streaked downhill
    for n, w in (('Crowfoot', 640), ('Crowfoot toe', 420), ('Bow Glacier', 360)): i = F['own'][n]; T = plan.TONGUES[n][-1]; dn = S(-w, -w * .45, i) * S(6, -6, i) * (y > T[1] - 300 if n[0] == 'C' else x > T[0] - 420) * ~wet; lay(mix(one * rgb('#8c8981'), rgb('#6f6d68'), S(-.05, .3, noise(x, y * .16, 34, 77) * .5 + b)), dn * .95)
    # the river's shingle, pale silt on the shores of the lakes
    lay(mix(one * rgb('#9c988d'), rgb('#b3aea2'), S(-.1, .2, c + b * .4)), S(-16, 6, riv + 16 * c)); dw = ndimage.distance_transform_edt(~wet) * CELL; lay(mix(one * rgb('#a8a596'), rgb('#c2beae'), S(-.1, .2, c)), S(15, 4, dw + 10 * c) * ~wet * .85 * S(1.2, .6, sl))
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=74, method=6); print(PICTURE.split('/')[-1], (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB', BOX)


def cover(F):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, riv, wet = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'riv', 'wet')); n1, n2, n3 = fbm(x, y, 60, 71), fbm(x, y, 240, 72), fbm(x, y, 900, 73); out = np.full(h.shape, FIR); out = np.where(n1 + .6 * n2 > .38, GRASS, out)
    line = 2165 + 120 * n2 + 60 * n1; out = np.where(h > line, np.where(n1 > .22, SCRUB, GRASS), out); out = np.where((h > line - 110) & (h <= line) & (n1 > .0), GRASS, out); out = np.where((sl > .95 + .3 * n1) | ((h > 2290) & (sl > .5)) | (h > 2420), ROCK, out); out = np.where((h > 2200) & (sl > .36) & (sl <= .7) & (n1 > .05), SCREE, out)
    for a, b, L_, R_, op in OPEN: reach = np.where(side < 0, L_, R_) * (1 + .5 * n2); on = (m > a) & (m < b) & (r < reach) & (sl < .9); t = np.quantile(n1, op); out = np.where(on, np.where((n1 > t) & (r > 15), FIR, GRASS), out)
    # avalanche tracks: light stripes down the dark woods
    chute = np.abs(noise(x + .4 * y, y * .12, 210, 74)) < .10; out = np.where(chute & (sl > .42) & (sl < .95) & (h > 1900) & (out == FIR) & (r > 200), GRASS, out)
    out = np.where((riv > -22 + 14 * n1) & (r > 8), SCREE, out)
    for n in plan.TONGUES: i = k(F['own'][n]); out = np.where(i > -6, ICE, out); T = plan.TONGUES[n][-1]; out = np.where((i <= -6) & (i > (-640 if n[0] == 'C' else -330) * (1 + .4 * n2)) & ((y > T[1] - 260) if n[0] == 'C' else (x > T[0] - 380)) & (r > 60), SCREE, out)
    out = np.where((r < 30) & np.isin(out, (ROCK,)), GRASS, out); out = np.where(wet, WATER, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/icefields/surface.py', 'provenance': {'tool': 'tools/icefields/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [[*W.at(5700, 330), [-20, -20, 20, -20, 20, 20, -20, 20], 1, 0, 0, 3, 5700, 330]], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/icefields/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F); paint(F)
