#!/usr/bin/env python3
"""The menu globe's pictures (js/globe/globe.js):
  routes/globe/relief.webp  2048×1024: red = nearness to the shore (the sea's shallows and rings), green = hill shade
  routes/globe/island.webp  Côte des Brumes' painted map cut to a coast (the home island), from routes/places/longvalley-map.webp

    python3 tools/globe/build_relief.py land.json topology.png
land.json: tools/globe/build_shapes.mjs land.json. topology.png: an equirectangular height picture of the Earth (NASA's, public
domain; as in the npm package three-globe, example/img/earth-topology.png). Needs numpy, opencv-python, Pillow."""
import json, sys
import cv2
import numpy as np
from PIL import Image

W, H = 2048, 1024
land = np.zeros((H * 4, W * 4), np.uint8)
for p in json.load(open(sys.argv[1])):
    for o in (-360, 0, 360):
        cv2.fillPoly(land, [np.round(np.stack([(np.array(r)[:, 0] + 180 + o) / 360 * W * 4, (90 - np.array(r)[:, 1]) / 180 * H * 4], 1) * 16).astype(np.int32) for r in p], 255, cv2.LINE_AA, 4)
land = cv2.resize(land, (W * 2, H * 2), interpolation=cv2.INTER_AREA)
m = np.concatenate([land[:, -200:], land, land[:, :200]], 1) > 127
d = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)[:, 200:-200]
shore = cv2.resize(np.clip(255 - d * 3.2, 0, 255).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
t = cv2.GaussianBlur(cv2.resize(cv2.imread(sys.argv[2], 0).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA), (0, 0), .8)
lat = (90 - (np.arange(H) + .5) / H * 180)[:, None]
dx = (np.roll(t, -1, 1) - np.roll(t, 1, 1)) / np.maximum(.25, np.cos(np.radians(lat)))
shade = np.clip(128 + (dx + np.gradient(t, axis=0)) * 4.5, 0, 255)   # (lit from the north-west)
Image.fromarray(np.dstack([shore, shade, shade * 0 + 128]).astype(np.uint8)).save('routes/globe/relief.webp', quality=84, method=6)

im = cv2.imread('routes/places/longvalley-map.webp')
h, w = im.shape[:2]
im[250:298, 296:570] = im[302:350, 296:570]   # (the lettering that crossed the shore)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
sea = ((hsv[..., 0] > 96) & (hsv[..., 0] < 116) & (hsv[..., 1] > 110) & (hsv[..., 2] > 120)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(sea, cv2.MORPH_CLOSE, np.ones((9, 9))))
sea = cv2.morphologyEx((lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41)))
y, x = np.mgrid[0:h, 0:w].astype(np.float32)
rng = np.random.default_rng(4)
nz = sum(cv2.resize(rng.random((k, k)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * a for k, a in ((6, .5), (13, .3), (27, .2))) - .5
keep = (np.minimum((w - x) / w / .06, y / h / .03) + nz * 1.5 > 1) & (sea == 0) & ((h - y) / h / .03 + nz * 1.2 > 1)
keep &= (np.maximum(0, x / w - .72) / .28) ** 2.4 + (np.maximum(0, .3 - y / h) / .3) ** 2.4 < .93 + nz * .2
keep &= (np.maximum(0, x / w - .78) / .22) ** 2.4 + (np.maximum(0, y / h - .72) / .28) ** 2.4 < .95 + nz * .2
k = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 5) > .5
n, lab, st, _ = cv2.connectedComponentsWithStats(k.astype(np.uint8))
k = np.pad(np.isin(lab, [i for i in range(1, n) if st[i, 4] > 9000]), 90)
im = cv2.copyMakeBorder(im, 90, 90, 90, 90, cv2.BORDER_REPLICATE)
dd = cv2.distanceTransform((~k).astype(np.uint8), cv2.DIST_L2, 5)
a = np.where(k, 1, np.where(dd < 9, 1, np.clip(1 - (dd - 9) / 70, 0, 1) * .75))
col = np.where(k[..., None], im[..., ::-1], np.where((dd < 9)[..., None], [240, 250, 255], [126, 190, 226]))
i = Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8))
i.resize((1024, round(1024 * i.height / i.width)), Image.LANCZOS).save('routes/globe/island.webp', quality=80, method=5)
