#!/usr/bin/env python3
"""The colours of the land, painted by hand over the shaped ground: rust-brown needles under the old pines, black ash in the burnt forest, red cinder on the high edge; in the crater black and brown rivers of lava that come down from the volcano and cross the road, the pale dry lake of Ucanca,
the blue-green rock of Los Azulejos, golden pumice at the volcano's foot; the volcano itself tan and rust with black streams down its flanks and a pale cap. Two pictures in one file (js/world/toolbox/materials/land-paint.js): the colour; how much of it (red), young lava (green).
Run after ground.py:   python3 tools/teide/paint.py      → textures/land/teide.webp"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from teide import land, way
from teide.land import S, TOP, VIEJO, noise
OUT = os.path.join(way.ROOT, 'textures/land/teide.webp'); BOX = [28.2900, 28.1500, -16.7050, -16.6000]; W, H = 1030, 1550      # (north, south, west, east)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
fbm = lambda x, z, s, k: noise(x, z, s, k) * .55 + noise(x + s * .37, z, s * .43, k + 200) * .29 + noise(x, z + s * .21, s * .19, k + 300) * .16
# the rivers of lava: where each leaves the volcano (compass degrees from its top, metres out), where it crosses the road (metre of the ride), how wide there, its colour
RIVERS = [(200, 1500, 15420, 330, 'black'), (190, 1900, 16330, 420, 'black'), (180, 1700, 17120, 300, 'brown'), (172, 1400, 17780, 330, 'black'), (150, 1700, 22620, 190, 'black'), (128, 1500, 23560, 150, 'brown')]
# streams that stop on the volcano's flank: compass degrees, metres out where they begin and end, half their width there, colour
STREAMS = [(209, 620, 2300, 62, 'black'), (165, 520, 1500, 34, 'black'), (138, 700, 2250, 60, 'black'), (108, 800, 2200, 60, 'brown'), (231, 1000, 2400, 70, 'brown')]
TONE = {'black': ('#1b1819', '#2b2627'), 'brown': ('#4d3023', '#64402d')}


def river(q, n=60):
    """one river's middle line and half its width: from high on the flank to 260 m past the road, in slow bends        [(x, z, half)]"""
    deg, out, m, wide, _ = q; a = math.radians(deg); up = .30 + .22 * (int(deg) % 3); p0 = np.array([TOP[0] + math.sin(a) * out * up, TOP[1] - math.cos(a) * out * up]); p1 = np.array([TOP[0] + math.sin(a) * out, TOP[1] - math.cos(a) * out]); p2 = np.array(way.plan(m)); d = p2 - p1; L = np.hypot(*d); p3 = p2 + d / L * 260; t = np.linspace(0, 1, n)[:, None]
    P = np.r_[p0 + (p1 - p0) * np.linspace(0, 1, 14)[:-1, None], p1 + (p2 - p1) * t, p2 + (p3 - p2) * np.linspace(0, 1, 8)[1:, None]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; side = np.array([-d[1], d[0]]) / L; bend = 120 * np.sin(s / 520 + deg) * S(0, 700, s) * S(0, 900, s[-1] - 260 - s); P = P + side * bend[:, None]
    return np.c_[P, np.interp(s, [0, 900, s[-1] - 700, s[-1] - 260, s[-1]], [10, 52, wide * .42, wide * .5, wide * .36]) * (1 + .38 * np.sin(s / 210 + deg) * S(0, 300, s) * S(0, 700, s[-1] - s))]


def stream(q):
    deg, r0, r1, w, _ = q; r = np.linspace(r0, r1, 40); a = np.radians(deg + 5 * np.sin(r / 260 + deg) * S(r0, r1, r) + 2.4 * np.sin(r / 97 + 2 * deg)); return np.c_[TOP[0] + np.sin(a) * r, TOP[1] - np.cos(a) * r, w * (.18 + .82 * S(r0, r0 + .7 * (r1 - r0), r)) * (.75 + .35 * np.sin(r / 140 + 3 * deg)) * (1 - .5 * S(r1 - 160, r1, r))]


def main():
    lo, la = np.meshgrid(BOX[2] + (np.arange(W) + .5) / W * (BOX[3] - BOX[2]), BOX[0] - (np.arange(H) + .5) / H * (BOX[0] - BOX[1])); x, z = way.xz(la, lo); G = Grid(os.path.join(way.ROOT, 'routes/scenes/teide-terrain.grid.bin.gz')); q = G.H; c = G.coarse
    h = ndimage.map_coordinates(c, [(q['north'] - la) / (q['north'] - q['south']) * (c.shape[0] - 1), (lo - q['west']) / (q['east'] - q['west']) * (c.shape[1] - 1)], order=1); cell = (BOX[3] - BOX[2]) * way.KX / W; gz, gx = np.gradient(ndimage.gaussian_filter(h, 1.2), cell); slope = np.hypot(gx, gz)
    r, m, side, y = way.near(x, z); mix = lambda A, B, k: A + (np.asarray(B) - A) * np.clip(k, 0, 1)[..., None]; one = np.ones(h.shape + (3,)); a, b, d_ = fbm(x, z, 420, 61), fbm(x, z, 130, 62), fbm(x, z, 46, 63); L = np.zeros(h.shape); wob = 90 * a + 40 * b
    band = lambda p, q_, e=140: S(p - e, p + e, m + wob) * (1 - S(q_ - e, q_ + e, m + wob))
    # the forest: needles, ash, cinder
    C = mix(one * rgb('#6b4a34'), rgb('#84583a'), S(-.05, .25, b)); C = mix(C, rgb('#4d3a2e'), S(.05, .3, a)); C = mix(C, rgb('#8d7354'), (1 - S(500, 1000, m)) * .8)
    k = band(5350, 8300); C = mix(C, mix(mix(one * rgb('#26211f'), rgb('#3a3230'), S(-.1, .25, b)), rgb('#5b5450'), S(.12, .34, d_ + .4 * b) * .5), k)
    k = band(8300, 11800); C = mix(C, mix(mix(one * rgb('#74463a'), rgb('#8a5a48'), S(-.05, .25, b)), rgb('#463733'), S(.06, .30, a + .3 * d_)), k)
    # (three grounds one after another up there: bright red cinder, a carpet of fallen needles, black sand)
    for p, q_, c0, c1 in ((8900, 9650, '#7c3f30', '#955040'), (9950, 10700, '#7c583a', '#926c46'), (10980, 11650, '#2c2524', '#453936')): C = mix(C, mix(one * rgb(c0), rgb(c1), S(-.12, .22, b + .4 * d_)), band(p, q_, 70) * .92)
    k = band(11800, 14450); C = mix(C, mix(mix(one * rgb('#8b6848'), rgb('#a27f58'), S(-.05, .25, b)), rgb('#6e4a3c'), S(.10, .30, a)), k); crater = S(14350, 14520, m)
    # the crater: tan ground, its walls in beds of ochre, rust, grey and violet
    floor = mix(mix(one * rgb('#7d654d'), rgb('#94785a'), S(-.05, .25, b)), rgb('#5d4a3e'), S(.05, .30, a)); C = mix(C, floor, crater); beds = .5 + .5 * np.sin(h / 17 + 2.6 * noise(x, z, 260, 38)); two = .5 + .5 * np.sin(h / 47 + 3.1 * noise(x, z, 420, 39)); wall = S(.34, .62, slope) * crater
    C = mix(C, mix(mix(one * rgb('#8a5a40'), rgb('#b08a5e'), beds * .85), rgb('#645058'), S(.6, .95, two) * .8), wall * .9)
    k = S(14270, 14310, m) * (1 - S(14630, 14690, m)) * S(75, 45, r); C = mix(C, mix(one * rgb('#352c29'), rgb('#4a3d37'), S(-.1, .3, d_)), k)      # (the cleft: dark sand between its columns)
    # Llano de Ucanca: the dry lake
    k = S(18290, 18560, m) * (1 - S(20080, 20330, m)) * (side < 0) * S(9, 26, r + 14 * b) * (1 - S(560, 880, r + 160 * a)); C = mix(C, mix(one * rgb('#cdb78c'), rgb('#b99f74'), S(-.02, .3, b + .4 * d_)), k)
    # Los Azulejos: copper-green rock beside the bend
    k = S(20560, 20640, m) * (1 - S(20790, 20880, m)) * S(5, 10, r) * (1 - S(120, 210, r + 40 * b)); C = mix(C, mix(mix(one * rgb('#5f9088'), rgb('#86a48e'), beds), rgb('#c0995c'), S(.08, .24, b)), k * .95)
    # pumice, blown down from the volcano's eastern side
    k = S(22050, 22700, m) * S(1500, 700, r); C = mix(C, mix(one * rgb('#b8986a'), rgb('#9d7c55'), S(-.05, .28, b)), k * .9)
    # the volcano: rust and tan flanks, streaked where the ash runs down, a pale cap
    dx, dz = x - TOP[0], z - TOP[1]; R = np.hypot(dx, dz); an = np.arctan2(dx, -dz); st = noise(an * 640 / np.pi, R / 26., 26, 41) * .6 + noise(an * 640 / np.pi, R / 15., 9, 42) * .4; own = 1 - S(2500, 3300, R + 260 * a)
    V = mix(one * rgb('#80634e'), rgb('#a08567'), S(-.2, .3, st)); V = mix(V, rgb('#664a3e'), S(.10, .40, a + .5 * st) * .8); V = mix(V, rgb('#b2966f'), S(1600, 800, R + 330 * st)); V = mix(V, rgb('#dccaa8'), S(720, 430, R + 210 * st)); C = mix(C, V, own * S(24, 90, r))
    v = np.hypot(x - VIEJO[0], z - VIEJO[1]); C = mix(C, mix(one * rgb('#6e4a3a'), rgb('#8a5c42'), S(-.1, .3, b)), (1 - S(700, 1300, v + 200 * a)) * S(1500, 2300, R))
    # its rivers of lava
    from scipy.spatial import cKDTree
    for i, Q in enumerate(RIVERS + STREAMS):
        P = river(Q) if len(Q) == 5 and Q in RIVERS else stream(Q); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.arange(0, s[-1], 6.); P = np.c_[[np.interp(u, s, P[:, k]) for k in range(3)]].T; dd, j = cKDTree(P[:, :2]).query(np.c_[x.ravel(), z.ravel()]); dd = dd.reshape(h.shape); half = P[j, 2].reshape(h.shape); t = S(1.12, .80, dd / half + .55 * b + .35 * d_) * (1 - .55 * S(1900, 1100, R) * S(-.05, .22, b + .6 * d_)); A, B = TONE[Q[4]]
        body = mix(one * rgb(A), rgb(B), S(-.1, .25, d_)); body = mix(body, rgb(B) * 1.25, S(.86, .98, dd / half) * .5); C = mix(C, body, t); L = np.maximum(L, t * S(3000, 3600, R) * S(7, 13, r))
    # what beats the paths: the edge of the road stays its own; streaks and grain
    C = mix(C, rgb('#5d4b40'), S(15, 4.5, r) * .72 * S(560, 800, m))      # (towards the road the ground takes the tone of its gravel: no pale torn edge)
    grey = C @ np.array([.30, .59, .11]); C = grey[..., None] + (C - grey[..., None]) * .74
    C *= (1 + .13 * d_ + .09 * noise(x, z, 23, 66))[..., None]
    A = 1. * S(30, 120, np.minimum(np.minimum(np.abs(la - BOX[0]), np.abs(la - BOX[1])) * way.K, np.minimum(np.abs(lo - BOX[2]), np.abs(lo - BOX[3])) * way.KX)); A *= S(520, 760, m) * .55 + .45
    P = np.zeros((H * 2, W, 3), np.uint8); P[:H] = np.clip(C, 0, 255); P[H:, :, 0] = np.clip(A, 0, 1) * 255; P[H:, :, 1] = np.clip(L * S(.5, .3, slope), 0, 1) * 255; os.makedirs(os.path.dirname(OUT), exist_ok=True); Image.fromarray(P).save(OUT, quality=84, method=6); print(OUT, os.path.getsize(OUT) // 1024, 'KB', BOX)


if __name__ == '__main__': main()
