"""[monaco, 27 Dec 2026] The ground plan of Monaco: the famous street circuit's own line, one lap, and an invented town round it on the real lie of the land. All in metres east (x) and north (y) of a point on the harbour's north quay.
(owner, 27 Dec: "follows the famous F1 track course" · "a high quality Pittsburgh level route" · his choices: six laps, gold into night, fireworks on the last lap, sights larger and closer)

  python3 tools/monaco/plan.py            lengths, bends, heights, how near the legs come to each other
  python3 tools/monaco/plan.py write      the road into routes/catalog.json (a closed lap, its heights by "ele_ring")"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 43.7365, 7.4250; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
LAP = 3337.0      # the circuit's official length, in the ride's own metres
CUT = 1.01488      # (the road file has a point every 10 m, so it cuts the bends: the plan is drawn that much larger, and the lap that is ridden has the official length)
LAPS = 6
_p = np.array([xy(b, a) for a, b in json.load(open(os.path.join(ROOT, 'tools/monaco/line.json')))['line']])
START = xy(43.73543, 7.42122)      # the line, on the straight past the last corner


def _even(P, step):      # a closed line at even steps
    P = np.r_[P, P[:1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(8, round(d[-1] / step)); s = np.arange(n) * d[-1] / n; return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], d[-1]
def _line():
    P = _p[:-1] if np.allclose(_p[0], _p[-1], atol=.5) else _p; q, _ = _even(P, 1.0)
    for sg in (4.5, 3.0): q = np.c_[gaussian_filter1d(q[:, 0], sg, mode='wrap'), gaussian_filter1d(q[:, 1], sg, mode='wrap')]; q, _ = _even(q, 1.0)
    k = int(np.argmin(np.hypot(q[:, 0] - START[0], q[:, 1] - START[1]))); q = np.roll(q, -k, axis=0)
    for _ in range(3): L = _even(q, 1.0)[1]; q = q * (LAP * CUT / RIDE / L)
    return _even(q, 1.0)
L, END = _line(); GROWN = END / 3340.7; N = len(L); S = np.arange(N) * END / N
_X, _Y, _S = np.r_[L[:, 0], L[:1, 0]], np.r_[L[:, 1], L[:1, 1]], np.r_[S, END]
at = lambda m: np.array([np.interp(m % END, _S, _X), np.interp(m % END, _S, _Y)])
def way(m): a, b = at(m - 2), at(m + 2); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9, grown=False): x, y = (x * GROWN, y * GROWN) if grown else (x, y); k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])

# ---- the bends and chapters, plan metres (found on the line itself)
DEVOTE = find(-283, 49, 0, 400, grown=True); MASSENET = find(217, 189, 400, 900, grown=True); SQUARE = find(190, 335, 700, 1000, grown=True); MIRABEAU = find(305, 512, 900, 1250, grown=True); HAIRPIN = find(378, 412, 1000, 1400, grown=True); PORTIER = find(428, 500, 1200, 1600, grown=True)
TUN0, TUN1 = PORTIER + 62, PORTIER + 512; CHICANE = find(40, 70, 1850, 2300, grown=True); TABAC = find(-225, 33, 2200, 2500, grown=True); POOL = find(-250, -120, 2350, 2700, grown=True); RASCASSE = find(-122, -440, 2700, 3000, grown=True); LAST = find(-212, -452, 2850, 3100, grown=True)

# ---- the road's height over the sea: the harbour, the climb to the square (about 6 %), down by the hairpin to the shore. The survey has the houses in it, so this is drawn by hand
KNOTS = [(0, 5.6), (90, 5.9), (DEVOTE - 10, 6.6), (DEVOTE + 25, 8.0), (300, 14.6), (400, 21.2), (500, 27.8), (600, 34.2), (MASSENET, 39.8), (MASSENET + 70, 42.8), (SQUARE, 44.4), (SQUARE + 70, 44.0), (980, 41.0), (MIRABEAU - 10, 34.6), (MIRABEAU + 45, 30.6), (HAIRPIN - 25, 23.2), (HAIRPIN + 20, 20.4), (HAIRPIN + 75, 15.6),
         (PORTIER, 9.6), (PORTIER + 50, 7.4), (TUN0 + 120, 6.4), (TUN1, 5.0), (CHICANE, 3.6), (CHICANE + 120, 3.2), (TABAC, 3.2), (POOL, 3.2), (RASCASSE, 3.3), (LAST, 3.8), (LAST + 120, 4.6), (END - 120, 5.2), (END, 5.6)]
def _ele():
    m, h = np.array(KNOTS).T; assert np.all(np.diff(m) > 0), KNOTS; g = np.interp(S, m, h); return gaussian_filter1d(g, 18, mode='wrap')
ELE = _ele(); height = lambda m: float(np.interp(m % END, _S, np.r_[ELE, ELE[:1]]))


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = [at(m) for m in np.arange(0, END - 2, 3)]; pts.append(L[0])
    e = {'id': 'monaco', 'name': 'Monaco', 'park': 'The harbour \u2192 Casino Square \u2192 the Hairpin \u2192 the tunnel \u2192 the harbour, Monaco', 'file': 'routes/parks/monaco.gpx', 'outAndBack': False, 'lapLoop': True, 'raceLaps': LAPS, 'expectedKm': [3.2, 3.45],
         'routing': {'profile': 'fastbike', 'expect_km': [3.2, 3.45], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])]] * 2, 'profile_opts': {}, 'jogDeg': 120, 'pois': {n: [round(v, 6) for v in ll(*at(m))] for n, m in (('Sainte-D\u00e9vote', DEVOTE), ('Casino Square', SQUARE), ('The Hairpin', HAIRPIN), ('The harbour', CHICANE + 40), ('The swimming pool', POOL))},
                     'legs': [{'by': 'line', 'waypoints': [[round(v, 7) for v in ll(*p)] for p in pts]}], 'ele_ring': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(LAP / 10) + 1)] + [[LAP, round(height(0), 2)]]}, 'scene': 'routes/scenes/monaco.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"monaco"')); k = T.index('"id": "ghisallo"'); n = T.index('\n  },\n', k) + 6; open(f, 'w').write(T[:n] + t + ',\n' + T[n:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('lap', round(END, 1), 'plan m =', round(END * RIDE, 1), 'ride m')
    for n, m in dict(devote=DEVOTE, massenet=MASSENET, square=SQUARE, mirabeau=MIRABEAU, hairpin=HAIRPIN, portier=PORTIER, tun0=TUN0, tun1=TUN1, chicane=CHICANE, tabac=TABAC, pool=POOL, rascasse=RASCASSE, last=LAST).items(): print(f'  {n:9s} {m:7.0f}  h {height(m):5.1f}  at {at(m).round()}  way {math.degrees(math.atan2(*way(m))) % 360:.0f}')
    h = np.unwrap(np.arctan2(*(np.gradient(np.r_[L[-3:], L, L[:3]], axis=0)[3:-3].T[::-1]))); c = np.abs(np.gradient(h)) / (END / N); print('tightest', [(int(S[i]), round(1 / c[i], 1)) for i in range(5, N - 5) if c[i] > 1 / 22 and c[i] == c[max(0, i - 15):i + 15].max()])
    g = np.gradient(np.r_[ELE, ELE[:1]])[:-1] / (END / N); print('steepest', round(g.max() * 100, 1), round(g.min() * 100, 1), 'climb', round(np.maximum(0, np.diff(np.r_[ELE, ELE[:1]])).sum(), 1), 'range', ELE.min().round(1), ELE.max().round(1))
    if 'write' in sys.argv: write()
