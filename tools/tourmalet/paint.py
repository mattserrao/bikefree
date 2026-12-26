#!/usr/bin/env python3
"""The bare valley above Super-Barèges, painted from above: grey fans of scree that run out from the foot of every crag, rusty heath and dark bilberry on the shoulders, pale straw where the sheep lie. Two pictures in one file (js/world/toolbox/materials/land-paint.js): the colour; how much of it (red).
Run after ground.py:   python3 tools/tourmalet/paint.py      → textures/land/tourmalet.webp"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tourmalet import plan, way
from stelvio.ortler import noise
OUT = os.path.join(way.ROOT, 'textures/land/tourmalet.webp'); BOX = [42.9400, 42.8850, .0880, .1720]; W, H = 1100, 980      # (north, south, west, east)
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def main():
    from scipy.spatial import cKDTree
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); G = way.land(); q = G.H; c = G.coarse; x, y = (lo - way.LO0) * way.KX, (la - way.LA0) * way.K
    h = ndimage.map_coordinates(c, [(q['north'] - la) / (q['north'] - q['south']) * (c.shape[0] - 1), (lo - q['west']) / (q['east'] - q['west']) * (c.shape[1] - 1)], order=1); cx, cy = (BOX[3] - BOX[2]) * way.KX / W, (BOX[0] - BOX[1]) * way.K / H; g = ndimage.gaussian_filter(h, 2); gy, gx = np.gradient(g); gx, gy = gx / cx, gy / cy; slope = np.hypot(gx, gy)
    s = h.shape; n = lambda k, seed: noise(s, k, seed); d, i = cKDTree(way.XY).query(np.c_[x.ravel(), y.ravel()], workers=-1); r = d.reshape(s); m = (i * way.STEP).reshape(s)
    # stones roll from the crags down the fall line and come to rest where it eases
    J, I = np.mgrid[0:H, 0:W].astype(float); wide = ndimage.gaussian_filter(h, 5); uy, ux = np.gradient(wide); t = np.hypot(ux, uy) + 1e-6; uy, ux = uy / t + .35 * n(16, 51), ux / t + .35 * n(16, 52); crag = S(.70, .92, slope + .06 * n(4, 53)) * S(1600, 1720, h); F = crag * (.75 + .5 * S(-.6, 1.2, n(6, 54)))
    for _ in range(46): F = np.maximum(F, ndimage.map_coordinates(F, [J + 1.3 * uy, I + 1.3 * ux], order=1, mode='nearest') * (1 - .045 - .16 * S(.42, .22, slope)))
    fan = S(.34, .66, F + .10 * n(3, 55) + .08 * n(9, 56)) * (1 - .55 * S(.95, 1.2, slope))
    one = np.ones(s + (3,)); mix = lambda A, B, k: A + (np.asarray(B) - A) * np.clip(k, 0, 1)[..., None]
    C = mix(one * rgb('#6f7437'), rgb('#8a7f42'), S(-.5, .8, n(26, 11))); K = .34 * S(1540, 1700, h) * np.ones(s); heath = S(.35, .95, n(17, 12) + .3 * n(5, 13)) * S(1580, 1700, h) * S(.12, .28, slope); C = mix(C, rgb('#6d4f38'), heath * .75); K = np.maximum(K, heath * .7); dark = S(.5, 1.1, n(13, 21) + .3 * n(4, 22)) * S(1560, 1680, h); C = mix(C, rgb('#465327'), dark * .8); K = np.maximum(K, dark * .6)
    stone = mix(mix(one * rgb('#8d877b'), rgb('#a8a294'), S(-.6, .8, n(3, 31))), rgb('#6f6a60'), S(.5, 1.2, n(9, 32)) * .6); C = mix(C, stone, fan); K = np.maximum(K, fan * .96)
    edge = S(0, 26, np.minimum(np.minimum(np.mgrid[0:H, 0:W][0], H - 1 - np.mgrid[0:H, 0:W][0]), np.minimum(np.mgrid[0:H, 0:W][1], W - 1 - np.mgrid[0:H, 0:W][1]))); K = K * edge * S(6, 24, r + 5 * n(4, 41)) * np.where(m < 11300, S(300, 700, r), 1)
    out = np.zeros((2 * H, W, 3)); out[:H] = C; out[H:, :, 0] = K * 255; Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8)).save(OUT, quality=78, method=6); Image.fromarray(np.clip(C * K[..., None] + 40 * (1 - K[..., None]), 0, 255).astype(np.uint8)).resize((W // 2, H // 2)).save(os.path.expanduser('~/work/tourmalet/paint.jpg')) if os.path.isdir(os.path.expanduser('~/work/tourmalet')) else None; print(os.path.getsize(OUT) // 1024, 'KB; scree on', round(float((fan > .5).mean()) * 100, 1), '% of the box')


if __name__ == '__main__': main()
