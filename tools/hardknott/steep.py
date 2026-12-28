#!/usr/bin/env python3
"""[hardknott, second round, 28 Dec 2026] The fells made as steep and as rocky as the road is (the owner's choice), over the land that ground.py shaped:
  near    both sides of the two passes drawn nearer to the road and taller, the valley floors as they were
  crags   the steeper slopes broken by walls of rock, each some hundred metres long, grass and scree between them (rock_kit.py stands sculpted rock before each: crags.json)
  open    the sight lines that the ride lives on stay free: up to the wall of hairpins, over to the Scafells, down into Eskdale
  finish  what stands between Boot and the Hardknott is let down
Run once over the land of the first round (tools/hardknott/build.sh takes that from the repository and does the rest):   python3 tools/hardknott/steep.py"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from hardknott.ground import PATH, FORT, S, full, noise
from hardknott import way
NOTE = 'tools/hardknott/steep.py'; LINES = os.path.join(way.ROOT, 'tools/hardknott/crags.json'); BED = 34.      # (metres from the foot of one crag to the foot of the next above it)
tab = lambda T, m: np.interp(m, *np.array(T, float).T)
# metre of the ride: how far each side of the valley is drawn towards the road, and how much taller it stands
NEAR_R = [(9300, 0), (10200, 70), (11000, 150), (12200, 150), (13000, 210), (15400, 230), (16300, 120), (17000, 90), (17900, 40), (18300, 0)]
NEAR_L = [(9300, 0), (10200, 60), (11000, 140), (12000, 120), (13000, 110), (14200, 170), (15600, 200), (16600, 120), (17600, 120), (19300, 150), (20600, 120), (21600, 60), (22600, 0)]
TALL_R = [(9300, 1), (10400, 1.25), (11600, 1.4), (12600, 1.45), (15200, 1.5), (16400, 1.35), (17800, 1.2), (18300, 1)]
TALL_L = [(9300, 1), (10400, 1.25), (11600, 1.35), (12600, 1.45), (15400, 1.45), (16600, 1.35), (18000, 1.4), (20400, 1.4), (22000, 1.15), (23000, 1)]


# the legs of the two stacks: from, to, the side on which each falls (−1 left); a wall holds every one of them up (rocks.py)
LEGS = [(16600, 16777, -1), (16777, 16908, 1), (16908, 17021, -1), (17021, 17138, 1), (17138, 17278, -1), (17278, 17440, 1), (18216, 18308, 1), (18308, 18452, -1), (18452, 18578, 1), (18578, 18707, -1), (18707, 18843, 1), (18843, 18962, -1)]
TIPS = [b for (_, b, _), (a, *_) in zip(LEGS, LEGS[1:]) if a == b]
def falls(m, side): return np.max([(m >= a) & (m < b) & (side == s) for a, b, s in LEGS], 0).astype(float)


class Land:
    """the whole land as one ten-metre sheet, with its places on the plan"""
    def __init__(s, G):
        H = s.H = G.H; s.A = full(G); ny, nx = s.A.shape; s.x, s.z = way.xz(np.linspace(H['north'], H['south'], ny), np.linspace(H['west'], H['east'], nx))
    def ij(s, x, z): return (np.asarray(z, float) - s.z[0]) / (s.z[-1] - s.z[0]) * (len(s.z) - 1), (np.asarray(x, float) - s.x[0]) / (s.x[-1] - s.x[0]) * (len(s.x) - 1)
    def at(s, x, z): j, i = s.ij(x, z); q = map_coordinates(s.A, [np.atleast_1d(j), np.atleast_1d(i)], order=1, mode='nearest'); return q if np.ndim(j) else q[0]
    def box(s, x0, x1, z0, z1): (j0, j1), (i0, i1) = (np.clip(np.round(v).astype(int), 0, n - 1) for v, n in zip(s.ij(np.array([x0, x1]), np.array([z0, z1])), s.A.shape)); return np.s_[j0:j1 + 1, i0:i1 + 1]


def fan(x, z, m, b0, b1, d1, soft=5.):
    """0–1: how far a place lies in what the rider at metre m sees between two bearings, out to d1"""
    X, Z = way.plan(m); d = np.hypot(x - X, z - Z); g = np.degrees(np.arctan2(x - X, -(z - Z))) % 360; mid, half = (b0 + b1) / 2, (b1 - b0) / 2; off = np.abs((g - mid + 180) % 360 - 180); return S(half + soft, half, off) * S(d1 * 1.12, d1, d), d


def near(L):
    s = L.box(-8200, 3900, -3000, 4200); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s].copy(); r, m, side, e = way.near(x, z); right = z < np.interp(x, way.X[::-40], way.Z[::-40])      # (the road runs west: its right hand is the north)
    k = S(40, 170, r) * S(2300, 1300, r); sh = gaussian_filter(np.where(right, -tab(NEAR_R, m), tab(NEAR_L, m)) * k, 9); B = L.at(x, z + sh)
    floor = gaussian_filter(e, 14); t = gaussian_filter(np.where(right, tab(TALL_R, m), tab(TALL_L, m)), 9); t = 1 + (t - 1) * S(70, 330, r) * S(2600, 1500, r); B = np.where(B > floor, floor + (B - floor) * t, B)
    # the two stacks of hairpins and the fort keep the ground they were given; so do the river's flat and everything within forty metres of the road
    keep = np.maximum.reduce([S(330, 170, np.hypot((x + 3890) / 1.0, z - 1060)), S(360, 190, np.hypot(x + 4960, z - 1150)), S(330, 200, np.hypot(*(np.array(way.plan(FORT['m'], FORT['right']))[:, None, None] - np.stack((x, z)))))]); keep = np.maximum(keep, S(60, 34, r)); B = B + (A - B) * keep; B = gaussian_filter(B, 1.2) * S(40, 90, r) + B * (1 - S(40, 90, r)); L.A[s] = B; return s, x, z, r, m, side, e, keep


def openings(L, s, x, z, r, e):
    """from the valley the whole wall of hairpins shows: nothing that was drawn nearer may stand before it; nor before the Scafells on the way down"""
    A = L.A[s]; B = A.copy()
    for m in range(15000, 16620, 60):
        for X, Z, Y in ((-3735, 1000, 262), (-3930, 1180, 330), (-4040, 940, 372)):
            ex, ez = way.plan(m); ey = way.ele(m) + 1.6; D = math.hypot(X - ex, Z - ez); d = np.hypot(x - ex, z - ez); g = np.degrees(np.arctan2(x - ex, -(z - ez))) % 360; w = math.degrees(math.atan2(X - ex, -(Z - ez))) % 360; off = np.abs((g - w + 180) % 360 - 180); on = S(7, 4, off) * S(18, 40, d) * S(D - 120, D - 190, d); B = np.minimum(B, np.where(on > 0, A + (np.minimum(A, ey + (Y - 14 - ey) * d / D) - A) * on, A))
    B = np.maximum(B, np.minimum(A, e - .4 - .10 * np.maximum(0, r - 8) - 40 * S(60, 110, r)))      # (the road never rides a causeway)
    L.A[s] = np.where(np.abs(B - A) > .01, gaussian_filter(B, 1.2) * S(10, 40, r) + B * (1 - S(10, 40, r)), B)


def ladder(L):
    """the hairpins: on its falling side the land drops five metres right behind the wall of every leg, on the other it comes in as a bank"""
    s = L.box(-5300, -3500, 750, 1450); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r, m, side, e = way.near(x, z); B = A.copy(); fall = falls(m, side)
    k = np.max([S(a - 6, a + 30, m) * S(b + 6, b - 30, m) for a, b, _ in LEGS], 0) * np.min([S(9, 30, np.abs(m - q)) for q in TIPS], 0); deep = k * fall * S(46, 24, r); B = B - np.maximum(0, B - (e - 4.6 - .10 * r)) * deep * S(4, 8, r); up = k * (1 - fall) * S(17, 11, r); B = B + (np.maximum(B, e + 1.2 + .10 * r) - B) * up; A[:] = B


FORCE = dict(m=6690, foot=17., lip=35., low=1.2, high=17.5)      # the waterfall in the oakwood: metres right of the road, heights over it
def force(L):
    """the bank at the inside of the bend cut back to a wall, sixteen metres high, a level floor before it"""
    cx, cz = way.plan(FORCE['m'], 40); s = L.box(cx - 130, cx + 130, cz - 130, cz + 130); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; i = way.idx(FORCE['m']); X, Z, e = way.X[i], way.Z[i], way.Y[i]; u = (x - X) * way.FX[i] + (z - Z) * way.FZ[i]; o = -(x - X) * way.FZ[i] + (z - Z) * way.FX[i]
    line = e + np.interp(o, [6, 12, FORCE['foot'] - 2, FORCE['lip'] - 4, 60, 95], [.2, FORCE['low'] - .8, FORCE['low'] - 1.4, FORCE['high'] - 3.2, 24, 36]); k = S(34, 17, np.abs(u)) * S(7, 11, o) * S(100, 70, o) * S(6, 9, way.near(x, z)[0]); A[:] = A + (line - A) * k


SEATS = [(5395, -21, 15, 9, 1.0), (5361, -34, 13, 10, 1.2), (5435, -38, 16, 12, 1.4), (4720, -13.5, 8.5, 5, .5), (17644, -7.5, 34, 3.4, -.15)]      # level ground: metre, metres right (− left), half its length along the road, half its depth, how high over the road: quarry, its tips, the burner's camp, where the old cars stand
def seats(L):
    for m, l, a, b, up in SEATS:
        cx, cz = way.plan(m, l); s = L.box(cx - 90, cx + 90, cz - 90, cz + 90); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; i = way.idx(m); u = (x - cx) * way.FX[i] + (z - cz) * way.FZ[i]; o = -(x - cx) * way.FZ[i] + (z - cz) * way.FX[i]; r, mm, sd, e = way.near(x, z); d = np.hypot(np.maximum(0, np.abs(u) - a), np.maximum(0, np.abs(o) - b)); y = way.Y[i] + up if m < 17000 else e + up; A[:] = A + (y - A) * S(17, 4, d) * S(5, 8, r)


def slots(L):
    """the first round cut the sight lines to the Scafells as three narrow trenches north of the lower hairpins: one wide hollow instead"""
    from scipy.ndimage import minimum_filter
    s = L.box(-5700, -4300, -700, 1130); x, z = np.meshgrid(L.x[s[1]], L.z[s[0]]); A = L.A[s]; r = way.near(x, z)[0]; low = gaussian_filter(minimum_filter(A, 19), 7); on = S(-5420, -5130, x) * S(-4640, -4800, x) * S(-560, -200, z) * S(16, 60, r); A[:] = A + (np.minimum(A, low + 2.) - A) * on; k = S(-5560, -5400, x) * S(-4440, -4600, x) * S(-700, -500, z) * S(14, 30, r); A[:] = A + (gaussian_filter(A, 3.2) - A) * k      # (and nothing left standing between them)


def crags(L, s, x, z, r, m, side, keep):
    """walls of rock, broken off and set back from each other: only where the slope is steep enough, and never in one line for long"""
    from skimage.measure import find_contours
    A = L.A[s]; q = A + 13 * noise(A.shape, 30, 15) + 6 * noise(A.shape, 12, 16) + .05 * x - .03 * z; slope = gaussian_filter(np.hypot(*np.gradient(gaussian_filter(A, 3), 10.)), 3)
    on = S(9900, 10500, m) * S(21400, 20300, m) * S(.24, .40, slope) * S(56, 96, r) * S(1500, 1150, r) * (1 - keep) * S(.02, .38, noise(A.shape, 26, 17) + .35 * noise(A.shape, 11, 18) + .30 * S(.50, .80, slope)); on = on * (A < 760)
    f = q / BED; j = np.floor(f); u = f - j; g = np.where(u < .62, .40 * u / .62, .40 + .60 * S(0, 1, (u - .62) / .38)); C = (j + g) * BED; B = A + (C - q) * on; L.A[s] = B; out = []
    for j in range(int(f.min()), int(f.max()) + 1):
        for c in find_contours(f, j + .80, mask=on > .5):
            X, Z = np.interp(c[:, 1], range(x.shape[1]), x[0]), np.interp(c[:, 0], range(x.shape[0]), z[:, 0])
            if np.hypot(np.diff(X), np.diff(Z)).sum() > 60: out.append([[round(float(a), 1), round(float(b), 1)] for a, b in zip(X, Z)])
    json.dump(out, open(LINES, 'w'), separators=(',', ':')); print(len(out), 'lines of crag,', round(sum(np.hypot(*np.diff(np.array(c), axis=0).T).sum() for c in out)), 'm')


def shape(L):
    A0 = L.A.copy(); s, x, z, r, m, side, e, keep = near(L); openings(L, s, x, z, r, e); slots(L); ladder(L); force(L); seats(L); crags(L, s, x, z, r, m, side, keep); A = L.A[s]; A[:] = np.where((r < 10) & (A > e - .3), e - .3, A); from scipy.ndimage import median_filter; M = median_filter(A, 5); A[:] = np.where((np.abs(A - M) > 9) & (r > 14) & (np.abs(x - way.plan(FORCE['m'])[0]) > 150), M, A); wet = np.hypot(*np.gradient(A0)) < 1e-6;      # (no lone needles)
    from scipy.ndimage import binary_opening; wet = binary_opening(wet, iterations=2); L.A[:] = np.where(wet, A0, L.A); return A0      # (water: level over a stretch, not one flat cell on a hillside)


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already steep: start from the land of the first round (tools/hardknott/build.sh)'
    L = Land(G); A0 = shape(L); D = L.A - A0; H = G.H; ny, nx = D.shape
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); print('raised', D.max().round(), 'lowered', D.min().round(), 'top', L.A.max().round()); G.save(NOTE)
