#!/usr/bin/env python3
"""[monaco 3, 2 Jan 2027] The Rock under the palace: a true cliff of pale limestone in long level beds, buttresses and gullies, green on its ledges, laid before the land's own slope from its west end round the harbour side to the sea; and the ramparts along its rim (ways.py lays those: RIM).
Local axes: x east, y up, z south, metres; every piece's zero is the sea.      cd tools; python3 -m monaco.rock      -> models/monaco/rock.bin.gz (the scene's sculptedRock)"""
import math, os
import numpy as np
from scipy import ndimage
from shapely.geometry import LineString
from paine.ground import noise
import vik.rock_kit as V
from . import land, plan, rd
OUT = os.path.join(plan.ROOT, 'models/monaco/rock.bin.gz'); TOP = land.ROCKTOP; ST = lambda a, b, x: land.smooth(a, b, np.asarray(x, float)) if b > a else 1 - land.smooth(b, a, np.asarray(x, float))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); mix = lambda a, b, k: a + (b - a) * np.asarray(k)[..., None]
PALE, SAND, GREY, SHADE, RUST, GREEN, GREEN2 = map(rgb, ('#f2eadb', '#e6d9bf', '#cfc8ba', '#a39c8d', '#cfa67c', '#5f7a34', '#84994a'))
EDGE = [(-488, -640), (-488, -560), (-462, -507), (-395, -497), (-300, -492), (-200, -500), (-60, -478), (60, -452), (150, -440), (215, -470), (235, -560), (150, -660), (60, -690)]


def rim(step=4.0, soft=9.0):
    """the foot of the cliff at even steps, and the way into the hill there"""
    ln = LineString(EDGE); n = int(ln.length / step); P = np.array([ln.interpolate(i * step).coords[0] for i in range(n + 1)]); P = np.c_[ndimage.gaussian_filter1d(P[:, 0], soft / step, mode='nearest'), ndimage.gaussian_filter1d(P[:, 1], soft / step, mode='nearest')]
    u = np.gradient(P, axis=0); u /= np.hypot(*u.T)[:, None]; return P, np.c_[u[:, 1], -u[:, 0]], np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
def back(u):      # how far behind its foot the rim stands: buttresses and bays
    return 9.5 + 3.2 * noise(u, u * 0, 120, 41) + 2.4 * noise(u, u * 0, 47, 42)
def crest(u): return TOP + 1.2 * noise(u, u * 0, 90, 43)


class File(V.File):
    def rock(s, name, x, y): la, lo = plan.ll(x, y); s.rocks.append({'name': name, 'at': [round(float(la), 7), round(float(lo), 7)], 'y': 0.0, 'levels': []}); return s.rocks[-1]


def cliff(F, step=3.0, piece=46):
    P, N, u = rim(step); n = len(P); foot = np.array([min(4.5, land.ground(*(p - q * 5))) for p, q in zip(P, N)]); foot = ndimage.gaussian_filter1d(np.minimum(foot, 4), 3) - 2.2; top = crest(u); B = back(u)
    # beds: a hard one stands out over a soft one, each with its own run of joints
    R = np.random.default_rng(12); T = [-6.]
    while T[-1] < 70: T.append(T[-1] + (R.choice([6.5, 9, 13, 16]) * R.uniform(.9, 1.1) if len(T) % 2 else R.uniform(1.2, 2.0)))
    T = np.array(T); K = []
    for a, b, hard in ((T[i], T[i + 1], i % 2 == 0) for i in range(len(T) - 1)): K += [(a + .12 * min(1.5, b - a), hard, 0), ((a + b) / 2, hard, .5), (b - .12 * min(1.5, b - a), hard, 1)] if hard else [(a + .25 * (b - a), hard, .5), (b - .25 * (b - a), hard, .6)]
    lv = np.array([k[0] for k in K]); hard = np.array([k[1] for k in K]); fr = np.array([k[2] for k in K]); keep = (lv > -3) & (lv < TOP - 2.5); lv, hard, fr = lv[keep], hard[keep], fr[keep]; lv = np.r_[-4, lv, TOP - 1.2, TOP]; hard = np.r_[1, hard, 1, 1].astype(bool); fr = np.r_[.5, fr, .8, 1]; m = len(lv)
    U = np.repeat(u[:, None], m, 1); base = np.repeat(lv[None], n, 0); dip = 2.0 * noise(u, u * 0, 260, 44)[:, None] * ST(0, 20, base) * ST(TOP, TOP - 14, base); Y = base + dip; Y = foot[:, None] + (Y + 4) * ((top - foot) / (TOP + 4))[:, None]; k = np.clip((Y - foot[:, None]) / (top - foot)[:, None], 0, 1)
    bed = np.cumsum(np.r_[0, np.diff(hard.astype(int)) != 0]); own = noise(U, bed[None] * 97., 38, 45) * 1.9 + noise(U, bed[None] * 31., 15, 46) * 1.0; deep = B[:, None] * k ** 1.15      # (leans back a little, more towards its head)
    gully = ST(.30, .05, np.abs(noise(u, u * 0, 64, 47)))[:, None] * ST(0, .25, k) * 3.4; out = np.where(hard, .9 + own, -.9 + .4 * own) - gully + 1.1 * noise(U, Y, 9, 48); d = deep - out; d[:, -1] = B + .8; d[:, -2] = B - .4; d[:, 0] = np.minimum(d[:, 0], -1.0); talus = ST(.14, 0, k) * (2.2 + 2 * noise(u, u * 0, 26, 49))[:, None]; d = d - talus
    X = P[:, 0][:, None] + N[:, 0][:, None] * d; Z = P[:, 1][:, None] + N[:, 1][:, None] * d
    a, b, c = noise(U, Y * 2.2, 70, 51), noise(U, Y * 3, 14, 52), noise(U, Y * .12, 11, 53); C = mix(PALE, SAND, np.clip(.45 + .8 * a, 0, 1)); C = mix(C, GREY, np.clip(.25 + .9 * b, 0, 1) * .55); C = np.where(hard[None, :, None], C, mix(C, SHADE, np.full(C.shape[:2], .40))); C = mix(C, RUST, ST(.16, .40, c) * .22); C = mix(C, SHADE, np.clip(gully / 3.4, 0, 1) * .5)
    g = ST(.08, .30, noise(U, Y * 1.4, 33, 54) + .02) * np.where(hard & (fr >= .99), 1., np.where(hard, .0, .5))[None]; g = np.maximum(g, ST(.12, .02, k) * ST(-.1, .2, a) * .9); C = mix(C, mix(GREEN, GREEN2, np.clip(.5 + b, 0, 1)), np.clip(g, 0, 1) * .9)
    C = np.minimum(C * 1.12, 252)
    for i0 in range(0, n - 1, piece):
        i1 = min(n - 1, i0 + piece); mid = (i0 + i1) // 2; ox, oy = P[mid]; r = F.rock(f'rocher{i0 // piece}_vrachoskarst', ox, oy); I = range(i0, i1 + 1); W = np.stack([X[i0:i1 + 1] - ox, Y[i0:i1 + 1], -(Z[i0:i1 + 1] - oy)], -1)
        r1, r2 = (W[:, -1] + np.stack([N[i0:i1 + 1, 0] * e, np.full(len(W), h), -N[i0:i1 + 1, 1] * e], -1) for e, h in ((6, .2), (20, -2.6))); W = np.concatenate([W, r1[:, None], r2[:, None]], 1); c = np.concatenate([C[i0:i1 + 1], np.repeat(GREEN2[None, None], len(W), 0), np.repeat(GREEN2[None, None], len(W), 0)], 1)
        W, c = W[::-1], c[::-1]      # (so that its faces look out)
        F.level(r, W.reshape(-1, 3), c.reshape(-1, 3), grid=W.shape[:2]); r['levels'] += [{'thin': [2, 1]}, {'thin': [4, 2]}]
    print('  cliff', n, 'by', m, 'corners', round(u[-1]), 'm')


if __name__ == '__main__': F = File(); cliff(F); F.save(OUT)
