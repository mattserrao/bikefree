#!/usr/bin/env python3
"""[fuji treatment, 26 Dec 2026] The colours of the bare mountain, painted by hand over the shaped ground: black slag, bands of rust and brown washed straight down the slope, the side craters in red, and the last tongues of snow in the gullies below the white.
Two pictures in one file, one above the other (js/world/toolbox/materials/land-paint.js): the colour; how much of it (red), young lava (green). Run after ground.py:   python3 tools/fuji/paint.py      → textures/land/fuji.webp"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from fuji import way
from fuji.land import CONES, S
from haleakala.land import noise
OUT = os.path.join(way.ROOT, 'textures/land/fuji.webp'); BOX = [35.4090, 35.3400, 138.6860, 138.7710]; W, H = 768, 768      # (north, south, west, east)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2


def main():
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); G = Grid(os.path.join(way.ROOT, 'routes/scenes/fuji-terrain.grid.bin.gz')); q = G.H; c = G.coarse
    h = ndimage.map_coordinates(c, [(q['north'] - la) / (q['north'] - q['south']) * (c.shape[0] - 1), (lo - q['west']) / (q['east'] - q['west']) * (c.shape[1] - 1)], order=1); cell = (BOX[3] - BOX[2]) * way.KX / W
    hollow = ndimage.gaussian_filter(h, 60 / cell) - ndimage.gaussian_filter(h, 14 / cell)      # (above 0: a gully)
    px, pz = way.xz(35.3606, 138.7274); dx, dz = x - px, z - pz; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); u = a * 2600 + 90 * (noise(x, z, 420, 3) - .5)      # (round the mountain, in metres at the road: what is washed down it runs along r)
    st = noise(u, r / 9, 150, 11) * .55 + noise(u, r / 7, 52, 12) * .45; C = np.ones((H, W, 3)) * rgb('#474040'); C = mix(C, rgb('#614941'), S(.48, .66, st)); C = mix(C, rgb('#7c4a39'), S(.60, .76, noise(u, r / 8, 240, 13) * .6 + st * .4) * .9); C = mix(C, rgb('#332d2e'), S(.42, .28, st) * .8); C = mix(C, rgb('#544b46'), S(.62, .8, fbm(x, z, 170, 14)) * .4)
    for i, (m, d, top, rim, body, lip) in enumerate(CONES):
        cx, cz = way.plan(m, d); e = np.hypot(x - cx, z - cz) * (1 + .3 * (noise(x, z, 38, 40 + i) - .5)); C = mix(C, rgb(body), S(rim + 78, rim + 34, e)); C = mix(C, rgb(lip), S(rim + 30, rim + 6, e) * (.55 + .6 * noise(np.arctan2(z - cz, x - cx) * 40, e / 9, 14, 60 + i))); C = mix(C, rgb(body) * .55, S(rim * .7, rim * .25, e))
    A = S(1985, 2105, h + 90 * (fbm(x, z, 200, 15) - .5)); snow = S(2410, 2660, h + 130 * (hollow / 9).clip(-1, 1) + 110 * (noise(u, r / 10, 60, 16) - .5)) * S(1.2, 2.6, hollow + 2.4 * S(2520, 2700, h)); ex, ez = way.plan(way.END); snow = snow * S(420, 640, np.hypot(x - ex, z - ez)); C = mix(C, rgb('#eef2f8'), snow)
    A = A * S(3000, 2820, h)      # (higher up the engine's own snow)
    P = np.zeros((H * 2, W, 3), np.uint8); P[:H] = np.clip(C, 0, 255); P[H:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(P).save(OUT, quality=88, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB', BOX)


if __name__ == '__main__': main()
