#!/usr/bin/env python3
"""The skerries painted from above (scene landPaint; second round, 28 Dec 2026): bare grey gneiss with pale and rosy bands along its grain, orange lichen near the sea, wind-burnt turf and heather only in the hollows between.
    python3 tools/atlantic/paint.py      → textures/land/atlantic.webp and paint.json (its box); after coast.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from atlantic import edge
from atlantic.rock_kit import Land, W, ROOT, noise, ST, mix, rgb
STEP, BOX = 6., (-8300., 8700., -4400., 4300.); GREY, PALE, ROSE, HEATH, DRY, LICHEN = map(rgb, ('#898983', '#aaa79b', '#998a7f', '#75604f', '#948a50', '#a5854a'))


def main():
    x0, x1, z0, z1 = BOX; X, Z = np.meshgrid(np.arange(x0, x1, STEP), np.arange(z0, z1, STEP)); s = X.shape; L = Land(); H = L.at(X, Z); r, m, sd, e = (q.reshape(s) for q in W.near(X, Z)); a, b = X * .74 - Z * .67, X * .67 + Z * .74      # (a: along the grain, south-west to north-east)
    n1, n2, n3 = noise(a, b * 2.6, 62, 1), noise(a, b * 2.2, 19, 2), noise(a, b, 9, 3); rock = ST(-.30, .06, n1 * .6 + n2 * .7 + .3 * n3 + .5 * ST(12, 26, r) - .10); C = mix(mix(GREY[None, None].repeat(s[0], 0).repeat(s[1], 1), PALE, np.clip(.4 + n2 + .5 * n3, 0, 1)), ROSE, ST(.1, .5, noise(a, b * 5, 40, 4)) * .6); C = mix(C, LICHEN, ST(3.4, 2.4, H) * ST(0, .4, n3) * .5)
    turf = mix(np.broadcast_to(DRY, C.shape), HEATH, ST(0, .35, noise(X, Z, 24, 6))); k = np.maximum(rock * .92, (1 - rock) * .55); C = mix(turf, C, rock); land = 1 - ST(16840, 17000, m)
    E, f = edge.shore(W); d, i = f(X, Z); d, c = d.reshape(s), E['cliff'][i].reshape(s); bare = ST(-.25, .25, n1 * .5 + n2 * .75 + .35 * n3 + .75 * ST(34, 6, d) + 1.0 * ST(12, 3, d) + .9 * ST(1, 5, H - e) - .42) * (sd < 0) * (d > 0) * ST(.3, .7, c)      # (heads and rims: rock through the turf)
    bare = np.maximum(bare, ST(.12, .42, n1 * .5 + n2 * .75 + .3 * n3) * ST(11200, 12600, m) * ST(16400, 15800, m) * .9); k = k * (1 - land) + bare * .92 * land * ST(9, 16, r); dune = (sd > 0) * ST(1450, 1540, m) * ST(2230, 2140, m) * ST(6, 10, r) * .9; C = mix(C, turf, ST(0, .3, dune)); k = np.maximum(k, dune) * ST(330, 240, r) * ST(.2, .9, H); k *= np.minimum(np.minimum(ST(x0 + 8, x0 + 60, X), ST(x1 - 8, x1 - 60, X)), np.minimum(ST(z0 + 8, z0 + 60, Z), ST(z1 - 8, z1 - 60, Z)))
    M = np.zeros((s[0] * 2, s[1], 3), np.uint8); M[:s[0]] = np.clip(C, 0, 255); M[s[0]:, :, 0] = 255 * np.clip(k, 0, 1); p = os.path.join(ROOT, 'textures/land/atlantic.webp'); Image.fromarray(M).save(p, quality=55, method=6); (n_, w), (s_, e_) = W.ll(x0 - STEP / 2, z0 - STEP / 2), W.ll(x0 + STEP * (s[1] - .5), z0 + STEP * (s[0] - .5)); json.dump([n_, s_, w, e_], open(os.path.join(ROOT, 'tools/atlantic/paint.json'), 'w')); print('picture', M.shape, os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__': main()
