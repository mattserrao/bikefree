"""[hardknott treatment, 25 Dec 2026] The road over the Hardknott drawn anew (the owner's choice, 25 Dec): the real one only kinks, so here five true hairpins climb the fellside above Cockley Beck and five more fall into
Eskdale, as high and as steep as before. Everything before km 16.55 and after the fort is the mapped road, untouched. Places are metres east (x) and south (z) of (LA, LO).
  python3 tools/hardknott/plan.py          lengths and grades
  python3 tools/hardknott/plan.py write    the road into routes/catalog.json (routing by "line", heights by "ele_line"); then  python3 tools/build_park_routes.py hardknott
It starts from old.json: the mapped line and its heights as they stood before (written once from the catalogue and the first GPX)."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); HERE = os.path.dirname(os.path.abspath(__file__))
LA, LO = 54.413433, -3.116688; K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(LA)); RODE = 6371000 / 6378137      # (the app measures a ride on the smaller earth)
OLD = json.load(open(os.path.join(HERE, 'old.json')))
xz = lambda la, lo: np.c_[(np.asarray(lo) - LO) * KX, (LA - np.asarray(la)) * K]
ll = lambda x, z: [round(LA - z / K, 6), round(LO + x / KX, 6)]
# corner points (x, z, radius of the bend): up the fellside, over the top, down into Eskdale
UP = [(-3735, 992, 44), (-3800, 1168, 15), (-3842, 948, 15), (-3888, 1172, 15), (-3930, 942, 15), (-3978, 1164, 15), (-4040, 1010, 34), (-4190, 1130, 90), (-4330, 1172, 160)]
TOP = [(-4560, 1186, 200), (-4700, 1196, 120)]
DOWN = [(-4822, 1130, 45), (-4868, 1278, 15), (-4914, 1040, 15), (-4962, 1272, 15), (-5008, 1036, 15), (-5056, 1262, 15), (-5110, 1100, 36), (-5230, 1180, 90), (-5400, 1212, 120)]
JOIN = (16500, 18600)      # metres of the mapped road where the new line leaves it and comes back
# heights: (corner index → m) are worked out from the grade; these are the fixed ones
FOOT, PASS, SHELF = 252., 397.4, None


def arcs(P):
    """corner points with radii → a line of points about 2 m apart        pure"""
    out = [np.array(P[0][:2], float)]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        a, b, c = (np.array(q, float) for q in ((ax, ay), (bx, by), (cx, cy))); u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        if r <= 0 or half > math.pi / 2 - .004: out.append(b); continue
        t = min(r / math.tan(half), .49 * min(np.hypot(*(a - b)), np.hypot(*(c - b)))); r = t * math.tan(half); m = (u + v) / np.hypot(*(u + v)); o = b + m * r / math.sin(half); p, q = b + u * t - o, b + v * t - o
        a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 2)); out += [o + r * np.array((math.cos(a0 + da * i / n), math.sin(a0 + da * i / n))) for i in range(n + 1)]
    out.append(np.array(P[-1][:2], float)); return np.array(out)


def even(P, step=2.):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])]


def smooth(a, k):
    w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); return np.convolve(np.pad(a, k, mode='reflect', reflect_type='odd'), w, 'valid')


def line():
    """(points x z every 2 m, heights, where the new part begins and ends)"""
    o = np.array(OLD['road']); P = xz(o[:, 0], o[:, 1]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] * RODE; cut = lambda m: np.array([np.interp(m, d, P[:, i]) for i in (0, 1)]); A, B = cut(JOIN[0]), cut(JOIN[1])
    a, b = P[d < JOIN[0]], P[d > JOIN[1]]; mid = even(arcs([(*cut(JOIN[0] - 40), 0), (*A, 30), *UP, *TOP, *DOWN, (*B, 60), (*cut(JOIN[1] + 40), 0)])); mid = mid[20:-20]
    L = even(np.r_[a, mid, b]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))] * RODE; h = np.array(OLD['ele']); far = lambda p: float(s[np.argmin(np.hypot(*(L - p).T))]); s0, s1 = far(A), far(B)
    # heights: what stands before and after keeps its own; between, the slope is dealt out by weights: steepest in the middle of each leg, easier round the bends, nearly level over the top
    f = np.gradient(smooth(L[:, 0], 4)), np.gradient(smooth(L[:, 1], 4)); turn = np.abs(np.gradient(np.unwrap(np.arctan2(f[1], f[0])), 2.)); bend = np.clip(smooth(turn, 6) * 15, 0, 1); e0, e1 = np.interp(JOIN[0], h[:, 0], h[:, 1]), np.interp(JOIN[1], h[:, 0], h[:, 1])
    near = lambda q: far(np.array(q[:2], float)); top = near(TOP[0]); ua, ub = near((-3745, 1010)), near((-4030, 1040)); da, db = near((-4810, 1150)), near((-5104, 1115))
    w = np.where((s > ua) & (s < ub), 1 - .33 * bend, .16); w = np.where((s >= ub) & (s < top), .20, w); w = np.where((s >= top) & (s < top + 90), .03, w); w = np.where((s > da) & (s < db), 1 - .33 * bend, w); w = np.where((s >= top + 90) & (s <= da), .35, w); w = np.where(s >= db, .16, w); w = smooth(w, 22)
    y = np.interp(s, h[:, 0], h[:, 1]); u = (s >= s0) & (s <= top); v = (s > top) & (s <= s1); y[u] = e0 + (PASS - e0) * np.cumsum(w[u]) / w[u].sum(); y[v] = PASS + (e1 - PASS) * np.cumsum(w[v]) / w[v].sum(); e = s > s1; y[e] = np.interp(s[e] - s1 + JOIN[1], h[:, 0], h[:, 1])
    k = (s > s0 - 60) & (s < s1 + 60); y[k] = smooth(y, 12)[k]; return L, s, y, (s0, ua, ub, top, da, db, s1)


def knots(s, y, tol=.12):
    """[[m, height], …]: as few as keep the profile within tol        pure"""
    keep = {0, len(s) - 1}; todo = [(0, len(s) - 1)]
    while todo:
        a, b = todo.pop(); q = y[a] + (y[b] - y[a]) * (s[a:b + 1] - s[a]) / max(s[b] - s[a], 1e-9); e = np.abs(q - y[a:b + 1]); i = int(e.argmax())
        if e[i] > tol: keep.add(a + i); todo += [(a, a + i), (a + i, b)]
    return [[round(float(s[i]), 1), round(float(y[i]), 2)] for i in sorted(keep)]


if __name__ == '__main__':
    L, s, y, M = line(); g = np.gradient(smooth(y, 5), s) * 100; print('length', round(s[-1]), 'marks', [round(m) for m in M], 'heights', [round(float(np.interp(m, s, y))) for m in M], 'steepest', g.max().round(1), g.min().round(1), 'climb', round(float(np.clip(np.diff(y), 0, None).sum())))
    if 'write' in sys.argv:
        p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p).read(); i = t.rindex('\n  {\n', 0, t.index('"id": "hardknott",')) + 1; j = t.index('\n  }', i) + 4; r = json.loads(t[i:j]); same = lambda q: '  ' + json.dumps(q, separators=(',', ':'), ensure_ascii=False); assert t[i:j].count('"id"') == 1
        k = (s >= M[0] - 30) & (s <= M[-1] + 30); o = np.array(OLD['road']); X = xz(o[:, 0], o[:, 1]); N = lambda q: int(np.argmin(np.hypot(*(X - q).T))); a, b = N(L[k][0]), N(L[k][-1])
        r['routing']['legs'] = [{'by': 'line', 'waypoints': o[:a].tolist() + [ll(*q) for q in L[k][::2]] + o[b + 1:].tolist()}]; 
        # (the builder cuts the line into ten-metre steps, which are a little shorter than the road: each height is given at the metre the builder will ask for it)
        sys.path.insert(0, os.path.dirname(HERE)); import build_park_routes as B; q = B.resample([tuple(w) for w in r['routing']['legs'][0]['waypoints']], 10.0); q, _ = B.fair_jogs(q, min_turn=r['routing'].get('jogDeg', 8.0)); Q = xz(*np.array(B.resample(q, 10.0)).T); R, f = [], 0
        for e in Q: c = np.hypot(*(L[f:f + 60] - e).T); f += int(c.argmin()); R.append(f)
        r['routing']['ele_line'] = knots(np.arange(len(R)) * 10., y[R]); r['routing']['expect_km'] = r['expectedKm'] = [23.6, 25.2]; open(p, 'w').write(t[:i] + same(r) + t[j:]); print('written', len(r['routing']['ele_line']), 'heights')
