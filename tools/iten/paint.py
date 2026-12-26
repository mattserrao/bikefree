#!/usr/bin/env python3
"""The floor of the Kerio Valley, painted from above (js/world/toolbox/materials/land-paint.js): red earth and pale sand rivers, the dark green belt along the Kerio with its fields, scrub in between; and red earth beside the road at the bottom and under the cliffs.
Run after ground.py:   python3 tools/iten/paint.py      → textures/land/iten.webp, tools/iten/seen.json (heights the other parts ask for)"""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from iten import plan, way
from iten.ground import PATH, S, full, noise
OUT = os.path.join(way.ROOT, 'textures/land/iten.webp'); BOX = [.7480, .4680, 35.4900, 35.8000]; W, H = 1720, 1560      # (north, south, west, east; 20 m a pixel)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


class Land:
    def __init__(s): G = Grid(PATH); s.H = G.H; s.A = full(G); s.ny, s.nx = s.A.shape
    def at(s, x, z): h = s.H; x, z = np.atleast_1d(x), np.atleast_1d(z); return map_coordinates(s.A, [(h['north'] - (way.LA - z / way.K)) / (h['north'] - h['south']) * (s.ny - 1), (way.LO + x / way.KX - h['west']) / (h['east'] - h['west']) * (s.nx - 1)], order=1, mode='nearest')


def main():
    L = Land(); lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); h = L.at(x.ravel(), z.ravel()).reshape(x.shape); r, m, side, e = way.near(x, z)
    mix = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; f = lambda s, k: .5 + .5 * (noise(x, z, s, k) * .55 + noise(x + s, z, s * .43, k + 50) * .3 + noise(x, z + s, s * .19, k + 90) * .15) * 1.6
    gy, gx = np.gradient(h, 20.); sl = np.hypot(gx, gy)
    # the river lies along the lowest line of the floor, drawn a little nearer than in life, winding
    east = (x > 4200) & (x < 9300); low = np.where(east, gaussian_filter(h, 6), 9e3); cx = x[0][np.argmin(low, 1)]; cx = gaussian_filter1d(cx, 60, mode='nearest'); cx = np.minimum(cx, 9000) - 900; zz = z[:, 0]; cx = cx + 210 * np.sin(zz / 610) + 120 * np.sin(zz / 247 + 1) + 60 * np.sin(zz / 118 + 2); dx = np.gradient(cx, zz); d = np.abs(x - cx[:, None]) / np.sqrt(1 + dx[:, None] ** 2)
    floor = S(1420, 1290, h) * S(500, 1100, r)
    C = np.ones((H, W, 3)) * rgb('#a8683f'); C = mix(C, rgb('#8d8a45'), S(.30, .74, f(760, 1))); C = mix(C, rgb('#c08a52'), S(.50, .82, f(420, 2)) * .7); C = mix(C, rgb('#55632a'), S(.50, .80, f(260, 3)) * .7)
    # fields on both banks: long plots, each its own colour
    a = .22; u, v = x * np.cos(a) + z * np.sin(a), -x * np.sin(a) + z * np.cos(a); i, j = np.floor(u / 235).astype(int), np.floor(v / 105).astype(int); t = np.random.default_rng(11).random((128, 128))[i % 128, j % 128]; plot = np.stack([rgb(q) for q in ('#6f9038', '#8fa648', '#c79a4e', '#b5643c', '#55782e', '#d0b468', '#9a7440')])[(t * 7).astype(int) % 7]; edge = np.minimum(np.minimum(u / 235 - i, 1 - u / 235 + i) * 235, np.minimum(v / 105 - j, 1 - v / 105 + j) * 105)
    on = S(1500, 700, d + 700 * (f(420, 6) - .5)) * (t > .18) * S(4, 14, edge); C = mix(C, plot, on * .92)
    # dry rivers of pale sand that come down from the cliffs
    for k, z0 in enumerate(np.linspace(z.min() + 1500, z.max() - 1500, 9)): zc = z0 + 260 * np.sin(x / 700 + k) + 120 * np.sin(x / 260 + 2 * k) + .12 * x; q = np.abs(z - zc); C = mix(C, rgb('#5f7033'), S(110, 45, q) * floor * .8); C = mix(C, rgb('#e2c190'), S(34, 14, q) * floor)
    C = mix(C, rgb('#3f5d28'), S(420, 230, d + 110 * (f(130, 7) - .5))); C = mix(C, rgb('#c9b48a'), S(84, 58, d)); C = mix(C, rgb('#8fb4bc'), S(56, 38, d)); A = floor * (.86 + .12 * f(240, 8))
    # the Tugen Hills across the valley: dry, dusted blue by the distance
    hill = S(11800, 14500, x + 900 * (f(2600, 31) - .5)); T_ = np.ones((H, W, 3)) * rgb('#7c7664'); T_ = mix(T_, rgb('#5f6a50'), S(.42, .60, f(1500, 32))); T_ = mix(T_, rgb('#927860'), S(.54, .70, f(900, 33)) * .8); C = mix(C, T_, hill); A = np.maximum(A, hill * .97)
    # the foot of the escarpment: red scree in the bays and under the wall
    for a_, b_, deep in plan.DROPS: k = S(a_ - 200, a_ + 60, m) * S(b_ + 200, b_ - 60, m) * (side > 0) * S(22, 60, r) * S(900, 380, r); A = np.maximum(A, k * .97); E = mix(np.ones_like(C) * rgb('#a4583a'), rgb('#77773c'), S(.36, .66, f(230, 13)) * S(1.3, .5, sl)); E = mix(E, rgb('#a08448'), S(.46, .78, f(150, 12)) * S(.9, .3, sl) * .8); C = mix(C, E, k)      # (over the map's fields: nobody ploughs in the gorge)
    k = S(20080, 20250, m) * S(21500, 21200, m) * (side < 0) * S(12, 40, r) * S(420, 300, r) * S(.95, .5, sl); E = mix(np.ones_like(C) * rgb('#8f8446'), rgb('#a4643f'), S(.44, .74, f(120, 17)) * .8); C = mix(C, E, k); A = np.maximum(A, k * .93)
    # red earth beside the road at the bottom
    near = S(6600, 3200, m) * S(260, 30, r); A = np.maximum(A, near * S(.50, .60, f(85, 14)) * .95); C = mix(C, rgb('#b4643f'), near); A = np.maximum(A, S(12600, 11800, m) * S(6800, 7400, m) * S(120, 20, r) * S(.52, .62, f(70, 15)) * .9)
    TOWN = np.zeros_like(A)
    for a_, b_, out in ((190, 540, 24), (*plan.TOWN, 34), (plan.ITEN[0] - 10, way.END + 5, 78)): k = S(a_ - 25, a_ + 10, m) * S(b_ + 90, b_ + 10, m) * S(out + 26, out, r); C = mix(C, mix(np.ones_like(C) * rgb('#a4643f'), rgb('#94744a'), S(.45, .75, f(60, 16))), k); TOWN = np.maximum(TOWN, k * .92)      # (trodden earth in the towns)
    A = np.maximum(A * S(5.5, 13, r), TOWN); q = np.zeros((H * 2, W, 3), np.uint8); q[:H] = np.clip(gaussian_filter(C, (.5, .5, 0)), 0, 255); q[H:, :, 0] = np.clip(A, 0, 1) * 255; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(q).save(OUT, quality=80, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
    # what the scene's script must know of the land, so that it builds without the ground's file
    bank = {str(s_): [round(float(v), 1) for v in L.at(way.X[::25] - way.FZ[::25] * s_, way.Z[::25] + way.FX[::25] * s_) - way.Y[::25]] for s_ in (-26, -14, 14, 26)}
    t = np.arange(0, 130, 2.5); Q = np.array([way.plan(plan.FALL + 52 - q, -plan.FALL_LAT) for q in t]); hh = L.at(Q[:, 0], Q[:, 1]); top = int(np.argmax(hh < hh[:6].max() - 8)); foot = int(np.argmin(hh[:len(t) - 4])); foot = min(foot, int(np.argmax(hh < hh[foot] + 9))); line = [[round(float(t[k] - t[top]), 1), round(float(hh[k]), 1)] for k in range(top, foot + 1)]; lip = plan.FALL + 52 - float(t[top])
    json.dump({'step': 25, 'bank': bank, 'fall': {'lipM': lip, 'line': line}}, open(os.path.join(way.ROOT, 'tools/iten/seen.json'), 'w'), separators=(',', ':')); print('fall', lip, line[0], line[-1])


if __name__ == '__main__': main()
