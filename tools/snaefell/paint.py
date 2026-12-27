#!/usr/bin/env python3
"""The moor painted from above for the eye far off (js/world/toolbox/materials/land-paint.js): banks of gorse below, heather above them, peat and pale grass on the tops, green fields in their walls round the foot of the hills. Beside the road the plants themselves do it.
Run after ground.py:   python3 tools/snaefell/paint.py      → textures/land/snaefell.webp"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, map_coordinates
from snaefell import way
from snaefell.moor import BOX
from snaefell.ground import PATH, S, noise, shore
OUT = os.path.join(way.ROOT, 'textures/land/snaefell.webp'); W, H = 1100, 2160      # (north, south, west, east; 13 m a pixel)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def main():
    G = Grid(PATH); h_ = G.H; lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); c = G.coarse
    h = map_coordinates(c, [(h_['north'] - la) / (h_['north'] - h_['south']) * (c.shape[0] - 1), (lo - h_['west']) / (h_['east'] - h_['west']) * (c.shape[1] - 1)], order=1, mode='nearest'); r, m, side, _ = way.near(x, z); left = shore(x, z, r, m, side); gy, gx = np.gradient(h, 13.); sl = np.hypot(gx, gy)
    mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; f = lambda s, k: .5 + .5 * (noise(x, z, s, k) * .55 + noise(x + s, z, s * .43, k + 50) * .3 + noise(x, z + s, s * .19, k + 90) * .15) * 1.6
    C = np.ones((H, W, 3)) * rgb('#66782f'); C = mix(C, rgb('#8d8a48'), S(.40, .75, f(520, 1)) * S(120, 260, h))      # rough grass
    C = mix(C, rgb('#c9a21c'), S(.56, .66, f(190, 2)) * S(50, 100, h) * S(350, 290, h) * .62); C = mix(C, rgb('#5a6a28'), S(.62, .80, f(210, 3)) * S(320, 260, h) * .7)      # gorse
    C = mix(C, rgb('#6d5a34'), S(300, 430, h) * .85); C = mix(C, rgb('#7d4a68'), S(.46, .56, f(380, 4)) * S(270, 330, h) * S(560, 470, h) * .88); C = mix(C, rgb('#4b3a28'), S(.58, .72, f(260, 5)) * S(380, 450, h) * .8); C = mix(C, rgb('#97884e'), S(.60, .74, f(300, 6)) * S(330, 420, h) * .7)      # heather, peat, pale grass
    # fields: plots a hundred metres and more across, each a green of its own, a dark line of hedge between
    a = .35; u, v = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a); u = u + 26 * noise(x, z, 500, 21); v = v + 26 * noise(x, z, 500, 22); i, j = np.floor(u / 150).astype(int), np.floor(v / 105).astype(int); t = np.random.default_rng(5).random((256, 256))[i % 256, j % 256]; plot = np.stack([rgb(q) for q in ('#5f8a2f', '#76993a', '#8aa548', '#577f2c', '#a3a552', '#6c9034')])[(t * 6).astype(int) % 6]; e = np.minimum(np.minimum(u / 150 - i, 1 - u / 150 + i) * 150, np.minimum(v / 105 - j, 1 - v / 105 + j) * 105)
    low = S(215, 150, h + 40 * (f(600, 23) - .5)) * S(.42, .28, sl); C = mix(C, plot, low * .95); C = mix(C, rgb('#33451f'), low * S(9, 5, e))
    C = mix(C, rgb('#6c6a60'), S(130, 20, left) * S(.35, .6, sl)); C = mix(C, rgb('#c8bb98'), S(46, 18, left) * S(.3, .15, sl))      # cliffs, beaches
    A = S(30, 150, r) * .92 * (left > -30)
    q = np.zeros((H * 2, W, 3), np.uint8); q[:H] = np.clip(gaussian_filter(C, (.6, .6, 0)), 0, 255); q[H:, :, 0] = np.clip(A, 0, 1) * 255; Image.fromarray(q).save(OUT, quality=78, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__': main()
