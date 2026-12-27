"""The water of the ride: the sea in Loch Kishorn and Applecross Bay where the survey had filled them with land, the loch under the buttress, the burns with their bridges (water.json, written once after ground.py by  python3 tools/bealach/water.py:
the mapped burns, laid into the bottom of the land as it now lies)."""
import json, math, os, random, sys
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bealach import plan as P, way
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'water.json')
# name, width, its places on the plan from the spring down ('at' m, right: a place by the road); between them it seeks the lowest ground
BURNS = [('Russel Burn', 5., [(3868, 1040), (3925, 1098), ('at', 4737, 9), ('at', 4737, -9), (4240, 1420), (4420, 1700)]), ("Allt a Chumhaing", 3.6, [('at', 8860, -110), ('at', 8500, -130), ('at', 7900, -190), ('at', 7300, -200), ('at', 6900, -150), ('at', 6680, -230), (3300, 2400)]),
         ('Allt Beag upper', 4., [('at', 14480, 95), ('at', 14900, 60), ('at', 15454, 9)]), ('Allt Beag lower', 5., [('at', 15454, -9), ('at', 15800, -60), ('at', 16300, -75), ('at', 16900, -110), ('at', 17500, -170)]),
         ('River Kishorn above', 13., [('at', 1500, 330), ('at', 1700, 130), ('at', 1826, 10)]), ('River Kishorn below', 13., [('at', 1826, -10), ('at', 1870, -110)]), ('Allt Mor above', 7., [('at', 1100, 160), ('at', 1312, 9)]), ('Allt Mor below', 7., [('at', 1312, -9), ('at', 1330, -110)]), ('Allt Leacach', 2.6, [('at', 2050, 170), ('at', 2030, 6)])]
BRIDGES = [(1312, 'River'), (1826, 'River'), (4737, 'Russel'), (15454, 'Beag')]


def build():
    import numpy as np
    from citylib.grid_edit import Grid
    from skimage.graph import route_through_array
    from scipy.ndimage import gaussian_filter1d
    from bealach import ground as G
    L = G.Land(Grid(G.PATH)); out = {}
    for name, w, stops in BURNS:
        Q = [way.plan(p[1], p[2]) if p[0] == 'at' else p for p in stops]; line = []
        for a, b in zip(Q, Q[1:]):
            s = L.box(min(a[0], b[0]) - 160, max(a[0], b[0]) + 160, min(a[1], b[1]) - 160, max(a[1], b[1]) + 160); A = L.A[s]; x, z = L.x[s[1]], L.z[s[0]]; X, Z = np.meshgrid(x, z); r = way.near(X, Z)[0]; h0, h1 = L.at(*a), L.at(*b); d = np.hypot(X - a[0], Z - a[1]); t = d / (d + np.hypot(X - b[0], Z - b[1])); over = A - (h0 + (h1 - h0) * t); cost = 1 + .02 * np.clip(over + 25, 0, None) ** 1.7 + 60 * (r < 12) * (np.minimum(d, np.hypot(X - b[0], Z - b[1])) > 20)
            ix = lambda q: (int(np.argmin(np.abs(z - q[1]))), int(np.argmin(np.abs(x - q[0])))); path, _ = route_through_array(cost, ix(a), ix(b), fully_connected=True, geometric=True); p = np.array([(x[i], z[j]) for j, i in path], float); p[0], p[-1] = a, b; line += list(p if not line else p[1:])
        p = np.array(line); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1], 8.); q = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]; e = gaussian_filter1d(q, 2.2, axis=0, mode='nearest'); w_ = np.sin(t / 23.) * (3.2 + 2.4 * np.sin(t / 71.)) + 2.2 * np.sin(t / 9.7); w_ = w_ * (2.3 if name == 'Russel Burn' else 1.3); g = np.gradient(e, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9; k_ = np.clip(np.minimum(t, t[-1] - t) / 60, 0, 1) * np.clip((way.near(*e.T)[0] - 9) / 9, 0, 1) * (w < 9); e = e + np.c_[-g[:, 1], g[:, 0]] * (w_ * k_)[:, None]; e[0], e[-1] = p[0], p[-1]; out[name] = [[round(float(v), 6) for v in way.latlon(*c)] for c in e]; print(name, round(d[-1]), 'm', L.at(*e[0]).round(1), '→', L.at(*e[-1]).round(1), 'nearest to the road', way.near(*e.T)[0].min().round())
    json.dump(out, open(FILE, 'w'), separators=(',', ':'))


def apply(S, api):
    # the coast's own mapped line says what is sea: the survey's tiles hold Loch Kishorn, Loch Carron and Applecross Bay as slopes up to 66 m high
    la, lo = way.latlon(3640, 500); ta, to = way.latlon(-1900, -1160)
    S['terrainBuild'].update(coastline='w', coastlineAll=False, seaPoints=[[57.3850, -5.6290], [57.3560, -5.6700], [57.3560, -5.5600], [57.4330, -5.8260], [57.3300, -5.7400]], padM=9000, fineM=1150, lakes=True, osmWater=True, minLakeHa=.8, lakeOffRoadM=24, lowLandM=3.2,
                             waterFile='tools/bealach/loch.json', lakeLevels=[{'lat': round(float(la), 5), 'lon': round(float(lo), 5), 'level': P.LOCH_Y}, {'lat': round(float(ta), 5), 'lon': round(float(to), 5), 'level': P.TARN_Y}])      # (Loch Coire nan Arr drawn down to the road: plan.LOCH)
    S['water'] = {'lakeReachM': 7000}
    from britain import walls
    T = walls.kit(S); R = random.Random(8)
    if not os.path.exists(FILE): return
    W = json.load(open(FILE)); wide = {n: w for n, w, _ in BURNS}; deep = {'River Kishorn above': 2.2, 'River Kishorn below': 2.2, 'Allt Mor above': 2.0, 'Allt Mor below': 2.0}
    S['streams'] = [{'name': n, 'path': p, 'widthM': wide[n], 'minRoadM': 0, 'roadKeepM': 14 if 'River' in n else 10, 'belowRoadM': deep.get(n, 2.4), 'bedM': .45, 'color': '#46402c', 'bank': '#6b6148' if n in ('Russel Burn', 'Allt Beag upper', 'Allt Beag lower') else False, 'beck': .42 if 'River' not in n else .15} for n, p in W.items()]
    for n, p in W.items():      # stones along both edges, a few in midstream
        q = [way.xz(*c) for c in p]; w = wide[n]
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            l = math.hypot(x1 - x0, z1 - z0) or 1
            for _ in range(int(l / 8 * (4.2 if n == 'Russel Burn' else 1.7) + R.random())):
                k, mid = R.random(), R.random() < .28; o = w * (R.uniform(-.3, .3) if mid else .54 * R.choice((-1, 1)) + .1 * R.uniform(-1, 1)); x, z = x0 + (x1 - x0) * k - (z1 - z0) / l * o, z0 + (z1 - z0) * k + (x1 - x0) / l * o; r = float(way.near(x, z)[0])
                if r < 6.5 or r > 70: continue
                la, lo = way.latlon(x, z); T.append({'asset': 'be_stone' + R.choice('abc'), 'll': [round(float(la), 7), round(float(lo), 7)], 'yaw': R.randrange(360), 'scale': round(R.uniform(.35, 1.0), 2), 'up': .85 if mid else .25, 'foot': False})
    for m, n in BRIDGES:
        for sd in ('left', 'right'): T.append({'asset': 'be_archside', 'atM': m, 'side': sd, 'lat': 3.6 if m > 2000 else 4.6, 'face': 'away', 'y': round(way.ele(m), 2), 'foot': False, 'scale': 1.0 if n != 'Beag' else .9})


if __name__ == '__main__': build()
