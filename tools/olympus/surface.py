#!/usr/bin/env python3
"""What grows on the shaped land (routes/scenes/olympus-places.bin.gz: woods, thorn, rock, scree, the sea; no houses) and what colour it is (textures/land/olympus.webp: vineyard earth, burnt ground round the forge, bare grey under the storm, pale meadow and marble grit at the top).      python3 tools/olympus/surface.py      (after land.py)"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from olympus import land, plan, way
from olympus.plan import ll, xy, S, KX, KY, ROOT
from far_cover import write
from jokulsarlon.land import noise
PLACES = os.path.join(ROOT, 'routes/scenes/olympus-places.bin.gz'); PICTURE = os.path.join(ROOT, 'textures/land/olympus.webp'); BOX = os.path.join(ROOT, 'tools/olympus/box.json')
X0, X1, Y0, Y1 = -12400., 5200., -7400., 5200.; CELL = 10.; BROAD, FIR, MIXED, GRASS, SCRUB, ROCK, SCREE, WATER = 1, 2, 3, 4, 6, 7, 8, 11
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2


def fields():
    nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL); x, y = np.meshgrid(X0 + (np.arange(nx) + .5) * CELL, Y1 - (np.arange(ny) + .5) * CELL); h = land.height(x, y); gy, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), CELL); R = land.road_line(); r, m, side, P = R.near(x, y); return dict(x=x, y=y, h=h, sl=np.hypot(gx, gy), r=r, m=m * way.END / R.d[-1], side=side, wet=h < -.5)


def paint(F):
    x, y, h, sl, r, m, side, wet = (F[k] for k in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'wet')); one = np.ones(h.shape + (3,)); mix = lambda A, B, k: A + (np.asarray(B) - A) * np.clip(k, 0, 1)[..., None]; b, c = fbm(x, y, 130, 62), fbm(x, y, 46, 63); a = fbm(x, y, 420, 61); C = mix(one * rgb('#8f8b6a'), rgb('#a39c74'), S(-.15, .25, b)); A = np.zeros(h.shape)
    def lay(col, k): nonlocal C, A; k = np.clip(k, 0, 1); C = mix(C, col, k); A = np.maximum(A, k)
    span = lambda p, q, e=120: S(p - e, p + e, m) * S(q + e, q - e, m)
    lay(mix(one * rgb('#b09a62'), rgb('#8d8a4c'), S(-.15, .2, b)), S(-.05, .22, a) * span(700, 7800, 300) * S(9, 16, r) * .55)      # (dry summer slopes in drifts)
    lay(mix(one * rgb('#9a6a44'), rgb('#b48658'), S(-.12, .2, c)), span(*plan.VINES, 40) * S(80, 52, r) * S(7, 10, r) * S(.6, .35, sl) * .85)      # the vineyard's red earth
    lay(mix(one * rgb('#3e3632'), rgb('#5a4a40'), S(-.12, .2, c)), S(240, 90, r + 60 * b) * span(8120, 9000, 90) * S(6.5, 11, r) * .9)      # burnt ground round the forge
    lay(mix(one * rgb('#66614f'), rgb('#4c4b41'), S(-.12, .2, b + .5 * c)), span(8300, 13650, 200) * (.45 + .55 * S(-.2, .10, a + .6 * b)) * S(5.5, 11, r) * .92)      # nothing much grows under the storm
    lay(mix(one * rgb('#a3a368'), rgb('#c2b880'), S(-.1, .2, b)), span(13760, 17800, 60) * S(-.15, .1, b) * S(.9, .5, sl) * S(7, 13, r) * .6)
    lay(mix(one * rgb('#b9b496'), rgb('#dcd4bd'), S(-.12, .16, c)), S(17750, 18300, m) * S(1500, 500, r) * S(6, 9, r) * (.35 + .6 * S(-.2, .12, b)))
    hh, ww = h.shape; P = np.zeros((hh * 2, ww, 3), np.uint8); P[:hh] = np.clip(C, 0, 255); P[hh:, :, 0] = np.clip(A * ~wet, 0, 1) * 255; os.makedirs(os.path.dirname(PICTURE), exist_ok=True); Image.fromarray(P).save(PICTURE, quality=66, method=6); print((ww, hh * 2), os.path.getsize(PICTURE) // 1024, 'KB')
    json.dump([round(float(v), 6) for v in (ll(0, Y1)[0], ll(0, Y0)[0], ll(X0, 0)[1], ll(X1, 0)[1])], open(BOX, 'w'))


def cover(F):
    q = 2; k = lambda v: v[::q, ::q]; x, y, h, sl, r, m, side, wet = (k(F[n]) for n in ('x', 'y', 'h', 'sl', 'r', 'm', 'side', 'wet')); n1, n2 = fbm(x, y, 60, 71), fbm(x, y, 240, 72); near = r < 900; out = np.where(h < 700, np.where(n2 > -.05, BROAD, SCRUB), np.where(n2 > -.05, FIR, MIXED)); out = np.where((n1 + .5 * n2 > .16), GRASS, out)
    out = np.where(near & (m < 3300) & (n2 < .12), SCRUB, out); out = np.where(near & (m > plan.VINES[0] - 60) & (m < plan.VINES[1] + 60) & (r < 95), GRASS, out); out = np.where((m > 8050) & (m < 13650) & (r < 420), np.where(n1 > .12, SCRUB, np.where((n2 > .15) & (r > 40), FIR, np.where((n1 < -.17) & (r > 26), SCREE, SCRUB))), out); out = np.where((m > 15480) & (m < 16250) & (r < 170), GRASS, out); out = np.where((m > 17900) & (r < 700), np.where((n1 > .10) & (r > np.where(m > 19700, 210, 46)), FIR, GRASS), out)
    for m0 in (1000, 1560, 2110, 9560, 9900, 10200, 11020, 11300, 12650, 13800, 14600, 17000):      # (no wood in the lines from the road to the palace)
        la, lo = way.at(m0); ex, ey = xy(la, lo); dx, dy = x - ex, y - ey; w = np.degrees(np.arctan2(dx, dy)) - np.degrees(np.arctan2(plan.PEAK[0] - ex, plan.PEAK[1] - ey)); w = np.abs((w + 180) % 360 - 180); out = np.where((w < 11) & (np.hypot(dx, dy) < 1500) & (np.hypot(dx, dy) > 12), np.where(n1 > .05, SCRUB, GRASS), out)
    for m0, rt, rad in ((plan.TITAN - 90, 25, 130), (plan.TITAN, 30, 140), (plan.CLEFT - 70, 0, 95), (plan.CLEFT, 0, 60), (plan.ATLAS - 70, 0, 80), (plan.GORGO - 90, 12, 110), (plan.GORGO + 10, 30, 60), (plan.FORGE - 60, 10, 90), (plan.GATE - 90, 0, 80), (plan.GATE, 0, 60), (plan.TEMPLE - 30, -40, 95), (2330, 30, 60)):      # (and none before the great sights)
        la, lo = way.at(m0, rt); ex, ey = xy(la, lo); out = np.where(np.hypot(x - ex, y - ey) < rad, np.where(n1 > .12, SCRUB, GRASS), out)
    out = np.where((h > 1500) | (sl > .95 + .3 * n1), ROCK, out); out = np.where((h > 1150) & (sl > .5) & (sl <= .95) & (n1 > .05), SCREE, out); out = np.where((r < 30) & (out == ROCK), GRASS, out); out = np.where(wet, WATER, out); ny, nx = out.shape; c = CELL * q; la0, lo0 = ll(X0, Y1); la1, lo1 = ll(X0 + nx * c, Y1 - ny * c)
    P = {'format': 'bikefree-places-1', 'attribution': 'Painted by tools/olympus/surface.py', 'provenance': {'tool': 'tools/olympus/surface.py'}, 'kinds': ['house'], 'roofs': ['gabled'], 'landcoverClasses': ['unknown', 'broadleaf', 'conifer', 'mixed', 'meadow', 'farmland', 'scrub', 'rock', 'scree', 'glacier', 'built', 'water', 'orchard', 'pasture'],
         'landcover': {'north': float(la0), 'south': float(la1), 'west': float(lo0), 'east': float(lo1), 'cellM': 20, 'nx': nx, 'ny': ny, 'mlat': KY, 'mlon': KX, 'h': {}}, 'buildings': [], 'lifts': [], 'power': [], 'dams': [], 'streets': []}
    blob = out.astype(np.uint8).tobytes(); blob += b'\0' * (-len(blob) % 4); write(PLACES, b'BFTG', P, blob, 'tools/olympus/surface.py'); K = P['landcoverClasses']; print(os.path.getsize(PLACES) // 1024, 'KB', {K[i]: round(float((out == i).mean()), 3) for i in np.unique(out)})


if __name__ == '__main__': F = fields(); cover(F); paint(F)
