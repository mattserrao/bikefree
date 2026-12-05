#!/usr/bin/env python3
"""Long Valley's far pillar images (pass 3, 5 Dec 2026): a normal-atlas impostor sheet for the eight pillar archetypes.

Each archetype (models/longvalley/pillars.json, its LOD1) is drawn orthographically from 8 bearings round it (every 45 degrees,
horizontal view) by a small z-buffered rasteriser (numpy: 3x supersampled, then boxed down), one 48 x 144 px tile a view:
  R  the albedo's luminance (baked occlusion included), sqrt-coded: lum = (R/255)^2 * 0.5
  G  the view-space normal's x (to the viewer's right) * .5 + .5
  B  the view-space normal's y (up) * .5 + .5          (z is rebuilt: the front hemisphere)
  A  coverage
The sheet is 384 x 1152 (8 views across, one archetype a row) -> textures/src/lv-pillar-imp.png, encoded to KTX2 by
build_lv_textures.mjs; the runtime (high.js, pillar impostors) turns each tile's normal to the world with the instance's turn and
lights it by the live sun, so a far pillar is lit as the sun moves (dawn, golden hour, night), not as it was baked.
The per-archetype frame and tint go to textures/src/lv-pillar-imp.json (read into the manifest).
  python3 tools/longvalley/pillar_impostors.py
"""
import base64, json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TW, TH, NV, SS = 48, 144, 8, 3


def unpack(s, dt): return np.frombuffer(base64.b64decode(s), dtype=dt)


def load():
    d = json.load(open(os.path.join(ROOT, 'models/longvalley/pillars.json')))
    sc = d.get('positionScale', 50)
    out = {}
    for name, a in d['assets'].items():
        L = a['lods'][1]
        p = unpack(L['position'], np.int16).reshape(-1, 3).astype(np.float64) / sc
        n = unpack(L['normal'], np.int8).reshape(-1, 3).astype(np.float64) / 127.0
        c = unpack(L['color'], np.uint8).reshape(-1, 3).astype(np.float64) / 255.0
        idx = unpack(L['index'], np.uint32 if L.get('index32') else np.uint16).reshape(-1, 3).astype(np.int64)
        out[name] = (p, n, c, idx, a)
    return out


def srgb_lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def raster(p, n, lum, idx, th, W, y0, y1):
    """One view from bearing th (the viewer at (sin th, 0, cos th) from the pillar): -> lum, nx, ny, alpha at TW x TH."""
    w, h = TW * SS, TH * SS
    tw = np.array([np.sin(th), 0, np.cos(th)]); rt = np.array([np.cos(th), 0, -np.sin(th)])
    X = (p @ rt + W) / (2 * W) * w; Y = (y1 - p[:, 1]) / (y1 - y0) * h; Z = p @ tw
    NX, NY = n @ rt, n[:, 1]
    zb = np.full((h, w), -1e9); L = np.zeros((h, w)); AX = np.zeros((h, w)); AY = np.zeros((h, w)); A = np.zeros((h, w))
    for t in idx:
        xs, ys, zs = X[t], Y[t], Z[t]
        x0, x1 = int(max(0, np.floor(xs.min()))), int(min(w - 1, np.ceil(xs.max())))
        yy0, yy1 = int(max(0, np.floor(ys.min()))), int(min(h - 1, np.ceil(ys.max())))
        if x1 < x0 or yy1 < yy0: continue
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(yy0, yy1 + 1) + .5)
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not m.any(): continue
        z = l0 * zs[0] + l1 * zs[1] + l2 * zs[2]
        sub = zb[yy0:yy1 + 1, x0:x1 + 1]; win = m & (z > sub)
        if not win.any(): continue
        sub[win] = z[win]
        for arr, v in ((L, lum[t]), (AX, NX[t]), (AY, NY[t])):
            arr[yy0:yy1 + 1, x0:x1 + 1][win] = (l0 * v[0] + l1 * v[1] + l2 * v[2])[win]
        A[yy0:yy1 + 1, x0:x1 + 1][win] = 1
    box = lambda a: a.reshape(TH, SS, TW, SS).mean((1, 3))
    a = box(A); inv = 1 / np.maximum(a, 1e-3)
    return box(L * A) * inv, box(AX * A) * inv, box(AY * A) * inv, a


def main():
    P = load(); names = sorted(P); H = TH * len(names)
    sheet = np.zeros((H, TW * NV, 4)); meta = []
    for r, name in enumerate(names):
        p, n, c, idx, a = P[name]
        lin = srgb_lin(c); lum = lin @ np.array([.2126, .7152, .0722])
        W = float(np.hypot(p[:, 0], p[:, 2]).max()) * 1.16; y0, y1 = float(p[:, 1].min()) - 6, float(p[:, 1].max()) + 6
        meta.append({'name': name, 'W': round(W, 2), 'y0': round(y0, 2), 'y1': round(y1, 2), 'tint': [round(float(v), 4) for v in (lin.mean(0) / max(lum.mean(), 1e-6))]})   # ('tint': the colour a unit of luminance carries)
        for j in range(NV):
            Lm, nx, ny, al = raster(p, n, lum, idx, j * 2 * np.pi / NV, W, y0, y1)
            tile = np.stack([np.sqrt(np.clip(Lm / .5, 0, 1)), np.clip(nx, -1, 1) * .5 + .5, np.clip(ny, -1, 1) * .5 + .5, al], -1)
            sheet[r * TH:(r + 1) * TH, j * TW:(j + 1) * TW] = tile
        print(f'  {name}: W {W:.1f} m, y {y0:.0f}..{y1:.0f}', file=sys.stderr)
    # (dilate the colour under zero coverage by a texel so the filtering at silhouettes doesn't pull in black)
    rgb = sheet[..., :3].copy(); al = sheet[..., 3]
    for _ in range(2):
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(rgb, dy, 0), dx, 1); sa = np.roll(np.roll(al, dy, 0), dx, 1)
            fill = (al < .02) & (sa > .02); rgb[fill] = sh[fill]; al = np.where(fill, np.maximum(al, .0001), al)
    sheet[..., :3] = rgb
    out = os.path.join(ROOT, 'textures/src')
    os.makedirs(out, exist_ok=True)
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(os.path.join(out, 'lv-pillar-imp.png'), optimize=True)
    json.dump({'tile': [TW, TH], 'views': NV, 'arch': meta}, open(os.path.join(out, 'lv-pillar-imp.json'), 'w'))
    print('wrote', os.path.join(out, 'lv-pillar-imp.png'), file=sys.stderr)


if __name__ == '__main__':
    main()
