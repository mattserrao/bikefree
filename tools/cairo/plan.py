"""[cairo, 25 Dec 2026] The one plan of an invented ride from old Cairo to the pyramids: the ridden line, its heights, the land, the water and where the sights stand. Metres east (x) and north (y) of a point below the middle pyramid.
(owner: "The sights are real, but larger and closer as needed. The road is invented: don't trace real streets, and don't build from real map data.")

  python3 tools/cairo/plan.py            lengths, chapters, climbs, bends
  python3 tools/cairo/views.py           what the road can see of each sight"""
import math, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAT0, LON0 = 29.9765, 31.1313; R = 6378137.0; KY = math.pi / 180 * R; KX = KY * math.cos(math.radians(LAT0)); K = 6371008.8 / R      # K: the road file counts its metres on the smaller earth
ll = lambda x, y: (LAT0 + y / KY, LON0 + x / KX)
xy = lambda la, lo: ((lo - LON0) * KX, (la - LAT0) * KY)

# ---- the line: x, y, radius of the bend there
CITY = [(7400, 2233, 0), (8060, 2134, 60), (8210, 1840, 60), (8120, 1560, 50), (7870, 1460, 45), (7820, 1137, 45), (7230, 1064, 400), (6990, 1032, 60)]      # (first straight at the Citadel, the last one through the gate straight at the pyramids)
RIVER = [(6925, 700, 200), (6935, 250, 300), (6925, -110, 60), (6830, -262, 55), (5960, -226, 200)]      # along the east bank, then the long bridge, its line on the pyramids
FIELDS = [(5560, -260, 140), (5270, -560, 160), (5330, -1010, 150), (5080, -1400, 120), (4700, -1620, 130), (4640, -2050, 150), (4880, -2380, 130), (4760, -2800, 130), (4470, -2960, 160)]
DESERT = [(4060, -3060, 200), (3560, -2880, 220), (3120, -2860, 220), (2330, -2130, 130), (1960, -2330, 130), (1960, -2950, 220), (2230, -3560, 200), (1900, -4110, 260), (1970, -4760, 200), (1560, -5330, 180), (900, -5600, 240), (330, -5800, 200)]
CANYON = [(-120, -5760, 110), (-250, -5430, 90), (50, -5210, 75), (60, -4920, 75), (-290, -4740, 75), (-330, -4440, 75), (-10, -4270, 75), (40, -4030, 90)]
DOWN = [(20, -3690, 100), (-290, -3500, 90), (-320, -3230, 90), (-50, -3070, 100), (0, -2800, 260)]
AXIS = [(0, -560, 0)]      # from here dead straight: the temple, the avenue, the Sphinx beside it, the pyramids at its end


def arcs(P):
    """corner points with radii: a line of points about 2 m apart"""
    out = [np.array(P[0][:2], float)]
    for (ax, ay, _), (bx, by, r), (cx, cy, _) in zip(P, P[1:], P[2:]):
        a, b, c = np.array((ax, ay), float), np.array((bx, by), float), np.array((cx, cy), float); u, v = (a - b) / np.hypot(*(a - b)), (c - b) / np.hypot(*(c - b)); half = math.acos(max(-1, min(1, float(u @ v)))) / 2
        if r <= 0 or half > math.pi / 2 - .004: out.append(b); continue
        t = min(r / math.tan(half), .49 * min(np.hypot(*(a - b)), np.hypot(*(c - b)))); r = t * math.tan(half); m = (u + v) / np.hypot(*(u + v)); o = b + m * r / math.sin(half); p, q = b + u * t - o, b + v * t - o
        a0 = math.atan2(p[1], p[0]); da = (math.atan2(q[1], q[0]) - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(da) * r / 2))
        out += [o + r * np.array((math.cos(a0 + da * i / n), math.sin(a0 + da * i / n))) for i in range(n + 1)]
    out.append(np.array(P[-1][:2], float)); return np.array(out)
def even(P, step=2.0):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, d[-1], step); return np.c_[np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], s
def soft(L, m=16):      # (a rider doesn't turn from straight to round in one stroke)
    k = m // 2; w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); q = np.pad(L, ((k, k), (0, 0)), mode='reflect', reflect_type='odd'); return np.c_[np.convolve(q[:, 0], w, 'valid'), np.convolve(q[:, 1], w, 'valid')]
L, S = even(soft(soft(even(arcs(CITY + RIVER + FIELDS + DESERT + CANYON + DOWN + AXIS))[0]))); END = float(S[-1])
def at(m):      # (past either end the line runs on straight)
    p = np.array([np.interp(m, S, L[:, 0]), np.interp(m, S, L[:, 1])]); return p + (way(END) * (m - END) if m > END else way(0) * m if m < 0 else 0)
def way(m): m = min(END, max(0, m)); a, b = at(max(0, m - 2)), at(min(END, m + 2)); u = b - a; return u / np.hypot(*u)
def off(m, right=0, along=0): u = way(m); return at(m) + right * np.array((u[1], -u[0])) + along * u
def find(x, y, a=0, b=1e9): k = np.flatnonzero((S >= a) & (S <= b)); return float(S[k[np.argmin(np.round(np.hypot(L[k, 0] - x, L[k, 1] - y), 3))]])
heading = lambda m: math.degrees(math.atan2(*way(m))) % 360

# ---- the places along it
GATE = find(7600, 1110); QUAY = find(6990, 1032); BR0, BR1 = find(6830, -262) + 10, find(5960, -226) + 40; EDGE = find(4230, -3020); VIEW = find(2400, -2195); STEPM = find(1980, -4500)
MOUTH = find(-40, -5775); PASS = find(38, -4040); TEMPLE0 = find(0, -2560); TEMPLE1 = find(0, -2330); AVENUE = TEMPLE1 + 60; SPHINXM = find(0, -1080)
CHAPTERS = [('Old Cairo', 0), ('The Nile', QUAY), ('Green fields', BR1), ('Palms and mud-brick villages', find(4700, -1620)), ('The high dunes', EDGE), ('The Step Pyramid', VIEW + 330), ('Caravan and balloons', find(1960, -4760) - 60), ('The red canyon', MOUTH), ('Down to the temple', PASS), ('The temple', TEMPLE0), ('Avenue of sphinxes', AVENUE)]
# ---- the sights: x, y, half the base, height, foot (m above the sea). About 1.4 times life size, side by side as seen from the road
PYR = {'Khufu': (355, 140, 161, 205, 45), 'Khafre': (0, 170, 150, 202, 47), 'Menkaure': (-335, 60, 95, 118, 45)}
STEP = (1640, -4560, 102, 104, 42); SPHINX = (50, -1085, 20, 34, 36); CITADEL = (8560, 2060, 90, 70, 62)      # (Citadel: foot is its hill's top; 70 m of dome and minarets)

# ---- the road's heights: metre, height; straight between them, every knee rounded
WATER = 0.0; UP = 16.0      # the Nile lies at the engine's sea level; _H and the shapes in land() are written 16 m higher
_H = [(0, 27), (find(8060, 2134), 34), (find(8120, 1560), 30), (GATE, 27), (QUAY, 22), (BR0 - 30, 21.5), (BR0 + 230, 29.5), (BR1 - 230, 29.5), (BR1 + 20, 21), (find(4880, -2380), 21), (EDGE - 60, 22), (EDGE + 330, 46), (EDGE + 640, 41), (EDGE + 960, 57), (EDGE + 1260, 50), (VIEW - 120, 73), (VIEW + 260, 58), (VIEW + 560, 64), (VIEW + 900, 52),
      (VIEW + 1240, 63), (VIEW + 1600, 54), (VIEW + 2050, 55), (VIEW + 2420, 64), (VIEW + 2850, 53), (VIEW + 3300, 64), (VIEW + 3720, 54), (VIEW + 4180, 65), (VIEW + 4620, 56), (MOUTH - 330, 62), (MOUTH, 62)]
def climb(a, b, h0, h1, G):      # the canyon: shares of its length at grades in proportion to G
    n = len(G); q = np.cumsum([0, *G]) / sum(G); return [(a + (b - a) * i / n, h0 + (h1 - h0) * q[i]) for i in range(1, n + 1)]
_H += climb(MOUTH, PASS, 62, 184, [4.2, 6.2, 7.0, 4.6, 6.6, 7.4, 4.2, 6.6, 7.4, 6.0]); _H += [(PASS + 70, 185), (TEMPLE0 - 230, 71), (TEMPLE0 - 60, 63), (AVENUE + 200, 57), (SPHINXM - 200, 52), (SPHINXM + 60, 53), (END - 60, 62), (END + 60, 63)]
_s = np.arange(-200, END + 201, 2.0); _w = np.hanning(61); _z = np.convolve(np.pad(np.interp(_s, *np.array(_H).T), 30, mode='edge'), _w / _w.sum(), 'valid')
height = lambda m: np.interp(m, _s, _z) - UP


# ---- the land
def noise(shape, cell, seed, x0, y1, sizes):
    """smooth noise by metre of the plan, −1…1, the same whatever part of the land is asked for"""
    from scipy import ndimage
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]; X, Y = x0 + xx * cell, y1 - yy * cell; o = np.zeros(shape); t = 0
    for i, (s, a) in enumerate(sizes):
        g = np.random.default_rng(seed + i).standard_normal((160, 160)); o += a * ndimage.map_coordinates(g, [(Y / s) % 157, (X / s) % 157], order=3, mode='wrap'); t += a
    return np.tanh(o / t * 1.1)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
_E = ([-7000, -1500, -600, -262, -180, -110, 60, 250, 700, 860, 960, 1040, 1300, 2000, 7000], [6780, 6830, 6812, 6806, 6846, 6896, 6918, 6923, 6913, 6936, 6956, 6964, 6940, 6860, 6900])
def nile(y):
    """its middle and half its width: the east bank runs a few metres beside the road"""
    w = 6078 + 36 * np.sin(y / 1300.0 + 1); e = np.interp(y, *_E); return (e + w) / 2, (e - w) / 2
def shore(y): return 4232 + 14 * np.sin(y / 420.0) + 7 * np.sin(y / 150.0 + 2)      # where the fields end


F0 = BR1; CANALS = [(F0 + 330, F0 + 900, 12.5, 6.0), (F0 + 1040, F0 + 1800, -13.0, 6.5), (F0 + 2400, F0 + 2930, 13.0, 6.0)]      # from, to, middle (metres right of the road), width of water
def near(X, Y):
    """each cell's distance from the road and the metre it is nearest to"""
    from scipy.spatial import cKDTree
    d, i = cKDTree(L).query(np.c_[X.ravel(), Y.ravel()], workers=-1); return d.reshape(X.shape), S[i].reshape(X.shape)
WIDE = [(0, 16), (120, 14), (420, 13.5), (560, 34), (700, 13.5), (930, 13), (1080, 24), (1210, 62), (1360, 26), (1500, 14), (1760, 13.5), (1900, 30), (2020, 13.5), (2400, 14.5), (2600, 14)]      # the canyon floor's half width by metre from its mouth: slots, two courts open to the sky
def land(x0, x1, y0, y1, cell):
    """heights on a grid, north row first"""
    xs, ys = np.arange(x0, x1 + .1, cell), np.arange(y1, y0 - .1, -cell); X, Y = np.meshgrid(xs, ys); D, M = near(X, Y); Z = height(M) + UP; N = lambda seed, *z: noise(X.shape, cell, seed, x0, y1, z)
    # the valley: level, the river cut into it
    c, w = nile(Y); H = 21 + .5 * N(3, (420, 1)); b = np.where((X > c) & (Y > -330) & (Y < 1500), 1, 0); a_, z_ = np.where(b, -3, -26), np.where(b, 4, 14); q = np.abs(X - c) - w; H = np.where(q < 40, np.minimum(H, UP - np.where(b, 2.5, 5.5) + np.where(b, 7.5, 10.5) * (lambda t: t * t * (3 - 2 * t))(np.clip((q - a_) / (z_ - a_), 0, 1))), H)
    H += np.where(X > 6900, 1, 0) * (6 * ss(7000, 7700, X) + 9 * ss(7700, 8250, X)); hill = np.hypot(X - CITADEL[0], (Y - CITADEL[1]) * 1.1); H = np.maximum(H, H + (CITADEL[4] + UP - 36) * (1 - ss(120, 330, hill))); H += 90 * ss(9300, 10600, X) * (.7 + .3 * N(5, (500, 1)))
    # (north of the road the sand lies low, so that the pyramids show over it)
    # the desert: a scarp out of the fields, dunes in long crests with a steep lee, higher away from the road
    e = shore(Y) - X; des = ss(-8, 75, e); base = 21 + des * (24 + 14 * ss(200, 2200, e)); u = (X * .80 + Y * .60) + 150 * N(11, (620, 1)); saw = (u / 430.0) % 1; crest = np.where(saw < .72, ss(0, .72, saw), 1 - ss(.72, 1, saw)); u2 = (X * .62 - Y * .78) + 90 * N(12, (380, 1)); s2 = (u2 / 210.0) % 1; c2 = np.where(s2 < .7, ss(0, .7, s2), 1 - ss(.7, 1, s2))
    high = .35 + .65 * ss(-.5, .7, N(13, (900, 1))); open_ = .16 + .84 * ss(-1750, -2650, Y); dunes = des * ss(30, 230, e) * open_ * (46 * crest * high + 13 * c2 * (.4 + .6 * crest)); H = np.where(e > -60, base + dunes, H)
    # quiet sand round the sights
    for (px, py, half, *_), foot, r in ((STEP, STEP[4], 400), ((0, 60, 480), 45, 700), (SPHINX, SPHINX[4], 240), ((0, -1700, 60), 57, 330), ((0, -2450, 80), 62, 300)): k = 1 - ss(r, r * 1.75, np.hypot(X - px, Y - py)); H = H * (1 - k) + k * (foot + (UP if foot in (STEP[4], SPHINX[4], 45) else 0) + (0 if foot == 45 else .12) * (H - base) * (H < 160))
    # the table mountain and the canyon through it
    my = Y + 90 * N(21, (520, 1)); mx = X + 120 * N(22, (430, 1)); inside = np.minimum.reduce([mx + 1500, 1230 - mx, my + 5560, -3560 - my]); T = 172 + 62 * ss(0, 700, inside) + 16 * N(23, (300, 1), (90, .3)); step = 58 + (T - 58) * (.22 * ss(-190, 10, inside) + .42 * ss(10, 46, inside) + .36 * ss(110, 150, inside)); H = np.where(inside > -190, np.maximum(H, step), H)
    # the road's own bed
    can = (M > MOUTH - 60) & (M < PASS + 140); f = np.interp(M - MOUTH, *np.array(WIDE).T); up = lambda a, b: 1 - (1 - np.clip((D - a) / (b - a), 0, 1)) ** 2.2; wall = Z + .8 * ss(f - 3, f, D) + 46 * up(f, f + 15) + 30 * ss(f + 24, f + 40, D) + .25 * np.maximum(0, D - f - 40)
    H = np.where(can, np.minimum(np.maximum(H, Z + 26 * up(f, f + 13) * ss(MOUTH - 60, MOUTH + 90, M) * (1 - ss(PASS - 30, PASS + 120, M))), wall), H)
    flat = np.where(X > 4500, 60, np.where(des > .5, 13, 20)); blend = ss(flat * .55, flat * .55 + np.where(des > .5, 66, 45), D); side = np.clip((H - Z) * blend, -np.maximum(0, D - 7) * .42, np.maximum(0, D - 7) * .62); water = (q < np.where(b, 4, 14)) & ((D > np.where(b, 10.5, 5)) | ((M > BR0 + 14) & (q < -2)))
    O = np.where(can | water, H, Z + side)
    for a, b, l, w_ in CANALS:      # the fields' canals, cut on one side of the road
        k = np.clip((M / 2).round().astype(int), 0, len(L) - 1); u = np.gradient(L, axis=0)[k]; lat = (X - L[k, 0]) * u[..., 1] - (Y - L[k, 1]) * u[..., 0]; lat = lat / (np.hypot(u[..., 0], u[..., 1]) + 1e-9); O = np.where((M > a) & (M < b) & (np.abs(lat - l) < w_ / 2 + 1.2), np.minimum(O, Z - 2.6), O)
    om = VIEW + 1180; c = off(om, -31); k = (1 - ss(26, 54, np.hypot(X - c[0], Y - c[1]))) * ss(7, 13, D); O = O * (1 - k) + k * (height(om) + UP - .9)      # the oasis' own hollow
    for a, b, sd, w_ in ((VIEW + 440, VIEW + 1800, 1, 26), (STEPM + 250, MOUTH - 660, -1, 17)):      # level sand where the horsemen and the caravan go
        k = np.clip((M / 2).round().astype(int), 0, len(L) - 1); u = np.gradient(L, axis=0)[k]; lat = sd * ((X - L[k, 0]) * u[..., 1] - (Y - L[k, 1]) * u[..., 0]) / (np.hypot(u[..., 0], u[..., 1]) + 1e-9); f = ss(a, a + 60, M) * (1 - ss(b - 60, b, M)) * ss(3, 7, lat) * (1 - ss(w_, w_ + 26, lat)); O = O * (1 - f) + np.clip(O, Z - .05 * D, Z + .05 * D) * f
    e = at(END); past = (Y > e[1] + .5) & (Y < e[1] + 130) & (np.abs(X - e[0]) < 60); O = np.where(past, np.minimum(O, height(END) + UP - 1.1), O)      # (under the last square's floor)
    return xs, ys, O - UP


def write():
    """the road into routes/catalog.json, as text: nothing else in that file is touched"""
    import json
    f = os.path.join(ROOT, 'routes/catalog.json'); T = open(f).read(); pts = np.r_[L[::3], L[-1:]] if np.hypot(*(L[-1] - L[::3][-1])) > 1 else L[::3]
    e = {'id': 'cairo', 'name': 'Cairo and the Pyramids', 'park': 'Old Cairo \u2192 the Nile \u2192 the desert \u2192 the red canyon \u2192 the pyramids, Egypt', 'file': 'routes/parks/cairo.gpx', 'outAndBack': False, 'oneWay': True, 'expectedKm': [21, 24], 'eleSmoothM': 14,
         'routing': {'profile': 'fastbike', 'expect_km': [21, 24], 'keepLoops': True, 'waypoints': [[round(v, 6) for v in ll(*L[0])], [round(v, 6) for v in ll(*L[-1])]], 'profile_opts': {}, 'jogDeg': 90, 'pois': {}, 'legs': [{'by': 'line', 'waypoints': [[round(v, 6) for v in ll(*p)] for p in pts]}],
                     'ele_line': [[i * 10, round(float(height(i * 10 / K)), 2)] for i in range(int(END * K / 10) + 2)]}, 'scene': 'routes/scenes/cairo.json'}
    t = '  ' + json.dumps(e, separators=(',', ':'), ensure_ascii=False); T = '\n'.join(q for q in T.split('\n') if not q.startswith('  {"id":"cairo"')); k = T.index('"id": "ghisallo"'); n = T.index('\n  },\n', k) + 6; open(f, 'w').write(T[:n] + t + ',\n' + T[n:]); json.load(open(f)); print('written', len(t) // 1024, 'KB')


if __name__ == '__main__':
    print('length', round(END)); h = np.unwrap(np.arctan2(*(np.gradient(L, axis=0).T[::-1]))); c = np.abs(np.gradient(h)) / 2; print('tightest', [(int(S[i]), round(1 / c[i])) for i in range(5, len(S) - 5) if c[i] > 1 / 60 and c[i] == c[max(0, i - 40):i + 40].max()])
    for (n, a), (_, b) in zip(CHAPTERS, CHAPTERS[1:] + [('', END)]): z = height(np.arange(a, b, 10)); g = np.diff(height(np.arange(a, b, 50))) / 50 * 100; print(f'  {n:22s} km {a / 1000:5.2f}-{b / 1000:5.2f}  {b - a:5.0f} m  up {np.maximum(0, np.diff(z)).sum():4.0f}  heights {z.min():.0f}-{z.max():.0f}  grades {g.min():.1f}…{g.max():.1f} %')
    z = height(np.arange(0, END, 10)); print('climb', round(np.maximum(0, np.diff(z)).sum()), 'canyon', round(MOUTH), round(PASS), f'{(height(PASS) - height(MOUTH)) / (PASS - MOUTH) * 100:.1f} %'); D = np.hypot(L[::5, None, 0] - L[None, ::5, 0], L[::5, None, 1] - L[None, ::5, 1]); s = S[::5]; D[np.abs(s[:, None] - s[None]) < 400] = 1e9; i = np.unravel_index(D.argmin(), D.shape); print('the road comes nearest itself', round(D.min()), 'm at', s[i[0]], s[i[1]])
    import sys
    if 'write' in sys.argv: write()
