#!/usr/bin/env python3
"""[santorini treatment, 25 Dec 2026] The land shaped by hand (the owner's choice: the caldera's edge beside the road). In life the road runs 300 to 900 m behind the rim; here the cliff begins 26 to 60 m from it between km 5 and 12.6, at km 14.2 to 14.7 and along
Oia, so the towns hang over the water. West of the finish the hill that hid the sunset is gone: Oia steps down to a cliff, the sea behind it. Walls of red lava stand on both sides of the road between km 15.6 and 17.3.
Always starts from the grid as built (git: BASE), so it can be run again:   python3 tools/santorini/ground.py && python3 tools/greece_scenes.py santorini"""
import json, math, os, subprocess, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from amalfi.ground import sampler
from santorini import way as W
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); BASE = 'b87516c'; GRID = 'routes/scenes/santorini-terrain.grid.bin.gz'
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
noise = lambda x, y, w, seed=0: np.sin(x / w + seed + 1.7 * np.sin(y / w * .7 + seed * 2)) * .5 + np.sin(y / w * 1.3 + 2 * np.sin(x / w * .6 + seed)) * .5
LA0, LO0 = 36.42389, 25.42
def xy(la, lo): return (np.asarray(lo) - LO0) * W.KX, (np.asarray(la) - LA0) * W.R
def ll(x, y): return LA0 + y / W.R, LO0 + x / W.KX

# the rim on the left: metre, how far from the road's middle the shelf ends; how fast the shelf falls to it (m per m)
RIM = [(4940, 900, .10), (5120, 70, .12), (5400, 40, .16), (7100, 40, .18), (7450, 58, .34), (9400, 58, .34), (10300, 58, .34), (11600, 56, .34), (11880, 30, .20), (12660, 28, .20), (12780, 420, .1)]
RIM2 = [(14060, 420, .1), (14200, 34, .18), (14660, 34, .18), (14800, 420, .1)]
RIM3 = [(17560, 420, .1), (17760, 48, .26), (18500, 56, .34), (19120, 60, .38), (19290, 96, .43), (19580, 96, .43)]
TOWNS = [(7400, 11700), (18300, 19600)]      # there the first 40 m below the rim are gentle enough for houses
OIA_OUT, OIA_FALL = 96, .43      # round the finish: how far the town goes out, how it falls
E_, F_ = np.array(xy(*W.at(W.END))), np.array(xy(*W.at(19330)))
MILLS = [(E_, 262, 74, 9, -5.5), (E_, 292, 92, 8, -8.5), (F_, 289, 118, 8, -7)]      # level knolls for the windmills: from where, bearing, metres, how wide, how high against the road
# red walls on the right (the hill is on the left already): from, to, how high
GORGE = [(15600, 16010, 11), (16500, 17330, 13)]
# level ground: from, to, side, nearest and farthest from the road's middle, how high over the road
BENCHES = [(4560, 4640, 1, 8, 34, -.2), (6370, 6470, 1, 8, 34, -.2), (6000, 6040, -1, 8, 26, -.2), (16180, 16260, -1, 8, 24, .1)]


PITS = [(5440, 6040, 1, 2.3)]      # the buried city: from, to, side, how deep its floor


def original(): p = '/dev/shm/santorini-before.gz'; open(p, 'wb').write(subprocess.run(['git', 'show', f'{BASE}:{GRID}'], cwd=ROOT, capture_output=True, check=True).stdout); G = Grid(p); os.remove(p); return G
def tab(T, m, i): return np.interp(m, [q[0] for q in T], [q[i] for q in T])


class Rim:
    """The new caldera, once on a raster of 6 m: how far inside it (over the water) or behind it (on land) every place lies."""
    ST, X0, X1, Y0, Y1 = 6., -5400., 3000., -4700., 5300.
    def __init__(s, h):
        X, Y = np.meshgrid(np.arange(s.X0, s.X1, s.ST), np.arange(s.Y0, s.Y1, s.ST)); la, lo = ll(X, Y); r, m, side, _ = W.near(la, lo); r, m, side = (q.reshape(X.shape) for q in (r, m, side)); s.h0 = np.vectorize(h)(la[::4, ::4], lo[::4, ::4])
        h0 = ndimage.zoom(s.h0, 4, order=1)[:X.shape[0], :X.shape[1]]; h0 = np.pad(h0, [(0, X.shape[0] - h0.shape[0]), (0, X.shape[1] - h0.shape[1])], mode='edge'); wob = 5 * noise(X, Y, 34, 1) + 3 * noise(X, Y, 15, 4)
        cut = np.zeros(X.shape, bool)
        for T in (RIM, RIM2, RIM3): cut |= (side < 0) & (m >= T[0][0]) & (m <= T[-1][0]) & (r > tab(T, m, 1) + wob) & (r < 1250)
        cut |= (m > 500) & (m < 2350) & (r > 74 + wob) & (Y > -3800) & (r < 800)      # (the thin fin of old cliff beside the first hairpin)
        end = m > 19290; bf = np.degrees(np.arctan2(X - F_[0], Y - F_[1])) % 360; cut = np.where(end, (r > OIA_OUT + wob * 1.5) & ((side < 0) | (bf < 318 + 9 * noise(X, Y, 90, 3) + 5 * noise(X, Y, 37, 1)) & (bf > 90) & (r < 1500)), cut)
        sea = h0 < .5; lab, n = ndimage.label(cut | sea); cal = lab[int((0 - s.Y0) / s.ST), int((-2500 - s.X0) / s.ST)]; C = lab == cal; C = ndimage.gaussian_filter(C.astype(float), 1.6) > .5
        near = ndimage.binary_dilation(cut & (lab == cal), iterations=3); s.D = np.where(C, ndimage.distance_transform_edt(C), -ndimage.distance_transform_edt(~C)) * s.ST; s.on = ndimage.gaussian_filter((ndimage.distance_transform_edt(~near) * s.ST < 30).astype(float), 2)
        s.m = m      # (cells of the old sea keep their floor)
    def at(s, x, y, A): return ndimage.map_coordinates(A, [(np.asarray(y) - s.Y0) / s.ST, (np.asarray(x) - s.X0) / s.ST], order=1, mode='nearest')


def shape(h0, la, lo, Q):
    shp = np.shape(h0); h = np.array(h0, float).ravel(); la, lo = np.broadcast_to(la, shp).ravel(), np.broadcast_to(lo, shp).ravel(); r, m, side, road = W.near(la, lo); x, y = xy(la, lo); D, on = Q.at(x, y, Q.D), Q.at(x, y, Q.on)
    # the shelf between the road and the rim
    fall = np.zeros(len(h)); rim = np.full(len(h), 1e4)
    for T in (RIM, RIM2, RIM3): k = (m >= T[0][0]) & (m <= T[-1][0]) & (side < 0); fall = np.where(k, tab(T, m, 2), fall); rim = np.where(k, tab(T, m, 1), rim)
    w = S(300, 90, rim) * (side < 0); shelf = road - .6 - fall * np.maximum(r - 8, 0); lower = np.minimum(h, shelf); h = np.where(r < 420, h + (lower - h) * w, h)
    # Oia round the finish: down in steps on every side that looks at the sea
    bf = np.degrees(np.arctan2(x - F_[0], y - F_[1])) % 360; o = S(19250, 19330, m) * np.where(side < 0, 1, S(326, 306, bf) * (bf > 90)); h = np.where(r < 900, h + (np.minimum(h, road - .6 - OIA_FALL * np.maximum(r - 12, 0)) - h) * o, h)
    # the cliff
    town = np.max([S(a - 60, a + 60, m) * S(b + 60, b - 60, m) for a, b in TOWNS], 0); edge = road - .6 - np.where(o > .5, OIA_FALL * (OIA_OUT - 12), fall * np.maximum(np.minimum(rim, 60) - 8, 0)); st = 1.55 + .45 * noise(x, y, 41, 3) + .25 * noise(x, y, 17, 5); d = np.maximum(D + (9 * noise(x, y, 47, 2) + 5 * noise(x, y, 21, 6)) * S(4, 40, D), 0)
    face = edge - town * .75 * np.minimum(d, 34) - (1 - town) * st * np.minimum(d, 34) - st * np.maximum(d - 34, 0); foot = -5 + 6 * np.clip(noise(x, y, 23, 8), 0, 1) ** 2 * S(190, 130, d) - np.minimum(.12 * np.maximum(d - 150, 0), 26); face = np.maximum(face, foot)
    c = on * S(-9, 1, D) * (D > -9) + (D > 60) * (on < .5) * 0; old_sea = h0.ravel() < .3; h = np.where(old_sea, np.minimum(h, 0) - np.minimum(6, 6 * c), h + (np.minimum(h, face) - h) * np.clip(c, 0, 1))
    # knolls for the windmills
    for p, b, dist, wide, dy in MILLS: cx, cy = p[0] + math.sin(math.radians(b)) * dist, p[1] + math.cos(math.radians(b)) * dist; d_ = np.hypot(x - cx, y - cy); top = W.ele(W.END) + dy; n = d_ < 70; h = np.where(n & (r > 9), np.maximum(h, top - np.maximum(d_ - wide, 0) * .62), h)
    # uphill of the climb and in the gorge the slope is cut back, so that a wall of lava stands before it (wall.py)
    for a, b in ((540, 3300), (12900, 13960), (14740, 15100), (15440, 16000), (16270, 17340)): k = S(a - 5, a + 30, m) * S(b + 5, b - 30, m) * (h > road + .3); cut = road - .4 + 1.25 * np.maximum(r - 9, 0); h = np.where(r < 40, h + (np.minimum(h, cut) - h) * k * S(30, 19, r), h)
    # under the towns' pavements the land lies lower, so that none of it comes through
    for a, b, out in ((3600, 3820, 15), (7390, 11720, 15), (17750, 18660, 15), (15660, 15980, 9.5), (16550, 17310, 9.5)): k = S(a - 10, a + 10, m) * S(b + 10, b - 10, m) * (r < out); h = np.where(k > 0, h + (np.minimum(h, road - 1.3) - h) * k, h)
    # the red walls
    for a, b, H in GORGE: k = S(a - 6, a + 46, m) * S(b + 6, b - 46, m) * (side > 0); up = road + H * (1 + .22 * noise(x, y, 37, 2)) * S(9.5, 18, r) - .55 * np.maximum(r - 36, 0); h = np.where((k > 0) & (r < 80), h + (np.maximum(h, up) - h) * k * S(80, 60, r), h)
    for a, b, sd, r0, r1, dy in BENCHES: k = S(a - 14, a + 2, m) * S(b + 14, b - 2, m) * S(r0 - 3, r0, r) * S(r1 + 16, r1, r) * (side == sd); h = h + (road + dy - h) * k
    # the buried city's pit, a scarp of ash behind it
    for a, b, sd, deep in PITS: k = S(a - 1, a + 4, m) * S(b + 1, b - 4, m) * (side == sd) * S(6.9, 7.6, r) * S(130, 70, r); to = road - (deep + .9) * S(7.2, 9, r) + np.where(r > 36, (deep + .9 + 5.7) * S(39.5, 47, r), 0); h = h + (np.where(r < 50, to, np.maximum(h, to)) - h) * k
    return h.reshape(shp)


def main():
    G = original(); h = sampler(G); Q = Rim(h); G.each(lambda a, la, lo: shape(a, la, lo, Q)); G.path = os.path.join(ROOT, GRID); G.save('tools/santorini/ground.py'); new = sampler(G)
    json.dump({n: [[round(new(*W.at(m, q * r)) - W.ele(m), 1) for r in (6.5, 9, 13, 20, 28, 40, 55, 70, 90)] for m in range(0, W.END + 1, 10)] for n, q in (('left', -1), ('right', 1))}, open(os.path.join(HERE, 'land.json'), 'w'), separators=(',', ':'))

    x0, y0 = E_[0] - 220, E_[1] - 200; json.dump({'x0': round(x0, 1), 'y0': round(y0, 1), 'h': [[round(new(*ll(x0 + i * 5, y0 + j * 5)), 1) for i in range(100)] for j in range(100)]}, open(os.path.join(HERE, 'oia.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
