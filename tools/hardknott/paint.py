#!/usr/bin/env python3
"""[hardknott, second round, 28 Dec 2026] The fells in the last week of September, painted from above (scene landPaint): bracken gone fox-red in great ragged drifts on the lower slopes, pale straw-coloured mat grass over it, grey fans of scree
under every crag, black wet ground in the hollows; the valley floors stay green.
    python3 tools/hardknott/paint.py      → textures/land/hardknott.webp and paint.json (its box); after steep.py"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from paine.ground import noise
from hardknott import steep as G, way
S, STEP = G.S, 8.; OUT = os.path.join(way.ROOT, 'textures/land/hardknott.webp'); BOXF = os.path.join(way.ROOT, 'tools/hardknott/paint.json')
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); FOX, GOLD, STRAW, PEAT, SCREE, PALE = map(rgb, ('#6a4526', '#86602f', '#8d8050', '#38352a', '#666a69', '#80837f'))


def main():
    L = G.Land(Grid(G.PATH)); x0, x1, z0, z1 = -10900., 3300., -1700., 3300.; X, Z = np.meshgrid(np.arange(x0, x1, STEP), np.arange(z0, z1, STEP)); s = X.shape; x, z = X.ravel(), Z.ravel(); H = gaussian_filter(L.at(x, z).reshape(s), 1.5); gz, gx = np.gradient(H, STEP); sl = np.hypot(gx, gz); wide = gaussian_filter(H, 9); r, m, side, e = (q.reshape(s) for q in way.near(x, z)); N = lambda c, k: noise(x, z, c, k).reshape(s)
    n1, n2, n3 = N(150, 3), N(46, 4), N(17, 5); ends = S(9300, 10300, m) * S(22300, 20600, m) * S(1900, 1500, r) * np.minimum(S(x0 + 20, x0 + 500, X), S(x1 - 20, x1 - 500, X)) * np.minimum(S(z0 + 20, z0 + 400, Z), S(z1 - 20, z1 - 400, Z))
    fern = S(-.16, .10, n1 * .55 + n2 * .75 + .35 * n3 + .5 * (S(.10, .24, sl) - .5)) * S(.07, .17, sl) * S(560, 420, H + 60 * n1); C = FOX + (GOLD - FOX) * np.clip(.45 + .8 * n2 + .5 * n3, 0, 1)[..., None]
    k = fern * .86; mat = S(330, 520, H + 70 * n1) * (.45 + .4 * S(-.2, .3, n2)); C = C + (STRAW - C) * (mat / np.maximum(mat + k, .01))[..., None]; k = np.maximum(k, mat * .8)
    wet = S(5, 15, wide - H) * S(.5, .2, sl) * S(-.1, .3, n2) * .8; C = C + (PEAT - C) * wet[..., None]; k = np.maximum(k, wet)
    # scree: from the foot of each crag down the slope, wide at first, gone in rags ninety metres below
    P = np.concatenate([np.array(c) for c in json.load(open(G.LINES)) if len(c) > 9]); d, i = cKDTree(P).query(np.c_[x, z], distance_upper_bound=130); on = np.isfinite(d); i = np.where(on, i, 0); hp = L.at(*P.T)[i]; below = ((hp - H.ravel()) > .1 * np.minimum(d, 1e3)) & on; d = np.where(below, d, 1e3).reshape(s); fan = S(105, 18, d + 50 * n2 + 30 * n3) * S(-.35, .15, N(70, 9)); C = C + (SCREE + (PALE - SCREE) * np.clip(.5 + n3, 0, 1)[..., None] - C) * fan[..., None]; k = np.maximum(k, fan * .95)
    # Eskdale: meadows mown at different times, green, straw and bronze, in the bounds of their walls
    F = way.plan(way.END); fd, fb = np.hypot(X - F[0], Z - F[1]), np.degrees(np.arctan2(X - F[0], -(Z - F[1]))) % 360; cell = np.searchsorted([22, 38, 50, 61], fb) * 7 + np.searchsorted([88, 172, 285, 420], fd); tone = np.random.default_rng(4).random(80)[cell]; HAY, LUSH, SEDGE = map(rgb, ('#9a8c4e', '#56682c', '#7a6a38')); M_ = np.where((tone < .36)[..., None], HAY, np.where((tone < .7)[..., None], LUSH, SEDGE)) * (1 + .10 * np.sign(np.sin(X * .30 + Z * .22)) * (tone < .6))[..., None]
    k = np.clip(k, 0, 1) * ends; esk = S(620, 480, fd) * S(8, 20, fb) * S(84, 70, fb) * .72; low = (S(20400, 21600, m) * S(1500, 900, r) * S(330, 220, H) * S(-.2, .35, n2 + .3 * n3) * .5) * (1 - esk); C = np.where((k < .05)[..., None], SEDGE, C); k = np.maximum(k, low); C = C + (M_ - C) * (esk > .02)[..., None] * np.clip(esk / np.maximum(esk + k, .01), 0, 1)[..., None]; k = np.maximum(k, esk) * np.minimum(S(x0 + 20, x0 + 400, X), 1)
    k = k * (1 - .9 * S(.66, .84, sl)) * (.80 + .20 * S(-.4, .2, n3)) * S(5, 9, r + 3 * n3); M = np.zeros((s[0] * 2, s[1], 3), np.uint8); M[:s[0]] = np.clip(C, 0, 255); M[s[0]:, :, 0] = 255 * k; Image.fromarray(M).save(OUT, quality=52, method=6)
    (n_, w), (s_, e_) = way.latlon(x0 - STEP / 2, z0 - STEP / 2), way.latlon(x0 + STEP * (s[1] - .5), z0 + STEP * (s[0] - .5)); json.dump([n_, s_, w, e_], open(BOXF, 'w')); print('picture', M.shape, os.path.getsize(OUT) // 1024, 'KB', [n_, s_, w, e_])


if __name__ == '__main__': main()
