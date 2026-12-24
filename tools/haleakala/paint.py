#!/usr/bin/env python3
"""The crater's colours, painted by hand over the shaped ground: red, ochre, black and violet cinder, a cone's own colour washed down its apron and off with the wind, black tongues of lava between them; round the summit the same cinder lies thinner.
Two pictures in one file, one above the other (js/world/toolbox/materials/land-paint.js): the colour; how much of it (red), young lava (green).
Run after ground.py:   python3 tools/haleakala/paint.py      → textures/land/haleakala.webp; prints the box for the scene"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from haleakala import way
from haleakala.land import CONES, KX, KY, ROADCONE, S, cone, flow, inside, latlon, noise, xy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = os.path.join(ROOT, 'textures/land/haleakala.webp')
BOX = [20.7700, 20.7000, -156.2600, -156.1700]; W, H = 624, 512      # (north, south, west, east)
fbm = lambda x, y, s, k: noise(x, y, s, k) * .5 + noise(x + s * .37, y, s * .43, k + 200) * .3 + noise(x, y + s * .21, s * .19, k + 300) * .2
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def main():
    from scipy import ndimage
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, y = xy(la, lo); G = Grid(os.path.join(ROOT, 'routes/scenes/haleakala-terrain.grid.bin.gz')); q = G.H; c = G.coarse
    h = ndimage.map_coordinates(c, [(q['north'] - la) / (q['north'] - q['south']) * (c.shape[0] - 1), (lo - q['west']) / (q['east'] - q['west']) * (c.shape[1] - 1)], order=1); cell = (BOX[3] - BOX[2]) * KX / W; gy, gx = np.gradient(ndimage.gaussian_filter(h, 1), cell); slope = np.hypot(gx, gy)
    warp = lambda s, a, k: (x + (noise(x, y, s, k) - .5) * a, y + (noise(x, y, s, k + 1) - .5) * a); mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
    # the floor: bands of cinder drifted by the trade wind, out of the north-east
    wx, wy = warp(420, 380, 31); u, v = wx * .77 + wy * .64, -wx * .64 + wy * .77; b = noise(u / 3.2, v, 210, 33) * .6 + noise(u / 2.2, v, 74, 34) * .4; C = np.ones((H, W, 3)) * rgb('#7d5a48')
    C = mix(C, rgb('#9a5238'), S(.50, .66, b)); C = mix(C, rgb('#4b3a38'), S(.46, .34, b)); C = mix(C, rgb('#ab8258'), S(.60, .74, noise(wx, wy, 620, 35)) * .8); C = mix(C, rgb('#6a4a54'), S(.58, .72, noise(wx, wy, 480, 36)) * .75)
    # black tongues of lava on the floor, ropes and all
    f = np.abs(noise(wx + y * .35, wy, 560, 37) - .5) * 2; C = mix(C, rgb('#2a2527'), S(.17, .07, f) * S(.42, .22, slope) * S(200, 500, inside(x, y)))
    # the walls: grey and rust beds of old lava, green-grey low down where the cloud comes in
    beds = .5 + .5 * np.sin(h / 21 + 3 * noise(x, y, 260, 38)); wall = S(.42, .75, slope); C = mix(C, mix(np.ones((H, W, 3)) * rgb('#5a4a48'), rgb('#8a5a48'), beds * .8), wall * .85); C = mix(C, rgb('#5d6148'), S(2090, 1880, h + 160 * (noise(x, y, 300, 39) - .5)) * .75)
    # the cones, each with its apron washed out and drawn off downwind
    for i, (_, a, d, top, body, lip) in enumerate(CONES):
        cx, cy = xy(a, d); R = top / .6; dx, dy = x - cx, y - cy; al = -(dx * .77 + dy * .64); r = np.hypot(dx, dy); jit = 1 + .35 * (noise(x, y, 70, 50 + i) - .5) + .3 * (noise(x, y, 23, 70 + i) - .5); tail = np.clip(al, 0, None)
        k = S(1.75, 1.0, r / R * jit) + .7 * S(3.3, 1.2, np.hypot(al * .42, dx * .64 - dy * .77) / R * jit) * (al > 0) * S(0, R, tail); C = mix(C, rgb(body), np.clip(k, 0, 1) * .9)
        ang = np.arctan2(dy, dx); st = noise(ang * 5 + 40, r / 260, 1, 90 + i); C = mix(C, rgb(lip), S(1.05, .15, r / R * jit) * (.45 + .75 * st) * .95); C = mix(C, rgb(body) * .52, S(.62, .80, noise(ang * 8 + 9, r / 400, 1, 110 + i)) * S(1.1, .8, r / R) * .55); C = mix(C, rgb(body) * .55, S(.17, .06, r / R))
    ins = inside(x, y); A = S(-150, 90, ins + 190 * (fbm(x, y, 170, 41) - .5))
    # round the summit and along the rim road: red cinder over the brown
    W_ = way(); r, m, _, _ = (np.asarray(t).reshape(h.shape) for t in W_.near(la, lo)); up = S(2700, 2850, h + 150 * (fbm(x, y, 230, 42) - .5)); red = mix(np.ones((H, W, 3)) * rgb('#7c493a'), rgb('#543630'), S(.40, .60, fbm(x, y, 260, 43))); red = mix(red, rgb('#99694e'), S(.54, .68, fbm(x, y, 170, 44)) * .8)
    o = np.clip(A, 0, 1)[..., None]; C = C * o + red * (1 - o); A = np.maximum(A, up * .82)
    A = np.maximum(A, S(14250, 14420, m) * S(420, 300, r))      # (no pale band between the rim road and the crater)
    # the red cone beside the road
    cx, cy = xy(*W_.at(ROADCONE[1], ROADCONE[2])); R = ROADCONE[3] / .58; rr = np.hypot(x - cx, y - cy) / R * (1 + .3 * (noise(x, y, 40, 45) - .5)); k = S(1.7, 1.05, rr); C = C * (1 - k[..., None]) + (rgb(ROADCONE[4]) + (rgb(ROADCONE[5]) - rgb(ROADCONE[4])) * (S(.9, .1, rr) * (.4 + .6 * noise(x, y, 26, 46)))[..., None]) * k[..., None]; A = np.maximum(A, k)
    # the young flow
    L, _, rough = flow(W_, la, lo); C = C * (1 - L[..., None]) + rgb('#2b2625') * L[..., None]
    P = np.zeros((H * 2, W, 3), np.uint8); P[:H] = np.clip(C, 0, 255); P[H:, :, 0] = np.clip(A, 0, 1) * 255; P[H:, :, 1] = np.clip(L, 0, 1) * 255; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(P).save(OUT, quality=88, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB', BOX)


if __name__ == '__main__': main()
