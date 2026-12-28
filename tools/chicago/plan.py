"""[chicago, 28 Dec 2026] The ground plan of Chicago: one evening from the lake into the city, under the railway, down to the lower road, out to the river at sunset and home to the fountain. The owner approved the streets; the levels are drawn by hand (a survey has the towers in it). All in metres east (x) and north (y) of a point near the river's mouth.

  python3 tools/chicago/plan.py      length, chapters, bends, heights, where the ride meets itself, what the sun and the skyline do from the saddle"""
import json, math, os, sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 41.885, -87.622; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R      # (the app counts a ride on an earth of 6,371 km and lays it out on one of 6,378: RIDE turns plan metres into ridden ones)
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
FOUNTAIN = (250.0, -1024.0); BASIN = 44.0; ROUND = 74.0      # the basin's middle and radius; how far out the ride goes round it
HOME = 'round'      # 'round': the last 250 m go round the fountain and end beyond it, looking west at the city; 'straight': the ride ends before it, looking east at the lake
QUAY = 224.0      # the river road's own line: 14 m nearer the water than the real one, so that the water lies before the rider
_drive = [tuple(p) for p in json.load(open(os.path.join(ROOT, 'tools/chicago/drive.json')))]


def corners():
    """(x, y, radius of the bend there)"""
    P = [(1190, -2078, 0), (780, -2083, 150), (520, -2030, 110), (350, -1850, 120)]
    d = [p for p in _drive if -1760 < p[1] < 2030]; P += [(*p, 160) for p in d[::6]]
    P += [(-203, 2116, 16), (-1023, 2099.5, 15), (-996, 470, 200), (-993, 209, 300), (-969, -906, 14), (-336, -893, 14), (-355, 85.5, 14), (-206, 86, 300), (30, 92, 60), (118, 200, 60), (75, 338, 48), (-30, 356, 90), (-150, 363, 120), (-262, 358, 60), (-372, 246, 60), (-440, 214, 80), (-560, QUAY, 200), (-1096, QUAY, 30), (-1226, 392, 40), (-1229, 458.5, 13), (-498.5, 474, 13), (-505, 834, 14), (-180, 840, 14), (-178, 600, 200), (-209, 400, 200), (-209, 90, 300), (-192, -640, 300)]
    if HOME == 'straight': return P + [(-188, -1031, 15), (FOUNTAIN[0] - 88, FOUNTAIN[1], 0)]
    return P + [(-188, -1031, 15), (120, -1025, 0)]


def _fillet(P):
    o = [P[0][:2]]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        u = np.array((ax - bx, ay - by), float); v = np.array((cx - bx, cy - by), float); lu, lv = np.hypot(*u), np.hypot(*v); u /= lu; v /= lv; ang = math.acos(max(-1, min(1, float(u @ v)))); turn = math.pi - ang
        if r <= 0 or turn < .004: o.append((bx, by)); continue
        t = min(r * math.tan(turn / 2), lu * .48, lv * .48); r = t / math.tan(turn / 2); a = np.array((bx, by)) + u * t; b = np.array((bx, by)) + v * t; m = u + v; m /= np.hypot(*m); c = np.array((bx, by)) + m * r / math.sin(ang / 2)
        a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1]); da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 1.5)); o += [tuple(c + r * np.array((math.cos(a0 + da * k / n), math.sin(a0 + da * k / n)))) for k in range(n + 1)]
    return o + [P[-1][:2]]


def _line():
    q = _fillet(corners())
    if HOME == 'round':      # onto the ring by the north side: a gentle S, then round to the far side
        fx, fy = FOUNTAIN; a0 = math.radians(140); s = np.array((fx + ROUND * math.cos(a0), fy + ROUND * math.sin(a0))); w = np.array((math.sin(a0), -math.cos(a0))); p0 = np.array(q[-1]); d = np.hypot(*(s - p0)) * .5
        for k in np.linspace(0, 1, 40)[1:]: b = (1 - k) ** 3 * p0 + 3 * (1 - k) ** 2 * k * (p0 + d * np.array((1, 0))) + 3 * (1 - k) * k * k * (s - d * w) + k ** 3 * s; q.append(tuple(b))
        q += [(fx + ROUND * math.cos(math.radians(a)), fy + ROUND * math.sin(math.radians(a))) for a in np.arange(138, -40, -1.5)]
    q = np.array(q); e = lambda P, st: (lambda D: np.c_[np.interp(np.linspace(0, D[-1], round(D[-1] / st) + 1), D, P[:, 0]), np.interp(np.linspace(0, D[-1], round(D[-1] / st) + 1), D, P[:, 1])])(np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    q = e(q, 1.0); q = np.c_[gaussian_filter1d(q[:, 0], 3, mode='nearest'), gaussian_filter1d(q[:, 1], 3, mode='nearest')]; return e(q, 1.0)


L = _line(); S = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; END = float(S[-1]); N = len(L)
at = lambda m: np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): u = at(min(END, m + 2)) - at(max(0, m - 2)); return u / np.hypot(*u)
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.hypot(L[k, 0] - x, L[k, 1] - y))]])
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
bearing = lambda m: math.degrees(math.atan2(*way(m))) % 360

# ---- places on the line, plan metres
DRIVE = find(384, -1760); MONROE = find(393, -1000); MOUTH = find(657, 375); OAK = find(123, 1814); OFF = find(-203, 2100); WELLS = find(-1020, 2085); LTRACKS = find(-998, 505, WELLS, 8500); KINZIE1 = find(-996, 463, WELLS, 8500); WBRIDGE = find(-994, 282, WELLS, 8500); WACKER1 = find(-993, QUAY, WELLS, 8500)
VANBUREN = find(-960, -905, WELLS); WABASH = find(-340, -890); LAKE = find(-350, 80, WABASH); MICHLAKE1 = find(-206, 86, LAKE, LAKE + 400); RAMP = find(0, 92, LAKE, LAKE + 500); FOOT = find(75, 338, RAMP, RAMP + 600); UNDER = find(-209, 361, FOOT, FOOT + 500)
STATE1 = find(-498, 219, UNDER, UNDER + 600); CLARK = find(-760, QUAY, STATE1, STATE1 + 800); LASALLE = find(-880, QUAY, STATE1, STATE1 + 800); WACKER2 = find(-993, QUAY, STATE1, STATE1 + 800); FBRIDGE = find(-1168, 300, WACKER2, WACKER2 + 500); KINZIE = find(-1229, 458, FBRIDGE, FBRIDGE + 400); KINZIE2 = find(-996, 463, KINZIE, KINZIE + 500)
STATE2 = find(-500, 480, KINZIE2); OHIO = find(-500, 834, STATE2); MICH = find(-180, 835, OHIO); MBRIDGE = find(-200, 430, MICH, MICH + 700); OVER = find(-209, 361, MICH, MICH + 800); MICHLAKE2 = find(-209, 86, MICH, MICH + 1200); CONGRESS = find(-188, -1025, MICHLAKE2)

# ---- heights over the LAKE (its level is 0 here, as in the city's own datum: 176 m over the sea). So the game's sea is the lake. Street 6, bridges and the upper street at the river 10.5, the lower road 3.2
WATER, STREET, UPPER, LOWER = 0.0, 6.0, 10.5, 3.2
KNOTS = [(0, 4.4), (DRIVE, 4.0), (MOUTH - 420, 4.4), (MOUTH - 90, 10.0), (MOUTH + 90, 10.0), (MOUTH + 420, 4.4), (OAK, 4.0), (OFF, 5.0), (WELLS, STREET), (KINZIE1 - 150, STREET + .3), (KINZIE1, 8.0), (WBRIDGE + 25, UPPER), (WACKER1, UPPER), (WACKER1 + 200, STREET), (LAKE, STREET + .2), (MICHLAKE1 - 40, 8.0), (MICHLAKE1 + 25, 8.0), (RAMP - 60, 7.6),
         (FOOT, LOWER + .3), (UNDER - 90, LOWER), (STATE1 + 25, LOWER), (CLARK - 12, UPPER - .4), (LASALLE, UPPER), (WACKER2, UPPER), (FBRIDGE + 10, UPPER), (KINZIE - 15, 8.4), (KINZIE2, 8.0), (KINZIE2 + 160, STREET + .6), (STATE2, STREET + .6), (OHIO, STREET + .8), (MICH, 8.6), (MBRIDGE - 60, UPPER), (OVER + 30, UPPER), (MICHLAKE2 - 25, 8.0), (MICHLAKE2 + 40, 8.0), (MICHLAKE2 + 250, STREET), (CONGRESS, 5.4), (END, 5.0)]
def _ele(): m, h = np.array(KNOTS, float).T; assert np.all(np.diff(m) > 0), [(i, KNOTS[i]) for i in np.flatnonzero(np.diff(m) <= 0)]; return gaussian_filter1d(np.interp(S, m, h), 14, mode='nearest')
ELE = _ele(); height = lambda m: float(np.interp(m, S, ELE))
km = lambda m: round(m * RIDE / 1000, 2)

def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = L[::3] if np.hypot(*(L[-1] - L[::3][-1])) < 1 else np.r_[L[::3], L[-1:]]
    e = {'id': 'chicago', 'name': 'Chicago', 'park': 'The lakefront \u2192 Wells Street \u2192 under the elevated railway \u2192 Lower Wacker Drive \u2192 the river \u2192 Michigan Avenue \u2192 Buckingham Fountain, Chicago, United States', 'file': 'routes/parks/chicago.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': [16.3, 17.2], 'eleSmoothM': 14,
         'routing': {'profile': 'fastbike', 'expect_km': [16.3, 17.2], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 100, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 7) for v in ll(*p)] for p in pts]}],
                     'ele_line': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(END * RIDE / 10) + 2)]}, 'scene': 'routes/scenes/chicago.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"chicago"')); k = T.index('"id": "linncove"'); n = T.index('\n  },\n', k) + 6; open(f, 'w').write(T[:n] + t + ',\n' + T[n:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('ride', km(END), 'km, home', HOME); G = globals()
    for n in 'DRIVE MONROE MOUTH OAK OFF WELLS LTRACKS KINZIE1 WBRIDGE WACKER1 VANBUREN WABASH LAKE MICHLAKE1 RAMP FOOT UNDER STATE1 CLARK LASALLE WACKER2 FBRIDGE KINZIE KINZIE2 STATE2 OHIO MICH MBRIDGE OVER MICHLAKE2 CONGRESS'.split(): print(f'  {n:10s} km {km(G[n]):6.2f}  h {height(G[n]):6.1f}  heading {bearing(G[n]):4.0f}')
    g = np.gradient(ELE, S); print('steepest', [(km(S[i]), round(g[i] * 100, 1)) for i in (g.argmax(), g.argmin())], 'climbing', round(np.maximum(0, np.diff(ELE)).sum()), 'm')
    h = np.unwrap(np.arctan2(*np.gradient(L, axis=0).T)); c = np.abs(np.gradient(h, S)); print('tight bends', [(km(S[i]), round(1 / c[i], 1)) for i in range(N) if c[i] > 1 / 22 and c[i] == c[max(0, i - 15):i + 16].max()])
    print('meets itself (under 9 m apart):'); done = []
    for i in range(0, N, 4):
        d = np.hypot(*(L - L[i]).T); d[max(0, i - 120):i + 121] = 1e9; j = int(d.argmin())
        if d[j] < 9 and i < j and all(abs(i - a) > 60 for a in done): done.append(i); print(f'   km {km(S[i])} and {km(S[j])}: heights {ELE[i]:.1f} and {ELE[j]:.1f}')
    if 'write' in sys.argv: write()
