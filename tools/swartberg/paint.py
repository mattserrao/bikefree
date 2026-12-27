#!/usr/bin/env python3
"""The colours of the far land, painted from above (js/world/toolbox/materials/land-paint.js): red broken rock round the gorge, so that the walls belong to their mountain; grey scrub in drifts over the Karoo's pale earth, olive heath in the high valley.
Run after ground.py:   python3 tools/swartberg/paint.py      → textures/land/swartberg.webp"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter
from swartberg import plan as P, way as W
S = W.S; OUT = os.path.join(W.ROOT, 'textures/land/swartberg.webp'); BOX = [-33.2130, -33.3660, 22.0060, 22.0810]; WD, HT = 880, 2140      # (north, south, west, east; 8 m a pixel)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def main():
    from hellsgate.paint import noise
    lo, la = np.meshgrid(BOX[2] + (np.arange(WD) + .5) / WD * (BOX[3] - BOX[2]), BOX[0] - (np.arange(HT) + .5) / HT * (BOX[0] - BOX[1])); x, y = W.xy(la, lo); r, m, sd, _ = W.near(x, y); h = W.ground(x, y); gy, gx = np.gradient(h, 8.); slope = np.hypot(gx, gy); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; fbm = lambda s, k: noise(x, y, s, k) * .5 + noise(x + s, y, s * .41, k + 50) * .3 + noise(x, y + s, s * .17, k + 90) * .2
    up = S(1000, 1330, h); C = np.ones((HT, WD, 3)) * rgb('#a89880'); C = mix(C, rgb('#97805f'), up); A = np.zeros((HT, WD))
    # scrub in drifts: grey on the plain, olive on the heights, thicker in the hollows and on the shaded south sides
    speck = np.random.default_rng(5).random((HT, WD)); drift = S(.40, .66, fbm(210, 1) + .10 * (gy > .1) - .25 * S(.5, 1.1, slope)); veg = drift * (.35 + .65 * (gaussian_filter(speck, .7) > .5)); C = mix(C, mix(np.ones((HT, WD, 3)) * rgb('#7f7c62'), rgb('#6b6a48'), up), veg * .9); C = mix(C, rgb('#b9a88e'), S(.60, .74, fbm(120, 9)) * (1 - up) * .6); A = np.maximum(A, (.30 + .62 * veg) * S(26, 90, r) * S(1.2, .7, slope))
    # red rock and scree about the gorge and under the crags
    o = np.minimum(P.outside(x, y, 0), P.outside(x, y, 1)); g = S(210, 40, o * (1 + .7 * (fbm(90, 3) - .5))) * S(-2, 2, o); g = np.maximum(g, S(.62, .72, fbm(150, 11)) * S(7600, 8200, m) * S(20, 60, r) * .8); red = mix(mix(np.ones((HT, WD, 3)) * rgb('#98604a'), rgb('#b07a5a'), S(.42, .66, fbm(60, 4))), rgb('#7d4a3a'), S(.52, .70, fbm(40, 5)) * .8); C = C + (red - C) * g[..., None]; A = np.maximum(A, g * .95 * S(12, 22, r))
    Q = np.zeros((HT * 2, WD, 3), np.uint8); Q[:HT] = np.clip(gaussian_filter(C, (.5, .5, 0)), 0, 255); Q[HT:, :, 0] = np.clip(A, 0, 1) * 255; Image.fromarray(Q).save(OUT, quality=58, method=6); print(os.path.relpath(OUT, W.ROOT), os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
