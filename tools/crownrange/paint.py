#!/usr/bin/env python3
"""The Arrow's bed painted from above (js/world/toolbox/materials/land-paint.js): grey schist shingle in bars, darker and damp along the water, dry grass creeping in at its edges.      python3 tools/crownrange/paint.py      → textures/land/crownrange.webp"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter
from dades.rock_kit import noise
from hardknott.ground import S
from crownrange import plan as P, way as W
OUT = os.path.join(W.ROOT, 'textures/land/crownrange.webp'); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def main():
    n, s, w, e = P.RIVER_BOX; HT, WD = round((n - s) * W.K / 2), round((e - w) * W.KX / 2); lo, la = np.meshgrid(w + (np.arange(WD) + .5) / WD * (e - w), n - (np.arange(HT) + .5) / HT * (n - s)); x, z = W.xz(la, lo)
    q = np.array([W.plan(m, v) for m, v in P.ARROW]); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.arange(0, d_[-1], 3.); X, Z = np.interp(t, d_, q[:, 0]), np.interp(t, d_, q[:, 1]); dd = np.hypot(x[..., None] - X, z[..., None] - Z); d = dd.min(-1); u = t[dd.argmin(-1)]
    f = noise(x, z, 17, 3) * .6 + noise(x, z, 6, 4) * .4; C = rgb('#a8a49a') + (rgb('#857f76') - rgb('#a8a49a')) * S(-.3, .5, f)[..., None]; C = C + (rgb('#5f5b55') - C) * (S(12, 6, d) * .8)[..., None]; A = S(P.SHINGLE + 8, P.SHINGLE - 1, d + 6 * f) * S(0, 30, u) * S(t[-1], t[-1] - 30, u)
    Q = np.zeros((HT * 2, WD, 3), np.uint8); Q[:HT] = np.clip(C, 0, 255); Q[HT:, :, 0] = np.clip(A, 0, 1) * 255; Image.fromarray(Q).save(OUT, quality=62, method=6); print(os.path.relpath(OUT, W.ROOT), Q.shape, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
