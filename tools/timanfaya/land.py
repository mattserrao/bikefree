#!/usr/bin/env python3
"""The land: the island's real heights fitted to the drawn road, then the craters, La Geria's slopes, the frozen lava, the hill over the tunnel, El Golfo's cliff, lagoon and beach and the beds of the burning rivers of plan.py shaped into them.
One run writes everything, from the survey each time: routes/scenes/timanfaya-terrain.grid.bin.gz and routes/scenes/timanfaya-far.json.      python3 tools/timanfaya/land.py [--look picture.png]
The survey is the route's old baked ground (AWS Terrain Tiles), read out of the repository's history (commit 0cab564, 25 Dec 2026)."""
import base64, gzip, json, math, os, subprocess, sys, tempfile
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jokulsarlon.land import Line, S, soft
from paine.ground import noise
from timanfaya import plan
from timanfaya.plan import KX, KY, ROOT, ll, xy
W, E, SO, N = -12000., 10000., -8000., 14000.; CELL = 10.; OLD = '0cab564'
CFG = {'coarseM': 40, 'fineM': 1100, 'fineCellM': 10, 'floorM': -45}
fbm = lambda x, y, s, k: noise(x, y, s, k) * .6 + noise(x, y, s * .43, k + 200) * .3 + noise(x, y, s * .19, k + 300) * .15


def old(path): return subprocess.run(['git', 'show', f'{OLD}:{path}'], cwd=ROOT, capture_output=True, check=True).stdout
def road_line(): x, y, z = plan.road(); return Line(np.c_[x, y, z])
def coast_line(): return Line(soft(plan.COAST, 40))
def at(R, m, right=0.): i = int(np.clip(round(m / 5), 0, len(R.P) - 1)); g = R.g[i]; return R.P[i, 0] + g[1] * right, R.P[i, 1] - g[0] * right


def river(R):
    """the middle of the burning river, downstream: [x, y, half width, height of its surface]"""
    out = [(x, y, w, None) for x, y, w in plan.RIVER['head']]
    for m in np.arange(plan.RIVER['road'][0][0], plan.RIVER['road'][-1][0] - 1, -25.):
        q = np.array(plan.RIVER['road'][::-1], float); left, half = np.interp(m, q[:, 0], q[:, 1]), np.interp(m, q[:, 0], q[:, 2]); x, y = at(R, min(m, R.d[-1]), -left); out.append((x, y, half, R.P[int(np.clip(m / 5, 0, len(R.P) - 1)), 2] - 1.7))
    out += [(x, y, w, None) for x, y, w in plan.RIVER['tail']]; P = [list(p) for p in out]; d = np.r_[0, np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(P, P[1:])])]; k = [i for i, p in enumerate(P) if p[3] is not None]
    n0 = len(P) - 2; known_d, known_z = [d[i] for i in k] + [d[n0], d[-1]], [P[i][3] for i in k] + [13., .4]      # (it falls into the sea over a lip of its own)
    c = plan.cones()[0]; foot = float(R.near(np.array([c[1]]), np.array([c[2]]))[3][0, 2]) + 6; first = P[k[0]][3]
    for i, p in enumerate(P):
        if p[3] is None: p[3] = float(np.interp(d[i], known_d, known_z)) if i > k[0] else max(first + .5 * (k[0] - i), foot + float(cone(np.array([p[0]]), np.array([p[1]]), c, 0)[0][0]) - 1.)
    Q = soft(np.array(P, float), 15); Q[:, 0], Q[:, 1] = (ndimage.gaussian_filter1d(Q[:, k], 2.2, mode='nearest') for k in (0, 1)); return Q


def arm(R):
    q = plan.ARM; z = float(R.P[int(q['at'] / 5), 2]); pts = [(*at(R, q['at'], 0), q['half']) if p is None else (*at(R, p[0], -p[1]), p[2]) for p in q['line']]; P = soft(np.array(pts, float), 6); zr = R.near(P[:, 0], P[:, 1])[3][..., 2]; y = np.minimum.accumulate(np.minimum(z - 2.6, zr - 2.3 + 0 * z)); y[0] = z - 1.4; return np.c_[P, ndimage.gaussian_filter1d(y, 3, mode='nearest')]      # (it falls beside the road, always below it)


def cone(x, y, c, seed=0):
    """height of a crater's hill over its foot, and r / foot radius"""
    _, cx, cy, H, R, rc, deep, open_, *_ = c; dx, dy = x - cx, y - cy; r0 = np.hypot(dx, dy); a = np.arctan2(dx, dy); wob = 1 + .055 * np.sin(2 * a + seed * 1.7) + .04 * np.sin(3 * a + seed * 2.9) + .022 * np.sin(5 * a + seed * .7) + .012 * np.sin(9 * a + seed); r = r0 * wob; t = np.clip((r - rc) / (R - rc), 0, None)
    out = H * np.clip(1 - t, 0, 1) ** 1.22 + H * .05 * np.exp(-((r - rc) / (rc * .3)) ** 2) + H * .10 * np.sin(a * 2 + seed) * np.clip(1 - np.abs(r - rc) / rc, 0, 1)      # (a rim higher on one side)
    gull = noise(a * 60 + seed * 31, r * .35, 7, 60 + seed); out = out - H * .035 * np.clip(gull, 0, 1) * np.clip(1 - np.abs(t - .45) / .5, 0, 1); q = np.clip(r / rc, 0, 1); out = np.where(r < rc, out - deep * (1 - q ** 2.2), out)
    if open_ is not None:
        da = np.abs((np.degrees(a) - open_ + 180) % 360 - 180); w = 27 + 9 * noise(r, a * 0 + seed * 70, 90, 80 + seed); k = S(w + 13, w - 6, da) * S(rc * .25, rc * .7, r); floor = (H - deep) * np.clip(1 - np.clip(r - rc * .3, 0, None) / (R - rc * .3), 0, 1) ** 1.05; out = out + (np.minimum(out, floor) - out) * k
    return out, r / R


def shape(X, Y, h, coarse=False):
    """the survey → the ride's land, and the lake each cell lies in (1: El Golfo's lagoon)"""
    R = road_line(); r, m, side, P = R.near(X, Y); road = P[..., 2]
    # the survey, softened near the road, lifted or lowered to it
    soft_ = ndimage.gaussian_filter(np.maximum(h, 0), 26 if not coarse else 1.5); near = S(2600, 1500, r); base = h + (soft_ - h) * near; q = R.P[::20]; j = np.clip(np.round((Y[0, 0] - q[:, 1]) / abs(Y[1, 0] - Y[0, 0])).astype(int), 0, h.shape[0] - 1); i = np.clip(np.round((q[:, 0] - X[0, 0]) / (X[0, 1] - X[0, 0])).astype(int), 0, h.shape[1] - 1); d0 = q[:, 2] - soft_[j, i]
    # what belongs to a stretch of the road spreads softly into the land, or seams run through it where two parts of the road are equally near
    st = 1 if coarse else 10; xs, ys = X[::st, ::st], Y[::st, ::st]; qm = R.d[::20]; band = lambda a0, a1, b1, b0: S(a0, a1, qm) * S(b0, b1, qm)
    ta, tb = plan.TUNNEL; own = dict(fit=d0, z=q[:, 2], geria=band(1750, 2250, 4650, 5000), lava=band(4960, 5150, 7080, 7280), ash=band(15100, 15600, 17000, 17400), tube=band(ta - 46, ta + 4, tb - 6, tb + 44), down=band(11150, 11400, 12700, 13000), golfo=band(12780, 12960, 13560, 13680), north=band(14700, 15000, 16300, 16900), flat=np.interp(qm / 1000, [0, 1.5, 1.8, 7.0, 7.4, 10.2, 10.5, 12.0, 13.6, 14.6, 15.2, 16.8, 17.2, 20.2], [95, 95, 12, 12, 40, 40, 14, 14, 16, 40, 30, 30, 34, 60]))
    num = {k: np.zeros(xs.shape) for k in own}; den = np.zeros(xs.shape)
    for n, (a, b, _) in enumerate(q):
        w = 1 / ((xs - a) ** 2 + (ys - b) ** 2 + 90. ** 2) ** 1.9; den += w
        for k in own: num[k] += w * own[k][n]
    jj, ii = np.indices(h.shape); F = {k: ndimage.map_coordinates(v / den, [jj / st, ii / st], order=1, mode='nearest') for k, v in num.items()}; close = S(150, 45, r); direct = lambda k: np.interp(m, qm, own[k]); F = {k: v if k == 'fit' else v + (direct(k) - v) * close for k, v in F.items()}
    road0 = road; road = F['z'] + (road0 - F['z']) * close; h = base + F['fit'] * S(3600, 1300, r); km = m / 1000
    # low swells everywhere, none beside the road
    h = h + (2.6 * noise(X, Y, 150, 1) + 1.4 * noise(X, Y, 60, 2)) * S(16, 80, r) * near
    # Yaiza stands level; the ground beside the road follows it
    flat = F['flat']; k = S(flat * 2.1 + 40, flat, r); h = h + (road - .55 + (.6 * noise(X, Y, 48, 3) + .5) * S(9, 30, r) - h) * k
    g = S(676, 690, m) * S(790, 776, m) * (side > 0) * S(62, 48, r); h = h + (road_line().P[int(731 / 5), 2] - .75 - h) * g * S(4, 9, r)      # (the church square is level)
    # La Geria: ash slopes that rise from the road on both sides, so that the pits are seen one above the other
    g = F['geria']; up = np.where(side < 0, .175, .145) * np.clip(r - 13, 0, 330) * (1 + .22 * noise(X, Y, 260, 5)) + .05 * np.clip(r - 330, 0, 300); h = h + (np.maximum(h, road - .5 + up) - h) * g * S(620, 420, r)
    # the frozen sea: broken lava stands higher than the road from a few metres off, in swells and torn hollows
    g = F['lava']; swell = 1.7 + 2.5 * S(-.35, .55, noise(X, Y, 120, 6)) + 1.4 * noise(X, Y, 42, 7) - 3.4 * S(.32, .62, noise(X, Y, 210, 8)); h = h + (road - .4 + np.maximum(swell, -1.5) * S(11, 21, r) + .015 * np.clip(r - 30, 0, 600) - h) * g * S(700, 300, r)
    # ash plain before the fire: low, so that the mountain stands free
    g = F['ash']; h = h + (np.minimum(h, road + 1.5 + .012 * r) - h) * g * S(900, 500, r)
    # the craters
    foot = {}
    for n, c in enumerate(plan.cones()):
        z, u = cone(X, Y, c, n); inside = u < 1.25
        if not inside.any(): continue
        rr, mm, _, PP = R.near(np.array([c[1]]), np.array([c[2]])); b = float(PP[0, 2]) + (4 if c[0] != 'Caldera del Fuego' else 6); far_b = float(np.median(h[(u > .9) & (u < 1.1)])) if ((u > .9) & (u < 1.1)).any() else b; b = b if rr[0] < 1000 else far_b; foot[c[0]] = b; kk = S(1.24, .92, u); h = np.where(inside, h + (np.maximum(b + z, h * (1 - kk) + b * kk) - h) * kk * S(9, 40, r), h)
    # the hill the tunnel runs through; a trench is left along the road, roofed by the tunnel's own rock (lava-tube.js)
    a, b = plan.TUNNEL; g = F['tube'] * S(430, 200, r); hill = 21 + 6 * noise(X, Y, 130, 9) + 3 * noise(X, Y, 40, 10); h = h + (np.maximum(h, road + hill * S(330, 90, r)) - h) * g; la, lb = plan.LAKE; wide = 12 + 44 * S(la - 26, la + 14, m) * S(lb + 26, lb - 14, m) * (side < 0); h = h + (road - .55 - h) * S(wide + 7, wide, r) * S(a - 30, a - 5, m) * S(b + 30, b + 5, m); lake = S(la, la + 22, m) * S(lb, lb - 22, m) * (side < 0) * S(9, 13, r) * S(62, 52, r); h = h - 3.4 * lake
    # down to the sea: what lies before the rider never stands over the road
    g = F['down']; h = h + (np.minimum(h, road - .5 + .10 * np.clip(r - 14, 0, None)) - h) * g * S(700, 300, r)
    # El Golfo: a red wall on the land side, the sea side falls from the road to the lagoon, the beach and the rocks
    C = coast_line(); cr, _, cs, _ = C.near(X, Y); sea = -cr * cs      # (metres out to sea; under 0 on land)
    sea = sea + 16 * noise(X, Y, 190, 21) + 6 * noise(X, Y, 70, 22); g = F['golfo'] * (side > 0); wall = 44 + 10 * noise(X, Y, 160, 23) + 4 * noise(X, Y, 45, 24); h = h + (np.maximum(h, road + wall * S(13, 27, r) + .05 * np.clip(r - 30, 0, 400)) - h) * g * S(560, 260, r)
    g = S(12600, 12900, m) * S(15200, 14900, m) * (side < 0); drop = 3. * np.logaddexp((road - .5 - .98 * np.clip(r - 8.4, 0, None)) / 3., (2.6 + 2.6 * S(95, 45, r) + 1.2 * noise(X, Y, 40, 25)) / 3.); h = h + (np.minimum(h, drop) - h) * g
    g2 = F['north'] * (side < 0) * S(2600, 1500, r); h = h + (np.minimum(h, np.maximum(road - 1.0 - .035 * np.clip(r - 14, 0, None), 3)) - h) * g2      # (open to the north-west: the lava's way into the sea is seen)
    inland = np.clip(-sea, 0, None); h = np.where(sea < 0, np.minimum(h, np.maximum(.25 + .055 * np.minimum(inland, 60) + np.maximum(inland - 60, 0) * .42, 0) + (r < 60) * 90 * S(60, 20, r)), h); h = np.where(sea >= 0, -(1. + np.minimum(sea * .07, 34)), np.maximum(h, .2 + 1.5 * S(10, 45, inland)))
    # the salt pans' terrace: level, the ground round it never in the way of the eye from the road above
    q = plan.SALT; a = math.radians(q['head']); dx, dy = X - q['c'][0], Y - q['c'][1]; u = np.abs(dx * math.sin(a) + dy * math.cos(a)) - q['half'][0]; v = np.abs(dx * math.cos(a) - dy * math.sin(a)) - q['half'][1]; out = np.hypot(np.clip(u, 0, None), np.clip(v, 0, None)); lvl = q['level'] - .7
    bowl = np.maximum(lvl + .07 * out, (road_line().near(X, Y)[3][..., 2] - .6 - .8 * np.clip(r - 10, 0, None))); h = np.where((sea < 0) & (out < 380), h + (np.clip(h, lvl - .45 * out, np.maximum(bowl, lvl)) - h) * S(380, 260, out) * S(6, 11, r) * (side < 0), h); h = np.where((out < 9) & (r > 12), lvl, h)
    ids = np.zeros(h.shape, np.uint8); L = plan.LAGOON; cx, cy = L['c']; ex, ey = L['half']; tw = .10; u = np.hypot(((X - cx) + (Y - cy) * tw) / (ex * (1 + .20 * np.sin((Y - cy) / 47))), (Y - cy) / ey) + .05 * noise(X, Y, 30, 26); w = (u < 1) & (sea < -6); ids[w] = 1; h = np.where(w, L['level'] - .5 - np.minimum(4.5 * (1 - u), 3.2), h); h = np.where(~w & (u < 1.45) & (sea < -4), np.clip(h, L['level'] + .35, None), h)
    # the beds of the burning rivers, with banks of crust
    for q in (river(R), arm(R)):
        V = Line(q); d, along, _, Q = V.near(X, Y); half, z = Q[..., 2], Q[..., 3]; mine = R.near(Q[..., 0], Q[..., 1])[0] if False else None; k = S(half + 13, half + 1.5, d) * S(7.2, 10.5, r) if len(q) > 40 and q[0, 3] > 280 else S(half + 16, half + 6, d); low = z - 1.6 + (1.9 if q[0, 3] > 280 else 1.2) * S(half * .8, half + 6, d); h = np.where(sea < 0, h + (low - h) * k, h)
    # the road's own bed
    road = road0
    arm_gap = np.abs(m - plan.ARM['at']) < 14; keep = S(13, 7.5, r) * ~arm_gap * (sea < 0); h = h + (road - .55 - h) * keep
    return h, ids


def survey(X, Y):
    from citylib.grid_edit import Grid
    p = os.path.join(tempfile.mkdtemp(), 'old.grid.bin.gz'); open(p, 'wb').write(old('routes/scenes/timanfaya-terrain.grid.bin.gz')); G = Grid(p); H, c = G.H, G.coarse; la, lo = ll(X, Y); v, u = (H['north'] - la) / (H['north'] - H['south']) * (c.shape[0] - 1), (lo - H['west']) / (H['east'] - H['west']) * (c.shape[1] - 1)
    out = ndimage.map_coordinates(c, [np.clip(v, 0, c.shape[0] - 1), np.clip(u, 0, c.shape[1] - 1)], order=1); return np.where((u < 0) | (v < 0) | (u > c.shape[1] - 1) | (v > c.shape[0] - 1), -30, out)


def near_land():
    import build_terrain_grid as B
    n, west = ll(W, N); so, ea = ll(E, SO); nx, ny = int((E - W) / CELL) + 1, int((N - SO) / CELL) + 1; X, Y = np.meshgrid(np.linspace(W, E, nx), np.linspace(N, SO, ny)); h, ids = shape(X, Y, survey(X, Y)); R = road_line(); pts = np.array([ll(x, y) for x, y in R.P[::2, :2]])
    lakes = [{'id': 1, 'level': plan.LAGOON['level'], 'areaHa': round(float((ids == 1).sum()) * CELL * CELL / 1e4, 1), 'name': 'Charco de los Clicos'}]
    class Raw: sample = staticmethod(lambda a, b: np.full(np.shape(a), 1e4))
    try: B.finish('timanfaya', CFG, pts, '<x lat="1.0" lon="1.0"><ele>1.0</ele>', Raw, h, float(n), float(west), float(so), float(ea), nx, ny, KY, KX, ids, lakes)
    except IndexError as e: print('(report skipped)', e)
    return X, Y, h, ids


def far_land():
    d = json.loads(old('routes/scenes/timanfaya-far.json')); n = d['n']; h = np.frombuffer(base64.b64decode(d['h']), '<i2').reshape(n, n).astype(float) + d['base']; q = (np.arange(n) - (n - 1) / 2) * d['cellM']; cx, cy = xy(*d['center']); X, Y = np.meshgrid(q + cx, cy - q)
    # (which way its rows run: the old grid says)
    s = survey(X, Y); ok = s > 5; a, b = np.abs(h - s)[ok].mean(), np.abs(h[::-1] - s)[ok].mean(); print('far rows', round(a, 1), round(b, 1)); flip = b < a; h = h[::-1] if flip else h
    near = (np.abs(X + 1000) < 8000) & (np.abs(Y - 3000) < 8000); j0, j1 = np.where(near.any(1))[0][[0, -1]]; i0, i1 = np.where(near.any(0))[0][[0, -1]]; b = np.s_[j0:j1 + 1, i0:i1 + 1]; g, _ = shape(X[b], Y[b], h[b], coarse=True); r = road_line().near(X[b], Y[b])[0]; h[b] = np.maximum(g - 14 * S(1500, 400, r), 0); h = h[::-1] if flip else h
    d['base'] = 0.0; d['h'] = base64.b64encode(np.clip(np.round(h), 0, 32767).astype('<i2').tobytes()).decode(); d['note'] = 'GENERATED by tools/timanfaya/land.py: the island beyond the route’s ground, with its craters'; d.pop('edits', None); json.dump(d, open(os.path.join(ROOT, 'routes/scenes/timanfaya-far.json'), 'w'), separators=(',', ':')); print('far land', n, d['cellM'], h.min(), h.max())


def picture(X, Y, h, ids, box, path, s=.16):
    from PIL import Image, ImageDraw
    x0, x1, y0, y1 = box; a, b, c, d = int((x0 - W) / CELL), int((x1 - W) / CELL), int((N - y1) / CELL), int((N - y0) / CELL); H, I = h[c:d, a:b], ids[c:d, a:b]; gy, gx = np.gradient(H, CELL); sh = np.clip(.62 + (gx - gy) * 1.2, .05, 1.25); im = np.stack([sh * (95 + np.clip(H, 0, 600) / 5)] * 3, -1); im[(H < 0) & (I == 0)] = (45, 75, 130); im[I > 0] = (70, 190, 110)
    im = Image.fromarray(im.clip(0, 255).astype('uint8')).resize((int((x1 - x0) * s), int((y1 - y0) * s))); g = ImageDraw.Draw(im); R = road_line(); p = lambda x, y: ((x - x0) * s, (y1 - y) * s); g.line([p(*q) for q in R.P[:, :2]], fill=(255, 220, 60), width=2); [g.line([p(*q) for q in L[:, :2]], fill=(255, 70, 20), width=2) for L in (river(R), arm(R))]
    for k in range(0, len(R.P), 200): g.text(p(*R.P[k, :2]), str(k // 200), fill=(120, 255, 255))
    im.save(path)


if __name__ == '__main__':
    X, Y, h, ids = near_land(); far_land()
    if '--look' in sys.argv: o = sys.argv[sys.argv.index('--look') + 1]; picture(X, Y, h, ids, (-6600, 4000, -1600, 8000), o)
