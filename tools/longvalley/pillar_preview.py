#!/usr/bin/env python3
"""A quick look at the pillar archetypes (models/longvalley/pillars.json): a painter's-algorithm render of each LOD from a few
sides, lit by a fixed sun, the vertex colours (and their baked occlusion) as they are.   python3 tools/longvalley/pillar_preview.py out.png [names] [--lod k] [--px 1.2]"""
import base64, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
def dec(s, dt): return np.frombuffer(base64.b64decode(s), dt)

def render(a, lod, az, px, W, Hh):
    L = a['lods'][lod]
    v = dec(L['position'], np.int16).reshape(-1, 3) / 50.0; n = dec(L['normal'], np.int8).reshape(-1, 3) / 127.0
    c = dec(L['color'], np.uint8).reshape(-1, 3) / 255.0; f = dec(L['index'], np.uint32 if L['index32'] else np.uint16).reshape(-1, 3).astype(int)
    ca, sa = math.cos(az), math.sin(az)
    x = v[:, 0] * ca + v[:, 2] * sa; z = -v[:, 0] * sa + v[:, 2] * ca   # z = depth (toward the viewer: +)
    nx = n[:, 0] * ca + n[:, 2] * sa; nz = -n[:, 0] * sa + n[:, 2] * ca
    sun = np.array([-.5, .6, .62]); sun /= np.linalg.norm(sun)
    lam = np.clip(nx * sun[0] + n[:, 1] * sun[1] + nz * sun[2], 0, 1)
    shade = (.3 + .7 * lam)[:, None] * c * 1.15 ** (1)
    img = Image.new('RGB', (W, Hh), (150, 180, 215)); d = ImageDraw.Draw(img)
    order = np.argsort(z[f].mean(1))
    for t in order:
        i = f[t]
        if (x[i[1]] - x[i[0]]) * (0) < -1e9: continue
        p = [(W / 2 + x[k] * px, Hh - 30 - v[k, 1] * px) for k in i]
        col = tuple(int(255 * min(1, max(0, s))) for s in shade[i].mean(0) ** (1 / 1.1))
        d.polygon(p, fill=col)
    return img

def main():
    args = [a for a in sys.argv[1:]]
    out = args.pop(0)
    lod = 0; px = 1.1
    if '--lod' in args: i = args.index('--lod'); lod = int(args[i + 1]); del args[i:i + 2]
    if '--px' in args: i = args.index('--px'); px = float(args[i + 1]); del args[i:i + 2]
    P = json.load(open(os.path.join(ROOT, 'models/longvalley/pillars.json')))
    names = args or list(P['assets'])
    W = int(190 * px * 1.0 + 40); Hh = int(540 * px)
    sheet = Image.new('RGB', (W * len(names) * 2 // 2, Hh * 2), (255, 255, 255))
    for i, n in enumerate(names):
        for j, az in enumerate((0.0, 1.9)):
            sheet.paste(render(P['assets'][n], lod, az, px, W, Hh), (i * W, j * Hh))
    sheet.save(out); print('wrote', out, sheet.size)
main()
