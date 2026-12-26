"""Aoraki itself: three heads on one long roof, a snow face between two buttresses, ice that hangs under the summit and breaks off, two glaciers down its front; the left one ends in the lake below the finish. One skin over raised land (land.py), stored as a grid (models/aoraki/rock.bin.gz, the scene's sculptedRock).
Frame: metres right (u, east) and away (v, north) of the summit; the road comes from the south.      python3 tools/aoraki/mountain.py      after land.py"""
import functools, math, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from aoraki import plan
S = plan.S; PEAK = plan.PEAK; TOP = PEAK[2]; BOX = (-5000, 4400, -4300, 1500); CELL = 13.
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
# crests: (u, v, height, half the width of their level top)
CRESTS = [[(-1190, -330, 3140, 14), (-960, -300, 3300, 14), (-700, -230, 3500, 30), (-600, -200, 3530, 34), (-430, -120, 3520, 22), (-250, -50, 3640, 26), (-130, -20, 3655, 26), (0, 0, 3724, 30), (90, 30, 3690, 18), (260, 90, 3500, 14), (430, 160, 3330, 10), (620, 230, 3230, 12), (860, 300, 2990, 10), (1180, 380, 2760, 14), (1560, 440, 2600, 16), (1980, 460, 2690, 18), (2160, 470, 2730, 20), (2420, 500, 2560, 14), (2860, 560, 2330, 16), (3400, 640, 2060, 20), (4300, 760, 1500, 40)],
          [(-1190, -330, 3140, 14), (-1450, -400, 2930, 12), (-1650, -470, 2900, 16), (-1900, -560, 2700, 12), (-2250, -720, 2500, 14), (-2600, -880, 2540, 16), (-2950, -1050, 2270, 14), (-3500, -1350, 1980, 18), (-4100, -1700, 1650, 24), (-4900, -2200, 1200, 40)],
          [(-250, -50, 3640, 26), (-215, -330, 3270, 12), (-190, -560, 3020, 10), (-150, -820, 2830, 12), (-120, -1040, 2560, 12), (-60, -1400, 2290, 14), (10, -1800, 1980, 16), (60, -2250, 1660, 20), (90, -2800, 1290, 30), (120, -3500, 930, 50)],
          [(-960, -300, 3300, 14), (-1010, -620, 2880, 12), (-1080, -900, 2620, 14), (-1180, -1250, 2300, 14), (-1330, -1700, 1960, 18), (-1500, -2200, 1610, 22), (-1700, -2800, 1240, 34), (-1880, -3500, 900, 50)],
          [(430, 160, 3330, 10), (560, -160, 2900, 12), (690, -480, 2640, 12), (850, -900, 2310, 14), (1010, -1400, 1980, 16), (1170, -1950, 1640, 20), (1310, -2600, 1260, 32), (1420, -3300, 900, 50)],
          [(1980, 460, 2690, 18), (2040, 60, 2360, 14), (2140, -400, 2080, 16), (2290, -1000, 1740, 20), (2440, -1700, 1370, 30), (2560, -2500, 950, 50)],
          [(-2600, -880, 2540, 16), (-2680, -1300, 2160, 14), (-2820, -1850, 1760, 20), (-3000, -2500, 1330, 34), (-3150, -3200, 900, 50)],
          [(0, 0, 3724, 30), (40, 420, 3250, 20), (80, 1200, 2500, 40)]]
# ice: (u, v, height of its middle, half its width)
SHELF = [(-560, -330, 3390, 190), (-590, -480, 3270, 235), (-620, -620, 3150, 255), (-640, -730, 3060, 250), (-650, -790, 3010, 240)]      # hangs under the low summit and breaks off: the ice fall starts here
FLOWS = [[(-650, -1010, 2500, 170), (-670, -1300, 2230, 290), (-690, -1650, 1950, 340), (-720, -2050, 1640, 350), (-750, -2450, 1360, 360), (-770, -2850, 1130, 350), (-780, -3200, 960, 330), (-760, -3550, 845, 300), (-720, -3850, 770, 260), (-690, -4050, 735, 215)],
         [(330, -560, 2700, 150), (390, -900, 2420, 220), (460, -1300, 2110, 250), (550, -1750, 1800, 240), (640, -2150, 1540, 200), (700, -2480, 1340, 140)],
         [(1430, 20, 2330, 190), (1520, -400, 2060, 260), (1620, -850, 1800, 260), (1720, -1300, 1560, 200), (1790, -1650, 1390, 130)],
         [(-1840, -950, 2280, 170), (-1950, -1300, 2030, 260), (-2080, -1700, 1770, 260), (-2220, -2100, 1520, 190), (-2320, -2400, 1360, 120)]]


def noise(shape, cells, seed): n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


def _along(P, X, Y):
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.linspace(0, d[-1], 120); L = np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1); L = ndimage.gaussian_filter1d(L, 4, axis=0, mode='nearest')
    r, i = cKDTree(L[:, :2]).query(np.c_[X.ravel(), Y.ravel()], workers=-1); return r.reshape(X.shape), L[i].reshape(*X.shape, -1), (i / 119.).reshape(X.shape)


@functools.lru_cache(None)
def heights():
    """→ X, Y, height, ice 0–1, cliff 0–1 (a broken wall of ice), deep 0–1 (in a gully)"""
    from relief import ribs
    x = np.arange(BOX[0], BOX[1] + 1, CELL); y = np.arange(BOX[2], BOX[3] + 1, CELL); X, Y = np.meshgrid(x, y); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 30, 71) * 92 + noise(s, 11, 72) * 30 + noise(s, 4, 73) * 9
    for line in CRESTS:
        P = np.array(line, float)
        for p, q in zip(P, P[1:]):
            for t in np.linspace(0, 1, max(5, int(np.hypot(*(q - p)[:2]) / 24)), endpoint=False):
                c = p + (q - p) * t; b = 1900; j = slice(max(0, int((c[1] - b - BOX[2]) / CELL)), int((c[1] + b - BOX[2]) / CELL) + 1); i = slice(max(0, int((c[0] - b - BOX[0]) / CELL)), int((c[0] + b - BOX[0]) / CELL) + 1); d = np.hypot(X[j, i] - c[0], Y[j, i] - c[1]); e = np.maximum(0, d + warp[j, i] * S(10, 170, d) - c[3])
                fall = np.where(e < 170, 1.62 * e, np.where(e < 620, 275 + 1.13 * (e - 170), 784 + .74 * (e - 620))); best[j, i] = np.where(d < b, np.maximum(best[j, i], c[2] - fall), best[j, i])
    H = np.maximum(best, 640.); deep = np.zeros(s); R = np.random.default_rng(7)
    for size, dp in ((330, .19), (160, .28), (76, .34)):
        g = ndimage.gaussian_filter(H, size * .22 / CELL); gz, gx = np.gradient(g, CELL); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.5, 1.1, t); H = H + np.where(r > 0, r * .55, r * 1.2) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 130 else .28)
    H = H + 7 * noise(s, 3.2, 74) * S(.7, 1.3, np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), CELL)))
    bed = 74.; q = (H + .20 * X - .10 * Y + 30 * noise(s, 16, 75)) / bed; H = H + bed * .46 * (S(.16, .82, q % 1) - q % 1) * S(.75, 1.25, np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), CELL))) * S(2900, 2300, H)      # (beds: a face, a ledge with snow on it, a face)
    ice, cliff = np.zeros(s), np.zeros(s)
    for P, thick in [(SHELF, 0)] + [(q, 1) for q in FLOWS]:
        d, v, u = _along(P, X, Y); half = v[..., 3] * (1 + .16 * noise(s, 12, 81)); v = v.copy()
        if thick:      # (it fills its valley: as high as the ground some way out on both sides, never lower)
            L = np.array(P, float); lv = ndimage.map_coordinates(ndimage.gaussian_filter(H, 9), [(L[:, 1] - BOX[2]) / CELL, (L[:, 0] - BOX[0]) / CELL], order=1) + 55; lv = np.maximum(np.minimum.accumulate(np.maximum(lv, L[:, 2])), L[:, 2]); lv = np.where(L[:, 2] < 900, L[:, 2], lv); g = np.linspace(0, 1, 120); dd = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; v[..., 2] = np.interp(u, g, ndimage.gaussian_filter1d(np.interp(g * dd[-1], dd, lv), 6, mode='nearest'))
        end = S(-800, -765, Y + 30 * noise(s, 7, 89)) if not thick else S(-4085, -4040, Y + 24 * noise(s, 7, 90)); m = S(1.18, .80, d / half) * end; top = v[..., 2] - 40 * (d / half) ** 2 + 5 * noise(s, 8, 83) + (0 if thick else 9 * noise(s, 5, 84))
        if thick:
            top = top + 8 * np.abs(noise(s, 2.4, 85)) * S(.12, .5, u) + 6 * np.sin(u * 230 + 3 * (d / half) ** 2) * S(.1, .3, u); H = np.maximum(H, np.where(d > half * .9, v[..., 2] - 30 - .60 * (d - half) + 9 * noise(s, 6, 88) - 900 * S(1.2, 2.6, d / half) - 60 * S(.85, 1., u), -1e9))
        H = H + (top - H) * m; ice = np.maximum(ice, m)
        if not thick: cliff = np.maximum(cliff, S(1.25, 1.02, d / half) * S(-690, -745, Y) * S(-150, -110, H - v[..., 2]))
        else: cliff = np.maximum(cliff, m * S(.95, 1., u) * .8)
    # its outer edges run down under the land
    e = np.minimum(np.minimum(X - BOX[0], BOX[1] - X), np.minimum(Y - BOX[2], BOX[3] - Y)); H = H - 260 * S(420, 0, e) * (1 - ice); return X, Y, H, ice, cliff, np.clip(deep, 0, 1)


def under(x, y):
    """the land under it (plan metres; −1e9 beyond its box): well below its skin, smooth"""
    X, Y, H, ice, *_ = heights(); q = _low(); return ndimage.map_coordinates(q, [(np.asarray(y, float) - PEAK[1] - BOX[2]) / CELL, (np.asarray(x, float) - PEAK[0] - BOX[0]) / CELL], order=1, cval=-1e9)


@functools.lru_cache(None)
def _low():
    X, Y, H, ice, *_ = heights(); g = ndimage.gaussian_filter(H, 3); deep = S(1060, 1500, g); low = g + (ndimage.minimum_filter(ndimage.gaussian_filter(H, 5), 7) - g) * deep - 70 * deep + 16 * S(1060, 930, g); i = ndimage.gaussian_filter(ndimage.maximum_filter(ice, 3), 2); return low + (np.minimum(low, H - 14) - low) * S(.15, .5, i)      # (below 1,000 m the land lies over it: the skin ends under turf and scree, not in the air)


def main():
    from vik.rock_kit import File
    import vik.rock_kit as V; V.SCALE = .25; V.ll = plan.ll
    from aoraki.land import height
    X, Y, H, ice, cliff, deep = heights(); k = 2; sl = (slice(None, None, k), slice(None, None, k)); s = H.shape; low = height(X + PEAK[0], Y + PEAK[1]); Z = H - 60 * S(10, 110, low - H); skirt = H <= low - 8; gy, gx = np.gradient(ndimage.gaussian_filter(Z, .7), CELL); steep = np.hypot(gx, gy); wide, close = ndimage.gaussian_filter(Z, 220 / CELL), ndimage.gaussian_filter(Z, 52 / CELL)
    q_ = [S(.80, .97, ((ndimage.gaussian_filter(Z, .5) + .20 * X - .10 * Y + 30 * noise(s, 16, 75)) / 74.) % 1)]; f = deep; hollow = np.clip((wide - Z) / 260, -.6, 1) * .5 + np.clip((close - Z) / 40, -.7, 1) * .5; one = np.ones((*s, 3)); mx = lambda A, B, t: A + (B - A) * np.clip(t, 0, 1)[..., None]
    band = np.sin((Z + .32 * X + 40 * noise(s, 14, 95)) / 34) * .5 + .5; C = mx(one * rgb('#47474a'), rgb('#6d6c6a'), band); C = mx(C, rgb('#7d7468'), np.clip(noise(s, 26, 96) * .8, 0, 1) * .4); C = C * (1 + .16 * noise(s, 5, 94) + .10 * noise(s, 2, 95))[..., None]; C = C * np.clip(1 - .40 * hollow - .30 * f, .45, 1.22)[..., None]
    # snow lies on all but the steepest rock, high up on nearly everything; it streams down the gullies
    n = .24 * noise(s, 5, 91) + .10 * noise(s, 2, 92); lie = S(1.85, 1.35, steep + n) * S(1380, 1850, Z + 170 * noise(s, 12, 93)); lie = np.maximum(lie, S(2.6, 2.0, steep + n) * S(2350, 2950, Z)); lie = np.maximum(lie, .95 * S(.32, .62, f) * S(2.4, 1.6, steep) * S(1650, 2250, Z)); led = q_[0]; lie = np.maximum(lie, .8 * led * S(2.3, 1.5, steep) * S(1450, 2000, Z)); lie = S(.32, .58, lie)
    white = mx(one * rgb('#f3f6fa'), rgb('#b7cbe2'), np.clip(.18 + hollow * 1.05, 0, .85)); C = mx(C, white, lie); blue = mx(one * rgb('#e9f1f8'), rgb('#a9cde6'), np.clip(.12 + hollow * 1.5 + .5 * S(.45, 1., steep), 0, .9)); grit = S(-3000, -3900, Y); blue = mx(blue, rgb('#a7a7a4'), .75 * grit * S(-.3, .5, noise(s, 9, 97))); C = mx(C, blue, ice)
    C = mx(C, mx(one * rgb('#d6ebf7'), rgb('#7fb6da'), .5 + .5 * np.sin(X / 11 + Z / 16 + 2 * noise(s, 3, 98))), cliff * S(.6, 1.05, steep)); C = mx(C, rgb('#66653f'), S(1350, 1050, Z + 130 * noise(s, 8, 99)) * S(1.25, .8, steep + .3 * noise(s, 3, 88)) * (1 - ice) * .9); C = C * (1 + .05 * noise(s, 2, 100))[..., None]; C = np.where(ndimage.maximum_filter(skirt, 3)[..., None] & (ice < .3)[..., None], rgb('#8c8b74'), C)
    if '--look' in sys.argv: np.savez('/tmp/mt.npz', C=C, Z=Z, H=H, low=low, skirt=skirt, steep=steep, ice=ice); return
    F = File(); r = F.rock('aoraki_peak', PEAK[0], PEAK[1], 2200.); P = np.stack([X, Z - 2200., -Y], 2)[sl]; c = C[sl]; P, c = P.transpose(1, 0, 2), c.transpose(1, 0, 2); F.level(r, P.reshape(-1, 3), c.reshape(-1, 3), grid=P.shape[:2]); r['levels'] += [{'thin': [2, 2]}, {'thin': [3, 3]}]; F.save(os.path.join(plan.ROOT, 'models/aoraki/rock.bin.gz')); print(P.shape)


if __name__ == '__main__': main()
