"""The troll peaks as heights over the plan (way.py's metres, x east, z south): rock(x, z) → height of the bare rock over each point. Larger than life, as the owner wants them: a quarter higher and much sharper.
Bispen (the Bishop) a split mitre, Kongen (the King) a broad crown, Dronninga between them, and Trolltindene's teeth on the near rim over the valley, for the real ones stand hidden behind it.
One surface without an underside, sunk deep into the land all round, so nothing can gape."""
import math
import numpy as np
HORN = ([0, .06, .13, .24, .36, .50, .68, .88, 1.1, 1.5, 2.1], [0, .06, .17, .32, .48, .64, .78, .90, 1.0, 1.75, 3.6])
CROWN = ([0, .12, .26, .36, .44, .56, .72, .90, 1.1, 1.5, 2.1], [0, .03, .09, .20, .40, .58, .74, .88, 1.0, 1.75, 3.6])
TOOTH = ([0, .10, .22, .34, .46, .60, .78, 1.0, 1.4, 2.0], [0, .05, .20, .42, .60, .75, .88, 1.0, 1.9, 4.2])
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (x, z), top, foot, half width, depth to width, turn (the ridge's way, radians from east), profile, lean of the head east and south, corners
BISPEN, KONGEN = (-1830., 5360.), (-2360., 4160.)
ROCKS = [
    (BISPEN, 1840, 1230, 420, .62, .35, HORN, (70, -30), 2.5), ((BISPEN[0] + 120, BISPEN[1] + 60), 1735, 1230, 330, .66, .35, HORN, (40, 0), 2.6), ((BISPEN[0] - 300, BISPEN[1] - 90), 1560, 1220, 330, .7, .2, CROWN, (0, 0), 2.8),
    (KONGEN, 1960, 1330, 470, .66, 1.25, CROWN, (40, 20), 2.7), ((KONGEN[0] + 70, KONGEN[1] - 230), 1860, 1330, 300, .7, 1.25, HORN, (30, 0), 2.5), ((KONGEN[0] + 90, KONGEN[1] + 270), 1790, 1300, 320, .7, 1.2, HORN, (30, 30), 2.6),
    ((-2080., 4790.), 1600, 1230, 300, .6, .9, HORN, (40, 0), 2.5)]
_r = np.random.default_rng(17)
def _teeth(a, b, n, top, foot, w):
    """a crest along a rim: a few great horns, broken ground and small needles between them, no two alike"""
    at = np.cumsum(_r.uniform(.45, 1.7, n)); at = (at - at[0] * .5) / at[-1]; way = math.atan2(b[1] - a[1], b[0] - a[0]); chief = {int(n * .3), int(n * .72)}
    for k in range(n):
        x, z = (a[i] + (b[i] - a[i]) * at[k] + _r.uniform(-45, 45) for i in (0, 1)); big = 1. if k == max(chief) else .82 if k in chief else float(_r.uniform(.10, .55)); wide = w * (.55 + 1.15 * big) * float(_r.uniform(.85, 1.2)); y = foot + (top - foot) * (.28 + .72 * big); turn = way + float(_r.uniform(-.6, .6)); prof = TOOTH if big < .5 or k % 2 else HORN
        ROCKS.append(((x, z), y, foot, wide, float(_r.uniform(.55, .9)), turn, prof, (float(_r.uniform(-.4, .4)) * wide, float(_r.uniform(-.25, .25)) * wide), 2.4))
        if big > .4: q = 1 if k % 2 else -1; ROCKS.append(((x + math.cos(way) * wide * .55 * q, z + math.sin(way) * wide * .55 * q), foot + (y - foot) * float(_r.uniform(.5, .72)), foot, wide * .62, .8, turn, TOOTH, (float(_r.uniform(-14, 14)), 0), 2.5))
_teeth((470, 1420), (690, 2560), 11, 2160, 1720, 105)      # Trolltindene, over the camping and the farms
_teeth((110, 235), (1130, 560), 8, 1420, 1080, 95)      # the first teeth, straight ahead from the river flats
_teeth((500, 4180), (590, 5160), 8, 1790, 1420, 95)      # and those over the foot of the climb
PH = np.random.default_rng(5).uniform(0, math.tau, (len(ROCKS), 6)); tri = lambda v: np.abs((v / math.pi) % 2 - 1) * 2 - 1


def rock(x, z):
    """(height of the rock, how deep in a crack 0–1, share of the way up); −1e9 where there is none near"""
    x, z = np.asarray(x, float), np.asarray(z, float); H = np.full(x.shape, -1e9); crack, up = np.zeros(x.shape), np.zeros(x.shape)
    for (c, top, foot, w, sq, tn, prof, lean, n), p in zip(ROCKS, PH):
        dx, dz = x - c[0], z - c[1]; r0 = np.hypot(dx, dz) / w; near = r0 < 2.3; hd = np.exp(-(r0 / .4) ** 2); dx, dz = dx - lean[0] * hd, dz - lean[1] * hd
        u, v = dx * math.cos(tn) + dz * math.sin(tn), (dz * math.cos(tn) - dx * math.sin(tn)) / sq; th = np.arctan2(v, u); d = (np.abs(u / w) ** n + np.abs(v / w) ** n) ** (1 / n)
        big, small = tri(th * 3 + p[0]), tri(th * 7 + p[1] + d * .6); rib = 1 + (.10 * big + .06 * small + .03 * tri(th * 17 + p[2])) * np.clip(d * 2.4, 0, 1); t = d * rib; drop = np.interp(t, *prof); bed = 26.; h = top - (top - foot) * drop
        q = (h + .06 * u) / bed; h = h + bed * .34 * (S(.25, .75, q % 1) - (q % 1)) * np.clip(drop * 5, 0, 1); h = np.where(near, h, -1e9); k = h > H      # (beds: a step and a ledge every 26 m)
        H = np.where(k, h, H); crack = np.where(k, np.clip(-small - .2, 0, 1) * np.clip(t * 3 - .6, 0, 1), crack); up = np.where(k, 1 - drop, up)
    return H, crack, up


def shoulders(x, z, h):
    """The land raised under them, so the walls grow out of a mountain        pure"""
    x, z, h = np.asarray(x, float), np.asarray(z, float), np.asarray(h, float)
    for (c, top, foot, w, sq, tn, *_), p in zip(ROCKS, PH):
        dx, dz = x - c[0], z - c[1]; u, v = dx * math.cos(tn) + dz * math.sin(tn), (dz * math.cos(tn) - dx * math.sin(tn)) / sq; d = np.hypot(u, v) / (w * 1.15) * (1 + .10 * np.sin(np.arctan2(v, u) * 5 + p[3])); h = h + np.maximum(0, foot + .10 * (top - foot) - h) * np.exp(-d ** 2.2 * .75)
    return h
