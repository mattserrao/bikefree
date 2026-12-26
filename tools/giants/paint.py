#!/usr/bin/env python3
"""The floor of each chapter, painted from above (js/world/toolbox/materials/land-paint.js): red-brown needles under the old trees with carpets of sorrel left green between them, pale gravel on the river's bars, ash and charcoal in the burned grove with new green coming through, trodden earth in the town and round the great tree.
Where the paint lies thick no grass grows.   Run after ground.py:   python3 tools/giants/paint.py      → textures/land/giants.webp and the box to put in places.py"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from giants import plan, way
from giants.ground import S, WIDE
from hellsgate.paint import noise, rgb
OUT = os.path.join(way.ROOT, 'textures/land/giants.webp'); BOX = [40.3960, 40.2620, -123.9440, -123.8480]; W, H = 1360, 2480      # (north, south, west, east; 6 m a pixel)
# from, to, how much of the floor is needles, how far from the road
NEEDLES = [(-50, 3950, .62, 90), (5900, 7950, .50, 80), (9880, 10900, .66, 90), (11800, 12050, .6, 60), (14000, 15530, .74, 110), (15860, 16900, .45, 70), (16900, 19990, .72, 100)]


def main():
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); r, m, side, _ = way.near(x, z); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; fbm = lambda s, k: noise(x, z, s, k) * .5 + noise(x + s, z, s * .41, k + 50) * .3 + noise(x, z + s, s * .17, k + 90) * .2
    C = np.ones((H, W, 3)) * rgb('#6e4a33'); C = mix(C, rgb('#85583a'), S(.44, .62, fbm(60, 1))); C = mix(C, rgb('#4d3626'), S(.52, .68, fbm(34, 2)) * .8); A = np.zeros((H, W))
    for a, b, k, far in NEEDLES: A = np.maximum(A, S(a - 60, a + 20, m) * S(b + 60, b - 20, m) * S(far * 1.5, far, r) * S(.66 - .42 * k, .78 - .42 * k, fbm(38, 3)) * .82)
    # the burned grove
    b = S(7900, 8020, m) * S(9930, 9800, m) * S(330, 230, r + 60 * (fbm(90, 4) - .5)); c = mix(np.ones((H, W, 3)) * rgb('#3d342d'), rgb('#8b8377'), S(.50, .66, fbm(30, 5))); c = mix(c, rgb('#231e1b'), S(.54, .68, fbm(46, 6))); C = mix(C, c, b); A = np.maximum(A * (1 - b), b * np.maximum(S(.70, .56, fbm(42, 7)) * .95, S(26, 14, r)))
    # trodden ground: the town, the great tree, the tunnel tree, the finish
    for m0, m1, R in ((11410, 11800, 26), (plan.GROVE - 40, plan.GROVE + 60, 17), (plan.TUNNEL - 60, plan.TUNNEL + 50, 13)): t = S(m0 - 30, m0, m) * S(m1 + 30, m1, m) * S(R + 6, R - 5, r + 12 * (fbm(24, 8) - .5)); C = mix(C, rgb('#8a7358'), t * .9); A = np.maximum(A, t * .8)
    k = S(4540, 4600, m) * S(5310, 5250, m) * (side > 0) * S(8, 15, r + 9 * (fbm(26, 12) - .5)) * S(190, 170, r); C = mix(C, mix(np.ones((H, W, 3)) * rgb('#b7ad98'), rgb('#8f887b'), S(.44, .66, fbm(22, 10))), k * 1.4); A = np.maximum(A, k * S(.70, .58, fbm(30, 13)))      # (the wide bar under the far bank)
    # the river's bars
    for n in WIDE:
        P = plan.river(n); X, Z = way.xz(*plan.ll(*P.T)); q, i = cKDTree(np.c_[X, Z]).query(np.c_[x.ravel(), z.ravel()], distance_upper_bound=200); q, i = q.reshape(x.shape), np.where(np.isinf(q), 0, i).reshape(x.shape); half, bar = WIDE[n]; w = 1 + .22 * np.sin(i * .11) + .12 * np.sin(i * .047 + 2); br = bar * np.maximum(.35, w + .5 * np.sin(i * .031 + 1)); k = S(half + br + 9, half + br - 4, q + 14 * (fbm(28, 9) - .5)) * np.maximum((S(22, 38, r) + (S(12, 24, r) - S(22, 38, r)) * S(3900, 4100, m) * S(5500, 5350, m)) * (1 - S(15755, 15770, m) * S(15930, 15900, m) * S(75, 45, r)), 0); c = mix(np.ones((H, W, 3)) * rgb('#b7ad98'), rgb('#8f887b'), S(.44, .66, fbm(22, 10))); c = mix(c, rgb('#cfc6b2'), S(.56, .70, fbm(50, 11))); C = mix(C, c, k * 1.4); A = np.maximum(A, k)
    P = np.zeros((H * 2, W, 3), np.uint8); P[:H] = np.clip(gaussian_filter(C, (.5, .5, 0)), 0, 255); P[H:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(P).save(OUT, quality=80, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
