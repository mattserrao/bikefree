#!/usr/bin/env python3
"""What lies on the shaped land. cover: what grows where, for the planting (routes/scenes/aoraki-places.bin.gz: tussock, scrub, beech round the village and on Birch Hill, scree, no houses). paint: colours laid over the ground by hand (textures/land/aoraki.webp): the river's shingle, lupins in drifts, green paddocks,
fans of scree under the walls, red tussock on the moraine, pale silt round the lakes.      python3 tools/aoraki/surface.py      (after land.py)"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aoraki import land, plan
from aoraki.plan import ll, xy, S, KX, KY, ROOT
from far_cover import write
from jokulsarlon.land import Line, noise
PLACES = os.path.join(ROOT, 'routes/scenes/aoraki-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/aoraki.webp')
X0, X1, Y0, Y1 = -5200., 4200., -1600., 28400.; CELL = 10.; BROAD, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE, ICE, WATER, PASTURE = 1, 2, 3, 4, 6, 7, 8, 9, 11, 13
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2
# lupins painted: from, to, side (0 both), how far out, how thick
DRIFTS = [(100, 1950, 1, 150, .9), (2250, 3600, 1, 130, .9), (130, 640, -1, 40, .7), (6000, 6450, -1, 60, .5), (12850, 13550, 1, 90, .6), (14650, 15550, -1, 40, .5), (16600, 19420, 0, 330, 1.), (20200, 20950, 1, 120, .6), (22400, 23250, 0, 60, .5), (24200, 24950, 1, 160, .6), (26980, 27640, 0, 170, .9)]


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); h = land.height(x, y); gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), CELL); sl = np.hypot(gx, gy); R = land.road_line(); r, m, side, _ = R.near(x, y); q = land.river(R); d, _, _, V = Line(q).near(x, y)
    H = land.baked().H; L = H['lakes']; ids = np.repeat(L['rle'][0::2], L['rle'][1::2]).reshape(L['ny'], L['nx']); la, lo = ll(x, y); wet = ndimage.map_coordinates((ids > 0).astype(float), [(H['north'] - la) / (H['north'] - H['south']) * (L['ny'] - 1), (lo - H['west']) / (H['east'] - H['west']) * (L['nx'] - 1)], order=0, mode='nearest') > 0; wide = ndimage.gaussian_filter(sl, 9)
    return dict(x=x, y=y, h=h, sl=sl, r=r, m=m, side=side, riv=V[..., 2] - d, wet=wet, wide=wide)


def paint(F):
    x, y, h, sl, r, m, side, riv, wet, wide = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'riv', 'wet', 'wide')); km = m / 1000; one = np.ones(h.shape + (3,)); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; a, b, c = fbm(x, y, 420, 61), fbm(x, y, 130, 62), fbm(x, y, 46, 63); C = mix(one * rgb('#8f8b7a'), rgb('#a39c84'), S(-.15, .25, b)); A = np.zeros(h.shape)
    def lay(col, k): nonlocal C, A; k = np.clip(k, 0, 1); C = mix(C, col, k); A = np.maximum(A, k)
    # tussock: the valley's straw and olive in long drifts, so that no slope is one green
    lay(mix(one * rgb('#a3935a'), rgb('#7f7a48'), S(-.18, .22, b + .5 * c)), S(-.12, .22, a + .4 * b) * S(1.1, .6, sl) * .62)
    # scree: grey fans that open below the gullies of the walls, streaked downhill
    gul = noise(x + .25 * y, y * .30, 150, 74) + .5 * noise(x, y, 60, 75); fan = S(.18, .34, sl) * S(.95, .60, sl) * S(-.02, .30, gul); lay(mix(one * rgb('#8d8b86'), rgb('#a8a59c'), S(-.1, .25, c)), fan * S(60, 140, r) * .9)
    # the moraine: red tussock and bare clay
    mo = S(10.0, 10.8, km) * S(14.0, 13.3, km) * S(900, 500, r); lay(mix(one * rgb('#96683a'), rgb('#b08a4e'), S(-.12, .2, c + .5 * b)), mo * S(-.08, .16, b) * S(7, 14, r) * .8); lay(one * rgb('#a59c8a'), mo * S(.14, .30, c - .3 * b) * S(12, 26, r) * .8)
    # the cutting: raw gravel and clay where the road breaks through the crest
    ct = S(11600, 11700, m) * S(12440, 12300, m); lay(mix(one * rgb('#9a8e78'), rgb('#b5aa94'), S(-.12, .2, c)), ct * S(10, 14, r) * S(40, 24, r + 14 * b) * .9)
    # the airfield: a gravel apron before the hangars, a mown strip with the wind, paths between
    ar = side * r; ap = S(23528, 23544, m) * S(23790, 23770, m) * S(13, 17, ar) * S(66, 58, ar); lay(mix(one * rgb('#a19d92'), rgb('#b3afa3'), S(-.1, .2, c)), ap * .95); sp = S(23360, 23380, m) * S(24230, 24210, m) * S(74, 78, ar) * S(118, 114, ar); lay(mix(one * rgb('#7f8f48'), rgb('#8d9b52'), np.sin(ar / 3.2) * .5 + .5), sp * .95)
    # the turning place past the line
    ex, ey = land.road_line().P[-1][:2]; lay(mix(one * rgb('#a19d92'), rgb('#b3afa3'), S(-.1, .2, c)), S(17, 13, np.hypot(x - ex + 1, y - ey - 9)) * 1.)
    # the station's paddocks: watered green in squares
    u, v = x * .97 + y * .24, -x * .24 + y * .97; pad = (np.floor(u / 170) * 7 + np.floor(v / 260) * 3) % 5; pk = S(6.3, 6.5, km) * S(9.6, 9.4, km) * S(420, 380, r) * S(.18, .10, sl) * (riv < -30) * np.minimum(S(0, 6, (u % 170)), S(0, 6, (v % 260))) * S(9, 14, r); lay(mix(one * rgb('#5f7d34'), rgb('#7f9444'), pad / 4), pk * np.where(pad > 3.5, .25, .85))
    # lupins: violet, blue and rose, thick near the road, thinning out into the tussock
    for p, q, sd, out, k in DRIFTS:
        on = S(p - 60, p + 60, m) * S(q + 60, q - 60, m) * (1 if not sd else side == sd) * S(out, out * .35, r + 50 * b) * S(8.5, 12, r) * S(.62, .40, sl) * (riv < -6) * ~wet; tint = fbm(x, y, 70, 81); col = mix(mix(one * rgb('#7a62b4'), rgb('#b07ab8'), S(-.05, .2, tint)), rgb('#5f62b0'), S(-.05, -.25, tint)); col = mix(col, rgb('#6d7a48'), .30 + .25 * S(-.1, .2, noise(x, y, 26, 82))); lay(col, on * S(-.22, .02, c + .5 * b) * k)
    # the river's shingle, silt round the lakes, grit before the ice
    lay(mix(one * rgb('#a19e95'), rgb('#bbb7ac'), S(-.1, .2, c + b * .4)), S(-14, 6, riv + 16 * c) * (r > 14)); dw = ndimage.distance_transform_edt(~wet) * CELL; lay(mix(one * rgb('#aba898'), rgb('#c6c2b2'), S(-.1, .2, c)), S(26, 8, dw + 14 * c) * ~wet * S(.7, .4, sl) * (r > 13)); lay(mix(one * rgb('#97958d'), rgb('#b0ada4'), S(-.1, .2, c)), S(25480, 25620, y) * S(1500, 900, np.abs(x + 1500)) * S(690 + 34, 690 + 22, h) * ~wet)
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=72, method=6); print(os.path.basename(PICTURE), (ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB')
    json.dump([round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])], open(os.path.join(ROOT, 'tools/aoraki/box.json'), 'w'))


def cover(F):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, riv, wet = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'riv', 'wet')); km = m / 1000; n1, n2 = fbm(x, y, 60, 71), fbm(x, y, 240, 72); out = np.full(h.shape, GRASS); out = np.where((n1 + .5 * n2 > .20) & (r > 26), SCRUB, out)
    wood = ((S(19.3, 19.5, km) * S(20.05, 19.95, km) * S(260, 130, r) + S(21.0, 21.15, km) * S(21.75, 21.6, km) * S(240, 120, r)) * (r > 26) > .3) | ((km > 24.4) & (km < 26.95) & (side < 0) & (r > 95) & (r < 420) & (sl < .8) & (n2 > -.10)) | ((km > 25.4) & (km < 26.95) & (side > 0) & (r > 110) & (r < 330) & (n2 > .0) & (sl < .8)); out = np.where(wood & (n1 > -.16), BROAD, out)
    out = np.where((sl > .95 + .3 * n1) | (h > 1500), ROCK, out); out = np.where((h > 1050) & (sl > .5) & (sl <= .95) & (n1 > .0), SCREE, out); out = np.where((riv > -16 + 12 * n1) & (r > 10), SCREE, out); out = np.where((r < 30) & (out == ROCK), GRASS, out); out = np.where(wet, WATER, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/aoraki/surface.py', 'provenance': {'tool': 'tools/aoraki/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/aoraki/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F); paint(F)
