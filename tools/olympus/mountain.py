#!/usr/bin/env python3
"""The mountain of the gods: a level crown for the palace between two horns, its shoulders reaching forward like the arms of a throne, two buttresses with a stair of snow between them. One skin over raised land (land.py), stored as a grid (models/olympus/rock.bin.gz, the scene's sculptedRock).
Frame of the crests: p metres to the rider's right, q metres towards him, seen from the finish; of the grid: u east, v north of plan.PEAK.      python3 tools/olympus/mountain.py      after land.py"""
import functools, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from olympus import plan
S = plan.S; PEAK = plan.PEAK; BOX = (-4000, 4300, -4300, 4000); CELL = 14.; SQUAT = .68; CROWN = 900 + (3860 - 900) * SQUAT      # the terrace the palace stands on
F_ = np.array([.7502, .6612]); R_ = np.array([-.6612, .7502])      # towards the finish; to the rider's right
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
_H = 3860      # (heights below are drawn for a crown of 3,860 m, then pressed to SQUAT: a mountain whose top stays in the rider's picture)
CRESTS = [[(-330, 0, _H, 270), (0, 40, _H, 330), (330, 0, _H, 270)],
          [(330, 0, _H, 270), (640, -160, 3690, 60), (860, -250, 4160, 26), (1080, -300, 4640, 18), (1230, -260, 4230, 18), (1500, -80, 3590, 22), (1760, 230, 3080, 24), (2080, 640, 2700, 24), (2330, 1120, 2380, 26), (2520, 1650, 2010, 30), (2620, 2200, 1640, 44), (2660, 2750, 1300, 60)],
          [(-330, 0, _H, 270), (-620, -170, 3720, 60), (-830, -270, 4320, 28), (-1030, -330, 4950, 18), (-1190, -280, 4420, 18), (-1480, -120, 3680, 22), (-1720, 180, 3120, 22), (-1960, 560, 2830, 24), (-2230, 1020, 2450, 26), (-2440, 1560, 2060, 30), (-2560, 2150, 1660, 44), (-2620, 2700, 1300, 60)],
          [(250, 200, _H - 40, 90), (400, 560, 3300, 36), (520, 930, 2900, 30), (660, 1330, 2440, 34), (790, 1780, 2010, 40), (900, 2260, 1600, 50), (980, 2750, 1220, 70)],
          [(-270, 200, _H - 40, 90), (-440, 540, 3360, 36), (-570, 900, 2960, 30), (-720, 1300, 2520, 34), (-860, 1760, 2060, 40), (-970, 2260, 1620, 50), (-1040, 2750, 1220, 70)],
          [(1500, -80, 3590, 22), (1330, 420, 2860, 20), (1400, 900, 2420, 24), (1560, 1400, 1960, 34), (1680, 1950, 1520, 50)],
          [(-1480, -120, 3680, 22), (-1290, 380, 2920, 20), (-1390, 860, 2470, 24), (-1560, 1360, 2010, 34), (-1700, 1950, 1540, 50)],
          [(0, 40, _H, 330), (60, -700, 3300, 90), (0, -1500, 2700, 90), (-60, -2600, 2200, 120)], [(1080, -300, 4640, 18), (1500, -900, 3100, 60), (2100, -1700, 2500, 90)], [(-1030, -330, 4950, 18), (-1500, -950, 3150, 60), (-2100, -1700, 2500, 90)]]


CRESTS = [[(p, q, 900 + (h - 900) * SQUAT, w) for p, q, h, w in line] for line in CRESTS]


def noise(shape, cells, seed): n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


@functools.lru_cache(None)
def heights():
    """→ X, Y (from the summit), height, deep 0–1 (in a gully), p, q"""
    from relief import ribs
    x = np.arange(BOX[0], BOX[1] + 1, CELL); y = np.arange(BOX[2], BOX[3] + 1, CELL); X, Y = np.meshgrid(x, y); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 28, 71) * 78 + noise(s, 10, 72) * 26 + noise(s, 4, 73) * 8; p_, q_ = X * R_[0] + Y * R_[1], X * F_[0] + Y * F_[1]
    for line in CRESTS:
        P = np.array([(a * R_[0] + b * F_[0], a * R_[1] + b * F_[1], h, w) for a, b, h, w in line], float)
        for p, q in zip(P, P[1:]):
            for t in np.linspace(0, 1, max(4, int(np.hypot(*(q - p)[:2]) / 40)), endpoint=False):
                c = p + (q - p) * t; b = 4600; j = slice(max(0, int((c[1] - b - BOX[2]) / CELL)), int((c[1] + b - BOX[2]) / CELL) + 1); i = slice(max(0, int((c[0] - b - BOX[0]) / CELL)), int((c[0] + b - BOX[0]) / CELL) + 1); d = np.hypot(X[j, i] - c[0], Y[j, i] - c[1]); e = np.maximum(0, d + warp[j, i] * S(10, 170, d - c[3]) - c[3])
                fall = np.where(e < 170, 1.30 * e, np.where(e < 620, 221 + .86 * (e - 170), 608 + .54 * (e - 620))); best[j, i] = np.where(d < b, np.maximum(best[j, i], c[2] - fall), best[j, i])
    H = np.maximum(best, 700.); deep = np.zeros(s); R = np.random.default_rng(7); top = S(CROWN - 70, CROWN - 16, H) * S(760, 640, np.hypot(p_, q_ * 1.6))
    for size, dp in ((520, .22), (240, .24), (100, .20)):
        g = ndimage.gaussian_filter(H, size * .22 / CELL); gz, gx = np.gradient(g, CELL); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.5, 1.1, t) * (1 - top); H = H + np.where(r > 0, r * .55, r * 1.2) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 130 else .28)
    # limestone in great even beds: a face, a ledge with snow on it, a face
    slope = lambda: np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), CELL)); big = 210.; q = (H + .16 * X - .10 * Y + 120 * noise(s, 26, 76) + 40 * noise(s, 9, 77)) / big; H = H + big * .42 * (S(.10, .70, q % 1) - q % 1) * S(.6, 1.1, slope()) * (1 - top); bed = 62.; q = (H + .10 * X - .06 * Y + 30 * noise(s, 18, 75)) / bed; H = H + bed * .46 * (S(.16, .82, q % 1) - q % 1) * S(.75, 1.25, slope()) * (1 - top); H = H + 6 * noise(s, 3.2, 74) * S(.7, 1.3, slope()) * (1 - top); H = np.where(top > 0, H + (np.minimum(H, CROWN) - H) * top, H)
    e = np.minimum(np.minimum(X - BOX[0], BOX[1] - X), np.minimum(Y - BOX[2], BOX[3] - Y)); H = H - 300 * S(460, 0, e); return X, Y, H, np.clip(deep, 0, 1), p_, q_


@functools.lru_cache(None)
def _low():
    X, Y, H, *_ = heights(); g = ndimage.gaussian_filter(H, 3); deep = S(1000, 1260, g); return g + (ndimage.minimum_filter(ndimage.gaussian_filter(H, 5), 7) - g) * deep - 70 * deep + 16 * S(1000, 900, g)
def under(x, y):
    """the land under it (plan metres; −1e9 beyond its box): well below its skin, smooth"""
    return ndimage.map_coordinates(_low(), [(np.asarray(y, float) - PEAK[1] - BOX[2]) / CELL, (np.asarray(x, float) - PEAK[0] - BOX[0]) / CELL], order=1, cval=-1e9)


def skin():
    """its corners and colours on the grid"""
    from olympus.land import height
    X, Y, H, deep, p, q = heights(); s = H.shape; low = height(X + PEAK[0], Y + PEAK[1]); Z = H - 60 * S(10, 110, low - H); hid = H <= low - 8; gy, gx = np.gradient(ndimage.gaussian_filter(Z, .7), CELL); steep = np.hypot(gx, gy); wide, close = ndimage.gaussian_filter(Z, 220 / CELL), ndimage.gaussian_filter(Z, 56 / CELL)
    hollow = np.clip((wide - Z) / 260, -.6, 1) * .5 + np.clip((close - Z) / 40, -.7, 1) * .5; one = np.ones((*s, 3)); mx = lambda A, B, t: A + (np.asarray(B) - A) * np.clip(t, 0, 1)[..., None]
    band = np.sin((Z + .12 * X + 34 * noise(s, 16, 95)) / 40) * .5 + .5; C = mx(one * rgb('#a59b8b'), rgb('#c9bda8'), band); C = mx(C, rgb('#8d8578'), np.clip(noise(s, 26, 96) * .8, 0, 1) * .45); n3 = lambda c, k: ndimage.map_coordinates(noise((256, 256), c, k), [(Z / 9.) % 256, ((p + .3 * q) / 26.) % 256], order=1, mode='grid-wrap'); C = C * (1 + .20 * n3(7, 94) + .12 * n3(3, 95))[..., None]; C = C * np.clip(1 - .42 * hollow - .20 * deep, .5, 1.16)[..., None]
    n = .24 * noise(s, 5, 91) + .10 * noise(s, 2, 92); lie = S(1.75, 1.25, steep + n) * S(1500, 2000, Z + 170 * noise(s, 12, 93)); lie = np.maximum(lie, .95 * S(.34, .64, deep) * S(2.4, 1.6, steep) * S(1600, 2100, Z)); lie = np.maximum(lie, .8 * S(.78, .97, ((Z + .10 * X - .06 * Y + 30 * noise(s, 18, 75)) / 62.) % 1) * S(2.3, 1.5, steep) * S(1600, 2100, Z)); lie = S(.40, .52, lie)
    white = mx(one * rgb('#f6f5f2'), rgb('#bccadd'), np.clip(.16 + hollow * 1.05, 0, .85)); C = mx(C, white, lie); C = mx(C, rgb('#6f7350'), S(1650, 1250, Z + 130 * noise(s, 8, 99)) * S(1.25, .8, steep + .3 * noise(s, 3, 88)) * .85); wood = S(.02, .22, noise(s, 4.2, 81) * .6 + .5 * noise(s, 14, 82) + .15) * S(1720, 1480, Z + 150 * noise(s, 9, 83)) * S(1.25, .85, steep); C = mx(C, mx(one * rgb('#3c4a2b'), rgb('#55602f'), S(-.3, .5, noise(s, 2.4, 84))), wood * .92); crag = S(.30, .52, noise(s, 5, 85) * .6 + .4 * noise(s, 2.6, 86)) * S(1300, 1500, Z) * S(2250, 1900, Z) * S(.45, .75, steep); C = mx(C, rgb('#8c8474'), crag * .85)      # (woods on its knees, crags through the snow's edge)
    C = np.where(ndimage.maximum_filter(hid, 3)[..., None], rgb('#8c8b74'), C); return X, Y, Z, np.clip(C, 0, 255)


def turn(V, k=1.):
    """(right, up, towards the rider) → the file's east, up, south"""
    V = np.asarray(V, float) * k; return np.stack([V[:, 0] * R_[0] + V[:, 2] * F_[0], V[:, 1], -(V[:, 0] * R_[1] + V[:, 2] * F_[1])], 1)


def main():
    from vik.rock_kit import File
    import vik.rock_kit as V; V.SCALE = .25; V.ll = plan.ll
    X, Y, Z, C = skin(); k = 2; sl = (slice(None, None, k), slice(None, None, k)); F = File(); r = F.rock('olympus_peak', PEAK[0], PEAK[1], 2300.); P = np.stack([X, Z - 2300., -Y], 2)[sl]; c = C[sl]; P, c = P.transpose(1, 0, 2), c.transpose(1, 0, 2); F.level(r, P.reshape(-1, 3), c.reshape(-1, 3), grid=P.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [3, 3]}]
    from olympus.palace_kit import palace
    r = F.rock('olympus_palace', PEAK[0], PEAK[1], CROWN - 6)
    for fine in (1., .55):
        V, C_, I = palace(fine); F.level(r, turn(V), C_, I=I)
    r['levels'].append(r['levels'][1])
    from olympus import giants; giants.add(F)
    os.makedirs(os.path.join(plan.ROOT, 'models/olympus'), exist_ok=True); F.save(os.path.join(plan.ROOT, 'models/olympus/rock.bin.gz')); print(P.shape)


if __name__ == '__main__': main()
