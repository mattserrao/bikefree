"""[merzouga treatment, 26 Dec 2026] Where everything on the ride to Merzouga lies: chapters by the ride's metre, the lake, the wall of sand, and the Erg Chebbi, dune by dune. The land (ground.py), the dunes' own skin (dunes.py), the painted colours (paint.py)
and the scene (base, town, desert, camp) all read it, so a dune's foot, its colour and the camels on its crest agree. Places are way.py's: metres east (x) and south (z) of 31.2, −4.14; heights are the survey's."""
import functools, math
import numpy as np
from merzouga import way as W

SM = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))      # smooth step from a to b (b < a: the other way)
END, FIN = W.END, W.END - 60
# ---- chapters (metres of the ride)
TOWN, PALMS, WELL, RIVER, FOSSIL, DOOR, WADI, STORM, LAKE, WADI2, HASSI, MERZ, TURN, CAMP = 1150, 6400, 11150, 13650, 16050, 18000, 20350, (21850, 22650), 24750, 27200, (32000, 33200), 34300, 34960, 36100
LAKE_C, LAKE_R, LEVEL = (None, None, None)


def lake():
    """the lake after rain: left of the road, long with it, its near shore some 16 m off; (x, z) of its middle, its half length and width, the way it lies (radians), its level"""
    x, z = W.plan(LAKE, -165); a = math.radians(W.head(LAKE)); return x, z, 520., 142., a, round(min(W.ele(m) for m in range(LAKE - 520, LAKE + 521, 20)) - 1.15, 2)


def in_lake(x, z, grow=0.):
    """metres inside the lake's shore (+), a bay-edged oval"""
    cx, cz, l, w, a, _ = lake(); dx, dz = x - cx, z - cz; u, v = dx * math.sin(a) - dz * math.cos(a), dx * math.cos(a) + dz * math.sin(a); r = np.hypot(u / (l + grow), v / (w + grow)); t = np.arctan2(v / w, u / l)
    return (1 + .07 * np.sin(5 * t + 1) + .05 * np.sin(9 * t) - r) * (w + grow)


# ---- noise: smooth, the same on every machine (sums of turned sines, no table)
_K = [(.0127, .0091, 1.3), (-.0083, .0141, 4.1), (.0211, -.0052, 2.2), (.0034, .0229, 5.7), (-.0301, -.0127, .6), (.0188, .0333, 3.3)]
def noise(x, z, size, seed=0.):
    """about −1 to 1, with shapes some `size` metres across"""
    s = 90. / size; o = 0.
    for i, (a, b, c) in enumerate(_K): o = o + np.sin((a * x + b * z) * s * 6.0 + c * (1 + seed) + 1.7 * np.sin((b * x - a * z) * s * 3.1 + c + seed)) * (.30 if i < 4 else .18)
    return np.clip(o, -1.2, 1.2)


# ---- the Erg Chebbi. A dune: its crest as a run of (x, z, height over the plain), and on which side it slips (+1 right of the way the crest runs, −1 left; 0 both alike)
def _bend(P, amp, seed, step=9.):
    """a crest run through its points, softly, winding as wind leaves it"""
    from scipy.interpolate import PchipInterpolator
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; u = np.linspace(0, d[-1], max(4, int(d[-1] / step))); from scipy.interpolate import CubicSpline
    c = CubicSpline(d, P[:, :2]) if len(P) > 2 else (lambda q: P[0, :2] + (P[-1, :2] - P[0, :2]) * (q / d[-1])[:, None]); q = c(u); h = PchipInterpolator(d, P[:, 2])(u); g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9
    w = amp * (np.sin(u / 61 + seed) + .5 * np.sin(u / 27 + 2.1 * seed)) * SM(0, 120, u) * SM(d[-1], d[-1] - 60, u); return np.c_[q[:, 0] - g[:, 1] * w, q[:, 1] + g[:, 0] * w, h * (1 + .05 * np.sin(u / 83 + 3 * seed))], g


def star(x, z, h, turn, seed, arms=((0, 1.), (125, .85), (235, 1.05))):
    """a star dune: arms that wind down from one summit"""
    out = []
    for k, (a, l) in enumerate(arms):
        t = math.radians(turn + a); r = h * 5.4 * l; b = .55 * (1 if (k + int(seed)) % 2 else -1)
        out.append(([(x + r * f * math.sin(t + b * f), z - r * f * math.cos(t + b * f), h * g) for f, g in ((0, 1.), (.2, .82), (.45, .60), (.72, .33), (1., .04))], h * .09, seed + k, 1 if b > 0 else -1))
    return out


def ridge(x, z, h, along, length, seed, slip=1):
    """a long crest, highest a little past its middle"""
    t = math.radians(along); return [([(x + length * f * math.sin(t), z - length * f * math.cos(t), h * g) for f, g in ((-.5, .05), (-.32, .5), (-.1, .92), (.08, 1.), (.3, .62), (.5, .05))], h * .16, seed, slip)]


GREAT_H = 262.
def from_finish(bearing, dist): a = math.radians(bearing); x, z = W.plan(END); return x + dist * math.sin(a), z - dist * math.cos(a)
SUMMIT = from_finish(246.5, 800)
SHOULDER = [(*SUMMIT, GREAT_H), (*from_finish(252, 815), 200), (*from_finish(257, 805), 138), (*from_finish(262.5, 780), 92), (*from_finish(270, 730), 64), (*from_finish(280, 640), 42), (*from_finish(291, 540), 22), (*from_finish(303, 440), 7), (*from_finish(311, 400), 1)]      # the long crest down to the right, that the sun goes down on and the camels come down by
def great():
    """the Great Dune over the finish"""
    s = SUMMIT; return [(SHOULDER, 7, 1.3, -1), ([(*s, GREAT_H), (*from_finish(238, 900), 214), (*from_finish(230, 1000), 168), (*from_finish(221, 1060), 108), (*from_finish(212, 1060), 52), (*from_finish(204, 1000), 6)], 12, 2.4, 1),
        ([(*s, GREAT_H), (*from_finish(245, 690), 196), (*from_finish(249, 590), 132), (*from_finish(246, 490), 78), (*from_finish(241, 400), 38), (*from_finish(240, 320), 9), (*from_finish(243, 270), 1)], 9, 4.2, 1), ([(*s, GREAT_H), (*from_finish(247, 1000), 190), (*from_finish(252, 1260), 110), (*from_finish(250, 1500), 8)], 14, .4, -1)]


# metres of the ride, metres left of the road (− right), height: the front of the erg, coming nearer; between them ridges at a slant, and lower rows before them
STARS = [(20300, 3900, 120), (21300, 3200, 135), (22300, 2350, 118), (22900, 3500, 175), (23700, 1720, 112), (24500, 2700, 190), (25100, 1420, 120), (25900, 1130, 125), (26300, 2250, 205), (27000, 900, 128), (27900, 700, 122), (28000, 1750, 215), (28900, 640, 138), (29500, 1500, 225), (29900, 600, 128), (30800, 610, 150), (31200, 1500, 230),
         (31900, 760, 140), (32700, 900, 160), (33000, 1900, 235), (33500, 560, 130), (34200, 610, 160), (34500, 1500, 225), (34900, 640, 150)]
def _off(m, left):
    if m <= END: return W.plan(m, -left)
    x, z = W.plan(END); a = math.radians(W.head(END)); return x + (m - END) * math.sin(a) + left * math.cos(a) * -1, z - (m - END) * math.cos(a) - left * math.sin(a)


@functools.lru_cache(None)
def crests():
    """every great dune's crests: [(points, …)] as _bend gives them, with their side"""
    out = []; rnd = np.random.default_rng(1526)
    D = list(great())
    for i, (m, l, h) in enumerate(STARS): x, z = _off(m, l); D += star(x, z, h, float(rnd.uniform(0, 360)), i + .7)
    for i, (m, l, h) in enumerate([(23200, 1150, 42), (24000, 900, 48), (25600, 700, 52), (26500, 520, 55), (27400, 420, 58), (28350, 360, 62), (29200, 330, 58), (30350, 310, 64), (31450, 420, 60), (32300, 560, 58), (33150, 380, 56), (33900, 330, 62), (34600, 330, 60)]):
        x, z = _off(m, l); D += ridge(x, z, h, W.head(m) + float(rnd.choice([-1, 1]) * rnd.uniform(16, 38)), float(rnd.uniform(560, 860)), i * 1.9, int(rnd.choice([-1, 1])))
    # behind and round the finish: the erg closes in on the south and east; none on the camp's own ground
    F = lambda b, d: from_finish(b, d)
    for i, (b, d, h) in enumerate([(200, 1500, 170), (172, 1150, 135), (150, 1500, 190), (128, 1050, 120), (222, 1900, 200), (262, 1900, 175), (281, 1750, 130), (186, 2300, 220), (240, 2500, 215), (98, 1650, 165), (84, 2300, 210), (112, 2100, 230), (70, 1900, 140), (125, 2700, 200)]): D += star(*F(b, d), h, float(rnd.uniform(0, 360)), i + 40.3)
    for i, (b, d, h, a) in enumerate([(205, 640, 46, 110), (180, 560, 40, 70), (155, 640, 44, 60), (296, 1150, 58, 30), (318, 1050, 44, 10)]): D += ridge(*F(b, d), h, a, 620, i * 2.3 + 9, 1)
    # the plain's far edge of sand behind the front, so that the erg has depth: rows of crests eastward
    for i in range(46): m = float(rnd.uniform(21500, 37800)); D += star(*_off(min(m, 34900), float(np.interp(m, [21500, 26000, 37800], [4200, 2900, 2500])) + 3000 * float(rnd.random()) ** 1.2), float(rnd.uniform(110, 240)), float(rnd.uniform(0, 360)), i + 71.1)
    for P, amp, seed, side in D: q, g = _bend(P, amp, seed); out.append((q, g, side))
    return out


SMALL = []      # crescents near the road, filled by small()
@functools.lru_cache(None)
def small():
    """the small dunes beside the road from km 26 on: (x, z, height, the way the wind blows them (radians), wide): more, larger and nearer the further one rides; none in the villages, on the lake or in a dry river"""
    rnd = np.random.default_rng(77); out = []; wind = math.radians(118); m = 25500.
    while m < 34950:
        k = SM(25500, 31500, m); m += float(rnd.uniform(26, 62)) * (1.9 - k); sd = 1 if rnd.random() < .66 else -1
        if HASSI[0] - 60 < m < HASSI[1] + 60 or abs(m - WADI2) < 150: continue
        h = float(rnd.uniform(1.6, 3.4) + 5.0 * k * rnd.random() ** 1.5); wide = h * 9.5; off = float(wide * .62 + 7 + 130 * rnd.random() ** 1.4); x, z = _off(m, off * sd); 
        if W.near(x, z)[0] > wide * .55 + 5: out.append((x, z, h, wind + float(rnd.uniform(-.2, .2)), wide))
    return out


def crescent(u, v, h, wide):
    """a barchan: u down the wind, v across, metres from its middle → height; a long back into the wind, a slip face in a bow, two horns ahead"""
    b = wide * .5; e = np.clip(np.abs(v) / b, 0, 1); brink = -.30 * wide * (e ** 2) * -1.6 - .06 * wide; top = h * np.clip(1 - e ** 2.2, 0, 1); d = u - brink; back = top * np.clip(1 + d / (wide * .95), 0, 1) ** 1.35; lee = top - np.maximum(d, 0) * .60; return np.where(e < 1, np.maximum(np.where(d < 0, back, lee), 0), 0)


def keep(x, z, r, m, side):
    """how high the great sand may stand at a place, so that the road, the villages, the lake and the camp have their level ground; its foot wanders"""
    g = 17 + 26 * (.5 + .5 * noise(x, z, 190, 9)) + 9 * noise(x, z, 60, 3); left = side < 0
    vill = np.maximum(SM(HASSI[0] - 160, HASSI[0] + 60, m) * SM(HASSI[1] + 160, HASSI[1] - 60, m), SM(MERZ - 420, MERZ - 240, m) * SM(TURN + 200, TURN, m)); g = g + vill * np.where(left, 150, 420)
    g = g + np.where(left, 0, 900 * SM(TURN - 60, TURN - 500, m)); camp = SM(CAMP - 330, CAMP - 120, m); g = g + camp * np.where(left, 26, 46); a = in_lake(x, z)
    cap = np.maximum(0, r - g) * .46; return np.minimum(cap, np.maximum(0, -a - 55) * .30) if np.max(a) > -900 else cap


def dunes(x, z, least=0.):
    """the sand over the plain at places (arrays), m; the great dunes, the small ones and low drifts between"""
    from scipy.spatial import cKDTree
    x, z = np.asarray(x, float), np.asarray(z, float); sh = x.shape; X, Z = x.ravel(), z.ravel(); out = np.zeros(X.size); lo, hi = (X.min(), Z.min()), (X.max(), Z.max())
    wob = 1 + .10 * noise(X, Z, 620, 1); swell = np.zeros(X.size)
    for q, g, side in crests():
        top = float(q[:, 2].max()); reach = max(top * 4.4, 520.)
        if q[:, 0].max() + reach < lo[0] or q[:, 0].min() - reach > hi[0] or q[:, 1].max() + reach < lo[1] or q[:, 1].min() - reach > hi[1]: continue
        near = np.nonzero((X > q[:, 0].min() - reach) & (X < q[:, 0].max() + reach) & (Z > q[:, 1].min() - reach) & (Z < q[:, 1].max() + reach))[0]
        if not len(near): continue
        px, pz = X[near], Z[near]; T = cKDTree(q[:, :2]); best = np.zeros(len(near)); k = min(3, len(q)); dd, ii = T.query(np.c_[px, pz], k=k)
        # the nearest point of the crest line itself, not of its corners
        i = ii[:, 0]; a = np.clip(i - 1, 0, len(q) - 2); D2 = np.full(len(near), 1e18); H = np.zeros(len(near)); S = np.zeros(len(near))
        for j in (a, np.clip(a + 1, 0, len(q) - 2)):
            ax, az = q[j, 0], q[j, 1]; ex, ez = q[j + 1, 0] - ax, q[j + 1, 1] - az; t = np.clip(((px - ax) * ex + (pz - az) * ez) / (ex * ex + ez * ez + 1e-9), 0, 1); vx, vz = px - ax - ex * t, pz - az - ez * t; d2 = vx * vx + vz * vz; m = d2 < D2; D2 = np.where(m, d2, D2); H = np.where(m, q[j, 2] + (q[j + 1, 2] - q[j, 2]) * t, H); S = np.where(m, np.sign(ex * vz - ez * vx), S)
        d = np.sqrt(D2) * wob[near]; slip = S * side if side else 0 * S; e = SM(0, 1, d / 40); L = np.where(slip > 0, H * 1.85, H * 2.9); p = np.where(slip > 0, 1.14, 1.45); u = np.clip(d / np.maximum(L, 1e-3), 0, 1); best = H * (1 - u) ** p; out[near] = np.maximum(out[near], best)
        if top > 90: swell[near] = np.maximum(swell[near], SM(520, 60, np.sqrt(D2)))      # (the great ones stand on sand of their own, not on the plain)
    r, m, _, _ = W.near(X, Z); swell *= SM(60, 420, r); base = swell * (15 + 7 * noise(X, Z, 420, 5) + 2.2 * noise(X, Z, 130, 6)); out = np.where(base > 0, np.sqrt(out ** 2 + np.maximum(base, 0) ** 2 + .8 * out * np.maximum(base, 0)), out)
    out = np.minimum(out, keep(X, Z, r, m, W.near(X, Z)[2]))
    for sx, sz, h, w, wide in small():
        if sx + wide < lo[0] or sx - wide > hi[0] or sz + wide < lo[1] or sz - wide > hi[1]: continue
        n = np.nonzero((np.abs(X - sx) < wide * 1.3) & (np.abs(Z - sz) < wide * 1.3))[0]; dx, dz = X[n] - sx, Z[n] - sz; u, v = dx * math.sin(w) - dz * math.cos(w), dx * math.cos(w) + dz * math.sin(w); out[n] = np.maximum(out[n], crescent(u, v, h, wide))
    return out.reshape(sh)


BOX = (-1500, 17000, -5600, 15600)      # the erg: west, east, north, south
@functools.lru_cache(None)
def raster(c=10.):
    """the dunes on cells of c metres over the whole erg, kept in tools/.cache: the land and the far tiles need nothing finer"""
    import hashlib, inspect, os, sys
    key = hashlib.sha1((inspect.getsource(sys.modules[__name__]).split('# ==== scene')[0] + str(W.END)).encode()).hexdigest()[:12]; f = os.path.join(W.ROOT, f'tools/.cache/merzouga-dunes-{int(c)}-{key}.npy')
    if os.path.exists(f): return np.load(f)
    from multiprocessing import Pool
    xs, zs = np.arange(BOX[0], BOX[1] + 1, c), np.arange(BOX[2], BOX[3] + 1, c); J = [(xs[i:i + 100], zs[j:j + 100]) for j in range(0, len(zs), 100) for i in range(0, len(xs), 100)]
    with Pool() as p: R = p.map(_block, J, 8)
    a = np.zeros((len(zs), len(xs)), np.float32); k = 0
    for j in range(0, len(zs), 100):
        for i in range(0, len(xs), 100): a[j:j + 100, i:i + 100] = R[k]; k += 1
    os.makedirs(os.path.dirname(f), exist_ok=True); np.save(f, a); return a
def _block(q): X, Z = np.meshgrid(*q); return dunes(X, Z).astype(np.float32)
def look(a, x, z, c=10.):
    from scipy.ndimage import map_coordinates
    return map_coordinates(a, [(np.asarray(z) - BOX[2]) / c, (np.asarray(x) - BOX[0]) / c], order=1, mode='constant', cval=0.)


def sandy(m):
    """how much of the plain is sand at a metre of the ride, 0–1: streaks after the storm, sheets from km 26, all of it from km 29"""
    return np.interp(m, [0, 13000, 20200, 22600, 25500, 28800, 60000], [.0, .06, .14, .38, .62, .95, 1.])
