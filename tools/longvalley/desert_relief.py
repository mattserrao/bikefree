"""Long Valley — the north shore desert's relief texture (10 Dec 2026; Project doc claude/long-valley-desert-look-plan.md,
items 1.4 and 2.1-2.2).

The ground mesh is a 24 m grid: the dunes' crests come out round and their lee faces soft. This bakes, at 5 m, what the
mesh can't carry, for the ground shader (materials/graph-ground.js SANDS) to light:

  R, G   the fine relief's slope: the desert's ground (desert.ground, the same fields as world.py desert_ground) less
         its own 24 m blur, as dH/dx, dH/dy (layout x east, y north) — 0.5 + g / 1.6
  B      the desert's outline as a signed distance (in > 0): 0.4 + d / 2000 — the shader's mask (no per-pixel loop
         over the outline's edges), 0 from 800 m outside it
  A      the crest: 1 on a dune's sharp brink, fading over ~8 m (the windward back's top, where the lee face drops)

Writes models/longvalley/desert-relief.png and prints the box (lat/lon) tools/city/longvalley.json's
profile.desertShore.relief carries. Run after world.py (it reads the layout's desert roads; no world files).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import desert as DS  # noqa: E402
import layout as LY  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
STEP = 5.0
BX0, BX1, BY0, BY1 = -150.0, 5450.0, 3450.0, 9550.0   # ([10 Dec] east to the massif's foot: the rim's rock reaches ~800 m out)
KY = 110540.0
LAT0, LON0 = LY.ORIGIN
KX = 111320.0 * math.cos(math.radians(LAT0))


def main():
    xs = np.arange(BX0, BX1 + 1e-6, STEP); ys = np.arange(BY0, BY1 + 1e-6, STEP)
    X, Y = np.meshgrid(xs, ys)   # (row: y south → north)
    nx, ny = len(xs), len(ys)

    def field(roads):
        m = np.zeros((ny, nx), bool)
        for r in roads:
            for p in LY.sample_road(r)[3]:
                i = int(round((p[0] - BX0) / STEP)); j = int(round((p[1] - BY0) / STEP))
                if 0 <= i < nx and 0 <= j < ny: m[j, i] = True
        return ndimage.distance_transform_edt(~m) * STEP
    dd = field(LY.DESERT_ROADS)
    dc = field([r for r in LY.DESERT_ROADS if r[0] == 'Route des Dunes'])
    w = DS.weight(X, Y)
    Hd = np.zeros_like(X)
    on = w > 0
    print(f'desert_relief: {nx}×{ny} at {STEP} m, {on.sum()} cells in the desert', flush=True)
    Hd[on] = DS.ground(X[on], Y[on], dd[on], dc[on])
    # the fine relief: the ground less its own 24 m blur (what the mesh's grid already draws), faded at the desert's edge
    # and held off the coast's beach and cliff (the landmark draws that face)
    lo = ndimage.gaussian_filter(Hd, 24.0 / STEP / 2.2)
    det = (Hd - lo) * w * DS._ss(60, 160, DS.coast_d(X, Y))
    gy, gx = np.gradient(det, STEP)
    # the outline: in > 0 (the sea side counts as inside, as the shader's own outline does: its sea edge pushed out)
    inside = DS._inside(X, Y, DS.POLY)
    d, _ = DS._seg_dist(X, Y, DS.POLY + DS.POLY[:1])
    dcs, _ = DS._seg_dist(X, Y, [(110, 4300), (200, 6000), (300, 9500)])
    sea_side = X < np.interp(Y, [3700, 4300, 6000, 9500], [250, 110, 200, 300])
    sd = np.where(inside, np.where(dcs < d + 1, 1e4, d), -d)
    sd = np.where(sea_side & (Y > 3750), np.maximum(sd, 900), sd)
    # the crest: where the full ground's slope turns sharply (its curvature's ridge), strong where the dunes are big
    gy2, gx2 = np.gradient(Hd, STEP)
    lap = ndimage.laplace(ndimage.gaussian_filter(Hd, 1.0)) / STEP ** 2
    crest = np.clip(-lap * 3.0, 0, 1) * np.clip(np.hypot(gx2, gy2) * 3.0 + 0.3, 0, 1) * w * DS._ss(60, 160, DS.coast_d(X, Y))
    de, _ = DS._seg_dist(X, Y, DS.ESC)
    crest = ndimage.maximum_filter(crest * DS._ss(DS.ESC_D[1] + 40, DS.ESC_D[1] + 220, de), 2)   # (the escarpment's ledges aren't crests)
    q99 = np.percentile(crest[crest > 0.01], 99) if (crest > 0.01).any() else 1.0
    crest = crest / max(q99, 1e-3)
    R = np.clip(0.5 + gx / 1.6, 0, 1); G = np.clip(0.5 + gy / 1.6, 0, 1)
    B = np.clip(0.4 + sd / 2000.0, 0, 1); A = np.clip(crest, 0, 1)
    img = np.stack([R, G, B, A], -1)[::-1]   # (the image's top row: the north)
    out = os.path.join(ROOT, 'models/longvalley/desert-relief.png')
    Image.fromarray((img * 255 + .5).astype(np.uint8), 'RGBA').save(out)
    sw = (LAT0 + BY0 / KY, LON0 + BX0 / KX); ne = (LAT0 + BY1 / KY, LON0 + BX1 / KX)
    box = {'url': 'models/longvalley/desert-relief.png', 'sw': [round(sw[0], 6), round(sw[1], 6)], 'ne': [round(ne[0], 6), round(ne[1], 6)], 'gScale': 1.6, 'dScale': 2000, 'dOff': 0.4}
    # (the map's profile carries the box: written in place, so a rebuild keeps them in step)
    cfgp = os.path.join(ROOT, 'tools/city/longvalley.json')
    txt = open(cfgp).read()
    cfg = json.loads(txt)
    if cfg['profile']['desertShore'].get('relief') != box:
        cfg['profile']['desertShore']['relief'] = box
        open(cfgp, 'w').write(json.dumps(cfg, indent=1, ensure_ascii=False) + '\n')
    print(f'desert_relief: wrote {out} ({os.path.getsize(out) // 1024} KB), box {box}')


if __name__ == '__main__':
    main()
