"""[tremola treatment, 26 Dec 2026] The twenty-four bends drawn together into one stack (the owner's choice, 26 Dec): between the old km 7.6 and 11.25 the road goes up one even slope, bend over bend, about 0.4 km shorter. Everything before and after is
the mapped road, its line and its heights untouched (old.json).
  python3 tools/tremola/line.py          lengths and grades
  python3 tools/tremola/line.py write    into routes/catalog.json; then  python3 tools/build_park_routes.py tremola  and  python3 tools/tremola/way.py"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
OLD = json.load(open(os.path.join(HERE, 'old.json'))); K = 6378137 * math.pi / 180; LA0, LO0 = OLD['line'][0]; KX = K * math.cos(math.radians(LA0))
IN, OUT = 758, 1127                                  # the old points where the new stack begins and ends
XY = np.array([((lo - LO0) * KX, (la - LA0) * K) for la, lo in OLD['line']])
# the middle of the stack, from its foot to its head, metres east and north of the start
MID = [(-2432, 1425), (-2500, 1525), (-2585, 1632), (-2662, 1742), (-2718, 1858), (-2750, 1978), (-2734, 2086), (-2684, 2166)]
HALF = [38, 43, 55, 40, 45, 61, 44, 38, 62, 57, 41, 39, 55, 70, 50, 38, 48, 65, 60, 42, 37, 53, 46, 30]      # half the width of the stack at each bend: no two legs quite alike
TURN = 10.8                                          # the radius of a bend


def _arc(c, r, a0, a1, step=1.):
    n = max(2, int(abs(a1 - a0) * r / step)); t = np.linspace(a0, a1, n); return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]


def stack():
    """the ridden line from bend 1 to the way out: circles joined by the straight that touches both"""
    from scipy.interpolate import CubicSpline
    M = np.array(MID, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))]; f = CubicSpline(s, M); n = len(HALF); u = np.linspace(0, 1, n); u = (u + .07 * np.sin(np.pi * u)) / 1; u = (u - u[0]) / (u[-1] - u[0]) * s[-1]      # (the bends close up a little towards the top)
    C, R, D = [], [], []
    for k in range(n):
        p, d = f(u[k]), f(u[k], 1); d /= np.hypot(*d); side = -1 if k % 2 == 0 else 1; C.append(p + np.array([d[1], -d[0]]) * side * HALF[k]); R.append(TURN + .5 * math.sin(k * 1.9)); D.append(-side)      # (D: +1 turns left … a bend on the left turns right)
    h = XY[OUT + 1] - XY[OUT - 1]; h /= np.hypot(*h); r = 24.; C.append(XY[OUT] + np.array([h[1], -h[0]]) * r); R.append(r); D.append(-1); D = [(-1 if k % 2 == 0 else 1) for k in range(n)] + [-1]
    T = []      # the straights: from circle k to k+1
    for k in range(n):
        a, b = C[k], C[k + 1]; v = b - a; L = math.hypot(*v); th = math.atan2(v[1], v[0]); q = (R[k] + R[k + 1] if D[k] != D[k + 1] else R[k] - R[k + 1]) / L; phi = th + math.asin(q) * D[k]; nrm = lambda s_: np.array([math.sin(phi), -math.cos(phi)]) * s_
        T.append((a + nrm(D[k]) * R[k], b + nrm(D[k + 1]) * R[k + 1]))
    start = XY[IN]; a, r = C[0], R[0]; v = a - start; L = math.hypot(*v); phi = math.atan2(v[1], v[0]) - math.asin(r / L) * D[0]; enter = a + np.array([math.sin(phi), -math.cos(phi)]) * D[0] * r
    out = [start[None], np.array([start + (enter - start) * t for t in np.linspace(.02, 1, max(2, int(L)))])]
    for k in range(n + 1):
        p0 = enter if k == 0 else T[k - 1][1]; p1 = T[k][0] if k < n else XY[OUT]; a0, a1 = (math.atan2(*(p - C[k])[::-1]) for p in (p0, p1))
        while D[k] > 0 and a1 < a0: a1 += 2 * math.pi
        while D[k] < 0 and a1 > a0: a1 -= 2 * math.pi
        out.append(_arc(C[k], R[k], a0, a1))
        if k < n: g = T[k][1] - T[k][0]; out.append(np.array([T[k][0] + g * t for t in np.linspace(0, 1, max(2, int(math.hypot(*g))))]))
    return np.concatenate(out)


def sag(P):      # no leg quite straight: the whole slope pushed about by a few metres
    x, y = P.T; return np.c_[x + 3.2 * np.sin(y / 47. + 1.) + 2 * np.sin(x / 31.), y + 3.4 * np.sin(x / 38. + .6)]


def even(P, step=1.):
    k = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]; P = P[k]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, s[-1], step); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], s[-1]


def line():
    """→ x, y of a point every metre; heights; the metre where the stack begins and ends"""
    S = stack(); w = np.clip(np.minimum(np.arange(len(S)), np.arange(len(S))[::-1]) / 60., 0, 1)[:, None]; S = S + (sag(S) - S) * w; pre, _ = even(XY[:IN + 1]); mid, _ = even(S); post, _ = even(np.r_[XY[OUT:], XY[-1:]]); post = np.r_[post, XY[-1:]]
    P = np.r_[pre, mid, post]; j0, j1 = len(pre), len(pre) + len(mid); Q = np.c_[gaussian_filter1d(P[:, 0], 2.5, mode='nearest'), gaussian_filter1d(P[:, 1], 2.5, mode='nearest')]; R_ = np.c_[gaussian_filter1d(P[:, 0], 9, mode='nearest'), gaussian_filter1d(P[:, 1], 9, mode='nearest')]; i = np.arange(len(P)); near = lambda j, d: np.exp(-((i - j) / d) ** 2)[:, None]; P = np.where((i[:, None] > j0 - 40) & (i[:, None] < j1 + 40), Q, P); P = P + (R_ - P) * np.maximum(near(j0, 16), near(j1, 16)); P[0], P[-1] = XY[0], XY[-1]
    e = np.array(OLD['ele']); z = np.empty(len(P)); z[:j0] = np.interp(np.arange(j0), np.arange(IN + 1) * 10. * j0 / (IN * 10.), e[:IN + 1]); z[j1:] = np.interp(np.arange(len(P) - j1), np.linspace(0, len(P) - j1, len(e) - OUT), e[OUT:]); h = np.unwrap(np.arctan2(*np.gradient(P, axis=0).T[::-1])); tight = np.clip(np.abs(gaussian_filter1d(np.gradient(h), 6)) * TURN, 0, 1)[j0:j1]
    g = 1 - .36 * tight; g = gaussian_filter1d(g, 14, mode='nearest'); u = np.arange(len(g)) / len(g); g *= 1 + .06 * np.sin(u * 9.) - .10 * (np.exp(-(u / .02) ** 2) + np.exp(-((1 - u) / .02) ** 2)); c = np.cumsum(g); z[j0:j1] = e[IN] + (e[OUT] - e[IN]) * c / c[-1]; q = gaussian_filter1d(z, 18, mode='nearest'); k = np.maximum(near(j0, 60), near(j1, 60))[:, 0]; z = z + (q - z) * k
    return P, z, j0, j1


def bends(P):
    h = np.unwrap(np.arctan2(*np.gradient(P, axis=0).T[::-1])); k = np.abs(gaussian_filter1d(np.gradient(h), 7)); from scipy.signal import find_peaks; return [int(i) for i in find_peaks(k, height=1 / 22., distance=35)[0]]


if __name__ == '__main__':
    P, z, a, b = line(); _, s = even(P); g = np.convolve(np.diff(z), np.ones(100) / 100, 'valid') * 100; B = [m for m in bends(P) if a <= m <= b]; d = np.hypot(P[:, None, 0][a:b:6] - P[None, a:b:6, 0], P[:, None, 1][a:b:6] - P[None, a:b:6, 1]); i = np.arange(len(d)) * 6; far = np.abs(i[:, None] - i[None]) > 60; dd = np.where(far, d, 999)
    print('length', round(s), 'stack', a, b, b - a, 'climb', round(np.clip(np.diff(z), 0, None).sum()), 'steepest 100 m', g[a - 100:b].max().round(1), 'gentlest', g[a:b - 100].min().round(1), len(B), 'bends', B, 'least gap', dd.min().round(1))
    if 'map' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; f, q = p.subplots(figsize=(8, 12)); q.plot(*XY[700:].T, 'r-', lw=.7); q.plot(*P[7000:].T, 'k-'); q.set_aspect('equal'); q.grid(); f.savefig(sys.argv[sys.argv.index('map') + 1], dpi=70)
    if 'write' in sys.argv:
        ll = lambda v: [round(LA0 + float(v[1]) / K, 7), round(LO0 + float(v[0]) / KX, 7)]; keep = [*range(0, a - 40, 10), *range(a - 40, b + 40, 5), *range(b + 40, len(P) - 4, 10), len(P) - 1]; W = OLD['line'][:IN - 6] + [ll(P[i]) for i in keep if (IN - 6) * 10 < i * IN * 10 / a and i < b + 60] + OLD['line'][OUT + 7:]
        p = os.path.join(ROOT, 'routes/catalog.json'); t = open(p, encoding='utf8').read(); C = json.loads(t); r = next(q for q in C if q['id'] == 'tremola'); k = next(k for k in range(len(t)) if t.startswith('"id"', k) and json.JSONDecoder().raw_decode(t, k + 4 + t[k + 4:].index('"'))[0] == 'tremola'); i = t.rindex('{', 0, k); j = json.JSONDecoder().raw_decode(t, i)[1]; assert json.loads(t[i:j])['id'] == 'tremola'; s_ = np.arange(len(P)); r['routing'].update(legs=[{'by': 'line', 'waypoints': W}], waypoints=[W[0], W[-1]], ele_line=[[int(m), round(float(z[m]), 2)] for m in range(0, len(z), 10)], expect_km=[11.6, 12.6]); r['expectedKm'] = [11.6, 12.6]
        open(p, 'w', encoding='utf8').write(t[:i] + json.dumps(r, indent=2, ensure_ascii=False).replace('\n', '\n  ') + t[j:]); print('written', len(W))
