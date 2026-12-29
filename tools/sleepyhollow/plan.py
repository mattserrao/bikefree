"""[sleepy hollow, 28 Dec 2026] The ground plan of an invented Sleepy Hollow about 1900: the ridden line, its heights and the moon. Metres east (x) and north (y) of the Old Dutch Church (41.0903 N, 73.8617 W).
The place keeps its bones: the broad Hudson in the west, wooded hills in the east, the Pocantico coming down to its mill pond below the church. Distances between them are invented and shortened.

The line: from a harvest party on the ridge down Main Street towards the Hudson, along the bluff high above the river, down round the mill pond towards the rising moon, through the village into the hollow in the east; there it turns, and comes back with the moon behind it, straight at the white church and the bridge below it.
  python3 tools/sleepyhollow/plan.py            lengths, bends, climb, where moon and church stand from the saddle
  python3 tools/sleepyhollow/plan.py write      the road into routes/catalog.json (routing by "line", heights by "ele_line")"""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 41.0903, -73.8617; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); RIDE = 6371008.8 / R      # (the app counts its metres on the smaller earth)
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)
MOON = (88, 8)      # compass bearing and height, degrees: ahead at the mill pond and on the way to the hollow, behind him in the chase
DUSK = 250           # where the last of the sun lies

# x, y, radius of the bend there
P = [(696.4, -3190, 0), (520, -3098, 160), (330, -3062, 160), (90, -2975, 220), (-762, -2925, 74),      # the party on the ridge; Main Street, dead straight down towards the river
     (-815, -2640, 260), (-778, -2300, 300), (-835, -1960, 300), (-788, -1600, 260), (-815, -1250, 220),                                          # the road along the bluff, the Hudson far below
     (-700, -800, 150), (-560, -560, 110), (-330, -470, 120), (-60, -520, 140), (180, -660, 140),                                                   # the mill and its pond
     (480, -680, 170), (760, -600, 170), (1060, -640, 170), (1340, -560, 150),                                                                     # village lane and schoolhouse
     (1620, -490, 220), (1900, -400, 200), (2150, -210, 130), (2360, 60, 100), (2330, 330, 90), (2110, 452, 90),                                   # the great tree, the hollow, round
     (1820, 380, 200), (1500, 370, 260), (1180, 255, 260), (860, 205, 260), (560, 86, 300), (300, 40, 170), (120, -82, 80), (-30, -124, 110), (-215, -127, 110), (-345, -50, 90),
     (-405, 95, 120), (-395, 300, 130), (-290, 445, 110), (-95, 490, 120), (75, 425, 62), (62, 305, 58), (-70, 262, 110), (-235, 292, 60), (-292, 168, 70), (-246, 6, 52), (-66, -1, 0)]      # the chase, the bridge, home: through the village below the church, in at the cemetery's gate, up its terraces and down again, and to the church's door with the moon behind it


def arcs(P):
    """corner points with radii → a line of points about 2 m apart"""
    out = [np.array(P[0][:2], float)]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        a, b, c = (np.array(q, float) for q in ((ax, ay), (bx, by), (cx, cy))); u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        if r <= 0 or half > math.pi / 2 - .004: out.append(b); continue
        t = min(r / math.tan(half), .49 * min(np.hypot(*(a - b)), np.hypot(*(c - b)))); r = t * math.tan(half); m = (u + v) / np.hypot(*(u + v)); o = b + m * r / math.sin(half); p, q = b + u * t - o, b + v * t - o
        a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 2))
        out += [o + r * np.array((math.cos(a0 + da * i / n), math.sin(a0 + da * i / n))) for i in range(n + 1)]
    out.append(np.array(P[-1][:2], float)); return np.array(out)
def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s
def soft(L, m=24):      # (soft joins: a rider doesn't turn from straight to round in one stroke)
    k = int(m / 2); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]
L, S = even(arcs(P)); L, S = even(soft(soft(L))); END = float(S[-1])
at = lambda m: np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])])
def way(m): a, b = at(max(0, m - 2)), at(min(END, m + 2)); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
bearing = lambda v: math.degrees(math.atan2(v[0], v[1])) % 360
turn = lambda a, b: (a - b + 180) % 360 - 180

# ---- the places along it, in the plan's metres
TOWN = 640.0; SHORE = find(-762, -2925); LEAVE = find(-815, -1250); POND = find(-560, -560); VILLAGE = find(480, -680); SCHOOL = find(1340, -560); TREE = find(1760, -450); KNOLL = find(2150, -210); TOP = find(2330, 330); CHASE = find(1960, 415, find(2330, 330)); BRIDGE = find(300, 40, CHASE); GATE = find(-400, 85, BRIDGE); UPPER = find(-95, 484, BRIDGE); LOOP = find(68, 365, BRIDGE); LOWER = find(-70, 262, UPPER); DOWN = find(-285, 200, LOWER)
CHURCH = np.array((0.0, 0.0))
# ---- the road's height: [plan metre, height]; a round curve through them
KEYS = [(0, 79), (220, 81), (430, 80), (TOWN - 20, 85), (TOWN + 90, 86), (TOWN + 260, 82.5), (SHORE - 420, 77.5), (SHORE - 18, 50.5), (SHORE + 230, 51.5), (SHORE + 620, 56.5), (SHORE + 1000, 53), (LEAVE - 260, 50), (LEAVE + 40, 40), (POND - 260, 18), (POND - 60, 9.9), (POND + 190, 9.3), (POND + 520, 9.5), (VILLAGE - 190, 14.5), (VILLAGE + 60, 22), (VILLAGE + 380, 27), (SCHOOL - 220, 19), (SCHOOL + 40, 27), (TREE, 23), (KNOLL - 260, 29), (KNOLL + 40, 38), (TOP - 60, 45), (TOP + 160, 47),
        (CHASE, 45), (CHASE + 420, 33.5), (CHASE + 660, 25.2), (CHASE + 1000, 20), (CHASE + 1300, 15.6), (BRIDGE - 170, 12), (BRIDGE - 26, 9.4), (BRIDGE + 26, 9.4), (BRIDGE + 190, 12.6), (BRIDGE + 420, 14), (GATE, 17.5), (GATE + 230, 25), (UPPER - 140, 40), (UPPER, 44), (LOOP, 41), (LOWER, 34.5), (DOWN, 26), (END - 190, 20), (END - 60, 20.8), (END + 1, 21.8)]
def _heights():
    m, h = np.array(KEYS, float).T; y = np.interp(S, m, h); k = 55; w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); y = np.convolve(np.pad(y, k, mode='edge'), w, 'valid')
    q = np.abs(S - BRIDGE); f = np.clip((q - 13) / 60, 0, 1); f = f * f * (3 - 2 * f); return 9.6 * (1 - f) + y * f      # (the bridge's deck is level, and the lowest place of the chase)
H = _heights(); height = lambda m: float(np.interp(m, S, H))


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = L[::3] if np.hypot(*(L[-1] - L[::3][-1])) < 1 else np.r_[L[::3], L[-1:]]
    e = {'id': 'sleepyhollow', 'name': 'Sleepy Hollow', 'park': 'Harvest party \u2192 Main Street \u2192 the bluffs over the Hudson \u2192 the mill \u2192 the hollow \u2192 the hillside cemetery and the Old Dutch Church, New York, United States', 'file': 'routes/parks/sleepyhollow.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': [10.5, 13], 'eleSmoothM': 14,
         'routing': {'profile': 'fastbike', 'expect_km': [10.5, 13], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 90, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 6) for v in ll(*p)] for p in pts]}],
                     'ele_line': [[i * 10, round(height(i * 10 / RIDE), 2)] for i in range(int(END * RIDE / 10) + 2)]}, 'scene': 'routes/scenes/sleepyhollow.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"sleepyhollow"')); k = T.index('"id": "eriecanal"'); n = T.index('\n  },\n', k) + 6; open(f, 'w').write(T[:n] + t + ',\n' + T[n:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('length', round(END), 'climb', round(np.maximum(0, np.diff(H)).sum()), 'steepest', round(np.abs(np.gradient(H, 2)).max() * 100, 1), '%'); h = np.unwrap(np.arctan2(*(np.gradient(L, axis=0).T[::-1]))); c = np.abs(np.gradient(h)) / 2; print('tightest bend', round(1 / c[5:-5].max()), 'm at', int(S[5 + c[5:-5].argmax()]))
    for k in 'TOWN SHORE LEAVE POND VILLAGE SCHOOL TREE KNOLL TOP CHASE BRIDGE GATE UPPER LOOP LOWER DOWN END'.split(): print(f'  {k:8s} {globals()[k]:7.0f}  {globals()[k] / END * 100:4.0f} %  height {height(globals()[k]):.1f}')
    print('  m      heading  moon  church (off the picture’s middle, degrees; its distance)')
    for m in range(0, int(END), 200): v = bearing(way(m)); q = CHURCH - at(m); print(f'  {m:5d}  {v:6.0f}  {turn(MOON[0], v):5.0f}  {turn(bearing(q), v):5.0f}  {np.hypot(*q):5.0f} m   {height(m):.1f}')
    D = np.hypot(L[:, None, 0] - L[None, :, 0], L[:, None, 1] - L[None, :, 1]); D[np.abs(S[:, None] - S[None]) < 400] = 1e9; i = D.min(1); print('two ways nearest each other', round(i.min()), 'm at', int(S[i.argmin()]))
    if 'write' in sys.argv: write()
