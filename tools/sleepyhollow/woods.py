"""[sleepy hollow, 28 Dec 2026] Every tree by its own place: thick in the hollow and along the chase, orchards and hedgerow trees by the farms, willows' stand-ins at the water; never where a branch would hang into the lane, never before a view (the church from the chase, the river, the pond, the still figure), never between the moon and the stretch where his shadow lies on the road."""
import math
import numpy as np
from scipy.spatial import cKDTree
from . import dress, land, plan, way
KINDS = ['vintereik0', 'vintereik1', 'vintereik2', 'vinterbjork0']      # gnarled oak, tall elm, oak with a few leaves, pale and slim (js/engine/routes.js)
HIGH, REACH = [15, 21, 13, 14], [7.2, 7.4, 6.0, 3.4]
C, B = plan.CHASE, plan.BRIDGE
SHADOW = [(C + 185, C + 640)]      # where he rides beside the cyclist, the moon behind them
VIEWS = [((0, 0), 26, [(C + 60, C + 480), (C + 640, C + 1010), (C + 1080, B + 10)], 7), ((0, 0), 26, [(3740, 4460)], 10), (land.STAND, 62, [(plan.SCHOOL + 120, plan.KNOLL + 40)], 9), (tuple(plan.off(6318, -15.5)), 20, [(6170, 6290)], 17), ((-320, -372), 12, [(3700, 4260)], 34), ((-1300, -2895), 5, [(plan.TOWN + 200, plan.SHORE - 100)], 16)]      # what is looked at, how high it stands, from where, how wide a gap


def wood(m, r, x, y):
    """how close trees stand beside plan metre m, r metres from the road: metres between them (0: none)"""
    a = abs(r); right = r > 0
    if m < 540: return 26 if a > 62 else 0
    if m < plan.TOWN + 110: return 15 if a > 10.5 else 0      # big trees over the first houses
    if m < plan.SHORE + 30: return 17 if a > 34 else 0      # behind Main Street
    if m < plan.LEAVE - 30: return (12 if 43 < a < 56 else 0) if r < 0 else 16 if a > 11 and (m > plan.SHORE + 1150 or a > 15) else 0      # crowns on the slope below the railing; the hill side wooded among the villas
    if m < 3330: return 13 if a > 12 else 0
    if m < 3700: return 11 if a > 11 else 0
    if m < 4480: return 0 if r < 0 and a < 175 else 13 if a > 12 else 0
    if m < 4900: return 14 if a > 24 else 0
    if m < 5820: return 15 if a > 36 else 0
    if m < 6150: return 14 if a > 30 else 0
    if m < 7640: return 7.6 if a > 8.5 else 0      # the hollow
    if m < C + 60: return 9 if a > 45 else 0      # the burying ground lies open
    if m < C + 240: return 8.5 if a > 11 else 0
    if m < C + 690: return 9.5 if a > 12 else 0
    if m < C + 900: return 0 if r < 0 and a < 80 else 10 if a > 17 else 0      # stooks under the moon left; the bank he gallops on, right
    if m < C + 1130: return 9 if a > (18 if right else 11) else 0
    if m < B - 150: return 8.2 if a > 11.5 else 0
    if m < B + 24: return 9 if a > 10 else 0      # trees over the bridge
    if m < B + 190: return 13 if a > 13 else 0
    if m < plan.GATE - 110: return 17 if a > 24 and r < 0 else 0
    if m < plan.DOWN + 40: return 15 if a > 7.5 else 0      # old trees among the graves
    if m < plan.END - 215: return 11 if a > 10.5 else 0      # an avenue down from the gate
    return 20 if a > 30 else 0


def plant():
    R = np.random.default_rng(1820); T = cKDTree(plan.L); out = []; grid = {}; keep = np.array(dress.KEEP); top = np.array(HIGH)
    x0, y0 = plan.L.min(0) - 230; x1, y1 = plan.L.max(0) + 230; N = 260000; P = np.c_[R.uniform(x0, x1, N), R.uniform(y0, y1, N)]; d, i = T.query(P, distance_upper_bound=215); ok = np.isfinite(d); P, d, i = P[ok], d[ok], i[ok]
    river = np.array(sorted((b, a) for a, b in land.RIVER)); moon = np.array((math.sin(math.radians(plan.MOON[0])), math.cos(math.radians(plan.MOON[0])))); tan = math.tan(math.radians(plan.MOON[1]))
    lane = [plan.at(m) for a, b in SHADOW for m in np.arange(a, b, 3)]; lane = np.array([p + np.array((way_[1], -way_[0])) * q for p, way_ in ((p, plan.way(plan.find(*p, C - 50))) for p in lane) for q in (-3.4, 0, 2)])
    eyes = [(np.array([plan.at(m) for a, b in W for m in np.arange(a, b, 14)]), np.array(q, float), g) for q, h, W, g in VIEWS]
    X, Y = np.meshgrid(np.arange(x0 - 60, x1 + 60, 10), np.arange(y1 + 60, y0 - 60, -10)); H = land.heights(X, Y, 10); hy = lambda x, y: float(H[min(H.shape[0] - 1, max(0, int(round((y1 + 60 - y) / 10)))), min(H.shape[1] - 1, max(0, int(round((x - x0 + 60) / 10))))])
    for (x, y), dist, k in zip(P, d, i):
        m = float(plan.S[k]); u = plan.way(m); v = np.array((x, y)) - plan.L[k]; r = float(v[0] * u[1] - v[1] * u[0]); gap = wood(m, math.copysign(dist, r), x, y)
        if not gap: continue
        gap *= 1 + max(0, dist - 45) / 110
        if x < np.interp(y, river[:, 0], river[:, 1]) + 14 or min(math.hypot(x - a, y - b) - q for a, b, q in land.POND) < 9 or np.min((keep[:, 0] - x) ** 2 + (keep[:, 1] - y) ** 2 - keep[:, 2] ** 2) < 0: continue
        g = (int(x // 12), int(y // 12)); w = int(math.ceil(gap / 12)); near = [q for a in range(-w, w + 1) for b in range(-w, w + 1) for q in grid.get((g[0] + a, g[1] + b), ())]
        if any((q[0] - x) ** 2 + (q[1] - y) ** 2 < gap * gap for q in near): continue
        deep = 6100 < m < 7700 or m > C; c = R.random(); kind = (0 if c < .54 else 1 if c < .74 else 3 if c < .88 else 0) if deep else (2 if c < .10 else 1 if c < .50 else 0 if c < .92 else 3); size = float(R.uniform(.78, 1.22)); size *= .55 if False else 1; kind = 2 if False else kind
        if dist < 5.2 + REACH[kind] * size * .42 : continue
        a = np.array((x, y))
        if dist < 170 and m > C - 60:      # his shadow: nothing between the moon and that stretch of lane
            q = a - lane; f = q @ moon; s = np.abs(q @ np.array((moon[1], -moon[0]))); h = hy(x, y) + HIGH[kind] * size
            if np.any((f > 0) & (s < REACH[kind] * size * .55 + .6) & (h > plan.height(m) + f * tan)): continue
        if math.hypot(x - land.STAND[0], y - land.STAND[1]) < 75: continue
        blocked = False
        for E, goal, wide in eyes:
            q = goal - E; L = np.hypot(*q.T); q = q / L[:, None]; v = a - E; f = (v * q).sum(1); s = np.abs(v[:, 0] * q[:, 1] - v[:, 1] * q[:, 0])
            if np.any((f > 12) & (f < L + (420 if goal[0] == land.STAND[0] else 0)) & (s < wide * .5 + 1.5)): blocked = True; break
        if blocked: continue
        out.append((x, y, kind, size)); grid.setdefault(g, []).append((x, y))
    return out


def apply(S):
    T = plant(); print('  trees', len(T), [sum(q[2] == k for q in T) for k in range(4)]); la, lo = way.ll(*np.round(plan.L.mean(0)))
    S['packs'] = ['norge', 'appalachia', 'lowland']; S['winterTrees'] = True; S['suite'] = {'kit': 'common', 'note': 'late October, the leaves down', 'trees': {k: k[:-1] for k in KINDS}}
    S['treeRows'] = [{'species': KINDS, 'at': [[*(round(v, 6) for v in plan.ll(x, y)), k, round(s, 2)] for x, y, k, s in T]}]
