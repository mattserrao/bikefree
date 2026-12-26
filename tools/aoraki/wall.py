"""The wall beside the last kilometres before the village: greywacke in tilted beds, split by gullies, turf on its ledges; in its deepest gully a fall that drops from step to step into a pool. A second rock in models/aoraki/rock.bin.gz (mountain.py calls add), laid before the land's own slope.
Where the water runs is written to tools/aoraki/fall.json (water.py reads it)."""
import json, math, os
import numpy as np
from scipy import ndimage
from aoraki import land, plan, way as W
S = plan.S; M0, M1, FALL = 24470, 25420, 24905; STEP, ROWS = 5., 64
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def n1(shape, cells, seed): n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells, mode='nearest'); return n / (2.2 * n.std())


def add(F):
    m = np.arange(M0, M1 + 1, STEP); n = len(m); p = np.array([plan.xy(*W.at(float(a), 0)) for a in m]); g = np.gradient(ndimage.gaussian_filter1d(p, 14, axis=0, mode='nearest'), axis=0); g /= np.hypot(*g.T)[:, None]; left = np.stack([-g[:, 1], g[:, 0]], 1); base = np.array([W.ele(float(a)) for a in m])
    t = np.arange(120., 760., 4.); T = land.height(p[:, None, 0] + left[:, None, 0] * t, p[:, None, 1] + left[:, None, 1] * t); T = np.maximum.accumulate(T, 1); T = ndimage.gaussian_filter1d(T, 3, axis=0)
    # its height: full in the middle, let down into the slope at both ends
    on = S(M0, M0 + 170, m) * S(M1, M1 - 200, m); wob = n1(n, 9, 5); foot = np.array([np.interp(b + 9, T[i] + np.arange(len(t)) * 1e-4, t) for i, b in enumerate(base)]); foot = ndimage.gaussian_filter1d(foot, 8); high = np.minimum(205 + 26 * wob + 10 * n1(n, 3, 6), T[:, -1] - base - 12); k = np.linspace(0, 1, ROWS); ground = np.array([np.interp(f - 4, t, T[i]) for i, f in enumerate(foot)])
    lev = (np.minimum(ground, base + 9) - 7)[:, None] + (base + high - np.minimum(ground, base + 9) + 7)[:, None] * k; own = np.stack([np.interp(lev[i], T[i] + np.arange(len(t)) * 1e-4, t) for i in range(n)]); steep = foot[:, None] - 14 + 66 * k + 20 * k ** 3; at = own * (1 - on[:, None]) + np.minimum(steep, own) * on[:, None]
    # buttresses and gullies, beds that dip to the north, joints; every bed a face and a ledge
    U = np.repeat(m[:, None], ROWS, 1); s = (n, ROWS); rough = np.random.default_rng(3); but = np.abs(n1(n, 7, 11))[:, None] * 27 * (.55 + .45 * S(1, .3, np.linspace(0, 1, ROWS)))[None, :] + np.abs(n1(n, 2.6, 12))[:, None] * 9; bedy = lev - .13 * (U - M0) + 5 * n1(s, (8, 6), 13) * 2.2; bed = 29.; q = bedy / bed; i0 = np.floor(q); fr = q - i0
    amp = np.interp(i0, np.arange(-20, 60), np.random.default_rng(9).uniform(.25, 1.5, 80)); ledge = 5.0 * amp * (S(.0, .9, fr) - fr * .35) * np.clip(.55 + 1.1 * n1(s, (9, 6), 17), .05, 1.5); joint = 2.6 * n1(s, (1.1, 5), 14) + 1.3 * n1(s, (.7, 1.2), 15); talus = 46 * (np.clip(1 - k / .17, 0, 1) ** 1.25)[None, :] * (1 + .5 * n1(s, (4, 2), 16))
    d = m - FALL - 5 * np.sin(np.linspace(0, 5, ROWS))[None, :].T.mean(); chute = np.exp(-((U - FALL - 5 * np.sin(k * 7)[None, :]) / 13.) ** 2); relief = (but + joint) * S(0, .12, k)[None, :] + talus - ledge * S(.04, .14, k)[None, :]; relief = relief * (1 - .75 * chute) - 15 * chute * S(.02, .12, k)[None, :]
    at = at - relief * (.25 + .75 * on[:, None]) - 4; at = at + 3.0 * np.floor(k * 7 + .3)[None, :] * chute * .7; at = np.minimum(at, own - 4 * S(0, .06, k)[None, :] - 3 * on[:, None])      # (the fall's steps; nowhere behind the land)
    PX, PY = p[:, None, 0] + left[:, None, 0] * at, p[:, None, 1] + left[:, None, 1] * at; mid = n // 2; ox, oy, oz = PX[mid, 0], PY[mid, 0], float(base[mid]); run = np.gradient(at, axis=1) / np.maximum(np.gradient(lev, axis=1), .3); flat = S(.55, 1.5, run); a, b = n1(s, (5, 4), 21), n1(s, (1.4, 1.2), 22); one = np.ones((*s, 3)); mx = lambda A, B, w: A + (B - A) * np.clip(w, 0, 1)[..., None]
    C = mx(one * rgb('#5b5a55'), rgb('#8b887e'), .5 + .8 * a); C = mx(C, rgb('#7b6f5c'), np.clip(n1(s, (9, 7), 23) * 1.2, 0, 1) * .55); C = C * (.90 + .16 * b)[..., None]; C = C * (.60 + .40 * S(0, .22, fr))[..., None]; C = C * (1 - .42 * S(.25, .9, np.maximum(0, -relief / 14)))[..., None]; streak = S(.35, .9, n1(s, (1.0, 14), 24)); C = mx(C, rgb('#34332f'), streak * .5); C = mx(C, rgb('#2c2d2a'), S(.12, .75, chute) * .75)
    turf = np.clip(flat * 1.0 + S(.90, .98, k)[None, :] * .8 + S(.16, .02, k)[None, :] * 1.2, 0, 1) * (1 - S(.3, .8, chute)); C = mx(C, mx(one * rgb('#6d6c3c'), rgb('#8d8450'), .5 + b), turf * .85)
    V = np.stack([PX - ox, lev - oz, -(PY - oy)], -1)
    # over its rim and back into the slope behind
    back = np.stack([left[:, 0], np.zeros(n), -left[:, 1]], 1); rim = [V[:, -1] + back * 9 + [0, 3, 0], V[:, -1] + back * 60 + [0, 5, 0], V[:, -1] + back * 190 + [0, -40, 0]]; V = np.concatenate([V] + [r[:, None] for r in rim], 1); C = np.concatenate([C] + [np.repeat(rgb('#7d7a48')[None, None], n, 0)] * 3, 1)
    r = F.rock('wall_crag', ox, oy, oz); F.level(r, V.reshape(-1, 3), C.reshape(-1, 3), grid=V.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [3, 3]}]
    i = int(np.argmin(np.abs(m - FALL))); top = int(ROWS * .97); L = [[float(at[i, top] - at[i, j]) + 2.6, float(lev[i, j])] for j in range(top, 2, -2)]; la, lo = plan.ll(PX[i, top], PY[i, top]); out = -left[i]
    json.dump({'at': [round(float(la), 6), round(float(lo), 6)], 'bearing': round(math.degrees(math.atan2(out[0], out[1])) % 360, 1), 'line': [[round(x, 1), round(y, 1)] for x, y in L]}, open(os.path.join(plan.ROOT, 'tools/aoraki/fall.json'), 'w')); print('wall', V.shape, 'high', round(float(high.max())))
