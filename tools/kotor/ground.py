#!/usr/bin/env python3
"""[kotor treatment, 24 Dec 2026] The land shaped by hand, in the baked ground: the shoulders taken down in front of the four views of the bay (VIEWS), level seats for what stands on the bends (SEATS), Lovćen raised so it looks over the hill behind the finish.
Always starts from the grid as built (git: BASE), so it can be run again:   python3 tools/kotor/ground.py && python3 tools/wave2b_scenes.py kotor"""
import base64, json, math, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from kotor import way as W
BASE = 'adb247f56b12e93a1aa4657158f76e2abdab79df'; GRID, FAR = 'routes/scenes/kotor-terrain.grid.bin.gz', 'routes/scenes/kotor-far.json'; NOTE = 'tools/kotor/ground.py'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# from, to (metres of the ride), the compass way it looks and how far to both sides, how fast the land has to fall away before it (rise per metre), how far out
VIEWS = [(1270, 1410, 338, 40, .16, 260), (5350, 5470, 318, 34, .37, 800), (9930, 10080, 318, 44, .36, 800), (14950, 15140, 318, 48, .40, 900)]
# level places on the bends: (metre, side −1 left / 1 right, from, to: metres off the road, half its length, how high over the road)
SEATS = [(4440, 1, 6, 12, 15, .1), (4785, 1, 6, 19, 19, .15), (5232, 1, 6, 23, 22, .2), (5905, 1, 6, 10.5, 7, .1), (6405, -1, 6, 20, 13, .2), (6940, -1, 6, 11, 9, .1), (7180, -1, 6, 13, 14, .1), (7905, 1, 6, 11, 8, .1), (8520, -1, 6, 20, 15, .2), (8780, -1, 6, 17, 13, .1), (9250, 1, 6, 11, 9, .1),
         (10064, -1, 4.6, 9.5, 4.5, .05), (11480, -1, 6, 19, 11, .2), (11900, 1, 6, 11, 8, .1), (12720, 1, 6, 9, 5, .1), (13050, 1, 6, 11, 9, .1), (13465, -1, 6, 19, 12, .2), (14440, 1, 6, 12, 10, .1), (14800, 1, 6, 19, 11, .2), (18620, 1, 5, 11, 7, .05), (15740, 1, 6, 19, 11, .2), (16240, 1, 6, 10.5, 7, .1), (16880, 1, 6, 19, 11, .2), (17420, 1, 6, 11, 8, .1), (20950, -1, 6, 17, 62, .05), (12330, -1, 6, 13, 12, .1)]
LOVCEN = (42.3992, 18.8184, 520, 1900)


def views(x, y, h, r, e):
    base, out = h, h
    for a, b, way, wide, fall, reach in VIEWS:
        for m in range(a, b + 1, 20):
            ex, ey = W.xy(m); z = W.ele(m); d = np.hypot(x - ex, y - ey); br = (np.degrees(np.arctan2(x - ex, y - ey)) - way + 180) % 360 - 180
            top = z - .9 - np.maximum(0, d - 7) * fall; k = S(wide + 10, wide, np.abs(br)) * S(reach, reach * .8, d) * S(5.5, 9, r) * S(a - 1, a + 25, m + 0.) ** 0
            top = np.maximum(top, np.where(r < 26, e - .6 - np.maximum(0, r - 9) * .5, -1e9)); out = np.minimum(out, base - np.minimum(np.maximum(0, base - top), 9.) * k * S(z + 1, z - 7, base))      # (a shoulder below the eye comes down, by 9 m at most; the mountain itself stays)
    return out


def seats(x, y, h, r):
    for m, sd, a, b, half, up in SEATS:
        cx, cy = W.xy(m); i = W._i(m); fx, fy = W.D[i]; u = (x - cx) * fx + (y - cy) * fy; v = ((x - cx) * fy - (y - cy) * fx) * sd; k = S(half + 9, half, np.abs(u)) * S(a - 4, a, v) * S(b + 9, b, v) * S(5, 8, r); h = h + (W.ele(m) + up - h) * k
    return h


def lovcen(x, y, h):
    cx, cy = W.local(*LOVCEN[:2]); d = np.hypot(x - cx, y - cy); q = np.arctan2(y - cy, x - cx); wob = 1 + .10 * np.sin(q * 3 + 1) + .06 * np.sin(q * 7); t = np.clip(1 - d / (LOVCEN[3] * wob), 0, 1); return h + LOVCEN[2] * t ** 1.45


def shape(la, lo, h):
    x, y = W.local(la, lo); r, _, _, e = W.near(la, lo); return lovcen(x, y, seats(x, y, views(x, y, h, r, e), r))


def far():
    d = json.loads(subprocess.run(['git', 'show', f'{BASE}:{FAR}'], cwd=W.ROOT, capture_output=True, check=True).stdout); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; X, Z = np.meshgrid(q, q)
    x, y = W.local(d['center'][0] - Z / 110540, d['center'][1] + X / (111320 * math.cos(math.radians(d['center'][0])))); d['h'] = base64.b64encode(np.clip(np.round(lovcen(x, y, h) - d['base']), -32768, 32767).astype('<i2').tobytes()).decode(); d['edits'] = [NOTE]; json.dump(d, open(os.path.join(W.ROOT, FAR), 'w'), separators=(',', ':'))


def cuts(h):
    """Where the road is cut into the mountain: runs of road whose land, 12 m out, stands more than 3 m over it (land.json, read by bends.py), none where something has a level seat."""
    out = []
    for sd, name in ((-1, 'left'), (1, 'right')):
        run = None
        for m in range(700, 15300, 10):
            on = min(h(*W.at(m, sd * q)) - W.ele(m) for q in (11, 13)) > 3 and not any(s == sd and abs(m - a) < half + 7 for a, s, _, _, half, _ in SEATS)
            if on and run is None: run = m
            if not on and run is not None: (m - run >= 40) and out.append([run, m, name]); run = None
    return out


if __name__ == '__main__':
    from amalfi.ground import sampler
    p = os.path.join(W.ROOT, GRID); open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{GRID}'], cwd=W.ROOT, capture_output=True, check=True).stdout); G = Grid(p); G.each(lambda h, la, lo: shape(np.broadcast_to(la, h.shape), np.broadcast_to(lo, h.shape), h)); G.save(NOTE); far(); L = cuts(sampler(G)); json.dump({'cuts': L}, open(os.path.join(W.HERE, 'land.json'), 'w')); print(len(L), 'cuts', sum(b - a for a, b, _ in L), 'm')
