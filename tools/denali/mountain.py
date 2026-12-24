#!/usr/bin/env python3
"""[denali treatment, 24 Dec 2026] The mountain itself. Denali stands 80 km off, past the far land's edge; tools/wave2c_scenes.py had one summit raised for it on the same bearing, 26 km away, and hardly anyone saw it.
Here it is a whole massif in that place, larger than life (owner's choice): two summits, long ridges, white from the shoulders up. Run once after tools/far_terrain_route.py denali (see wave2c_scenes.py's header).   python3 tools/denali/mountain.py"""
import base64, json, math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = os.path.join(ROOT, 'routes/scenes/denali-far.json'); AT = (63.4026, -150.1100); TOP = 6500


def noise(x, y, L, seed):      # smooth value noise, L metres a cell
    r = np.random.default_rng(seed).random((64, 64)); u, v = x / L + 100.3, y / L + 100.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); q = lambda m, n: r[m % 64, n % 64]
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b


def main():
    d = json.load(open(P)); n = d['n']; H = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; ky, kx = 110540., 111320. * math.cos(math.radians(d['center'][0])); s = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(s, s)
    x, y = X - (AT[1] - d['center'][1]) * kx, -Z - (AT[0] - d['center'][0]) * ky      # (east and north of the summit)
    wx, wy = x + (noise(x, y, 2600, 3) - .5) * 1500, y + (noise(x, y, 2600, 4) - .5) * 1500; out = np.zeros_like(H)
    # each summit: steep above, wide shoulders; its ridges are where the rock falls slowest: a few long ones, and smaller ones that run down between them
    for px, py, top, wide, turn in ((0, 0, TOP, 13500, .35), (-2600, 2600, TOP - 800, 11000, 1.1), (6200, -900, 4100, 10500, .8), (-7400, -700, 3900, 10500, 0.), (11500, 900, 3100, 8800, .5), (-12500, 1200, 3000, 8800, .2)):
        r, a = np.hypot(wx - px, wy - py), np.arctan2(wy - py, wx - px); far = np.clip(r / 2600, 0, 1); rib = np.abs(np.sin(a * 2.5 + turn + r / 6400)) ** .8 + .42 * far * np.abs(np.sin(a * 6.5 + turn * 3 - r / 3900)) ** .8
        q = np.sqrt(r * r + 620 ** 2) - 620; q = q * (1 + .34 * rib) / wide; out = np.maximum(out, 900 + (top - 900) * np.exp(-1.75 * q ** 1.02))
    sharp = lambda L, k: 1 - np.abs(2 * noise(wx, wy, L, k) - 1); rug = sharp(3300, 5) * .6 + sharp(1500, 6) * .4; out += (rug - .62) * 430 * np.clip((out - 1500) / 1800, 0, 1) * np.clip(np.hypot(x, y) / 2600, .06, 1)
    lift = np.clip((out - 900) / 1000, 0, 1); H = np.maximum(H, out - 900 * (1 - lift * lift * (3 - 2 * lift)))      # (its foot runs out into the plain, without a step)
   ; d['h'] = base64.b64encode(np.clip(np.round(H - d['base']), 0, 32767).astype('<i2').tobytes()).decode(); d['raised'] = 'Denali (tools/denali/mountain.py)'; json.dump(d, open(P, 'w'), separators=(',', ':')); print('highest', H.max())


if __name__ == '__main__': main()
