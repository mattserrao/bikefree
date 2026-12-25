#!/usr/bin/env python3
"""The bare ground of Hell's Gate, painted from above (js/world/toolbox/materials/land-paint.js): the steam field of the Buffalo Circuit in red, ochre, sulphur and white, red earth and scree before the cliffs, animals' trodden places round
the water. No grass grows on paint.   Run after ground.py and the scene:   python3 tools/hellsgate/paint.py      → textures/land/hellsgate.webp"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from hellsgate import plan, way
from hellsgate.ground import S
OUT = os.path.join(way.ROOT, 'textures/land/hellsgate.webp'); BOX = [-0.8515, -0.9045, 36.3165, 36.3835]; W, H = 1008, 800      # (north, south, west, east; 7.4 m a pixel)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(x, y, L, seed):
    r = np.random.default_rng(seed).random((64, 64)); u, v = x / L + 100.3, y / L + 100.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); q = lambda m, n: r[m % 64, n % 64]
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b


def main():
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); r, m, side, _ = way.near(x, z); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; fbm = lambda s, k: noise(x, z, s, k) * .5 + noise(x + s, z, s * .41, k + 50) * .3 + noise(x, z + s, s * .17, k + 90) * .2
    C = np.ones((H, W, 3)) * rgb('#8a4a30'); C = mix(C, rgb('#a5673f'), S(.42, .66, fbm(150, 1))); C = mix(C, rgb('#6f3b2a'), S(.52, .70, fbm(90, 2)) * .8); A = np.zeros((H, W))
    # the steam field: its edge torn, thick round every vent
    G = json.load(open(os.path.join(way.ROOT, 'routes/scenes/hellsgate.json')))['groundSteam']; hot = np.zeros((H, W)); field = S(11560, 11900, m) * S(13980, 13700, m) * S(150, 60, r + 90 * (fbm(120, 3) - .5)) * S(.30, .48, fbm(75, 4) + .10); A = np.maximum(A, field)
    C = mix(C, rgb('#c4823a'), field * S(.42, .56, fbm(60, 5))); C = mix(C, rgb('#dcb878'), field * S(.47, .60, fbm(44, 6)) * .95); C = mix(C, rgb('#a83e22'), field * S(.52, .66, fbm(70, 15)) * .9)
    for v in G['vents'] + G['bursts']: X, Z = way.plan(v['atM'], v['lat'] * (-1 if v['side'] == 'left' else 1)); q = np.hypot(x - X, z - Z) * (1 + .7 * (fbm(26, 7) - .5)); w = 1 + (v['lat'] > 90) * .9 + ('fromM' in v) * 1.2; hot = np.maximum(hot, S(15 * w, 5 * w, q)); A = np.maximum(A, S(34 * w, 17 * w, q)); C = mix(C, rgb('#c08a48'), S(26 * w, 12 * w, q) * .9); C = mix(C, rgb('#dcc68e'), S(15 * w, 7 * w, q)); C = mix(C, rgb('#ece4d0'), S(8 * w, 3 * w, q))
    # red earth before the cliffs and on them
    for _, line in plan.walls():
        P = np.array(line); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, d[-1], 4.); q, i = cKDTree(np.c_[np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])]).query(np.c_[x.ravel(), z.ravel()]); q, h = q.reshape(x.shape), np.interp(u, d, P[:, 2])[i].reshape(x.shape); A = np.maximum(A, S(24, 9, q * (1 + .8 * (fbm(38, 8) - .5))) * S(4, 14, h))
    for t in (plan.FISCHER, plan.CENTRAL, *[{'m': m_, 'right': r_, 'wide': w_} for m_, r_, _h, w_, _d in plan.KOPJES]): X, Z = way.plan(t['m'], t['right']); A = np.maximum(A, S(t['wide'] * 1.25, t['wide'] * .7, np.hypot(x - X, z - Z) * (1 + .5 * (fbm(30, 9) - .5))))
    # trodden round the mud and the water, and bare red patches that break the grass here and there
    for a, l, R in ((10175, -25, 19), (19060, 20, 34), (14338, -11, 17), (2445, 24, 13), (11280, 17, 14), (15240, 24, 14), (17760, 20, 15), (9180, 16, 13), (4140, 17, 14), (16420, -22, 14), (20620, 18, 14), (21930, 22, 13)): X, Z = way.plan(a, l); q = np.hypot(x - X, z - Z) * (1 + .6 * (fbm(24, 10) - .5)); A = np.maximum(A, S(R, R * .6, q) * .95); C = mix(C, rgb('#7a5038'), S(R * 1.2, R * .5, q))
    A = np.maximum(A, S(.655, .72, fbm(170, 11)) * S(420, 60, r) * .9)
    C = mix(C, rgb('#a56a48'), S(15, 7, r) * .8)      # (beside the road it takes the road's own dust: no dark ragged rim)
    A = A * S(6., 12., r)      # (the verge keeps its own ground: paint right against the gravel lay there like scales)
    P = np.zeros((H * 2, W, 3), np.uint8); P[:H] = np.clip(gaussian_filter(C, (.5, .5, 0)), 0, 255); P[H:, :, 0] = np.clip(A, 0, 1) * 255; Image.fromarray(P).save(OUT, quality=86, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
