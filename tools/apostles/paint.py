#!/usr/bin/env python3
"""Sand and bare earth, painted from above (scene landPaint): the dunes' open flanks and the gaps between them, every beach, the worn yellow clay along the cliffs' edge.
    python3 tools/apostles/paint.py      → textures/land/apostles.webp and paint.json (its box); after cliffs.py"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paine.ground import noise
from apostles import coastline
from apostles.cliffs import GAPS, ST, near
from apostles.way import Way
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'textures/land/apostles.webp'); BOXF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paint.json'); STEP = 7.
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); SAND, WARM, CLAY = map(rgb, ('#e9d6ac', '#d8bb84', '#c79f68'))


def main():
    W = Way(); L, f = coastline.shore(W); x0, x1, z0, z1 = W.x.min() - 420, W.x.max() + 60, W.z.min() - 60, W.z.max() + 420; X, Z = np.meshgrid(np.arange(x0, x1, STEP), np.arange(z0, z1, STEP)); s = X.shape; x, z = X.ravel(), Z.ravel(); d, i = f(x, z); r, m, side, _ = near(W, x, z)
    n = noise(x, z, 46, 3) * .6 + noise(x, z, 17, 4) * .4; foot, c = L['foot'][i], L['cliff'][i]; gap = np.max([np.exp(-((m - g) / 60) ** 2) for g in GAPS], 0); beach = ST(foot + 16, foot + 2, d + 6 * n) * ((c < .5) | (d < 0)); flank = L['dune'][i] * (r < 200) * (side < 0) * np.clip(ST(30, 46, r + 14 * n) * .85 + ST(.45, .8, gap) * ST(9, 20, r) + ST(.30, .6, n) * ST(16, 26, r), 0, 1)
    edge = ST(.4, .7, c) * ST(17, 7, d + 7 * n) * (d > -40) * .72; k = np.clip(np.maximum(np.maximum(beach, flank), edge), 0, 1) * (d < 260); C = SAND + (WARM - SAND) * np.clip(.5 + n, 0, 1)[:, None]; C = np.where((edge > np.maximum(beach, flank))[:, None], CLAY + (WARM - CLAY) * np.clip(.4 + n, 0, 1)[:, None], C)
    M = np.zeros((s[0] * 2, s[1], 3), np.uint8); M[:s[0]] = np.clip(C, 0, 255).reshape(*s, 3); M[s[0]:, :, 0] = (255 * k).reshape(s); Image.fromarray(M).save(OUT, quality=55, method=6); (n_, w), (s_, e) = W.ll(x0 - STEP / 2, z0 - STEP / 2), W.ll(x0 + STEP * (s[1] - .5), z0 + STEP * (s[0] - .5)); json.dump([n_, s_, w, e], open(BOXF, 'w')); print('picture', M.shape, os.path.getsize(OUT) // 1024, 'KB', [n_, s_, w, e])


if __name__ == '__main__': main()
