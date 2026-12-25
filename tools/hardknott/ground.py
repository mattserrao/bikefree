#!/usr/bin/env python3
"""[hardknott treatment, 25 Dec 2026] The land of the ride. The survey is a blank between Wrynose Bridge and Eskdale (smooth, with a step where it meets the good data); here it gets the fells it should have:
  seams     the step is spread over two hundred metres
  passes    the fellside rises and falls under the two stacks of hairpins (plan.py): the land is drawn as a skin over the road's own heights
  crags     Lakeland's broken ground: knolls and ledges with a steep front, everywhere above the valley floors, none near the road or on water
  fort      a shelf right above the road, tipped a little towards it
  scafells  the highest ground in England, three kilometres nearer (the owner's choice): Slight Side, Scafell, the notch of Mickledore, Scafell Pike, Ill Crag, their crags turned to the road
Run once after  python3 tools/build_terrain_grid.py hardknott  (it refuses a second time):   python3 tools/hardknott/ground.py"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from scipy.ndimage import median_filter, binary_dilation, binary_opening, binary_closing, distance_transform_edt, gaussian_filter, map_coordinates, uniform_filter, label
from scipy.sparse import lil_matrix, csr_matrix, coo_matrix
from scipy.sparse.linalg import spsolve
from hardknott import way
PATH = os.path.join(way.ROOT, 'routes/scenes/hardknott-terrain.grid.bin.gz'); FAR = os.path.join(way.ROOT, 'routes/scenes/hardknott-far.json'); NOTE = 'tools/hardknott/ground.py'
FORT = dict(m=19360, right=101, half=66, up=5.6, tip=.075)      # where its middle lies: metre, metres right of the road, half its side, its south wall over the road, how it tips


def S(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def full(G):
    F = G.H['fine']; ny, nx, B = F['ny'], F['nx'], F['block']; A = map_coordinates(G.coarse, np.mgrid[0:ny, 0:nx] / G.H['coarse']['step'], order=1, mode='nearest')
    for k, b in enumerate(F['blocks']): j, i = b // F['bnx'] * B, b % F['bnx'] * B; e = A[j:j + B + 1, i:i + B + 1]; e[:] = G.fine[k][:e.shape[0], :e.shape[1]]
    return A


def noise(shape, cells, seed):
    """soft noise, about −1…1, its lumps `cells` cells wide        pure"""
    n = gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


def seams(A, wet):
    """where smooth filler meets the survey: the step spread out"""
    fine = uniform_filter((A - gaussian_filter(A, 2)) ** 2, 25) ** .5; blank = binary_opening(binary_closing(fine < .55, iterations=6), iterations=14) & (gaussian_filter(A, 4) > 95); edge = binary_dilation(blank) ^ blank; d = distance_transform_edt(~edge) * 10
    spike = A - median_filter(A, 7); A = np.where((np.abs(spike) > 2) & (d < 260) & ~wet, A - spike, A); k = S(230, 40, d) * ~wet; k = gaussian_filter(k, 3); return A + (gaussian_filter(A, 9) - A) * k, blank


def skin(A, x, z, r, m, e, box, spans, reach):
    """the land over a stretch of road drawn afresh: its own heights at the road, the old land's `reach` metres out, a soap film between"""
    j0, j1, i0, i1 = box; B = A[j0:j1, i0:i1].copy(); R, M, E = r[j0:j1, i0:i1], m[j0:j1, i0:i1], e[j0:j1, i0:i1]; inside = np.zeros(B.shape, bool)
    for (a, b), q in zip(spans, reach): inside |= (M > a) & (M < b) & (R < q)
    road = R < 9; free = inside & ~road; n = int(free.sum()); num = -np.ones(B.shape, int); num[free] = np.arange(n); fixed = np.where(road, E - .35, B); I, J = np.nonzero(free); rows, cols, rhs = [], [], np.zeros(n); me = num[I, J]
    for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        a, b = np.clip(I + dj, 0, B.shape[0] - 1), np.clip(J + di, 0, B.shape[1] - 1); q = num[a, b]; on = q >= 0; rows.append(me[on]); cols.append(q[on]); rhs[me[~on]] += fixed[a, b][~on]
    L = coo_matrix((np.full(sum(map(len, rows)), -1.), (np.concatenate(rows), np.concatenate(cols))), (n, n)).tocsr(); L.setdiag(4.); B[free] = spsolve(L.tocsc(), rhs); B[road & inside] = fixed[road & inside]; out = A.copy(); out[j0:j1, i0:i1] = B; return out


def crags(A, blank, r, wet, up):
    """knolls with a steep front and a grassy back, in three sizes; the big ones only on the blank fells        pure but for its seeds"""
    s = A.shape; gz, gx = np.gradient(gaussian_filter(A, 5), 10.); slope = np.hypot(gx, gz); warp = noise(s, 26, 5) * .35
    a = S(.10, .20, noise(s, 24, 11) + warp) * (11 + 6 * noise(s, 60, 12)); b = S(.12, .24, noise(s, 13, 21) + .25 * noise(s, 5, 22)) * 6.5; c = S(.2, .42, noise(s, 6.5, 31)) * 2.6; roll = 3.2 * noise(s, 34, 41) + 1.5 * noise(s, 12, 42)
    fell = S(150, 235, A) * S(.06, .17, slope); full_ = gaussian_filter(blank.astype(float), 8); k = fell * (.16 + .84 * full_) * S(16, 62, r) * ~wet; near = S(16, 90, r); return A + gaussian_filter((a * near + b + c + roll) * k, .7) + up * 0


def scafells(A, x, z):
    """the mountain itself is a model (scafell.py): here the land rises under it to its own shape, softened, and stays a little below its skin"""
    from hardknott import scafell; x0, z0, H, _, c = scafell.heights(); H = gaussian_filter(H, 5); on = (x > x0 + 20) & (x < x0 + (H.shape[1] - 3) * c) & (z > z0 + 20) & (z < z0 + (H.shape[0] - 3) * c); q = map_coordinates(H, [(z[on] - z0) / c, (x[on] - x0) / c], order=1); o = A.copy(); base = A[on]; edge = np.minimum(np.minimum(x[on] - x0, x0 + H.shape[1] * c - x[on]), np.minimum(z[on] - z0, z0 + H.shape[0] * c - z[on]))
    q = q - 46 * S(400, 520, q); k = 16.; near = (np.abs(x - scafell.MID[0]) < 1700) & (np.abs(z - scafell.MID[1]) < 1150); h = np.maximum(base, q) + k * np.log1p(np.exp(-np.abs(base - q) / k)); o[on] = base + (h - base) * S(0, 160, edge) * (q > base - 90); return gaussian_filter(o, .8) * near + o * ~near


def fort(A, x, z):
    m, h = FORT['m'], FORT['half']; cx, cz = way.plan(m, FORT['right']); i = way.idx(m); u = (x - cx) * way.FX[i] + (z - cz) * way.FZ[i]; v = -(x - cx) * way.FZ[i] + (z - cz) * way.FX[i]      # (along the road, away from it)
    top = way.Y[i] + FORT['up'] + FORT['tip'] * (v + h); d = np.maximum(0, np.maximum(np.abs(u), np.abs(v)) - h - 5); A = A + (top - A) * S(46, 4, d) * (v > -h - 34)
    # beyond it the shelf falls away, so that the Scafells stand over its far wall
    w = (v > h) & (v < 900) & (np.abs(u) < 420); line = top - 2 - .035 * (v - h); k = w * S(420, 240, np.abs(u)) * S(0, 60, v - h) * S(900, 700, v); return np.where(k > 0, A + (np.minimum(A, line) - A) * k, A)



def windows(A, x, z, r):
    """The legs of the lower stack that run north look at the Scafells: the shoulder of the hill in that line is taken down, wide and soft, a little under the eye"""
    B = A
    for m, a, b, rise in ((18420, 330., 357., .035), (18660, 331., 358., .03), (18905, 333., 358., .03)):
        X, Z = way.plan(m); y = float(way.Y[way.idx(m)]) - 1.5; d = np.hypot(x - X, z - Z); g = (np.degrees(np.arctan2(x - X, -(z - Z))) + 360) % 360; w = np.degrees(np.arctan2(90., np.maximum(d, 60.))); on = S(a - w, a, g) * S(b + 3.2 * w, b, g) * S(24, 60, d) * S(1500, 1100, d) * S(9, 30, r); line = y + rise * d; over = np.maximum(0, B - line); B = B - over * on
    # from the finish at Boot the Scafells look over the low hill behind the village
    X, Z = way.plan(way.END - 20); y = float(way.Y[-1]) + 16; d = np.hypot(x - X, z - Z); g = (np.degrees(np.arctan2(x - X, -(z - Z))) + 360) % 360; on = S(20, 30, g) * S(64, 54, g) * S(120, 420, d) * S(5200, 3600, d); over = np.maximum(0, B - (y + .058 * d)); B = B - over * on
    return np.where(np.abs(B - A) > .01, gaussian_filter(B, 1.4) * S(10, 40, r) + B * (1 - S(10, 40, r)), B)


def shape(G):
    H = G.H; A0 = full(G); ny, nx = A0.shape; la = np.linspace(H['north'], H['south'], ny)[:, None]; lo = np.linspace(H['west'], H['east'], nx)[None]; x, z = way.xz(np.broadcast_to(la, A0.shape), np.broadcast_to(lo, A0.shape)); r, m, side, e = way.near(x, z)
    flat = np.hypot(*np.gradient(A0)) < 1e-6; lab, n = label(flat); size = np.bincount(lab.ravel()); wet = binary_dilation((size[lab] > 60) & (lab > 0), iterations=2)
    A, blank = seams(A0, wet); J = lambda q: int(np.argmin(np.abs(z[:, 0] - q))); I = lambda q: int(np.argmin(np.abs(x[0] - q)))
    A = skin(A, x, z, r, m, e, (J(300), J(2100), I(-6200), I(-3200)), [(16560, 17420), (17380, 18160), (18120, 19000), (18960, 19700)], (260, 380, 300, 150)); A = windows(A, x, z, r); A = fort(A, x, z)
    B = windows(crags(scafells(A, x, z), blank, r, wet, 0), x, z, r)
    # the fort's own ground and the hairpins stay clean
    keep = np.maximum(S(130, 84, np.hypot(*(np.array(way.plan(FORT['m'], FORT['right']))[:, None, None] - np.stack((x, z))))), 0); B = B + (A - B) * keep
    for _ in range(5): sl = np.hypot(*np.gradient(B, 10.)); B = B + (gaussian_filter(B, 1.6) - B) * gaussian_filter(S(1.05, 1.5, sl) * S(14, 30, r) * (r < 900), 1.) * (z > -900)      # (no sheer facets beside the road: the grid's ten metres can't draw them)
    # in the valleys the banks beside the road are grass, not cuttings: no steeper than a cow can stand on
    for a, b, k in ((700, 10350, .42), (10190, 11400, .85), (11230, 11580, .5), (11420, 12200, .85), (12040, 12960, .30), (12640, 14460, np.where(side > 0, .13, .40)), (14140, 16480, np.where(side > 0, .12, .28)), (19640, 24200, .36), (21300, 22120, np.where(side > 0, .36, -.03))):      # (beyond the Duddon lower still: a beck in a meadow, no gorge)
        on = S(a, a + 160, m) * S(b, b - 160, m) * (r < 90); line = e + .4 + k * np.maximum(0, r - 7) + .0035 * np.maximum(0, r - 40) ** 2; over = np.maximum(0, B - line); B = B - over * on
    B = np.where((r < 10) & (B > e - .3), e - .3, B)      # nothing comes up through the road
    low = ((m > 6150) & (m < 6460) | (m > 10900) & (m < 11060)) & (r < 26); B = np.where(low, np.maximum(B, e - .5 - .34 * np.maximum(0, r - 5)), B)      # no step where the bank falls away
    # before the fort the spur on its side of the road is a level meadow, so that its walls stand free from three hundred metres off
    on = S(18890, 18990, m) * S(19420, 19320, m) * (side > 0) * S(330, 190, r); over = np.maximum(0, B - (e + .7 + .012 * r)) * S(60, 100, np.hypot(*(np.array(way.plan(FORT['m'], FORT['right']))[:, None, None] - np.stack((x, z))))); B = B - over * on
    B = np.where(r < 120, gaussian_filter(B, .7) * S(8, 16, r) * S(120, 80, r) + B * (1 - S(8, 16, r) * S(120, 80, r)), B)
    B = np.where(wet, A0, B); return A0, B, (x, z, r, m, e, blank)


if __name__ == '__main__':
    G = Grid(PATH); assert NOTE not in G.H.get('provenance', {}).get('edits', []), 'already shaped: build the grid again first (tools/build_terrain_grid.py hardknott)'
    A0, B, (x, z, r, m, e, blank) = shape(G); D = B - A0; H = G.H; ny, nx = D.shape
    # the grid keeps its heights in tenths over a base: a summit above the old highest needs room (65535 steps)
    G.each(lambda h, la, lo: h + map_coordinates(D, [(H['north'] - np.broadcast_to(la, h.shape)) / (H['north'] - H['south']) * (ny - 1), (np.broadcast_to(lo, h.shape) - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1, mode='nearest')); print('blank', f'{blank.mean():.2f}', 'raised', D.max().round(), 'lowered', D.min().round(), 'top', B.max().round(), 'scale', H['scale'], H['base']); G.save(NOTE)
    f = json.load(open(FAR)); print({k: (v if not isinstance(v, (list, str)) else len(v)) for k, v in f.items()})
