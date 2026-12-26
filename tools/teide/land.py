"""The land of Teide as it is shaped by hand on top of the survey [teide treatment, 26 Dec 2026]: the volcano steeper, larger than life and about a kilometre nearer (the owner's choice), free of its shoulders, so that its top is seen from Boca Tauce to the finish line;
the dark cleft of Boca Tauce, the pale plain of Ucanca, frozen waves of lava beside the road, level ground under the village street, the look-outs, Roque Cinchado and the square at the finish.
shape(h, x, z): new heights; x and z are metres east and south in the plan of way.py. ground.py writes it into the ground and the far land; paint.py, rock.py and crater.py read the same numbers."""
import numpy as np
from teide import way
S = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))
END = way.END
# the volcano: its top, height, where its foot begins to run out; steepness (rise over run) at the top and at that foot
TOP = way.xz(28.2655, -16.6445); HIGH, FOOT, STEEP, EASY = 3800., 2350., 1.0, .24
OLD = way.xz(28.2724, -16.6425)
VENT = 62.      # half the width of the bowl at its top
VIEJO = (*way.xz(28.2600, -16.6705), 2790., .50)      # the old side cone to the left of it: x, z, top, steepness
# the cleft: from, to; how far from the road's middle its walls stand, how high
CLEFT = (14336, 14596); WALL = 14.5
def wall_high(m): return 17.5 * S(CLEFT[0] - 34, CLEFT[0] + 40, m) * (1 - S(CLEFT[1] - 26, CLEFT[1] + 14, m)) + 1.6 * np.sin(np.asarray(m, float) / 17.)
CINCHADO = (21452, -43.)      # metre of the ride, metres right of the road (minus: left)
# level ground beside the road: from, to, how far out on the left and on the right
BENCH = [(0, 470, 26, 44), (1150, 1214, 7, 27), (3268, 3322, 24, 8), (4950, 5030, 25, 8), (6860, 6910, 7, 22), (8560, 8660, 23, 7), (10770, 10830, 18, 7), (14960, 15010, 8, 20), (12380, 12430, 8, 18), (9056, 9098, 5, 20), (10172, 10208, 5, 13), (21520, 21640, 12, 30), (24900, END + 60, 40, 46)]


def noise(x, z, L, seed):      # smooth value noise, −1…1, L metres a cell
    r = np.random.default_rng(seed).random((64, 64)) * 2 - 1; u, v = np.asarray(x) / L + 128.3, np.asarray(z) / L + 128.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); q = lambda m, n: r[m % 64, n % 64]
    return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b


def flank(r):
    """how far the volcano has fallen r metres from its middle"""
    r = np.asarray(r, float); inner = STEEP * r - (STEEP - EASY) * r * r / (2 * FOOT); q = np.maximum(r - FOOT, 0); W = 1700.; q1 = np.minimum(q, W)
    return np.where(r < FOOT, inner, (STEEP + EASY) / 2 * FOOT + EASY * q1 - EASY * q1 * q1 / (2 * W))


def volcano(h, x, z, near):
    dx, dz = x - TOP[0], z - TOP[1]; r = np.hypot(dx, dz); a = np.arctan2(dz, dx); q = np.sqrt(r * r + 45. ** 2) - 45.
    # ribs that run straight down: none at the top and at the foot
    rib = noise(a * 640 / np.pi, r / 9., 40, 11) * .65 + noise(a * 640 / np.pi, r / 7., 17, 12) * .35; amp = 24 * S(250, 1000, r) * (1 - S(1900, 2900, r)); cone = HIGH - flank(q) + rib * amp + 5 * noise(x, z, 130, 13) * S(100, 500, r)
    cone = np.where(r < VENT, np.minimum(cone, HIGH - 46 - 20 * (1 - (r / VENT) ** 2)), cone)      # (a small bowl, open to nobody below)
    # the last 230 metres stand a little steeper: the pale cap
    cone = cone + 26 * S(420, 120, r) * S(30, 90, r)
    vx, vz, vh, vs = VIEJO; v = np.hypot(x - vx, z - vz); side = vh - vs * (np.sqrt(v * v + 160. ** 2) - 160.) + 9 * noise(x, z, 170, 14)
    k = 60.; both = np.maximum(cone, side) + k / 4 * np.maximum(0, 1 - np.abs(cone - side) / k) ** 2
    # inside its reach the volcano is all there is; further out the old land stays, but nothing of it may stand higher
    own = 1 - S(2050, 2900, r); cap = both + 420 * S(2500, 4600, r) + 3000 * S(4200, 5400, r); low = np.minimum(h, cap); out = np.maximum(low, both - 60 * S(2400, 3300, r) - 500 * S(3000, 4200, r)); out = out + (both - out) * own; out = out + (h - out) * S(4300, 5400, r)
    old = np.hypot(x - OLD[0], z - OLD[1]); out = np.where((old < 1700) & (r > 500), np.minimum(out, both + 6), out)
    return h + (out - h) * near


def shape(h, x, z, far=False):
    h = np.array(h, float); r, m, side, y = way.near(x, z)
    out = volcano(h, x, z, S(70, 420, r) * S(14000, 14500, m) if not far else S(60, 700, r) * S(13800, 14600, m))
    if far: return out
    s = np.where(side > 0, 1, -1)
    # the finish: what stands between the road and the volcano falls away evenly from its flank to the square
    k = S(24300, 24700, m) * (s < 0) * (1 - S(500, 800, r)); out = np.where(k > 0, out + (np.minimum(out, y + 2 + .30 * np.maximum(0, r - 34) + .00035 * np.maximum(0, r - 34) ** 2) - out) * k, out)
    # Boca Tauce: rock on both sides of the road, its back running out into the hills
    w = wall_high(m); lift = y + w - .5 - .16 * np.maximum(0, r - 30) - .5 * np.maximum(0, r - 62) + 1.5 * noise(x, z, 14, 21); on = S(CLEFT[0] - 60, CLEFT[0] - 10, m) * (1 - S(CLEFT[1] - 6, CLEFT[1] + 30, m)) * S(WALL + 1, WALL + 6, r) * (1 - S(110, 170, r)); out = out + (np.maximum(out, lift) - out) * on
    foot = S(CLEFT[0] - 50, CLEFT[0] - 20, m) * (1 - S(CLEFT[1] + 10, CLEFT[1] + 40, m)) * (1 - S(WALL - 1, WALL + 1.5, r)); out = out + (y - .3 - out) * foot
    # past its mouth nothing stands in the way
    k = S(14590, 14640, m) * (1 - S(15000, 15200, m)) * (1 - S(240, 420, r)) * S(9, 24, r) * (s < 0); out = out + (np.minimum(out, y + .6) - out) * k
    # frozen waves of lava on the crater's floor
    k = S(15080, 15240, m) * (1 - S(18150, 18320, m)) * S(13, 34, r) * (1 - S(380, 640, r)); hump = np.abs(noise(x, z, 46, 22)) ** .7 * 3.4 + np.abs(noise(x, z, 17, 23)) * 1.6 - 1.2; out = out + hump * k * (1 - S(.25, .5, np.abs(out - y) / np.maximum(r, 30)))
    # Llano de Ucanca: a level plain on the volcano's side, a dry lake
    k = S(18330, 18560, m) * (1 - S(20120, 20330, m)) * (s < 0) * S(11, 40, r) * (1 - S(620, 900, r)); flat = y - 1.8 + .35 * noise(x, z, 190, 24); out = out + (np.clip(out, flat - .2, flat + .5) - out) * k
    # level ground under Roque Cinchado
    cx, cz = way.plan(*CINCHADO); d = np.hypot(x - cx, z - cz); base = way.ele(CINCHADO[0]) - .8; k = (1 - S(24, 48, d)) * S(9, 20, r); out = out + (base + .6 * noise(x, z, 12, 25) - out) * k
    for a, b, wl, wr in BENCH:
        on = S(a - 40, a, m) * (1 - S(b, b + 40, m)) if a else 1 - S(b, b + 40, m); wide = np.where(s > 0, wr, wl); c = y - .32; lim = .012 * np.maximum(0, r - 6) + .62 * np.maximum(0, r - wide); flat = np.clip(out, c - lim, c + lim); out = out + (flat - out) * on * (r < 150)
    return out
