"""Skye as the ride sees it, about 14 km from the pass and 8 km from the finish (the owner's choice; 39 km in life): Trotternish with the Old Man of Storr to the north, the Black Cuillin with its notches in the middle, the round Red Hills to the south.
heights() is the land itself (ground.py lays it into the baked ground and, for phones, into the far land); rock_kit.py packs everything higher than FROM as rock with colours() on it."""
import functools, math, os, sys
import numpy as np
from scipy import ndimage
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bealach.plan import SKYE_X, SKYE_Z
CELL, FROM = 20., 130.
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
# crests: (x, z, height, how far its top is level), how steep they fall
CUILLIN = [[(-13900, -2750, 420, 60), (-13980, -2500, 610, 20), (-14030, -2300, 700, 14), (-14050, -2140, 660, 12), (-14080, -1960, 800, 16), (-14060, -1800, 770, 10), (-14100, -1640, 990, 14), (-14080, -1500, 900, 8), (-14120, -1390, 860, 8), (-14100, -1250, 690, 8), (-14060, -1080, 780, 12), (-14090, -940, 900, 14), (-14120, -800, 850, 8), (-14080, -690, 880, 6), (-14060, -560, 830, 6), (-14040, -400, 960, 16), (-14070, -240, 1010, 12), (-14090, -90, 890, 5), (-14060, 30, 945, 6),
            (-14040, 170, 720, 8), (-14060, 330, 790, 10), (-14090, 480, 930, 14), (-14060, 640, 870, 8), (-14030, 760, 760, 8), (-14020, 900, 640, 12), (-14040, 1080, 720, 14), (-14080, 1260, 840, 18), (-14060, 1450, 700, 14), (-14020, 1640, 640, 20), (-13980, 1900, 430, 60)],
           [(-14090, -940, 900, 10), (-13880, -1000, 790, 6), (-13640, -1060, 560, 12), (-13380, -1100, 330, 40)], [(-14080, -1960, 800, 8), (-13840, -2010, 660, 8), (-13560, -2060, 430, 20)], [(-14070, -240, 1010, 10), (-13860, -200, 810, 5), (-13700, -170, 760, 6), (-13500, -120, 520, 12), (-13240, -80, 300, 40)],
           [(-14090, 480, 930, 10), (-13860, 540, 760, 6), (-13620, 590, 560, 10), (-13360, 640, 330, 40)], [(-14080, 1260, 840, 10), (-13860, 1340, 690, 8), (-13600, 1420, 440, 24)], [(-14100, -1640, 990, 8), (-13900, -1560, 760, 5), (-13720, -1520, 600, 10), (-13480, -1500, 380, 30)]]
RED = [(-13500, 2560, 560, 700), (-13750, 3300, 760, 880), (-13350, 4100, 500, 760), (-13900, 4550, 640, 900), (-13500, 5300, 400, 760), (-13900, 5900, 290, 700)]      # rounded cones: (x, z, height, how wide)
STORR = [(-14100, -6900, 330, 160), (-14150, -6300, 470, 160), (-14200, -5700, 560, 140), (-14230, -5200, 690, 110), (-14250, -4800, 719, 100), (-14240, -4400, 640, 100), (-14200, -3900, 540, 120), (-14100, -3300, 400, 160), (-14000, -2800, 330, 160)]      # a long table with a cliff to the sea
MAN = (-13700, -4840, 230.)      # the Old Man of Storr: a needle before the cliff: its place, its height


def noise(shape, cells, seed):
    n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


def _crest(best, X, Z, P, fall, warp):
    for p, q in zip(P, P[1:]):
        p, q = np.array(p, float), np.array(q, float); n = max(3, int(np.hypot(*(q - p)[:2]) / 22))
        for t in np.linspace(0, 1, n, endpoint=False):
            c = p + (q - p) * t; d = np.hypot(X - c[0], Z - c[1]); near = d < 1900; e = np.maximum(0, d + warp * S(10, 160, d) - c[3]); best = np.where(near, np.maximum(best, c[2] - fall(e)), best)
    return best


@functools.lru_cache(None)
def heights():
    """→ X, Z (places on the plan), height, kind (0 grass and scree, 1 gabbro, 2 red granite, 3 the lava steps of Trotternish), deep 0–1 (in a gully)"""
    from relief import ribs
    x, z = np.arange(SKYE_X[0], SKYE_X[1] + 1, CELL), np.arange(SKYE_Z[0], SKYE_Z[1] + 1, CELL); X, Z = np.meshgrid(x, z); s = X.shape; warp = noise(s, 13, 71) * 46 + noise(s, 5, 72) * 20; low = np.full(s, -1e9)
    A = low
    for P in CUILLIN: A = _crest(A, X, Z, P, lambda e: np.where(e < 90, 1.9 * e, 171 + 1.25 * np.minimum(e - 90, 260) + .62 * np.maximum(0, e - 350)), warp)
    deep = np.zeros(s); R = np.random.default_rng(7)
    for size, dp in ((260, .30), (130, .40), (64, .42)):
        g = ndimage.gaussian_filter(A, size * .22 / CELL); gz, gx = np.gradient(g, CELL); r = ribs(A.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.45, 1.05, np.hypot(gx, gz)); A = A + np.where(r > 0, r * .6, r * 1.2) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * .45
    B = low
    for cx, cz, h, w in RED: d = np.hypot(X - cx, (Z - cz) * .92) + warp * .5; B = np.maximum(B, h * np.exp(-(np.maximum(0, d - 40) / w) ** 1.55) * 1.0 - 30)
    C = _crest(low, X, Z, STORR, lambda e: np.where(e < 60, 3.2 * e, 192 + .42 * np.minimum(e - 60, 500) + .22 * np.maximum(0, e - 560)), warp * .8); bed = 46.; q = (C + 6 * noise(s, 14, 75)) / bed; C = C + bed * .5 * (S(.25, .8, q % 1) - q % 1) * S(.3, .8, np.hypot(*np.gradient(ndimage.gaussian_filter(C, 2), CELL)))
    d = np.hypot((X - MAN[0]), (Z - MAN[1]) * .8); C = np.maximum(C, np.where(d < 66, ndimage.map_coordinates(C, [[(MAN[1] - SKYE_Z[0]) / CELL], [(MAN[0] - SKYE_X[0]) / CELL]], order=1)[0] + MAN[2] * S(66, 12, d) ** .7, -1e9))      # (the Old Man of Storr: a needle before the cliff)
    # the low green land from the hills to the shore
    shore = -12250 + 260 * np.sin(z / 820.)[:, None] + 170 * np.sin(z / 310. + 1)[:, None] + 380 * S(1800, 4200, z)[:, None] - 260 * S(-3000, -5200, z)[:, None]; F = np.minimum(170, (shore - X) * .085) + 9 * noise(s, 12, 76) + 4 * noise(s, 5, 77); F = np.where(X > shore, -14 - .03 * (X - shore), np.maximum(F, 1.2)); H = np.maximum.reduce([A, B, C, F]); H = np.where(X > shore, F, H)
    ends = S(SKYE_Z[0], SKYE_Z[0] + 700, z)[:, None] * S(SKYE_Z[1], SKYE_Z[1] - 700, z)[:, None]; H = -14 + (H + 14) * ends; kind = np.where(H <= F + 1, 0, np.argmax([F, A, B, C], 0)); return X, Z, H, kind, np.clip(deep, 0, 1)


def surface(x, z, soft=0.):
    X, Z, H, *_ = heights(); H = ndimage.gaussian_filter(H, soft) if soft else H; return ndimage.map_coordinates(H, [(np.asarray(z, float) - SKYE_Z[0]) / CELL, (np.asarray(x, float) - SKYE_X[0]) / CELL], order=1, cval=-1e9)


def colours():
    """the paint of every place of heights()"""
    X, Z, H, kind, deep = heights(); s = H.shape; gz, gx = np.gradient(ndimage.gaussian_filter(H, .6), CELL); wide, close = ndimage.gaussian_filter(H, 190 / CELL), ndimage.gaussian_filter(H, 46 / CELL); one = np.ones((*s, 3)); mx = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
    steep = np.hypot(gx, gz); hollow = np.clip((wide - H) / 240, -.6, 1) * .5 + np.clip((close - H) / 44, -.7, 1) * .5; v = np.sin(H / 33 + X / 700 + np.sin(Z / 300)) * .5 + .5; mot = noise(s, 5, 91)
    GRASS = mx(one * rgb('#5b6638'), rgb('#7d7446'), S(120, 520, H) + .25 * v); K = kind[..., None]; C = np.where(K == 1, mx(one * rgb('#3f4348'), rgb('#5c6064'), v), np.where(K == 2, mx(one * rgb('#94705c'), rgb('#a98670'), v), np.where(K == 3, mx(one * rgb('#565049'), rgb('#6d655a'), v), GRASS)))
    green = np.where(kind == 1, S(.95, .5, steep) * S(520, 300, H), np.where(kind == 2, S(.55, .25, steep + .2 * mot) * S(560, 260, H) * .8, S(1.1, .55, steep))); C = mx(C, GRASS, green); C = mx(C, rgb('#7e7a74'), S(.35, .8, deep) * S(1.4, .9, steep) * .5 * (kind == 1)); return C * np.clip(1 - .42 * hollow - .30 * deep, .45, 1.25)[..., None] * (1 + .04 * mot)[..., None]


if __name__ == '__main__':
    X, Z, H, k, d = heights(); print(H.shape, H.max(), (H > FROM).mean()); from PIL import Image
    top = H.max(1); im = np.zeros((220, len(top), 3), np.uint8); im[:] = (190, 205, 225)
    for i, t in enumerate(top): im[int(210 - max(0, t) / 5):, i] = (70, 75, 85)
    Image.fromarray(im).save(sys.argv[1])
